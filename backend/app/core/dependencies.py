from app.core.cache import get_cache
from app.core.config import get_settings
from app.integrations.yanz.client import YanzClient
from app.integrations.yanz.service import YanzService

_service: YanzService | None = None


def get_yanz_service() -> YanzService:
    """FastAPI dependency (one instance per process); tests override it."""
    global _service
    if _service is None:
        s = get_settings()
        client = YanzClient(s.yanz_api_key, s.yanz_base_url, s.yanz_timeout_seconds)
        _service = YanzService(client, get_cache(), s.yanz_cache_ttl_seconds)
    return _service


async def close_yanz_service() -> None:
    global _service
    if _service is not None:
        await _service.aclose()
        _service = None
