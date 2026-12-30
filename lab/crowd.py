"""Synthetic route pressure. Actual clocks, dispatch and receipts with an in-memory endpoint."""

from __future__ import annotations

import time
from dataclasses import asdict, astuple

import bot
import clearwater
import flow
import observation
import structure as s
import vesper
from lab import offline, receipts, resources, transport
from lab.control import Report


def population(count: int) -> list[tuple[s.Structure, float]]:
    """One impending shoot, one young body per sixteen, the rest dry dormant seeds."""
    if not 2 <= count <= 256:
        raise ValueError("Expected 2 to 256 test routes")
    plants = [(s.germinate(42), 1.0)]
    for i in range(2, count + 1):
        seed = 0x5645_5350_4552_0000 + i
        plant = s.germinate(seed)
        if i % 16 == 0:
            # One selected individual needs ten full wet steps to open.
            plant = s.grow(plant, s.genome_from_seed(seed), 1.0, 12)
            if s.is_germ(plant):
                raise ValueError("Expected a prior shoot")
            plants.append((plant, 1.0))
        else:
            plants.append((plant, 0.0))
    return plants


async def _hour(
    client: bot.EpiphyteClient, clock: transport.Clock, book: transport.Messages, motion: bool
) -> None:
    for _ in range(1, observation.STEP // observation.PULSE):
        clock.advance(observation.PULSE)
        await client.metabolic_tick()
    clock.advance(observation.PULSE)
    # Give exactly one route an idle opportunity, then complete every
    # other observation at the same instant, in the ordinary scheduler.
    await client.advance_life(1, clock.wall)
    await client._outbox.join()
    if book.calls["gif"] != int(motion) or len(client._openings) != int(motion):
        raise ValueError("Unexpected motion verdict in the isolated first shoot")
    await client.metabolic_tick()
    await client._outbox.join()
    if book.calls["gif"] != int(motion):
        raise ValueError("Repeated animation")
    clock.advance(vesper.DISPLAY)
    client._expire_openings()
    await client._outbox.join()
    await client.metabolic_tick()
    await transport.publish(client)
    if any(
        not state.clock or state.clock.ticks != 1 or state.clock.elapsed != observation.STEP + vesper.DISPLAY
        for state in client._states.values()
    ):
        raise ValueError("The crowd missed an hour")
    book.confirm(client)
    if any(m.attachment.filename != bot.PLANT_IMAGE_FILENAME for m in book.current.values()):
        raise ValueError("Missing or repeated static return")


async def _repair(client: bot.EpiphyteClient, book: transport.Messages, guild: int, fault: str) -> None:
    state = client._states[guild]
    assert state.channel_id and state.message_id
    target = state.channel_id
    previous = book.current.pop(target)
    posts = book.calls["posts"]
    book.fault = fault
    client._deleted(guild, target, {state.message_id})
    await client._outbox.join()
    expected = "creating" if fault == "lost" else "editing"
    if (
        client._receipts[guild].status != expected
        or book.fault
        or guild not in client._retries
        or book.at(target).id == previous.id
        or book.at(target).attachment != previous.attachment
    ):
        raise ValueError("False acknowledgement of an uncertain repair")
    # Recover a known ID by editing or an unknown one from the sole post
    # visible in local history. Neither path is allowed a second POST.
    number = book.at(target).id
    await transport.publish(client, [guild], verify=True)
    if (
        book.calls["posts"] != posts + 1
        or book.at(target).id != number
        or book.at(target).attachment != previous.attachment
        or client._states[guild].structure is not state.structure
    ):
        raise ValueError("Replacement drifted during recovery")
    book.confirm(client)


def _final(client: bot.EpiphyteClient, book: transport.Messages, clock: transport.Clock) -> Report:
    rows = receipts.views(client, book, clock)
    store = client._storage
    if not store or store.load_all() != client._states or store.load_all_yearly_rings() != client._yearly:
        raise ValueError("Stored and published population differ")
    return dict(
        portraits=flow.digest([asdict(row) for row in rows]).hex(),
        clocks=flow.digest([astuple(q.clock) for _, q in sorted(client._states.items()) if q.clock]).hex(),
        events=flow.digest(
            [
                tuple(r)
                for r in store._connection.execute(
                    "SELECT generation,step,kind,seed,version FROM life_event "
                    "ORDER BY guild_id,generation,step,kind"
                )
            ]
        ).hex(),
    )


async def exercise(count: int, motion: bool, *, repairs: int, starts: int) -> Report:
    """Fill and drain the real FIFO. Keep only the actual latest endpoint per route."""
    if not 2 <= starts <= 32 or not 1 <= repairs <= 256:
        raise ValueError("Use bounded restarts and repairs")
    clock, book = transport.Clock(), transport.Messages()
    saved: list[int] = []
    closed: list[Report] = []
    recovered: list[str] = []
    visits: list[Report] = []
    measure: Report = {}
    with offline.work() as root:
        path, key = receipts.prepare(root, population(count), clock)
        for i in range(starts):
            begin = time.perf_counter_ns()
            async with transport.session(path, key, clock, book, motion=motion) as client:
                if i == 0:
                    await transport.publish(client)
                    measure["dispatch_ms"] = (time.perf_counter_ns() - begin) / 1e6
                    book.confirm(client)
                    resources.idle(client)
                    measure["first"] = resources.sample(client)
                    if (
                        client._outbox.peak != min(count, flow.QUEUE)
                        or book.calls["posts"] != count
                        or client._cache.misses != count
                    ):
                        raise ValueError("Incomplete initial delivery")
                    await _hour(client, clock, book, motion)
                    for j in range(repairs):
                        fault = ("lost", "incomplete")[j % 2]
                        await _repair(client, book, 1 + j % count, fault)
                        recovered.append(fault)
                saved.append(await receipts.stable(client, book, verify=True))
                resources.idle(client)
                visits.append(resources.sample(client))
                final = _final(client, book, clock)
                if i and final != measure["final"]:
                    raise ValueError("Unstable restart")
                measure["final"] = final
            await resources.drain()
            resources.idle(client)
            closed.append(resources.sample(client))
            if closed[-1]["stores"] or client.shutdown_failure():
                raise ValueError("Unclean client shutdown")
            del client
        if clearwater.verify(path, key.read_bytes()) != (count, 0):
            raise ValueError("Unverified population")
    measure.update(
        count=count,
        motion=motion,
        unchanged=saved,
        calls=dict(book.calls),
        recovered=recovered,
        visits=visits,
        closed=closed,
    )
    return measure
