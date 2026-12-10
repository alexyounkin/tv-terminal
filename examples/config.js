// MARKET TERMINAL settings. Edit this file; terminal.js reads window.TERMINAL_CONFIG.
window.TERMINAL_CONFIG = {
  // Company logos for the heat map and the watchlist. A URL template, or a list tried in order.
  // Tokens: {TICKER} (BRK.B), {TICKER_DASH} (BRK-B), {ticker} (brk.b). A ticker with no logo
  // gets a letter tile. Set [] for letter tiles only.
  //
  // Default: [] (letter tiles). Logos are off by default.
  //
  // A local folder you fill yourself (examples/logos/ is git-ignored). The README screenshots
  // use this, with the SVG files listed in LOGOS.md. Nothing is fetched at run time:
  //   logoSource: ["./logos/{TICKER}.svg"],
  //
  // Or Financial Modeling Prep's public logo images (transparent PNGs, no key needed). This is
  // a choice you make, not part of the kit: FMP's terms allow personal, non-commercial use only.
  // See DATA-SOURCES.md and LEGAL.md.
  //   logoSource: [
  //     "https://images.financialmodelingprep.com/symbol/{TICKER_DASH}.png",
  //     "https://financialmodelingprep.com/image-stock/{TICKER_DASH}.png",
  //   ],
  logoSource: [],
};
