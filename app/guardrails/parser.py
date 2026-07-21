import sqlglot
import sqlglot.expressions as exp
from typing import Tuple, List, Set
from app.utils.logger import logger

FORBIDDEN_KEYWORDS = {"DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"}
FORBIDDEN_AST_NODES = (
    exp.Drop,
    exp.Delete,
    exp.Update,
    exp.Insert,
    exp.Alter,
    exp.Create,
)


def parse_and_validate_ast(sql_query: str) -> Tuple[bool, str, exp.Expression | None]:
    """Parses SQL query using sqlglot and enforces read-only (SELECT-only) query AST rules.

    Returns:
        (is_valid, error_message, parsed_ast_expression)
    """
    cleaned_sql = sql_query.strip().rstrip(";")
    if not cleaned_sql:
        return False, "SQL query is empty.", None

    try:
        # Parse query using PostgreSQL dialect
        expression = sqlglot.parse_one(cleaned_sql, read="postgres")
    except Exception as e:
        logger.warning(f"SQL parsing failed: {e}")
        return False, f"SQL Syntax Error: {str(e)}", None

    if expression is None:
        return False, "Failed to parse SQL query structure.", None

    # Enforce top-level SELECT statement
    if not isinstance(expression, exp.Select):
        return False, f"Forbidden statement type. Only SELECT statements are permitted, but got {type(expression).__name__}.", expression

    # Check for forbidden AST nodes anywhere in the query (including subqueries or CTEs)
    for node in expression.walk():
        node_name = type(node).__name__.upper()
        if isinstance(node, FORBIDDEN_AST_NODES) or "TRUNCATE" in node_name:
            return False, f"Forbidden SQL operation detected: {type(node).__name__}.", expression

    # Keyword check fallback
    sql_uppercase = cleaned_sql.upper()
    for kw in FORBIDDEN_KEYWORDS:
        # Simple string search as extra safeguard against obfuscated SQL
        if f" {kw} " in f" {sql_uppercase} ":
            return False, f"Forbidden keyword detected in query: {kw}", expression

    return True, "", expression


def extract_tables_from_ast(expression: exp.Expression) -> Set[str]:
    """Extracts all table names referenced in the query AST."""
    tables = set()
    for table_node in expression.find_all(exp.Table):
        table_name = table_node.name.strip('"').strip("'").lower()
        if table_name:
            tables.add(table_name)
    return tables
