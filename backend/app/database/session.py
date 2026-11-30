"""SQLAlchemy synchronous session factory and FastAPI dependency."""

from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from backend.app.database.connection import get_engine

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_session_factory() -> sessionmaker[Session]:
    """Return a session factory lazily bound to the application Engine."""
    SessionLocal.configure(bind=get_engine())
    return SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Provide a scoped database session and ensure cleanup after request completion."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
