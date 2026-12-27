"""Ads in a small SQLite file with uploads next to it (production runs without MySQL)."""
import json
import random
import sqlite3
import time
import uuid
from pathlib import Path

from app.core.exceptions import NotFoundError
from app.modules.preroll.schemas import UPLOAD_NAME, UPLOAD_PREFIX, Ad, AdInput, Banner, Page, Preroll, load_ad, media_urls

# An upload is only attached when the form is saved, so fresh unused files are kept.
_UNUSED_UPLOAD_SECONDS = 3600


class PrerollStore:
    def __init__(self, folder: str | Path):
        self.uploads = Path(folder) / "uploads"
        self.uploads.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(Path(folder) / "preroll.db"), check_same_thread=False, isolation_level=None)
        self._db.execute("CREATE TABLE IF NOT EXISTS ads (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL)")

    def all(self) -> list[Ad]:
        rows = self._db.execute("SELECT id, data FROM ads ORDER BY id DESC").fetchall()
        return [load_ad(i, json.loads(data)) for i, data in rows]

    def pick(self, page: Page) -> Preroll | None:
        """One of the page's active ads, at random, so several ads share the views."""
        ads = [ad for ad in self.all() if isinstance(ad, Preroll) and ad.enabled and page in ad.pages]
        return random.choice(ads) if ads else None

    def banners(self, path: str) -> list[Banner]:
        """At most one active banner per position, at random when several match the page."""
        ads = [ad for ad in self.all() if isinstance(ad, Banner) and ad.enabled and ad.matches(path)]
        random.shuffle(ads)
        return list({ad.position: ad for ad in ads}.values())

    def create(self, ad: AdInput) -> Ad:
        new_id = self._db.execute("INSERT INTO ads (data) VALUES (?)", (ad.model_dump_json(),)).lastrowid
        return load_ad(new_id, ad.model_dump())

    def update(self, ad_id: int, ad: AdInput) -> Ad:
        if not self._db.execute("UPDATE ads SET data = ? WHERE id = ?", (ad.model_dump_json(), ad_id)).rowcount:
            raise NotFoundError("Iklan tidak ditemukan")
        self._remove_unused_uploads()
        return load_ad(ad_id, ad.model_dump())

    def delete(self, ad_id: int) -> None:
        if not self._db.execute("DELETE FROM ads WHERE id = ?", (ad_id,)).rowcount:
            raise NotFoundError("Iklan tidak ditemukan")
        self._remove_unused_uploads()

    def new_upload_path(self, extension: str) -> Path:
        return self.uploads / f"{uuid.uuid4().hex}.{extension}"

    def upload_path(self, name: str) -> Path:
        path = self.uploads / name
        if not UPLOAD_NAME.fullmatch(name) or not path.is_file():
            raise NotFoundError()
        return path

    def _remove_unused_uploads(self) -> None:
        used = {url.removeprefix(UPLOAD_PREFIX) for ad in self.all() for url in media_urls(ad)}
        for path in self.uploads.iterdir():
            if path.name not in used and path.stat().st_mtime < time.time() - _UNUSED_UPLOAD_SECONDS:
                path.unlink(missing_ok=True)
