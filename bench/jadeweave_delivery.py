"""An identical offline population for this branch and the Clearwater base.

Copy this file alone into the earlier bench directory to compare public routes.
Use disposable synthetic identities and the pre-existing in-memory channel mock.
"""

from __future__ import annotations

import asyncio
import json
import os
import statistics
import sys
import tempfile
import time
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clearwater_cost import Endpoint, ms

import bot
import clearwater
import flow
import identity
import observation
import storage
import structure as s

STANDARD = 0x5A5A_1234_ABCD_0F0F


def population() -> list[tuple[s.Structure, float]]:
    """Four closed seeds and twelve distinct grown states, including irreversible loss."""
    plants = [(s.germinate(i), 0.0 if i <= 2 else 1.0) for i in range(1, 5)]
    for seed, steps, m, warmth in (
        (1, 2, 1.0, 0.5),
        (1, 10, 1.0, 0.5),
        (42, 18, 0.87, 0.5),
        ((1 << 63) - 1, 45, 1.0, 0.5),
        (STANDARD, 96, 0.7, 0.5),
        (42, 100, 0.7, 0.5),
        (0x77C2_66C3_CEA0_6D2D, 144, 0.83, 0.24),
        (0x184B_D91F_F678_2684, 260, 0.83, 0.91),
        (STANDARD, 360, 0.7, 1.0),
        (STANDARD, 504, 0.7, 0.9),
        (STANDARD, 960, 0.7, 0.5),
        (STANDARD, 2688, 0.7, 0.5),
    ):
        g = s.genome_from_seed(seed)
        plant = s.grow(s.germinate(seed), g, m, steps, 0.8, 0.5, warmth)
        if seed == 42 and steps == 100:
            plant = s.grow(plant, g, 0, 6)
        assert not s.is_germ(plant)
        plants.append((plant, m))
    return plants


async def run(folder: Path) -> dict[str, Any]:
    """Publish, repeat the frozen states, then time observation and delivery separately."""
    path = folder / "mixed.db"
    plants = population()
    now = time.time()
    with closing(storage.Storage(str(path))) as store:
        for i, (p, m) in enumerate(plants, 1):
            store.save(storage.GuildState(i, p, m, now, i + 1000, None))
    assert clearwater.upgrade(path, folder / "before", identity.read_key()) == (16, 0)
    client = bot.EpiphyteClient()
    client._connection.user = SimpleNamespace(id=99)  # type: ignore[assignment]
    client._open_storage(str(path))
    endpoint = Endpoint()
    endpoint.release.set()
    result: dict[str, Any] = {
        "nodes": [len(p.nodes) for p, _ in plants],
        "inputs": [flow._body(p).hex() for p, _ in plants],
    }

    async def publish(items: list[int]) -> None:
        for guild in items:
            client._request(guild)
        await client._outbox.join()
        assert not client._dirty and not client._retries

    try:
        with patch.object(client, "_text_channel", AsyncMock(side_effect=endpoint.channel)):
            guilds = list(client._states)
            for guild in guilds:
                await client._connect(guild)
            # Activate every public route. Keep the first presentation
            # instant fixed across cold, empty-cache and repeated requests.
            # Only the civil clock is fixed. Cache and elapsed timers run.
            client._online = True
            frozen = SimpleNamespace(time=lambda: now, monotonic=bot.time.monotonic)
            with patch.object(bot, "time", frozen):
                for guild in guilds:
                    client._resume(guild)
                t = time.perf_counter()
                await publish(guilds)
                result.update(
                    initial_ms=ms(t), initial_calls=dict(endpoint.calls), initial_renders=client._cache.misses
                )
                assert len(endpoint.done) == 16 and endpoint.calls["uploads"] == 16
                occupied = client._cache.size
                client._cache = flow.RenderCache()
                calls = endpoint.calls.copy()
                unchanged = []
                for _ in range(3):
                    t = time.perf_counter()
                    await publish(guilds)
                    unchanged.append(ms(t))
                assert calls == endpoint.calls and client._cache.misses == client._cache.hits == 0
                result.update(
                    repeated_ms=unchanged,
                    saved=3 * len(guilds),
                    saved_grown=3 * 12,
                    repeats=dict(endpoint.calls - calls),
                    cache_before_clear=occupied,
                )
            bio, combined = [], []
            assert client._storage
            for _ in range(3):
                now = time.time()
                # Same 60-second checkpoint staging as clearwater_cost.py.
                with client._storage._connection as db:
                    db.execute("UPDATE observation SET elapsed=(ticks+1)*3600-60,wall=?", (now,))
                for g, state in client._states.items():
                    c = state.clock
                    assert c
                    c = replace(c, elapsed=(c.ticks + 1) * 3600 - 60, wall=now)
                    client._states[g] = replace(state, clock=c)
                    client._boundaries[g] = observation.Boundary(now - 60, time.monotonic() - 60)
                    client._last_sweep[g] = now
                requests: list[int] = []
                t = time.perf_counter()
                with patch.object(client, "_request", requests.append):
                    await client.metabolic_tick()
                bio.append(ms(t))
                assert sorted(requests) == sorted(guilds)
                await publish(requests)
                combined.append(ms(t))
            result.update(
                biology_ms=bio,
                through_delivery_ms=combined,
                medians=[statistics.median(v) for v in (bio, combined, unchanged)],
                calls=dict(endpoint.calls - calls),
                renders=client._cache.misses,
                hits=client._cache.hits,
                shared=client._cache.shared,
                cached_bytes=client._cache.size,
                final=[flow._body(p.structure).hex() for p in client._states.values()],
            )
    finally:
        await client.close()
    assert client.shutdown_failure() is None
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        path = root / "synthetic.key"
        path.touch(mode=0o600)
        path.write_bytes(bytes(range(32)))
        os.environ[identity.KEY_ENV] = str(path)
        print(json.dumps(asyncio.run(run(root)), indent=2))
