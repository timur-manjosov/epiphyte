"""Committed handovers and LRU changes with actual in-flight readers."""

import asyncio
import threading

import pytest
from test_clearwater import message
from test_vesper_delivery import drained, window
from test_vesper_recovery import confirm_png

import flow
import structure as s
from test_persistence import prime


def test_blocked_commissioned_tick_orders_concurrent_water_once(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch, water=0.0) as (client, clock, _, _):
            loop = asyncio.get_running_loop()
            store = client._guild_storage(1)
            write = store.save_tick
            entered, release, waiting = asyncio.Event(), threading.Event(), asyncio.Event()

            def held(*args):
                loop.call_soon_threadsafe(entered.set)
                assert release.wait(10)
                return write(*args)

            async def water():
                waiting.set()
                await client.on_message(message())

            monkeypatch.setattr(store, "save_tick", held)
            task = asyncio.create_task(client.advance_life(1, clock.wall))
            try:
                await asyncio.wait_for(entered.wait(), 5)
                second = asyncio.create_task(water())
                await asyncio.wait_for(waiting.wait(), 5)
                assert not second.done() and client._timelines[1].locked()
                assert client.state(1).structure.step_count == 0
                assert not client.state(1).moisture
            finally:
                release.set()
            await asyncio.wait_for(asyncio.gather(task, second), 5)
            await drained(client)
            await client.on_message(message())
            state = client.state(1)
            assert state == client._storage.load_all()[1]
            assert state.structure.step_count == state.clock.ticks == 1
            assert state.moisture == 0.05
            (year,) = client._yearly[1].values()
            assert year.moisture_sum == 0.0 and year.ticks == 1

    asyncio.run(run())


def test_successor_commits_while_the_retired_body_is_being_painted(tmp_path, monkeypatch):
    async def run():
        genome = s.genome_from_seed(42)
        dead = s.grow(s.grow(s.germinate(42), genome, 1, 6), genome, 0, 100)
        assert s.is_dead(dead)
        async with window(tmp_path, monkeypatch, initial=dead, water=0.0) as (client, clock, dest, _):
            for count in (1, 2):
                await client.advance_life(1, clock.wall)
                await drained(client)
                assert client.state(1).dead_ticks == count
                clock.add(3600)
                prime(client, 1, clock.wall)
            # A missing attachment prompts a new read of the old body.
            client._cache.stop()
            client._cache = flow.RenderCache()
            dest.seen.clear()
            dest.remote.attachments.clear()
            loop = asyncio.get_running_loop()
            entered, release = asyncio.Event(), threading.Event()
            original = flow.paint

            def held(plant, *args):
                if plant.generation == dead.generation:
                    loop.call_soon_threadsafe(entered.set)
                    assert release.wait(10)
                return original(plant, *args)

            monkeypatch.setattr(flow, "paint", held)
            client._request(1, reconcile=True)
            try:
                await asyncio.wait_for(entered.wait(), 5)
                await asyncio.wait_for(client.advance_life(1, clock.wall), 5)
                assert client.state(1).structure == s.germinate_successor(dead)
                assert client._storage.load_all()[1] == client.state(1)
                assert not dest.seen
            finally:
                release.set()
            await drained(client)
            assert dest.names == ["plant.png"]
            assert dest.seen[0].fp.getvalue() == original(*client._drawing(client.state(1), clock.wall))
            assert client._cache.misses == 2
            confirm_png(client, clock, dest)

    asyncio.run(run())


@pytest.mark.parametrize("bound", ("count", "bytes"))
def test_a_shared_job_survives_the_eviction_of_its_last_warm_neighbour(monkeypatch, bound):
    async def run():
        cache = flow.RenderCache()
        loop = asyncio.get_running_loop()
        entered, release = asyncio.Event(), threading.Event()

        def held():
            loop.call_soon_threadsafe(entered.set)
            assert release.wait(10)
            return b"painting"

        def wrong():
            raise AssertionError("Painted the same key twice")

        await cache.get(b"a", lambda: b"original")
        viewer = asyncio.create_task(cache.get(b"b", held))
        try:
            await asyncio.wait_for(entered.wait(), 5)
            assert await cache.get(b"a", wrong) == b"original"
            viewer.cancel()
            with pytest.raises(asyncio.CancelledError):
                await viewer
            follower = asyncio.create_task(cache.get(b"b", wrong))
            assert await cache.get(b"c", lambda: b"replaced") == b"replaced"
            assert list(cache.entries) == [b"c"] and list(cache.pending) == [b"b"]
            assert not follower.done() and cache.shared == 1
        finally:
            release.set()
        assert await follower == await cache.get(b"b", wrong) == b"painting"
        assert list(cache.entries) == [b"b"] and cache.size == 8
        assert cache.hits == 2 and cache.misses == 3 and not cache.pending
        cache.stop()

    monkeypatch.setattr(flow, "MAX_CACHE" if bound == "count" else "MAX_BYTES", 1 if bound == "count" else 8)
    asyncio.run(run())
