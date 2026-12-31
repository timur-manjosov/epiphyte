"""Disposable Discord surfaces with real requests, receipts and file checks.

The mock retains one *description* of the latest attachment per synthetic
channel, never the bytes. A process restart can therefore leave a message
intact without keeping any of the client's caches alive. No service is used.
"""

from __future__ import annotations

import asyncio
import hashlib
import itertools
import os
import time
from collections import Counter
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import discord

import bot
import flow
import identity
import observation

EPOCH = 1_798_761_600.0  # 2027-01-01 00:00 UTC, the Lumenflow paired control


@dataclass
class Clock:
    """Explicit observation and presentation time. The event loop remains real."""

    wall: float = EPOCH
    mono: float = 600.0

    def time(self) -> float:
        """Return synthetic Unix time."""
        return self.wall

    def monotonic(self) -> float:
        """Return synthetic process time."""
        return self.mono

    def advance(self, seconds: float) -> None:
        """Advance both clocks together, including over a deliberate observation gap."""
        observation.timestamp(seconds)
        observation.timestamp(self.wall + seconds)
        self.wall += seconds
        self.mono += seconds


@dataclass
class Attachment:
    """Metadata and local verification digest of one upload."""

    filename: str
    description: str
    content_type: str
    size: int
    content: bytes

    @classmethod
    def read(cls, file: discord.File) -> Attachment:
        """Observe the bytes at the first library dispatch boundary."""
        file.reset(seek=0)
        data = file.fp.read()
        if not file.description or not 1 <= len(file.description) <= 1024:
            raise ValueError("Missing or excessive attachment description")
        mime, signature = {
            "plant.png": ("image/png", b"\x89PNG\r\n\x1a\n"),
            "plant.gif": ("image/gif", b"GIF8"),
        }[file.filename]
        if not data.startswith(signature):
            raise ValueError("Incorrect file signature")
        return cls(file.filename, file.description, mime, len(data), hashlib.sha256(data).digest())


@dataclass
class Message:
    """The remote view, independent of the client's receipt and channel route."""

    id: int
    attachment: Attachment
    panel: discord.Embed

    def response(self, *, incomplete: bool = False) -> SimpleNamespace:
        """Return a separate reply, optionally simulating an unconfirmed file."""
        return SimpleNamespace(
            id=self.id,
            author=SimpleNamespace(id=99),
            attachments=[] if incomplete else [self.attachment],
            embeds=[self.panel.copy()],
        )


class Messages:
    """One bounded population of synthetic channels, with one optional response fault."""

    def __init__(self) -> None:
        self.current: dict[int, Message] = {}
        self.calls: Counter[str] = Counter()
        self.numbers = itertools.count(100_001)
        self.fault: str | None = None

    def at(self, channel: int) -> Message:
        """Read the actual remote copy, even after losing its acknowledgement."""
        return self.current[channel]

    async def channel(self, number: int) -> Channel:
        """Resolve the target locally. No HTTP client or gateway is involved."""
        return Channel(self, number)

    def wrote(
        self, target: int, number: int, embed: discord.Embed, file: discord.File | None
    ) -> SimpleNamespace:
        """Commit a mock REST update before deciding whether its reply arrived."""
        if file:
            item = Attachment.read(file)
            self.calls[item.filename.rsplit(".", 1)[1]] += 1
            self.calls["bytes"] += item.size
        else:
            item = self.at(target).attachment
            self.calls["retained"] += 1
        if embed.image.url != f"attachment://{item.filename}":
            raise ValueError("Panel refers to the wrong file")
        posted = Message(number, item, embed.copy())
        self.current[target] = posted
        fault, self.fault = self.fault, None
        if fault == "lost":
            raise OSError("Unacknowledged mock response")
        if fault not in (None, "incomplete"):
            raise ValueError("Unknown fault")
        return posted.response(incomplete=fault == "incomplete")

    def confirm(self, client: bot.EpiphyteClient) -> None:
        """Prove membership, routing, media, alt and embed agreement in both receipt copies."""
        store = client._storage
        if not store or store.receipts() != client._receipts or len(client._states) != len(self.current):
            raise ValueError("Unconfirmed population")
        for guild, state in client._states.items():
            remote = self.current.get(state.channel_id) if state.channel_id else None
            receipt = client._receipts.get(guild)
            if (
                not remote
                or state.message_id != remote.id
                or not receipt
                or receipt.status != "sent"
                or receipt.content != remote.attachment.content
                or receipt.alt != flow.digest(remote.attachment.description)
                or receipt.panel != bot._panel(remote.panel, remote.attachment.filename)
            ):
                raise ValueError("Unconfirmed delivery")


