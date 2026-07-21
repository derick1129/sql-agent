from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes import (
    memory_load_node,
    schema_load_node,
    sql_generator_node,
    sql_validation_node,
    sql_execution_node,
    response_node,
    memory_save_node
)
from app.guardrails.retry import can_retry
from app.utils.logger import logger


def route_after_validation(state: AgentState) -> str:
    """Conditional edge decision function following SQL validation node."""
    is_valid = state.get("is_valid_sql", False)
    retry_count = state.get("retry_count", 0)

    if is_valid:
        logger.info("[Graph Routing] Validation passed -> Proceeding to sql_executor")
        return "sql_executor"

    if can_retry(retry_count):
        logger.warning(f"[Graph Routing] Validation failed -> Retrying SQL generation (Retry {retry_count})")
        return "sql_generator"

    logger.error("[Graph Routing] Validation failed and maximum retries exhausted -> Proceeding to response")
    return "response"


def build_sql_agent_graph():
    """Assembles and compiles the StateGraph workflow for SQL Agent."""
    workflow = StateGraph(AgentState)

    # 1. Add all graph nodes
    workflow.add_node("memory_load", memory_load_node)
    workflow.add_node("schema_load", schema_load_node)
    workflow.add_node("sql_generator", sql_generator_node)
    workflow.add_node("sql_validator", sql_validation_node)
    workflow.add_node("sql_executor", sql_execution_node)
    workflow.add_node("response", response_node)
    workflow.add_node("memory_save", memory_save_node)

    # 2. Add linear entry edges
    workflow.add_edge(START, "memory_load")
    workflow.add_edge("memory_load", "schema_load")
    workflow.add_edge("schema_load", "sql_generator")
    workflow.add_edge("sql_generator", "sql_validator")

    # 3. Add conditional retry loop edge
    workflow.add_conditional_edges(
        "sql_validator",
        route_after_validation,
        {
            "sql_executor": "sql_executor",
            "sql_generator": "sql_generator",
            "response": "response"
        }
    )

    # 4. Add execution to response & memory save edges
    workflow.add_edge("sql_executor", "response")
    workflow.add_edge("response", "memory_save")
    workflow.add_edge("memory_save", END)

    # Compile the graph
    app_graph = workflow.compile()
    logger.info("LangGraph SQL Agent compiled successfully.")
    return app_graph


# Pre-compiled graph instance
sql_agent_graph = build_sql_agent_graph()
