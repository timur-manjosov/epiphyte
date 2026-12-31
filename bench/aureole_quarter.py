"""Measure an ordinary refresh across April 1 with all three projections.

    python bench/aureole_quarter.py

No biological clock runs in this experiment. Only the civil clock moves.
"""

from __future__ import annotations

import asyncio
import datetime
import json
import os
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jadeweave_delivery import Endpoint, ms, population

import bot
import clearwater
import flow
import identity
import render
import storage


async def measure(folder: Path) -> dict[str, Any]:
    """Record the byte cache and mock transport for an unchanged synthetic population."""
    path = folder / "quarter.db"
    key = folder / "synthetic.key"
    key.touch(mode=0o600, exist_ok=False)
    key.write_bytes(bytes(range(32)))
    wall = datetime.datetime(2027, 4, 1, tzinfo=datetime.UTC).timestamp() - 2
    plants = population()
    with closing(storage.Storage(str(path))) as store:
        for i, (plant, m) in enumerate(plants, 1):
            store.save(storage.GuildState(i, plant, m, wall, 1000 + i, None))
        # One returning guild is still in the display window for 2027.
        with store._connection as db:
            db.executemany(
                "INSERT INTO yearly_ring VALUES(?,?,?,?,?)",
                ((16, 2026, 2600, 1820.0, 0), (16, 2027, 1, 0.7, 0)),
            )
    assert clearwater.upgrade(path, folder / "before", key.read_bytes()) == (16, 0)
    endpoint = Endpoint()
    endpoint.release.set()
    client = bot.EpiphyteClient()
    client._connection.user = SimpleNamespace(id=99)  # type: ignore[assignment]

    async def publish(n: int) -> dict[str, Any]:
        # Enter a visible session at this civil instant. No observation
        # time elapses within the sample, including across three repeats.
        for guild in client._states:
            client._pause(guild)
            client._resume(guild)
        client._cache.stop()
        client._cache = cache = flow.RenderCache()
        old = endpoint.calls.copy()
        timings = []
        for _ in range(n):
            start = time.perf_counter()
            for guild in client._states:
                client._request(guild)
            await client._outbox.join()
            timings.append(ms(start))
            assert not client._dirty and not client._retries
        delta = endpoint.calls - old
        assert cache.hits == cache.shared == 0
        assert delta["uploads"] == cache.misses
        return dict(
            wall_ms=timings,
            skipped=n * len(plants) - cache.misses,
            misses=cache.misses,
            uploads=delta["uploads"],
            edits=delta["edits"],
            bytes=delta["bytes"],
            retained=cache.size,
        )

    def exposed(domain: str) -> list[int]:
        return sorted(
            g
            for g, state in client._states.items()
            if render.projection(state.structure, client._cross_section(g, wall)) == domain
        )

    synthetic = SimpleNamespace(time=lambda: wall, monotonic=time.monotonic)
    with (
        patch.dict(os.environ, {identity.KEY_ENV: str(key)}),
        patch.object(bot, "time", synthetic),
        patch.object(client, "_text_channel", AsyncMock(side_effect=endpoint.channel)),
    ):
        client._open_storage(str(path))
        try:
            for guild in client._states:
                await client._connect(guild)
            client._online = True
            initial = await publish(1)
            assert initial["misses"] == 16
            states = client._states.copy()
            prior = client._receipts.copy()
            seeds, rings = exposed(render.FIRSTLIGHT), exposed(render.RINGS)
            wall += 1
            same = await publish(3)
            assert prior == client._receipts
            wall += 1
            boundary = await publish(1)
            updated = client._receipts.copy()
            replaced = sorted(g for g in prior if prior[g].image != updated[g].image)
            assert replaced == sorted(g for g in prior if prior[g].content != updated[g].content)
            assert replaced == sorted(set(states) - set(rings + seeds))
            assert all((prior[g].panel, prior[g].alt) == (updated[g].panel, updated[g].alt) for g in prior)
            wall += 1
            after = await publish(3)
            assert updated == client._receipts and states == client._states
            assert same["skipped"] == after["skipped"] == 48
        finally:
            await client.close()
    assert client.shutdown_failure() is None
    assert clearwater.verify(path, key.read_bytes()) == (16, 0)
    return dict(
        firstlight=seeds,
        rings=rings,
        replaced=replaced,
        initial=initial,
        same=same,
        boundary=boundary,
        after=after,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("The benchmark requires its checks")
    with tempfile.TemporaryDirectory() as work:
        print(json.dumps(asyncio.run(measure(Path(work))), indent=2))
