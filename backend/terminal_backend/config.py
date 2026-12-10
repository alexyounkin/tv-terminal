"""Settings from environment variables. Secrets stay here and never reach the page."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PANELS = (
    "heatmap", "majorAssets", "news", "calendarToday", "calendarWeek",
    "watchlist", "ratesFx", "yieldCurve", "sectorPerformance", "globe",
)

# Seconds each panel stays fresh in the server cache (market hours).
TTL = {
    "majorAssets": 15, "watchlist": 30, "heatmap": 60, "news": 60, "ratesFx": 60,
    "sectorPerformance": 300, "globe": 60, "yieldCurve": 600, "calendarToday": 600, "calendarWeek": 3600,
}

DEFAULT_INDEX_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
DEFAULT_WATCHLIST = (
    "NVDA,AAPL,MSFT,GOOGL,AMZN,META,AVGO,TSLA,BRK.B,LLY,JPM,WMT,V,ORCL,MA,"
    "XOM,NFLX,COST,JNJ,HD,ABBV,AMD,PG,MU,CAT"
)
ROOT = Path(__file__).resolve().parents[2]


def _list(value: str | None) -> list[str]:
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def _bool(value: str | None, default: bool) -> bool:
    if not value:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    sources: dict[str, str] = field(default_factory=dict)
    fred_api_key: str = ""
    fomc_dates: list[str] = field(default_factory=list)
    rss_feeds: list[str] = field(default_factory=list)
    index_members_url: str = DEFAULT_INDEX_URL
    heatmap_max: int = 150
    watchlist: list[str] = field(default_factory=lambda: _list(DEFAULT_WATCHLIST))
    auth_mode: str = "off"
    tv_token: str = ""
    admin_password: str = ""
    secret_key: str = ""
    revoked_devices: list[str] = field(default_factory=list)
    tz: str = "America/New_York"
    quiet_hours: str = "20:00-04:00"
    quiet_weekends: bool = True
    failure_backoff: float = 90.0
    static_dir: Path = ROOT / "examples"
    sample_file: Path = ROOT / "examples" / "sample-data.json"

    @property
    def exchanges_file(self) -> Path:
        return self.static_dir / "exchanges.json"

    def source_for(self, panel: str) -> str:
        return self.sources.get(panel, "sample")

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "Settings":
        e = os.environ if env is None else env
        sources = {}
        for pair in _list(e.get("SOURCES")):
            panel, _, provider = pair.partition("=")
            sources[panel.strip()] = provider.strip()
        s = cls(
            sources=sources,
            fred_api_key=e.get("FRED_API_KEY", ""),
            fomc_dates=_list(e.get("FOMC_DATES")),
            rss_feeds=_list(e.get("RSS_FEEDS")),
            index_members_url=e.get("INDEX_MEMBERS_URL") or DEFAULT_INDEX_URL,
            heatmap_max=int(e.get("HEATMAP_MAX") or 150),
            watchlist=_list(e.get("WATCHLIST") or DEFAULT_WATCHLIST),
            auth_mode=(e.get("AUTH_MODE") or "off").strip().lower(),
            tv_token=e.get("TV_TOKEN", ""),
            admin_password=e.get("ADMIN_PASSWORD", ""),
            secret_key=e.get("SECRET_KEY", ""),
            revoked_devices=_list(e.get("REVOKED_DEVICES")),
            tz=e.get("TERMINAL_TZ") or "America/New_York",
            quiet_hours=e.get("QUIET_HOURS") or "20:00-04:00",
            quiet_weekends=_bool(e.get("QUIET_WEEKENDS"), True),
        )
        if e.get("STATIC_DIR"):
            s.static_dir = Path(e["STATIC_DIR"])
            s.sample_file = s.static_dir / "sample-data.json"
        s.validate()
        return s

    def validate(self) -> None:
        unknown = set(self.sources) - set(PANELS)
        if unknown:
            raise ValueError(f"SOURCES names unknown panels: {sorted(unknown)}")
        if self.auth_mode not in ("off", "token", "pair"):
            raise ValueError("AUTH_MODE must be off, token, or pair")
        if self.auth_mode != "off" and len(self.secret_key) < 16:
            raise ValueError("SECRET_KEY (16+ characters) is required when AUTH_MODE is token or pair")
        if self.auth_mode == "token" and len(self.tv_token) < 16:
            raise ValueError("TV_TOKEN (16+ characters) is required when AUTH_MODE=token")
        if self.auth_mode == "pair" and not self.admin_password:
            raise ValueError("ADMIN_PASSWORD is required when AUTH_MODE=pair")
