"""The offline monitor itself must not own a client or a retired generation."""

import asyncio
import gc
import weakref

import pytest

import bot
import flow
import structure as s
from lab import resources


def test_a_retained_graph_is_distinguished_from_a_weak_observation():
    tracker = resources.Witnesses(2)
    plant = s.germinate(42)
    tracker.add("body", plant)
    tracker.add("same", plant)
    with pytest.raises(ValueError):
        tracker.add("overflow", plant)
    assert tracker.living() == {"body": 1, "same": 1}
    with pytest.raises(ValueError):
        tracker.require_release()
    del plant
    assert tracker.living() == {"body": 0, "same": 0}
    tracker.require_release()
    assert tracker.living() == {}
    with pytest.raises(ValueError):
        resources.Witnesses(1_000_000)


def test_one_complete_window_observes_and_releases_workers(monkeypatch):
    async def once():
        client = bot.EpiphyteClient()
        ref = weakref.ref(client)
        tracker = resources.Witnesses()
        loop = asyncio.get_running_loop()
        submit = loop.run_in_executor
        with resources.workers(tracker):
            assert await client._cache.get(b"synthetic", lambda: b"png") == b"png"
            assert await client._read_portrait(lambda: 42) == 42
        assert loop.run_in_executor == submit
        await resources.drain()
        assert tracker.observations["future"] == 2 and tracker.observations["closure"] >= 1
        await tracker.handoff()
        tracker.require_release()
        report = resources.sample(client)
        assert report["cached_bytes"] == 3 and report["cache"] == 1
        assert not report["pending"] and not report["queue"] and not report["jobs"]
        assert report["threads"] > 0 and report["live_tasks"] == 1
        resources.idle(client)
        await client._cache.workers.acquire()
        with pytest.raises(ValueError):
            resources.idle(client)
        client._cache.workers.release()
        await client.close()
        resources.idle(client)
        assert resources.sample(client)["cache"] == 0
        assert client._cache.capacity._value == flow.PENDING
        return ref

    policy = gc.get_threshold()
    original = gc.isenabled()

    def forbid(*args):
        raise AssertionError("Never tune the collector for the measurements")

    with monkeypatch.context() as m:
        for name in ("disable", "set_threshold", "collect"):
            m.setattr(gc, name, forbid)
        ref = asyncio.run(once())
    assert gc.get_threshold() == policy and gc.isenabled() == original
    gc.collect()
    assert ref() is None


def test_done_callback_may_precede_disposal_but_a_true_owner_still_fails():
    async def once():
        tracker = resources.Witnesses()
        holder = [s.germinate(42)]
        tracker.add("body", holder[0])
        tracker.add("twice", holder[0])
        with pytest.raises(TimeoutError):
            await tracker.handoff(timeout=0)
        with pytest.raises(ValueError):
            tracker.require_release()
        asyncio.get_running_loop().call_soon(holder.clear)
        assert await tracker.handoff() == {"body": 1, "twice": 1}
        assert tracker.living() == {"body": 0, "twice": 0}
        tracker.require_release()
        assert await tracker.handoff() == {}

    asyncio.run(once())
