// MARKET TERMINAL settings. Edit this file; terminal.js reads window.TERMINAL_CONFIG.
window.TERMINAL_CONFIG = {
  // Company logos for the heat map and the watchlist. A URL template, or a list tried in order.
  // Tokens: {TICKER} (BRK.B), {TICKER_DASH} (BRK-B), {ticker} (brk.b). A ticker with no logo
  // gets a letter tile. Set [] for letter tiles only.
  //
  // Default: [] (letter tiles). Logos are off by default.
  //
  // To use Financial Modeling Prep's public logo images (transparent PNGs, no key needed),
  // replace the line below with this. This is a choice you make, not part of the kit: FMP's
  // terms allow personal, non-commercial use only. See DATA-SOURCES.md and LEGAL.md. No logo
  // files ship with the kit.
  //   logoSource: [
  //     "https://images.financialmodelingprep.com/symbol/{TICKER_DASH}.png",
  //     "https://financialmodelingprep.com/image-stock/{TICKER_DASH}.png",
  //   ],
  //
  // A local folder you fill yourself instead (examples/logos/ is git-ignored):
  //   logoSource: ["./logos/{TICKER}.svg", "./logos/{TICKER}.png"],
  logoSource: [],
};
