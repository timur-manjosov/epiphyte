"""Token-free end-to-end trials with disposable databases. Run once per population.

    python bench/clearwater_cost.py 16
    python bench/clearwater_cost.py 100
    python bench/clearwater_cost.py 1000

The small population uses real distinct paintings. Larger runs isolate scheduler,
SQLite and queue costs with a constant mock PNG. No timing is a test threshold.
"""

from __future__ import annotations

import asyncio
import json
import os
import resource
import statistics
import sys
import tempfile
import time
from collections import Counter
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import discord

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bot
import clearwater
import flow
import identity
import observation
import storage
import structure

NOW = 1_767_225_600.0


def ms(start: float) -> float:
    return round(1000 * (time.perf_counter() - start), 2)


def stats(values: list[float]) -> dict[str, float]:
    data = sorted(values)
    return {f"p{p}": data[round((len(data) - 1) * p / 100)] for p in (50, 95, 99)} | {"max": max(data)}


def rss() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def setup(folder: Path, n: int, wet: bool) -> tuple[bot.EpiphyteClient, dict[str, Any]]:
    path = folder / ("wet.db" if wet else "dry.db")
    with closing(storage.Storage(str(path))) as store:
        for i in range(1, n + 1):
            store.save(storage.GuildState(i, structure.germinate(i), float(wet), NOW, 1000 + i, None))
        with store._connection as db:
            db.executemany(
                "INSERT INTO author_presence VALUES(?,?,?,?)",
                ((i, j, 0.5, NOW) for i in range(1, n + 1) for j in range(1, 11)),
            )
    before = path.stat().st_size
    start = time.perf_counter()
    assert clearwater.upgrade(path, path.with_suffix(".before"), identity.read_key()) == (n, 0)
    upgrade = ms(start)
    start = time.perf_counter()
    client = bot.EpiphyteClient()
    client._connection.user = SimpleNamespace(id=99)  # type: ignore[assignment]
    client._open_storage(str(path))
    loaded = ms(start)
    return client, dict(
        upgrade_ms=upgrade,
        start_ms=loaded,
        db_before=before,
        db_after=path.stat().st_size,
        startup_peak_kib=rss(),
        people=n * 10,
    )


class Endpoint:
    def __init__(self) -> None:
        self.calls: Counter[str] = Counter()
        self.blocked = asyncio.Event()
        self.release = asyncio.Event()
        self.done: set[int] = set()
        self.files: dict[int, SimpleNamespace] = {}

    def _upload(self, number: int, file: Any) -> None:
        self.calls["uploads"] += 1
        size = len(file.fp.getvalue())
        self.calls["bytes"] += size
        self.files[number] = SimpleNamespace(
            filename=file.filename, description=file.description, content_type="image/png", size=size
        )

    def channel(self, number: int) -> SimpleNamespace:
        def result(embed: discord.Embed) -> SimpleNamespace:
            return SimpleNamespace(
                id=number + 2000,
                author=SimpleNamespace(id=99),
                attachments=[self.files[number]],
                embeds=[embed],
            )

        async def send(**kwargs: Any) -> SimpleNamespace:
            if number == 1001 and not self.release.is_set():
                self.blocked.set()
                await self.release.wait()
            self._upload(number, kwargs["file"])
            self.done.add(number)
            return result(kwargs["embed"])

        async def edit(**kwargs: Any) -> SimpleNamespace:
            self.calls["edits"] += 1
            if "attachments" in kwargs:
                self._upload(number, kwargs["attachments"][0])
            self.done.add(number)
            return result(kwargs["embed"])

        return SimpleNamespace(send=send, get_partial_message=lambda _: SimpleNamespace(edit=edit))


async def snapshots(client: bot.EpiphyteClient) -> dict[str, Any]:
    bot.client = client
    callback: Any = bot.plant.callback
    ack: list[float] = []
    done: list[float] = []
    for _ in range(15):
        interaction = MagicMock(guild_id=1)
        interaction.response.defer = AsyncMock()
        interaction.followup.send = AsyncMock()
        start = time.perf_counter()
        interaction.response.defer.side_effect = lambda t=start, **kw: ack.append(ms(t))
        await callback(interaction)
        done.append(ms(start))
    return dict(
        ack_ms=stats(ack),
        cold_ms=done[0],
        warm_ms=stats(done[1:]),
        hits=client._cache.hits,
        misses=client._cache.misses,
        cache_bytes=client._cache.size,
    )


