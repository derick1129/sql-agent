from fastapi import APIRouter, Query, status
from pydantic import BaseModel
from typing import List, Dict
from app.memory.short_term import memory_manager
from app.utils.logger import logger

router = APIRouter(tags=["History"])


class MessageModel(BaseModel):
    role: str
    content: str


class HistoryResponse(BaseModel):
    session_id: str
    history: List[MessageModel]


class ClearHistoryResponse(BaseModel):
    message: str


@router.get("/history", response_model=HistoryResponse, status_code=status.HTTP_200_OK)
def get_history(session_id: str = Query(default="default_session", description="Session ID")) -> HistoryResponse:
    """Returns the short-term conversation history for a given session."""
    history_data = memory_manager.get_history(session_id)
    return HistoryResponse(
        session_id=session_id,
        history=[MessageModel(**msg) for msg in history_data]
    )


@router.delete("/history", response_model=ClearHistoryResponse, status_code=status.HTTP_200_OK)
def clear_history(session_id: str = Query(default="default_session", description="Session ID")) -> ClearHistoryResponse:
    """Clears short-term conversation memory for a given session."""
    memory_manager.clear_history(session_id)
    logger.info(f"Cleared conversation history via API for session '{session_id}'")
    return ClearHistoryResponse(message="History cleared successfully.")
