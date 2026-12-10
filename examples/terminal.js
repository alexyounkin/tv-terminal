// MARKET TERMINAL example template. Plain JS, no build step, no dependencies.
// Renders three views from sample-data.json. Left/Right (keyCode 37/39) switch views.
"use strict";

const params = new URLSearchParams(location.search);
const DATA_URL = params.get("data") || "sample-data.json";
// When the backend serves this page, data comes from /api/<panel>; otherwise from the sample file.
let API = null;
async function detectApi() {
  if (params.get("data")) return null;
  try {
    const res = await fetch("api/health", { cache: "no-store" });
    const health = res.ok ? await res.json() : null;
    if (health?.ok) {
      // The SAMPLE DATA badge stays while any panel still uses the sample provider.
      const sample = Object.values(health.sources || {}).some((s) => s === "sample");
      document.querySelector(".sample-badge").hidden = !sample;
      return "api";
    }
  } catch {}
  return null;
}
const FIXED_NOW = params.get("at") ? new Date(params.get("at")) : null;
// Settings live in config.js (window.TERMINAL_CONFIG). ?logos=<template> overrides logoSource.
const CONFIG = { logoSource: [], ...(window.TERMINAL_CONFIG || {}) };
if (params.get("logos") !== null) CONFIG.logoSource = params.get("logos");
const now = () => FIXED_NOW || new Date();
const TZ = "America/New_York";

// ---------- formatting ----------
const fmtTime = new Intl.DateTimeFormat("en-US", { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false });
const fmtDate = new Intl.DateTimeFormat("en-US", { timeZone: TZ, weekday: "short", month: "short", day: "2-digit", year: "numeric" });
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dir = (v) => (v > 0.005 ? "up" : v < -0.005 ? "down" : "flat");
function signed(v, d = 2, suf = "%") {
  const t = Math.abs(v).toFixed(d);
  const zero = Number(t) === 0;
  return `${zero ? "" : v > 0 ? "+" : "-"}${t}${suf}`;
}
const fp = (e) => [e.forecast && `F ${esc(e.forecast)}`, e.prior && `P ${esc(e.prior)}`].filter(Boolean).join(" · ");
const chgText = (a) => (a.unit === "bp" ? signed(a.change, 1, "bp") : signed(a.change));
function money(v) {
  if (v >= 1e12) return `$${(v / 1e12).toFixed(2)}T`;
  if (v >= 1e9) return `$${Math.round(v / 1e9)}B`;
  return `$${Math.round(v / 1e6)}M`;
}
function price(v) {
  const d = v >= 1000 ? 0 : v >= 10 ? 2 : 3;
  return v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
}

