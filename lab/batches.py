"""Long observation and one-time receipt experiments on Jadeweave's sixteen lives."""

from __future__ import annotations

import json
import time
from collections import Counter
from dataclasses import asdict, astuple
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import bot
import clearwater
import flow
import observation
import structure as s
from lab import receipts
from lab.control import Report
from lab.receipts import Population
from lab.transport import Clock, Messages, hour, publish, session


def _readings(client: bot.EpiphyteClient, book: Messages, clock: Clock, tick: int) -> Report:
    """Include every reading, even an unchanged attachment. Outside the measured interval."""
    seen = receipts.views(client, book, clock)
    samples = []
    for _, state in sorted(client._states.items()):
        c = state.clock
        if not c or (c.elapsed, c.ticks) != (tick * observation.STEP, tick):
            raise ValueError("An observation hour was missed")
        samples.append((state.last_update, state.moisture, state.dead_ticks, astuple(c)))
    return dict(
        inputs=flow.digest([(v.body, v.drivers) for v in seen]).hex(),
        samples=flow.digest(samples).hex(),
        images=[asdict(v) for v in seen],
    )


async def observed(root: Path, plants: Population, hours: int) -> Report:
    """Measure all pulses and, separately, the due pulse through its last acknowledgement."""
    if len(plants) != 16 or not 1 <= hours <= 12:
        raise ValueError("Use the complete population and at most twelve hours")
    clock, book = Clock(), Messages()
    path, key = receipts.prepare(root, plants, clock)
    async with session(path, key, clock, book) as client:
        for guild in client._states:
            await client._connect(guild)
        await publish(client)
        initial = _readings(client, book, clock, 0)
        client._cache = flow.RenderCache()
        saved = await receipts.stable(client, book)
        initial_calls = book.calls.copy()
        rounds = []
        readings = [initial]
        for tick in range(1, hours + 1):
            rounds.append(await hour(client, clock))
            readings.append(_readings(client, book, clock, tick))
        store = client._storage
        if not store or store.load_all() != client._states or store.load_all_yearly_rings() != client._yearly:
            raise ValueError("The live and stored histories differ")
        years = [[astuple(r) for r in yr.values()] for _, yr in sorted(client._yearly.items())]
        events = [
            tuple(row)
            for row in store._connection.execute(
                "SELECT generation,step,kind,seed,version FROM life_event "
                "ORDER BY guild_id,generation,step,kind"
            )
        ]
        calls = book.calls - initial_calls
        cache = client._cache
        result = dict(
            minutes=hours * 60,
            saved=saved,
            inputs=[v["body"] for v in initial["images"]],
            nodes=[len(p.nodes) for p, _ in plants],
            final=[v["body"] for v in readings[-1]["images"]],
            portraits=[v["inputs"] for v in readings],
            samples=[v["samples"] for v in readings],
            years=years,
            events=flow.digest(events).hex(),
            images=[v["images"] for v in readings],
            biology_ms=[r["biology_ms"] for r in rounds],
            through_delivery_ms=[r["combined_ms"] for r in rounds],
            rounds=rounds,
            calls=dict(uploads=calls["png"], edits=calls["edits"], bytes=calls["bytes"]),
            animations=calls["gif"],
            renders=cache.misses,
            hits=cache.hits,
            shared=cache.shared,
            cached_bytes=cache.size,
        )
    if clearwater.verify(path, key.read_bytes()) != (16, 0):
        raise ValueError("Incomplete history")
    return result


def upgrade_inputs(plants: Population) -> list[tuple[s.Structure, float]]:
    """One old singular panel on a still closed seed. Keep the two oldest trees for rings."""
    if len(plants) != 16 or plants[0][1] != 0 or not s.is_germ(plants[0][0]):
        raise ValueError("Expected the Jadeweave population starting with a dry seed")
    seed, water = plants[0]
    aged = s.grow(seed, s.genome_from_seed(seed.seed), water, 24)
    return [(aged, water), *plants[1:]]


async def _conditions(client: bot.EpiphyteClient, book: Messages, clock: Clock) -> dict[str, int]:
    """Exercise each receipt under a full cache, TTL expiry, eviction and a cold cache."""
    await receipts.prime(client, clock)
    cache = client._cache
    keys = set(cache.entries)
    if len(keys) != 16:
        raise ValueError("Expected sixteen independent message keys")
    counts = dict(same_quarter=await receipts.stable(client, book))
    deadline = max(stamp for stamp, _ in cache.entries.values()) + flow.TTL + 1
    with patch.object(flow, "time", SimpleNamespace(monotonic=lambda: deadline, sleep=time.sleep)):
        counts["expired"] = await receipts.stable(client, book)
    for i in range(flow.MAX_CACHE):
        await client._render_bytes(s.germinate(1000 + i), 0.6)
    if keys.intersection(cache.entries) or cache.size > flow.MAX_BYTES:
        raise ValueError("Failed to evict the earlier keys")
    counts["evicted"] = await receipts.stable(client, book)
    client._cache = flow.RenderCache()
    counts["empty"] = await receipts.stable(client, book)
    return counts


async def transition(root: Path, step: str, plants: Population) -> Report:
    """One real process per stage. The first is Vesper. Updates share only the stopped fixture."""
    clock, book = Clock(), Messages()
    remote = root / "synthetic-endpoints.json"
    if step == "before":
        path, key = receipts.prepare(root, upgrade_inputs(plants), clock, annual=2)
    elif step in ("after", "restart"):
        path, key = root / "population.db", root / "synthetic.key"
    else:
        raise ValueError("Unknown transition")
    async with session(path, key, clock, book) as client:
        if step != "before":
            old = json.loads(remote.read_text())
            book.current.update(receipts.restore_remote(client, old["remote"]).current)
        start = time.perf_counter_ns()
        await publish(client, verify=True)
        elapsed = (time.perf_counter_ns() - start) / 1e6
        cache = client._cache
        rows = receipts.views(client, book, clock)
        result: Report = dict(
            rows=[asdict(row) for row in rows],
            renders=cache.misses,
            calls=dict(book.calls),
            ms=elapsed,
            projection_counts=dict(Counter(row.projection for row in rows)),
        )
        if step != "before":
            previous = [receipts.View(**row) for row in old["rows"]]
            result["actions"] = receipts.account(previous, rows, book.calls, cache.misses)
            if book.calls["fetches"] != len(plants):
                raise ValueError("Incomplete reconciliation")
        if step == "after":
            result["saved"] = await _conditions(client, book, clock)
        else:
            result["saved"] = {step: await receipts.stable(client, book)}
        if not all(n == 48 for n in result["saved"].values()):
            raise ValueError("Expected forty-eight skips per condition")
        packet = dict(rows=result["rows"], remote=receipts.record_remote(client, book))
        if step != "restart":
            remote.write_text(json.dumps(packet, allow_nan=False))
    return result
