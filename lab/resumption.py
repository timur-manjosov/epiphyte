"""Follow the stopped population through two observed hours and a compatible restore."""

from __future__ import annotations

import asyncio
import hashlib
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import bot
import flow
import moisture
import observation
import presentation
import structure as s
from lab import interactions, nord, offline, preservation, receipts, recovery, resources, transport
from lab.control import Report

_DAY = 86400
_BEFORE = nord.CAPTURE + 3 * _DAY
_GAP = 370 * _DAY


def _initial(client: bot.EpiphyteClient, origins: list[Report]) -> None:
    store = client._storage
    if not store or not origins or len(client._states) != len(origins):
        raise ValueError("Incomplete origin population")
    for (_, state), row in zip(sorted(client._states.items()), origins, strict=True):
        p = state.structure
        if (
            row["body"] != flow._body(p).hex()
            or (p.generation, p.step_count) != (row["generation"], row["step"])
            or state.clock != observation.Clock(nord.UPDATED)
        ):
            raise ValueError("Unexpected origin before first observation")


def _writes(client: bot.EpiphyteClient) -> int:
    assert client._storage
    stores = [client._storage, *client._guild_storages.values()]
    return sum(s._connection.total_changes for s in stores)


async def _snapshots(
    client: bot.EpiphyteClient, clock: transport.Clock, book: transport.Messages
) -> list[Report]:
    """Compare two real interaction surfaces with the independent public endpoint."""
    before = _writes(client), book.calls.copy(), dict(client._states)
    rows = []
    for guild, state in sorted(client._states.items()):
        assert state.channel_id
        message = book.at(state.channel_id)
        drawing = client._drawing(state, clock.wall)
        (answer,) = await asyncio.gather(*interactions.schedule(guild, time.perf_counter_ns(), 1, None))
        png = await asyncio.to_thread(flow.paint, *drawing)
        interactions.verify([answer], 1, drawing, png)
        if (
            hashlib.sha256(png).digest() != message.attachment.content
            or message.attachment.description != answer.alt
            or message.panel.to_dict() != answer.front.to_dict()
            or not answer.front.title
            or not answer.front.description
            or answer.back.title != presentation.INSTRUMENT_TITLE
            or not answer.back.fields
            or answer.front.colour != answer.back.colour
            or answer.front.footer.text != answer.back.footer.text
        ):
            raise ValueError("The public and private surfaces disagree")
        rows.append(
            dict(
                words=flow.digest(answer.front.description).hex(),
                readings=flow.digest(answer.back.to_dict()).hex(),
                fields=len(answer.back.fields),
                description=len(answer.alt),
                bands=len(drawing.rings),
            )
        )
    if before != (_writes(client), book.calls, client._states):
        raise ValueError("Private viewing changed the writer or endpoint")
    return rows


def _record(client: bot.EpiphyteClient, hours: int) -> list[Report]:
    """Check durable authority, including every calendar fold, after each observed hour."""
    store = client._storage
    if not store or store.load_all() != client._states or store.load_all_yearly_rings() != client._yearly:
        raise ValueError("Disagreement on current authority")
    rows = []
    for guild, state in sorted(client._states.items()):
        c = state.clock
        if not c or (c.elapsed, c.sample, c.ticks) != (hours * 3600, hours * 3600, hours):
            raise ValueError("Credited unobserved time or lost an hour")
        rows.append(
            dict(
                body=flow._body(state.structure).hex(),
                generation=state.structure.generation,
                step=state.structure.step_count,
                moisture=state.moisture,
                clock=asdict(c),
                years=[asdict(r) for _, r in sorted(client._yearly.get(guild, {}).items())],
            )
        )
    return rows


