"""UTC at the presentation boundary, one immutable reading on both surfaces."""

import asyncio
import datetime
import hashlib
import math
import threading
from contextlib import closing
from dataclasses import astuple, replace
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from test_bot import _make_interaction
from test_clearwater import KEY, Time, archives, client_at
from test_clearwater_flow import channel

import aureole
import bot
import clearwater
import flow
import ledger
import observation
import presentation
import render
import storage
import structure as s
from aureole import portrait
from test_persistence import _stored_bodies

RINGS = (s.Ring(2025, 0.64, True),)
P = s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, 100)


def utc(year, month, day=1):
    return datetime.datetime(year, month, day, tzinfo=datetime.UTC).timestamp()


def test_explicit_civil_quarter_floors_fractional_seconds_instead_of_rounding_into_next_month():
    assert bot._quarter(0) == 0
    assert bot._quarter(utc(2024, 2, 29) + 86399.95) == 0
    assert bot._quarter(math.nextafter(observation.MAX_DATE, 0)) == 3
    for year in (1971, 2000, 2024, 2025, 2038, 2100, 9999):
        for month in range(1, 13):
            first = utc(year, month)
            assert bot._quarter(math.nextafter(first, 0)) == ((month - 2) % 12) // 3
            assert bot._quarter(first) == (month - 1) // 3
            assert bot._quarter(first + 19 * 86400 + 0.72) == (month - 1) // 3
    for bad in (-1, observation.MAX_DATE, 10**1024, True, None, float("inf"), float("nan")):
        with pytest.raises(ValueError):
            bot._quarter(bad)


def test_projection_keys_are_complete_and_neither_archive_inherits_the_calendar(monkeypatch):
    assert render.projection(P) == aureole.VERSION == "aureole/2"
    assert flow.VERSION[0] == "clearwater/1"
    dormant = s.germinate(P.seed)
    args = P, 0.77, 0.82, (), True
    body = flow._body(P).hex()
    grown = flow.GROWN_RUNTIME, body, 0.77, s.root_spread(0.82), True
    old = flow.digest((flow.VERSION, "lumenflow/1", *grown))
    keys = [flow.fingerprint(*args, q) for q in range(4)]
    assert len(set(keys)) == 4 and old not in keys
    assert keys == [flow.digest((flow.VERSION, "aureole/2", *grown, q)) for q in range(4)]
    assert set(keys).isdisjoint(flow.digest((flow.VERSION, "aureole/1", *grown, q)) for q in range(4))
    assert keys[0] == flow.fingerprint(*args)
    assert len({flow.paint(*args, q) for q in range(4)}) == 4
    for invalid in (-1, 4, 0.0, False, "1", float("inf"), None):
        for operation in (flow.fingerprint, flow.paint):
            with pytest.raises(ValueError):
                operation(*args, invalid)
    seed = flow.digest((flow.VERSION, "firstlight/2", P.seed, 0.77))
    rings = flow.digest((flow.VERSION, "rings/2", flow.RINGS_RUNTIME, P.seed, [astuple(r) for r in RINGS]))
    assert rings != flow.digest((flow.VERSION, "rings/1", P.seed, [astuple(r) for r in RINGS]))

    def forbid(*args):
        raise AssertionError("Misdirected grown painter")

    monkeypatch.setattr(portrait, "portrait", forbid)
    for q in range(4):
        assert flow.fingerprint(dormant, 0.77, 0.98, (), True, q) == seed
        for p in (P, dormant):
            assert flow.fingerprint(p, 0.77, 0.98, RINGS, True, q) == rings
    assert flow.paint(dormant, 0.77, 1, (), True, 3) == flow.paint(dormant, 0.77, 0, (), False)
    assert flow.paint(dormant, 0.77, 1, RINGS, True, 2) == flow.paint(P, 0.51, 0, RINGS, False, 0)
    with pytest.raises(AssertionError, match="Misdirected"):
        flow.paint(*args, 0)


def test_only_grown_alt_text_describes_the_frame_and_water():
    text = presentation.alt_text(P, 0.77)
    assert "gold" in text and "water" in text and "reflect" in text
    assert not any(word in text.lower() for word in ("voice", "user", "season", "root", "wind"))
    assert "closed jade seed" in presentation.alt_text(s.germinate(42), 0.77)
    assert "water" not in presentation.alt_text(P, 0.77, RINGS)
    dead = s.grow(P, s.genome_from_seed(P.seed), 0, 550)
    silent = presentation.alt_text(dead, 1)
    assert "dead wood" in silent and "water" in silent
    assert "glow" not in silent and "leaves" not in silent


