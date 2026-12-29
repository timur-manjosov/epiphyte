"""Replay old image receipts through a real Clearwater store and an offline transport."""

import asyncio
import hashlib
import math
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from test_bot import _make_interaction
from test_clearwater import KEY, Time, archives, client_at
from test_clearwater_flow import channel

import bot
import clearwater
import firstlight
import flow
import ledger
import observation
import presentation
import storage
import structure as s
from test_persistence import _stored_bodies


def test_nonfinite_readings_cannot_become_full_light_or_full_roots():
    seed = s.germinate(1)
    plant = s.grow(seed, s.genome_from_seed(1), 1, 2)
    assert not s.is_germ(plant)
    for bad in (math.nan, math.inf, -math.inf):
        for operation in (flow.fingerprint, flow.paint):
            with pytest.raises(ValueError):
                operation(seed, bad, 0.0, (), False)
            with pytest.raises(ValueError):
                operation(plant, bad, 0.0, (), False)
            with pytest.raises(ValueError):
                operation(plant, 1.0, bad, (), False)


@pytest.mark.parametrize(
    ("domain", "water", "upload"),
    [
        ("jadeweave/1", 0.75, True),
        ("firstlight/1", 0.75, True),
        ("firstlight/1", 0.40, False),
    ],
)
def test_refreshes_the_image_key_once_and_uploads_only_changed_bytes(
    tmp_path, monkeypatch, domain, water, upload
):
    clock = Time()
    p = s.germinate(42)
    if domain == "jadeweave/1":
        p = s.grow(p, s.genome_from_seed(42), 0.7, 100)
        old_key = flow.digest(
            (flow.VERSION, domain, flow.GROWN_RUNTIME, flow._body(p).hex(), water, s.root_spread(0.0), False)
        )
        # PNG from the exact 263-node body at c87b8cb. Keep the current
        # description and panel below to isolate the image decision.
        old_content = bytes.fromhex("9ee686ba34c71a9b75e054941cf2d79ba3a9ae2fac375581e54ca28b20a0db22")
    else:
        old_key = flow.digest((flow.VERSION, domain, p.seed, water))
        with patch.object(firstlight, "_exposure", lambda q: q):
            old_content = hashlib.sha256(firstlight.portrait(42, water).getvalue()).digest()

    path = tmp_path / "synthetic.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, p, water, clock.wall, 100, 55))
    assert clearwater.upgrade(path, tmp_path / "before.db", KEY) == (1, 0)
    bodies, records = _stored_bodies(str(path)), archives(path)
    ch = channel()
    edit = ch.get_partial_message.return_value.edit
    author = SimpleNamespace(id=99)
    description = presentation.alt_text(p, water)
    ch.fetch_message.return_value = SimpleNamespace(
        id=55,
        embeds=[bot.build_plant_embed(water, p)],
        author=author,
        attachments=[SimpleNamespace(filename=bot.PLANT_IMAGE_FILENAME, description=description)],
    )
    panel = flow.digest(("panel/v1", bot.build_plant_embed(water, p).to_dict(), bot.PLANT_IMAGE_FILENAME))
    old = ledger.Receipt("sent", old_key, old_content, panel, flow.digest(description), clock.wall)
    current = flow.fingerprint(p, water, 0.0, (), False)
    assert old.image != current
    png = flow.paint(p, water, 0.0, (), False)
    content = hashlib.sha256(png).digest()
    assert (content != old_content) is upload

    def restart():
        client = client_at(path, clock, monkeypatch)
        del client.refresh_channel_message
        client._text_channel = AsyncMock(return_value=ch)
        client._connection.user = author
        return client

    async def exercise():
        client = restart()
        await client._route(client.state(1), old)
        await client._close_storage()
        client = restart()
        assert client._receipts[1] == old
        before = client.state(1)
        await client.refresh_channel_message(1)
        receipt = client._receipts[1]
        assert receipt.image == current and receipt.content == content
        if upload:
            (attachment,) = edit.await_args.kwargs["attachments"]
            assert attachment.fp.getvalue() == png and attachment.description == description
        await client.refresh_channel_message(1)
        assert client._cache.misses == 1 and client.state(1) == before
        await client._close_storage()
        client = restart()
        assert client._receipts[1] == receipt
        await client.refresh_channel_message(1)
        assert client._cache.misses == 0 and client.state(1) == before
        assert edit.await_count == int(upload)
        ch.send.assert_not_awaited()
        await client._close_storage()

    asyncio.run(exercise())
    assert _stored_bodies(str(path)) == bodies and archives(path) == records
    assert clearwater.verify(path, KEY) == (1, 0)


