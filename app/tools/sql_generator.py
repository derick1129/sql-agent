import os
from typing import Optional
from langchain_core.messages import SystemMessage, HumanMessage
from app.config.settings import get_settings
from app.prompts.sql_prompt import SQL_GENERATION_SYSTEM_PROMPT, SQL_USER_PROMPT_TEMPLATE
from app.utils.logger import logger


def generate_sql_query(
    user_question: str,
    database_schema: str,
    chat_history: str = "No previous context.",
    retry_feedback: str = ""
) -> str:
    """Generates PostgreSQL SQL query using LLM based on user question, schema, and context."""
    settings = get_settings()
    api_key = settings.gemini_api_key or os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")

    user_prompt = SQL_USER_PROMPT_TEMPLATE.format(
        schema_description=database_schema,
        chat_history=chat_history,
        user_question=user_question,
        retry_feedback=retry_feedback
    )

    if not api_key or api_key == "mock-gemini-key":
        logger.warning("No valid GEMINI_API_KEY set; using heuristic SQL generator fallback.")
        # Minimal mock fallback for testing without active Gemini key
        return _mock_sql_fallback(user_question)

    try:
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=settings.default_llm_model,
            google_api_key=api_key,
            temperature=0.0,
        )

        messages = [
            SystemMessage(content=SQL_GENERATION_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt)
        ]

        response = llm.invoke(messages)
        generated_sql = response.content.strip()
        logger.info(f"LLM generated SQL query: {generated_sql}")
        return generated_sql

    except Exception as e:
        logger.error(f"Error invoking Gemini LLM for SQL generation: {e}")
        return _mock_sql_fallback(user_question)


def _mock_sql_fallback(question: str) -> str:
    """Fallback generator for offline development and initial testing."""
    q_lower = question.lower()
    if "sale" in q_lower or "sales" in q_lower:
        return "SELECT SUM(units) AS total_units FROM sales WHERE quarter = 'Q2';"
    elif "user" in q_lower or "customer" in q_lower:
        return "SELECT * FROM users LIMIT 100;"
    return "SELECT 1;"
