"""Replay a real delivery upgrade without a CDN or any user traffic.

A trusted old interpreter creates its receipts, then exits. Only the
synthetic database and mock endpoint metadata cross into the new process.
The two processes never import each other's renderer.
"""

from __future__ import annotations

import hashlib
from collections import Counter
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import discord

import baseline
import bot
import clearwater
import flow
import render
import storage
import structure as s
from lab import offline
from lab.control import Report
from lab.transport import Attachment, Clock, Message, Messages, publish

Population = Sequence[tuple[s.Structure, float]]


def prepare(root: Path, plants: Population, clock: Clock, *, annual: int = 0) -> tuple[Path, Path]:
    """Commission a delivery fixture. The annual suffix uses complete observed constant drivers."""
    if not 0 <= annual <= len(plants) <= 256 or not plants:
        raise ValueError("Invalid fixture population")
    path = root / "population.db"
    key = offline.key_file(root)
    with closing(storage.Storage(str(path))) as store:
        for i, (plant, water) in enumerate(plants, 1):
            if i > len(plants) - annual:
                # Stage the synthetic readings before inserting this specimen.
                # The actual SQLite fold rounds each step. No existing body
                # needs to be decoded once per historical input in this fixture.
                prior = plant.step_count - 1
                if not s.RING_MIN_TICKS <= prior < 365 * 24 or s.dead_node_count(plant):
                    raise ValueError("Use a continuous, unscarred fixture spanning New Year")
                year = s.calendar_year(clock.wall)
                with store._connection:
                    for _ in range(prior):
                        store._add_year_tick(i, year - 1, water, 0)
                    store._add_year_tick(i, year, water, 0)
            store.save(storage.GuildState(i, plant, water, clock.wall, 1000 + i, None))
    with patch.object(baseline, "time", clock):
        if clearwater.upgrade(path, root / "before", key.read_bytes()) != (len(plants), 0):
            raise ValueError("Incomplete fixture")
    return path, key


def record_remote(client: bot.EpiphyteClient, book: Messages) -> list[Report]:
    """Keep only mock metadata in recipe order, including a digest in place of each file."""
    book.confirm(client)
    reports = []
    for _, state in sorted(client._states.items()):
        assert state.channel_id
        message = book.at(state.channel_id)
        item = message.attachment
        reports.append(
            dict(
                filename=item.filename,
                description=item.description,
                content_type=item.content_type,
                size=item.size,
                content=item.content.hex(),
                embed=message.panel.to_dict(),
            )
        )
    return reports


def restore_remote(client: bot.EpiphyteClient, reports: list[Report]) -> Messages:
    """Recreate the same endpoints from the synthetic responses before the restart."""
    book = Messages()
    for (_, state), row in zip(sorted(client._states.items()), reports, strict=True):
        if not state.channel_id or not state.message_id or type(row["size"]) is not int or row["size"] < 1:
            raise ValueError("Missing or invalid fixture metadata")
        item = Attachment(
            row["filename"],
            row["description"],
            row["content_type"],
            row["size"],
            bytes.fromhex(row["content"]),
        )
        book.current[state.channel_id] = Message(
            state.message_id, item, discord.Embed.from_dict(row["embed"])
        )
    book.confirm(client)
    return book


@dataclass(frozen=True)
class View:
    """No personal identifiers or text. One row per synthetic specimen in recipe order."""

    body: str
    drivers: str
    projection: str
    image: str
    content: str
    alt: str
    panel: str
    size: int


def views(client: bot.EpiphyteClient, book: Messages, clock: Clock) -> list[View]:
    """Verify every endpoint and receipt against this version's current reading, off the timer."""
    book.confirm(client)
    rows = []
    for guild, state in sorted(client._states.items()):
        assert state.channel_id
        result = client._receipts[guild]
        item = book.at(state.channel_id).attachment
        drawing = client._drawing(state, clock.wall)
        key, panel, description = bot._describe(drawing)
        if (
            result.image != key
            or result.panel != bot._panel(panel, bot.PLANT_IMAGE_FILENAME)
            or result.alt != flow.digest(description)
        ):
            raise ValueError("Not the current reading")
        assert result.alt and result.panel
        rows.append(
            View(
                flow._body(drawing.plant).hex(),
                flow.digest(
                    (
                        drawing.water,
                        drawing.voice,
                        [vars(r) for r in drawing.rings],
                        drawing.wind,
                        drawing.phase,
                    )
                ).hex(),
                render.projection(drawing.plant, drawing.rings),
                key.hex(),
                item.content.hex(),
                result.alt.hex(),
                result.panel.hex(),
                item.size,
            )
        )
    return rows


def account(before: list[View], after: list[View], calls: Counter[str], renders: int) -> list[str]:
    """Account for each transition from a valid old receipt with an empty byte cache."""
    actions = []
    missing = 0
    for old, new in zip(before, after, strict=True):
        if (old.body, old.drivers) != (new.body, new.drivers):
            raise ValueError("Different input at upgrade")
        if (old.projection == new.projection) != (old.image == new.image):
            raise ValueError("Misversioned image input")
        if old.image == new.image and (old.content, old.size) != (new.content, new.size):
            raise ValueError("Changed file without a changed key")
        missing += int(old.image != new.image or old.alt != new.alt)
        if old.content != new.content or old.alt != new.alt:
            actions.append("upload")
        elif old.panel != new.panel:
            actions.append("panel")
        else:
            actions.append("keep")
    uploads, panels = actions.count("upload"), actions.count("panel")
    if (
        renders != missing
        or calls["png"] != uploads
        or calls["edits"] != uploads + panels
        or calls["retained"] != panels
        or calls["gif"]
        or calls["posts"]
    ):
        raise ValueError("Unexpected rendering or attachment work")
    return actions


async def stable(client: bot.EpiphyteClient, book: Messages, *, verify: bool = False) -> int:
    """Require three actual visits per guild and neither a cache lookup nor a write."""
    cache = client._cache
    counts = cache.hits, cache.misses, cache.shared
    calls = book.calls.copy()
    before = record_remote(client, book)
    requests: Counter[int] = Counter()
    send = client.refresh_channel_message

    async def visit(guild: int) -> None:
        await send(guild)
        requests[guild] += 1

    with patch.object(client, "refresh_channel_message", visit):
        for i in range(3):
            await publish(client, verify=verify and i == 0)
    changed = book.calls - calls
    changed.pop("fetches", None)
    if (
        changed
        or counts != (cache.hits, cache.misses, cache.shared)
        or requests != dict.fromkeys(client._states, 3)
        or record_remote(client, book) != before
    ):
        raise ValueError("Incomplete or redundant ordinary work")
    return requests.total()


async def prime(client: bot.EpiphyteClient, clock: Clock) -> None:
    """Independently paint every image for a byte check and a populated TTL control."""
    for guild, state in sorted(client._states.items()):
        image = await client._render_bytes(*client._drawing(state, clock.wall))
        if client._receipts[guild].content != hashlib.sha256(image).digest():
            raise ValueError("Attachment content mismatch")
