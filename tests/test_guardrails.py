import pytest
from app.tools.validator import validate_sql_query, clean_sql_string
from app.guardrails.parser import parse_and_validate_ast


def test_clean_sql_string():
    raw = "```sql\nSELECT * FROM sales;\n```"
    assert clean_sql_string(raw) == "SELECT * FROM sales;"


def test_valid_select_query():
    sql = "SELECT units, quarter FROM sales WHERE quarter = 'Q2'"
    allowed_tables = {"sales"}
    is_valid, error, sanitized = validate_sql_query(sql, allowed_tables=allowed_tables)
    assert is_valid is True
    assert error == ""
    assert "LIMIT 100" in sanitized


def test_automatic_limit_enforcement():
    sql = "SELECT * FROM users"
    is_valid, error, sanitized = validate_sql_query(sql, max_limit=50)
    assert is_valid is True
    assert "LIMIT 50" in sanitized


def test_reject_drop_table():
    sql = "DROP TABLE sales"
    is_valid, error, sanitized = validate_sql_query(sql)
    assert is_valid is False
    assert "Only SELECT statements are permitted" in error or "Forbidden" in error


def test_reject_delete_statement():
    sql = "DELETE FROM sales WHERE id = 1"
    is_valid, error, sanitized = validate_sql_query(sql)
    assert is_valid is False
    assert "Only SELECT statements are permitted" in error or "Forbidden" in error


def test_reject_update_statement():
    sql = "UPDATE sales SET units = 0"
    is_valid, error, sanitized = validate_sql_query(sql)
    assert is_valid is False
    assert "Only SELECT statements are permitted" in error or "Forbidden" in error


def test_reject_insert_statement():
    sql = "INSERT INTO sales (units) VALUES (100)"
    is_valid, error, sanitized = validate_sql_query(sql)
    assert is_valid is False
    assert "Only SELECT statements are permitted" in error or "Forbidden" in error


def test_reject_unauthorized_table():
    sql = "SELECT * FROM passwords"
    allowed_tables = {"sales", "users", "products"}
    is_valid, error, sanitized = validate_sql_query(sql, allowed_tables=allowed_tables)
    assert is_valid is False
    assert "Unauthorized table" in error


def test_reject_system_schema_access():
    sql = "SELECT * FROM pg_catalog.pg_tables"
    is_valid, error, sanitized = validate_sql_query(sql)
    assert is_valid is False
    assert "system schema" in error
