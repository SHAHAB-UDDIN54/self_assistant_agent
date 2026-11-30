"""FastAPI application entrypoint for Self Assistant Agent."""

import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from backend.app.api.routes import (
    chat_router,
    conversations_router,
    health_router,
    messages_router,
    users_router,
)
from backend.app.config import Settings, get_settings
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
    NotFoundError,
)

logger = logging.getLogger(__name__)


class RootResponse(BaseModel):
    """Schema for the root status endpoint."""

    app: str
    status: str
    version: str
    environment: str
    docs_url: str


def create_app(app_settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    active_settings = app_settings or get_settings()

    application = FastAPI(
        title=active_settings.app_name,
        description=(
            "Permission-based personal AI companion and digital executive assistant "
            "backend."
        ),
        version=active_settings.app_version,
        debug=active_settings.app_debug,
    )

    @application.exception_handler(NotFoundError)
    def handle_not_found_error(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": f"{exc.entity} not found."},
        )

    @application.exception_handler(LLMServiceUnavailableError)
    def handle_llm_unavailable_error(
        _request: Request,
        _exc: LLMServiceUnavailableError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "AI service is currently unavailable."},
        )

    @application.exception_handler(LLMProviderError)
    def handle_llm_provider_error(
        _request: Request,
        _exc: LLMProviderError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={"detail": "AI provider failed to generate a response."},
        )

    @application.exception_handler(SQLAlchemyError)
    def handle_database_error(_request: Request, _exc: SQLAlchemyError) -> JSONResponse:
        logger.error("Unhandled database error during API request.")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An internal database error occurred."},
        )

    @application.get(
        "/",
        tags=["Root"],
        summary="Application root status",
        response_model=RootResponse,
    )
    def read_root() -> RootResponse:
        """Return basic application metadata and running status."""
        return RootResponse(
            app=active_settings.app_name,
            status="running",
            version=active_settings.app_version,
            environment=active_settings.app_env,
            docs_url="/docs",
        )

    application.include_router(health_router, prefix=active_settings.api_prefix)
    application.include_router(users_router, prefix=active_settings.api_prefix)
    application.include_router(conversations_router, prefix=active_settings.api_prefix)
    application.include_router(messages_router, prefix=active_settings.api_prefix)
    application.include_router(chat_router, prefix=active_settings.api_prefix)
    return application


app = create_app()
