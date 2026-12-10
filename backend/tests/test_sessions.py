"""The API's session math must agree with the page's (examples/sessions.js) on shared cases."""
import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from terminal_backend.app import create_app
from terminal_backend.config import Settings
from terminal_backend.sessions import globe_sessions, load_exchanges, session_at, session_runs

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
EXCHANGES = {e["id"]: e for e in load_exchanges(EXAMPLES / "exchanges.json")}


def at(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def test_shared_cases():
    cases = json.loads((EXAMPLES / "tests" / "session-cases.json").read_text())["cases"]
    for c in cases:
        got = session_at(EXCHANGES[c["id"]], at(c["at"]))
        assert got == {"status": c["status"], "next": c["next"], "minutes": c["minutes"]}, c


def test_runs_nyse_and_lunch_split():
    nyse = session_runs(EXCHANGES["NYSE"], at("2026-12-09T12:00:00Z"), at("2026-12-10T06:00:00Z"))
    assert nyse == [{"start": "2026-12-09T14:30:00+00:00", "end": "2026-12-09T21:00:00+00:00"}]
    assert len(session_runs(EXCHANGES["HKEX"], at("2026-12-10T00:00:00Z"), at("2026-12-10T12:00:00Z"))) == 2


def test_weekend_has_no_runs():
    assert session_runs(EXCHANGES["LSE"], at("2026-12-12T00:00:00Z"), at("2026-12-13T12:00:00Z")) == []


def test_globe_sessions_shape():
    rows = globe_sessions(list(EXCHANGES.values()), at("2026-12-09T15:45:00Z"))
    by = {r["id"]: r for r in rows}
    assert by["NYSE"]["status"] == "OPEN" and by["NYSE"]["localTime"] == "10:45"
    assert (by["XETRA"]["country"], by["XETRA"]["index"]) == ("Germany", "DAX")
    assert by["TSE"]["status"] == "CLOSED"
    assert sum(r["status"] == "OPEN" for r in rows) == 7


def test_api_globe_uses_server_clock():
    app = create_app(Settings(), now=lambda: at("2026-12-10T04:30:00Z"))
    body = TestClient(app).get("/api/globe").json()
    by = {r["id"]: r for r in body["data"]["sessions"]}
    assert by["HKEX"]["status"] == "LUNCH" and by["HKEX"]["minutes"] == 30
    assert body["data"]["moves"]["NYSE"] == 0.71
