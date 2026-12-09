"""Serves examples/sample-data.json. Needs no keys; used for any panel not set in SOURCES."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..config import PANELS
from .base import Provider


class SampleProvider(Provider):
    name = "sample"
    panels = frozenset(PANELS)

    def __init__(self, path: Path):
        self.path = path

    def get(self, panel: str) -> Any:
        return json.loads(self.path.read_text())[panel]
