"""AI chat API route for sending messages and persisting assistant replies."""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.schemas.message import MessageResponse
from backend.app.services.chat_service import send_chat_message
from backend.app.services.llm_service import LLMService, get_llm_service

router = APIRouter(prefix="/conversations/{conversation_id}/chat", tags=["Chat"])


@router.post(
    "",
    summary="Send a chat message and generate an AI response",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"},
        status.HTTP_502_BAD_GATEWAY: {"description": "Upstream AI provider error"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": "AI service is unconfigured or unavailable"
        },
    },
)
def chat_with_assistant(
    conversation_id: UUID,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service),
) -> ChatResponse:
    """Persist user message, invoke configured LLM, and persist assistant reply."""
    conv_id, user_message, assistant_message = send_chat_message(
        db,
        conversation_id,
        payload,
        llm_service=llm_service,
    )
    return ChatResponse(
        conversation_id=conv_id,
        user_message=MessageResponse.model_validate(user_message),
        assistant_message=MessageResponse.model_validate(assistant_message),
    )
