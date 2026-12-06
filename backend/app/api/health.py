from fastapi import APIRouter, HTTPException, Request, status

from backend.app.db import database_is_ready

router = APIRouter(tags=["system"])


@router.get("/health", summary="Liveness check")
def health_check() -> dict[str, str]:
    """Confirm that the API process is running."""
    return {"status": "ok", "service": "sirlee-api", "version": "0.1.0"}


@router.get("/ready", summary="Readiness check")
def readiness_check(request: Request) -> dict[str, str]:
    """Confirm that required infrastructure is configured and reachable."""
    settings = request.app.state.settings
    if not database_is_ready(settings.database_url):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "not_ready", "database": "unavailable"},
        )
    return {"status": "ready", "database": "connected"}
