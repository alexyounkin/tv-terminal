// MARKET TERMINAL settings. Edit this file; terminal.js reads window.TERMINAL_CONFIG.
window.TERMINAL_CONFIG = {
  // Company logos for the heat map and the watchlist. Letter tiles show when a logo is missing.
  // A URL template, or a list tried in order. Tokens: {TICKER} (BRK.B), {TICKER_DASH} (BRK-B), {ticker} (brk.b).
  // Leave empty for letter tiles only. No logo files ship with this kit (trademarks); see LEGAL.md.
  //
  // Local folder you fill yourself (examples/logos/ is git-ignored):
  //   logoSource: ["./logos/{TICKER}.svg", "./logos/{TICKER}.png"],
  // A logo service you choose (read its terms first), for example:
  //   logoSource: "https://logo-service.example.com/{TICKER_DASH}.png",
  logoSource: [],
};
