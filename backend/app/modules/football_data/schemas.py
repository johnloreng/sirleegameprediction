"""Provider-neutral response schemas used by SirLee's public API."""

from pydantic import BaseModel


class CompetitionOut(BaseModel):
    id: int
    name: str
    code: str | None = None
    type: str | None = None
    area_name: str | None = None
    area_code: str | None = None
    emblem: str | None = None
    current_season_start: str | None = None
    current_season_end: str | None = None


class CompetitionListOut(BaseModel):
    count: int
    competitions: list[CompetitionOut]
    source: str = "football-data.org"


class TeamSummary(BaseModel):
    id: int | None = None
    name: str | None = None
    short_name: str | None = None
    tla: str | None = None
    crest: str | None = None


class MatchScore(BaseModel):
    home: int | None = None
    away: int | None = None


class MatchOut(BaseModel):
    id: int
    utc_date: str
    status: str
    matchday: int | None = None
    stage: str | None = None
    competition_code: str | None = None
    competition_name: str | None = None
    season_start: str | None = None
    season_end: str | None = None
    home_team: TeamSummary
    away_team: TeamSummary
    full_time_score: MatchScore


class MatchListOut(BaseModel):
    count: int
    matches: list[MatchOut]
    source: str = "football-data.org"
    data_updated_at: str | None = None
    stale: bool = False
