import asyncio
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

# Yanz also answers 429 when its own source is busy, while our allowance is not used up.
# That clears within seconds, so wait and retry, and avoid causing it with large bursts.
_RETRY_DELAYS = (0.5, 1.5, 3.0)
_MAX_CONCURRENT = 6


class YanzClient:
    """HTTP client for Yanz API. Credentials remain server-side."""

    def __init__(self, api_key: str, base_url: str, timeout: float = 10.0):
        self._key = api_key
        self._http = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            headers={"Accept": "application/json", "x-api-key": api_key},
        )
        self._limited_until = 0.0
        self._slots = asyncio.Semaphore(_MAX_CONCURRENT)

    def _check_ready(self) -> None:
        if not self._key:
            raise YanzAuthError("Film data service is not configured")
        if time.monotonic() < self._limited_until:
            raise YanzRateLimitError()

    def _check_response(self, resp: httpx.Response, path: str) -> None:
        if resp.status_code == 404:
            raise NotFoundError("The requested title was not found")
        if resp.status_code in (401, 403):
            raise YanzAuthError()
        if resp.status_code == 429:
            pause = self._pause_seconds(resp)
            self._limited_until = time.monotonic() + pause
            logger.warning(
                "Yanz returned 429 for %s (remaining=%s), pausing requests for %ds",
                path, resp.headers.get("x-ratelimit-remaining"), pause,
            )
            raise YanzRateLimitError(None if pause else "The film data source is busy, try again in a minute")
        if resp.status_code != 200:
            logger.error("Yanz returned HTTP %s for %s", resp.status_code, path)
            raise YanzError()

    async def _send(self, path: str, query: dict[str, Any], headers: dict[str, str] | None = None) -> httpx.Response:
        for delay in (*_RETRY_DELAYS, None):
            async with self._slots:
                resp = await self._http.get(path, params=query, headers=headers)
            if resp.status_code != 429 or self._pause_seconds(resp) or delay is None:
                break
            await asyncio.sleep(delay)
        return resp

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._check_ready()
        query = dict(params or {})
        # Yanz documentation specifies the API key as a query parameter.
        query["apikey"] = self._key
        try:
            resp = await self._send(path, query)
        except httpx.TimeoutException as exc:
            raise YanzTimeoutError() from exc
        except httpx.HTTPError as exc:
            logger.error("Yanz transport error: %s", type(exc).__name__)
            raise YanzError() from exc

        self._check_response(resp, path)
        try:
            body = resp.json()
        except ValueError as exc:
            raise YanzError() from exc
        result = body.get("result") if isinstance(body, dict) and body.get("status") else None
        if not isinstance(result, dict):
            logger.error("Unusable Yanz response (HTTP %s) for %s", resp.status_code, path)
            raise YanzError()
        return result

    async def embed(self, params: dict[str, Any]) -> str:
        """Fetch the provider HTML server-side so the API key is not exposed in the browser URL."""
        self._check_ready()
        query = dict(params)
        query["apikey"] = self._key
        try:
            resp = await self._send("/film/embed", query, {"Accept": "text/html"})
        except httpx.TimeoutException as exc:
            raise YanzTimeoutError() from exc
        except httpx.HTTPError as exc:
            logger.error("Yanz embed transport error: %s", type(exc).__name__)
            raise YanzError() from exc

        self._check_response(resp, "/film/embed")
        content_type = resp.headers.get("content-type", "").lower()
        if "text/html" not in content_type and not resp.text.lstrip().lower().startswith(("<!doctype html", "<html")):
            raise YanzError("The player is unavailable right now")
        return resp.text


    async def anime_embed(self, slug: str, server: int = 1) -> str:
        """Fetch Yanz's anime embed HTML without exposing the API key to the browser."""
        self._check_ready()
        query = {"slug": slug, "server": server, "apikey": self._key}
        try:
            resp = await self._send("/anime/embed", query, {"Accept": "text/html"})
        except httpx.TimeoutException as exc:
            raise YanzTimeoutError() from exc
        except httpx.HTTPError as exc:
            logger.error("Yanz anime embed transport error: %s", type(exc).__name__)
            raise YanzError() from exc

        self._check_response(resp, "/anime/embed")
        content_type = resp.headers.get("content-type", "").lower()
        if "text/html" not in content_type and not resp.text.lstrip().lower().startswith(("<!doctype html", "<html")):
            raise YanzError("The anime player is unavailable right now")
        return resp.text

    @staticmethod
    def _pause_seconds(resp: httpx.Response) -> int:
        """How long to stop calling after a 429; 0 when the allowance is not used up.

        A stray 429 must not block every visitor, so only an exhausted allowance or an
        explicit Retry-After pauses all requests, and only until the time Yanz gives.
        """
        waits = [resp.headers.get("retry-after", "")]
        for name in ("x-ratelimit", "x-quota"):
            if resp.headers.get(f"{name}-remaining") == "0":
                waits.append(resp.headers.get(f"{name}-reset", ""))
        return min(max((int(w) for w in waits if w.isdigit()), default=0), 86400)

    async def aclose(self) -> None:
        await self._http.aclose()
