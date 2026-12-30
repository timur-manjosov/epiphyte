"""Alternate two independent organisms, with real paints, cancellation and eight readers."""

from __future__ import annotations

import asyncio
import hashlib
import threading
import time
from unittest.mock import patch

import bot
import flow
import observation
import storage
import structure as s
from aureole import scene
from jadeweave import composition
from lab import interactions, resources, transport
from lab.control import Report


def _copy(plant: s.Structure) -> s.Structure:
    fresh = s.deserialize(s.serialize(plant))
    s.validate(fresh)
    if fresh != plant or fresh.nodes[0] is plant.nodes[0]:
        raise ValueError("Expected a complete, independent read")
    return fresh


async def _block(
    client: bot.EpiphyteClient,
    tracker: resources.Witnesses,
    prototype: s.Structure,
    water: float,
    clock: transport.Clock,
) -> Report:
    fresh = await asyncio.to_thread(_copy, prototype)
    tracker.add("body", fresh)
    if fresh.epiphyte:
        tracker.add("guest", fresh.epiphyte.structure)
    state = storage.GuildState(1, fresh, water, clock.wall, 100, 55, clock=observation.Clock(clock.wall))
    client._states[1] = state
    drawing = client._drawing(state, clock.wall)
    other = drawing._replace(wind=True)
    still_key = await client._read_portrait(lambda: flow.fingerprint(*drawing))
    wind_key = await client._read_portrait(lambda: flow.fingerprint(*other))
    cache = client._cache
    seen = cache.shared + cache.hits
    misses = cache.misses
    loop = asyncio.get_running_loop()
    painting, resumed = asyncio.Event(), threading.Event()

    def hold() -> bytes:
        loop.call_soon_threadsafe(painting.set)
        if not resumed.wait(30):
            raise TimeoutError("Missing second viewer")
        return flow.paint(*drawing)

    def wrong() -> bytes:
        raise ValueError("Cancelled owner lost a shared operation")

    start = time.perf_counter_ns()
    owner = asyncio.create_task(cache.get(still_key, hold))
    try:
        await asyncio.wait_for(painting.wait(), 30)
        owner.cancel()
        try:
            await owner
        except asyncio.CancelledError:
            pass
        else:
            raise ValueError("Expected an abandoned request")
        reader = asyncio.create_task(cache.get(still_key, wrong))
        wind = asyncio.create_task(cache.get(wind_key, lambda: flow.paint(*other)))
        await resources.drain()
        if cache.shared + cache.hits != seen + 1 or still_key not in cache.pending or cache.peak != 2:
            raise ValueError("An abandoned render lost its permit or key")
    finally:
        resumed.set()
    burst = interactions.schedule(1, time.perf_counter_ns(), 8, None)
    answers = await asyncio.gather(*burst)
    image, windy = await asyncio.gather(reader, wind)
    end = time.perf_counter_ns()
    report = interactions.verify(answers, 8, drawing, image)
    if (
        cache.misses - misses != 2
        or cache.shared + cache.hits - seen != 9
        or client._states.pop(1) is not state
        or fresh != prototype
    ):
        raise ValueError("Incorrect private work or state ownership")
    report.update(
        renders=2,
        cancelled=1,
        ms=(end - start) / 1e6,
        water=water,
        nodes=len(fresh.nodes),
        body=flow._body(fresh).hex(),
        images=[hashlib.sha256(data).hexdigest() for data in (image, windy)],
    )
    return report


async def painters(large: s.Structure, small: s.Structure, count: int) -> Report:
    """One cache across blocks, all optical inputs rebuilt and verified independently."""
    if not 2 <= count <= 256:
        raise ValueError("Choose between two and 256 blocks")
    if s.is_germ(large) or s.is_germ(small):
        raise ValueError("The retention experiments require grown bodies")
    clock, client = transport.Clock(), bot.EpiphyteClient()
    tracker = resources.Witnesses()
    blocks = []
    original = scene.focus

    def observe(plate: composition.Plate, placement: scene.Frame) -> scene.Subject:
        result = original(plate, placement)
        tracker.add("plate", plate)
        tracker.add("visible", plate.visible)
        tracker.add("diffuse", result.diffuse)
        return result

    try:
        with (
            patch.object(bot, "time", clock),
            patch.object(bot, "client", client),
            patch.object(scene, "focus", observe),
            resources.workers(tracker),
        ):
            initial = resources.sample(client)
            for i in range(count):
                # Exact distinct optical readings, no body or gene changes.
                row = await _block(client, tracker, small if i % 2 else large, 0.7 + i / 1024, clock)
                await resources.drain()
                resources.idle(client)
                row["handoff"] = await tracker.handoff()
                row.update(retained=tracker.living(), resources=resources.sample(client))
                tracker.require_release()
                blocks.append(row)
    finally:
        await client.close()
    await resources.drain()
    resources.idle(client)
    if tracker.observations["plate"] != 2 * count:
        raise ValueError("Incomplete optical treatment")
    return dict(
        initial=initial,
        blocks=blocks,
        watched=dict(tracker.observations),
        after_close=resources.sample(client),
    )
