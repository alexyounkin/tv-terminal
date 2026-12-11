# Legal notes

This is not legal advice. It lists the lines this kit is built to stay inside. Check each provider's current terms yourself before you build on it, and again before you make anything public.

## No data redistribution

- This repo ships no market data. `examples/sample-data.json` is generated from a random seed by `examples/scripts/make_sample_data.py`. Its prices, changes, headlines, and calendar values are fiction. Market caps are rough round figures so the heat map looks plausible.
- Most market data licenses allow personal display and forbid redistribution. A screen in your own home is display. A public website, a shared link, a hosted API, or a repo with a data dump is redistribution.
- Do not commit fetched data, caches, or database exports. Keep them out of git (`.gitignore`) and out of screenshots you publish.
- Exchange real-time data (prices during market hours) often carries exchange fees and "non-professional" declarations, even when the API is cheap. Delayed (15 min) or end-of-day data is the simple path for a home screen.

## Respect feed terms

- News: show the headline, the source name, the time, and a link to the original. Do not copy article bodies, do not cache full text, and do not strip the source name. If a feed's terms say "personal, non-commercial use", keep it that way.
- Keep to each API's rate limits and identify yourself when a source asks (SEC EDGAR asks for a User-Agent with contact details).
- Unofficial scrapers and libraries (for example `yfinance`) are not licensed by the site they read from. Use them for personal experiments only, and read the site's terms.

## Trademarks

- Company logos are trademarks. This repo contains no logo image files: `logoSource` in `examples/config.js` loads them at run time from a folder you fill (`examples/logos/`, git-ignored) or a logo service you pick under its terms, and letter tiles show when none is set. Do not commit logo files.
- Logos are off by default (`logoSource: []`). `config.js` keeps Financial Modeling Prep's public logo images as a commented example. Turning it on is a user choice, not a license: FMP's terms of service allow personal, non-business, non-commercial use and forbid showing its data to others. For anything shared or public, switch to a source whose terms cover it, or set `logoSource: []`.
- "Bloomberg", "Fire TV", "Silk", "Vega", "S&P 500", and other names belong to their owners. This kit only refers to them; it is not affiliated with or endorsed by any of them. Do not use their names or marks as your app's name or icon.
- The example name "MARKET TERMINAL" is a generic placeholder. Give your build its own name.

## Third-party

- The MIT license in [LICENSE](LICENSE) covers only this repo's own code, docs, and prompts.
- Dependencies listed in `backend/requirements*.txt` (and any library you add) keep their own licenses.
- `examples/land-dots.json` is derived from Natural Earth 1:110m land, which is public domain.
- Market data, news, and company logos are not covered by this license. Their providers' terms and the companies' trademarks apply (see above and [DATA-SOURCES.md](DATA-SOURCES.md)).

## Not investment advice

The screen shows numbers. It does not tell anyone what to buy or sell. If you share it, say so.
