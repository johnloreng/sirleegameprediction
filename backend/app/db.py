from functools import lru_cache
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models and Alembic metadata."""


@lru_cache(maxsize=4)
def get_engine(database_url: str) -> Engine:
    """Return a reusable SQLAlchemy engine for the configured database URL."""
    return create_engine(database_url, pool_pre_ping=True)


def get_db_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a short-lived database session."""
    from backend.app.core.config import get_settings

    database_url = get_settings().database_url
    if not database_url:
        raise RuntimeError("DATABASE_URL must be configured before using database routes")

    session_factory = sessionmaker(
        bind=get_engine(database_url),
        autoflush=False,
        expire_on_commit=False,
    )
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def database_is_ready(database_url: str | None) -> bool:
    """Return False for missing/unreachable databases without exposing connection details."""
    if not database_url:
        return False
    try:
        with get_engine(database_url).connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except (SQLAlchemyError, ValueError):
        return False
