import time
import sqlite3
import pickle
from pathlib import Path
from typing import Any

from stock_agent.config.settings import CACHE_DIR


class CacheManager:
    """Two-tier cache: in-memory dict + SQLite on disk."""

    def __init__(self, cache_dir: str | Path | None = None, use_disk: bool = True):
        self._memory: dict[str, tuple[Any, float]] = {}
        self._use_disk = use_disk
        if use_disk:
            self._cache_dir = Path(cache_dir) if cache_dir else CACHE_DIR
            self._cache_dir.mkdir(parents=True, exist_ok=True)
            self._db_path = self._cache_dir / "cache.db"
            self._init_db()

    def _init_db(self):
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS cache "
                "(key TEXT PRIMARY KEY, value BLOB, expiry REAL)"
            )

    def get(self, key: str) -> Any | None:
        if key in self._memory:
            value, expiry = self._memory[key]
            if time.time() < expiry:
                return value
            del self._memory[key]

        if self._use_disk:
            with sqlite3.connect(self._db_path) as conn:
                row = conn.execute(
                    "SELECT value, expiry FROM cache WHERE key = ?", (key,)
                ).fetchone()
                if row and time.time() < row[1]:
                    value = pickle.loads(row[0])
                    self._memory[key] = (value, row[1])
                    return value
        return None

    def set(self, key: str, value: Any, ttl: int = 3600):
        expiry = time.time() + ttl
        self._memory[key] = (value, expiry)
        if self._use_disk:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO cache (key, value, expiry) VALUES (?, ?, ?)",
                    (key, pickle.dumps(value), expiry),
                )

    def clear(self):
        self._memory.clear()
        if self._use_disk:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute("DELETE FROM cache")

    def cleanup_expired(self):
        now = time.time()
        self._memory = {k: v for k, v in self._memory.items() if v[1] > now}
        if self._use_disk:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute("DELETE FROM cache WHERE expiry < ?", (now,))

    def stats(self) -> dict:
        memory_count = len(self._memory)
        disk_count = 0
        if self._use_disk:
            with sqlite3.connect(self._db_path) as conn:
                row = conn.execute("SELECT COUNT(*) FROM cache").fetchone()
                disk_count = row[0] if row else 0
        return {"memory_entries": memory_count, "disk_entries": disk_count}
