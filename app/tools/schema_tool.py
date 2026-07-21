from typing import Dict, Any, List
from sqlalchemy import inspect
from app.database.engine import get_engine
from app.utils.logger import logger


def get_database_schema() -> Dict[str, Any]:
    """Inspects the connected PostgreSQL database and returns structured schema info."""
    engine = get_engine()
    try:
        inspector = inspect(engine)
        schema_info: Dict[str, Any] = {
            "tables": {},
            "table_names": []
        }

        table_names = inspector.get_table_names()
        schema_info["table_names"] = table_names

        for table_name in table_names:
            columns = inspector.get_columns(table_name)
            foreign_keys = inspector.get_foreign_keys(table_name)
            pk_constraint = inspector.get_pk_constraint(table_name)
            primary_keys = pk_constraint.get("constrained_columns", []) if pk_constraint else []

            col_details = []
            for col in columns:
                col_details.append({
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True),
                    "is_primary_key": col["name"] in primary_keys
                })

            schema_info["tables"][table_name] = {
                "columns": col_details,
                "foreign_keys": foreign_keys
            }

        return schema_info
    except Exception as e:
        logger.error(f"Error inspecting database schema: {e}")
        return {"tables": {}, "table_names": [], "error": str(e)}


def format_schema_for_prompt(schema_info: Dict[str, Any]) -> str:
    """Formats schema info into readable DDL string for LLM prompt context."""
    tables = schema_info.get("tables", {})
    if not tables:
        return "Database Schema: No tables found or error retrieving schema."

    formatted_lines = ["Database Schema DDL:\n"]

    for table_name, details in tables.items():
        formatted_lines.append(f"CREATE TABLE {table_name} (")
        col_strings = []
        for col in details.get("columns", []):
            pk_str = " PRIMARY KEY" if col.get("is_primary_key") else ""
            null_str = "" if col.get("nullable") else " NOT NULL"
            col_strings.append(f"  {col['name']} {col['type']}{pk_str}{null_str}")
        
        # Add foreign key representations if present
        for fk in details.get("foreign_keys", []):
            constrained = ", ".join(fk.get("constrained_columns", []))
            referred = ", ".join(fk.get("referred_columns", []))
            ref_table = fk.get("referred_table", "")
            if constrained and ref_table and referred:
                col_strings.append(f"  FOREIGN KEY ({constrained}) REFERENCES {ref_table}({referred})")

        formatted_lines.append(",\n".join(col_strings))
        formatted_lines.append(");\n")

    return "\n".join(formatted_lines)