@pytest.mark.parametrize("private", [False, True])
def test_one_snapshot_across_the_quarter_boundary_even_when_key_worker_starts_late(
    private, tmp_path, monkeypatch
):
    """The UTC clock advances after the snapshot and before fingerprinting."""
    clock = Time()
    clock.wall = utc(2028, 7) - 0.5
    path = tmp_path / "test.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, P, 0.75, clock.wall, 100, 55))
    assert clearwater.upgrade(path, tmp_path / "original.db", KEY) == (1, 0)
    prior = _stored_bodies(str(path)), archives(path)
    client = client_at(path, clock, monkeypatch)
    del client.refresh_channel_message
    monkeypatch.setattr(bot, "client", client)
    monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: False)
    ch = channel()
    client._text_channel = AsyncMock(return_value=ch)
    client._connection.user = SimpleNamespace(id=99)
    edit = ch.get_partial_message.return_value.edit
    interaction = _make_interaction()
    state = client.state(1)
    original_receipt = client._receipts.get(1)
    calls = []
    real_quarter = bot._quarter
    paint, fingerprint = flow.paint, flow.fingerprint
    expected_args = state.structure, 0.75, 0.0, (), False, 1
    key = fingerprint(*expected_args)
    png = paint(*expected_args)
    main = threading.get_ident()

    def quarter(now):
        if private:
            interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
        assert threading.get_ident() == main
        q = real_quarter(now)
        calls.append(("snapshot", q))
        return q

    def inspect(fn):
        def worker(*args):
            assert threading.get_ident() != main
            if fn is fingerprint:
                clock.add(1)
            assert real_quarter(clock.wall) == 2
            assert args == expected_args
            calls.append((fn.__name__, args[-1]))
            return fn(*args)

        return worker

    monkeypatch.setattr(bot, "_quarter", quarter)
    monkeypatch.setattr(flow, "fingerprint", inspect(fingerprint))
    monkeypatch.setattr(flow, "paint", inspect(paint))

    async def exercise():
        try:
            if private:
                await bot.plant.callback(interaction)
                reply = interaction.followup.send.await_args.kwargs
                reply["view"].stop()
                assert reply["ephemeral"] and client._receipts.get(1) == original_receipt
                file = reply["file"]
                edit.assert_not_awaited()
            else:
                await client.refresh_channel_message(1)
                edit.assert_awaited_once()
                (file,) = edit.await_args.kwargs["attachments"]
                assert client._receipts[1].image == key
                assert client._receipts[1].content == hashlib.sha256(png).digest()
            assert file.fp.getvalue() == png and file.description == presentation.alt_text(P, 0.75)
            assert client.state(1) == state
            ch.send.assert_not_awaited()
            assert list(client._cache.entries) == [key]
        finally:
            await client._close_storage()

    asyncio.run(exercise())
    assert calls == [("snapshot", 1), ("fingerprint", 1), ("paint", 1)]
    assert (_stored_bodies(str(path)), archives(path)) == prior
    assert clearwater.verify(path, KEY) == (1, 0)


def endpoint(client, plant, water):
    """The same verified single attachment survives a process restart."""
    ch = channel()
    author = SimpleNamespace(id=99)
    description = presentation.alt_text(plant, water)
    ch.fetch_message.return_value = SimpleNamespace(
        id=55,
        embeds=[bot.build_plant_embed(water, plant)],
        author=author,
        attachments=[
            SimpleNamespace(
                filename=bot.PLANT_IMAGE_FILENAME, description=description, content_type="image/png"
            )
        ],
    )
    client._connection.user = author
    return ch


