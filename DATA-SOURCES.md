# Data sources

Free and legal sources first, then paid options. Terms change: read the current terms of each source before you build on it, and again before you publish anything. The README lists a short set to start with; compare plans and terms for your own use.

Rule of thumb for a home screen: display only, nothing redistributed, delayed or end-of-day data where it is enough, API keys kept on your server.

## Free sources

| Need | Source | What it gives | Terms to know |
| --- | --- | --- | --- |
| Rates, macro series, release dates | **FRED** (St. Louis Fed) API, free key | Treasury yields (DGS2, DGS10, DGS30…), dollar index, oil, CPI and other series; `fred/releases/dates` for upcoming release dates | Free with an API key. Some series are owned by third parties and are marked "Copyright" in their notes; those need the owner's approval to republish. Attribute FRED. See the FRED API Terms of Use. |
| Treasury curve | **US Treasury** daily par yield curve (home.treasury.gov, and the Fiscal Data API) | Daily yields for 1M–30Y | US government data, public domain. |
| Auctions | **TreasuryDirect** upcoming and recent auction data | Auction dates and results | US government data, public domain. |
| Economic calendar | **BLS**, **BEA**, **Census** release schedules; the **Federal Reserve** FOMC calendar | Dates and times for CPI, jobs, GDP, retail sales, FOMC | Public domain schedules. Forecast values are not included; consensus forecasts are a paid product. |
| Company filings | **SEC EDGAR** APIs (`data.sec.gov`) | Filings, company facts, shares outstanding | Free. Send a User-Agent with your name and email, and stay under the fair-access rate limit (about 10 requests per second). |
| Index members | **Wikipedia** "List of S&P 500 companies", also as a CSV in the `datasets/s-and-p-500-companies` repo on GitHub (the backend's default `INDEX_MEMBERS_URL`) | Ticker, name, GICS sector | CC BY-SA 4.0. Attribute it. A member list is not a license to the index or its data; "S&P 500" is a trademark of S&P Dow Jones Indices. |
| Index members (alt) | ETF issuer holdings files (for example the daily holdings file of an S&P 500 ETF) | Members and weights | Published for investors to read; check the issuer's site terms before automated download. |
| News | **Public RSS feeds** | Headlines, links, times | Show headline, source, time, and a link back. Do not copy or cache article text. Government feeds (Federal Reserve, SEC, BLS press releases) are public domain. Publisher feeds are free to read but usually "personal, non-commercial use"; read each publisher's RSS terms. |
| Prices (unofficial) | **yfinance** (Python library that reads Yahoo Finance) | Quotes, history, market caps, earnings dates | **Unofficial, personal use only. Check Yahoo's terms.** Not licensed or supported by Yahoo, can break without notice, and Yahoo's terms limit use of its data to personal, non-commercial use. Fine for a screen in your own home; not for anything public. |
| Company logos | **Financial Modeling Prep** logo images (`images.financialmodelingprep.com/symbol/{TICKER}.png`, legacy `financialmodelingprep.com/image-stock/{TICKER}.png`) | Transparent PNG brand marks by ticker, no API key | Off by default; a commented example in `examples/config.js`. FMP's terms: personal, non-business, non-commercial use only; no display or redistribution to others. Logos are also the companies' trademarks. Or fill a local `logos/` folder yourself. |
| Land outlines (Globe view) | **Natural Earth** 1:110m land (naturalearthdata.com, via the `natural-earth-vector` repository) | Coastlines, turned into a dot grid in `examples/land-dots.json` | Public domain. No permission or attribution needed (credit is welcome). |
| Exchange hours (Globe view) | Each exchange's own website | Regular hours, lunch breaks, time zones in `examples/exchanges.json` | Facts written by hand for this kit. Holidays, half days, and seasonal changes are not handled; check the exchange. |
| Crypto | Exchange public APIs (for example Coinbase or Kraken public market data) | Spot prices, candles | Free public endpoints with rate limits; read each exchange's API terms. |

## Paid options

These are common choices for licensed price and news data. Plans, prices, real-time vs delayed, and display rights differ, and exchange fees can apply for real-time data. Compare them for your own use.

| Provider | Typical coverage |
| --- | --- |
| Massive (formerly Polygon.io) | US stocks, options, indices, FX, crypto; REST and WebSocket |
| Tiingo | End-of-day and IEX intraday prices, news, fundamentals |
| Financial Modeling Prep (FMP) | Prices, fundamentals, earnings calendar, economic calendar |
| Finnhub | Prices, company news, earnings and economic calendars |
| Twelve Data | Stocks, FX, crypto, indicators |
| Alpaca | Market data with a brokerage account |
| Benzinga, Dow Jones, others | Licensed news feeds |

## Caching

- Cache every source on your server with its own TTL: quotes 15–60 s, news 1–5 min, members and caps daily, calendars hourly, curve daily.
- Serve the last good copy when an upstream fails, with its timestamp so the page can mark it stale.
- One upstream call serves every screen. Never let the TV call a paid API directly.
- Keep fetched data out of git.