class Channel:
    """An owned synthetic text channel. Missing targets behave like a real deletion."""

    def __init__(self, book: Messages, number: int) -> None:
        self.book, self.number = book, number
        self.guild = SimpleNamespace(me=object())

    @staticmethod
    def permissions_for(member: object) -> discord.Permissions:
        """Provide the four permissions required for the local delivery scenario."""
        return discord.Permissions(**dict.fromkeys((key for key, _ in bot.LIVING_MESSAGE_PERMISSIONS), True))

    def _find(self, number: int) -> Message:
        current = self.book.current.get(self.number)
        if current and current.id == number:
            return current
        raise discord.NotFound(SimpleNamespace(status=404, reason="gone"), "gone")

    async def history(self, *, limit: int) -> AsyncIterator[SimpleNamespace]:
        """Resolve an ambiguous POST using only the actual message still present."""
        self.book.calls["histories"] += 1
        if limit and self.number in self.book.current:
            yield self.book.at(self.number).response()

    async def fetch_message(self, number: int) -> SimpleNamespace:
        """Return a copy for reconciliation."""
        self.book.calls["fetches"] += 1
        return self._find(number).response()

    def get_partial_message(self, number: int) -> SimpleNamespace:
        """Resolve edits only at dispatch, including possible not-found responses."""
        return SimpleNamespace(edit=partial(self._edit, number), delete=partial(self._delete, number))

    async def _delete(self, number: int) -> None:
        self._find(number)
        self.book.calls["deletes"] += 1
        del self.book.current[self.number]

    async def _edit(
        self, number: int, *, embed: discord.Embed, attachments: list[discord.File] | None = None
    ) -> SimpleNamespace:
        self._find(number)
        self.book.calls["edits"] += 1
        if attachments is not None and len(attachments) != 1:
            raise ValueError("Expected one replacement")
        return self.book.wrote(self.number, number, embed, attachments[0] if attachments else None)

    async def send(self, *, embed: discord.Embed, file: discord.File, nonce: int) -> SimpleNamespace:
        """Require one post per channel and acknowledge only a PNG."""
        if self.number in self.book.current or type(nonce) is not int or file.filename != "plant.png":
            raise ValueError("Duplicate or unexpected POST")
        self.book.calls["posts"] += 1
        return self.book.wrote(self.number, next(self.book.numbers), embed, file)


@asynccontextmanager
async def session(
    path: Path, key: Path, clock: Clock, messages: Messages, *, motion: bool = False
) -> AsyncIterator[bot.EpiphyteClient]:
    """Open one existing test database, resume observation and close all handles."""
    if not path.is_file() or not key.is_file():
        raise ValueError("Missing laboratory input")
    # The Vesper control ignores the new installation check. Both sides
    # have a real commissioned store before any client may start.
    settings = {
        identity.KEY_ENV: str(key),
        bot.GIF_ENV: "1" if motion else "0",
        "EPIPHYTE_REQUIRE_EXISTING": "1",
    }
    with patch.dict(os.environ, settings), patch.object(bot, "time", clock):
        client = bot.EpiphyteClient()
        with (
            patch.object(client._connection, "user", SimpleNamespace(id=99)),
            patch.object(client, "_text_channel", messages.channel),
            patch.object(bot, "client", client),
        ):
            try:
                await asyncio.to_thread(client._open_storage, str(path))
                if client._quarantined or client._gif_enabled != motion:
                    raise ValueError("Unexpected startup verdict")
                client._online = True
                for guild in client._states:
                    client._resume(guild)
                yield client
            finally:
                await client.close()
            if client.shutdown_failure() is not None:
                raise RuntimeError("The offline writer did not close cleanly")


async def publish(
    client: bot.EpiphyteClient, requests: Sequence[int] | None = None, *, verify: bool = False
) -> None:
    """Drain ordinary bounded service. An incomplete batch cannot count as a skip."""
    for guild in tuple(client._states) if requests is None else requests:
        client._request(guild, reconcile=verify)
    await client._outbox.join()
    if client._dirty or client._retries or client._outbox.queue or client._outbox.active:
        raise RuntimeError("Unfinished ordinary delivery")


@contextmanager
def _measure(row: dict[str, float], name: str) -> Iterator[None]:
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    yield
    row[f"{name}_ms"] = (time.perf_counter_ns() - start) / 1e6
    row[f"{name}_cpu_ms"] = (time.process_time_ns() - cpu) / 1e6


async def hour(client: bot.EpiphyteClient, clock: Clock) -> dict[str, float]:
    """Visit all 60 observed minutes. Defer only dispatch at the last pulse, like Jadeweave."""
    row: dict[str, float] = {}
    pending: list[int] = []
    with _measure(row, "checkpoints"):
        for _ in range(1, observation.STEP // observation.PULSE):
            clock.advance(observation.PULSE)
            await client.metabolic_tick()
    if client._outbox.tasks or client._openings:
        raise RuntimeError("The hour comparison must start on a quiet observation boundary")
    clock.advance(observation.PULSE)
    with _measure(row, "combined"):
        with _measure(row, "biology"), patch.object(client, "_request", pending.append):
            await client.metabolic_tick()
        if sorted(pending) != sorted(client._states):
            raise RuntimeError("Each plant must advance and request exactly one portrait")
        with _measure(row, "delivery"):
            await publish(client, pending)
    return row
