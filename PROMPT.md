# Starter prompt

Copy everything in the block below into a coding agent (Claude Code, Codex, Cursor, or similar). Attach or point it at `FRAME-SPEC.md`, `DATA-SOURCES.md`, and the `examples/` folder from this kit. Edit the bracketed parts first.

```text
Build me a market terminal page for my TV. It is a single web page, shown fullscreen on a
Fire TV at 1920x1080, that I read from across the room. It runs all day without anyone
touching it. Use FRAME-SPEC.md for the layout and examples/ as the visual reference.

## Views
Four views. The remote's Left/Right buttons switch between them (handle both
event.key "ArrowLeft"/"ArrowRight" and keyCode 37/39, since some TV WebViews only set keyCode).
Also accept ?view=<id> in the URL.

1. MARKETS: S&P 500 heat map (top left), top news (bottom left), major assets with
   intraday sparklines (top right), today's economic calendar (bottom right).
2. WATCHLIST: one full-width table of [my 25 tickers / the top 25 S&P names by market cap]:
   logo (or letter tile), ticker, name, market cap, last, 1D %, 60-day sparkline, % vs 52-week high,
   % vs 200-day average, relative volume, next earnings date, latest headline.
3. MACRO: rates / FX / commodities with 3-month sparklines, the US Treasury curve today
   vs one month ago, sector ETF performance (1D/1W/1M/YTD), and the next 7 days of
   US economic releases.
4. GLOBE: a dotted globe centred where it is midday with the night side dimmed, exchange
   markers with leader-line labels in two side columns, a by-region list (OPEN/LUNCH/CLOSED,
   time to the next change, index 1D), and an 18-hour session timeline with a NOW line.
   Sessions come from a written exchange-hours table; say that holidays are not handled.
   Land from Natural Earth (public domain). Redraw once a minute.

## Layout rules
- Fixed 1920x1080 canvas. No scrolling, no hover states, no tooltips. By default the page is
  read-only: the remote only switches views.
- Optional remote interaction (see "Example pages you can build" in PROMPT.md): Up/Down
  (keyCode 38/40) move a visible focus box, OK (Enter, keyCode 13) opens a detail such as a
  chart or an article, Back (keyCode 27) closes it, and Left/Right switch views only when
  nothing is open. Check the key codes on your device.
- Text must be readable from 3 meters: body text 20px or larger, key numbers 24px or larger.
- Black background, one accent color for panel titles and times, green up, red down,
  gray flat. Show "-0.0%" as "0.0%".
- Every panel has a title bar with a short label on the right (units, window, source).
- If a list has more items than fit, drop the extra rows. Never shrink text to fit.
- The header shows the app name, the view name, the date, a clock in [America/New_York],
  and the view tabs with the current one highlighted.
- Logos: a config option `logoSource` (URL template or list, with {TICKER} tokens) for a
  local folder I fill or a logo service I pick. Letter tiles are the fallback. Never commit
  logo image files. Draw full-color marks straight on
  the tile with no chip, scaled to the tile, above the ticker and change. When a logo would
  vanish on its background (dark on dark, red on a red tile), use its white version there.
  Small mark with no box left of the ticker in tables.

## Heat map
- Squarified treemap. Tile area = market cap. Group tiles by GICS sector, largest first.
- Merge dual share classes into one company before layout (GOOGL+GOOG, BRK.A+BRK.B,
  FOXA+FOX, NWSA+NWS): add the caps, use the cap-weighted change, show one ticker.
- Color by 1D % change on a diverging scale clipped at +/-3%. Gray at 0.
- Show ticker and change only when the tile is big enough to read them.

## Data
- A small backend fetches from the sources in DATA-SOURCES.md that I choose:
  [list your sources]. API keys live only on the server, never in the page.
- The backend caches every source with its own TTL and serves the last good copy when
  the upstream fails. The page also keeps a last good copy (localStorage) so a reload
  paints at once.
- One endpoint per panel, returning JSON in the shapes used by examples/sample-data.json.
- News shows headline, source, time, and links to the original. No article text.

## Polling
- Only the visible view polls. Each view declares its sources and intervals; switching
  views stops the old timers and starts the new ones.
- Suggested intervals in market hours: major assets 15s, watchlist 30s, heat map and
  news 60s, rates 60s, calendar 10 min.
- Quiet hours: on weekends and from 20:00 to 04:00 [ET], poll at most every 30 minutes.
- Stop polling when document.hidden is true; refresh once when the page is visible again.
- Back off on errors (double the interval, cap at 10 min) and show a small "STALE"
  marker on a panel whose data is older than 3x its interval.

## Long-running TV page
- Reload the whole page once every few hours, and when the browser comes back online.
- No memory growth: replace DOM nodes per render, clear timers on view change.
- No console errors at idle. No fonts or scripts from third-party CDNs.

## Deliverables
- The page, the backend, and a README with run and deploy steps.
- A screenshot script (headless Chrome, 1920x1080) that renders each view to PNG, and the
  four PNGs. Check them by eye: no overlapping text, no empty panels, no cut-off numbers.
- Tests for the parts with logic: share-class merge, treemap areas, quiet hours,
  view switching, cache fallback.

Do not add trading signals, recommendations, or anything that tells me what to buy or sell.
```

