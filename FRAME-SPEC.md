# Frame spec (1920×1080)

The screen is a fixed 1920×1080 canvas. Every frame shares the same header and a panel grid under it. The renders in [examples/renders/](examples/renders/) follow this spec exactly.

## Shared frame

| Region | Size | Content |
| --- | --- | --- |
| Header | 1920×52, 2px accent rule under it | App name block (accent fill), view name, date, a clear SAMPLE/STALE marker when it applies, view tabs (current one highlighted), clock with time zone |
| Body | 1920×1028, 8px padding, 8px gutters | The view's panels |

Panel anatomy: 1px border, a 40px title bar (accent title on the left in caps, dim units or source on the right), then the body. A panel never scrolls. Rows that do not fit are dropped.

Type and color:

- Monospace for numbers, tickers, and times; a sans face for names and headlines. Self-host the fonts.
- Minimum 20px for body rows, 24px for the main number in a row, 13px only for secondary labels.
- Black background. One accent (amber in the example). Green up, red down, gray flat. Times in the accent color.
- Numbers right-aligned with tabular figures. Signed changes always show `+` or `-`, except zero.

## View 1: MARKETS

```
+----------------------------------------------+----------------------------+
| S&P 500 HEAT MAP                    1250×560 | MAJOR ASSETS       654×560 |
| sector groups, tiles sized by market cap     | 8 rows: symbol + name,     |
|                                              | intraday sparkline, last,  |
|                                              | change                     |
+----------------------------------------------+----------------------------+
| TOP NEWS                            1250×444 | TODAY              654×444 |
| 8 rows: time, headline, source               | econ calendar, ET, sorted  |
+----------------------------------------------+----------------------------+
```

Heat map:

- Squarified treemap. Area is proportional to market cap. Two levels: sectors first, then companies inside each sector.
- Merge dual share classes before layout: GOOGL+GOOG, BRK.A+BRK.B, FOXA+FOX, NWSA+NWS. Sum the caps, use the cap-weighted change, show the primary ticker. Without this, one company shows twice and gets double the area.
- Color: diverging scale on 1D %, gray at 0, full green at +3% and full red at -3%, clipped.
- Logos: on tiles big enough, the company's full-color mark sits directly on the tile (no chip or box), scaled to the tile up to 64px, with the ticker and change under it. When the mark would vanish on the tile color (a red logo on a red tile, a black logo on a dark tile), it shows in white. Smaller tiles, and wordmarks too wide to read, show text only. App-icon logos with a baked-in opaque square keep the square with rounded corners. Logos come from `logoSource`.
- Labels: ticker (bold) and change, centered. Font size scales with the tile's square root area, 10–34px. Hide labels in tiles too small to hold them. Sector name in a small caps strip at the top of each sector block when the block is big enough.
- Source of members: a public index member list (see DATA-SOURCES.md). Refresh members weekly, caps daily, changes every minute in market hours.

Top news:

- Ranked list, newest or most relevant first. Your ranking is your choice; the simplest is time order with duplicates removed (same story from several feeds).
- Each row: time (HH:MM, local), headline (one line, ellipsis), source name. A headline always links to the source (the link matters when the same page is opened on a desktop).
- Optional: a small chip with a related ticker and its change when a headline names one.

Major assets:

- Eight rows: two equity indexes or ETFs, small caps, the 10-year yield, the dollar, oil, gold, bitcoin. Swap in what you follow.
- Sparkline: today's intraday series with a dashed baseline at the previous close; line color by sign vs that baseline.
- Change in % for prices, in basis points for yields.

Today:

- The day's economic releases and events in ET, sorted by time. Each row: impact dot (high red, medium amber, low gray), time, event name, forecast and prior on the right.
- Past events dimmed; the next upcoming event highlighted.

## View 2: WATCHLIST

One full-width panel. 25 rows at about 36px each.

| Column | Rule |
| --- | --- |
| Tile | Small full-color mark (26px high, no box) left of the ticker, white when the color can't be seen on the dark row; letter tile when no logo is set, it fails to load, or it is a wordmark too wide to read |
| Ticker, Name | Ticker bold, name dim |
| Mkt cap | `$4.20T`, `$850B` |
| Last | Price, 2 decimals under 1000 |
| 1D | Signed %, colored |
| 60D | Sparkline of 60 daily closes |
| vs 52W hi | Signed %, almost always negative |
| vs 200D | Signed % vs 200-day average |
| RVOL | Volume vs 20-day average volume, highlight at 1.5× or more |
| Earn | Next earnings date |
| Latest | Time and headline of the newest story that names the ticker, ellipsis |

Sort by market cap, re-sorted once a day so rows do not jump during the session.

## View 3: MACRO

