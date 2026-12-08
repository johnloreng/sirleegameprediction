"""Map football-data.org v4 payloads to SirLee response schemas."""

from typing import Any

from backend.app.modules.football_data.schemas import (
    CompetitionListOut,
    CompetitionOut,
    MatchListOut,
    MatchOut,
    MatchScore,
    TeamSummary,
)


def map_competitions(payload: dict[str, Any]) -> CompetitionListOut:
    rows = payload.get("competitions", [])
    if not isinstance(rows, list):
        raise ValueError("Invalid competitions payload")
    items = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), int) or not row.get("name"):
            continue
        area, season = row.get("area") or {}, row.get("currentSeason") or {}
        items.append(
            CompetitionOut(
                id=row["id"],
                name=row["name"],
                code=row.get("code"),
                type=row.get("type"),
                area_name=area.get("name"),
                area_code=area.get("code"),
                emblem=row.get("emblem"),
                current_season_start=season.get("startDate"),
                current_season_end=season.get("endDate"),
            )
        )
    return CompetitionListOut(count=len(items), competitions=items)


def map_matches(payload: dict[str, Any]) -> MatchListOut:
    rows = payload.get("matches", [])
    if not isinstance(rows, list):
        raise ValueError("Invalid matches payload")
    items = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), int):
            continue
        home, away = row.get("homeTeam") or {}, row.get("awayTeam") or {}
        competition, season = row.get("competition") or {}, row.get("season") or {}
        score = (row.get("score") or {}).get("fullTime") or {}
        if (
            not row.get("utcDate")
            or not row.get("status")
            or not isinstance(home, dict)
            or not isinstance(away, dict)
        ):
            continue
        items.append(
            MatchOut(
                id=row["id"],
                utc_date=row["utcDate"],
                status=row["status"],
                matchday=row.get("matchday"),
                stage=row.get("stage"),
                competition_code=competition.get("code"),
                competition_name=competition.get("name"),
                season_start=season.get("startDate"),
                season_end=season.get("endDate"),
                home_team=TeamSummary(
                    id=home.get("id"),
                    name=home.get("name"),
                    short_name=home.get("shortName"),
                    tla=home.get("tla"),
                    crest=home.get("crest"),
                ),
                away_team=TeamSummary(
                    id=away.get("id"),
                    name=away.get("name"),
                    short_name=away.get("shortName"),
                    tla=away.get("tla"),
                    crest=away.get("crest"),
                ),
                full_time_score=MatchScore(home=score.get("home"), away=score.get("away")),
            )
        )
    result_set = payload.get("resultSet") or {}
    return MatchListOut(count=result_set.get("count", len(items)), matches=items)
