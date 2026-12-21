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


class TMDBError(AppError):
    status_code, code, message = 502, "TMDB_API_ERROR", "Failed to retrieve data from TMDB"


class TMDBTimeoutError(TMDBError):
    status_code, code, message = 504, "TMDB_TIMEOUT", "TMDB request timed out"


class TMDBAuthError(TMDBError):
    status_code, code, message = 502, "TMDB_INVALID_CREDENTIALS", "TMDB credentials are invalid"


class TMDBRateLimitError(TMDBError):
    status_code, code, message = 429, "TMDB_RATE_LIMITED", "TMDB rate limit reached, try again later"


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
