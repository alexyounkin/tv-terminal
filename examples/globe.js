// Globe view: dotted 3D globe centred where it is midday, night shaded, exchange markers with
// leader-line labels, a by-region list, and an 18-hour session timeline. Plain canvas + SVG.
// Needs sessions.js. Land dots: Natural Earth 1:110m land (public domain), see land-dots.json.
(function (root) {
  "use strict";
  const S = root.MarketSessions;
  const RAD = Math.PI / 180;
  const COLOR = { OPEN: "#35b6ff", LUNCH: "#ffb020", CLOSED: "#5c6773" };
  const REGIONS = ["AMERICAS", "EUROPE", "ASIA-PACIFIC"];
  const CENTER_LAT = 22; // tilt north, where most exchanges are
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const clockFor = new Map();
  function localClock(tz, instant) {
    if (!clockFor.has(tz)) clockFor.set(tz, new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }));
    return clockFor.get(tz).format(instant);
  }
  const move = (v) => (v == null ? `<span class="dim">—</span>` : `<span class="${v > 0.005 ? "up" : v < -0.005 ? "down" : "flat"}">${v > 0 ? "+" : ""}${v.toFixed(2)}%</span>`);
  const moveText = (v) => (v == null ? "—" : `${v > 0 ? "+" : ""}${v.toFixed(2)}%`);
  const moveColor = (v) => (v == null ? "#7b8591" : v > 0.005 ? "#2ecc71" : v < -0.005 ? "#ff4d4d" : "#9aa3ad");

  // Orthographic projection around (lat0, lon0). Returns screen x, y and depth z (z > 0 is visible).
  function projector(lat0, lon0, cx, cy, r) {
    const s0 = Math.sin(lat0 * RAD), c0 = Math.cos(lat0 * RAD);
    return (lat, lon) => {
      const p = lat * RAD, dl = (lon - lon0) * RAD, cp = Math.cos(p), sp = Math.sin(p), cd = Math.cos(dl);
      return { x: cx + r * cp * Math.sin(dl), y: cy - r * (c0 * sp - s0 * cp * cd), z: s0 * sp + c0 * cp * cd };
    };
  }
  // Cosine of the sun's zenith angle: > 0 is day.
  function sunHeight(lat, lon, sun) {
    return Math.sin(lat * RAD) * Math.sin(sun.lat * RAD) + Math.cos(lat * RAD) * Math.cos(sun.lat * RAD) * Math.cos((lon - sun.lon) * RAD);
  }

  function drawGlobe(canvas, land, exchanges, sessions, moves, instant) {
    const W = canvas.clientWidth, H = canvas.clientHeight;
    canvas.width = W; canvas.height = H;
    const g = canvas.getContext("2d");
    const sun = S.subsolar(instant);
    const r = Math.min(H / 2 - 24, W / 2 - 360), cx = W / 2, cy = H / 2;
    const P = projector(CENTER_LAT, sun.lon, cx, cy, r);

    const body = g.createRadialGradient(cx - r * 0.3, cy - r * 0.35, r * 0.1, cx, cy, r);
    body.addColorStop(0, "#0d1824"); body.addColorStop(1, "#04070b");
    g.fillStyle = body; g.beginPath(); g.arc(cx, cy, r, 0, 2 * Math.PI); g.fill();

    g.strokeStyle = "rgba(90,120,150,0.22)"; g.lineWidth = 1;
    const line = (pts) => {
      g.beginPath(); let pen = false;
      for (const [la, lo] of pts) { const q = P(la, lo); if (q.z > 0) { pen ? g.lineTo(q.x, q.y) : g.moveTo(q.x, q.y); pen = true; } else pen = false; }
      g.stroke();
    };
    for (let lo = -180; lo < 180; lo += 30) line(Array.from({ length: 61 }, (_, i) => [-90 + i * 3, lo]));
    for (let la = -60; la <= 60; la += 30) line(Array.from({ length: 121 }, (_, i) => [la, -180 + i * 3]));

    for (const [la, lo] of land) {
      const q = P(la, lo);
      if (q.z <= 0.02) continue;
      const t = Math.max(0, Math.min(1, (sunHeight(la, lo, sun) + 0.08) / 0.16)); // twilight band
      const c = Math.round(44 + (205 - 44) * t);
      g.fillStyle = `rgba(${c},${c + 8},${c + 18},${0.35 + 0.65 * q.z})`;
      g.beginPath(); g.arc(q.x, q.y, 0.8 + 2.1 * q.z, 0, 2 * Math.PI); g.fill();
    }

    g.strokeStyle = "#1f2c38"; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, r, 0, 2 * Math.PI); g.stroke();

    // Markers and leader-line labels in two side columns.
    const visible = exchanges.map((e) => ({ e, q: P(e.lat, e.lon), s: sessions[e.id] })).filter((m) => m.q.z > 0.05);
    for (const m of visible) {
      const col = COLOR[m.s.status];
      if (m.s.status === "OPEN") { g.strokeStyle = "rgba(53,182,255,0.45)"; g.lineWidth = 2; g.beginPath(); g.arc(m.q.x, m.q.y, 13, 0, 2 * Math.PI); g.stroke(); }
      g.fillStyle = col; g.beginPath(); g.arc(m.q.x, m.q.y, 7, 0, 2 * Math.PI); g.fill();
      g.strokeStyle = "#000"; g.lineWidth = 1.5; g.stroke();
    }
    // Markers far from the centre take their own side; ones near the centre go to the emptier column.
    const near = 0.35 * r;
    for (const m of visible) m.side = Math.abs(m.q.x - cx) >= near ? Math.sign(m.q.x - cx) : 0;
    for (const m of visible.filter((v) => v.side === 0).sort((a, b) => Math.abs(b.q.x - cx) - Math.abs(a.q.x - cx))) {
      const left = visible.filter((v) => v.side === -1).length, right = visible.filter((v) => v.side === 1).length;
      m.side = left === right ? (m.q.x < cx ? -1 : 1) : left < right ? -1 : 1;
    }
    const GAP = 54, TOP = 40, BOTTOM = H - 30;
    for (const side of [-1, 1]) {
      const col = visible.filter((m) => m.side === side).sort((a, b) => a.q.y - b.q.y);
      let y = TOP - GAP;
      for (const m of col) { m.ly = Math.max(m.q.y, y + GAP); y = m.ly; }
      let over = y - BOTTOM;
      for (let i = col.length - 1; i >= 0 && over > 0; i--) { col[i].ly -= over; over = i > 0 ? col[i - 1].ly - (col[i].ly - GAP) : 0; }
      const x = cx + side * (r + 120);
      for (const m of col) {
        g.strokeStyle = "rgba(200,210,220,0.55)"; g.lineWidth = 1.2;
        g.beginPath(); g.moveTo(m.q.x + side * 9, m.q.y);
        g.lineTo(x - side * 40, m.ly - 8); g.lineTo(x - side * 8, m.ly - 8); g.stroke();
        // Line 1: exchange id and country. Line 2: index name, its 1D move, local time.
        const parts1 = [["700 26px", "#fff", m.e.id], ["18px", "#9aa3ad", `  ${m.e.country.toUpperCase()}`]];
        const parts2 = [["18px", "#c9d1d9", `${m.e.indexShort} `], ["18px", moveColor(moves[m.e.id]), moveText(moves[m.e.id])],
                        ["18px", "#7b8591", ` ${localClock(m.e.tz, instant)}`]];
        g.textAlign = "left";
        for (const [parts, y] of [[parts1, m.ly], [parts2, m.ly + 24]]) {
          const width = parts.reduce((w, [f, , t]) => { g.font = `${f} "DejaVu Sans Mono", monospace`; return w + g.measureText(t).width; }, 0);
          let px = side < 0 ? x - width : x;
          for (const [f, c, t] of parts) {
            g.font = `${f} "DejaVu Sans Mono", monospace`; g.fillStyle = c; g.fillText(t, px, y);
            px += g.measureText(t).width;
          }
        }
      }
    }
  }

  function regionList(exchanges, sessions, moves) {
    const label = (s) => ({ close: "CLOSES", lunch: "LUNCH IN", resume: "RESUMES", open: "OPENS" }[s.next]);
    return REGIONS.map((region) => `<tr class="group"><td colspan="3">${region}</td></tr>` + exchanges.filter((e) => e.region === region).map((e) => {
      const s = sessions[e.id];
      return `<tr><td><span class="dot" style="background:${COLOR[s.status]}"></span><b>${esc(e.id)}</b>
          <div class="sub">${esc(e.country)} · ${esc(e.indexShort)}</div></td>
        <td><span class="st" style="color:${COLOR[s.status]}">${s.status}</span><div class="sub">${label(s)} ${S.formatDuration(s.minutes)}</div></td>
        <td class="num">${move(moves[e.id])}</td></tr>`;
    }).join("")).join("");
  }

  function timeline(el, exchanges, sessions, instant, tz) {
    const W = el.clientWidth, H = el.clientHeight;
    const L = 330, R = 16, T = 30, B = 28;
    const from = new Date(instant.getTime() - 4 * 3600e3), to = new Date(instant.getTime() + 14 * 3600e3);
    const x = (t) => L + ((t - from.getTime()) / (to - from)) * (W - L - R);
    const rowH = (H - T - B) / exchanges.length;
    const fmt = new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
    let svg = "";
    const firstHour = Math.ceil(from.getTime() / 3600e3) * 3600e3;
    for (let t = firstHour; t < to.getTime(); t += 3600e3) {
      const hourLocal = Number(fmt.format(new Date(t)).slice(0, 2));
      if (hourLocal % 3) continue;
      svg += `<line x1="${x(t)}" x2="${x(t)}" y1="${T}" y2="${H - B}" stroke="#1d232b"/>
        <text x="${x(t)}" y="${H - 8}" text-anchor="middle" fill="#7b8591" font-size="15">${fmt.format(new Date(t))}</text>`;
    }
    exchanges.forEach((e, i) => {
      const y = T + i * rowH;
      svg += `<rect x="${L}" y="${y + rowH * 0.2}" width="${W - L - R}" height="${rowH * 0.6}" fill="#0c1014"/>`;
      svg += `<text x="8" y="${y + rowH * 0.72}" fill="#e8e8e8" font-size="14">${esc(e.id)}<tspan fill="#9aa3ad"> · ${esc(e.country)} · ${esc(e.indexShort)}</tspan></text>
        <text x="${L - 12}" y="${y + rowH * 0.72}" fill="#7b8591" font-size="14" text-anchor="end">${localClock(e.tz, instant)}</text>`;
      for (const run of S.sessionRuns(e, from, to)) {
        const now = run.start <= instant.getTime() && instant.getTime() < run.end;
        svg += `<rect x="${x(run.start)}" y="${y + rowH * 0.2}" width="${Math.max(2, x(run.end) - x(run.start))}" height="${rowH * 0.6}" fill="${now ? "#35b6ff" : "#1e5878"}"/>`;
      }
    });
    const nx = x(instant.getTime());
    svg += `<line x1="${nx}" x2="${nx}" y1="${T - 6}" y2="${H - B}" stroke="#ff9f1c" stroke-width="2"/>
      <text x="${nx + 6}" y="${T - 10}" fill="#ff9f1c" font-size="15">NOW ${fmt.format(instant)} ET</text>`;
    el.innerHTML = `<svg width="${W}" height="${H}" font-family="DejaVu Sans Mono, monospace">${svg}</svg>`;
  }

  root.GlobeView = {
    shell: () => `
      <section class="panel globe-panel"><h2>WORLD EXCHANGES <small id="globe-sub"></small></h2><div class="body"><canvas id="globe"></canvas></div></section>
      <section class="panel regions"><h2>BY REGION <small>STATUS · INDEX 1D</small></h2><div class="body"><table class="rows region-list" id="regions"></table></div></section>
      <section class="panel timeline"><h2>SESSIONS · NEXT 18 HOURS <small>ET · BRIGHT = TRADING NOW · HOLIDAYS NOT SHOWN</small></h2><div class="body" id="timeline"></div></section>`,
    render({ exchanges, land, moves, instant, tz }) {
      const sessions = Object.fromEntries(exchanges.map((e) => [e.id, S.sessionAt(e, instant)]));
      const trading = Object.values(sessions).filter((s) => s.status === "OPEN").length;
      document.getElementById("globe-sub").textContent = `${trading} OF ${exchanges.length} TRADING · CENTRED ON MIDDAY · NIGHT SHADED`;
      drawGlobe(document.getElementById("globe"), land, exchanges, sessions, moves, instant);
      document.getElementById("regions").innerHTML = regionList(exchanges, sessions, moves);
      timeline(document.getElementById("timeline"), exchanges, sessions, instant, tz);
    },
  };
})(window);
