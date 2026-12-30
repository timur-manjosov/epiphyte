"""A disposable commissioned life, synthetic clocks and a single offline message."""

import asyncio
import hashlib
import threading
from contextlib import asynccontextmanager, closing
from copy import deepcopy
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

import pytest
from test_clearwater import Time, archives, message
from test_clearwater_flow import channel

import bot
import flow
import ledger
import storage
import structure as s
import vesper
from test_persistence import commission, prime
from vesper import media


class Destination:
    def __init__(self):
        self.channel = ch = channel()
        self.edit = ch.get_partial_message.return_value.edit
        self.edit.side_effect = self.receive
        self.seen = []
        self.remote = NS(id=55, author=NS(id=99), attachments=[])
        ch.fetch_message.return_value = self.remote

    @property
    def names(self):
        return [f.filename for f in self.seen]

    async def receive(self, *, embed, attachments=None):
        # A real response has its own fields, even when keeping the old file.
        self.remote.embeds = [deepcopy(embed)]
        if attachments is None:
            assert len(self.remote.attachments) == 1
            return self.remote
        (file,) = attachments
        assert file.uri == embed.image.url
        file.reset(seek=0)
        self.seen.append(file)
        item = NS(
            filename=file.filename,
            size=len(file.fp.getvalue()),
            content_type="image/gif" if file.filename == "plant.gif" else "image/png",
            description=file.description,
            url=f"https://example.invalid/attachments/fixture/{file.filename}?signature=one",
            proxy_url=f"https://example.invalid/proxy/fixture/{file.filename}",
        )
        self.remote.attachments = [item]
        return self.remote


def reopen(path, dest):
    client = bot.EpiphyteClient()
    client._open_storage(str(path))
    client._online = True
    client._connection.user = NS(id=99)
    client._text_channel = AsyncMock(return_value=dest.channel)
    for guild in client._states:
        client._resume(guild)
    return client


@asynccontextmanager
async def window(
    tmp_path, monkeypatch, steps=0, seed=42, water=1.0, others=(), *, release="1", initial=None, prior=()
):
    clock = Time()
    # Time starts at midnight UTC on New Year's Day. For annual fixtures
    # the next observed hour must be the one that crosses that boundary.
    clock.wall += -3600 if prior else 40 * 86400
    monkeypatch.setattr(bot, "time", clock)
    path = tmp_path / "living.db"
    with closing(storage.Storage(str(path))) as store:
        p = initial
        if p is None:
            p = s.grow(s.germinate(seed), s.genome_from_seed(seed), 1.0, steps)
        for g in range(1, len(others) + 2):
            store.save(storage.GuildState(g, p, water, clock.wall, 99 + g, 54 + g))
            if prior:
                with store._connection:
                    for reading in prior:
                        store._add_year_tick(g, s.calendar_year(clock.wall), reading, 0)
        store.capture_baseline(clock.wall)
    commission(str(path))
    dest = Destination()
    if release is None:
        monkeypatch.delenv("EPIPHYTE_VESPER_GIF", raising=False)
    else:
        monkeypatch.setenv("EPIPHYTE_VESPER_GIF", release)
    client = reopen(path, dest)
    channels = [dest, *others]
    if others:
        client._text_channel = AsyncMock(side_effect=lambda cid: channels[cid - 100].channel)
    try:
        for g, ch in enumerate(channels, 1):
            ch.remote.id = 54 + g
            await client.refresh_channel_message(g)
            assert ch.names == ["plant.png"]
            ch.seen.clear()
            ch.edit.reset_mock()
        clock.add(3600)
        for g in client._states:
            prime(client, g, clock.wall)
        yield client, clock, dest, path
    finally:
        await client.close()


def record(client):
    db = client._storage._connection
    return {
        name: list(map(tuple, db.execute(f"SELECT * FROM {name}")))
        for name in ledger.PROTECTED
        if name != "delivery"
    }


async def drained(client):
    await asyncio.wait_for(client._outbox.join(), 10)
    assert not client._outbox.active and not client._outbox.tasks and not client._outbox.queue
    assert not client._dirty


