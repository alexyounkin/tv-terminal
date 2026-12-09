# Example frames

A plain HTML/CSS/JS template (no build step, no dependencies) that renders three views from `sample-data.json`.

**All data here is sample data.** `scripts/make_sample_data.py` generates it from a fixed random seed. Prices, changes, headlines, and calendar values are made up. Market caps are rough round figures so the heat map looks plausible.

| File | What it is |
| --- | --- |
| `index.html`, `terminal.css`, `terminal.js` | The page: header, three views, heat map treemap, sparklines, logos, view switching, polling, cache |
| `config.js` | Settings: `logoSource` (logo URL template or list; empty = letter tiles) |
| `sample-data.json` | Sample data in the shapes a real backend would return |
| `scripts/make_sample_data.py` | Regenerates the sample data |
| `render.mjs` | Renders the three views to `renders/*.png` at 1920×1080 |
| `renders/` | `markets.png`, `watchlist.png`, `macro.png` |

Run:

```bash
python3 -m http.server 8765    # then open http://localhost:8765/
```

Left/Right switch views. `?view=watchlist` opens one view, `?at=<ISO time>` freezes the clock (and turns off polling), `?data=<url>` loads another JSON file with the same shape, `?logos=<template>` overrides `logoSource`.

## Logos

No logo files ship with this kit (they are trademarks). Set `logoSource` in `config.js`:

- A folder you fill yourself: `["./logos/{TICKER}.svg", "./logos/{TICKER}.png"]`. `examples/logos/` is git-ignored.
- A logo service you choose, as a URL template: `"https://logo-service.example.com/{TICKER_DASH}.png"`. Read its terms first.

Tokens: `{TICKER}` (BRK.B), `{TICKER_DASH}` (BRK-B), `{ticker}` (brk.b). Each ticker tries the templates in order; when none loads, it gets a letter tile. On big heat map tiles the logo sits on a small chip above the ticker; in the watchlist it sits left of the ticker. A light logo gets a dark chip when the image allows CORS pixel reads.

The PNGs in `renders/` loaded logos at render time from a public logo URL (`LOGOS="<template>" node render.mjs`). No logo files were saved.

Things to look at in `terminal.js`:

- `mergeShareClasses`: GOOGL+GOOG (and other dual classes) become one tile with summed cap and cap-weighted change.
- `squarify`: squarified treemap, used twice (sectors, then companies).
- `VIEWS[].sources`: each view lists the data it needs and its refresh interval. `show()` stops the old view's timers before it starts the new one, so only the visible view polls.
- `isQuiet`: nights and weekends poll at most every 30 minutes.
- `load`: in-memory cache with TTL, plus a last good copy in `localStorage` for errors and instant repaint.