async def _hour(client: bot.EpiphyteClient, clock: transport.Clock, book: transport.Messages) -> None:
    before = dict(client._states)
    for _ in range(observation.STEP // observation.PULSE):
        clock.advance(observation.PULSE)
        await client.metabolic_tick()
    await client._outbox.join()
    book.confirm(client)
    resources.idle(client)
    for guild, state in before.items():
        new = client._states[guild]
        past, now = state.structure, new.structure
        if new.moisture != moisture.decay(state.moisture, observation.STEP) or new.last_update != clock.wall:
            raise ValueError("Unexpected water or calendar time")
        if s.is_dead(past):
            if state.dead_ticks != 2 or now != s.germinate_successor(past) or client._yearly.get(guild):
                raise ValueError("Unexpected succession")
        else:
            if now.step_count != past.step_count + 1 or now.generation != past.generation:
                raise ValueError("Unexpected biological progress")
            s.validate_step(past, now)


def _events(path: Path, origins: list[Report]) -> Report:
    with preservation.read(path) as db:
        baselines = [
            r[0]
            for r in db.execute("SELECT digest FROM plant_portrait WHERE kind='baseline' ORDER BY guild_id")
        ]
        if baselines != [row["digest"] for row in origins]:
            raise ValueError("Lost a baseline on restart")
        (final,) = db.execute(
            "SELECT p.generation,p.digest,b.structure=p.structure "
            "FROM plant_portrait p JOIN plant_portrait b USING(guild_id,generation) "
            "WHERE p.kind='final' AND b.kind='baseline'"
        )
        events = dict(db.execute("SELECT kind,COUNT(*) FROM life_event GROUP BY kind ORDER BY kind"))
        if not final[2] or events["succession"] != 1 or events["germination"] != 1:
            raise ValueError("Incomplete handover")
        return dict(events=events, final=final[1])


async def exercise(path: Path, key: Path, result: Report) -> Report:
    """Pass two genuine observation boundaries with static media and no catch-up."""
    origins = result["origins"]
    count = len(origins)
    book, clock = transport.Messages(), transport.Clock(_BEFORE)
    starts: list[Report] = []
    stops: list[Report] = []
    skips = []
    last: list[Report] = []
    for i in range(2):
        async with transport.session(path, key, clock, book) as client:
            if not i:
                _initial(client, origins)
            elif _record(client, i) != last:
                raise ValueError("Changed during downtime")
            await transport.publish(client, verify=True)
            private = await _snapshots(client, clock, book)
            rows = receipts.views(client, book, clock)
            starts.append(dict(private=private, public=[asdict(row) for row in rows]))
            skips.append(await receipts.stable(client, book, verify=True))
            await _hour(client, clock, book)
            # A confirmed GET refreshes delivery.confirmed even when
            # retaining a file. Give both sides of the later recovery
            # comparison that same final observation of the endpoint.
            await transport.publish(client, verify=True)
            if any(r.confirmed != clock.wall for r in client._receipts.values()):
                raise ValueError("Missing post-hour confirmation")
            last = _record(client, i + 1)
            rows = receipts.views(client, book, clock)
            stops.append(dict(current=last, public=[asdict(row) for row in rows]))
        if i == 0:
            clock.advance(_GAP)
    with offline.work() as safe, offline.work() as fresh:
        replica = fresh / "restored.db"
        restored = recovery.recover(path, safe / "current.db", replica, key, count)
        async with transport.session(replica, key, clock, book) as client:
            if _record(client, 2) != last:
                raise ValueError("Wrong family after recovery")
            skips.append(await receipts.stable(client, book, verify=True))
            if [asdict(r) for r in receipts.views(client, book, clock)] != stops[-1]["public"]:
                raise ValueError("Restored endpoint changed")
            resources.idle(client)
        recovery.compare(path, replica)
    if book.calls["gif"] or book.calls["posts"] != count or skips != [3 * count] * 3:
        raise ValueError("Incorrect public work after recovery")
    return dict(
        **_events(path, origins),
        starts=starts,
        stops=stops,
        unobserved_seconds=[_BEFORE - nord.UPDATED, _GAP],
        ticks=[r["clock"]["ticks"] for r in last],
        years=[sum(y["ticks"] for y in r["years"]) for r in last],
        restarts=2,
        private=sum(len(r["private"]) for r in starts),
        projection=dict(Counter(r["projection"] for r in starts[0]["public"])),
        skips=skips,
        calls=dict(book.calls),
        recovery=restored,
    )
