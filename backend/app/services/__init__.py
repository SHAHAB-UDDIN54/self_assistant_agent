"""Business services package for Self Assistant Agent."""

from backend.app.services.chat_service import (
    build_conversation_history,
    send_chat_message,
)
from backend.app.services.conversation_service import (
    create_conversation,
    delete_conversation,
    get_conversation_by_id,
    list_conversations_for_user,
    update_conversation_title,
)
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
    NotFoundError,
)
from backend.app.services.llm_service import (
    DEFAULT_ASSISTANT_INSTRUCTIONS,
    GroqLLMService,
    LLMMessage,
    LLMService,
    get_llm_service,
)
from backend.app.services.message_service import (
    create_user_message,
    list_conversation_messages,
)
from backend.app.services.user_service import (
    bootstrap_owner,
    get_existing_owner,
    get_user_by_id,
)

__all__ = [
    "DEFAULT_ASSISTANT_INSTRUCTIONS",
    "GroqLLMService",
    "LLMMessage",
    "LLMProviderError",
    "LLMService",
    "LLMServiceUnavailableError",
    "NotFoundError",
    "bootstrap_owner",
    "build_conversation_history",
    "create_conversation",
    "create_user_message",
    "delete_conversation",
    "get_conversation_by_id",
    "get_existing_owner",
    "get_llm_service",
    "get_user_by_id",
    "list_conversation_messages",
    "list_conversations_for_user",
    "send_chat_message",
    "update_conversation_title",
]
