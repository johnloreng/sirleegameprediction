"""Read-only football data endpoints backed by football-data.org."""

from datetime import date

from fastapi import APIRouter, HTTPException, Query, Request, status

from backend.app.core.config import Settings
from backend.app.modules.football_data.client import FootballDataClient, FootballDataError
from backend.app.modules.football_data.schemas import CompetitionListOut, MatchListOut
from backend.app.modules.football_data.service import map_competitions, map_matches

router = APIRouter(prefix="/api/v1", tags=["football data"])


def _client(request: Request) -> FootballDataClient:
    settings: Settings = request.app.state.settings
    if not settings.football_data_api_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Football data provider is not configured",
        )
    return FootballDataClient(
        token=settings.football_data_api_token,
        base_url=settings.football_data_base_url,
        timeout_seconds=settings.football_data_timeout_seconds,
    )


def _provider_error(error: FootballDataError) -> HTTPException:
    headers = {"Retry-After": error.retry_after} if error.retry_after else None
    return HTTPException(status_code=error.status_code, detail=error.message, headers=headers)


@router.get("/competitions", response_model=CompetitionListOut)
async def list_competitions(request: Request) -> CompetitionListOut:
    """List competitions visible to the configured provider account and plan."""
    try:
        return map_competitions(await _client(request).get("competitions"))
    except FootballDataError as error:
        raise _provider_error(error) from error
    except ValueError as error:
        raise HTTPException(
            status_code=502, detail="Invalid football data provider payload"
        ) from error


@router.get("/matches", response_model=MatchListOut)
async def list_matches(
    request: Request,
    date_from: date | None = Query(default=None, alias="dateFrom"),
    date_to: date | None = Query(default=None, alias="dateTo"),
    competitions: str | None = Query(default=None, min_length=2, max_length=100),
    match_status: str | None = Query(default=None, alias="status", max_length=20),
) -> MatchListOut:
    """List matches using provider-supported date, competition and status filters."""
    if date_from and date_to and date_to < date_from:
        raise HTTPException(status_code=422, detail="dateTo must be on or after dateFrom")
    params: dict[str, str] = {}
    if date_from:
        params["dateFrom"] = date_from.isoformat()
    if date_to:
        params["dateTo"] = date_to.isoformat()
    if competitions:
        params["competitions"] = competitions
    if match_status:
        allowed = {
            "SCHEDULED",
            "LIVE",
            "IN_PLAY",
            "PAUSED",
            "FINISHED",
            "POSTPONED",
            "SUSPENDED",
            "CANCELLED",
        }
        if match_status.upper() not in allowed:
            raise HTTPException(status_code=422, detail="Unsupported match status")
        params["status"] = match_status.upper()
    try:
        return map_matches(await _client(request).get("matches", params=params))
    except FootballDataError as error:
        raise _provider_error(error) from error
    except ValueError as error:
        raise HTTPException(
            status_code=502, detail="Invalid football data provider payload"
        ) from error
