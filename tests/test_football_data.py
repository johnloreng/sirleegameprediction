import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.api.football_data import router
from backend.app.core.config import Settings
from backend.app.modules.football_data.client import FootballDataClient, FootballDataError
from backend.app.modules.football_data.service import map_competitions, map_matches

COMPETITIONS = {
    "competitions": [
        {
            "id": 2021,
            "name": "Premier League",
            "code": "PL",
            "type": "LEAGUE",
            "area": {"name": "England", "code": "ENG"},
            "currentSeason": {"startDate": "2026-08-01", "endDate": "2027-05-31"},
        }
    ]
}
MATCHES = {
    "resultSet": {"count": 1},
    "matches": [
        {
            "id": 999,
            "utcDate": "2026-12-10T19:00:00Z",
            "status": "SCHEDULED",
            "matchday": 15,
            "competition": {"code": "PL", "name": "Premier League"},
            "season": {"startDate": "2026-08-01", "endDate": "2027-05-31"},
            "homeTeam": {"id": 1, "name": "Home FC", "shortName": "Home", "tla": "HOM"},
            "awayTeam": {"id": 2, "name": "Away FC", "shortName": "Away", "tla": "AWY"},
            "score": {"fullTime": {"home": None, "away": None}},
        }
    ],
}


def test_competition_mapping_is_provider_neutral():
    result = map_competitions(COMPETITIONS)
    assert result.count == 1 and result.competitions[0].area_code == "ENG"


def test_match_mapping_preserves_unknown_score_as_none():
    result = map_matches(MATCHES)
    assert result.count == 1 and result.matches[0].home_team.name == "Home FC"
    assert result.matches[0].full_time_score.home is None


@pytest.mark.asyncio
async def test_client_sends_token_only_as_auth_header():
    seen = {}

    async def handler(request: httpx.Request):
        seen["token"] = request.headers.get("X-Auth-Token")
        return httpx.Response(200, json=COMPETITIONS)

    client = FootballDataClient("test-secret-token", transport=httpx.MockTransport(handler))
    await client.get("competitions")
    assert seen["token"] == "test-secret-token"


@pytest.mark.asyncio
async def test_client_translates_rate_limit_without_exposing_token():
    async def handler(request: httpx.Request):
        return httpx.Response(429, headers={"Retry-After": "30"}, json={"message": "limited"})

    client = FootballDataClient("test-secret-token", transport=httpx.MockTransport(handler))
    with pytest.raises(FootballDataError) as error:
        await client.get("matches")
    assert error.value.status_code == 429 and error.value.retry_after == "30"
    assert "test-secret-token" not in str(error.value)


def test_matches_rejects_reversed_date_range():
    app = FastAPI()
    app.state.settings = Settings(football_data_api_token="test-token")
    app.include_router(router)
    response = TestClient(app).get("/api/v1/matches?dateFrom=2026-12-20&dateTo=2026-12-01")
    assert response.status_code == 422
