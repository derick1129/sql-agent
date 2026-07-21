import time
from typing import Dict, Any, List, Tuple
from sqlalchemy import text
from app.database.session import get_db_session
from app.utils.logger import logger


def execute_sql_query(sql_query: str) -> Tuple[List[Dict[str, Any]], float, str]:
    """Executes a sanitized SELECT query using SQLAlchemy raw connection.

    Returns:
        (rows_as_dicts, execution_time_ms, error_message)
    """
    if not sql_query or not sql_query.strip():
        return [], 0.0, "Empty SQL query provided for execution."

    start_time = time.time()
    try:
        with get_db_session() as session:
            result = session.execute(text(sql_query))
            keys = result.keys()
            rows = [dict(zip(keys, row)) for row in result.fetchall()]

        execution_time_ms = round((time.time() - start_time) * 1000, 2)
        logger.info(f"Successfully executed query in {execution_time_ms}ms. Returned {len(rows)} rows.")
        return rows, execution_time_ms, ""

    except Exception as e:
        execution_time_ms = round((time.time() - start_time) * 1000, 2)
        logger.error(f"SQL execution error ({execution_time_ms}ms): {e}")
        return [], execution_time_ms, f"Database Execution Error: {str(e)}"
