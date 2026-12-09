"""Per-feed server cache: TTL, last good copy, failure backoff, one fetch at a time per feed."""
from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Any, Awaitable, Callable

log = logging.getLogger(__name__)


class FeedUnavailable(Exception):
    """No fresh value and no last good copy to fall back on."""


@dataclass
class Entry:
    value: Any
    fetched_at: float  # wall clock, for the page
    at: float          # monotonic clock, for TTLs
    stale: bool = False


class FeedCache:
    def __init__(self, backoff: float = 90.0, clock: Callable[[], float] = time.monotonic,
                 wall: Callable[[], float] = time.time):
        self.backoff = backoff
        self._clock = clock
        self._wall = wall
        self._entries: dict[str, Entry] = {}
        self._failed_at: dict[str, float] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    def _fresh(self, key: str, ttl: float) -> Entry | None:
        e = self._entries.get(key)
        if e and self._clock() - e.at < ttl:
            return Entry(e.value, e.fetched_at, e.at, stale=False)
        return None

    def _fallback(self, key: str) -> Entry:
        e = self._entries.get(key)
        if e is None:
            raise FeedUnavailable(key)
        return Entry(e.value, e.fetched_at, e.at, stale=True)

    def in_backoff(self, key: str) -> bool:
        failed = self._failed_at.get(key)
        return failed is not None and self._clock() - failed < self.backoff

    async def get(self, key: str, ttl: float, fetch: Callable[[], Awaitable[Any]]) -> Entry:
        hit = self._fresh(key, ttl)
        if hit:
            return hit
        if self.in_backoff(key):
            return self._fallback(key)
        lock = self._locks.setdefault(key, asyncio.Lock())
        async with lock:
            hit = self._fresh(key, ttl)  # another request may have refreshed it while we waited
            if hit:
                return hit
            if self.in_backoff(key):
                return self._fallback(key)
            try:
                value = await fetch()
            except Exception as exc:  # any upstream failure: back off, serve the last good copy
                self._failed_at[key] = self._clock()
                log.warning("feed %s failed: %s; backing off %.0fs", key, exc, self.backoff)
                return self._fallback(key)
            self._failed_at.pop(key, None)
            entry = Entry(value, self._wall(), self._clock())
            self._entries[key] = entry
            return entry
