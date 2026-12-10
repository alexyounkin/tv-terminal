"""FastAPI app: the page (examples/), one JSON endpoint per panel, and optional TV auth."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlencode

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from . import auth
from .cache import FeedCache, FeedUnavailable
from .config import PANELS, TTL, Settings
from .pages import PAIR_PAGE, approve_page
from .providers import build_providers
from .quiet import effective_ttl, is_quiet
from .sessions import globe_sessions, load_exchanges

log = logging.getLogger("terminal")

PUBLIC = {"/api/health", "/pair", "/approve", "/api/pair/start", "/api/pair/poll", "/api/pair/approve", "/favicon.ico"}


def create_app(settings: Settings | None = None, providers: dict | None = None, cache: FeedCache | None = None,
               pairing: auth.PairingStore | None = None, now=lambda: datetime.now(timezone.utc)) -> FastAPI:
    settings = settings or Settings.from_env()
    providers = providers or build_providers(settings)
    cache = cache or FeedCache(backoff=settings.failure_backoff)
    pairing = pairing or auth.PairingStore()
    exchanges = load_exchanges(settings.exchanges_file)
    app = FastAPI(title="MARKET TERMINAL backend", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings, app.state.cache, app.state.pairing = settings, cache, pairing

    def secure(request: Request) -> bool:
        proto = request.headers.get("x-forwarded-proto", request.url.scheme)
        return proto.split(",")[0].strip() == "https"

    def set_device_cookie(response: Response, request: Request, device: str) -> None:
        response.set_cookie(auth.COOKIE, auth.sign_device(settings.secret_key, device), max_age=auth.COOKIE_MAX_AGE,
                            httponly=True, secure=secure(request), samesite="lax", path="/")

    def device_of(request: Request) -> str | None:
        device = auth.verify_device(settings.secret_key, request.cookies.get(auth.COOKIE))
        if device is None or device in settings.revoked_devices:
            return None
        return device

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if settings.auth_mode == "off" or request.url.path in PUBLIC or device_of(request) is not None:
            return await call_next(request)
        if settings.auth_mode == "token":
            given = request.query_params.get("token") or request.headers.get("authorization", "").removeprefix("Bearer ").strip()
            if given and auth.password_ok(given, settings.tv_token):
                if request.method == "GET" and "token" in request.query_params:
                    # Swap the token in the URL for a cookie, then drop it from the address bar.
                    rest = urlencode([(k, v) for k, v in request.query_params.multi_items() if k != "token"])
                    response = RedirectResponse(request.url.path + (f"?{rest}" if rest else ""), status_code=303)
                    set_device_cookie(response, request, "token")
                    return response
                return await call_next(request)
        if request.url.path.startswith("/api/"):
            return JSONResponse({"error": "not paired", "auth": settings.auth_mode}, status_code=401)
        if settings.auth_mode == "pair":
            return RedirectResponse("/pair", status_code=303)
        return Response("Open this page once with ?token=<TV_TOKEN>.", status_code=401, media_type="text/plain")

    @app.get("/api/health")
    async def health():
        return {"ok": True, "auth": settings.auth_mode,
                "sources": {p: settings.source_for(p) for p in PANELS}}

    @app.get("/api/{panel}")
    async def panel(panel: str):
        if panel not in PANELS:
            return JSONResponse({"error": f"unknown panel {panel}"}, status_code=404)
        source = settings.source_for(panel)
        provider = providers[source]
        quiet = is_quiet(now(), settings.tz, settings.quiet_hours, settings.quiet_weekends)
        try:
            entry = await cache.get(panel, effective_ttl(TTL[panel], quiet), lambda: asyncio.to_thread(provider.get, panel))
        except FeedUnavailable:
            return JSONResponse({"error": f"{panel} is unavailable", "source": source}, status_code=503)
        as_of = datetime.fromtimestamp(entry.fetched_at, timezone.utc).isoformat()
        data = entry.value
        if panel == "globe":
            # Index moves come from the provider; sessions are computed here, on every request.
            data = {**data, "sessions": globe_sessions(exchanges, now())}
        return {"panel": panel, "source": source, "asOf": as_of, "stale": entry.stale, "quiet": quiet,
                "data": data}

    @app.get("/pair", response_class=HTMLResponse)
    async def pair_page():
        if settings.auth_mode != "pair":
            return RedirectResponse("/", status_code=303)
        return PAIR_PAGE

    @app.post("/api/pair/start")
    async def pair_start():
        if settings.auth_mode != "pair":
            return JSONResponse({"error": "pairing is off"}, status_code=404)
        code, secret = pairing.start()
        return {"code": code, "secret": secret}

    @app.get("/api/pair/poll")
    async def pair_poll(request: Request, code: str = "", secret: str = ""):
        if settings.auth_mode != "pair":
            return JSONResponse({"error": "pairing is off"}, status_code=404)
        result = pairing.poll(code, secret)
        if result is False:
            return JSONResponse({"status": "unknown"}, status_code=404)
        if result is None:
            return JSONResponse({"status": "waiting"}, status_code=202)
        response = JSONResponse({"status": "approved", "device": result})
        set_device_cookie(response, request, result)
        return response

    @app.get("/approve", response_class=HTMLResponse)
    async def approve_form():
        if settings.auth_mode != "pair":
            return RedirectResponse("/", status_code=303)
        return approve_page()

    @app.post("/api/pair/approve", response_class=HTMLResponse)
    async def pair_approve(request: Request):
        if settings.auth_mode != "pair":
            return HTMLResponse("Pairing is off.", status_code=404)
        form = {k: v[0] for k, v in parse_qs((await request.body()).decode(errors="replace")).items()}
        code, device, password = form.get("code", ""), form.get("device", ""), form.get("password", "")
        client = request.client.host if request.client else "unknown"
        if pairing.locked_out(client):
            return HTMLResponse(approve_page("Too many tries. Wait 10 minutes."), status_code=429)
        if not auth.password_ok(password, settings.admin_password):
            pairing.fail(client)
            return HTMLResponse(approve_page("Wrong password."), status_code=403)
        name = " ".join(device.split())[:40] or "tv"
        if not pairing.approve(code, name):
            pairing.fail(client)
            return HTMLResponse(approve_page("Unknown or expired code."), status_code=400)
        return HTMLResponse(approve_page(f"Approved: {name}. The TV will open in a few seconds.", ok=True))

    app.mount("/", StaticFiles(directory=settings.static_dir, html=True), name="page")
    return app
