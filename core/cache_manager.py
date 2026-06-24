import json
import os
import re
import time
from typing import Any

import config
from exceptions import CacheError


class CacheManager:

    def __init__(self, cache_dir: str = config.CACHE_DIR) -> None:
        self._dir = cache_dir
        os.makedirs(self._dir, exist_ok=True)

    def get(self, key: str) -> Any | None:
        path = self._path(key)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as fh:
                entry = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            raise CacheError(f"Failed to read cache file '{path}': {exc}") from exc

        age = time.time() - entry.get("timestamp", 0)
        if age > config.CACHE_TTL_SECONDS:
            self._delete(path)
            return None
        return entry.get("payload")

    def set(self, key: str, value: Any) -> None:
        path = self._path(key)
        entry = {"timestamp": time.time(), "payload": value}
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(entry, fh, indent=2)
        except OSError as exc:
            raise CacheError(f"Failed to write cache file '{path}': {exc}") from exc

    def invalidate(self, key: str) -> None:
        path = self._path(key)
        self._delete(path)

    def clear_all(self) -> int:
        deleted = 0
        for fname in os.listdir(self._dir):
            if fname.endswith(".json"):
                self._delete(os.path.join(self._dir, fname))
                deleted += 1
        return deleted

    def _path(self, key: str) -> str:
        safe = re.sub(r"[^a-zA-Z0-9_\-]", "_", key)[:200]
        return os.path.join(self._dir, f"{safe}.json")

    @staticmethod
    def _delete(path: str) -> None:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise CacheError(f"Failed to delete cache file '{path}': {exc}") from exc
