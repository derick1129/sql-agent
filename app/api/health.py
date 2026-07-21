from fastapi import APIRouter, status
from pydantic import BaseModel
from app.database.engine import check_db_connection
from app.config.settings import get_settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    database_connected: bool
    version: str = "1.0.0"


@router.get("/health", response_model=HealthResponse, status_code=status.HTTP_200_OK)
def health_check() -> HealthResponse:
    """Returns application health status and database connectivity check."""
    db_connected = check_db_connection()
    overall_status = "healthy" if db_connected else "degraded"
    return HealthResponse(
        status=overall_status,
        database_connected=db_connected
    )
