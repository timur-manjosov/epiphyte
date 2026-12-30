"""The living message may move once. Viewers and unchanged displays never replay it."""

import asyncio
import time
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock

from test_bot import _make_interaction
from test_clearwater import KEY, Time, archives, message
from test_vesper_delivery import Destination, drained, record, window

import bot
import clearwater
import flow
import storage
from test_persistence import prime


def test_private_png_before_during_and_after_public_motion_including_reanchor(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            monkeypatch.setattr(bot, "client", client)
            animate = Mock(wraps=bot._animate)
            monkeypatch.setattr(bot, "_animate", animate)

            async def visit(n, reanchor=False):
                before = record(client)
                reading = client._drawing(client.state(1), clock.wall)
                key, embed, alt = bot._describe(reading)
                public = client._receipts[1]
                shots = [_make_interaction(user_id=i + 10) for i in range(n)]
                expected = flow.paint(*reading)
                measurements = bot.build_instrument_embed(reading.water, reading.plant, reading.rings)
                await asyncio.gather(*(bot.plant.callback(shot) for shot in shots))
                for shot in shots:
                    shot.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
                    sent = shot.followup.send.await_args.kwargs
                    view, file = sent["view"], sent["file"]
                    assert sent["ephemeral"] and file.filename == "plant.png" and file.description == alt
                    assert file.fp.getvalue() == expected == client._cache.entries[key][1]
                    assert view.embed.to_dict() == embed.to_dict() and view.embed.image.url == file.uri
                    for face in (measurements, embed):
                        button = _make_interaction(user_id=shot.user.id)
                        assert await view.interaction_check(button)
                        await view.toggle.callback(button)
                        update = button.response.edit_message.await_args.kwargs
                        assert (
                            set(update) == {"view", "embed"} and update["embed"].to_dict() == face.to_dict()
                        )
                    view.stop()
                assert record(client) == before
                if not reanchor:
                    assert client._receipts[1] is public

            await visit(1)
            assert not dest.names and not animate.called
            await client.on_message(message())
            await drained(client)
            assert dest.names == ["plant.gif"]
            before = archives(path)
            after_input = client._windows.copy()
            assert after_input
            client._cache = flow.RenderCache()
            await visit(8)
            await visit(1)
            assert client._cache.misses == 1 and client._cache.hits + client._cache.shared == 8
            assert client._cache.hits and dest.names == ["plant.gif"]
            clock.add(20)
            client._expire_openings()
            await drained(client)
            await visit(1)
            assert dest.names == ["plant.gif", "plant.png"]
            monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: True)
            await visit(1, reanchor=True)
            dest.channel.get_partial_message.return_value.delete.assert_awaited_once()
            dest.channel.send.assert_awaited_once()
            assert dest.channel.send.call_args.kwargs["file"].filename == "plant.png"
            assert client._windows == after_input and archives(path) == before and not client._openings
            animate.assert_called_once()

    asyncio.run(run())


def test_private_reanchor_can_end_the_display_but_never_begin_a_second_one(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert dest.names == ["plant.gif"]
            before = record(client)
            monkeypatch.setattr(bot, "client", client)
            forbidden = Mock(side_effect=AssertionError)
            monkeypatch.setattr(bot, "_animate", forbidden)
            monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: True)
            interaction = _make_interaction()
            await bot.plant.callback(interaction)
            reply = interaction.followup.send.await_args.kwargs
            reply["view"].stop()
            assert not client._openings and dest.names == ["plant.gif"]
            dest.channel.send.assert_awaited_once()
            assert (
                reply["file"].filename == dest.channel.send.call_args.kwargs["file"].filename == "plant.png"
            )
            assert before == record(client)
            forbidden.assert_not_called()

    asyncio.run(run())


