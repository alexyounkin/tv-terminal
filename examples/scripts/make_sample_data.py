"""Write examples/sample-data.json: realistic-looking but entirely made-up market data.

Every number here is generated from a fixed random seed. Nothing is fetched.
Prices, changes, headlines, and calendar values are fiction for layout testing.
Market caps are rough round figures so the heat map looks plausible.
"""
import json
import math
import random
from pathlib import Path

random.seed(20261209)
OUT = Path(__file__).resolve().parent.parent / "sample-data.json"


def walk(n, start, vol, drift=0.0):
    x, out = start, []
    for _ in range(n):
        x *= 1 + random.gauss(drift, vol)
        out.append(round(x, 4))
    return out


def walk_to(n, end, vol):
    """A random walk that ends exactly at `end`, so every view shows the same last price."""
    back = walk(n - 1, end, vol)
    return list(reversed(back)) + [end]


def chg():
    return round(random.gauss(0.1, 1.4), 2)


# (ticker, name, sector, market cap in $B). Rough, rounded, illustrative only.
UNIVERSE = [
    ("AAPL", "Apple", "Technology", 3900), ("MSFT", "Microsoft", "Technology", 3600),
    ("NVDA", "Nvidia", "Technology", 4200), ("AVGO", "Broadcom", "Technology", 1500),
    ("ORCL", "Oracle", "Technology", 650), ("AMD", "AMD", "Technology", 380),
    ("CRM", "Salesforce", "Technology", 260), ("CSCO", "Cisco", "Technology", 270),
    ("ADBE", "Adobe", "Technology", 170), ("QCOM", "Qualcomm", "Technology", 180),
    ("TXN", "Texas Instruments", "Technology", 170), ("MU", "Micron", "Technology", 200),
    ("INTC", "Intel", "Technology", 160), ("IBM", "IBM", "Technology", 260),
    ("GOOGL", "Alphabet A", "Communication", 1750), ("GOOG", "Alphabet C", "Communication", 1600),
    ("META", "Meta", "Communication", 1700), ("NFLX", "Netflix", "Communication", 480),
    ("TMUS", "T-Mobile", "Communication", 260), ("DIS", "Disney", "Communication", 200),
    ("AMZN", "Amazon", "Consumer Disc.", 2400), ("TSLA", "Tesla", "Consumer Disc.", 1300),
    ("HD", "Home Depot", "Consumer Disc.", 380), ("MCD", "McDonald's", "Consumer Disc.", 220),
    ("BKNG", "Booking", "Consumer Disc.", 170), ("LOW", "Lowe's", "Consumer Disc.", 140),
    ("BRK.B", "Berkshire B", "Financials", 1050), ("JPM", "JPMorgan", "Financials", 800),
    ("V", "Visa", "Financials", 650), ("MA", "Mastercard", "Financials", 520),
    ("BAC", "Bank of America", "Financials", 380), ("WFC", "Wells Fargo", "Financials", 280),
    ("GS", "Goldman Sachs", "Financials", 240), ("MS", "Morgan Stanley", "Financials", 220),
    ("LLY", "Eli Lilly", "Health Care", 900), ("UNH", "UnitedHealth", "Health Care", 320),
    ("JNJ", "Johnson & Johnson", "Health Care", 450), ("ABBV", "AbbVie", "Health Care", 400),
    ("MRK", "Merck", "Health Care", 250), ("TMO", "Thermo Fisher", "Health Care", 210),
    ("ISRG", "Intuitive Surgical", "Health Care", 190), ("ABT", "Abbott", "Health Care", 220),
    ("WMT", "Walmart", "Consumer Staples", 850), ("COST", "Costco", "Consumer Staples", 420),
    ("PG", "Procter & Gamble", "Consumer Staples", 370), ("KO", "Coca-Cola", "Consumer Staples", 300),
    ("PEP", "PepsiCo", "Consumer Staples", 200), ("PM", "Philip Morris", "Consumer Staples", 260),
    ("XOM", "Exxon Mobil", "Energy", 480), ("CVX", "Chevron", "Energy", 300),
    ("COP", "ConocoPhillips", "Energy", 120),
    ("GE", "GE Aerospace", "Industrials", 300), ("CAT", "Caterpillar", "Industrials", 250),
    ("RTX", "RTX", "Industrials", 230), ("HON", "Honeywell", "Industrials", 140),
    ("UBER", "Uber", "Industrials", 190), ("UNP", "Union Pacific", "Industrials", 140),
    ("NEE", "NextEra", "Utilities", 160), ("SO", "Southern Co", "Utilities", 100),
    ("LIN", "Linde", "Materials", 210), ("SHW", "Sherwin-Williams", "Materials", 85),
    ("PLD", "Prologis", "Real Estate", 110), ("AMT", "American Tower", "Real Estate", 90),
]

