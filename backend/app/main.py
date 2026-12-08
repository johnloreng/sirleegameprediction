from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.football_data import router as football_data_router
from backend.app.api.health import router as health_router
from backend.app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the API application with explicit, environment-driven settings."""
    config = settings or get_settings()
    is_development = config.app_env.lower() == "development"
    application = FastAPI(
        title=config.app_name,
        version="0.2.0",
        docs_url="/docs" if is_development else None,
        redoc_url="/redoc" if is_development else None,
        openapi_url="/openapi.json" if is_development else None,
    )
    application.state.settings = config
    application.add_middleware(
        CORSMiddleware,
        allow_origins=config.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )
    application.include_router(health_router)
    application.include_router(football_data_router)
    return application


app = create_app()
