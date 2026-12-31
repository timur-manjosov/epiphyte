"""An observed hour can race shutdown before a guild takes its connection."""

import asyncio
from contextlib import closing
from copy import deepcopy
from unittest.mock import Mock

import pytest
from test_vesper_delivery import drained, window

import identity
import storage
import structure as s
from test_persistence import prime


@pytest.mark.parametrize("stage", ["growth", "waiting", "succession"])
def test_shutdown_between_preparation_and_commit_cannot_publish_an_unwritten_life(
    tmp_path, monkeypatch, stage
):
    async def run():
        genome = s.genome_from_seed(42)
        dead = s.grow(s.grow(s.germinate(42), genome, 1, 10), genome, 0, 100)
        assert s.is_dead(dead)
        initial = s.germinate(42) if stage == "growth" else dead
        async with window(tmp_path, monkeypatch, initial=initial) as (client, clock, dest, path):
            if stage == "succession":
                for _ in range(2):
                    await client.advance_life(1, clock.wall)
                    await drained(client)
                    clock.add(3600)
                    prime(client, 1, clock.wall)
                assert client.state(1).dead_ticks == 2

            prior = client.state(1)
            years = deepcopy(client._yearly)
            requests = Mock(wraps=client._after_step)
            monkeypatch.setattr(client, "_after_step", requests)
            called = asyncio.Event()
            operation = "_store_rebirth" if stage == "succession" else "_store_tick"
            commit = getattr(client, operation)

            async def begin(*args):
                called.set()
                return await commit(*args)

            monkeypatch.setattr(client, operation, begin)
            # Delay just the routing merge. No guild transaction is live yet.
            async with client._message_lock(1):
                task = asyncio.create_task(client.advance_life(1, clock.wall))
                await asyncio.wait_for(called.wait(), 5)
                await client.close()
                assert client.shutdown_failure() is None and not task.done()
            await task
            with closing(storage.Storage(str(path))) as saved:
                states, bad = saved.start(identity.read_key())
                assert not bad and states[1] == prior
                assert saved.load_all_yearly_rings() == years
            assert client.state(1) is prior
            assert client._yearly == years
            assert not client._openings and "plant.gif" not in dest.names
            assert client._dropped_writes == {1}
            requests.assert_not_called()

    asyncio.run(run())


@pytest.mark.parametrize("stage", ["growth", "dieback", "waiting"])
def test_scans_during_a_commissioned_hour_never_run_on_the_loop(tmp_path, monkeypatch, stage):
    """Include the dead host with no tips and the pair of scar counts."""
    import threading

    async def run():
        genome = s.genome_from_seed(42)
        tree = s.grow(s.germinate(42), genome, 1, 25)
        if stage == "waiting":
            tree = s.grow(tree, genome, 0.0, 100)
            assert s.is_dead(tree)
        water = 1.0 if stage == "growth" else 0.0
        async with window(tmp_path, monkeypatch, initial=tree, water=water, release=None) as (
            client,
            clock,
            _,
            path,
        ):
            main = threading.get_ident()
            seen = []

            def trace(original):
                def checked(*args):
                    seen.append((original.__name__, threading.get_ident()))
                    return original(*args)

                return checked

            with monkeypatch.context() as watch:
                for name in ("grow", "is_dead", "dead_node_count"):
                    watch.setattr(s, name, trace(getattr(s, name)))
                await client.advance_life(1, clock.wall)
                await drained(client)
            assert seen and all(thread != main for _, thread in seen), seen
            state = client.state(1)
            assert state.clock.ticks == 1
            if stage == "waiting":
                assert state.structure == tree and state.dead_ticks == 1
            else:
                assert state.structure.step_count == tree.step_count + 1
                lost = s.dead_node_count(state.structure) - s.dead_node_count(tree)
                assert client._yearly[1][s.calendar_year(clock.wall)].wood_lost == lost
                assert (lost > 0) == (stage == "dieback")
            with closing(storage.Storage(str(path))) as saved:
                assert saved.start(identity.read_key())[0][1] == state

    asyncio.run(run())