heatmap = [
    {"symbol": s, "name": n, "sector": sec, "marketCap": cap * 1e9, "changePct": chg()}
    for s, n, sec, cap in UNIVERSE
]
# Dual share classes move together; make the sample reflect that.
by = {h["symbol"]: h for h in heatmap}
by["GOOG"]["changePct"] = round(by["GOOGL"]["changePct"] + random.uniform(-0.05, 0.05), 2)

assets = []
for sym, name, last, vol, unit in [
    ("SPX", "S&P 500 index", 6850.0, 0.003, "pct"), ("NDX", "Nasdaq 100 index", 24900.0, 0.004, "pct"),
    ("RUT", "Russell 2000", 2480.0, 0.005, "pct"), ("US10Y", "10Y Treasury yield %", 4.21, 0.002, "bp"),
    ("DXY", "Dollar index", 99.4, 0.0015, "pct"), ("WTI", "Crude oil $/bbl", 64.2, 0.006, "pct"),
    ("GOLD", "Gold $/oz", 4210.0, 0.004, "pct"), ("BTC", "Bitcoin $", 91500.0, 0.01, "pct"),
]:
    series = walk_to(78, last, vol / 6)
    prev = series[0] * (1 + random.gauss(0, vol / 2))
    final = series[-1]
    c = round((final - prev) * 100, 1) if unit == "bp" else round((final / prev - 1) * 100, 2)
    assets.append({"symbol": sym, "name": name, "last": round(final, 3 if unit == "bp" else 2),
                   "change": c, "unit": unit, "prevClose": round(prev, 4),
                   "intraday": [round(v, 4) for v in series]})

HEADLINES = [
    ("10:42", "Chipmakers extend gains as data-center orders stay strong", ["NVDA", "AVGO"]),
    ("10:15", "Treasury yields slip ahead of the Fed decision", ["US10Y"]),
    ("09:58", "Oil falls for a third session on supply outlook", ["WTI"]),
    ("09:31", "Stocks open mixed; small caps lead early trade", ["RUT"]),
    ("08:47", "Retailer beats estimates, lifts full-year outlook", ["WMT"]),
    ("08:30", "Weekly jobless claims come in below forecasts", []),
    ("07:55", "Bank shares steady as investors weigh rate path", ["JPM", "BAC"]),
    ("07:20", "Gold holds near record as dollar eases", ["GOLD", "DXY"]),
    ("06:45", "European markets edge higher in quiet trade", []),
    ("06:10", "Bitcoin swings after weekend rally", ["BTC"]),
]
news = [{"time": t, "headline": h, "source": "SAMPLE WIRE", "url": "https://example.com/sample-story",
         "tags": tags} for t, h, tags in HEADLINES]

