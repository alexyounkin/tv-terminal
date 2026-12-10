# Example frames

A plain HTML/CSS/JS template (no build step, no dependencies) that renders four views from `sample-data.json`.

**All data here is sample data.** `scripts/make_sample_data.py` generates it from a fixed random seed. Prices, changes, headlines, and calendar values are made up. Market caps are rough round figures so the heat map looks plausible.

| File | What it is |
| --- | --- |
| `index.html`, `terminal.css`, `terminal.js` | The page: header, four views, heat map treemap, sparklines, logos, view switching, polling, cache |
| `globe.js`, `sessions.js` | Globe view: dotted globe, labels, by-region list, session timeline; exchange session math |
| `exchanges.json` | Exchange-hours table: id, city, coordinates, time zone, regular hours, lunch break. Holidays not handled. |
| `land-dots.json` | Land dot grid from Natural Earth 1:110m land (public domain), made by `scripts/make_land_dots.py` |
| `tests/` | `node --test examples/tests/*.test.mjs`; `session-cases.json` is shared with the backend tests |
| `config.js` | Settings: `logoSource` (logo URL template or list; default `[]` = letter tiles) |
| `sample-data.json` | Sample data in the shapes a real backend would return |
| `scripts/make_sample_data.py` | Regenerates the sample data |
| `render.mjs` | Renders the views to `renders/*.png` at 1920×1080 (`VIEWS=globe` for one) |
| `renders/` | `markets.png`, `watchlist.png`, `macro.png`, `globe.png` |

Run:

```bash
python3 -m http.server 8765    # then open http://localhost:8765/
```

Left/Right switch views. `?view=watchlist` opens one view, `?at=<ISO time>` freezes the clock (and turns off polling), `?data=<url>` loads another JSON file with the same shape, `?logos=<template>` overrides `logoSource`.

## Logos

Logos are off by default: `logoSource` is `[]`, so every ticker gets a letter tile. No logo files ship with this kit (they are trademarks). To turn logos on, set `logoSource` in `config.js`:

- A folder you fill yourself: `["./logos/{TICKER}.svg"]`. `examples/logos/` is git-ignored. [LOGOS.md](LOGOS.md) lists the 62 SVG files used for the screenshots, with the source and license of each (Simple Icons, CC0; Wikimedia Commons, public domain).
- A logo service you choose, as a URL template. `config.js` has Financial Modeling Prep's public logo images as a commented example (transparent marks, no key; personal, non-commercial use only under FMP's terms).

Tokens: `{TICKER}` (BRK.B), `{TICKER_DASH}` (BRK-B), `{ticker}` (brk.b). Each ticker tries the templates in order; when none loads, it gets a letter tile.

How marks are drawn:

- Full-color marks sit straight on the tile, with no background box and a soft shadow. On heat map tiles big enough to hold it, the mark is scaled to the tile (up to 64px) with the ticker and change under it; smaller tiles, and wordmarks too wide to read at that size, show text only.
- `needsWhite` checks the mark's pixels against its background. When most of them are close to it in brightness and color (a red logo on a red tile, a black logo on a dark row), that mark shows in white (the `#mono` filter in `index.html`) on that background only. This needs CORS on the image host to read pixels; local files are fine. Without it the color mark is always used.
- Some logos are app-icon squares with an opaque background baked in (a white square, for example). `isBoxed` checks whether the image's corners are opaque; those keep their square, clipped to rounded corners.
- In the watchlist, a small mark (26px high) sits left of the ticker, with no box. Wordmarks wider than 9:1 keep the letter tile.

The `markets.png` and `watchlist.png` renders show logos from a local `logos/` folder filled from [LOGOS.md](LOGOS.md) (`LOGOS="./logos/{TICKER}.svg" node render.mjs`). Those files are not in the repo.

Things to look at in `terminal.js`:

- `mergeShareClasses`: GOOGL+GOOG (and other dual classes) become one tile with summed cap and cap-weighted change.
- `squarify`: squarified treemap, used twice (sectors, then companies).
- `VIEWS[].sources`: each view lists the data it needs and its refresh interval. `show()` stops the old view's timers before it starts the new one, so only the visible view polls.
- `isQuiet`: nights and weekends poll at most every 30 minutes.
- `load`: in-memory cache with TTL, plus a last good copy in `localStorage` for errors and instant repaint.

## More pages you can build

[PROMPT.md](../PROMPT.md#example-pages-you-can-build) describes four more views with a free data source, remote behavior, polling rules, and a copy-paste prompt for each: a YouTube tracker, a systems/deployments status page, a regime tab you define from public series, and your own watchlist exported from TradingView ([sample file](watchlists/sample-tradingview-watchlist.txt)).
