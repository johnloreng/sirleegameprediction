"""Server-side client for football-data.org API v4."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://api.football-data.org/v4"


@dataclass
class FootballDataError(Exception):
    """Safe provider error; never includes request headers or token values."""

    message: str
    status_code: int = 502
    retry_after: str | None = None

    def __str__(self) -> str:
        return self.message


class FootballDataClient:
    """Async adapter; the API token is attached only to server-side requests."""

    def __init__(
        self,
        token: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if not token.strip():
            raise ValueError("A football-data.org API token is required")
        self._token = token.strip()
        self._base_url = base_url.rstrip("/")
        self._timeout = httpx.Timeout(timeout_seconds, connect=min(timeout_seconds, 5.0))
        self._transport = transport

    async def get(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        path = resource.lstrip("/")
        try:
            async with httpx.AsyncClient(
                base_url=f"{self._base_url}/",
                timeout=self._timeout,
                transport=self._transport,
                headers={"X-Auth-Token": self._token, "Accept": "application/json"},
            ) as client:
                response = await client.get(path, params=params)
        except httpx.TimeoutException as exc:
            raise FootballDataError("Football data provider timed out", 504) from exc
        except httpx.RequestError as exc:
            raise FootballDataError("Football data provider is unreachable", 502) from exc
        if response.status_code in (401, 403):
            raise FootballDataError(
                "Football data provider rejected the configured credentials or access plan", 502
            )
        if response.status_code == 404:
            raise FootballDataError("The requested football data resource was not found", 404)
        if response.status_code == 429:
            raise FootballDataError(
                "Football data provider rate limit reached",
                429,
                response.headers.get("Retry-After")
                or response.headers.get("X-RequestCounter-Reset"),
            )
        if response.status_code >= 500:
            raise FootballDataError("Football data provider is temporarily unavailable", 502)
        if response.is_error:
            raise FootballDataError("Football data provider returned an unexpected response", 502)
        try:
            payload = response.json()
        except ValueError as exc:
            raise FootballDataError("Football data provider returned invalid JSON", 502) from exc
        if not isinstance(payload, dict):
            raise FootballDataError("Football data provider returned an unexpected payload", 502)
        return payload
