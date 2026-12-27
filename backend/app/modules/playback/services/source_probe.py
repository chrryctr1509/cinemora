import httpx

from app.core.cache import Cache
from app.modules.playback.registry import Provider
from app.modules.playback.schemas import SourceAccess

_CACHE_SECONDS = 600


class SourceProbe:
    """Asks a direct file's host for headers only, to catch 403/404 before the player does.

    URLs come from our own catalog and must be on the provider's host list, also after a
    redirect, so this cannot be pointed at internal addresses. A slow or failing check is
    UNKNOWN, never a success and never a reason to withhold the source.
    """

    def __init__(self, cache: Cache, timeout: float = 4.0):
        self._cache = cache
        self._timeout = timeout

    async def check(self, provider: Provider, url: str) -> SourceAccess:
        if not provider.probe:
            return SourceAccess.UNKNOWN
        key = f"probe:{url}"
        if cached := await self._cache.get(key):
            return SourceAccess(cached)
        result = await self._request(provider, url)
        await self._cache.set(key, result.value, _CACHE_SECONDS)
        return result

    async def _request(self, provider: Provider, url: str) -> SourceAccess:
        try:
            async with httpx.AsyncClient(timeout=self._timeout, follow_redirects=False) as http:
                for _ in range(3):
                    if not provider.allows_host(url):
                        return SourceAccess.UNKNOWN
                    resp = await http.head(url)
                    if not resp.is_redirect:
                        break
                    url = str(resp.url.join(resp.headers["location"]))
        except httpx.HTTPError:
            return SourceAccess.UNKNOWN
        if resp.status_code in (401, 403):
            return SourceAccess.FORBIDDEN
        if resp.status_code in (404, 410):
            return SourceAccess.NOT_FOUND
        return SourceAccess.OK if resp.is_success else SourceAccess.UNKNOWN
