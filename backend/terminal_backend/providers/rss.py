"""News from public RSS/Atom feeds: headline, source, time, link. Never article text."""
from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Callable
from zoneinfo import ZoneInfo

from .base import Provider, http_get

ATOM = "{http://www.w3.org/2005/Atom}"
MAX_ITEMS = 20


def _text(el: ET.Element | None) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", (el.text or "") if el is not None else "")).strip()


def _when(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    try:
        d = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def parse_feed(xml: bytes, fallback_source: str = "") -> list[dict]:
    """Parse RSS 2.0 or Atom into [{headline, url, source, at}]."""
    root = ET.fromstring(xml)
    items = []
    if root.tag == f"{ATOM}feed":
        source = fallback_source or _text(root.find(f"{ATOM}title"))
        for e in root.findall(f"{ATOM}entry"):
            link = e.find(f"{ATOM}link[@rel='alternate']")
            if link is None:
                link = e.find(f"{ATOM}link")
            at = _when(_text(e.find(f"{ATOM}published")) or _text(e.find(f"{ATOM}updated")))
            items.append({"headline": _text(e.find(f"{ATOM}title")), "url": link.get("href", "") if link is not None else "",
                          "source": source, "at": at})
    else:
        channel = root.find("channel")
        source = fallback_source or _text(channel.find("title") if channel is not None else None)
        for i in root.iter("item"):
            items.append({"headline": _text(i.find("title")), "url": _text(i.find("link")),
                          "source": source, "at": _when(_text(i.find("pubDate")))})
    return [i for i in items if i["headline"] and i["at"]]


def _key(headline: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", headline.lower().replace("&", " and ")).strip()


class RssProvider(Provider):
    name = "rss"
    panels = frozenset({"news"})

    def __init__(self, feeds: list[str], tz: str, fetch: Callable[[str], bytes] = http_get):
        self.feeds = [(f.split("|", 1) if "|" in f else ("", f)) for f in feeds]
        self.tz = ZoneInfo(tz)
        self.fetch = fetch

    def get(self, panel: str) -> list[dict]:
        items, errors = [], []
        for name, url in self.feeds:
            try:
                items += parse_feed(self.fetch(url), name.strip())
            except Exception as exc:  # one broken feed must not empty the panel
                errors.append(f"{url}: {exc}")
        if not items and errors:
            raise RuntimeError("; ".join(errors))
        seen, out = set(), []
        today = datetime.now(self.tz).date()
        for i in sorted(items, key=lambda i: i["at"], reverse=True):
            k = _key(i["headline"])
            if k in seen:
                continue
            seen.add(k)
            local = i["at"].astimezone(self.tz)
            out.append({"time": local.strftime("%H:%M" if local.date() == today else "%m/%d"), "headline": i["headline"],
                        "source": i["source"].upper()[:24], "url": i["url"], "tags": []})
            if len(out) == MAX_ITEMS:
                break
        return out