def test_worker_handoffs_preserve_the_streamed_host_guest_and_integer_identity(monkeypatch):
    seed = 0x5A5A1234ABCD0F0F
    p = s.grow(s.germinate(seed), s.genome_from_seed(seed), 0.7, 2688, 0.8, 0.5, 0.5)
    assert p.epiphyte
    legacy = replace(p, nodes=(*p.nodes[:-1], replace(p.nodes[-1], x=2**55 + 1)))
    s.validate(legacy)
    pauses = []
    monkeypatch.setattr(flow, "time", SimpleNamespace(sleep=pauses.append))
    # Both digests were recorded in an independent c87b8cb interpreter.
    assert flow._body(p).hex() == "13f597ee80fff2bb77c457b7b5f993a9af20592d07d49dde10478fbf88a7dcea"
    assert flow._body(legacy).hex() == "e08e5ddc597d3c5e6338fd84b76041c1e9c5327ba061ae94ae7ee92638249a8c"
    expected = sum((len(body.nodes) - 1) // flow._HANDOFF for body in (p, p.epiphyte.structure))
    assert expected and pauses == [0] * (2 * expected)


@pytest.mark.parametrize("cancel", [False, True])
def test_defer_precedes_one_bounded_snapshot_read_off_the_event_loop(monkeypatch, cancel):
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, 100)
    wall = 1_798_761_600.0
    monkeypatch.setattr(bot, "time", Time())  # the same January instant as the frozen reading
    old = storage.GuildState(1, p, 0.75, wall, 100, 55, clock=observation.Clock(wall))
    client = bot.EpiphyteClient()
    client._states[1] = old
    monkeypatch.setattr(bot, "client", client)
    monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: False)
    interaction = _make_interaction()
    main = threading.get_ident()
    calls = []
    started, release = threading.Event(), threading.Event()
    expected = flow.paint(p, 0.75, 0.0, (), False)
    description = presentation.alt_text(p, 0.75)
    original = bot.build_instrument_embed

    def trace(fn):
        def watch(*args):
            interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
            assert threading.get_ident() != main
            calls.append(fn.__name__)
            return fn(*args)

        return watch

    for module, name in ((flow, "fingerprint"), (bot, "build_plant_embed"), (presentation, "alt_text")):
        monkeypatch.setattr(module, name, trace(getattr(module, name)))

    def hold(*args):
        panel = trace(original)(*args)
        started.set()
        assert release.wait(5)
        return panel

    monkeypatch.setattr(bot, "build_instrument_embed", hold)

    async def run():
        # Leave exactly one of the existing description slots available.
        for _ in range(flow.PENDING - 1):
            await client._descriptions.acquire()
        assert not client._descriptions.locked()
        task = asyncio.create_task(bot.plant.callback(interaction))
        try:
            assert await asyncio.to_thread(started.wait, 4)
            assert client._descriptions.locked() and client._cache.misses == 0
            if cancel:
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
                interaction.followup.send.assert_not_awaited()
                assert client.state(1) == old and client._cache.misses == 0
                # Cancellation cannot interrupt a running worker. A ninth
                # reader has to wait until the worker itself has finished.
                assert client._descriptions.locked()
                release.set()
                await asyncio.wait_for(client._descriptions.acquire(), timeout=3)
                client._descriptions.release()
            else:
                # Another operation advances the live state during the read.
                new = replace(old, moisture=0.25)
                client._states[1] = new
                release.set()
                await task
                reply = interaction.followup.send.await_args.kwargs
                reply["view"].stop()
                assert reply["file"].fp.getvalue() == expected
                assert reply["file"].description == description
                assert client.state(1) == new and client._cache.misses == 1
            assert not client._descriptions.locked()
        finally:
            release.set()
            for _ in range(flow.PENDING - 1):
                client._descriptions.release()
            await client.close()

    asyncio.run(run())
    assert calls == ["fingerprint", "build_plant_embed", "alt_text", "build_instrument_embed"]