// ---------- sparkline (inline SVG) ----------
function sparkline(values, w = 150, h = 40, baseline = values[0]) {
  const lo = Math.min(...values, baseline), hi = Math.max(...values, baseline);
  const span = hi - lo || 1;
  const x = (i) => (i / (values.length - 1)) * w;
  const y = (v) => h - 2 - ((v - lo) / span) * (h - 4);
  const pts = values.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const color = values[values.length - 1] >= baseline ? "var(--up)" : "var(--down)";
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
    <line x1="0" x2="${w}" y1="${y(baseline)}" y2="${y(baseline)}" stroke="#3b4450" stroke-dasharray="2 3"/>
    <polyline points="${pts}" fill="none" stroke="${color}" stroke-width="2"/></svg>`;
}

// ---------- logos, with letter tiles as the fallback ----------
// logoSource is a URL template or a list of them, tried in order. Tokens:
// {TICKER} = BRK.B, {TICKER_DASH} = BRK-B, {ticker} = brk.b. Empty = letter tiles only.
const logos = new Map(); // symbol -> { url, w, h, boxed } for a logo that loaded, or null
function logoTemplates() {
  const src = CONFIG.logoSource;
  return (Array.isArray(src) ? src : [src]).filter(Boolean);
}
// Most marks are transparent PNGs and sit straight on the tile. Some are app-icon squares
// (an opaque background baked in, like a white square). Those keep their square, with
// rounded corners, so the baked-in background looks intended. Test: are the corners opaque?
// Reading pixels needs CORS; without it the mark is treated as transparent.
function isBoxed(img) {
  try {
    const n = 20;
    const c = document.createElement("canvas");
    c.width = c.height = n;
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0, n, n);
    const px = g.getImageData(0, 0, n, n).data;
    const corners = [[1, 1], [n - 2, 1], [1, n - 2], [n - 2, n - 2]];
    return corners.filter(([x, y]) => px[(y * n + x) * 4 + 3] > 200).length >= 3;
  } catch { return false; }
}
// A sample of the logo's opaque, non-white pixels, used to check it against its background.
// Reading pixels needs CORS (local files are fine); without it the color logo is always used.
function inkSample(img) {
  try {
    const n = 96, c = document.createElement("canvas");
    c.width = c.height = n;
    const g = c.getContext("2d");
    const k = Math.min(n / img.naturalWidth, n / img.naturalHeight);
    g.drawImage(img, 0, 0, img.naturalWidth * k, img.naturalHeight * k);
    const px = g.getImageData(0, 0, n, n).data, ink = [];
    for (let i = 0; i < px.length; i += 4) {
      if (px[i + 3] < 128 || (px[i] > 235 && px[i + 1] > 235 && px[i + 2] > 235)) continue;
      ink.push([px[i], px[i + 1], px[i + 2]]);
    }
    return ink.length ? ink : null;
  } catch { return null; }
}
function luminance(rgb) {
  const [r, g, b] = rgb.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
// True when the color logo would vanish on this background (most of its pixels are close to
// it in brightness and in color). That logo then uses its white version (the #mono filter).
function needsWhite(logo, bg) {
  if (!logo.ink) return false;
  const lb = luminance(bg);
  const seen = logo.ink.filter((p) => {
    const lp = luminance(p);
    const ratio = (Math.max(lp, lb) + 0.05) / (Math.min(lp, lb) + 0.05);
    return ratio >= 2.2 || Math.hypot(p[0] - bg[0], p[1] - bg[1], p[2] - bg[2]) >= 140;
  }).length;
  return seen / logo.ink.length < 0.6;
}
const PANEL_BG = [7, 9, 12];
function tryImage(url, cors, timeoutMs = 4000) {
  return new Promise((resolve) => {
    const img = new Image();
    if (cors) img.crossOrigin = "anonymous";
    const done = (ok) => { clearTimeout(t); img.onload = img.onerror = null; resolve(ok && img.naturalWidth > 0 ? img : null); };
    const t = setTimeout(() => done(false), timeoutMs);
    img.onload = () => done(true);
    img.onerror = () => done(false);
    img.src = url;
  });
}
async function preloadLogos(symbols) {
  const templates = logoTemplates();
  if (!templates.length) return;
  await Promise.all(symbols.filter((s) => !logos.has(s)).map(async (s) => {
    for (const t of templates) {
      const url = t.replaceAll("{TICKER}", s).replaceAll("{TICKER_DASH}", s.replace(".", "-")).replaceAll("{ticker}", s.toLowerCase());
      const img = (await tryImage(url, true)) || (await tryImage(url, false));
      if (img) {
        logos.set(s, { url, w: img.naturalWidth, h: img.naturalHeight, boxed: img.crossOrigin ? isBoxed(img) : false, ink: img.crossOrigin ? inkSample(img) : null });
        return;
      }
    }
    logos.set(s, null);
  }));
}
// Fit a w×h image inside a boxW×boxH box, keeping its aspect ratio.
function fitMark(boxW, boxH, w, h) {
  const k = Math.min(boxW / w, boxH / h);
  return { w: w * k, h: h * k };
}
function tile(symbol) {
  const logo = logos.get(symbol);
  // Very wide wordmarks are too small to read in a row: those keep the letter tile.
  if (logo && logo.w / logo.h <= 9) {
    const cls = logo.boxed ? "boxed" : needsWhite(logo, PANEL_BG) ? "mono" : "color";
    return `<span class="mark ${cls}"><img src="${esc(logo.url)}" alt=""></span>`;
  }
  let h = 0;
  for (const c of symbol) h = (h * 31 + c.charCodeAt(0)) % 360;
  return `<span class="tile" style="background:hsl(${h} 55% 62%)">${esc(symbol[0])}</span>`;
}

// ---------- heat map ----------
// Dual share classes are one company: merge them into one tile.
const SHARE_CLASS_PARENT = { GOOG: "GOOGL", "BRK.A": "BRK.B", FOX: "FOXA", NWS: "NWSA" };
function mergeShareClasses(rows) {
  const out = new Map();
  for (const r of rows) {
    const key = SHARE_CLASS_PARENT[r.symbol] || r.symbol;
    const cur = out.get(key);
    if (!cur) { out.set(key, { ...r, symbol: key, name: r.name.replace(/ [A-C]$/, "") }); continue; }
    const cap = cur.marketCap + r.marketCap;
    cur.changePct = (cur.changePct * cur.marketCap + r.changePct * r.marketCap) / cap;
    cur.marketCap = cap;
  }
  return [...out.values()];
}

// Squarified treemap (Bruls, Huizing, van Wijk). Returns [{item, x, y, w, h}].
function squarify(items, x, y, w, h, value = (d) => d.value) {
  const total = items.reduce((s, d) => s + value(d), 0);
  const scale = (w * h) / total;
  const nodes = items.map((d) => ({ d, a: value(d) * scale })).sort((p, q) => q.a - p.a);
  const out = [];
  let rect = { x, y, w, h };
  const worst = (row, side) => {
    const s = row.reduce((t, n) => t + n.a, 0);
    const mx = Math.max(...row.map((n) => n.a)), mn = Math.min(...row.map((n) => n.a));
    return Math.max((side * side * mx) / (s * s), (s * s) / (side * side * mn));
  };
  let row = [];
  const layoutRow = () => {
    const s = row.reduce((t, n) => t + n.a, 0);
    if (rect.w >= rect.h) {
      const cw = s / rect.h; let cy = rect.y;
      for (const n of row) { const ch = n.a / cw; out.push({ item: n.d, x: rect.x, y: cy, w: cw, h: ch }); cy += ch; }
      rect = { x: rect.x + cw, y: rect.y, w: rect.w - cw, h: rect.h };
    } else {
      const ch = s / rect.w; let cx = rect.x;
      for (const n of row) { const cw = n.a / ch; out.push({ item: n.d, x: cx, y: rect.y, w: cw, h: ch }); cx += cw; }
      rect = { x: rect.x, y: rect.y + ch, w: rect.w, h: rect.h - ch };
    }
    row = [];
  };
  for (const n of nodes) {
    const side = Math.min(rect.w, rect.h);
    if (row.length && worst([...row, n], side) > worst(row, side)) layoutRow();
    row.push(n);
  }
  if (row.length) layoutRow();
  return out;
}

function heatRGB(pct) {
  const t = Math.max(-1, Math.min(1, pct / 3));
  const base = [52, 58, 68];
  const end = t >= 0 ? [22, 150, 70] : [200, 40, 45];
  const k = Math.abs(t);
  return base.map((b, i) => Math.round(b + (end[i] - b) * k));
}
function heatColor(pct) {
  return `rgb(${heatRGB(pct).join(",")})`;
}

// Layout for a tile with a logo: mark on top, ticker, then change. Null when the tile is too small.
function planMark(w, h, chars) {
  if (w < 50 || h < 60) return null;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const ticker = clamp(Math.min(h * 0.14, (w * 0.8) / (chars * 0.68)), 10, 30);
  if (ticker < 12) return null;
  const change = ticker * 0.66;
  const gap = ticker * 0.35;
  const text = ticker + gap * 0.5 + change;
  const size = clamp(Math.min(w * 0.38, Math.sqrt(w * h) * 0.28, h - text - gap - 12), 0, 64);
  if (size < 28) return null;
  const top = (h - size - gap - text) / 2;
  const tickerY = top + size + gap + ticker / 2;
  return { size, top, ticker, change, tickerY, changeY: tickerY + ticker / 2 + gap * 0.5 + change / 2 };
}

function renderHeatmap(el, rows) {
  const W = el.clientWidth, H = el.clientHeight;
  const merged = mergeShareClasses(rows);
  const sectors = new Map();
  for (const r of merged) {
    if (!sectors.has(r.sector)) sectors.set(r.sector, { sector: r.sector, value: 0, members: [] });
    const s = sectors.get(r.sector); s.value += r.marketCap; s.members.push(r);
  }
  let svg = "";
  for (const s of squarify([...sectors.values()], 0, 0, W, H)) {
    const pad = 1, head = s.h > 60 && s.w > 90 ? 18 : 0;
    const cells = squarify(s.item.members, s.x + pad, s.y + pad + head, s.w - 2 * pad, s.h - 2 * pad - head, (d) => d.marketCap);
    svg += `<rect x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" fill="#000"/>`;
    if (head) svg += `<text class="sector-label" x="${s.x + 6}" y="${s.y + 14}">${esc(s.item.sector.toUpperCase())}</text>`;
    for (const c of cells) {
      const d = c.item;
      svg += `<rect x="${c.x + 1}" y="${c.y + 1}" width="${Math.max(0, c.w - 2)}" height="${Math.max(0, c.h - 2)}" fill="${heatColor(d.changePct)}"/>`;
      const fs = Math.max(10, Math.min(34, Math.sqrt(c.w * c.h) / 5));
      const logo = logos.get(d.symbol);
      const plan = logo && planMark(c.w, c.h, d.symbol.length);
      // Wide wordmarks get up to 2.4× the box width; one that would still be too short to read is skipped.
      const m = plan && fitMark(Math.min(c.w * 0.75, plan.size * 2.4), plan.size, logo.w, logo.h);
      if (plan && m.h >= 14) {
        // Color mark on the tile itself (no chip), ticker and change under it.
        const cx = c.x + c.w / 2, top = c.y + plan.top;
        const mx = cx - m.w / 2, my = top + (plan.size - m.h) / 2;
        if (logo.boxed) {
          const id = `clip-${d.symbol.replace(/\W/g, "")}`;
          svg += `<clipPath id="${id}"><rect x="${mx}" y="${my}" width="${m.w}" height="${m.h}" rx="${Math.min(m.w, m.h) * 0.22}"/></clipPath>`;
          svg += `<image href="${esc(logo.url)}" x="${mx}" y="${my}" width="${m.w}" height="${m.h}" clip-path="url(#${id})"/>`;
        } else {
          const filter = needsWhite(logo, heatRGB(d.changePct)) ? "mono" : "lift";
          svg += `<image href="${esc(logo.url)}" x="${mx}" y="${my}" width="${m.w}" height="${m.h}" filter="url(#${filter})"/>`;
        }
        svg += `<text x="${cx}" y="${c.y + plan.tickerY}" text-anchor="middle" dominant-baseline="middle" font-size="${plan.ticker}" font-weight="700">${esc(d.symbol)}</text>`;
        svg += `<text x="${cx}" y="${c.y + plan.changeY}" text-anchor="middle" dominant-baseline="middle" font-size="${plan.change}" opacity=".95">${signed(d.changePct)}</text>`;
      } else if (c.w > fs * 2.2 && c.h > fs * 2.1) {
        const cx = c.x + c.w / 2, cy = c.y + c.h / 2;
        svg += `<text x="${cx}" y="${cy - fs * 0.1}" text-anchor="middle" font-size="${fs}" font-weight="700">${esc(d.symbol)}</text>`;
        svg += `<text x="${cx}" y="${cy + fs * 0.95}" text-anchor="middle" font-size="${fs * 0.7}">${signed(d.changePct)}</text>`;
      }
    }
  }
  el.innerHTML = `<svg width="${W}" height="${H}">${svg}</svg>`;
}