def test_lumenflow_receipt_then_restart_quarter_and_a_long_gap_draw_no_intermediate_seasons(
    tmp_path, monkeypatch
):
    """Keep the attachment description and panel equal to isolate image identity."""
    clock = Time()
    clock.wall = utc(2027, 3, 28)
    path = tmp_path / "years.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, P, 0.75, clock.wall, 100, 55))
    assert clearwater.upgrade(path, tmp_path / "original.db", KEY) == (1, 0)
    prior = _stored_bodies(str(path)), archives(path)
    panel = flow.digest(("panel/v1", bot.build_plant_embed(0.75, P).to_dict(), bot.PLANT_IMAGE_FILENAME))
    domain = flow.digest(
        (flow.VERSION, "lumenflow/1", flow.GROWN_RUNTIME, flow._body(P).hex(), 0.75, 0.0, False)
    )
    # Measured directly in the separate 67d4e7e interpreter.
    content = bytes.fromhex("15a8af33dd592495d53084796167c72496f7a573289c359cb6a6feb6a4dd29ae")
    old = ledger.Receipt(
        "sent", domain, content, panel, flow.digest(presentation.alt_text(P, 0.75)), clock.wall
    )
    called = []
    original = flow.paint

    def track(*args):
        called.append(args[-1])
        return original(*args)

    monkeypatch.setattr(flow, "paint", track)

    def start():
        client = client_at(path, clock, monkeypatch)
        del client.refresh_channel_message
        ch = endpoint(client, P, 0.75)
        client._text_channel = AsyncMock(return_value=ch)
        return client, ch

    async def exercise():
        client, ch = start()
        before = client.state(1)
        await client._route(before, old)
        await client._close_storage()
        for wall, phase, redraw in (
            (utc(2027, 3, 28), 0, True),
            (utc(2027, 3, 30), 0, False),
            (utc(2027, 4), 1, True),
            (utc(2030, 11), 3, True),
            (utc(2032, 12), 3, False),
            (utc(2033, 1), 0, True),
        ):
            clock.add(wall - clock.wall)
            client, ch = start()
            try:
                edit = ch.get_partial_message.return_value.edit
                assert client.state(1) == before and not client._cache.entries
                if not called:
                    assert client._receipts[1] == old
                await client.refresh_channel_message(1)
                confirmed = client._receipts[1]
                assert confirmed.status == "sent"
                assert not client._retries
                assert confirmed.image == flow.fingerprint(P, 0.75, 0.0, (), False, phase)
                if redraw:
                    (attachment,) = edit.await_args.kwargs["attachments"]
                    assert attachment.fp.getvalue() == original(P, 0.75, 0.0, (), False, phase)
                await client.refresh_channel_message(1)
                assert edit.await_count == int(redraw)
                assert client._cache.misses == int(redraw) and not client._cache.hits
                assert client.state(1) == before
                ch.send.assert_not_awaited()
            finally:
                await client._close_storage()
        assert called == [0, 1, 3, 0]

    asyncio.run(exercise())
    assert (_stored_bodies(str(path)), archives(path)) == prior
    assert clearwater.verify(path, KEY) == (1, 0)


