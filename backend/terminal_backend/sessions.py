"""Exchange sessions from examples/exchanges.json (regular hours, local time).

Mirrors examples/sessions.js; both are tested against examples/tests/session-cases.json.
Not handled: holidays, half days, auctions, and daylight-saving jumps between now and the next event.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DAY = 1440


def _min(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def load_exchanges(path: Path) -> list[dict]:
    return json.loads(path.read_text())["exchanges"]


def session_at(ex: dict, instant: datetime) -> dict:
    local = instant.astimezone(ZoneInfo(ex["tz"]))
    weekday = (local.weekday() + 1) % 7  # 0 = Sunday, as in sessions.js
    m = local.hour * 60 + local.minute
    open_, close = _min(ex["open"]), _min(ex["close"])
    lunch = [_min(x) for x in ex["lunch"]] if ex.get("lunch") else None
    trading_day = 1 <= weekday <= 5
    if trading_day and open_ <= m < close:
        if lunch and lunch[0] <= m < lunch[1]:
            return {"status": "LUNCH", "next": "resume", "minutes": lunch[1] - m}
        if lunch and m < lunch[0]:
            return {"status": "OPEN", "next": "lunch", "minutes": lunch[0] - m}
        return {"status": "OPEN", "next": "close", "minutes": close - m}
    if trading_day and m < open_:
        return {"status": "CLOSED", "next": "open", "minutes": open_ - m}
    days = 1
    while (weekday + days) % 7 in (0, 6):
        days += 1
    return {"status": "CLOSED", "next": "open", "minutes": days * DAY - m + open_}


def session_runs(ex: dict, start: datetime, end: datetime, step_min: int = 5) -> list[dict]:
    """Trading runs (UTC ISO start/end) in [start, end), sampled every step_min minutes."""
    runs: list[dict] = []
    current = None
    t = start
    step = timedelta(minutes=step_min)
    while t < end:
        if session_at(ex, t)["status"] == "OPEN":
            if current is None:
                current = {"start": t, "end": t + step}
                runs.append(current)
            else:
                current["end"] = t + step
        else:
            current = None
        t += step
    return [{"start": r["start"].astimezone(timezone.utc).isoformat(), "end": r["end"].astimezone(timezone.utc).isoformat()}
            for r in runs]


def globe_sessions(exchanges: list[dict], instant: datetime) -> list[dict]:
    """Status for every exchange plus its trading runs from 4 hours ago to 14 hours ahead."""
    start, end = instant - timedelta(hours=4), instant + timedelta(hours=14)
    return [{"id": ex["id"], "country": ex["country"], "index": ex["indexShort"], "region": ex["region"],
             **session_at(ex, instant),
             "localTime": instant.astimezone(ZoneInfo(ex["tz"])).strftime("%H:%M"),
             "runs": session_runs(ex, start, end)} for ex in exchanges]
