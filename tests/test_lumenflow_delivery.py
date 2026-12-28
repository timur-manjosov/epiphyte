"""Replay old image receipts through a real Clearwater store and an offline transport."""

import asyncio
import hashlib
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from test_clearwater import KEY, Time, archives, client_at
from test_clearwater_flow import channel

import bot
import clearwater
import firstlight
import flow
import ledger
import presentation
import storage
import structure as s
from test_persistence import _stored_bodies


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
