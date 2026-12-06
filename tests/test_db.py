from backend.app.db import database_is_ready


def test_database_readiness_rejects_missing_url() -> None:
    assert database_is_ready(None) is False


def test_database_readiness_executes_query_against_sqlite() -> None:
    assert database_is_ready("sqlite+pysqlite:///:memory:") is True


def test_database_readiness_fails_closed_for_invalid_url() -> None:
    assert database_is_ready("not-a-valid-database-url") is False
