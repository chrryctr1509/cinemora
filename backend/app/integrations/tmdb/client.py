import logging
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.exceptions import (
    NotFoundError,
    TMDBAuthError,
    TMDBError,
    TMDBRateLimitError,
    TMDBTimeoutError,
)

logger = logging.getLogger("cinemora")


class TMDBClient:
    """HTTP client for TMDB v3. One pooled AsyncClient is shared for the process."""

    def __init__(self, token: str, base_url: str, timeout: float = 10.0):
        self._token = token
        self._http = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            limits=httpx.Limits(max_connections=50, max_keepalive_connections=20),
            headers={"Accept": "application/json"},
        )

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not self._token:
            raise TMDBAuthError("TMDB access token is not configured")
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        try:
            resp = await self._http.get(
                path, params=clean, headers={"Authorization": f"Bearer {self._token}"}
            )
        except httpx.TimeoutException as exc:
            raise TMDBTimeoutError() from exc
        except httpx.HTTPError as exc:
            logger.error("TMDB transport error: %s", type(exc).__name__)
            raise TMDBError() from exc

        if resp.status_code == 200:
            return resp.json()
        if resp.status_code == 401:
            raise TMDBAuthError()
        if resp.status_code == 404:
            raise NotFoundError("The requested resource was not found")
        if resp.status_code == 429:
            raise TMDBRateLimitError()
        logger.error("TMDB returned HTTP %s for %s", resp.status_code, path)
        raise TMDBError()

    async def aclose(self) -> None:
        await self._http.aclose()


_client: TMDBClient | None = None


def get_tmdb_client() -> TMDBClient:
    global _client
    if _client is None:
        s = get_settings()
        _client = TMDBClient(s.tmdb_access_token, s.tmdb_base_url, s.tmdb_timeout_seconds)
    return _client
