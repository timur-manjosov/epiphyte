"""Synchronization, exact skip decisions and passive Discord surfaces."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import replace
from functools import partial
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from test_bot import _echo_message, _forbidden, _make_interaction, _post
from test_clearwater import Time, client_at, message, visible_guild

import bot
import flow
import ledger
import storage
import structure
from test_persistence import prime


def image(plant, water=0.0, voice=0.0, rings=(), wind=False):
    return flow.fingerprint(plant, water, voice, rings, wind)


def test_exact_and_versioned_fingerprints(monkeypatch):
    plant = structure.germinate(42)
    key = image(plant)
    old = replace(plant, step_count=10000)
    assert key == image(old, voice=1.0, wind=True)
    assert key != image(plant, 5e-324)
    assert key != image(structure.germinate(43))
    grown = structure.grow(plant, structure.genome_from_seed(42), 1, 10)
    larger = structure.grow(grown, structure.genome_from_seed(42), 1, 5)
    assert len({key, image(grown), image(larger), image(grown, voice=0.81), image(grown, wind=True)}) == 5
    ring = (structure.Ring(2025, 0.6, False),)
    assert image(grown, rings=ring) == image(plant, 1, 1, ring, True)
    assert image(grown, rings=ring) != image(grown, rings=(replace(ring[0], scarred=True),))
    monkeypatch.setattr(flow, "VERSION", ("next",))
    assert key != image(plant)


def test_single_flight_and_cancelled_waiter(monkeypatch):
    cache = flow.RenderCache()
    start, go = threading.Event(), threading.Event()

    def render():
        start.set()
        assert go.wait(3)
        return b"png"

    async def run():
        a = asyncio.create_task(cache.get(b"one", render))
        assert await asyncio.to_thread(start.wait, 3)
        b = asyncio.create_task(cache.get(b"one", render))
        a.cancel()
        with pytest.raises(asyncio.CancelledError):
            await a
        go.set()
        assert await b == b"png"
        assert cache.misses == cache.shared == 1
        assert await cache.get(b"one", render) == b"png" and cache.hits == 1
        with pytest.raises(ZeroDivisionError):
            await cache.get(b"bad", lambda: 1 / 0)
        assert not cache.pending
        assert await cache.get(b"bad", lambda: b"ok") == b"ok"
        monkeypatch.setattr(flow, "MAX_BYTES", 5)
        monkeypatch.setattr(flow, "MAX_ENTRY", 4)
        await cache.get(b"new", lambda: b"new")
        await cache.get(b"large", lambda: b"12345")
        assert list(cache.entries) == [b"bad", b"new"] and cache.size == 5
        monkeypatch.setattr(flow, "TTL", 0)
        assert await cache.get(b"bad", lambda: b"no") == b"no"

    asyncio.run(run())


def channel(number=55):
    ch = MagicMock()
    ch.send = AsyncMock(side_effect=partial(_post, number))
    ch.get_partial_message.return_value.edit = _echo_message(ch)
    ch.get_partial_message.return_value.delete = AsyncMock()
    ch.fetch_message = AsyncMock()
    return ch


@pytest.fixture
def delivery(tmp_path, monkeypatch):
    clock = Time()
    client = client_at(tmp_path / "d.db", clock, monkeypatch)
    del client.refresh_channel_message
    ch = channel()
    client._text_channel = AsyncMock(return_value=ch)
    client._connection.user = NS(id=99)
    monkeypatch.setattr(flow, "paint", lambda *_: b"png")
    asyncio.run(client.germinate_plant(1, 100, clock.wall))
    yield client, ch, clock
    asyncio.run(client._close_storage())


def test_noop_footer_digest_and_alt(delivery):
    client, ch, _clock = delivery
    edit = ch.get_partial_message.return_value.edit

    async def run():
        await client.refresh_channel_message(1)
        assert client._receipts[1].status == "sent"
        client._cache.entries.clear()
        await client.refresh_channel_message(1)
        assert ch.send.await_count == 1 and not edit.await_count and client._cache.misses == 1
        state = client.state(1)
        client._states[1] = replace(state, structure=replace(state.structure, step_count=48))
        await client.refresh_channel_message(1)
        assert edit.await_count == 1 and set(edit.call_args.kwargs) == {"embed"}
        client._states[1] = replace(client.state(1), moisture=0.01)
        await client.refresh_channel_message(1)
        assert client._cache.misses == 2
        assert all("attachments" not in call.kwargs for call in edit.await_args_list)
        client._states[1] = replace(client.state(1), moisture=0.5)
        await client.refresh_channel_message(1)
        assert client._cache.misses == 3
        assert "fresh" in edit.call_args.kwargs["attachments"][0].description
        assert client._storage.load_all()[1].structure == state.structure

    asyncio.run(run())


def test_uncertain_create_persists_and_never_blindly_posts(delivery, tmp_path, monkeypatch):
    client, ch, clock = delivery
    ch.send.side_effect = TimeoutError()

    async def empty(**kwargs):
        if False:
            yield

    async def found(**kwargs):
        yield NS(author=NS(id=99), id=89, attachments=[NS(filename="plant.png")])

    async def run():
        await client.refresh_channel_message(1)
        assert client._receipts[1].status == "creating"
        await client._close_storage()
        retry = client_at(tmp_path / "d.db", clock, monkeypatch)
        del retry.refresh_channel_message
        retry._connection.user = NS(id=99)
        retry._text_channel = AsyncMock(return_value=ch)
        ch.history = empty
        await retry.refresh_channel_message(1)
        assert retry._receipts[1].status == "creating" and ch.send.await_count == 1
        ch.history = found
        await retry.refresh_channel_message(1)
        assert retry.state(1).message_id == 89 and retry._receipts[1].status == "sent"
        assert ch.send.await_count == 1
        await retry._close_storage()

    asyncio.run(run())


def test_gateway_delete_rebind_permission_recovery(delivery):
    client, ch, clock = delivery

    async def run():
        ch.send.side_effect = _forbidden()
        await client.refresh_channel_message(1)
        assert client._receipts[1].status == "failed"
        assert client.state(1).channel_unreachable_since == clock.wall
        client._request(1)
        assert not client._outbox.tasks
        ch.send.side_effect = partial(_post, 55)
        await client.on_guild_channel_update(ch, NS(guild=visible_guild(), id=100))
        await client._outbox.join()
        assert client._receipts[1].status == "sent" and client.state(1).message_id == 55
        ch.send.side_effect = partial(_post, 56)
        await client.on_raw_message_delete(NS(guild_id=1, channel_id=100, message_id=55))
        await client._outbox.join()
        assert client.state(1).message_id == 56
        ch.fetch_message.side_effect = discord.NotFound(NS(status=404, reason="gone"), "gone")
        clock.add(86401)
        ch.send.side_effect = partial(_post, 57)
        await client.refresh_channel_message(1)
        assert client.state(1).message_id == 57
        await client.set_channel(1, 200)
        assert client.state(1).message_id is None and client._receipts[1].status == "missing"

    asyncio.run(run())


def test_clock_never_waits_for_a_slow_post_and_route_does_not_restore_snapshot(delivery):
    client, ch, clock = delivery
    entered, go = asyncio.Event(), asyncio.Event()

    async def send(**kwargs):
        entered.set()
        await go.wait()
        return _post(66, **kwargs)

    ch.send.side_effect = send

    async def run():
        await client.germinate_plant(2, 200, clock.wall)
        other = channel()
        client._text_channel = AsyncMock(side_effect=lambda cid: ch if cid == 100 else other)
        for guild in (1, 2):
            prime(client, guild, clock.wall)
        client._request(1)
        await asyncio.wait_for(entered.wait(), 3)
        await asyncio.wait_for(client.metabolic_tick(), 3)
        await asyncio.wait_for(client.on_message(message()), 3)
        assert not go.is_set() and client.state(2).clock.ticks == client.state(1).clock.ticks == 1
        assert client.state(1).moisture == 0.05
        go.set()
        await client._outbox.join()
        assert client._storage.load_all() == client._states
        assert client.state(1).message_id == 66 and client.state(1).moisture == 0.05
        assert client.state(2).message_id == 55

    asyncio.run(run())


def test_superseded_render_and_queued_reanchor(delivery, monkeypatch):
    client, ch, _clock = delivery
    start, go = threading.Event(), threading.Event()

    def paint(plant, water, *args):
        if not water:
            start.set()
            assert go.wait(4)
        return str(water).encode()

    monkeypatch.setattr(flow, "paint", paint)

    async def run():
        client._request(1)
        assert await asyncio.to_thread(start.wait, 3)
        await client.on_message(message())
        anchor = asyncio.create_task(client.reanchor_channel_message(1))
        go.set()
        await anchor
        await client._outbox.join()
        assert ch.send.await_count == 1
        assert ch.send.call_args.kwargs["file"].fp.getvalue() == b"0.05"
        assert client.state(1) == client._storage.load_all()[1]

    asyncio.run(run())


def test_passive_private_cache_failure_and_concurrent_tick(delivery, monkeypatch):
    client, _ch, clock = delivery
    monkeypatch.setattr(bot, "client", client)

    def biological():
        db = client._storage._connection
        return {
            name: list(map(tuple, db.execute(f"SELECT * FROM {name}")))
            for name in ledger.PROTECTED
            if name != "delivery"
        }

    async def run():
        await client.on_message(message())
        prime(client, 1, clock.wall)
        await client.refresh_channel_message(1)
        before = biological()
        for _ in range(2):
            interaction = _make_interaction()
            await bot.plant.callback(interaction)
            interaction.response.defer.assert_awaited_once()
        assert client._cache.hits == 2 and biological() == before
        client._cache.entries.clear()
        with monkeypatch.context() as patch:
            patch.setattr(flow, "paint", lambda *_: 1 / 0)
            with pytest.raises(ZeroDivisionError):
                await bot.plant.callback(_make_interaction())
        assert biological() == before
        entered, go = asyncio.Event(), asyncio.Event()

        async def hold(**kwargs):
            entered.set()
            await go.wait()

        interaction = _make_interaction()
        interaction.followup.send.side_effect = hold
        view = asyncio.create_task(bot.plant.callback(interaction))
        await asyncio.wait_for(entered.wait(), 3)
        await client.advance_life(1, clock.wall)
        after = biological()
        go.set()
        await view
        assert biological() == after and client.state(1).clock.ticks == 1

    asyncio.run(run())


def test_queue_bounds_fairness_and_shutdown():
    async def run():
        client = bot.EpiphyteClient()
        entered, go = asyncio.Event(), asyncio.Event()
        seen = []

        async def work(g):
            seen.append(g)
            if len(seen) == flow.DELIVERIES:
                entered.set()
            await go.wait()

        client.refresh_channel_message = work
        for g in range(1, 101):
            client._states[g] = storage.GuildState(g, structure.germinate(g), 0, 0, g, None)
            for _ in range(4):
                client._request(g)
        await asyncio.wait_for(entered.wait(), 3)
        assert len(client._outbox.tasks) == flow.DELIVERIES and client._outbox.peak == flow.QUEUE
        go.set()
        await client._outbox.join()
        assert seen == list(range(1, 101))
        entered.clear()
        go.clear()
        seen.clear()
        for g in client._states:
            client._request(g)
        await asyncio.wait_for(entered.wait(), 3)
        await asyncio.wait_for(client.close(), 2)
        assert not client._outbox.queue and client._cache.closed

    asyncio.run(run())


def test_failed_edit_and_restart_verification(delivery, tmp_path, monkeypatch):
    client, ch, clock = delivery

    async def run():
        await client.refresh_channel_message(1)
        await client._close_storage()
        reopened = client_at(tmp_path / "d.db", clock, monkeypatch)
        del reopened.refresh_channel_message
        reopened._text_channel = AsyncMock(return_value=ch)
        reopened._connection.user = NS(id=99)
        ch.fetch_message.return_value = NS(
            id=55,
            embeds=[ch.send.call_args.kwargs["embed"].copy()],
            author=NS(id=99),
            attachments=[NS(filename="plant.png", description=ch.send.call_args.kwargs["file"].description)],
        )
        reopened._request(1, reconcile=True)
        await reopened._outbox.join()
        assert ch.fetch_message.await_count == 1 and reopened._cache.misses == 0
        edit = ch.get_partial_message.return_value.edit
        echo = edit.side_effect
        edit.side_effect = OSError()
        await reopened.on_message(message())
        monkeypatch.setattr(flow, "paint", lambda *_: b"different")
        await reopened.refresh_channel_message(1)
        assert reopened._receipts[1].status == "editing"
        edit.side_effect = echo
        await reopened.refresh_channel_message(1)
        assert reopened._receipts[1].status == "sent"
        await reopened._close_storage()

    asyncio.run(run())


def test_peak_pending_and_running_paints():
    cache = flow.RenderCache()
    start, go = threading.Event(), threading.Event()
    lock = threading.Lock()
    active = 0
    peak = 0

    def hold():
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(active, peak)
            if active == flow.RENDERS:
                start.set()
        assert go.wait(5)
        with lock:
            active -= 1
        return b"png"

    async def run():
        work = [asyncio.create_task(cache.get(bytes([i]), hold)) for i in range(50)]
        try:
            assert await asyncio.to_thread(start.wait, 4)
            assert len(cache.pending) == flow.PENDING
        finally:
            go.set()
        await asyncio.gather(*work)
        assert peak == flow.RENDERS and cache.peak == flow.PENDING
        assert len(cache.entries) == flow.MAX_CACHE

    asyncio.run(run())


def test_rebind_defers_and_cleans_up_a_late_confirmation(delivery, monkeypatch):
    from test_bot import _make_channel

    client, old, _clock = delivery
    monkeypatch.setattr(bot, "client", client)
    new = channel(88)
    client._text_channel = AsyncMock(side_effect=lambda cid: old if cid == 100 else new)
    entered, go, ack = asyncio.Event(), asyncio.Event(), asyncio.Event()

    async def post(**kwargs):
        entered.set()
        await go.wait()
        return _post(77, **kwargs)

    old.send.side_effect = post
    interaction = _make_interaction()
    interaction.response.defer.side_effect = lambda **kw: ack.set()

    async def run():
        client._request(1)
        await asyncio.wait_for(entered.wait(), 3)
        move = asyncio.create_task(bot.epiphyte_channel.callback(interaction, _make_channel(200)))
        await asyncio.wait_for(ack.wait(), 3)
        assert not move.done() and not new.send.await_count
        go.set()
        await move
        await client._outbox.join()
        assert old.get_partial_message.call_args.args == (77,)
        old.get_partial_message.return_value.delete.assert_awaited_once()
        interaction.followup.send.assert_awaited_once()
        assert client.state(1).message_id == 88 and client.state(1).channel_id == 200
        assert client._storage.load_all()[1] == client.state(1)

    asyncio.run(run())
