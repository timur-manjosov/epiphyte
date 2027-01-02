"""The wire contract, with a real local encoder and no Discord connection."""

import asyncio
import hashlib
import io
import json
from contextlib import asynccontextmanager
from email import policy
from email.parser import BytesParser
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from PIL import Image
from test_vesper_delivery import drained, record, window

import bot
import flow
import presentation
import structure as s
from vesper import media


def drawing(seed=42, steps=1):
    plant = s.grow(s.germinate(seed), s.genome_from_seed(seed), 1.0, steps)
    return bot._Drawing(plant, 1.0, 0.62, (), False, 2)


@pytest.mark.parametrize(
    ("steps", "kind", "organ"), [(1, "first_growth", "shoot"), (336, "flowering", "flower")]
)
def test_one_exact_attachment_across_all_three_edits(steps, kind, organ):
    reading = drawing(steps=steps)
    still, embed, alt = bot._describe(reading)
    png = flow.paint(*reading)
    clip = bot._animate(reading, kind)
    assert clip is not None
    assert clip.description.endswith(alt)
    intro = clip.description.removesuffix(alt).strip()
    assert "light" in intro.lower() and organ in intro and "@" not in clip.description
    assert len(clip.description.encode("utf-16-le")) // 2 < 512 < presentation.ALT_TEXT_LIMIT
    expected = embed.copy().set_image(url="attachment://plant.gif")
    assert clip.embed.to_dict() == expected.to_dict()
    assert not clip.embed.fields and len(clip.embed) < 1000
    receipt = clip.receipt(123456.0)
    receipt.validate()
    assert receipt.confirmed == 123456 and receipt.status == "sent"
    assert receipt.image == media.fingerprint(still, kind) != still
    assert receipt.content == hashlib.sha256(clip.data).digest() != hashlib.sha256(png).digest()
    assert receipt.panel == flow.digest(("panel/v1", expected.to_dict(), "plant.gif"))
    assert receipt.panel != flow.digest(("panel/v1", embed.to_dict(), "plant.png"))
    assert receipt.alt == flow.digest(clip.description) != flow.digest(alt)
    for upload, panel, description, name, mime, data in (
        (bot._plant_file(png, alt), embed, alt, "plant.png", "image/png", png),
        (clip.file(lambda: True), clip.embed, clip.description, "plant.gif", "image/gif", clip.data),
        (bot._plant_file(png, alt), embed, alt, "plant.png", "image/png", png),
    ):
        assert upload.filename == name and upload.uri == panel.image.url
        with discord.http.handle_message_parameters(embed=panel, attachments=[upload]) as params:
            metadata, binary = params.multipart
            assert params.payload is None and metadata["name"] == "payload_json"
            payload = json.loads(metadata["value"])
            assert payload["embeds"] == [panel.to_dict()]
            assert payload["attachments"] == [{"id": 0, "filename": name, "description": description}]
            assert "content" not in payload and "components" not in payload
            assert binary["name"] == "files[0]" and binary["filename"] == name
            assert binary["content_type"] == "application/octet-stream"  # discord.py's binary transport
            assert binary["value"].getvalue() == data
            with Image.open(io.BytesIO(data)) as decoded:
                assert decoded.get_format_mimetype() == mime
        actual = SimpleNamespace(
            attachments=[SimpleNamespace(filename=name, description=description, content_type=mime)]
        )
        assert bot._attached(actual, name, mime, flow.digest(description))
        actual.attachments[0].content_type = "image/jpeg"
        assert not bot._attached(actual, name, mime, flow.digest(description))
        actual.attachments.append(actual.attachments[0])
        assert not bot._attached(actual, name, "image/jpeg", flow.digest(description))


def test_unshown_openings_have_no_clip():
    reading = drawing()
    assert bot._animate(reading._replace(rings=(object(),)), "first_growth") is None
    assert bot._animate(reading, "flowering") is None
    assert bot._animate(drawing(0, 336), "flowering") is None


def test_discord_transport_cannot_retry_a_gif_or_start_it_after_a_rate_limit_wait():
    """Run the pinned library's actual PATCH loop with a synthetic 429 transport."""
    clip = bot._animate(drawing(), "first_growth")

    async def dispatch(valid):
        http = discord.http.HTTPClient(asyncio.get_running_loop())
        http._global_over = asyncio.Event()
        http._global_over.set()
        response = SimpleNamespace(
            status=429,
            headers={"Via": "local", "content-type": "application/json"},
            text=AsyncMock(return_value='{"retry_after": 0}'),
        )
        fake = MagicMock()
        fake.request.return_value.__aenter__.return_value = response
        http._HTTPClient__session = fake
        with (
            discord.http.handle_message_parameters(
                embed=clip.embed, attachments=[clip.file(lambda: valid)]
            ) as params,
            pytest.raises(OSError, match="opening"),
        ):
            await http.edit_message(20, 30, params=params)
        assert fake.request.call_count == int(valid)

    asyncio.run(dispatch(False))
    asyncio.run(dispatch(True))


