"""Smoke run with the sample provider: no keys, no network."""
import json

from fastapi.testclient import TestClient

from terminal_backend.app import create_app
from terminal_backend.config import PANELS, Settings


def test_every_panel_serves_the_sample_shape():
    settings = Settings()
    sample = json.loads(settings.sample_file.read_text())
    c = TestClient(create_app(settings))
    health = c.get("/api/health").json()
    assert health["ok"] and health["auth"] == "off"
    assert set(health["sources"].values()) == {"sample"}
    for panel in PANELS:
        body = c.get(f"/api/{panel}").json()
        if panel == "globe":  # sample moves plus sessions computed by the server
            assert body["data"]["moves"] == sample[panel]["moves"]
            assert len(body["data"]["sessions"]) == len(sample[panel]["moves"])
        else:
            assert body["data"] == sample[panel], panel
        assert body["stale"] is False and body["source"] == "sample"


def test_page_and_assets_are_served():
    c = TestClient(create_app(Settings()))
    assert "MARKET TERMINAL" in c.get("/").text
    assert c.get("/terminal.js").status_code == 200
    assert c.get("/api/nope").status_code == 404


def test_no_secret_reaches_the_page():
    settings = Settings(fred_api_key="FRED-SECRET-123", secret_key="k" * 32, auth_mode="token", tv_token="TOKEN-SECRET-12345")
    c = TestClient(create_app(settings))
    c.cookies.clear()
    texts = [c.get("/api/health").text]
    c.get("/?token=TOKEN-SECRET-12345")
    texts += [c.get(f"/api/{p}").text for p in PANELS] + [c.get("/").text, c.get("/config.js").text]
    for t in texts:
        assert "FRED-SECRET-123" not in t and "TOKEN-SECRET-12345" not in t and "k" * 32 not in t


def test_failing_provider_serves_stale_then_503():
    from terminal_backend.cache import FeedCache
    from terminal_backend.providers.base import Provider

    class Flaky(Provider):
        name, panels = "flaky", frozenset({"news"})
        ok = True

        def get(self, panel):
            if not self.ok:
                raise RuntimeError("upstream down")
            return [{"time": "09:00", "headline": "h", "source": "S", "url": "u", "tags": []}]

    clock = [0.0]
    flaky = Flaky()
    from terminal_backend.providers.sample import SampleProvider
    settings = Settings(sources={"news": "flaky"})
    app = create_app(settings, providers={"flaky": flaky, "sample": SampleProvider(settings.sample_file)},
                     cache=FeedCache(clock=lambda: clock[0]))
    c = TestClient(app)
    assert c.get("/api/news").json()["stale"] is False
    flaky.ok = False
    clock[0] += 3600
    body = c.get("/api/news").json()
    assert body["stale"] is True and body["data"][0]["headline"] == "h"
    assert c.get("/api/watchlist").status_code == 200  # other panels unaffected
