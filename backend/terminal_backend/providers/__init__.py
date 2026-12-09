"""Data providers. Each one serves some panels in the shapes of examples/sample-data.json."""
from __future__ import annotations

from ..config import Settings
from .base import Provider


def build_providers(settings: Settings) -> dict[str, Provider]:
    """Create only the providers that SOURCES asks for (plus sample, always)."""
    from .sample import SampleProvider

    wanted = set(settings.sources.values())
    providers: dict[str, Provider] = {"sample": SampleProvider(settings.sample_file)}
    index = None
    if wanted & {"yfinance"}:
        from .index_list import IndexList
        index = IndexList(settings.index_members_url)
    for name in wanted - {"sample"}:
        if name == "fred":
            from .fred import FredProvider
            if not settings.fred_api_key:
                raise ValueError("SOURCES uses fred but FRED_API_KEY is empty")
            providers[name] = FredProvider(settings.fred_api_key, settings.tz, settings.fomc_dates)
        elif name == "rss":
            from .rss import RssProvider
            if not settings.rss_feeds:
                raise ValueError("SOURCES uses rss but RSS_FEEDS is empty")
            providers[name] = RssProvider(settings.rss_feeds, settings.tz)
        elif name == "yfinance":
            from .yfinance_provider import YFinanceProvider
            providers[name] = YFinanceProvider(index, settings.watchlist, settings.heatmap_max)
        else:
            raise ValueError(f"unknown provider {name!r}")
    for panel, name in settings.sources.items():
        if panel not in providers[name].panels:
            raise ValueError(f"provider {name!r} cannot serve panel {panel!r}; it serves {sorted(providers[name].panels)}")
    return providers
