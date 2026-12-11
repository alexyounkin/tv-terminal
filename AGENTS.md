# AGENTS.md

**If you are an AI agent helping someone set this up, start here.** Work through the steps in order. Ask the questions in step 2 before you write code. Keep the user's answers in a short notes file so later steps can use them.

## 1. Show the example first

Let the user see what they are building before anything else.

```bash
cd examples
python3 -m http.server 8765
# open http://localhost:8765/  (Left/Right switch views: Markets, Watchlist, Macro, Globe)
```

Everything in it is made-up sample data. The PNGs in `examples/renders/` show the same four views if a browser isn't handy.

## 2. Ask the user

Ask these one at a time, and offer the default in brackets.

1. **Device.** Fire TV with Vega OS (newer sticks), Fire TV with older Fire OS, or any browser? They can check under Settings > My Fire TV > About. [any browser first, then the TV]
2. **Views.** Which of the four example views do they want (Markets, Watchlist, Macro, Globe)? Any of the extra pages in [PROMPT.md, "Example pages you can build"](PROMPT.md#example-pages-you-can-build) (YouTube tracker, systems status, regime tab)? [Markets + Watchlist]
3. **Watchlist.** Which tickers? Offer the TradingView import: in TradingView, open the watchlist, click "Advanced view", then "Download list as TXT", and paste the file. Format and symbol mapping: [PROMPT.md, "Your own watchlist"](PROMPT.md#4-your-own-watchlist-from-tradingview); sample: [examples/watchlists/sample-tradingview-watchlist.txt](examples/watchlists/sample-tradingview-watchlist.txt). [the default large-cap list]
4. **Data provider.** Free sources only, or a paid vendor they already use? See step 3. [free]

## 3. Explain the data choices

Use the "Recommended data vendors" list in [README.md](README.md) and the full table in [DATA-SOURCES.md](DATA-SOURCES.md). Say these plainly:

- **Free:** FRED (rates, macro series, release dates) needs a **free API key** from the St. Louis Fed. US Treasury and SEC EDGAR need no key. RSS feeds give headlines and links only.
- **yfinance** is an **unofficial** reader of Yahoo Finance, for **personal use only**. It is not licensed by Yahoo and can break without notice. Tell the user to **check Yahoo's terms** before they rely on it, and never to use it for anything public.
- **Paid** vendors (Massive, Tiingo, Financial Modeling Prep, Finnhub, and others in DATA-SOURCES.md) differ in plans, real-time rights, and exchange fees. The user compares them; you do not pick one for them.
- Keys go in `backend/.env` (copied from `.env.example`), never in the page and never in git.

## 4. Build the views

- Start from [PROMPT.md](PROMPT.md) (the starter prompt) and [FRAME-SPEC.md](FRAME-SPEC.md) (the 1920×1080 grid and per-panel rules). Edit the bracketed parts with the user's answers from step 2.
- Reuse `examples/` (plain HTML/CSS/JS, no build step) rather than starting a new framework. Add one view at a time and check it in a browser at 1920×1080.
- Re-render the PNGs with `examples/render.mjs` (see README) and look at them: no overlapping text, no empty panels, no cut-off numbers.

## 5. Run the backend locally

```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # add -r requirements-yfinance.txt only if the user chose yfinance
cp .env.example .env                     # fill only what they use
set -a && . ./.env && set +a
uvicorn terminal_backend.main:app --port 8000     # open http://localhost:8000/
```

- Move panels from sample data to real providers one at a time with `SOURCES` (see [backend/README.md](backend/README.md)). `GET /api/health` shows which provider serves each panel. The SAMPLE DATA badge stays until no panel uses sample data.
- Run the tests before and after changes: `pip install -r requirements-dev.txt && python -m pytest -q` in `backend/`, and `node --test examples/tests/*.test.mjs`.

## 6. Deploy and point the TV at it

- Follow [DEPLOY.md](DEPLOY.md): Cloud Run (min instances 0) or Fly.io (auto-stop). Turn on `AUTH_MODE=pair` or `token` for any public URL.
- Then [FIRE-TV.md](FIRE-TV.md): Silk for a first try; the Vega wrapper (`vega-wrapper/`, set `PAGE_URL`) to keep the screen on all day; the Android route for older Fire OS. Pair the TV once. For Vega updates, raise `build-number` and use `install-app` so the TV stays paired.

## 7. Rules to keep

- **Poll only the active view.** Each view's timers run only while it is visible; quiet hours (nights, weekends) poll at most every 30 minutes.
- **Cache on the server.** The TV talks only to the backend; the backend caches each source and backs off after failures. Never call a provider from the page.
- **No logos or vendor marks as the app's name or icon.** Company logos are trademarks: load them at run time only if the user chooses a source (`logoSource`), never commit logo files, and never use a logo, a vendor's name, or "Bloomberg" as the app name or icon.
- **Keep the line** "Not affiliated with or endorsed by Bloomberg L.P." in the README and in anything the user publishes.
- **Credit Natural Earth** for the Globe's land data (`examples/land-dots.json`). It is public domain, so credit is a courtesy, not a requirement; keep it anyway.
- **Read [LEGAL.md](LEGAL.md) before publishing anything**: a public URL, screenshots with real data, or a fork. No data redistribution, respect each feed's terms, and say the screen is not investment advice.