calendar_today = [
    {"time": "08:30", "event": "Initial Jobless Claims", "forecast": "221K", "prior": "218K", "impact": "high"},
    {"time": "10:00", "event": "Wholesale Inventories MoM", "forecast": "0.1%", "prior": "0.0%", "impact": "low"},
    {"time": "10:30", "event": "EIA Crude Inventories", "forecast": "-1.2M", "prior": "+0.6M", "impact": "medium"},
    {"time": "14:00", "event": "FOMC Rate Decision", "forecast": "3.75%", "prior": "3.75%", "impact": "high"},
    {"time": "14:30", "event": "Fed Chair Press Conference", "forecast": "", "prior": "", "impact": "high"},
    {"time": "13:00", "event": "10Y Note Auction", "forecast": "", "prior": "4.17%", "impact": "medium"},
    {"time": "16:05", "event": "Earnings: sample software co.", "forecast": "EPS 1.12", "prior": "", "impact": "medium"},
    {"time": "16:30", "event": "API Crude Inventories", "forecast": "", "prior": "-2.1M", "impact": "low"},
]
calendar_week = [
    {"day": "WED", "time": "14:00", "event": "FOMC Rate Decision", "forecast": "3.75%", "prior": "3.75%"},
    {"day": "THU", "time": "08:30", "event": "CPI MoM", "forecast": "0.2%", "prior": "0.3%"},
    {"day": "THU", "time": "08:30", "event": "Core CPI YoY", "forecast": "2.9%", "prior": "3.0%"},
    {"day": "THU", "time": "13:00", "event": "30Y Bond Auction", "forecast": "", "prior": "4.69%"},
    {"day": "FRI", "time": "08:30", "event": "PPI MoM", "forecast": "0.2%", "prior": "0.1%"},
    {"day": "FRI", "time": "10:00", "event": "UMich Sentiment (prelim)", "forecast": "53.0", "prior": "51.8"},
    {"day": "MON", "time": "10:00", "event": "NAHB Housing Index", "forecast": "39", "prior": "38"},
    {"day": "MON", "time": "11:30", "event": "3M Bill Auction", "forecast": "", "prior": "3.71%"},
    {"day": "TUE", "time": "08:30", "event": "Retail Sales MoM", "forecast": "0.3%", "prior": "0.2%"},
    {"day": "TUE", "time": "08:30", "event": "Housing Starts", "forecast": "1.31M", "prior": "1.29M"},
    {"day": "TUE", "time": "09:45", "event": "S&P Global PMI (flash)", "forecast": "52.4", "prior": "52.1"},
    {"day": "WED", "time": "10:30", "event": "EIA Crude Inventories", "forecast": "", "prior": "-1.2M"},
    {"day": "WED", "time": "13:00", "event": "20Y Bond Auction", "forecast": "", "prior": "4.71%"},
]

watch_syms = ["NVDA", "AAPL", "MSFT", "AMZN", "GOOGL", "META", "AVGO", "TSLA", "BRK.B", "LLY", "JPM",
              "WMT", "V", "ORCL", "MA", "XOM", "NFLX", "COST", "JNJ", "HD", "ABBV", "AMD", "PG", "MU", "CAT"]
MONTHS = ["JAN", "FEB", "MAR"]
news_for = {s: (t, h) for t, h, tags in HEADLINES for s in tags}
watchlist = []
for s in watch_syms:
    h = by[s]
    cap = h["marketCap"] + (by["GOOG"]["marketCap"] if s == "GOOGL" else 0)
    last = round(random.uniform(60, 900), 2)
    spark = walk(60, last, 0.015)
    item = {
        "symbol": s, "name": h["name"].replace(" A", "").replace(" B", ""), "marketCap": cap,
        "last": round(spark[-1], 2), "changePct": h["changePct"],
        "spark60d": [round(v, 2) for v in spark],
        "vs52wHighPct": round(-abs(random.gauss(8, 7)), 1),
        "vs200dPct": round(random.gauss(5, 10), 1),
        "relVolume": round(abs(random.gauss(1.0, 0.45)) + 0.2, 2),
        "nextEarnings": f"{random.choice(MONTHS)} {random.randint(1, 28):02d}",
    }
    if s in news_for:
        item["latestNews"] = {"time": news_for[s][0], "headline": news_for[s][1]}
        item["newsCount"] = random.randint(1, 6)
    watchlist.append(item)