```
+------------------------+------------------------+---------------------------+
| RATES · FX · COMMOD.   | US TREASURY CURVE      | CALENDAR · NEXT 7 DAYS    |
| 640×1028               | 620×510                | 628×1028                  |
| 12 rows: symbol, 3M    | today (solid) vs       | day, time, event,         |
| sparkline, last, 1D    | 1M ago (dashed)        | forecast and prior        |
|                        +------------------------+                           |
|                        | SECTOR PERFORMANCE     |                           |
|                        | 11 sector ETFs, colored|                           |
|                        | cells 1D 1W 1M YTD     |                           |
+------------------------+------------------------+---------------------------+
```

- Rates/FX/commodities: 2Y, 10Y, 30Y Treasury; dollar index, EURUSD, USDJPY; WTI, Brent, gold, copper, natural gas; bitcoin. Yields change in bp.
- Treasury curve: tenors 3M to 30Y from the Treasury's daily par yield curve (or FRED). Two lines, a 0.25% grid.
- Sector performance: the 11 SPDR sector ETFs, sorted by 1D. Cell color uses the heat map scale, with a wider clip for longer windows (1D ±1%, 1W ±2%, 1M ±4%, YTD ±10%).
- Calendar: next 7 days, a divider between days.
- A symbol that appears on two views must show the same last price and change on both.

## View 4: GLOBE

```
+-------------------------------------------------------+---------------------+
| WORLD EXCHANGES                              1452×672 | BY REGION   444×672 |
| dotted globe, centred on the longitude where it is    | AMERICAS / EUROPE / |
| midday, tilted 22° north; night side dimmed;          | ASIA-PACIFIC:       |
| exchange markers; labels in two side columns with     | status, next change,|
| leader lines: id + country, index name + 1D + time    | index 1D            |
+-------------------------------------------------------+---------------------+
| SESSIONS · NEXT 18 HOURS                                         1904×332   |
| one row per exchange: id · country · index, local time, runs from 4h ago   |
| to 14h                                                                      |
| ahead, lunch breaks as gaps, bright = the run trading now, NOW line        |
+-----------------------------------------------------------------------------+
```

- Globe: orthographic projection drawn on a canvas. Land is a dot grid (about 3,400 dots from Natural Earth 1:110m land, public domain). Dot size and opacity fall toward the limb. Day/night uses the sun's position (subsolar longitude from UTC, declination from the day of year): night dots are dark, with a soft twilight band. A faint 30° graticule.
- Markers: open = cyan with a ring, lunch = amber, closed = gray. Only markers on the visible side are drawn and labelled.
- Exchange codes alone are unclear, so every place that shows a code also shows the country and the main index: globe labels ("XETRA  GERMANY" over "DAX -1.20% 16:45"), region rows (code over "Germany · DAX"), and timeline rows ("XETRA · Germany · DAX"). Country and short index names live in `exchanges.json` (`country`, `indexShort`).
- Labels: markers far left or right of centre take that side; markers near the centre go to the column with fewer labels. Each column is sorted by marker height and spaced at least 54px apart, so clusters (London, Paris, Frankfurt, Zurich) fan out without overlap.
- By region: two-line rows; code with "country · index" under it, then the status word (OPEN, LUNCH, CLOSED) in the marker colour with the next change under it ("CLOSES 5H 15M", "LUNCH IN 1H 00M", "RESUMES 30M", or "OPENS 9H 45M"), then the main index's 1D change.
- Sessions: from the exchange-hours table (`examples/exchanges.json`): regular hours in local time, with lunch breaks. Holidays, half days, and auctions are **not** handled; the panel title says so.
- Redraw once a minute from local state (the clock moves the globe, the statuses, and the NOW line). Index moves refresh with the `globe` panel every 60 seconds. A redraw takes about 80 ms on a desktop CPU slowed 6×.

## View switching

- Left/Right cycle through views and wrap around (when no detail is open). Handle `event.key` and `keyCode` 37/39.
- `?view=<id>` opens a view directly. Keep the URL in sync so a reload stays on the same view.
- The tabs in the header show where you are. By default there is no other navigation: no hover states, no tooltips.
- Optional remote interaction (see "Example pages you can build" in [PROMPT.md](PROMPT.md#example-pages-you-can-build)): Up/Down (keyCode 38/40) move a visible focus box, OK (Enter, keyCode 13) opens a detail such as a chart or an article, Back (keyCode 27) closes it, and Left/Right switch views only when nothing is open.
- On switch: stop the old view's polling, paint from cache at once, then fetch what is stale.

## States

- Loading: panel title plus a dim "Loading" line. Never a spinner that runs forever.
- Stale: data older than 3× its refresh interval gets a "STALE" marker in the panel's title bar.
- Error with no cached data: one dim line saying what failed. The rest of the screen keeps working.
- Quiet hours (nights and weekends): a small "QUIET · NEXT REFRESH HH:MM" note in the header.
