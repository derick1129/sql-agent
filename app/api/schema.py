from fastapi import APIRouter, status
from pydantic import BaseModel
from typing import Dict, Any, List
from app.tools.schema_tool import get_database_schema

router = APIRouter(tags=["Schema"])


class SchemaResponse(BaseModel):
    table_names: List[str]
    tables: Dict[str, Any]


@router.get("/schema", response_model=SchemaResponse, status_code=status.HTTP_200_OK)
def get_schema() -> SchemaResponse:
    """Returns the discovered PostgreSQL database schema structure."""
    schema_info = get_database_schema()
    return SchemaResponse(
        table_names=schema_info.get("table_names", []),
        tables=schema_info.get("tables", {})
    )
