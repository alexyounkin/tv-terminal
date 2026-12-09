"""Optional TV auth. Off by default.

token: open the page once with ?token=<TV_TOKEN>; the server swaps it for a device cookie.
pair:  the TV shows a short code; you approve it on your phone with ADMIN_PASSWORD; the TV
       gets a device cookie. No typing on the remote.

The device cookie is HttpOnly, SameSite=Lax, Secure on HTTPS, and signed with SECRET_KEY
(HMAC-SHA256). It only unlocks the read-only page and /api data. There is no server-side
session store, so it survives restarts and scale-to-zero. Rotate SECRET_KEY to sign out
every TV, or list a device name in REVOKED_DEVICES.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass, field
from typing import Callable

COOKIE = "tt_device"
COOKIE_MAX_AGE = 365 * 24 * 3600
CODE_TTL = 600
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I
CODE_LENGTH = 6
MAX_FAILURES = 5          # per client address
MAX_FAILURES_TOTAL = 20   # across all addresses (client addresses can be spoofed behind a proxy)
FAILURE_WINDOW = 600
ANY = "*"


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign_device(secret: str, device: str, now: float | None = None) -> str:
    body = _b64(json.dumps({"d": device, "iat": int(now or time.time()), "v": 1}, separators=(",", ":")).encode())
    mac = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
    return f"{body}.{mac}"


def verify_device(secret: str, cookie: str | None, now: float | None = None) -> str | None:
    """Return the device name for a valid cookie, else None."""
    if not cookie or "." not in cookie:
        return None
    body, mac = cookie.rsplit(".", 1)
    good = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(mac, good):
        return None
    try:
        payload = json.loads(_unb64(body))
    except ValueError:
        return None
    if (now or time.time()) - payload.get("iat", 0) > COOKIE_MAX_AGE:
        return None
    return str(payload.get("d", ""))


@dataclass
class Pending:
    secret: str
    created: float
    device: str | None = None  # set when approved


@dataclass
class PairingStore:
    """In-memory pairing codes. Run one instance (codes live for 10 minutes)."""
    clock: Callable[[], float] = time.monotonic
    codes: dict[str, Pending] = field(default_factory=dict)
    failures: dict[str, list[float]] = field(default_factory=dict)

    def _expire(self) -> None:
        now = self.clock()
        for code in [c for c, p in self.codes.items() if now - p.created > CODE_TTL]:
            del self.codes[code]

    def start(self) -> tuple[str, str]:
        self._expire()
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        while code in self.codes:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        poll_secret = secrets.token_urlsafe(24)
        self.codes[code] = Pending(poll_secret, self.clock())
        return code, poll_secret

    def _recent(self, key: str) -> int:
        now = self.clock()
        recent = [t for t in self.failures.get(key, []) if now - t < FAILURE_WINDOW]
        self.failures[key] = recent
        return len(recent)

    def locked_out(self, client: str) -> bool:
        return self._recent(client) >= MAX_FAILURES or self._recent(ANY) >= MAX_FAILURES_TOTAL

    def fail(self, client: str) -> None:
        for key in (client, ANY):
            self.failures.setdefault(key, []).append(self.clock())

    def approve(self, code: str, device: str) -> bool:
        self._expire()
        pending = self.codes.get(code.strip().upper())
        if not pending or pending.device:
            return False
        pending.device = device
        return True

    def poll(self, code: str, poll_secret: str) -> str | None | bool:
        """Device name once approved (and the code is used up), None while waiting, False if unknown."""
        self._expire()
        pending = self.codes.get(code)
        if not pending or not hmac.compare_digest(pending.secret, poll_secret):
            return False
        if not pending.device:
            return None
        del self.codes[code]  # single use
        return pending.device


def password_ok(given: str, expected: str) -> bool:
    return bool(expected) and hmac.compare_digest(given.encode(), expected.encode())
