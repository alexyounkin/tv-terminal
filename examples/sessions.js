// Exchange session math for the Globe view. Plain script: in a browser it sets
// window.MarketSessions; in Node, import it and read globalThis.MarketSessions.
// Regular hours only (exchanges.json). Holidays, half days, and auctions are not handled.
(function (root) {
  "use strict";
  const DAY = 1440;
  const toMin = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };
  const formatters = new Map();
  const WEEKDAY = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };

  // Local weekday (0 = Sunday) and minute of day at `instant` in time zone `tz`.
  function localAt(tz, instant) {
    let f = formatters.get(tz);
    if (!f) {
      f = new Intl.DateTimeFormat("en-US", { timeZone: tz, weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
      formatters.set(tz, f);
    }
    const p = Object.fromEntries(f.formatToParts(instant).map((x) => [x.type, x.value]));
    return { weekday: WEEKDAY[p.weekday], minute: Number(p.hour) * 60 + Number(p.minute) };
  }

  // status: OPEN, LUNCH, or CLOSED. next: what happens next ("close", "lunch", "resume", "open")
  // and in how many minutes. Daylight-saving jumps between now and the next event are ignored.
  function sessionAt(ex, instant) {
    const { weekday, minute: m } = localAt(ex.tz, instant);
    const open = toMin(ex.open), close = toMin(ex.close);
    const lunch = ex.lunch ? ex.lunch.map(toMin) : null;
    const weekdayOpen = weekday >= 1 && weekday <= 5;
    if (weekdayOpen && m >= open && m < close) {
      if (lunch && m >= lunch[0] && m < lunch[1]) return { status: "LUNCH", next: "resume", minutes: lunch[1] - m };
      if (lunch && m < lunch[0]) return { status: "OPEN", next: "lunch", minutes: lunch[0] - m };
      return { status: "OPEN", next: "close", minutes: close - m };
    }
    if (weekdayOpen && m < open) return { status: "CLOSED", next: "open", minutes: open - m };
    let days = 1;
    while (((weekday + days) % 7) === 0 || ((weekday + days) % 7) === 6) days++;
    return { status: "CLOSED", next: "open", minutes: days * DAY - m + open };
  }

  // Trading state in fixed steps across a window, for the session timeline.
  // Returns [{start, end, lunch}] runs in milliseconds where the exchange trades.
  function sessionRuns(ex, from, to, stepMin = 5) {
    const runs = [];
    let run = null;
    for (let t = from.getTime(); t < to.getTime(); t += stepMin * 60000) {
      const s = sessionAt(ex, new Date(t)).status;
      if (s === "OPEN") {
        if (!run) { run = { start: t, end: t + stepMin * 60000 }; runs.push(run); } else run.end = t + stepMin * 60000;
      } else run = null;
    }
    return runs;
  }

  function formatDuration(minutes) {
    const h = Math.floor(minutes / 60), m = minutes % 60;
    return h ? `${h}H ${String(m).padStart(2, "0")}M` : `${m}M`;
  }

  // Longitude where it is solar noon, and the sun's declination (simple approximation).
  function subsolar(instant) {
    const utcHours = instant.getUTCHours() + instant.getUTCMinutes() / 60;
    const start = Date.UTC(instant.getUTCFullYear(), 0, 0);
    const dayOfYear = (instant.getTime() - start) / 86400000;
    const declination = -23.44 * Math.cos((2 * Math.PI / 365) * (dayOfYear + 10));
    let lon = (12 - utcHours) * 15;
    if (lon > 180) lon -= 360;
    if (lon < -180) lon += 360;
    return { lon, lat: declination };
  }

  root.MarketSessions = { localAt, sessionAt, sessionRuns, formatDuration, subsolar, toMin };
})(typeof window !== "undefined" ? window : globalThis);
