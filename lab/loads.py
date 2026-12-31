"""Local still, animation, writer and reader combinations for paired and diagnostic runs."""

from __future__ import annotations

import asyncio
import hashlib
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, nullcontext
from dataclasses import dataclass
from functools import partial
from unittest.mock import patch

import bot
import flow
import observation
import storage
import structure as s
import vesper
from lab import interactions, offline, receipts, transport, windows
from lab.control import Report
from lab.trace import Timeline

Motion = tuple[bot._Drawing, str]


@dataclass(frozen=True)
class Load:
    """One or two distinct winds, a reader burst, or controlled combinations."""

    stills: int
    readers: int = 8
    warm: bool = False
    motion: bool = False
    tick: bool = False
    tag: str = "71472"


CASES = {
    "hit": Load(0, warm=True),
    "miss": Load(0),
    "one": Load(1, readers=0),
    "two": Load(2, readers=0),
    "single": Load(1),
    "double": Load(2),
    "dense": Load(2, tag="dense"),
    "hot": Load(1, warm=True),
    "tick": Load(2, tick=True),
    "clip": Load(1, motion=True, readers=0),
    "opening": Load(1, motion=True),
    "queued": Load(2, motion=True),
}


@asynccontextmanager
async def _fixture(
    plant: s.Structure, water: float, clock: transport.Clock, book: transport.Messages | None
) -> AsyncIterator[bot.EpiphyteClient]:
    if not book:
        with patch.object(bot, "time", clock):
            client = bot.EpiphyteClient()
            client._states[1] = storage.GuildState(
                1, plant, water, clock.wall, 100, 55, clock=observation.Clock(clock.wall)
            )
            with patch.object(bot, "client", client):
                try:
                    yield client
                finally:
                    await client.close()
        return
    with offline.work() as root:
        path, key = receipts.prepare(root, [(plant, water), (plant, water)], clock)
        async with transport.session(path, key, clock, book) as client:
            # One reader guild, one biological writer. Only the latter
            # observes this hour. Give both real anchors before the test.
            await transport.publish(client)
            book.confirm(client)
            client._pause(1)
            for _ in range(1, observation.STEP // observation.PULSE):
                clock.advance(observation.PULSE)
                await client.advance_life(2, clock.wall)
            clock.advance(observation.PULSE)
            client._resume(1)
            book.calls.clear()
            client._cache = flow.RenderCache()
            yield client


async def _advance(client: bot.EpiphyteClient, wall: float, trace: Timeline | None) -> None:
    with trace.bind(200) if trace else nullcontext():
        await client.advance_life(2, wall)
        await client._outbox.join()


def _writer(
    client: bot.EpiphyteClient, book: transport.Messages, clock: transport.Clock, before: bytes
) -> Report:
    rows = receipts.views(client, book, clock)
    state = client._states[2]
    store = client._storage
    if (
        book.calls["png"] != 1
        or book.calls["edits"] != 1
        or not state.clock
        or state.clock.ticks != 1
        or not store
        or store.load_all() != client._states
        or store.load_all_yearly_rings() != client._yearly
        or rows[0].body != before.hex()
        or rows[1].body == before.hex()
    ):
        raise ValueError("Incomplete concurrent tick")
    return dict(before=before.hex(), after=rows[1].body, ticks=state.clock.ticks, uploads=book.calls["png"])


class _Opening:
    """Keep waiting time, worker occupancy and the final admission verdict separate."""

    def __init__(self, motion: Motion, barrier: threading.Barrier) -> None:
        self.drawing, self.kind = motion
        self.barrier = barrier
        self.guarded = hasattr(vesper, "WORK_SECONDS")
        self.guard = (
            flow.AnimationGuard(work_seconds=vesper.WORK_SECONDS) if self.guarded else flow.AnimationGuard()
        )
        self.submitted = self.began = self.ended = self.waited = 0
        self.empty = False
        self.file: bot._Opening | None = None

    def _render(self) -> bot._Opening | None:
        self.began = time.perf_counter_ns()
        try:
            self.barrier.wait()
            result = (
                bot._animate(self.drawing, self.kind, self.guard.checkpoint)
                if self.guarded
                else bot._animate(self.drawing, self.kind)
            )
            self.empty = result is None
            return result
        finally:
            self.ended = time.perf_counter_ns()

    async def request(self, cache: flow.RenderCache) -> None:
        self.submitted = time.perf_counter_ns()
        self.file = await cache.try_animation(self._render, guard=self.guard)
        self.waited = time.perf_counter_ns()

    def verdict(self) -> Report:
        if not self.submitted <= self.began < self.ended:
            raise ValueError("Expected one real animation worker")
        if self.file is None:
            if self.empty or not self.guarded or self.guard.allows_start():
                raise ValueError("Missing or unusable control animation")
        elif not self.file.data.startswith(b"GIF8") or len(self.file.data) > 1024**2:
            raise ValueError("Wrong animated payload")
        return dict(
            result="sent_to_waiter" if self.file else "withdrawn",
            media=hashlib.sha256(self.file.data).hexdigest() if self.file else None,
            submit_ms=(self.began - self.submitted) / 1e6,
            wait_ms=(self.waited - self.submitted) / 1e6,
            worker_ms=(self.ended - self.began) / 1e6,
            finish_ms=(self.ended - self.submitted) / 1e6,
            after_waiter_ms=max(0, self.ended - self.waited) / 1e6,
        )


def _initial(drawing: bot._Drawing, load: Load) -> list[tuple[bytes, bot._Drawing]]:
    # Match the original comparison. The keys for pre-existing jobs are
    # already available when the interactions arrive. A true private
    # miss has no pre-existing key and pays the full lookup cost.
    stills = []
    for wind in (True, False)[: load.stills] if load.warm else (False, True)[: load.stills]:
        subject = drawing._replace(wind=wind)
        stills.append((flow.fingerprint(*subject), subject))
    return stills


async def _work(
    load: Load,
    client: bot.EpiphyteClient,
    clock: transport.Clock,
    trace: Timeline | None,
    motion: Motion | None,
    book: transport.Messages | None,
) -> Report:
    cache = client._cache
    state = client._states[1]
    drawing = client._drawing(state, clock.wall)
    expected = flow._body(drawing.plant)
    if drawing.phase or drawing.wind or drawing.voice or drawing.rings or drawing.water != state.moisture:
        raise ValueError("Unexpected presentation driver")
    if load.warm:
        await client._render_bytes(*drawing)
    initial = _initial(drawing, load)
    loop = asyncio.get_running_loop()
    started = asyncio.Event()
    count = load.stills + int(load.motion)

    def signal() -> None:
        loop.call_soon_threadsafe(started.set)

    gate = threading.Barrier(max(1, min(flow.RENDERS, count)), action=signal, timeout=30)
    opening = _Opening(motion, gate) if motion else None

    def render(subject: bot._Drawing, queued: bool) -> bytes:
        if not queued:
            gate.wait()
        return flow.paint(*subject)

    pending: list[asyncio.Task[bytes]] = []
    others: list[asyncio.Task[None]] = []
    async with asyncio.timeout(90), windows.measure(trace) as result:
        if opening:
            with trace.bind(100) if trace else nullcontext():
                others.append(asyncio.create_task(opening.request(cache)))
        for i, (key, subject) in enumerate(initial):
            with trace.bind(101 + i) if trace else nullcontext():
                draw = partial(render, subject, i + load.motion >= flow.RENDERS)
                pending.append(asyncio.create_task(cache.get(key, draw)))
        if count:
            await asyncio.wait_for(started.wait(), timeout=30)
        if book:
            others.append(asyncio.create_task(_advance(client, clock.wall, trace)))
        readers = (
            interactions.schedule(1, time.perf_counter_ns(), load.readers, trace) if load.readers else []
        )
        answers = await asyncio.gather(*readers)
        await asyncio.gather(*pending, *others)
        if opening:
            # Even a timed-out animation owns its slot until the executor
            # callback releases it. Include that work in the loop window.
            async with cache.workers, cache.workers:
                if cache.animating:
                    raise ValueError("Premature renderer release")

    misses = max(load.stills + load.warm, 1) + load.tick
    shared = load.readers - int(not load.warm and not load.stills)
    if (
        client._states[1] is not state
        or flow._body(state.structure) != expected
        or cache.pending
        or cache.animating
        or cache.misses != misses
        or cache.shared + cache.hits != shared
        or cache.peak < count
        or flow.RENDERS != 2
    ):
        raise ValueError("Incomplete load or passive state change")

    content = []
    for job, (key, _) in zip(pending, initial, strict=True):
        data = job.result()
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or data != cache.entries[key][1]:
            raise ValueError("Wrong static payload")
        content.append(hashlib.sha256(data).hexdigest())
    if load.readers:
        png = cache.entries[flow.fingerprint(*drawing)][1]
        result.update(interactions.verify(answers, load.readers, drawing, png))
        result["response"] = hashlib.sha256(png).hexdigest()
    else:
        result.update(answers=0, scheduled_ms=[], done_ms=[])
    result.update(
        body=expected.hex(),
        water=drawing.water,
        workers=flow.RENDERS,
        misses=cache.misses,
        hits=cache.hits,
        shared=cache.shared,
        peak=cache.peak,
        images=content,
        animation=opening.verdict() if opening else None,
        writer=_writer(client, book, clock, expected) if book else None,
    )
    return result


async def run(
    load: Load,
    plant: s.Structure,
    water: float,
    diagnostics: bool,
    motion: Motion | None = None,
) -> Report:
    """One bounded run with a fresh client and, for the tick, a fresh local database."""
    if load not in CASES.values() or load.motion != bool(motion):
        raise ValueError("Unrecognised or incomplete load")
    clock = transport.Clock()
    book = transport.Messages() if load.tick else None
    with windows.record(diagnostics) as trace:
        async with _fixture(plant, water, clock, book) as client:
            result = await _work(load, client, clock, trace, motion, book)
    windows.finish(trace, result)
    return result