def test_sixteen_routes_avoid_48_paints_and_uploads_even_after_motion_and_restart(tmp_path, monkeypatch):
    monkeypatch.setenv("EPIPHYTE_VESPER_GIF", "1")
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    from jadeweave_delivery import population

    plants = population()
    clock = Time()
    clock.wall += 40 * 86400
    monotone = Time()
    monkeypatch.setattr(bot, "time", clock)
    monkeypatch.setattr(flow, "time", NS(monotonic=monotone.monotonic, sleep=time.sleep))
    path = tmp_path / "population.db"
    destinations = {g: Destination() for g in range(1, 17)}
    with closing(storage.Storage(str(path))) as store:
        for i, (p, m) in enumerate(plants, 1):
            store.save(storage.GuildState(i, p, m, clock.wall, 1000 + i, 55))
    assert clearwater.upgrade(path, tmp_path / "original", KEY) == (16, 0)

    def start():
        client = bot.EpiphyteClient()
        client._open_storage(str(path))
        client._connection.user = NS(id=99)
        client._text_channel = AsyncMock(side_effect=lambda cid: destinations[cid - 1000].channel)
        client._online = True
        # Every public destination is observable. Only the third guild
        # will be advanced to the opening in this fixture.
        for guild in destinations:
            client._resume(guild)
        return client

    async def rounds(client, n, reconcile=False):
        for turn in range(n):
            for guild in destinations:
                client._request(guild, reconcile=reconcile and not turn)
            await drained(client)
            assert not client._retries

    async def stable(client, reconcile=False):
        before = record(client)
        receipts = client._receipts.copy()
        counts = [d.edit.await_count for d in destinations.values()]
        cache = client._cache
        lookups = cache.misses, cache.shared, cache.hits
        forbid = Mock(side_effect=AssertionError("redundant render"))
        with monkeypatch.context() as m:
            m.setattr(flow, "paint", forbid)
            m.setattr(bot, "_animate", forbid)
            await rounds(client, 3, reconcile=reconcile)
        forbid.assert_not_called()
        assert record(client) == before
        for g, prior in receipts.items():
            assert client._receipts[g] == replace(prior, confirmed=client._receipts[g].confirmed)
        assert [d.edit.await_count for d in destinations.values()] == counts
        assert not any(d.channel.send.called for d in destinations.values())
        assert lookups == (cache.misses, cache.shared, cache.hits)

    async def run():
        client = start()
        try:
            await rounds(client, 1)
            assert client._cache.misses == 16 and all(d.names == ["plant.png"] for d in destinations.values())
            await stable(client)
            # A real panel receipt from 93d6254. The unchanged alt and PNG
            # are sufficient even with no local image bytes available.
            d = destinations[3]
            original = client._receipts[3]
            prior = replace(
                original,
                panel=bytes.fromhex("daa9e7084022ac789ac4538e3620157de4296a6c2548a8ccdc06249c7712358c"),
            )
            assert original.alt.hex() == "186fac7959d68278921f3d6b49db151c1030248ebc2322e996e4f16b4c035c48"
            assert original.panel != prior.panel
            await client._route(client.state(3), prior)
            client._cache = flow.RenderCache()
            await client.refresh_channel_message(3)
            assert set(d.edit.await_args.kwargs) == {"embed"} and not client._cache.misses
            assert client._receipts[3] == original
            for _ in range(2):
                clock.add(3600)
                prime(client, 3, clock.wall)
                await client.advance_life(3, clock.wall)
                await drained(client)
            assert d.names == ["plant.png", "plant.png", "plant.gif"]
            clock.add(20)
            await client.advance_life(3, clock.wall)
            client._expire_openings()
            await drained(client)
            assert d.names == ["plant.png", "plant.png", "plant.gif", "plant.png"]
            assert not client._openings
            await stable(client)
            cache = client._cache
            keys = set(cache.entries)
            assert client._receipts[3].image in keys
            monotone.add(flow.TTL + 1)
            assert all(monotone.mono - stamp > flow.TTL for stamp, _ in cache.entries.values())
            await stable(client)
            for i in range(flow.MAX_CACHE):
                await cache.get(flow.digest(("evict", i)), lambda: b"another")
            assert len(cache.entries) == 32 and not keys.intersection(cache.entries)
            await stable(client)
            client._cache = flow.RenderCache()
            await stable(client)
            await client.close()
            client = start()
            await stable(client, reconcile=True)
            assert not client._cache.entries
            for dest in destinations.values():
                dest.channel.fetch_message.assert_awaited_once()
        finally:
            await client.close()

    asyncio.run(run())
    assert clearwater.verify(path, KEY) == (16, 0)
