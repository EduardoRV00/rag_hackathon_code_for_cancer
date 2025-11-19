"""Cache helpers using Redis (future integration)."""

from __future__ import annotations

import os
from typing import Any

import redis

class CacheClient:
    """Thin wrapper for Redis interactions."""

    def __init__(self, url: str | None = None):
        self._url = url or os.getenv("REDIS_URL")
        self._client = redis.Redis.from_url(self._url) if self._url else None

    def is_configured(self) -> bool:
        return self._client is not None

    def set(self, key: str, value: Any, expire: int | None = None) -> bool:
        if not self._client:
            return False
        return bool(self._client.set(name=key, value=value, ex=expire))

    def get(self, key: str) -> Any:
        if not self._client:
            return None
        return self._client.get(name=key)


cache_client = CacheClient()
