from app.config.settings import get_settings
from app.utils.logger import logger


def can_retry(current_retry_count: int) -> bool:
    """Checks if the query generation can be retried within the configured limit."""
    settings = get_settings()
    return current_retry_count < settings.max_sql_retries


def build_retry_feedback(original_sql: str, error_message: str, current_retry: int) -> str:
    """Formats feedback instructions for the LLM generator node on retries."""
    settings = get_settings()
    logger.info(f"Building retry feedback for attempt {current_retry + 1}/{settings.max_sql_retries}")
    return (
        f"Attempt {current_retry + 1} failed SQL validation.\n"
        f"Previously generated SQL:\n{original_sql}\n\n"
        f"Validation Error:\n{error_message}\n\n"
        f"Instruction: Please fix the error above and output ONLY valid PostgreSQL SELECT query without markdown or code fences."
    )
