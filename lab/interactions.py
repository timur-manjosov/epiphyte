"""Local command probes. No Discord transport, IDs or payloads in the report."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Coroutine, Sequence
from contextlib import nullcontext
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any, cast

import discord

import bot
from lab.control import Report
from lab.trace import Phase, Timeline

_STEP = 12_500_000


@dataclass(frozen=True)
class Answer:
    """Short-lived evidence, checked after the timer and omitted from the export."""

    due: int
    entered: int
    ack: int
    confirmed: int
    done: int
    png: bytes
    alt: str
    front: discord.Embed
    back: discord.Embed


async def _invoke(guild: int, i: int, due: int, trace: Timeline | None) -> Answer:
    await asyncio.sleep(max(0, due - time.perf_counter_ns()) / 1e9)
    ack = confirmed = 0
    payload: tuple[bytes, str, discord.Embed, discord.Embed] | None = None

    async def defer(*, ephemeral: bool, thinking: bool) -> None:
        nonlocal ack, confirmed
        begin = time.perf_counter_ns()
        with trace.span(Phase.DEFER) if trace else nullcontext():
            if ack or not ephemeral or not thinking:
                raise ValueError("Missing or repeated private acknowledgement")
            ack, confirmed = begin, time.perf_counter_ns()

    async def reply(
        *,
        content: object,
        embed: discord.Embed,
        file: discord.File,
        view: bot.PlantSnapshotView,
        ephemeral: bool,
        wait: bool,
    ) -> None:
        nonlocal payload
        with trace.span(Phase.REPLY) if trace else nullcontext():
            view.stop()
            if (
                payload is not None
                or not confirmed
                or not ephemeral
                or not wait
                or content is not discord.utils.MISSING
                or embed is not view._faces[0]
                or file.filename != bot.PLANT_IMAGE_FILENAME
                or not file.description
            ):
                raise ValueError("Missing or repeated private reply")
            payload = (file.fp.read(), file.description, *view._faces)

    interaction = SimpleNamespace(
        guild_id=guild,
        user=SimpleNamespace(id=i),
        extras={},
        response=SimpleNamespace(defer=defer),
        followup=SimpleNamespace(send=reply),
    )
    # This command is on the tree directly, not bound to a command group.
    invoke = cast(Callable[[discord.Interaction], Awaitable[None]], bot.plant.callback)
    with trace.bind(i) if trace else nullcontext():
        entered = time.perf_counter_ns()
        if trace:
            trace.point(Phase.INTERACTION, target=due)
        await invoke(cast(discord.Interaction, interaction))
        done = time.perf_counter_ns()
    if payload is None or interaction.extras.get(bot.ANSWERED_EXTRA) is not True:
        raise ValueError("Missing private response")
    return Answer(due, entered, ack, confirmed, done, *payload)


def schedule(guild: int, start: int, count: int, trace: Timeline | None) -> list[Coroutine[Any, Any, Answer]]:
    """Schedule the original 12.5 ms cadence relative to an explicit perf_counter_ns start."""
    if not 1 <= count <= 64:
        raise ValueError("Unbounded or empty burst")
    return [_invoke(guild, i + 1, start + i * _STEP, trace) for i in range(count)]


def verify(answers: Sequence[Answer], count: int, drawing: bot._Drawing, png: bytes) -> Report:
    """Validate all responses in deadline order against one expected frozen reading."""
    if not answers or len(answers) != count or not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Incomplete burst")
    _, front, alt = bot._describe(drawing)
    back = bot.build_instrument_embed(drawing.water, drawing.plant, drawing.rings)
    for i, a in enumerate(answers):
        if (
            a.due != answers[0].due + i * _STEP
            or not a.due <= a.entered <= a.ack <= a.confirmed <= a.done
            or a.png != png
            or a.alt != alt
            or a.front.to_dict() != front.to_dict()
            or a.back.to_dict() != back.to_dict()
        ):
            raise ValueError("Incorrect private snapshot or timing")
    return dict(
        answers=len(answers),
        entry_ms=[(a.entered - a.due) / 1e6 for a in answers],
        scheduled_ms=[(a.ack - a.due) / 1e6 for a in answers],
        callback_ms=[(a.ack - a.entered) / 1e6 for a in answers],
        confirmed_ms=[(a.confirmed - a.due) / 1e6 for a in answers],
        done_ms=[(a.done - a.due) / 1e6 for a in answers],
    )
