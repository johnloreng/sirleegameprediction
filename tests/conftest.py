import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        app_name="SirLee Test API",
        app_env="test",
        cors_origins="http://localhost:3000",
        database_url=None,
    )


@pytest.fixture
def client(test_settings: Settings) -> TestClient:
    return TestClient(create_app(test_settings))
