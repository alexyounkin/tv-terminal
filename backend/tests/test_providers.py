from datetime import date, datetime, timezone

from terminal_backend.providers.fred import FredProvider
from terminal_backend.providers.index_list import IndexList
from terminal_backend.providers.rss import RssProvider, parse_feed
from terminal_backend.quiet import QUIET_MIN_TTL, effective_ttl, is_quiet

RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Example Wire</title>
<item><title>Stocks rise &amp; bonds slip</title><link>https://example.com/a</link><pubDate>Wed, 09 Dec 2026 15:30:00 GMT</pubDate><description>body text</description></item>
<item><title>Oil falls</title><link>https://example.com/b</link><pubDate>Wed, 09 Dec 2026 14:00:00 GMT</pubDate></item>
</channel></rss>"""
ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Agency Press</title>
<entry><title>Stocks rise and bonds slip</title><link rel="alternate" href="https://example.org/x"/><updated>2026-12-09T15:00:00Z</updated></entry>
<entry><title>Rates unchanged</title><link href="https://example.org/y"/><published>2026-12-09T16:00:00Z</published></entry>
</feed>"""


def test_parse_rss_and_atom():
    rss = parse_feed(RSS)
    assert rss[0]["headline"] == "Stocks rise & bonds slip" and rss[0]["source"] == "Example Wire"
    atom = parse_feed(ATOM)
    assert atom[1]["url"] == "https://example.org/y"


def test_rss_provider_merges_dedupes_sorts_and_keeps_only_links():
    feeds = {"https://f/1": RSS, "https://f/2": ATOM, "https://f/broken": b"not xml"}
    p = RssProvider(["https://f/1", "Agency|https://f/2", "https://f/broken"], "America/New_York", fetch=feeds.__getitem__)
    news = p.get("news")
    assert [n["headline"] for n in news] == ["Rates unchanged", "Stocks rise & bonds slip", "Oil falls"]
    assert news[0]["time"] in ("11:00", "12/09") and news[0]["source"] == "AGENCY"  # HH:MM today, MM/DD before
    assert set(news[0]) == {"time", "headline", "source", "url", "tags"}  # no article text


def fake_fred(url):
    if "releases/dates" in url:
        return {"release_dates": [{"release_id": "10", "date": "2026-12-10"}, {"release_id": "999", "date": "2026-12-10"},
                                  {"release_id": "180", "date": "2026-12-09"}]}
    return {"observations": [{"value": str(4.0 + i / 100)} if i != 3 else {"value": "."} for i in range(30, 0, -1)]}


def test_fred_curve_rates_and_calendar():
    p = FredProvider("key", "America/New_York", ["2026-12-09"], get_json=fake_fred, today=lambda: date(2026, 12, 9))
    curve = p.get("yieldCurve")
    assert len(curve["tenors"]) == len(curve["today"]) == len(curve["monthAgo"]) == 10
    rates = p.get("ratesFx")
    assert rates[0]["unit"] == "bp" and len(rates[0]["spark3m"]) == 29
    week = p.get("calendarWeek")
    assert [e["event"] for e in week] == ["Initial Jobless Claims", "FOMC Rate Decision", "Consumer Price Index"]
    today = p.get("calendarToday")
    assert {e["event"] for e in today} == {"Initial Jobless Claims", "FOMC Rate Decision"}


def test_fred_key_stays_in_the_url_not_the_data():
    p = FredProvider("SECRET", "America/New_York", get_json=fake_fred)
    assert "SECRET" not in str(p.get("yieldCurve"))


def test_index_list_csv():
    csv = b"Symbol,Security,GICS Sector\nAAPL,Apple Inc.,Information Technology\nBRK.B,Berkshire Hathaway,Financials\n"
    idx = IndexList("u", fetch=lambda _: csv)
    assert idx.members()[0] == {"symbol": "AAPL", "name": "Apple Inc.", "sector": "Technology"}


def test_quiet_hours():
    tz = "America/New_York"
    assert is_quiet(datetime(2026, 12, 9, 2, 0, tzinfo=timezone.utc), tz)        # 21:00 ET Tue
    assert not is_quiet(datetime(2026, 12, 9, 15, 0, tzinfo=timezone.utc), tz)   # 10:00 ET Wed
    assert is_quiet(datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc), tz)      # Saturday
    assert effective_ttl(15, True) == QUIET_MIN_TTL and effective_ttl(15, False) == 15