async def measure(folder: Path, n: int, wet: bool) -> dict[str, Any]:
    client, result = setup(folder, n, wet)
    if n == 16 and not wet:
        with patch.object(client, "living_message_needs_reanchor", lambda _: False):
            result["private"] = await snapshots(client)
        client._cache = flow.RenderCache()
    painter = patch.object(flow, "paint", (lambda *_: b"mock") if n > 16 else flow.paint)
    painter.start()
    endpoint = Endpoint()
    channels = patch.object(client, "_text_channel", AsyncMock(side_effect=endpoint.channel))
    channels.start()
    start = time.perf_counter()
    for guild in client._states:
        await client._connect(guild)
    result["connections_ms"] = ms(start)
    sql: Counter[str] = Counter()

    def trace(statement: str) -> None:
        if statement == "COMMIT":
            sql["commits"] += 1

    for store in client._guild_storages.values():
        store._connection.set_trace_callback(trace)

    def changes() -> int:
        return sum(s._connection.total_changes for s in client._guild_storages.values())

    start = time.perf_counter()
    running = True
    late: list[float] = []

    async def probe() -> None:
        while running:
            t = time.perf_counter()
            await asyncio.sleep(0.001)
            late.append(max(0, ms(t) - 1))

    watcher = asyncio.create_task(probe())
    # A slow send is held across a real scheduler pass on a different guild.
    client._online = True
    for guild in client._states:
        client._resume(guild)
        client._request(guild)
    await asyncio.wait_for(endpoint.blocked.wait(), 15)
    now = time.time()
    other = client._guild_storage(2)
    assert other is not None
    async with client._guild_db_lock(2):
        with other._connection as db:
            db.execute("UPDATE observation SET elapsed=3540,wall=? WHERE guild_id=2", (now,))
    client._states[2] = replace(client._states[2], clock=observation.Clock(now, 3540))
    client._boundaries[2] = observation.Boundary(now - 60, time.monotonic() - 60)
    t = time.perf_counter()
    await client.advance_life(2, now)
    result["independent_ms"] = ms(t)
    checkpoint = client._states[2].clock
    assert checkpoint and checkpoint.ticks == 1 and not endpoint.release.is_set()
    await asyncio.sleep(1)
    result["before_release"] = len(endpoint.done)
    endpoint.release.set()
    await client._outbox.join()
    assert len(endpoint.done) == n and not client._dirty and not client._retries
    result.update(
        initial_ms=ms(start),
        initial=dict(endpoint.calls),
        queue_peak=client._outbox.peak,
        initial_renders=client._cache.misses,
        initial_hits=client._cache.hits,
    )
    calls = endpoint.calls.copy()
    misses, hits = client._cache.misses, client._cache.hits
    durations: list[float] = []
    latencies: list[float] = []
    commits: list[int] = []
    writes: list[int] = []
    assert client._storage is not None
    request = client._request
    for _ in range(3):
        now = time.time()
        # Stage a last-minute checkpoint outside the measurement. Identity and
        # sample stay real. No unbounded catch-up or synthetic time in the bot.
        with client._storage._connection as db:
            db.execute("UPDATE observation SET elapsed=(ticks+1)*3600-60,wall=?", (now,))
        for g, state in client._states.items():
            c = state.clock
            assert c is not None
            c = replace(c, elapsed=(c.ticks + 1) * 3600 - 60, wall=now)
            client._states[g] = replace(state, clock=c)
            client._boundaries[g] = observation.Boundary(now - 60, time.monotonic() - 60)
            client._last_sweep[g] = now
        requests: list[int] = []
        first = changes()
        sql.clear()
        start = time.perf_counter()
        with patch.object(client, "_request", requests.append):
            await client.metabolic_tick()
        durations.append(ms(start))
        assert len(requests) == n
        commits.append(sql["commits"])
        writes.append(changes() - first)
        for g in requests:
            request(g)
        await client._outbox.join()
        assert not client._dirty and not client._retries
        latencies.append(ms(start))
    running = False
    await watcher
    counts = endpoint.calls - calls
    if not wet:
        assert client._cache.misses == misses and not counts["uploads"]
    result.update(
        ticks=n * 3,
        biological_ms=durations,
        median_ms=statistics.median(durations),
        commits=commits,
        row_changes=writes,
        through_delivery_ms=latencies,
        renders=client._cache.misses - misses,
        hits=client._cache.hits - hits,
        uploads=counts["uploads"],
        edits=counts["edits"],
        image_bytes=counts["bytes"],
        cache_bytes=client._cache.size,
        queue_peak=client._outbox.peak,
        pending_peak=client._cache.peak,
        lag_ms=stats(late),
        peak_kib=rss(),
        grown=sum(len(s.structure.nodes) > 1 for s in client._states.values()),
    )
    t = time.perf_counter()
    painter.stop()
    channels.stop()
    await client.close()
    result["close_ms"] = ms(t)
    result["clean"] = client.shutdown_failure() is None
    return result


if __name__ == "__main__":
    n = int(sys.argv[1])
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        path = root / "test.key"
        path.touch(mode=0o600)
        path.write_bytes(bytes(range(32)))  # synthetic only
        os.environ[identity.KEY_ENV] = str(path)
        print(
            json.dumps(
                {
                    mode: asyncio.run(measure(root, n, mode == "wet"))
                    for mode in (["dry", "wet"] if n == 16 else ["dry"])
                },
                indent=2,
            )
        )
