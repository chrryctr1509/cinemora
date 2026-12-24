import logging
import time
from typing import Any

import httpx

from app.core.exceptions import (
    NotFoundError,
    YanzAuthError,
    YanzError,
    YanzRateLimitError,
    YanzTimeoutError,
)

logger = logging.getLogger("cinemora")

_BACKOFF_SECONDS = 60


class YanzClient:
    """HTTP client for the Yanz film metadata API (free plan: 50 requests/day)."""

    def __init__(self, api_key: str, base_url: str, timeout: float = 10.0):
        self._key = api_key
        self._http = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            # Header, not query string: keeps the key out of URLs and access logs.
            headers={"Accept": "application/json", "x-api-key": api_key},
        )
        self._limited_until = 0.0

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not self._key:
            raise YanzAuthError("Yanz API key is not configured")
        if time.monotonic() < self._limited_until:
            raise YanzRateLimitError()
        try:
            resp = await self._http.get(path, params=params)
        except httpx.TimeoutException as exc:
            raise YanzTimeoutError() from exc
        except httpx.HTTPError as exc:
            logger.error("Yanz transport error: %s", type(exc).__name__)
            raise YanzError() from exc

        if resp.status_code == 404:
            raise NotFoundError("The requested title was not found")
        if resp.status_code in (401, 403):
            raise YanzAuthError()
        if resp.status_code == 429:
            pause = self._retry_after(resp)
            self._limited_until = time.monotonic() + pause
            logger.warning("Yanz limit reached, pausing requests for %ds", pause)
            raise YanzRateLimitError()
        try:
            body = resp.json() if resp.status_code == 200 else None
        except ValueError:
            body = None
        result = body.get("result") if isinstance(body, dict) and body.get("status") else None
        if not isinstance(result, dict):
            logger.error("Unusable Yanz response (HTTP %s) for %s", resp.status_code, path)
            raise YanzError()
        return result

    @staticmethod
    def _retry_after(resp: httpx.Response) -> int:
        reset = resp.headers.get("x-quota-reset", "")
        if resp.headers.get("x-quota-remaining") == "0" and reset.isdigit():
            return min(max(int(reset), _BACKOFF_SECONDS), 86400)
        return _BACKOFF_SECONDS

    async def aclose(self) -> None:
        await self._http.aclose()
