from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import FileResponse

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.modules.admin.auth import require_admin
from app.modules.preroll.schemas import UPLOAD_PREFIX, AdInput, Page
from app.modules.preroll.store import PrerollStore
from app.utils.responses import success_body

MAX_UPLOAD_BYTES = 50 * 1024 * 1024


class UploadTooLargeError(AppError):
    status_code, code, message = 413, "UPLOAD_TOO_LARGE", "File terlalu besar, maksimal 50 MB"


class UnsupportedMediaError(AppError):
    status_code, code, message = 415, "UNSUPPORTED_MEDIA", "Format tidak didukung. Pakai JPG, PNG, GIF, WebP, MP4, atau WebM"


@lru_cache
def get_store() -> PrerollStore:
    return PrerollStore(get_settings().preroll_path)


Store = Annotated[PrerollStore, Depends(get_store)]
public_router = APIRouter(prefix="/preroll", tags=["preroll"])
admin_router = APIRouter(prefix="/admin/preroll", tags=["admin"], dependencies=[Depends(require_admin)])


def detect_type(head: bytes) -> tuple[str, str] | None:
    """(extension, kind) from the file's own bytes; the name and type sent by the browser are not trusted."""
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg", "image"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png", "image"
    if head.startswith((b"GIF87a", b"GIF89a")):
        return "gif", "image"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp", "image"
    if head[4:8] == b"ftyp" and head[8:12] not in (b"avif", b"avis", b"heic", b"heix", b"mif1"):
        return "mp4", "video"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "webm", "video"
    return None


@public_router.get("")
def pick(page: Page, store: Store):
    ad = store.pick(page)
    # The internal name is for the owner only.
    return success_body("Preroll", ad and ad.model_dump(mode="json", exclude={"name", "enabled", "pages"}))


@public_router.get("/placements")
def banners(path: Annotated[str, Query(max_length=1000)], store: Store):
    hidden = {"name", "enabled", "paths"}
    return success_body("Banner", [ad.model_dump(mode="json", exclude=hidden) for ad in store.banners(path)])


@public_router.get("/media/{name}")
def media(name: str, store: Store):
    # Every upload gets a new random name, so a file never changes.
    return FileResponse(store.upload_path(name), headers={
        "Cache-Control": "public, max-age=31536000, immutable", "X-Content-Type-Options": "nosniff"})


@admin_router.get("")
def list_ads(store: Store):
    return success_body("Daftar iklan", [ad.model_dump(mode="json") for ad in store.all()])


@admin_router.post("", status_code=201)
def create(ad: AdInput, store: Store):
    return success_body("Iklan disimpan", store.create(ad).model_dump(mode="json"))


@admin_router.post("/media", status_code=201)
async def upload(request: Request, store: Store):
    """The request body is the file itself, written to disk as it arrives."""
    head = b""
    size = 0
    part = store.new_upload_path("part")
    try:
        with part.open("wb") as out:
            async for chunk in request.stream():
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise UploadTooLargeError()
                if len(head) < 12:
                    head += chunk[:12]
                out.write(chunk)
        detected = detect_type(head)
        if not detected:
            raise UnsupportedMediaError()
        extension, kind = detected
        final = part.rename(part.with_suffix(f".{extension}"))
    finally:
        part.unlink(missing_ok=True)
    return success_body("File diunggah", {"media_url": UPLOAD_PREFIX + final.name, "kind": kind})


@admin_router.put("/{ad_id}")
def update(ad_id: int, ad: AdInput, store: Store):
    return success_body("Iklan disimpan", store.update(ad_id, ad).model_dump(mode="json"))


@admin_router.delete("/{ad_id}")
def delete(ad_id: int, store: Store):
    store.delete(ad_id)
    return success_body("Iklan dihapus")
