"""Optional prices from yfinance.

yfinance is an unofficial reader of Yahoo Finance. It is not licensed by Yahoo, can break
without notice, and Yahoo's terms limit its data to personal, non-commercial use.
Install with: pip install -r requirements-yfinance.txt
"""
from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any

from .base import Provider
from .index_list import IndexList

MAJOR = [("SPX", "S&P 500 index", "^GSPC", "pct"), ("NDX", "Nasdaq 100 index", "^NDX", "pct"),
         ("RUT", "Russell 2000", "^RUT", "pct"), ("US10Y", "10Y Treasury yield %", "^TNX", "bp"),
         ("DXY", "Dollar index", "DX-Y.NYB", "pct"), ("WTI", "Crude oil $/bbl", "CL=F", "pct"),
         ("GOLD", "Gold $/oz", "GC=F", "pct"), ("BTC", "Bitcoin $", "BTC-USD", "pct")]
RATES_FX = [("US5Y", "5Y Treasury", "^FVX", "bp"), ("US10Y", "10Y Treasury", "^TNX", "bp"),
            ("US30Y", "30Y Treasury", "^TYX", "bp"), ("DXY", "Dollar index", "DX-Y.NYB", "pct"),
            ("EURUSD", "Euro", "EURUSD=X", "pct"), ("USDJPY", "Yen", "JPY=X", "pct"),
            ("WTI", "Crude oil", "CL=F", "pct"), ("BRENT", "Brent", "BZ=F", "pct"),
            ("GOLD", "Gold", "GC=F", "pct"), ("COPPER", "Copper", "HG=F", "pct"),
            ("NATGAS", "Natural gas", "NG=F", "pct"), ("BTC", "Bitcoin", "BTC-USD", "pct")]
SECTORS = [("Technology", "XLK"), ("Communication", "XLC"), ("Consumer Disc.", "XLY"), ("Financials", "XLF"),
           ("Health Care", "XLV"), ("Consumer Staples", "XLP"), ("Energy", "XLE"), ("Industrials", "XLI"),
           ("Utilities", "XLU"), ("Materials", "XLB"), ("Real Estate", "XLRE")]
# Main index per exchange id in examples/exchanges.json, as Yahoo symbols.
GLOBE_INDEXES = {"NYSE": "^GSPC", "TSX": "^GSPTSE", "B3": "^BVSP", "LSE": "^FTSE", "EURONEXT": "^FCHI",
                 "XETRA": "^GDAXI", "SIX": "^SSMI", "NSE": "^NSEI", "SSE": "000001.SS", "HKEX": "^HSI",
                 "TSE": "^N225", "SGX": "^STI", "ASX": "^AXJO"}
DAY = 24 * 3600


def yahoo(symbol: str) -> str:
    """Share classes use a dash on Yahoo (BRK.B -> BRK-B). Index and FX codes pass through."""
    return re.sub(r"^([A-Z]+)\.([A-Z])$", r"\1-\2", symbol)


def _change(last: float, prev: float, unit: str) -> float:
    return round((last - prev) * 100, 1) if unit == "bp" else round((last / prev - 1) * 100, 2)


