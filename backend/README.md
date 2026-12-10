# Backend

A small Python server (FastAPI + uvicorn, nothing else required) that serves the page in `examples/` and one JSON endpoint per panel. It runs with no keys: every panel starts on the sample provider, and you switch panels to real sources one at a time.

Why Python: the free data tools this kit points to (yfinance, FRED clients, pandas) are Python, and FastAPI plus uvicorn are the only two runtime dependencies. HTTP and RSS parsing use the standard library.

## Run

```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # add -r requirements-yfinance.txt for the optional yfinance provider
uvicorn terminal_backend.main:app --port 8000
# open http://localhost:8000/
```

The page asks `/api/health` on load. When the backend answers, it reads `/api/<panel>`; when you open `examples/` with a plain file server instead, it reads `sample-data.json`. The SAMPLE DATA badge stays until no panel uses the sample provider.

## Endpoints

| Path | Returns |
| --- | --- |
| `GET /api/health` | `{ok, auth, sources}`: which provider serves each panel. Public. |
| `GET /api/<panel>` | `{panel, source, asOf, stale, quiet, data}`. `data` has the same shape as that key in `examples/sample-data.json`. 503 when the feed has failed and there is no copy yet. |
| `GET /`, static files | The page from `examples/` |
| `/pair`, `/approve`, `/api/pair/*` | TV pairing (only when `AUTH_MODE=pair`) |

Panels: `heatmap`, `majorAssets`, `news`, `calendarToday`, `calendarWeek`, `watchlist`, `ratesFx`, `yieldCurve`, `sectorPerformance`, `globe`.

`/api/globe` returns `{moves, sessions}`. `moves` (1D change of each exchange's main index) comes from the panel's provider. `sessions` is computed by the server on every request from `examples/exchanges.json`: status, next change, local time, and trading runs from 4 hours ago to 14 hours ahead. Holidays, half days, and auctions are not handled. The page computes the same sessions itself once a minute (`examples/sessions.js`); both are tested against the same cases.

## Providers

Pick a provider per panel with `SOURCES` (see `.env.example`). Keys live only in environment variables on the server; no response ever contains one.

| Provider | Panels | Needs | Notes |
| --- | --- | --- | --- |
| `sample` | all | nothing | Reads `examples/sample-data.json`. The default for every panel. |
| `fred` | `yieldCurve`, `ratesFx`, `calendarWeek`, `calendarToday` | `FRED_API_KEY` (free) | End-of-day data, usually a day behind. The calendar lists major US releases from FRED's release dates, with their usual ET times; add FOMC days with `FOMC_DATES`. No forecast/prior values (those are a paid product). |
| `rss` | `news` | `RSS_FEEDS` | Headline, source, time, and link only. Never article text. `Name|https://…` sets the source label. |
| `yfinance` | `majorAssets`, `ratesFx`, `watchlist`, `heatmap`, `sectorPerformance`, `globe` | `pip install -r requirements-yfinance.txt` | **Unofficial, personal use only. Check Yahoo's terms.** The heat map takes members from a public index list (`INDEX_MEMBERS_URL`) and the largest `HEATMAP_MAX` by market cap. The first heat map load fetches market caps and takes about 20 seconds; caps then refresh daily. |

To add a source, subclass `Provider` in `terminal_backend/providers/`, list the panels it serves, return data in the sample shapes from `get(panel)`, and register it in `providers/__init__.py`. Licensed APIs (see DATA-SOURCES.md) fit the same interface.

## Cache

Every panel has its own server-side cache entry with a TTL (15 s for major assets up to 1 h for the weekly calendar, see `config.TTL`).

- Only one upstream fetch runs per panel at a time; other requests wait for it.
- When a fetch fails, the panel backs off for 90 seconds: no upstream calls, and the last good copy is served with `stale: true`. With no copy yet, the endpoint returns 503 and the page keeps its own last good copy.
- Quiet hours (default 20:00 to 04:00 ET, plus weekends): every TTL is at least 30 minutes. The page also polls only every 30 minutes then, so a host that scales to zero can sleep.

## TV auth (optional, off by default)

| `AUTH_MODE` | How a TV gets in | Needs |
| --- | --- | --- |
| `off` | Open. For a home network. | |
| `token` | Open `https://host/?token=<TV_TOKEN>` once. The server swaps the token for a device cookie and removes it from the URL. | `TV_TOKEN`, `SECRET_KEY` |
| `pair` | The TV shows a 6-letter code. On your phone, open `https://host/approve`, enter the code, a name for the TV, and the admin password. The TV picks up its cookie within a few seconds. | `ADMIN_PASSWORD`, `SECRET_KEY` |

The device cookie is HttpOnly, SameSite=Lax, Secure on HTTPS, valid for a year, and signed with `SECRET_KEY`. It only opens the read-only page and data. Nothing is stored server-side, so it survives restarts. To sign out one TV, add its name to `REVOKED_DEVICES`; to sign out all, change `SECRET_KEY`. Codes expire after 10 minutes and work once; 5 wrong approvals from one address lock it out for 10 minutes. Pairing codes live in memory, so run a single instance (the deploy guide sets this).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Covers the cache (TTL, stale copy, 90 s backoff, one fetch at a time), auth (token, pairing, cookie signing, rate limit, revocation), the RSS/FRED/index parsers with fixtures, quiet hours, and a smoke run of every panel on the sample provider. No keys or network needed.
