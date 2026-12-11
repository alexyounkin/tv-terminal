# TV Terminal Starter Kit

A starter kit for building your own Bloomberg-style market screen for a TV, with a Fire TV stick as the target. It holds a prompt you give to a coding agent, a frame spec for a 1920×1080 screen, a working HTML example with four views on sample data, a list of free and paid data sources with their terms, and the Fire TV notes you need to keep a page on screen all day.

Not affiliated with or endorsed by Bloomberg L.P. 'Bloomberg-style' describes the layout only.

It is not a product. The examples use made-up sample numbers; bring your own data.

Using an AI agent? Point it at [AGENTS.md](AGENTS.md).

## Recommended data vendors

Starting points, all from [DATA-SOURCES.md](DATA-SOURCES.md), which has the full list and each source's terms. Terms and plans change: check them for your use.

Free:

- **FRED** (St. Louis Fed): Treasury yields, dollar, oil, CPI and other macro series, plus release dates. Free API key; some series are third-party copyrighted.
- **US Treasury**: daily par yield curve, 1M–30Y. Public domain.
- **SEC EDGAR** (`data.sec.gov`): filings, company facts, shares outstanding. Free; send a User-Agent with contact details and stay under about 10 requests per second.
- **Public RSS feeds**: headlines with links. Show headline, source, time, and a link only; no article text.
- **yfinance**: quotes, history, market caps. Unofficial, personal use only; check Yahoo's terms.

Paid (plans, real-time rights, and exchange fees differ):

- **Massive** (formerly Polygon.io): US stocks, options, indices, FX, crypto; REST and WebSocket.
- **Tiingo**: end-of-day and IEX intraday prices, news, fundamentals.
- **Financial Modeling Prep**: prices, fundamentals, earnings and economic calendars.
- **Finnhub**: prices, company news, earnings and economic calendars.

License: MIT, see [LICENSE](LICENSE). Covers this repo's code and docs only; data feeds, libraries and logos keep their own terms (see [LEGAL.md](LEGAL.md)).

![Markets view, rendered from sample data](examples/renders/markets.png)

| Watchlist | Macro |
| --- | --- |
| ![Watchlist view](examples/renders/watchlist.png) | ![Macro view](examples/renders/macro.png) |

![Globe view: exchanges on a globe centred where it is midday, sessions by region, and an 18-hour session timeline](examples/renders/globe.png)

## What is in here

| File | What it is for |
| --- | --- |
| [PROMPT.md](PROMPT.md) | The starter prompt. Paste it into a coding agent to build your own terminal. Also four example pages with their own prompts: YouTube tracker, systems status, regime tab, and your TradingView watchlist. |
| [FRAME-SPEC.md](FRAME-SPEC.md) | The 1920×1080 grid and the rules for each panel. |
| [examples/](examples/) | Plain HTML/JS template: four views (Markets, Watchlist, Macro, Globe) rendered from `sample-data.json`, plus PNG renders. |
| [backend/](backend/) | Small Python server: serves the page and `/api/<panel>` from FRED, RSS, a public index list, or yfinance, with caching, backoff, and optional TV auth. |
| [DEPLOY.md](DEPLOY.md) | Run locally, then Cloud Run or Fly.io, HTTPS, env vars, and pointing the Fire TV at it. |
| [DATA-SOURCES.md](DATA-SOURCES.md) | Free and paid data sources, with what their terms allow. |
| [FIRE-TV.md](FIRE-TV.md) | Silk browser setup, a native Vega OS wrapper, older Fire OS, and a TV pairing pattern. |
| [vega-wrapper/](vega-wrapper/) | Minimal Vega OS WebView app template (placeholder URL). |
| [LEGAL.md](LEGAL.md) | Data redistribution, feed terms, trademarks. Read it before you publish anything. |

## Quick start

Look at the example (no install, no build):

```bash
cd examples
python3 -m http.server 8765
# open http://localhost:8765/  and press Left/Right to switch views
```

Logos are off by default: tickers show letter tiles. The screenshots above show logos from a local `examples/logos/` folder of SVG files, which is git-ignored and not in this repo. To get the same look, fill that folder from the sources in [examples/LOGOS.md](examples/LOGOS.md) (Simple Icons, CC0, and Wikimedia Commons files marked public domain) and set `logoSource` in `examples/config.js` (see [examples/README.md](examples/README.md#logos) and [LEGAL.md](LEGAL.md)). Logos are trademarks of their owners.

URL options: `?view=markets|watchlist|macro|globe`, `?at=2026-12-09T10:45:00-05:00` to freeze the clock, `?data=my-data.json` to point at your own file with the same shape.

Render the four PNGs again (`VIEWS=globe` renders one):

```bash
cd examples
npm i puppeteer-core
python3 -m http.server 8765 &
CHROME=/path/to/chrome node render.mjs
```

Tests for the page's session math (Node 20+): `node --test examples/tests/*.test.mjs`.

Run it with the backend (sample data until you add sources; see [backend/README.md](backend/README.md)):

```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
uvicorn terminal_backend.main:app --port 8000     # open http://localhost:8000/
```

Build your own:

1. Read [FRAME-SPEC.md](FRAME-SPEC.md) and change what you want on screen.
2. Pick sources from [DATA-SOURCES.md](DATA-SOURCES.md) and check their terms for your use.
3. Give [PROMPT.md](PROMPT.md) to a coding agent, with the frame spec and the example folder.
4. Or start from [backend/](backend/): set `SOURCES` and keys in `.env`, then follow [DEPLOY.md](DEPLOY.md).
5. Put it on the TV with [FIRE-TV.md](FIRE-TV.md): Silk first, the Vega wrapper when you want it to stay on.

## Prerequisites

- A Fire TV device and a TV that shows 1920×1080. A 4K TV also works; the page scales.
- A place to host one HTTPS page and a small backend that fetches and caches data (any host works).
- Python 3 to run the sample generator and a local server; Node 20+ for the render script and the Vega app.
- For the native app: an Amazon Developer account and the Vega SDK (see [FIRE-TV.md](FIRE-TV.md)).
- API keys for whatever data sources you choose. Keep them on the server, never in the page.
