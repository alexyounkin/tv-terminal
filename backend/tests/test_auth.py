from fastapi.testclient import TestClient

from terminal_backend import auth
from terminal_backend.app import create_app
from terminal_backend.config import Settings

SECRET = "s" * 32
TOKEN = "t" * 24


def client(**kw):
    settings = Settings(secret_key=SECRET, **kw)
    settings.validate()
    return TestClient(create_app(settings), base_url="https://tv.example.com")


def test_off_mode_is_open():
    c = client()
    assert c.get("/api/news").status_code == 200
    assert c.get("/").status_code == 200


def test_token_mode_rejects_without_token():
    c = client(auth_mode="token", tv_token=TOKEN)
    assert c.get("/api/news").status_code == 401
    assert c.get("/").status_code == 401
    assert c.get("/api/health").status_code == 200  # health stays public for page detection


def test_token_in_url_becomes_httponly_cookie_and_leaves_url():
    c = client(auth_mode="token", tv_token=TOKEN)
    r = c.get(f"/?view=macro&token={TOKEN}", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/?view=macro"
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=lax" in cookie
    assert c.get("/api/news").status_code == 200  # the cookie now works


def test_wrong_token_and_bearer():
    c = client(auth_mode="token", tv_token=TOKEN)
    assert c.get("/api/news?token=wrong-token-wrong-token").status_code == 401
    assert c.get("/api/news", headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 200


def test_tampered_or_revoked_cookie_is_rejected():
    c = client(auth_mode="token", tv_token=TOKEN, revoked_devices=["kitchen"])
    c.cookies.set(auth.COOKIE, auth.sign_device("x" * 32, "living room"))
    assert c.get("/api/news").status_code == 401
    c.cookies.set(auth.COOKIE, auth.sign_device(SECRET, "kitchen"))
    assert c.get("/api/news").status_code == 401
    c.cookies.set(auth.COOKIE, auth.sign_device(SECRET, "living room"))
    assert c.get("/api/news").status_code == 200


def test_pair_flow():
    c = client(auth_mode="pair", admin_password="hunter2-but-longer")
    assert c.get("/", follow_redirects=False).headers["location"] == "/pair"
    start = c.post("/api/pair/start").json()
    code, secret = start["code"], start["secret"]
    assert len(code) == 6
    assert c.get(f"/api/pair/poll?code={code}&secret={secret}").status_code == 202

    form = {"code": code, "device": "living room", "password": "nope"}
    assert c.post("/api/pair/approve", data=form).status_code == 403
    form["password"] = "hunter2-but-longer"
    assert c.post("/api/pair/approve", data=form).status_code == 200

    r = c.get(f"/api/pair/poll?code={code}&secret={secret}")
    assert r.status_code == 200 and "httponly" in r.headers["set-cookie"].lower()
    assert c.get("/api/news").status_code == 200
    # single use: the code is gone
    assert c.get(f"/api/pair/poll?code={code}&secret={secret}").status_code == 404


def test_poll_needs_the_secret():
    c = client(auth_mode="pair", admin_password="pw-pw-pw-pw")
    code = c.post("/api/pair/start").json()["code"]
    assert c.get(f"/api/pair/poll?code={code}&secret=guess").status_code == 404


def test_approve_is_rate_limited():
    c = client(auth_mode="pair", admin_password="pw-pw-pw-pw")
    for _ in range(auth.MAX_FAILURES):
        assert c.post("/api/pair/approve", data={"code": "AAAAAA", "device": "x", "password": "bad"}).status_code == 403
    code = c.post("/api/pair/start").json()["code"]
    r = c.post("/api/pair/approve", data={"code": code, "device": "x", "password": "pw-pw-pw-pw"})
    assert r.status_code == 429


def test_codes_expire():
    clock = [0.0]
    store = auth.PairingStore(clock=lambda: clock[0])
    code, secret = store.start()
    clock[0] += auth.CODE_TTL + 1
    assert store.approve(code, "tv") is False
    assert store.poll(code, secret) is False


def test_cookie_signature_roundtrip_and_expiry():
    cookie = auth.sign_device(SECRET, "den", now=1000)
    assert auth.verify_device(SECRET, cookie, now=2000) == "den"
    assert auth.verify_device(SECRET, cookie, now=1000 + auth.COOKIE_MAX_AGE + 1) is None
    assert auth.verify_device(SECRET, cookie + "x", now=2000) is None


def test_auth_settings_are_validated():
    import pytest
    with pytest.raises(ValueError):
        Settings(auth_mode="token", secret_key=SECRET, tv_token="short").validate()
    with pytest.raises(ValueError):
        Settings(auth_mode="pair", secret_key="", admin_password="x").validate()


def test_global_failure_cap_stops_address_rotation():
    store = auth.PairingStore(clock=lambda: 0.0)
    for i in range(auth.MAX_FAILURES_TOTAL):
        store.fail(f"10.0.0.{i}")
    assert store.locked_out("10.9.9.9")
