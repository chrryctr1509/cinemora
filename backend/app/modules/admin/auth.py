"""Login for the single site owner: password from the environment, signed HttpOnly cookie."""
import hashlib
import hmac
import time
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Request, Response
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.utils.responses import success_body

COOKIE = "geflix_admin"
SESSION_SECONDS = 12 * 3600
MAX_FAILURES = 5
FAILURE_WINDOW_SECONDS = 15 * 60
MIN_PASSWORD_LENGTH = 12

_failures: dict[str, list[float]] = {}


class AdminDisabledError(AppError):
    status_code, code, message = 503, "ADMIN_DISABLED", "Halaman admin belum aktif: isi ADMIN_PASSWORD di backend/.env"


class NotAdminError(AppError):
    status_code, code, message = 401, "UNAUTHORIZED", "Silakan login sebagai admin"


class WrongPasswordError(AppError):
    status_code, code, message = 401, "WRONG_PASSWORD", "Password salah"


class TooManyLoginsError(AppError):
    status_code, code, message = 429, "TOO_MANY_LOGINS", "Terlalu banyak percobaan. Coba lagi dalam 15 menit"


def _password() -> str:
    password = get_settings().admin_password
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AdminDisabledError()
    return password


def _sign(expires: str) -> str:
    # The password is part of the key, so changing it ends every open session.
    key = f"{get_settings().jwt_secret_key}\0{_password()}".encode()
    return hmac.new(key, f"admin:{expires}".encode(), hashlib.sha256).hexdigest()


def _recent_failures(client: str) -> list[float]:
    now = time.time()
    for key in list(_failures):
        _failures[key] = [t for t in _failures[key] if t > now - FAILURE_WINDOW_SECONDS]
        if not _failures[key]:
            del _failures[key]
    return _failures.get(client, [])


def require_admin(geflix_admin: Annotated[str, Cookie()] = "") -> None:
    expires, _, signature = geflix_admin.partition(".")
    valid = hmac.compare_digest(signature.encode(), _sign(expires).encode())
    if not valid or int(expires) < time.time():
        raise NotAdminError()


class Login(BaseModel):
    password: str = Field(max_length=200)


router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/login")
def login(body: Login, request: Request, response: Response):
    password = _password()
    # Caddy replaces any X-Forwarded-For sent by the visitor, so it cannot be forged there.
    client = request.headers.get("x-forwarded-for") or (request.client.host if request.client else "")
    if len(_recent_failures(client)) >= MAX_FAILURES:
        raise TooManyLoginsError()
    if not hmac.compare_digest(body.password.encode(), password.encode()):
        _failures.setdefault(client, []).append(time.time())
        raise WrongPasswordError()
    _failures.pop(client, None)
    expires = str(int(time.time()) + SESSION_SECONDS)
    response.set_cookie(
        COOKIE, f"{expires}.{_sign(expires)}", max_age=SESSION_SECONDS, path="/api/admin",
        httponly=True, samesite="strict", secure=get_settings().environment == "production",
    )
    return success_body("Login berhasil")


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE, path="/api/admin")
    return success_body("Logout berhasil")


@router.get("/session", dependencies=[Depends(require_admin)])
def session():
    return success_body("Login aktif")
