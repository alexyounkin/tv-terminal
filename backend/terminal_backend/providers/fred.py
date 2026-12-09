"""FRED (St. Louis Fed): Treasury curve, rates/FX/commodities, and the release calendar.

Free API key. FRED data is end of day and usually a day behind. Some series are owned by
third parties (marked "Copyright" in their notes); see DATA-SOURCES.md.
"""
from __future__ import annotations

import urllib.parse
from datetime import date, datetime, timedelta
from typing import Any, Callable
from zoneinfo import ZoneInfo

from .base import Provider, http_json

API = "https://api.stlouisfed.org/fred"

CURVE = [("3M", "DGS3MO"), ("6M", "DGS6MO"), ("1Y", "DGS1"), ("2Y", "DGS2"), ("3Y", "DGS3"),
         ("5Y", "DGS5"), ("7Y", "DGS7"), ("10Y", "DGS10"), ("20Y", "DGS20"), ("30Y", "DGS30")]

# symbol, name, FRED series, unit (bp for yields)
RATES_FX = [
    ("US2Y", "2Y Treasury", "DGS2", "bp"), ("US10Y", "10Y Treasury", "DGS10", "bp"),
    ("US30Y", "30Y Treasury", "DGS30", "bp"), ("USD", "Broad dollar index", "DTWEXBGS", "pct"),
    ("EURUSD", "Euro", "DEXUSEU", "pct"), ("USDJPY", "Yen", "DEXJPUS", "pct"),
    ("WTI", "Crude oil", "DCOILWTICO", "pct"), ("BRENT", "Brent", "DCOILBRENTEU", "pct"),
    ("NATGAS", "Natural gas", "DHHNGSP", "pct"),
]

# FRED release id: (display name, usual release time ET, impact). Verified on fred.stlouisfed.org.
RELEASES = {
    10: ("Consumer Price Index", "08:30", "high"),
    50: ("Employment Situation", "08:30", "high"),
    53: ("Gross Domestic Product", "08:30", "high"),
    46: ("Producer Price Index", "08:30", "medium"),
    9: ("Retail Sales", "08:30", "high"),
    54: ("Personal Income and Outlays (PCE)", "08:30", "high"),
    180: ("Initial Jobless Claims", "08:30", "medium"),
    27: ("Housing Starts", "08:30", "medium"),
    192: ("JOLTS Job Openings", "10:00", "medium"),
    13: ("Industrial Production", "09:15", "low"),
    91: ("UMich Consumer Sentiment", "10:00", "medium"),
}


class FredProvider(Provider):
    name = "fred"
    panels = frozenset({"yieldCurve", "ratesFx", "calendarWeek", "calendarToday"})

    def __init__(self, api_key: str, tz: str, fomc_dates: list[str] | None = None,
                 get_json: Callable[[str], Any] = http_json, today: Callable[[], date] | None = None):
        self.api_key = api_key
        self.tz = ZoneInfo(tz)
        self.fomc = sorted(fomc_dates or [])
        self.get_json = get_json
        self.today = today or (lambda: datetime.now(self.tz).date())

    def _url(self, path: str, **params: Any) -> str:
        return f"{API}/{path}?" + urllib.parse.urlencode({**params, "api_key": self.api_key, "file_type": "json"})

    def observations(self, series: str, limit: int) -> list[float]:
        """Newest `limit` values, oldest first, skipping FRED's '.' (no data) entries."""
        data = self.get_json(self._url("series/observations", series_id=series, sort_order="desc", limit=limit))
        values = [float(o["value"]) for o in data["observations"] if o["value"] not in (".", "")]
        if not values:
            raise RuntimeError(f"FRED series {series} returned no values")
        return list(reversed(values))

    def get(self, panel: str) -> Any:
        if panel == "yieldCurve":
            series = [self.observations(s, 30) for _, s in CURVE]
            return {"tenors": [t for t, _ in CURVE], "today": [round(v[-1], 2) for v in series],
                    "monthAgo": [round(v[-22] if len(v) >= 22 else v[0], 2) for v in series]}
        if panel == "ratesFx":
            rows = []
            for symbol, name, series, unit in RATES_FX:
                v = self.observations(series, 63)
                prev, last = (v[-2] if len(v) > 1 else v[-1]), v[-1]
                change = round((last - prev) * 100, 1) if unit == "bp" else round((last / prev - 1) * 100, 2)
                rows.append({"symbol": symbol, "name": name, "last": round(last, 3), "change": change,
                             "unit": unit, "spark3m": v})
            return rows
        if panel in ("calendarWeek", "calendarToday"):
            events = self.calendar(days=0 if panel == "calendarToday" else 7)
            if panel == "calendarToday":
                return [{k: e[k] for k in ("time", "event", "forecast", "prior", "impact")} for e in events]
            return [{k: e[k] for k in ("day", "time", "event", "forecast", "prior")} for e in events]
        raise NotImplementedError(panel)

    def calendar(self, days: int) -> list[dict]:
        start = self.today()
        end = start + timedelta(days=days)
        data = self.get_json(self._url("releases/dates", realtime_start=start.isoformat(),
                                       realtime_end=end.isoformat(), include_release_dates_with_no_data="true",
                                       sort_order="asc", limit=1000))
        events = []
        for r in data.get("release_dates", []):
            meta = RELEASES.get(int(r["release_id"]))
            day = date.fromisoformat(r["date"])
            if meta and start <= day <= end:
                events.append((day, meta[1], meta[0], meta[2]))
        for d in self.fomc:
            day = date.fromisoformat(d)
            if start <= day <= end:
                events.append((day, "14:00", "FOMC Rate Decision", "high"))
        seen, out = set(), []
        for day, time_, name, impact in sorted(events):
            if (day, name) in seen:
                continue
            seen.add((day, name))
            out.append({"day": day.strftime("%a").upper(), "date": day.isoformat(), "time": time_, "event": name,
                        "forecast": "", "prior": "", "impact": impact})
        return out