def test_confirmed_16_guild_rounds_skip_48_of_48_with_expired_evicted_or_empty_cache(tmp_path, monkeypatch):
    import time
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    from jadeweave_delivery import population

    plants = population()
    assert len(plants) == 16 and sum(s.is_germ(p) for p, _ in plants) == 4
    clock = Time()
    clock.wall = utc(2028, 4, 2)
    path = tmp_path / "routes.db"
    with closing(storage.Storage(str(path))) as store:
        for i, (p, m) in enumerate(plants, 1):
            store.save(storage.GuildState(i, p, m, clock.wall, 1000 + i, 55))
    assert clearwater.upgrade(path, tmp_path / "original.db", KEY) == (16, 0)
    client = client_at(path, clock, monkeypatch)
    del client.refresh_channel_message
    channels = {1000 + i: endpoint(client, p, m) for i, (p, m) in enumerate(plants, 1)}
    client._text_channel = AsyncMock(side_effect=channels.get)
    monkeypatch.setattr(flow, "time", SimpleNamespace(monotonic=clock.monotonic, sleep=time.sleep))
    edits = [ch.get_partial_message.return_value.edit for ch in channels.values()]

    def uploads():
        return sum("attachments" in a.kwargs for edit in edits for a in edit.await_args_list)

    def forbid(*args):
        raise AssertionError("An existing verified image must not be redrawn")

    async def publish():
        for guild in client._states:
            client._request(guild)
        await client._outbox.join()
        assert not client._dirty and not client._retries

    async def unchanged():
        cache = client._cache
        counts = cache.hits, cache.misses, cache.shared
        for _ in range(3):
            await publish()
        assert (cache.hits, cache.misses, cache.shared) == counts
        assert uploads() == 16 and sum(e.await_count for e in edits) == 16
        assert all(not ch.send.await_count for ch in channels.values())

    async def exercise():
        try:
            before = client._states.copy()
            await publish()
            cache = client._cache
            assert cache.misses == uploads() == 16
            assert all(r.status == "sent" for r in client._receipts.values())
            keys = set(cache.entries)
            assert len(keys) == 16
            monkeypatch.setattr(flow, "paint", forbid)
            clock.add(flow.TTL + 1)
            assert all(clock.monotonic() - start > flow.TTL for start, _ in cache.entries.values())
            await unchanged()
            for i in range(flow.MAX_CACHE):
                await cache.get(flow.digest(("eviction", i)), lambda: b"unrelated")
            assert len(cache.entries) == 32 and not keys.intersection(cache.entries)
            await unchanged()
            client._cache = flow.RenderCache()
            await unchanged()
            # A different text receipt can retain the complete attachment.
            r = client._receipts[5]
            await client._route(client.state(5), replace(r, panel=flow.digest("stale panel")))
            await client.refresh_channel_message(5)
            assert set(edits[4].await_args.kwargs) == {"embed"} and uploads() == 16
            assert not client._cache.entries and client._states == before
        finally:
            await client._close_storage()

    asyncio.run(exercise())
    assert clearwater.verify(path, KEY) == (16, 0)


def test_quarter_refresh_only_replaces_exposed_grown_bodies(monkeypatch, tmp_path):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    import aureole_quarter

    report = asyncio.run(aureole_quarter.measure(tmp_path))
    assert report["firstlight"] == [1, 2, 3, 4]
    assert report["rings"] == [16]
    assert report["replaced"] == list(range(5, 16))
    assert report["boundary"]["misses"] == report["boundary"]["uploads"] == 11
    for label in ("same", "after"):
        assert report[label]["skipped"] == 48
        assert report[label]["misses"] == report[label]["uploads"] == report[label]["edits"] == 0


def test_new_root_key_can_retain_the_attachment_and_survive_an_empty_cache(tmp_path, monkeypatch):
    """A small nonzero spread can round away or affect a real pixel."""
    clock = Time()
    clock.wall = utc(2028, 2, 13)
    path = tmp_path / "roots.db"
    # First two rows of the six-spread review. The dense row may have a
    # small visible change, so judge the upload by the actual painted bytes.
    plants = [
        s.grow(s.germinate(seed), s.genome_from_seed(seed), 1, steps, 0.8, 0.5, 0.5, 0.5)
        for seed, steps in ((1, 2), ((1 << 63) - 1, 45))
    ]
    assert [len(p.nodes) for p in plants] == [2, 218]
    with closing(storage.Storage(str(path))) as store:
        for guild, p in enumerate(plants, 1):
            store.save(storage.GuildState(guild, p, 1.0, clock.wall, 100 + guild, 55))
    assert clearwater.upgrade(path, tmp_path / "before.db", KEY) == (2, 0)
    original = _stored_bodies(str(path)), archives(path)
    voice = 0.0

    def start():
        client = client_at(path, clock, monkeypatch)
        del client.refresh_channel_message
        channels = {100 + i: endpoint(client, p, 1.0) for i, p in enumerate(plants, 1)}
        client._text_channel = AsyncMock(side_effect=channels.get)
        client._voice_activity = lambda guild, now: voice
        return client, channels

    async def exercise():
        nonlocal voice
        receipts = {}
        client, channels = start()
        try:
            for v, misses in ((0.0, 2), (0.50, 2), (0.51, 4)):
                voice = v
                for guild, p in enumerate(plants, 1):
                    await client.refresh_channel_message(guild)
                    edit = channels[100 + guild].get_partial_message.return_value.edit
                    current = client._receipts[guild]
                    assert current.image == flow.fingerprint(p, 1.0, v, (), False)
                    assert current.status == "sent"
                    if v == 0:
                        assert edit.await_count == 1
                    else:
                        previous = receipts[guild]
                        assert (previous.image == current.image) == (v == 0.5)
                        changed = current.content != previous.content
                        assert edit.await_count == 1 + int(changed)
                        if guild == 1 or v == 0.5:
                            assert not changed
                    (attachment,) = edit.await_args.kwargs["attachments"]
                    assert attachment.fp.getvalue() == client._cache.entries[current.image][1]
                    assert current.content == hashlib.sha256(attachment.fp.getvalue()).digest()
                    channels[100 + guild].send.assert_not_awaited()
                    receipts[guild] = current
                assert client._cache.misses == misses and not client._cache.hits
        finally:
            await client._close_storage()
        client, channels = start()
        try:
            for guild in receipts:
                ch = channels[100 + guild]
                assert client._receipts[guild] == receipts[guild]
                await client.refresh_channel_message(guild)
                ch.get_partial_message.return_value.edit.assert_not_awaited()
                ch.send.assert_not_awaited()
            assert not client._cache.entries and not client._cache.misses
        finally:
            await client._close_storage()

    asyncio.run(exercise())
    assert (_stored_bodies(str(path)), archives(path)) == original
    assert clearwater.verify(path, KEY) == (2, 0)


