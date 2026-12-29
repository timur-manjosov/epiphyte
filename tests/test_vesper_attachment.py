"""The wire contract, with a real local encoder and no Discord connection."""

import asyncio
import hashlib
import io
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from PIL import Image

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
