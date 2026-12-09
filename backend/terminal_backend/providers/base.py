"""The adapter interface and a small stdlib HTTP helper."""
from __future__ import annotations

import json
import urllib.request
from typing import Any, ClassVar

USER_AGENT = "market-terminal/0.1 (personal TV dashboard)"


class Provider:
    """One data source. `panels` lists what it can serve; `get` returns that panel's data."""
    name: ClassVar[str] = "base"
    panels: ClassVar[frozenset[str]] = frozenset()

    def get(self, panel: str) -> Any:  # called in a worker thread; may block
        raise NotImplementedError(panel)


def http_get(url: str, timeout: float = 15.0, headers: dict[str, str] | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as res:  # noqa: S310 (URLs come from settings)
        return res.read()


def http_json(url: str, timeout: float = 15.0) -> Any:
    return json.loads(http_get(url, timeout))