def test_private_render_can_finish_after_a_newer_public_and_private_quarter(monkeypatch, tmp_path):
    """Hold only the old painter. The two later readers must share a different picture."""
    clock = Time()
    clock.wall = utc(2028, 4) - 0.5
    path = tmp_path / "overlap.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, P, 0.75, clock.wall, 100, 55))
    assert clearwater.upgrade(path, tmp_path / "original.db", KEY) == (1, 0)
    prior = _stored_bodies(str(path)), archives(path)
    client = client_at(path, clock, monkeypatch)
    client._pause(1)  # isolate the calendar by holding biological observation time fixed
    del client.refresh_channel_message
    monkeypatch.setattr(bot, "client", client)
    monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: False)
    ch = endpoint(client, P, 0.75)
    client._text_channel = AsyncMock(return_value=ch)
    edit = ch.get_partial_message.return_value.edit
    old, new = _make_interaction(), _make_interaction(user_id=43)
    state = client.state(1)
    args = P, 0.75, 0.0, (), False
    paint = flow.paint
    march, april = (paint(*args, q) for q in (0, 1))
    first, second = (flow.fingerprint(*args, q) for q in (0, 1))
    assert march != april and first != second

    def reply(interaction):
        interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
        interaction.followup.send.assert_awaited_once()
        values = interaction.followup.send.await_args.kwargs
        values["view"].stop()
        assert values["ephemeral"]
        return values["file"].fp.getvalue()

    async def exercise():
        entered = asyncio.Event()
        release = threading.Event()
        loop = asyncio.get_running_loop()

        def hold(*values):
            assert values[:-1] == args
            if values[-1] == 0:
                loop.call_soon_threadsafe(entered.set)
                assert release.wait(20)
            return paint(*values)

        monkeypatch.setattr(flow, "paint", hold)
        cache = client._cache
        task = asyncio.create_task(bot.plant.callback(old))
        try:
            try:
                await asyncio.wait_for(entered.wait(), 10)
                old.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
                assert set(cache.pending) == {first}
                clock.add(1)
                # The public refresh needs a live session. Resume only
                # after crossing the boundary, with no observed decay.
                client._resume(1)
                await asyncio.wait_for(
                    asyncio.gather(client.refresh_channel_message(1), bot.plant.callback(new)), 10
                )
                assert not task.done() and set(cache.pending) == {first}
                confirmed = client._receipts[1]
                assert confirmed.image == second and confirmed.content == hashlib.sha256(april).digest()
                edit.assert_awaited_once()
                (file,) = edit.await_args.kwargs["attachments"]
                assert file.fp.getvalue() == reply(new) == april
            finally:
                release.set()
                await task
            assert reply(old) == march and client._receipts[1] == confirmed
            assert client.state(1) == state and not cache.pending
            assert cache.peak == cache.misses == 2 and cache.hits + cache.shared == 1
            assert {key: data for key, (_, data) in cache.entries.items()} == {first: march, second: april}
            ch.send.assert_not_awaited()
        finally:
            await client._close_storage()

    asyncio.run(exercise())
    assert (_stored_bodies(str(path)), archives(path)) == prior
    assert clearwater.verify(path, KEY) == (1, 0)
