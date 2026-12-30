"""Exercise the real compositor and delivery receipts with offline transports."""

import asyncio
import hashlib
import json
import threading
from contextlib import closing
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock

import discord
import pytest
from test_bot import _make_interaction
from test_clearwater import KEY, Time, archives, client_at
from test_clearwater_flow import channel

import bot
import clearwater
import flow
import history
import ledger
import presentation
import render
import storage
import structure as s
from test_persistence import _stored_bodies


def grown():
    return s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, 100)


def test_current_and_archived_portraits_through_an_upgrade_and_restart(tmp_path, monkeypatch):
    plant = grown()
    g = s.genome_from_seed(plant.seed)
    path = tmp_path / "synthetic.db"
    copy = tmp_path / "before.db"
    clock = Time()
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, plant, 0.75, clock.wall, 100, 55))
    original = _stored_bodies(str(path))
    assert clearwater.upgrade(path, copy, KEY) == (1, 0)
    assert original == _stored_bodies(str(copy)) == _stored_bodies(str(path))
    saved = archives(path)
    [(guild, generation, kind, version, raw, params, png, digest)] = saved[0]
    assert kind == "baseline" and version == 1
    assert raw == original[1]
    inputs = json.loads(params)
    assert inputs["renderer"] == "nord/85070cc" and inputs["wind"] is False
    assert (
        png == render.render_legacy(plant, inputs["moisture"], g, inputs["voice_activity"], False).getvalue()
    )
    assert history._digest(guild, generation, kind, raw, params, png) == digest
    assert clearwater.upgrade(path, copy, KEY) == (1, 0)
    assert archives(path) == saved

    commands = {c.name for c in bot.client.tree.get_commands()}
    assert commands == {"plant", "epiphyte-channel", "help"}
    assert bot.client.intents.value == discord.Intents.default().value
    ch = channel()
    edit = ch.get_partial_message.return_value.edit
    author = SimpleNamespace(id=99)
    water = 0.75
    alt = presentation.alt_text(plant, water)
    ch.fetch_message.return_value = SimpleNamespace(
        id=55,
        embeds=[bot.build_plant_embed(water, plant)],
        author=author,
        attachments=[SimpleNamespace(filename=bot.PLANT_IMAGE_FILENAME, description=alt)],
    )
    old_png = render.render_legacy(plant, water, g).getvalue()
    old_image = flow.digest(
        (flow.VERSION, "nord/1", flow._body(plant).hex(), water, s.root_spread(0.0), False)
    )
    expected = render.render(plant, water, g).getvalue()
    assert old_png != expected

    def start():
        client = client_at(path, clock, monkeypatch)
        del client.refresh_channel_message
        client._text_channel = AsyncMock(return_value=ch)
        client._connection.user = author
        monkeypatch.setattr(bot, "client", client)
        return client

    async def run():
        client = start()
        # Even with an otherwise matching description and current panel,
        # an old domain must not suppress the first Jadeweave upload.
        panel = flow.digest(
            ("panel/v1", bot.build_plant_embed(water, plant).to_dict(), bot.PLANT_IMAGE_FILENAME)
        )
        old = ledger.Receipt(
            "sent", old_image, hashlib.sha256(old_png).digest(), panel, flow.digest(alt), clock.wall
        )
        await client._route(client.state(1), old)
        await client._close_storage()
        client = start()
        assert client._receipts[1] == old
        previous = client.state(1)
        await client.refresh_channel_message(1)
        edit.assert_awaited_once()
        (file,) = edit.await_args.kwargs["attachments"]
        assert file.description == alt and file.fp.getvalue() == expected
        receipt = client._receipts[1]
        assert receipt.content == hashlib.sha256(expected).digest()
        assert receipt.image == flow.fingerprint(plant, water, 0.0, (), False)
        assert not ch.send.await_count
        await client.refresh_channel_message(1)
        assert edit.await_count == 1 and client._cache.misses == 1
        assert client.state(1) == previous

        interaction = _make_interaction()
        original_render = client._render_bytes

        async def checked(*args, **kwargs):
            interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
            return await original_render(*args, **kwargs)

        client._render_bytes = checked
        await bot.plant.callback(interaction)
        reply = interaction.followup.send.await_args.kwargs
        assert reply["ephemeral"] and reply["file"].fp.getvalue() == expected
        assert reply["file"].description == alt
        assert reply["embed"].to_dict() == edit.await_args.kwargs["embed"].to_dict()
        view = reply["view"]
        flip = _make_interaction()
        await view.toggle.callback(flip)
        assert view.embed.to_dict() == bot.build_instrument_embed(water, plant).to_dict()
        assert set(flip.response.edit_message.await_args.kwargs) == {"embed", "view"}
        assert client._cache.hits == 1 and client._cache.misses == 1
        assert client.state(1) == previous
        view.stop()
        await client._close_storage()
        client = start()
        assert client._receipts[1] == receipt
        await client.refresh_channel_message(1)
        assert edit.await_count == 1 and client._cache.misses == 0
        # A text-only change leaves the verified attachment in place.
        await client._route(client.state(1), replace(receipt, panel=flow.digest("previous text")))
        await client.refresh_channel_message(1)
        assert edit.await_count == 2 and set(edit.await_args.kwargs) == {"embed"}
        assert client._cache.misses == 0 and client.state(1) == previous
        await client._close_storage()

    asyncio.run(run())
    assert original == _stored_bodies(str(path))
    assert archives(path) == saved and clearwater.verify(path, KEY) == (1, 0)


def test_worker_offloads_survive_cancellation_and_retry_the_identical_job(monkeypatch):
    client = bot.EpiphyteClient()
    plant = grown()
    owner = threading.get_ident()
    enter, go = threading.Event(), threading.Event()
    work = flow.paint
    identity = flow.fingerprint
    expected = work(plant, 0.7, 0.0, (), False)
    fingerprints = []

    def observe(*args):
        assert threading.get_ident() != owner
        fingerprints.append(identity(*args))
        return fingerprints[-1]

    def hold(*args):
        assert threading.get_ident() != owner
        enter.set()
        assert go.wait(4)
        return work(*args)

    def error(*args):
        raise RuntimeError("synthetic renderer failure")

    async def run():
        monkeypatch.setattr(flow, "fingerprint", observe)
        monkeypatch.setattr(flow, "paint", error)
        with pytest.raises(RuntimeError, match="synthetic renderer"):
            await client._render_bytes(plant, 0.7)
        assert not client._cache.entries
        monkeypatch.setattr(flow, "paint", hold)
        a = asyncio.create_task(client._render_bytes(plant, 0.7))
        assert await asyncio.to_thread(enter.wait, 3)
        b = asyncio.create_task(client._render_bytes(plant, 0.7))
        async with asyncio.timeout(3):
            while not client._cache.shared:
                await asyncio.sleep(0)
        a.cancel()
        with pytest.raises(asyncio.CancelledError):
            await a
        go.set()
        assert await b == expected
        assert await client._render_bytes(plant, 0.7) == expected
        assert len(fingerprints) == 4 and len(set(fingerprints)) == 1
        assert len(client._cache.entries) == 1
        assert client._cache.size == len(expected)
        assert client._cache.misses == 2
        client._cache.stop()
        assert client._cache.closed and not client._cache.entries and not client._cache.pending

    asyncio.run(run())
