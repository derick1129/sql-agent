from typing import Set, Tuple
import sqlglot.expressions as exp
from app.utils.logger import logger

FORBIDDEN_SYSTEM_SCHEMAS = {"pg_catalog", "information_schema", "sys"}


def validate_table_permissions(extracted_tables: Set[str], allowed_tables: Set[str]) -> Tuple[bool, str]:
    """Validates that all tables referenced in the query belong to the set of allowed database tables.

    Returns:
        (is_valid, error_message)
    """
    if not allowed_tables:
        # If no schema was discovered yet, allow table check to pass with a log
        logger.warning("Allowed tables list is empty; skipping table permission validation.")
        return True, ""

    allowed_lowercase = {t.lower() for t in allowed_tables}
    unauthorized_tables = extracted_tables - allowed_lowercase

    if unauthorized_tables:
        table_list = ", ".join(sorted(unauthorized_tables))
        return False, f"Unauthorized table(s) requested: [{table_list}]. Only existing database tables are allowed: {sorted(allowed_lowercase)}"

    return True, ""


def validate_schema_permissions(expression: exp.Expression) -> Tuple[bool, str]:
    """Ensures queries do not access internal system schemas like pg_catalog or information_schema."""
    if expression is None:
        return True, ""

    for table_node in expression.find_all(exp.Table):
        db_schema = table_node.db.lower() if table_node.db else ""
        if db_schema in FORBIDDEN_SYSTEM_SCHEMAS:
            return False, f"Access to system schema '{db_schema}' is strictly prohibited."

    return True, ""
