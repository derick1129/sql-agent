from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from app.agent.graph import sql_agent_graph
from app.utils.logger import logger

router = APIRouter(tags=["Chat"])


class ChatRequest(BaseModel):
    message: str = Field(..., description="Natural language question to ask the database", json_schema_extra={"example": "What were Q2 sales?"})
    session_id: Optional[str] = Field(default="default_session", description="Session identifier for short-term memory")


class ChatResponse(BaseModel):
    answer: str = Field(..., description="Human-friendly natural language response")


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """Executes the SQL Agent workflow for a user question and returns a natural language answer."""
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty.")

    session_id = request.session_id or "default_session"
    logger.info(f"Received /chat request for session '{session_id}': {request.message}")

    try:
        initial_state = {
            "session_id": session_id,
            "user_question": request.message,
            "retry_count": 0,
            "retry_feedback": ""
        }

        # Invoke LangGraph SQL Agent workflow
        final_state = await sql_agent_graph.ainvoke(initial_state)
        answer = final_state.get("final_answer", "Sorry, I could not generate an answer for your query.")

        return ChatResponse(answer=answer)

    except Exception as e:
        logger.error(f"Error processing /chat request: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your query. Please try again."
        )