// ---------- calendar helpers ----------
function minutesET(d) {
  const [hh, mm] = fmtTime.format(d).split(":").map(Number);
  return hh * 60 + mm;
}
const toMin = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };

// ---------- views ----------
// Each view declares the data it needs and how often. Only the visible view polls.
const VIEWS = [
  {
    id: "markets", title: "MARKETS", className: "v-markets",
    logos: (d) => mergeShareClasses(d.heatmap).map((r) => r.symbol),
    sources: { heatmap: 60_000, majorAssets: 15_000, news: 60_000, calendarToday: 600_000 },
    shell: () => `
      <section class="panel heat"><h2>S&amp;P 500 HEAT MAP <small>SIZE = MKT CAP · COLOR = 1D %</small></h2><div class="body" id="heat"></div></section>
      <section class="panel news"><h2>TOP NEWS <small>HEADLINES LINK TO SOURCE</small></h2><div class="body" id="news"></div></section>
      <section class="panel assets"><h2>MAJOR ASSETS <small>INTRADAY · LAST · CHG</small></h2><div class="body" id="assets"></div></section>
      <section class="panel today"><h2>TODAY <small>ECONOMIC CALENDAR · ET</small></h2><div class="body" id="today"></div></section>`,
    render(d) {
      renderHeatmap(document.getElementById("heat"), d.heatmap);
      document.getElementById("news").innerHTML = `<table class="rows news-list">${d.news.slice(0, 8).map((n) => `
        <tr><td class="t">${esc(n.time)}</td><td class="h">${esc(n.headline)}</td><td class="src">${esc(n.source)}</td></tr>`).join("")}</table>`;
      document.getElementById("assets").innerHTML = `<table class="rows asset-list">${d.majorAssets.map((a) => `
        <tr><td class="sym">${esc(a.symbol)}<span class="nm">${esc(a.name)}</span></td>
        <td>${sparkline(a.intraday, 170, 44, a.prevClose)}</td>
        <td class="num last">${price(a.last)}</td><td class="num chg ${dir(a.change)}">${chgText(a)}</td></tr>`).join("")}</table>`;
      const m = minutesET(now());
      const events = [...d.calendarToday].sort((a, b) => toMin(a.time) - toMin(b.time));
      const nextIdx = events.findIndex((e) => toMin(e.time) >= m);
      document.getElementById("today").innerHTML = `<table class="rows cal">${events.map((e, i) => `
        <tr class="${i === nextIdx ? "next" : toMin(e.time) < m ? "past" : ""}"><td class="t">${esc(e.time)}</td>
        <td class="e"><span class="impact ${e.impact}"></span>${esc(e.event)}</td>
        <td class="fp">${fp(e)}</td></tr>`).join("")}</table>`;
    },
  },
  {
    id: "watchlist", title: "WATCHLIST", className: "v-watchlist",
    logos: (d) => d.watchlist.map((w) => w.symbol),
    sources: { watchlist: 30_000 },
    shell: () => `<section class="panel"><h2>WATCHLIST · TOP 25 BY MARKET CAP <small>SORTED DAILY</small></h2><div class="body" id="watch"></div></section>`,
    render(d) {
      document.getElementById("watch").innerHTML = `<table class="rows watch">
        <tr><th></th><th>TICKER</th><th>NAME</th><th class="num">MKT CAP</th><th class="num">LAST</th><th class="num">1D</th>
        <th>60D</th><th class="num">VS 52W HI</th><th class="num">VS 200D</th><th class="num">RVOL</th><th class="num">EARN</th><th>LATEST</th></tr>
        ${d.watchlist.map((w) => `<tr><td>${tile(w.symbol)}</td><td class="sym">${esc(w.symbol)}</td><td class="nm">${esc(w.name)}</td>
        <td class="num dim">${money(w.marketCap)}</td><td class="num">${price(w.last)}</td>
        <td class="num ${dir(w.changePct)}">${signed(w.changePct)}</td><td>${sparkline(w.spark60d, 120, 26)}</td>
        <td class="num ${dir(w.vs52wHighPct)}">${signed(w.vs52wHighPct, 1)}</td><td class="num ${dir(w.vs200dPct)}">${signed(w.vs200dPct, 1)}</td>
        <td class="num ${w.relVolume >= 1.5 ? "up" : "dim"}">${w.relVolume.toFixed(2)}×</td><td class="num dim">${esc(w.nextEarnings)}</td>
        <td class="latest">${w.latestNews ? `<b>${esc(w.latestNews.time)}</b>${esc(w.latestNews.headline)}` : ""}</td></tr>`).join("")}</table>`;
    },
  },
  {
    id: "macro", title: "MACRO", className: "v-macro",
    sources: { ratesFx: 60_000, yieldCurve: 600_000, sectorPerformance: 300_000, calendarWeek: 3_600_000 },
    shell: () => `
      <section class="panel ratesfx"><h2>RATES · FX · COMMODITIES <small>3M · LAST · 1D</small></h2><div class="body" id="rf"></div></section>
      <section class="panel curve"><h2>US TREASURY CURVE <small>TODAY vs 1M AGO</small></h2><div class="body" id="curve"></div></section>
      <section class="panel sectors"><h2>SECTOR PERFORMANCE <small>1D · 1W · 1M · YTD</small></h2><div class="body" id="sec"></div></section>
      <section class="panel week"><h2>CALENDAR · NEXT 7 DAYS <small>US · ET</small></h2><div class="body" id="week"></div></section>`,
    render(d) {
      document.getElementById("rf").innerHTML = `<table class="rows rf">${d.ratesFx.map((a) => `
        <tr><td class="sym">${esc(a.symbol)}<span class="nm">${esc(a.name)}</span></td><td>${sparkline(a.spark3m, 170, 44)}</td>
        <td class="num last">${price(a.last)}</td><td class="num chg ${dir(a.change)}">${chgText(a)}</td></tr>`).join("")}</table>`;
      renderCurve(document.getElementById("curve"), d.yieldCurve);
      const cell = (v, k) => `<td class="cell" style="background:${heatColor(v / k)}">${signed(v, 1)}</td>`;
      document.getElementById("sec").innerHTML = `<table class="rows sec">
        <tr><th>SECTOR</th><th></th><th class="num">1D</th><th class="num">1W</th><th class="num">1M</th><th class="num">YTD</th></tr>
        ${[...d.sectorPerformance].sort((a, b) => b.d1 - a.d1).map((s) => `<tr><td>${esc(s.sector)}</td><td class="dim">${esc(s.etf)}</td>
        ${cell(s.d1, 1)}${cell(s.w1, 2)}${cell(s.m1, 4)}${cell(s.ytd, 10)}</tr>`).join("")}</table>`;
      let prevDay = "";
      document.getElementById("week").innerHTML = `<table class="rows week">${d.calendarWeek.map((e) => {
        const brk = prevDay && e.day !== prevDay; prevDay = e.day;
        return `<tr class="${brk ? "daybreak" : ""}"><td class="d">${esc(e.day)}</td><td class="t">${esc(e.time)}</td><td class="e">${esc(e.event)}</td>
        <td class="fp">${fp(e)}</td></tr>`;
      }).join("")}</table>`;
    },
  },
  {
    id: "globe", title: "GLOBE", className: "v-globe",
    sources: { globe: 60_000 },
    statics: { exchanges: "exchanges.json", land: "land-dots.json" },
    redrawEveryMs: 60_000, // sessions and the day/night line move with the clock
    shell: () => GlobeView.shell(),
    render(d) {
      GlobeView.render({ exchanges: d.exchanges.exchanges, land: d.land.dots, moves: d.globe?.moves || {}, instant: now(), tz: TZ });
    },
  },
];

