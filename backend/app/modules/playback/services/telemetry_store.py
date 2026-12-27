"""Playback events in a small SQLite file, next to the cache.

Production runs without MySQL, and events must survive restarts. No IP address, URL or
user agent is stored, only a coarse device and browser name.

Summary: python -m app.modules.playback.services.telemetry_store
"""
import json
import sqlite3
import time
from pathlib import Path
from typing import Any

from app.core.exceptions import AppError, NotFoundError
from app.modules.playback.schemas import EventType, PlaybackEvent

_KEEP_SECONDS = 30 * 86400
_SESSION_SECONDS = 12 * 3600
MAX_EVENTS_PER_SESSION = 200


class TooManyEventsError(AppError):
    status_code, code, message = 429, "TOO_MANY_EVENTS", "Too many events for this session"


class TelemetryStore:
    def __init__(self, path: str | Path | None = None):
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(path) if path else ":memory:", check_same_thread=False, isolation_level=None)
        self._db.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, content_id TEXT, device_type TEXT, browser TEXT, sources TEXT, at REAL);
            CREATE TABLE IF NOT EXISTS events (
                session_id TEXT, provider_id TEXT, source_type TEXT, event_type TEXT,
                error_code TEXT, playback_position REAL, at REAL);
            CREATE INDEX IF NOT EXISTS events_session ON events (session_id);
        """)

    def open_session(self, session_id: str, content_id: str, device: str, browser: str, sources: dict[str, str]) -> None:
        now = time.time()
        self._db.execute("DELETE FROM events WHERE at < ?", (now - _KEEP_SECONDS,))
        self._db.execute("DELETE FROM sessions WHERE at < ?", (now - _KEEP_SECONDS,))
        self._db.execute(
            "INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, content_id, device, browser, json.dumps(sources), now),
        )

    def record(self, event: PlaybackEvent) -> None:
        row = self._db.execute(
            "SELECT sources FROM sessions WHERE id = ? AND at > ?", (event.session_id, time.time() - _SESSION_SECONDS)
        ).fetchone()
        sources = json.loads(row[0]) if row else {}
        if event.provider_id not in sources:  # only what this session was actually given
            raise NotFoundError("Unknown playback session")
        count = self._db.execute("SELECT COUNT(*) FROM events WHERE session_id = ?", (event.session_id,)).fetchone()[0]
        if count >= MAX_EVENTS_PER_SESSION:
            raise TooManyEventsError()
        self._db.execute(
            "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?)",
            (event.session_id, event.provider_id, sources[event.provider_id], event.event_type.value,
             event.error_code, event.playback_position, time.time()),
        )

    def summary(self) -> dict[str, Any]:
        """Each session counts once. Without proof either way it is UNKNOWN, never a success."""
        outcome = {"started": 0, "failed": 0, "unknown": 0, "not_attempted": 0}
        ios = dict(outcome)
        rows = self._db.execute(
            "SELECT s.device_type, GROUP_CONCAT(e.event_type) FROM sessions s "
            "LEFT JOIN events e ON e.session_id = s.id GROUP BY s.id"
        ).fetchall()
        for device, joined in rows:
            events = set((joined or "").split(","))
            if EventType.PLAYBACK_STARTED in events:
                result = "started"
            elif EventType.PLAYBACK_FAILED in events:
                result = "failed"
            elif EventType.PLAYBACK_UNKNOWN in events:
                result = "unknown"
            else:
                result = "not_attempted"
            outcome[result] += 1
            if device == "WEB_IOS":
                ios[result] += 1
        errors = self._db.execute(
            "SELECT provider_id, error_code, COUNT(*) FROM events WHERE error_code IS NOT NULL "
            "GROUP BY 1, 2 ORDER BY 3 DESC"
        ).fetchall()
        return {
            "sessions": len(rows),
            "outcome": outcome,
            "ios": ios,
            "errors": [{"provider_id": p, "error_code": c, "count": n} for p, c, n in errors],
        }


if __name__ == "__main__":
    from app.core.config import get_settings

    print(json.dumps(TelemetryStore(get_settings().playback_db_path).summary(), indent=2))
