// Run: node --test examples/tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import "../sessions.js";

const S = globalThis.MarketSessions;
const here = new URL(".", import.meta.url);
const cases = JSON.parse(readFileSync(new URL("session-cases.json", here))).cases;
const exchanges = Object.fromEntries(JSON.parse(readFileSync(new URL("../exchanges.json", here))).exchanges.map((e) => [e.id, e]));

test("session status and next change match the shared cases", () => {
  for (const c of cases) {
    const got = S.sessionAt(exchanges[c.id], new Date(c.at));
    assert.deepEqual(got, { status: c.status, next: c.next, minutes: c.minutes }, `${c.id} at ${c.at}`);
  }
});

test("timeline runs: NYSE trades 09:30-16:00 ET on a weekday", () => {
  const runs = S.sessionRuns(exchanges.NYSE, new Date("2026-12-09T12:00:00Z"), new Date("2026-12-10T06:00:00Z"));
  assert.equal(runs.length, 1);
  assert.equal(new Date(runs[0].start).toISOString(), "2026-12-09T14:30:00.000Z");
  assert.equal(new Date(runs[0].end).toISOString(), "2026-12-09T21:00:00.000Z");
});

test("lunch splits a session into two runs", () => {
  const runs = S.sessionRuns(exchanges.HKEX, new Date("2026-12-10T00:00:00Z"), new Date("2026-12-10T12:00:00Z"));
  assert.equal(runs.length, 2);
});

test("subsolar longitude is 0 at 12:00 UTC and -60 at 16:00 UTC", () => {
  assert.equal(S.subsolar(new Date("2026-12-09T12:00:00Z")).lon, 0);
  assert.equal(S.subsolar(new Date("2026-12-09T16:00:00Z")).lon, -60);
  assert.ok(S.subsolar(new Date("2026-12-21T12:00:00Z")).lat < -23);
});

test("durations", () => {
  assert.equal(S.formatDuration(375), "6H 15M");
  assert.equal(S.formatDuration(45), "45M");
});