watchlist.sort(key=lambda w: -w["marketCap"])

rates_fx = []
for sym, name, last, vol, unit in [
    ("US2Y", "2Y Treasury", 3.52, 0.003, "bp"), ("US10Y", "10Y Treasury", 4.21, 0.002, "bp"),
    ("US30Y", "30Y Treasury", 4.82, 0.002, "bp"), ("DXY", "Dollar index", 99.4, 0.002, "pct"),
    ("EURUSD", "Euro", 1.162, 0.002, "pct"), ("USDJPY", "Yen", 155.3, 0.003, "pct"),
    ("WTI", "Crude oil", 64.2, 0.012, "pct"), ("BRENT", "Brent", 68.1, 0.012, "pct"),
    ("GOLD", "Gold", 4210.0, 0.008, "pct"), ("COPPER", "Copper", 5.12, 0.01, "pct"),
    ("NATGAS", "Natural gas", 4.35, 0.025, "pct"), ("BTC", "Bitcoin", 91500.0, 0.02, "pct"),
]:
    series = walk_to(63, last, vol)
    prev = series[-2]
    c = round((series[-1] - prev) * 100, 1) if unit == "bp" else round((series[-1] / prev - 1) * 100, 2)
    rates_fx.append({"symbol": sym, "name": name, "last": round(series[-1], 3), "change": c,
                     "unit": unit, "spark3m": [round(v, 4) for v in series]})

# Symbols on both boards show the same 1D change.
major = {a["symbol"]: a for a in assets}
for r in rates_fx:
    if r["symbol"] in major:
        r["change"] = major[r["symbol"]]["change"]

tenors = ["3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "20Y", "30Y"]
base = [3.78, 3.70, 3.60, 3.52, 3.55, 3.68, 3.89, 4.21, 4.71, 4.82]
curve = {"tenors": tenors, "today": base,
         "monthAgo": [round(v + random.uniform(0.02, 0.15), 2) for v in base]}

sectors = ["Technology", "Communication", "Consumer Disc.", "Financials", "Health Care",
           "Consumer Staples", "Energy", "Industrials", "Utilities", "Materials", "Real Estate"]
etf = {"Technology": "XLK", "Communication": "XLC", "Consumer Disc.": "XLY", "Financials": "XLF",
       "Health Care": "XLV", "Consumer Staples": "XLP", "Energy": "XLE", "Industrials": "XLI",
       "Utilities": "XLU", "Materials": "XLB", "Real Estate": "XLRE"}
sector_perf = [{"sector": s, "etf": etf[s], "d1": chg(), "w1": round(random.gauss(0.3, 2.2), 2),
                "m1": round(random.gauss(0.8, 4.0), 2), "ytd": round(random.gauss(12, 10), 1)}
               for s in sectors]

# Globe view: 1D index moves per exchange id (exchanges.json). Own seed, so adding this
# did not change any earlier sample value.
globe_rng = random.Random(1210)
EXCHANGE_IDS = ["NYSE", "TSX", "B3", "LSE", "EURONEXT", "XETRA", "SIX", "NSE", "SSE", "HKEX", "TSE", "SGX", "ASX"]
globe = {"moves": {e: round(globe_rng.gauss(0.0, 0.7), 2) for e in EXCHANGE_IDS}}

data = {
    "_notice": "SAMPLE DATA. Every value is made up for layout testing. Not market data. Do not trade on it.",
    "asOf": "2026-12-09T10:45:00-05:00",
    "heatmap": heatmap, "majorAssets": assets, "news": news,
    "calendarToday": calendar_today, "calendarWeek": calendar_week,
    "watchlist": watchlist, "ratesFx": rates_fx, "yieldCurve": curve, "sectorPerformance": sector_perf,
    "globe": globe,
}
OUT.write_text(json.dumps(data, indent=1) + "\n")
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