function renderCurve(el, c) {
  const W = el.clientWidth, H = el.clientHeight, L = 60, R = 20, T = 24, B = 44;
  const all = [...c.today, ...c.monthAgo];
  const lo = Math.floor(Math.min(...all) * 4) / 4 - 0.25, hi = Math.ceil(Math.max(...all) * 4) / 4 + 0.25;
  const x = (i) => L + (i / (c.tenors.length - 1)) * (W - L - R);
  const y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
  const line = (vals, color, dash = "") => `<polyline points="${vals.map((v, i) => `${x(i)},${y(v)}`).join(" ")}" fill="none" stroke="${color}" stroke-width="3" ${dash}/>`;
  let grid = "";
  for (let v = lo; v <= hi + 1e-9; v += 0.25) grid += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#1d232b"/><text x="${L - 8}" y="${y(v) + 5}" text-anchor="end" fill="#7b8591" font-size="14">${v.toFixed(2)}</text>`;
  const ticks = c.tenors.map((t, i) => `<text x="${x(i)}" y="${H - 18}" text-anchor="middle" fill="#7b8591" font-size="15">${t}</text>`).join("");
  const dots = c.today.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="4" fill="var(--accent)"/>`).join("");
  el.innerHTML = `<svg width="${W}" height="${H}" font-family="var(--mono)">${grid}${ticks}
    ${line(c.monthAgo, "#5c6773", 'stroke-dasharray="6 6"')}${line(c.today, "var(--accent)")}${dots}
    <text x="${W - R}" y="${T}" text-anchor="end" fill="var(--accent)" font-size="15">— TODAY</text>
    <text x="${W - R}" y="${T + 20}" text-anchor="end" fill="#7b8591" font-size="15">- - 1M AGO</text></svg>`;
}

// ---------- data layer: cache + last-good copy ----------
const cache = new Map(); // key -> { at, value }
async function load(key, maxAgeMs) {
  const hit = cache.get(key);
  if (hit && Date.now() - hit.at < maxAgeMs) return hit.value;
  try {
    // With the backend: one endpoint per panel. Without it: one sample file, pick the key.
    const res = await fetch(API ? `${API}/${key}` : DATA_URL, { cache: "no-store" });
    if (res.status === 401) { location.href = "pair"; throw new Error("not paired"); }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const body = await res.json();
    const value = API ? body.data : body[key];
    cache.set(key, { at: Date.now(), value });
    try { localStorage.setItem(`mt:${key}`, JSON.stringify(value)); } catch {}
    return value;
  } catch (e) {
    console.warn(`[terminal] ${key} failed, using last good copy`, e);
    const saved = localStorage.getItem(`mt:${key}`);
    return saved ? JSON.parse(saved) : hit?.value;
  }
}

// Static files (exchange hours, land dots): fetched once per page load.
const statics = new Map();
function loadStatic(url) {
  if (!statics.has(url)) statics.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); }));
  return statics.get(url);
}

// Quiet hours: nights and weekends, refresh every 30 minutes instead of on each interval.
function isQuiet(d) {
  const day = new Intl.DateTimeFormat("en-US", { timeZone: TZ, weekday: "short" }).format(d);
  const m = minutesET(d);
  return day === "Sat" || day === "Sun" || m < 4 * 60 || m >= 20 * 60;
}
const QUIET_EVERY_MS = 30 * 60_000;

// ---------- view switching + polling ----------
let current = Math.max(0, VIEWS.findIndex((v) => v.id === params.get("view")));
let timers = [];
let state = {};

function stopPolling() { timers.forEach(clearInterval); timers = []; }

async function show(index) {
  stopPolling();
  current = (index + VIEWS.length) % VIEWS.length;
  const v = VIEWS[current];
  const main = document.getElementById("view");
  main.className = v.className;
  main.innerHTML = v.shell();
  document.getElementById("view-title").textContent = v.title;
  document.getElementById("tabs").innerHTML = VIEWS.map((x, i) => `<span class="${i === current ? "on" : ""}">${x.title}</span>`).join("");
  history.replaceState(null, "", `?${new URLSearchParams({ ...Object.fromEntries(params), view: v.id })}`);

  const refresh = async (key, ms) => { state[key] = await load(key, ms); };
  await Promise.all(Object.entries(v.sources).map(([k, ms]) => refresh(k, ms)));
  if (v.statics) await Promise.all(Object.entries(v.statics).map(async ([k, url]) => { state[k] = await loadStatic(url); }));
  if (v.logos) await preloadLogos(v.logos(state));
  v.render(state);
  document.body.dataset.ready = v.id;

  if (FIXED_NOW) return; // frozen clock = static render, no polling
  for (const [key, ms] of Object.entries(v.sources)) {
    const every = isQuiet(now()) ? Math.max(ms, QUIET_EVERY_MS) : ms;
    timers.push(setInterval(async () => { await refresh(key, every); if (VIEWS[current] === v) v.render(state); }, every));
  }
  if (v.redrawEveryMs) {
    timers.push(setInterval(() => { if (VIEWS[current] === v) v.render(state); }, v.redrawEveryMs));
  }
}

function tickClock() {
  document.getElementById("clock").textContent = `${fmtTime.format(now())} ET`;
  document.getElementById("date").textContent = fmtDate.format(now()).toUpperCase();
}

// Fire TV remotes send ArrowLeft/ArrowRight; some WebViews only set keyCode 37/39.
document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowRight" || e.keyCode === 39) { e.preventDefault(); show(current + 1); }
  if (e.key === "ArrowLeft" || e.keyCode === 37) { e.preventDefault(); show(current - 1); }
});
// Pause polling when the screen is hidden (TV off, app in background).
document.addEventListener("visibilitychange", () => (document.hidden ? stopPolling() : show(current)));

tickClock();
setInterval(tickClock, 1000);
detectApi().then((api) => { API = api; show(current); });
