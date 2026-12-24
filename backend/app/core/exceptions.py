import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.utils.responses import error_body

logger = logging.getLogger("cinemora")


class AppError(Exception):
    """Base application error. Messages must never contain secrets."""

    status_code = 500
    code = "INTERNAL_ERROR"
    message = "Internal server error"

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)
        if message:
            self.message = message


class NotFoundError(AppError):
    status_code, code, message = 404, "NOT_FOUND", "Resource not found"


class YanzError(AppError):
    status_code, code, message = 502, "YANZ_API_ERROR", "Failed to retrieve film data"


class YanzTimeoutError(YanzError):
    status_code, code, message = 504, "YANZ_TIMEOUT", "The film data service timed out"


class YanzAuthError(YanzError):
    status_code, code, message = 502, "YANZ_INVALID_CREDENTIALS", "Film data service credentials are invalid"


class YanzRateLimitError(YanzError):
    status_code, code, message = 429, "YANZ_RATE_LIMITED", "Film data limit reached for now, try again later"


def _json(status: int, message: str, code: str) -> JSONResponse:
    return JSONResponse(status_code=status, content=error_body(message, code))


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error(_: Request, exc: AppError):
        return _json(exc.status_code, exc.message, exc.code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        return _json(422, "Invalid request parameters", "VALIDATION_ERROR")

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_: Request, exc: StarletteHTTPException):
        code = "NOT_FOUND" if exc.status_code == 404 else "HTTP_ERROR"
        return _json(exc.status_code, str(exc.detail), code)

    @app.exception_handler(SQLAlchemyError)
    async def db_error(_: Request, exc: SQLAlchemyError):
        logger.exception("Database error")
        return _json(500, "Database error", "DATABASE_ERROR")

    @app.exception_handler(Exception)
    async def unhandled(_: Request, exc: Exception):
        logger.exception("Unhandled error")
        return _json(500, "Internal server error", "INTERNAL_ERROR")