## Tips

- Start from `examples/` so the agent copies the layout, then swap `sample-data.json` for your backend.
- Ask for one view at a time if your agent loses track on long tasks.
- Before you put it on the TV, leave it open in a desktop browser for a few hours and check the memory use.

## Example pages you can build

The template ships four views. These are four more you can add as views of your own. Each one lists what it shows, a free data source, how the remote works on it, how it polls, and a prompt to paste into your agent. The data below is placeholder; bring your own channels, services, and tickers.

Rules that apply to every page here:

- **D-pad.** By default a page is read-only and the remote only switches views. Interaction is optional: Up/Down (38/40) move a visible focus box through the rows on the page. OK sends Enter (13) on most Fire TV WebViews; use it to open a detail for the focused row, such as a chart or an article. Back (keyCode 27) closes the detail. Left/Right (key `ArrowLeft`/`ArrowRight`, keyCode 37/39) switch views only when nothing is open. Check the key codes on your device. Home belongs to the system.
- **Poll only while active.** A page declares its sources and intervals. Its timers start when the view becomes visible and stop when you switch away or the screen is hidden. Quiet hours (nights, weekends) stretch every interval to at least 30 minutes. The server caches each source and backs off after a failure, so the TV never calls a provider directly.
- **Keys stay on the server.** The page only ever talks to your backend.

### 1. YouTube tracker

