from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SirLee Game Prediction API"
    app_env: str = "development"
    app_secret_key: SecretStr = SecretStr("unsafe-development-key-change-me")
    database_url: str = (
        "postgresql+psycopg://sirlee:sirlee@localhost:5432/sirlee_game_prediction"
    )
    frontend_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