class YFinanceProvider(Provider):
    name = "yfinance"
    panels = frozenset({"majorAssets", "ratesFx", "watchlist", "heatmap", "sectorPerformance", "globe"})

    def __init__(self, index: IndexList | None, watchlist: list[str], heatmap_max: int = 150):
        import yfinance  # noqa: F401  fail at startup, not on the first request

        self.yf = yfinance
        self.index = index
        self.watchlist = watchlist
        self.heatmap_max = heatmap_max
        self._caps: dict[str, float] = {}
        self._caps_at = 0.0

    def _download(self, tickers: list[str], period: str, interval: str, threads: bool) -> dict[str, Any]:
        df = self.yf.download([yahoo(t) for t in tickers], period=period, interval=interval, group_by="ticker",
                              auto_adjust=False, progress=False, threads=threads)
        out = {}
        for t in tickers:
            try:
                frame = df[yahoo(t)].dropna(subset=["Close"])
            except KeyError:
                continue
            if len(frame):
                out[t] = frame
        return out

    def _closes(self, tickers: list[str], period: str, interval: str = "1d") -> dict[str, Any]:
        out = self._download(tickers, period, interval, threads=len(tickers) > 20)
        missing = [t for t in tickers if t not in out]
        if missing:  # yfinance's threaded download sometimes drops a few; retry them once, serially
            out.update(self._download(missing, period, interval, threads=False))
        return out

    def _market_caps(self, symbols: list[str]) -> dict[str, float]:
        missing = [s for s in symbols if s not in self._caps]
        if missing or time.time() - self._caps_at > DAY:
            todo = symbols if time.time() - self._caps_at > DAY else missing

            def cap(s: str) -> tuple[str, float]:
                try:
                    return s, float(self.yf.Ticker(yahoo(s)).fast_info.market_cap or 0)
                except Exception:
                    return s, 0.0

            with ThreadPoolExecutor(8) as pool:
                self._caps.update(dict(pool.map(cap, todo)))
            self._caps_at = time.time()
        return {s: self._caps.get(s, 0.0) for s in symbols}

    def get(self, panel: str) -> Any:
        return getattr(self, f"_{panel}")()

    def _majorAssets(self) -> list[dict]:
        intraday = self._closes([y for *_, y, _ in MAJOR], "1d", "5m")
        daily = self._closes([y for *_, y, _ in MAJOR], "5d")
        rows = []
        for symbol, name, ticker, unit in MAJOR:
            if ticker not in intraday or ticker not in daily:
                continue
            closes = daily[ticker]["Close"]
            series = [float(v) for v in intraday[ticker]["Close"]]
            today = intraday[ticker].index[-1].date()
            prior = [float(v) for i, v in closes.items() if i.date() < today]
            prev = prior[-1] if prior else series[0]
            rows.append({"symbol": symbol, "name": name, "last": round(series[-1], 3), "unit": unit,
                         "change": _change(series[-1], prev, unit), "prevClose": round(prev, 4),
                         "intraday": [round(v, 4) for v in series]})
        if not rows:
            raise RuntimeError("yfinance returned no major assets")
        return rows

    def _ratesFx(self) -> list[dict]:
        data = self._closes([y for *_, y, _ in RATES_FX], "3mo")
        rows = []
        for symbol, name, ticker, unit in RATES_FX:
            if ticker not in data:
                continue
            v = [float(x) for x in data[ticker]["Close"]]
            rows.append({"symbol": symbol, "name": name, "last": round(v[-1], 3), "unit": unit,
                         "change": _change(v[-1], v[-2] if len(v) > 1 else v[-1], unit), "spark3m": v})
        if not rows:
            raise RuntimeError("yfinance returned no rates/FX rows")
        return rows

    def _watchlist(self) -> list[dict]:
        data = self._closes(self.watchlist, "1y")
        caps = self._market_caps(self.watchlist)
        names = self.index.names() if self.index else {}
        rows = []
        for s in self.watchlist:
            if s not in data:
                continue
            f = data[s]
            close = [float(v) for v in f["Close"]]
            vol = [float(v) for v in f["Volume"]]
            last = close[-1]
            avg_vol = sum(vol[-21:-1]) / max(1, len(vol[-21:-1]))
            row = {"symbol": s, "name": names.get(s, s), "marketCap": caps.get(s, 0.0), "last": round(last, 2),
                   "changePct": round((last / close[-2] - 1) * 100, 2) if len(close) > 1 else 0.0,
                   "spark60d": [round(v, 2) for v in close[-60:]],
                   "vs52wHighPct": round((last / max(float(v) for v in f["High"][-252:]) - 1) * 100, 1),
                   "vs200dPct": round((last / (sum(close[-200:]) / len(close[-200:])) - 1) * 100, 1),
                   "relVolume": round(vol[-1] / avg_vol, 2) if avg_vol else 0.0, "nextEarnings": ""}
            rows.append(row)
        if not rows:
            raise RuntimeError("yfinance returned no watchlist rows")
        return sorted(rows, key=lambda r: -r["marketCap"])

    def _heatmap(self) -> list[dict]:
        if not self.index:
            raise RuntimeError("heatmap needs an index member list")
        members = self.index.members()
        caps = self._market_caps([m["symbol"] for m in members])
        top = sorted(members, key=lambda m: -caps.get(m["symbol"], 0))[: self.heatmap_max]
        data = self._closes([m["symbol"] for m in top], "5d")
        rows = []
        for m in top:
            if m["symbol"] not in data or caps.get(m["symbol"], 0) <= 0:
                continue
            c = [float(v) for v in data[m["symbol"]]["Close"]]
            if len(c) < 2:
                continue
            rows.append({**m, "marketCap": caps[m["symbol"]], "changePct": round((c[-1] / c[-2] - 1) * 100, 2)})
        if not rows:
            raise RuntimeError("yfinance returned no heat map rows")
        return rows

    def _globe(self) -> dict:
        """1D move of each exchange's main index (last close vs the one before)."""
        data = self._closes(list(GLOBE_INDEXES.values()), "5d")
        moves = {}
        for ex, ticker in GLOBE_INDEXES.items():
            if ticker in data and len(data[ticker]) > 1:
                c = [float(v) for v in data[ticker]["Close"]]
                moves[ex] = round((c[-1] / c[-2] - 1) * 100, 2)
        if not moves:
            raise RuntimeError("yfinance returned no index moves")
        return {"moves": moves}

    def _sectorPerformance(self) -> list[dict]:
        data = self._closes([e for _, e in SECTORS], "1y")
        year = datetime.now().year
        rows = []
        for sector, etf in SECTORS:
            if etf not in data:
                continue
            closes = data[etf]["Close"]
            c = [float(v) for v in closes]
            ytd_base = next((float(v) for i, v in closes.items() if i.year == year), c[0])
            pct = lambda n: round((c[-1] / c[-1 - n] - 1) * 100, 2) if len(c) > n else 0.0  # noqa: E731
            rows.append({"sector": sector, "etf": etf, "d1": pct(1), "w1": pct(5), "m1": pct(21),
                         "ytd": round((c[-1] / ytd_base - 1) * 100, 1)})
        return rows
