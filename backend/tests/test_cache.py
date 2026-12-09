import asyncio

import pytest

from terminal_backend.cache import FeedCache, FeedUnavailable


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def run(coro):
    return asyncio.run(coro)


def counter(values):
    calls = {"n": 0}

    async def fetch():
        calls["n"] += 1
        v = values[min(calls["n"], len(values)) - 1]
        if isinstance(v, Exception):
            raise v
        return v

    return fetch, calls


def test_fresh_value_is_served_from_cache_until_ttl():
    clock = Clock()
    cache = FeedCache(clock=clock)
    fetch, calls = counter([1, 2])
    assert run(cache.get("k", 60, fetch)).value == 1
    clock.t += 59
    assert run(cache.get("k", 60, fetch)).value == 1
    assert calls["n"] == 1
    clock.t += 2
    assert run(cache.get("k", 60, fetch)).value == 2
    assert calls["n"] == 2


def test_failure_serves_last_good_copy_marked_stale():
    clock = Clock()
    cache = FeedCache(clock=clock)
    fetch, _ = counter([1, RuntimeError("down")])
    run(cache.get("k", 10, fetch))
    clock.t += 11
    entry = run(cache.get("k", 10, fetch))
    assert entry.value == 1 and entry.stale


def test_failure_with_no_copy_raises():
    cache = FeedCache(clock=Clock())
    fetch, _ = counter([RuntimeError("down")])
    with pytest.raises(FeedUnavailable):
        run(cache.get("k", 10, fetch))


def test_backoff_blocks_retries_for_90_seconds():
    clock = Clock()
    cache = FeedCache(backoff=90, clock=clock)
    fetch, calls = counter([RuntimeError("down"), RuntimeError("down"), 7])
    with pytest.raises(FeedUnavailable):
        run(cache.get("k", 10, fetch))
    clock.t += 89
    with pytest.raises(FeedUnavailable):
        run(cache.get("k", 10, fetch))
    assert calls["n"] == 1  # no upstream call during the backoff
    clock.t += 2
    with pytest.raises(FeedUnavailable):
        run(cache.get("k", 10, fetch))  # second real attempt fails, backoff restarts
    assert calls["n"] == 2
    clock.t += 91
    assert run(cache.get("k", 10, fetch)).value == 7
    assert not cache.in_backoff("k")


def test_backoff_is_per_feed():
    clock = Clock()
    cache = FeedCache(clock=clock)
    bad, _ = counter([RuntimeError("down")])
    good, _ = counter(["ok"])
    with pytest.raises(FeedUnavailable):
        run(cache.get("a", 10, bad))
    assert run(cache.get("b", 10, good)).value == "ok"


def test_concurrent_requests_share_one_fetch():
    cache = FeedCache(clock=Clock())
    calls = {"n": 0}

    async def slow():
        calls["n"] += 1
        await asyncio.sleep(0.05)
        return "v"

    async def many():
        return await asyncio.gather(*(cache.get("k", 60, slow) for _ in range(5)))

    assert [e.value for e in run(many())] == ["v"] * 5
    assert calls["n"] == 1