**Shows:** the best-performing recent videos from a list of channels you pick, over a 3, 5, or 7-day window. Each row: thumbnail, title, channel, age, views, and a score (views ÷ the channel's usual views). Favorite channels get a boost. The highlighted video shows a QR code so you can open it on your phone.

**Data:**
- No key: each channel's public RSS feed, `https://www.youtube.com/feeds/videos.xml?channel_id=<CHANNEL_ID>`. It lists the latest 15 uploads with title, publish time, thumbnail, and a view count (`media:statistics`).
- With a free key: YouTube Data API v3. `channels.list` gives the uploads playlist, `playlistItems.list` the videos, `videos.list` the statistics. All three cost 1 quota unit per call (the default quota is 10,000 units a day); avoid `search.list`, which costs 100. Follow the YouTube API Services terms, including how thumbnails are shown.
- QR codes: generate them in the page with a small MIT-licensed QR library; no network call needed.

**D-pad:** Up/Down move through the list; the QR panel follows the highlight. Enter cycles the window (3 → 5 → 7 days).

**Polling:** every 30 minutes while the view is visible (video stats move slowly, and the API has a daily quota). Nothing between.

**Starter prompt:**

```text
Add a YOUTUBE view to my market terminal (same frame, header, and rules as the other views).
Channels: [paste channel IDs, one per line; mark favorites with *].
- Backend: a `youtube` provider. Read each channel's RSS feed
  (https://www.youtube.com/feeds/videos.xml?channel_id=ID). If YOUTUBE_API_KEY is set, use the
  Data API instead (channels.list -> uploads playlist, playlistItems.list, videos.list; never
  search.list). Cache 30 minutes. Keep the key on the server.
- Score = views / median views of that channel's last 15 uploads. Favorites x1.5.
  Rank the top 12 from the last 3, 5, or 7 days (default 5).
- Rows: thumbnail, title (one line), channel, age ("2D 4H"), views ("1.2M"), score ("3.4x").
- Right side: a QR code (MIT-licensed QR library, generated in the page) for the highlighted
  video's watch URL, with the title under it.
- Remote: Up/Down move the highlight, Enter cycles 3/5/7 days. Left/Right stay view switching.
- Poll only while this view is visible, every 30 minutes; nothing during quiet hours.
- Add placeholder sample data (made-up titles and channel names) to sample-data.json.
```

### 2. Systems / deployments status

**Shows:** one row per thing you run (services, scheduled jobs, deploys): name, status (green OK, amber late or running, red failed or stale), last run, how long ago, the expected interval, and a short message. A summary line on top: "12 OK · 1 LATE · 0 FAILED".

**Data:**
- GitHub Actions: `GET /repos/{owner}/{repo}/actions/workflows/{workflow}/runs?branch=main&per_page=1` with a fine-grained token limited to read-only "Actions" on the repos you list. Gives status, conclusion, and time.
- Any HTTP health endpoint: a `GET` that returns 200 (and optionally JSON with a timestamp).
- Jobs without an API: have the job write a heartbeat (a timestamp in a file, a bucket object, or a tiny `POST /api/heartbeat/<name>` on your backend). Freshness = now − last heartbeat.

**D-pad:** Up/Down move the highlight; Enter expands the row (last 5 runs with times and messages).

**Polling:** every 60 seconds while the view is visible, each check cached on the server for 60 seconds, with a 90-second backoff per check after a failure.

**Starter prompt:**

```text
Add a SYSTEMS view to my market terminal.
Checks (edit this list): [name, type (github-actions | http | heartbeat), target, expected interval]
  e.g. "nightly-export, github-actions, my-org/my-repo nightly.yml, 24h"
       "api, http, https://api.example.com/health, 1m"
       "backup, heartbeat, backup, 24h"
- Backend: a `systems` provider that runs each check (GitHub token from env, read-only
  Actions scope), caches 60 s, backs off 90 s per check after a failure.
- Status: green = last run OK and fresh; amber = running, or older than 1x the interval;
  red = failed, or older than 2x the interval, or the check itself errored.
- Rows sorted red, amber, green; then by name. Summary line on top.
- Remote: Up/Down highlight, Enter shows the last 5 runs, Back closes them. Left/Right switch views when nothing is open.
- Poll every 60 s only while this view is visible.
- Placeholder sample data with made-up service names.
```

### 3. Regime tab

**Shows:** a market "regime" you define yourself from a few public series: the current regime in large type, the share of recent days spent in each regime, and a chart with one line per regime (its rolling share over the last year), so four regimes give four lines. This is a way to summarize conditions, not a signal; say so on the page.

**Example definition (replace with your own):** two yes/no questions make four regimes.

| | Volatility calm (VIX below its 1-year median) | Volatility high (VIX above its 1-year median) |
| --- | --- | --- |
| **Trend up** (S&P 500 above its 200-day average) | Calm uptrend | Volatile uptrend |
| **Trend down** | Calm downtrend | Volatile downtrend |

**Data:** FRED (free key): `SP500` (S&P 500 daily close) and `VIXCLS` (VIX close). Others you might use: `DGS10` (10-year yield), `T10Y2Y` (10-year minus 2-year spread), `BAMLH0A0HYM2` (high-yield spread). Read the FRED terms on third-party series in DATA-SOURCES.md.

**D-pad:** Up/Down change the share window (20, 60, 120 days). Enter shows the rule card (how each regime is defined).

**Polling:** once an hour while the view is visible (the inputs are daily).

**Starter prompt:**

```text
Add a REGIME view to my market terminal. I define the regimes; you implement them as written.
Inputs from FRED (key on the server): SP500 and VIXCLS, daily, 2 years of history.
Regimes (edit): trend = S&P 500 above/below its 200-day average;
                volatility = VIX above/below its 1-year median.
                -> Calm uptrend, Volatile uptrend, Calm downtrend, Volatile downtrend.
- Panel 1: today's regime in large type, the date of the last input, and how many days
  it has held.
- Panel 2: share of the last N days in each regime (N = 20 / 60 / 120, Up/Down to change).
- Panel 3: one line per regime = its rolling 60-day share over the last year (4 lines,
  0-100%, one color per regime, legend on the right).
- Enter shows a card with the rule for each regime.
- Footer: "A summary of conditions, not a trading signal."
- Poll once an hour while visible. Placeholder sample data in sample-data.json.
- Tests: the regime of a few hand-made days, and the rolling shares adding up to 100%.
```

### 4. Your own watchlist (from TradingView)

**Shows:** the Watchlist view with your tickers instead of the default list, grouped by your sections.

**How:** in TradingView, open the watchlist, click "Advanced view", then "Download list as TXT". Paste that file to your agent with the prompt below, or drop it in the repo and point the backend at it.

**File format:** comma-separated `EXCHANGE:SYMBOL` entries (TradingView's import uses the same format). In exports, an entry starting with `###` is a section name. Example (generic tickers): [examples/watchlists/sample-tradingview-watchlist.txt](examples/watchlists/sample-tradingview-watchlist.txt)

```text
###MEGA CAP,NASDAQ:AAPL,NASDAQ:MSFT,NASDAQ:NVDA,###ETFS,AMEX:SPY,NASDAQ:QQQ,###CRYPTO,COINBASE:BTCUSD
```

Symbol mapping your agent needs (for yfinance; other providers have their own rules):

| TradingView | yfinance | Note |
| --- | --- | --- |
| `NASDAQ:AAPL`, `NYSE:JPM`, `AMEX:SPY` | `AAPL`, `JPM`, `SPY` | drop the exchange |
| `NYSE:BRK.B` | `BRK-B` | share class: dot becomes dash |
| `LSE:SHEL` | `SHEL.L` | London suffix |
| `XETR:SAP` | `SAP.DE` | Xetra suffix |
| `TSE:7203` | `7203.T` | Tokyo suffix |
| `COINBASE:BTCUSD` | `BTC-USD` | crypto pair |
| futures, spreads, indicators | skip | list what was skipped |

**D-pad and polling:** as in the Watchlist view: Up/Down scroll when the list is longer than the screen, sections stay as headers; poll every 30 seconds only while the view is visible.

**Starter prompt:**

```text
I want this watchlist. Here is my TradingView export:
[paste the .txt contents]
- Parse it: comma-separated EXCHANGE:SYMBOL entries; "###Name" starts a section.
- Map symbols for my price provider (yfinance: drop US exchanges, BRK.B -> BRK-B,
  LSE -> .L, XETR -> .DE, TSE -> .T, COINBASE:BTCUSD -> BTC-USD). Skip what can't be priced
  and tell me which ones.
- Save it as watchlists/mine.txt and load it in the backend (WATCHLIST_FILE env var), keeping
  my order and sections. Section names show as header rows in the Watchlist view.
- If more rows than fit, Up/Down scroll by a page. Poll every 30 s only while visible.
- Add a test that parses examples/watchlists/sample-tradingview-watchlist.txt.
```
