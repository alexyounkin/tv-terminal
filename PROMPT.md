# Starter prompt

Copy everything in the block below into a coding agent (Claude Code, Codex, Cursor, or similar). Attach or point it at `FRAME-SPEC.md`, `DATA-SOURCES.md`, and the `examples/` folder from this kit. Edit the bracketed parts first.

```text
Build me a market terminal page for my TV. It is a single web page, shown fullscreen on a
Fire TV at 1920x1080, that I read from across the room. It runs all day without anyone
touching it. Use FRAME-SPEC.md for the layout and examples/ as the visual reference.

## Views
Three views. The remote's Left/Right buttons switch between them (handle both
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

## Layout rules
- Fixed 1920x1080 canvas. No scrolling, no hover states, no tooltips. Nothing is clickable.
- Text must be readable from 3 meters: body text 20px or larger, key numbers 24px or larger.
- Black background, one accent color for panel titles and times, green up, red down,
  gray flat. Show "-0.0%" as "0.0%".
- Every panel has a title bar with a short label on the right (units, window, source).
- If a list has more items than fit, drop the extra rows. Never shrink text to fit.
- The header shows the app name, the view name, the date, a clock in [America/New_York],
  and the view tabs with the current one highlighted.
- Optional 4th view, GLOBE: a dotted globe centred where it is midday with the night side
  dimmed, exchange markers with leader-line labels in two side columns, a by-region list
  (OPEN/LUNCH/CLOSED, time to the next change, index 1D), and an 18-hour session timeline
  with a NOW line. Sessions come from a written exchange-hours table; say that holidays are
  not handled. Land from Natural Earth (public domain). Redraw once a minute.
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
  three PNGs. Check them by eye: no overlapping text, no empty panels, no cut-off numbers.
- Tests for the parts with logic: share-class merge, treemap areas, quiet hours,
  view switching, cache fallback.

Do not add trading signals, recommendations, or anything that tells me what to buy or sell.
```

## Tips

- Start from `examples/` so the agent copies the layout, then swap `sample-data.json` for your backend.
- Ask for one view at a time if your agent loses track on long tasks.
- Before you put it on the TV, leave it open in a desktop browser for a few hours and check the memory use.