@pytest.mark.parametrize("stale", [False, True])
@pytest.mark.parametrize("deleted", [False, True])
def test_real_partial_edit_and_multipart_body_through_a_local_response(tmp_path, monkeypatch, stale, deleted):
    """Only the service is synthetic. Parse the actual bytes, then let discord.py parse the reply."""
    sent = []
    latest = {}

    @asynccontextmanager
    async def request(method, url, *, data, **kwargs):
        creating = deleted and len(sent) == 1
        message = 56 if deleted and sent else 55
        if creating:
            assert method == "POST" and url.endswith("/channels/100/messages")
        else:
            assert method == "PATCH" and url.endswith(f"/channels/100/messages/{message}")
        writer = data()
        raw = bytearray(f"Content-Type: {writer.content_type}\r\n\r\n".encode())
        await writer.write(SimpleNamespace(write=AsyncMock(side_effect=raw.extend)))
        parts = BytesParser(policy=policy.default).parsebytes(bytes(raw))
        meta, part = parts.iter_parts()
        assert meta.get_param("name", header="content-disposition") == "payload_json"
        assert part.get_param("name", header="content-disposition") == "files[0]"
        assert part.get_content_type() == "application/octet-stream"
        payload = json.loads(meta.get_payload(decode=True))
        if creating:
            assert payload["content"] is None and payload["components"] == []
            assert payload["allowed_mentions"] == discord.AllowedMentions.none().to_dict()
            assert payload["enforce_nonce"] and payload["nonce"].isdigit()
        else:
            assert "content" not in payload and "components" not in payload
        (item,) = payload["attachments"]
        assert item["id"] == 0 and item["description"]
        (panel,) = payload["embeds"]
        name = part.get_filename()
        assert item["filename"] == name and panel["image"]["url"] == f"attachment://{name}"
        binary = part.get_payload(decode=True)
        with Image.open(io.BytesIO(binary)) as image:
            mime = image.get_format_mimetype()
            width, height = image.size
        assert mime == {"plant.gif": "image/gif", "plant.png": "image/png"}[name]
        sent.append((name, hashlib.sha256(binary).digest()))
        assert bool(panel.get("fields")) == (name == "plant.png")
        link = f"https://example.invalid/attachments/100/{len(sent)}/{name}"
        item.update(
            id=str(len(sent)),
            size=len(binary),
            url=link + "?original",
            proxy_url=link.replace("/attachments/", "/proxy/"),
            content_type=mime,
        )
        if stale and len(sent) == 2:
            link = link.replace("/100/2/", "/100/999/")
        panel["image"] = dict(url=link + "?renewed", width=width, height=height)
        payload.update(
            id=str(message),
            type=0,
            content="",
            author=dict(id="99", username="test", discriminator="0", avatar=None, bot=True),
        )
        latest.update(payload)
        yield SimpleNamespace(
            status=200,
            headers={"content-type": "application/json"},
            text=AsyncMock(return_value=json.dumps(payload)),
        )

    async def run():
        async with window(tmp_path, monkeypatch, steps=335) as (client, clock, dest, _):
            http = discord.http.HTTPClient(asyncio.get_running_loop())
            http._global_over = asyncio.Event()
            http._global_over.set()
            http._HTTPClient__session = SimpleNamespace(request=request)
            monkeypatch.setattr(client._connection, "http", http)
            channel = client.get_partial_messageable(100)
            dest.channel.get_partial_message.side_effect = channel.get_partial_message
            dest.channel.send.side_effect = channel.send
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert len(sent) == 1 and sent[0] == ("plant.gif", client._receipts[1].content)
            life = record(client)
            monkeypatch.setattr(client, "_cross_section", lambda *_: (s.Ring(2025, 0.6, True),))
            if deleted:
                await client.on_raw_message_delete(SimpleNamespace(guild_id=1, channel_id=100, message_id=55))
                await drained(client)
            else:
                await client.refresh_channel_message(1)
            assert client.state(1).message_id == (56 if deleted else 55)
            if stale:
                assert client._storage.receipts()[1].status == "editing"
                # The recovery GET must return the actual stale post, including
                # the new ID after deletion, not the pre-deletion GIF fixture.
                dest.channel.fetch_message.return_value = discord.Message(
                    state=client._connection, channel=channel, data=latest
                )
                clock.add(900)
                client._retry_due()
                await drained(client)
                dest.channel.fetch_message.assert_awaited_once_with(56 if deleted else 55)
            assert [name for name, _ in sent] == ["plant.gif", "plant.png"] + ["plant.png"] * stale
            assert client._storage.receipts()[1].content == sent[-1][1]
            assert not client._openings and not client._retries
            assert dest.channel.send.await_count == int(deleted)
            if deleted:
                # Only the address may differ in the durable plant row.
                db = client._storage._connection
                index = [r["name"] for r in db.execute("PRAGMA table_info(plant_state)")].index("message_id")
                (row,) = life["plant_state"]
                assert row[index] == 55
                life["plant_state"] = [(*row[:index], 56, *row[index + 1 :])]
            assert record(client) == life

    asyncio.run(run())
