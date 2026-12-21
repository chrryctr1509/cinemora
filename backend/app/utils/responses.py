from typing import Any


def success_body(message: str, data: Any = None, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"success": True, "message": message, "data": data, "meta": meta or {}}


def error_body(message: str, code: str) -> dict[str, Any]:
    return {"success": False, "message": message, "error": {"code": code}}
