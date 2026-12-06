from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def database_is_ready(database_url: str | None) -> bool:
    """Return False for missing/unreachable databases without exposing connection details."""
    if not database_url:
        return False

    engine = None
    try:
        engine = create_engine(database_url, pool_pre_ping=True)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except (SQLAlchemyError, ValueError):
        return False
    finally:
        if engine is not None:
            engine.dispose()
