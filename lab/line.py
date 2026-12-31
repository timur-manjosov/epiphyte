"""Long-lived real writer. A drying lineage lives beside a persistently dormant seed."""

from __future__ import annotations

import hashlib
from collections import Counter
from types import SimpleNamespace

import discord

import bot
import clearwater
import flow
import observation
import structure as s
from lab import offline, receipts, resources, transport
from lab.control import Report


class _Pair(transport.Messages):
    dry_uploads = 0

    def wrote(
        self, target: int, number: int, embed: discord.Embed, file: discord.File | None
    ) -> SimpleNamespace:
        if target == 1002 and file:
            self.dry_uploads += 1
        return super().wrote(target, number, embed, file)


async def _hour(
    client: bot.EpiphyteClient,
    clock: transport.Clock,
    book: _Pair,
    tracker: resources.Witnesses,
    index: int,
) -> Report:
    current = client._states[1]
    prior = [client._states[g].structure for g in (1, 2)]
    # Only the closed seed gets a small top-up. Use ordinary distinct
    # synthetic watering events. From its actual first shoot, let it dry.
    waterings = 3 if s.is_germ(current.structure) and current.moisture < 0.12 else 0
    for j in range(waterings):
        ordinal = index * 3 + j
        await client.water_plant(1, 50_000 + ordinal, clock.wall, message=100_000 + ordinal)
    for _ in range(0, observation.STEP, observation.PULSE):
        clock.advance(observation.PULSE)
        await client.metabolic_tick()
    await client._outbox.join()
    book.confirm(client)
    for g, old in enumerate(prior, 1):
        state = client._states[g]
        if not state.clock or state.clock.ticks != index or state.clock.elapsed != index * observation.STEP:
            raise ValueError("Missed or repeated biological step")
        if old is not state.structure:
            tracker.add("body", old)
    state = client._states[1]
    plant = state.structure
    changed = current.structure.generation != plant.generation
    if changed and (
        current.dead_ticks != 2
        or plant != s.germinate_successor(current.structure)
        or any(
            1 in table
            for table in (
                client._yearly,
                client._author_presence,
                client._reactor_presence,
                client._voice_presence,
            )
        )
    ):
        raise ValueError("Uncommitted or inconsistent handover")
    seed = client._states[2].structure
    if not s.is_germ(seed) or seed.step_count != index or book.dry_uploads != 1:
        raise ValueError("Unnecessary media or growth at zero moisture")
    return dict(
        hour=index,
        waterings=waterings,
        moisture=state.moisture,
        generation=plant.generation,
        step=plant.step_count,
        nodes=len(plant.nodes),
        tips=len(plant.active_tips),
        dead_ticks=state.dead_ticks,
        changed=changed,
        body=flow._body(plant).hex(),
        dry_body=flow._body(seed).hex(),
    )


def _summary(client: bot.EpiphyteClient, count: int) -> Report:
    store = client._storage
    if not store or store.load_all() != client._states or store.load_all_yearly_rings() != client._yearly:
        raise ValueError("The live and stored histories differ")
    db = store._connection
    events = Counter(row[0] for row in db.execute("SELECT kind FROM life_event WHERE guild_id=1"))
    finals = [
        dict(generation=g, digest=d, png=hashlib.sha256(image).hexdigest())
        for g, d, image in db.execute(
            "SELECT generation,digest,png FROM plant_portrait "
            "WHERE guild_id=1 AND kind='final' ORDER BY generation"
        )
    ]
    if len(finals) != count or events["succession"] != count:
        raise ValueError("Incomplete succession history")
    return dict(events=dict(events), finals=finals)


async def follow(count: int, initial: s.Structure | None = None) -> Report:
    """Observe up to sixteen real successions. Never invent a milestone at the hour limit."""
    if not 1 <= count <= 16:
        raise ValueError("Choose one to sixteen generations")
    start = initial or s.germinate(42)
    clock, book = transport.Clock(), _Pair()
    readings: list[Report] = []
    handoffs = []
    samples = []
    tracker = resources.Witnesses()
    with offline.work() as root:
        path, key = receipts.prepare(root, [(start, 0.0), (s.germinate(43), 0.0)], clock)
        async with transport.session(path, key, clock, book) as client:
            await transport.publish(client)
            samples.append(dict(hour=0, **resources.sample(client)))
            for index in range(1, 1 + 256 * count):
                with resources.workers(tracker):
                    row = await _hour(client, clock, book, tracker, index)
                await resources.drain()
                resources.idle(client)
                pending = await tracker.handoff()
                if any(pending.values()):
                    handoffs.append(dict(hour=index, pending=pending))
                tracker.require_release()
                readings.append(row)
                if row["changed"] or index % 24 == 0:
                    samples.append(dict(hour=index, **resources.sample(client)))
                if row["generation"] == start.generation + count:
                    break
            else:
                raise ValueError("Lineage did not turn over within the experiment")
            result = _summary(client, count)
        await resources.drain()
        resources.idle(client)
        result["after_close"] = resources.sample(client)
        if clearwater.verify(path, key.read_bytes()) != (2, 0):
            raise ValueError("Unverified final history")
    return dict(
        hours=len(readings),
        observations=2 * len(readings) * (observation.STEP // observation.PULSE),
        readings=readings,
        samples=samples,
        watched=dict(tracker.observations),
        handoffs=handoffs,
        dry_uploads=book.dry_uploads,
        calls=dict(book.calls),
        **result,
    )
