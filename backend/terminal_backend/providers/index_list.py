"""Index members from a public CSV (Symbol, Security, GICS Sector). Refreshed daily."""
from __future__ import annotations

import csv
import io
import time
from typing import Callable

from .base import http_get

# Short sector names, to fit the heat map's sector strip.
SECTOR_SHORT = {
    "Information Technology": "Technology", "Communication Services": "Communication",
    "Consumer Discretionary": "Consumer Disc.", "Consumer Staples": "Consumer Staples",
    "Health Care": "Health Care", "Financials": "Financials", "Energy": "Energy",
    "Industrials": "Industrials", "Utilities": "Utilities", "Materials": "Materials",
    "Real Estate": "Real Estate",
}
DAY = 24 * 3600


class IndexList:
    def __init__(self, url: str, fetch: Callable[[str], bytes] = http_get, clock: Callable[[], float] = time.time):
        self.url, self.fetch, self.clock = url, fetch, clock
        self._members: list[dict] = []
        self._at = 0.0

    def members(self) -> list[dict]:
        if not self._members or self.clock() - self._at > DAY:
            rows = csv.DictReader(io.StringIO(self.fetch(self.url).decode("utf-8-sig")))
            members = [{"symbol": r["Symbol"].strip(), "name": r.get("Security", "").strip(),
                        "sector": SECTOR_SHORT.get(r.get("GICS Sector", "").strip(), r.get("GICS Sector", "").strip())}
                       for r in rows if r.get("Symbol")]
            if not members:
                raise RuntimeError("index member list is empty")
            self._members, self._at = members, self.clock()
        return self._members

    def names(self) -> dict[str, str]:
        try:
            return {m["symbol"]: m["name"] for m in self.members()}
        except Exception:
            return {}
