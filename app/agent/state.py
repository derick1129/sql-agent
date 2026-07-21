from typing import TypedDict, List, Dict, Any, Set, Optional


class AgentState(TypedDict, total=False):
    """Strongly typed state dictionary for LangGraph workflow execution."""
    session_id: str
    user_question: str
    chat_history_str: str
    database_schema_dict: Dict[str, Any]
    database_schema_str: str
    allowed_tables: Set[str]
    generated_sql: str
    is_valid_sql: bool
    validation_errors: str
    retry_count: int
    retry_feedback: str
    sql_result: List[Dict[str, Any]]
    execution_time_ms: float
    execution_error: str
    final_answer: str