def test_a_cancelled_wait_and_a_failed_read_leave_every_private_slot_reusable():
    async def run():
        client = bot.EpiphyteClient()
        calls = []

        def fail():
            calls.append(1)
            raise ValueError("unreadable portrait")

        try:
            for _ in range(flow.PENDING):
                await client._descriptions.acquire()
            queued = asyncio.create_task(client._read_portrait(fail))
            await asyncio.sleep(0)
            queued.cancel()
            with pytest.raises(asyncio.CancelledError):
                await queued
            assert not calls and client._descriptions.locked()
            client._descriptions.release()
            with pytest.raises(ValueError, match="unreadable portrait"):
                await asyncio.wait_for(client._read_portrait(fail), timeout=3)
            assert calls == [1]
            assert await asyncio.wait_for(client._read_portrait(lambda: 42), timeout=3) == 42
            await client._descriptions.acquire()
            assert client._descriptions.locked()
            for _ in range(flow.PENDING):
                client._descriptions.release()
        finally:
            await client.close()

    asyncio.run(run())


@pytest.mark.parametrize("fail", [False, True])
def test_overlapping_keys_share_only_the_frozen_body_and_forget_failures(monkeypatch, fail):
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, 100)
    other = replace(p, step_count=p.step_count + 1)
    s.validate(other)
    first = (p, 0.75, 0.0, (), False)
    second = (p, math.nextafter(0.75, 1.0), 0.95, (), True)
    separate = (other, *first[1:])
    expected = [flow.fingerprint(*args) for args in (first, second, separate)]
    assert len(set(expected)) == 3
    calls = []
    started, joined, release = threading.Event(), threading.Event(), threading.Event()
    raw = flow._body

    class Witness(Future):
        def result(self, timeout=None):
            # Signal that the second worker has joined this computation.
            joined.set()
            return super().result(timeout=4)

    def hold(plant):
        if plant is p:
            calls.append(plant)
            if len(calls) > 1:
                joined.set()
            started.set()
            assert release.wait(5)
            if fail:
                raise ValueError("unreadable body")
        return raw(plant)

    monkeypatch.setattr(flow, "_body", hold)
    monkeypatch.setattr(flow, "Future", Witness)
    with ThreadPoolExecutor(max_workers=3) as pool:
        a = pool.submit(flow.fingerprint, *first)
        try:
            assert started.wait(3)
            b = pool.submit(flow.fingerprint, *second)
            assert joined.wait(3) and len(calls) == 1
            # A different revision of the same seed cannot wait for this read.
            c = pool.submit(flow.fingerprint, *separate)
            assert c.result(timeout=3) == expected[2]
        finally:
            release.set()
        if fail:
            for job in (a, b):
                with pytest.raises(ValueError, match="unreadable body"):
                    job.result(timeout=3)
        else:
            assert [a.result(timeout=3), b.result(timeout=3)] == expected[:2]

    fail = False
    assert flow.fingerprint(*first) == expected[0]
    assert len(calls) == 2  # neither success nor failure survives for a later read
    assert not flow._hashing
