// Render the three example frames to PNG at 1920x1080.
// Setup:  npm i puppeteer-core   (uses your installed Chrome/Chromium; set CHROME=/path/to/chrome)
// Run:    python3 -m http.server 8765   (in examples/), then in another shell: node render.mjs
import puppeteer from "puppeteer-core";

const CHROME = process.env.CHROME || "google-chrome";
const BASE = process.env.BASE || "http://localhost:8765/index.html";
const AT = "2026-12-09T10:45:00-05:00"; // freeze the clock so frames match the sample data
// Optional logo URL template, loaded at render time only, e.g. LOGOS="./logos/{TICKER}.png".
const LOGOS = process.env.LOGOS || "";

const browser = await puppeteer.launch({ executablePath: CHROME, args: ["--no-sandbox", "--hide-scrollbars"] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
for (const view of (process.env.VIEWS || "markets,watchlist,macro,globe").split(",")) {
  const logos = LOGOS ? `&logos=${encodeURIComponent(LOGOS)}` : "";
  await page.goto(`${BASE}?view=${view}&at=${encodeURIComponent(AT)}${logos}`, { waitUntil: "networkidle0" });
  await page.waitForSelector(`body[data-ready="${view}"]`);
  await page.screenshot({ path: `renders/${view}.png` });
  console.log(`renders/${view}.png`);
}
await browser.close();
