"""Health-check endpoints for the Self Assistant Agent backend and database."""

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from backend.app.database.connection import check_database_connection

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Schema for basic backend liveness status."""

    status: str
    service: str


class DatabaseHealthResponse(BaseModel):
    """Schema for database connectivity readiness status."""

    status: str
    database: str


@router.get(
    "/health",
    summary="Backend health check",
    response_model=HealthResponse,
)
def health_check() -> HealthResponse:
    """Return basic application liveness without asserting unimplemented dependencies."""
    return HealthResponse(
        status="healthy",
        service="self-assistant-agent-backend",
    )


@router.get(
    "/health/database",
    summary="Database connectivity health check",
    response_model=DatabaseHealthResponse,
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": DatabaseHealthResponse,
            "description": "Database is unreachable",
        }
    },
)
def database_health_check() -> DatabaseHealthResponse | JSONResponse:
    """Verify live PostgreSQL connectivity via a lightweight SELECT 1 query."""
    if check_database_connection():
        return DatabaseHealthResponse(
            status="healthy",
            database="connected",
        )

    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=DatabaseHealthResponse(
            status="unhealthy",
            database="disconnected",
        ).model_dump(),
    )
