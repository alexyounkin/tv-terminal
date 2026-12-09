"""Quiet hours: nights and weekends, the server cache holds data for at least 30 minutes."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

QUIET_MIN_TTL = 30 * 60


def _minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def is_quiet(now: datetime, tz: str, window: str = "20:00-04:00", weekends: bool = True) -> bool:
    local = now.astimezone(ZoneInfo(tz))
    if weekends and local.weekday() >= 5:
        return True
    start, end = (_minutes(x) for x in window.split("-"))
    m = local.hour * 60 + local.minute
    return (start <= m or m < end) if start > end else (start <= m < end)


def effective_ttl(ttl: float, quiet: bool) -> float:
    return max(ttl, QUIET_MIN_TTL) if quiet else ttl
