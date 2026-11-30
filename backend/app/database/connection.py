"""PostgreSQL connection, engine management, and connectivity checks."""

import logging

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from backend.app.config import Settings, get_settings

logger = logging.getLogger(__name__)

_engine: Engine | None = None


def build_database_url(app_settings: Settings | None = None) -> URL:
    """Build the SQLAlchemy PostgreSQL URL safely from application settings."""
    active_settings = app_settings or get_settings()
    return active_settings.get_database_url()


def create_db_engine(app_settings: Settings | None = None) -> Engine:
    """Create a configured synchronous SQLAlchemy Engine without connecting eagerly."""
    database_url = build_database_url(app_settings)
    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        echo=False,
        connect_args={"connect_timeout": 3},
    )


def get_engine() -> Engine:
    """Lazily create and return the shared SQLAlchemy Engine."""
    global _engine
    if _engine is None:
        _engine = create_db_engine()
    return _engine


def dispose_engine() -> None:
    """Dispose the cached SQLAlchemy Engine if initialized."""
    global _engine
    if _engine is not None:
        _engine.dispose()
        _engine = None


def check_database_connection(db_engine: Engine | None = None) -> bool:
    """Verify PostgreSQL connectivity with a lightweight SELECT 1 query."""
    target_engine = db_engine or get_engine()
    try:
        with target_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        logger.warning("Database connectivity check failed.")
        return False
