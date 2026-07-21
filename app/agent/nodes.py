import os
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.state import AgentState
from app.memory.short_term import memory_manager
from app.tools.schema_tool import get_database_schema, format_schema_for_prompt
from app.tools.sql_generator import generate_sql_query
from app.tools.validator import validate_sql_query
from app.tools.sql_executor import execute_sql_query
from app.guardrails.retry import can_retry, build_retry_feedback
from app.prompts.answer_prompt import RESPONSE_GENERATION_SYSTEM_PROMPT, RESPONSE_USER_PROMPT_TEMPLATE
from app.config.settings import get_settings
from app.utils.logger import logger


def memory_load_node(state: AgentState) -> Dict[str, Any]:
    """Node 1: Load conversation history for current session."""
    session_id = state.get("session_id", "default_session")
    history_str = memory_manager.get_formatted_history(session_id=session_id)
    logger.info(f"[Memory Node] Loaded history for session '{session_id}'")
    return {"chat_history_str": history_str}


def schema_load_node(state: AgentState) -> Dict[str, Any]:
    """Node 2: Discover database schema structure."""
    schema_dict = get_database_schema()
    schema_str = format_schema_for_prompt(schema_dict)
    table_names = set(schema_dict.get("table_names", []))
    logger.info(f"[Schema Node] Discovered {len(table_names)} tables in database.")
    return {
        "database_schema_dict": schema_dict,
        "database_schema_str": schema_str,
        "allowed_tables": table_names
    }


def sql_generator_node(state: AgentState) -> Dict[str, Any]:
    """Node 3: Generate SQL query using LLM based on user question, schema, and history."""
    user_question = state.get("user_question", "")
    schema_str = state.get("database_schema_str", "")
    chat_history_str = state.get("chat_history_str", "")
    retry_feedback = state.get("retry_feedback", "")
    current_retry = state.get("retry_count", 0)

    logger.info(f"[SQL Generator Node] Generating SQL query (Attempt {current_retry + 1})")
    generated_sql = generate_sql_query(
        user_question=user_question,
        database_schema=schema_str,
        chat_history=chat_history_str,
        retry_feedback=retry_feedback
    )
    return {"generated_sql": generated_sql}


def sql_validation_node(state: AgentState) -> Dict[str, Any]:
    """Node 4: Validate SQL query against guardrails, security rules, and append LIMIT."""
    raw_sql = state.get("generated_sql", "")
    allowed_tables = state.get("allowed_tables", set())
    current_retry = state.get("retry_count", 0)

    logger.info(f"[Validation Node] Validating query: {raw_sql}")
    is_valid, error_msg, sanitized_sql = validate_sql_query(
        raw_sql=raw_sql,
        allowed_tables=allowed_tables
    )

    if is_valid:
        logger.info("[Validation Node] Query passed validation.")
        return {
            "is_valid_sql": True,
            "generated_sql": sanitized_sql,
            "validation_errors": ""
        }
    else:
        logger.warning(f"[Validation Node] Validation failed: {error_msg}")
        feedback = build_retry_feedback(raw_sql, error_msg, current_retry)
        return {
            "is_valid_sql": False,
            "validation_errors": error_msg,
            "retry_feedback": feedback,
            "retry_count": current_retry + 1
        }


def sql_execution_node(state: AgentState) -> Dict[str, Any]:
    """Node 5: Execute validated SQL query on database."""
    sanitized_sql = state.get("generated_sql", "")
    logger.info(f"[Execution Node] Executing SQL: {sanitized_sql}")

    rows, exec_time_ms, exec_error = execute_sql_query(sanitized_sql)
    return {
        "sql_result": rows,
        "execution_time_ms": exec_time_ms,
        "execution_error": exec_error
    }


def response_node(state: AgentState) -> Dict[str, Any]:
    """Node 6: Generate natural language response based on SQL results."""
    user_question = state.get("user_question", "")
    sql_result = state.get("sql_result", [])
    exec_error = state.get("execution_error", "")
    validation_error = state.get("validation_errors", "")

    # Handle error cases first
    if validation_error and not state.get("is_valid_sql"):
        return {
            "final_answer": f"I was unable to process your request safely. Validation issue: {validation_error}"
        }

    if exec_error:
        return {
            "final_answer": f"An error occurred while querying the database: {exec_error}"
        }

    settings = get_settings()
    api_key = settings.gemini_api_key or os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")

    if not api_key or api_key == "mock-gemini-key":
        # Rule-based response formatting fallback when key is not set
        final_answer = _fallback_response_formatter(user_question, sql_result)
        return {"final_answer": final_answer}

    try:
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=settings.default_llm_model,
            google_api_key=api_key,
            temperature=0.2,
        )

        results_str = str(sql_result) if sql_result else "No records found."
        user_prompt = RESPONSE_USER_PROMPT_TEMPLATE.format(
            user_question=user_question,
            sql_results=results_str
        )

        messages = [
            SystemMessage(content=RESPONSE_GENERATION_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt)
        ]

        response = llm.invoke(messages)
        final_answer = response.content.strip()
        return {"final_answer": final_answer}

    except Exception as e:
        logger.error(f"Error in response generation LLM: {e}")
        final_answer = _fallback_response_formatter(user_question, sql_result)
        return {"final_answer": final_answer}


def memory_save_node(state: AgentState) -> Dict[str, Any]:
    """Node 7: Save question and natural language response into short-term session memory."""
    session_id = state.get("session_id", "default_session")
    user_question = state.get("user_question", "")
    final_answer = state.get("final_answer", "")

    if user_question and final_answer:
        memory_manager.add_user_message(session_id, user_question)
        memory_manager.add_assistant_message(session_id, final_answer)
        logger.info(f"[Memory Save Node] Saved turn to session '{session_id}'")

    return {}


def _fallback_response_formatter(question: str, sql_result: list) -> str:
    """Fallback natural language response formatter."""
    if not sql_result:
        return "No records matching your question were found in the database."

    if len(sql_result) == 1 and isinstance(sql_result[0], dict):
        row = sql_result[0]
        items = [f"**{k}**: {v}" for k, v in row.items()]
        return f"Based on your query, the result is: {', '.join(items)}."

    return f"Found {len(sql_result)} matching records in the database."