@pytest.mark.parametrize(
    ("steps", "kind", "input_due"), [(0, "first_growth", False), (335, "flowering", True)]
)
def test_commit_one_edit_and_an_independent_current_still(tmp_path, monkeypatch, steps, kind, input_due):
    async def run():
        async with window(tmp_path, monkeypatch, steps) as (client, clock, dest, path):
            assert not client._openings and not client._return_timer
            old = client._receipts[1]
            on_loop = threading.get_ident()
            actual = bot._animate
            captured = []

            def observe(reading, edge, check):
                assert edge == kind
                assert check == client._openings[1].guard.checkpoint
                assert threading.get_ident() != on_loop
                assert not any(
                    lock.locked()
                    for lock in (
                        client._timelines[1],
                        client._message_lock(1),
                        client._guild_db_lock(1),
                        client._lane(1),
                    )
                )
                assert client._openings[1].moment.stage is vesper.Stage.RENDERING
                captured.append(reading)
                return actual(reading, edge, check)

            async def submit(**kwargs):
                assert client._openings[1].moment.stage is vesper.Stage.PUBLISHING
                assert not client._message_lock(1).locked() and not client._guild_db_lock(1).locked()
                assert client._receipts[1] == ledger.Receipt("editing")
                delivered = await dest.receive(**kwargs)
                clock.add(4.0)
                return delivered

            monkeypatch.setattr(bot, "_animate", observe)
            dest.edit.side_effect = submit
            if input_due:
                await client.on_message(message())
            else:
                await client.advance_life(1, clock.wall)
            m = client._openings[1].moment
            assert m.stage is vesper.Stage.CANDIDATE and m.previous is old
            assert m.start == clock.mono and m.deadline == clock.mono + 90
            assert m.event == vesper.Event(1, 1, 42, steps + 1, kind)
            target = client.state(1)
            assert target == client._storage.load_all()[1]
            assert target.structure.step_count == steps + 1 and target.clock.ticks == 1
            assert target.moisture == 1.0 if input_due else target.moisture < 1.0
            before, durable = record(client), archives(path)
            drawing = client._drawing(target, clock.wall)
            await drained(client)
            assert captured == [drawing] and dest.names == ["plant.gif"]
            assert m.displayed(clock.mono) and m.deadline == clock.mono + 20
            assert client._return_timer is not None and not client._return_timer.cancelled()
            assert not client._cache.animating and not client._cache.pending
            assert client._cache.misses == 1 and len(client._cache.entries) == 1
            gif = client._receipts[1]
            assert gif.image == media.fingerprint(flow.fingerprint(*drawing), kind)
            assert gif.content == hashlib.sha256(dest.seen[0].fp.getvalue()).digest()
            assert gif.confirmed == clock.wall and gif.alt == flow.digest(dest.seen[0].description)
            dest.edit.side_effect = dest.receive
            clock.add(19.99)
            client._expire_openings()
            client._request(1)
            await client.refresh_channel_message(1)
            await drained(client)
            assert dest.names == ["plant.gif"] and client._receipts[1] is gif
            clock.add(0.01)
            client._expire_openings()
            await drained(client)
            assert dest.names == ["plant.gif", "plant.png"]
            assert not client._openings and client._return_timer is None
            assert m.stage is vesper.Stage.DISCARDED
            latest = client._drawing(client.state(1), clock.wall)
            assert latest.water < drawing.water
            restored = client._receipts[1]
            assert restored.image == flow.fingerprint(*latest) != flow.fingerprint(*drawing)
            assert restored.content == hashlib.sha256(flow.paint(*latest)).digest() != gif.content
            assert restored.alt == flow.digest(dest.seen[1].description) != gif.alt
            assert restored.panel != gif.panel
            assert client._cache.misses == 2 and len(client._cache.entries) == 2
            assert not dest.channel.send.await_count
            client._expire_openings()
            await client.advance_life(1, clock.wall)
            await client.refresh_channel_message(1)
            await drained(client)
            assert dest.names == ["plant.gif", "plant.png"] and captured == [drawing]
            assert durable == archives(path)
            assert client._storage.load_all()[1].structure == target.structure
            after = record(client)
            for name in before.keys() - {"observation", "coverage"}:
                assert before[name] == after[name]

    asyncio.run(run())
