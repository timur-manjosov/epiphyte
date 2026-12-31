"""Measurement harness for the quality pass (not collected by pytest).

Usage, from the repository root::

    python bench/bench.py LABEL            # writes bench/results/LABEL.json

Everything runs against synthetic plants grown by the real :mod:`structure`
code, sized after the production distribution observed on 2026-10-20 (node
counts by guild index, no identifiers), plus two projections of a single
plant at one and two years. The Discord layer is replaced by mocks, so the
numbers are this process's own CPU and I/O cost, not network latency.

Measured:

* ``by_size`` — per body size: one growth step, serialise + dump, load +
  deserialise, render, and the stored blob size.
* ``plant_command`` — ``/plant`` for the largest production body: time until
  Discord would see the interaction acknowledged (``ack``), and until the
  snapshot is delivered (``done``), p50/p95 over repeated calls.
* ``loop_lag`` — how late a 1 ms ticker on the event loop wakes up while a
  render of the one-year body runs in the default executor, p50/p95/max.
* ``tick`` — one metabolic tick over the production distribution: wall time,
  database calls (excluding SELECT and PRAGMA), successful commits and
  Discord calls. Count executemany as one call and include explicit BEGIN.
  These are application counters. They cannot measure physical WAL syncs.
* ``message`` — the same database counters per watered message.
* ``startup`` — ``load_all*`` time and resident memory (``VmRSS``) in a fresh
  subprocess holding the production distribution.
"""

from __future__ import annotations

import asyncio
import json
import os
import resource
import statistics
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import bot  # noqa: E402
import flow  # noqa: E402
import identity  # noqa: E402
import observation  # noqa: E402
import render  # noqa: E402
import storage  # noqa: E402
import structure  # noqa: E402

#: Node counts of the 16 production plants on 2026-10-20, by guild index.
PRODUCTION_NODES = (1, 5, 1, 2351, 11888, 1, 1, 1, 1385, 1, 1, 4014, 1, 1, 231, 137)
#: Body sizes measured individually: the production range plus 1 y and 2 y projections.
SIZES = (137, 1385, 4014, 11888, 37762, 71472)
SEED = 0x5A5A_1234_ABCD_0F0F & ((1 << 63) - 1)


def _percentiles(samples: list[float]) -> dict[str, float]:
    """p50, p95 and max of ``samples`` in milliseconds, rounded."""
    ordered = sorted(samples)
    p95 = ordered[min(len(ordered) - 1, round(0.95 * (len(ordered) - 1)))]
    return {
        "p50_ms": round(statistics.median(ordered) * 1000, 2),
        "p95_ms": round(p95 * 1000, 2),
        "max_ms": round(ordered[-1] * 1000, 2),
    }


def plant_of_size(nodes: int, seed: int = SEED) -> structure.Structure:
    """Grow a plant at a healthy, constant moisture until it has at least ``nodes`` nodes."""
    genome = structure.genome_from_seed(seed)
    plant = structure.germinate(seed)
    while len(plant.nodes) < nodes:
        plant = structure.grow(plant, genome, 0.7, 24, 0.8, 0.5, 0.5, 0.5)
    return plant


def _timed(fn: Any, repeat: int) -> float:
    """Mean wall time of ``fn()`` over ``repeat`` calls, in milliseconds."""
    start = time.perf_counter()
    for _ in range(repeat):
        fn()
    return round((time.perf_counter() - start) / repeat * 1000, 2)


def by_size() -> list[dict[str, Any]]:
    """Measure validation, digest, growth, codec and drawing at each body size."""
    rows = []
    for size in SIZES:
        plant = plant_of_size(size)
        genome = structure.genome_from_seed(plant.seed)
        blob = json.dumps(structure.serialize(plant))
        repeat = 5 if size < 20000 else 2
        rows.append(
            {
                "nodes": len(plant.nodes),
                "ticks": plant.step_count,
                "blob_mb": round(len(blob) / 1e6, 2),
                "grow_ms": _timed(lambda p=plant, g=genome: structure.grow(p, g, 0.7, 1), repeat),
                "validation_ms": _timed(lambda p=plant: structure.validate(p), repeat),
                "fingerprint_ms": _timed(lambda p=plant: flow.fingerprint(p, 0.7, 0.0, (), False), repeat),
                "serialize_ms": _timed(lambda p=plant: json.dumps(structure.serialize(p)), repeat),
                "deserialize_ms": _timed(lambda b=blob: structure.deserialize(json.loads(b)), repeat),
                "render_ms": _timed(lambda p=plant, g=genome: render.render(p, 0.7, g, 0.0, False), repeat),
            }
        )
        print(f"  size {rows[-1]}", flush=True)
    return rows


class _CountingStorage(storage.Storage):
    """Keep the original SQL call convention and count completed transactions."""

    statements = 0
    commits = 0

    def __init__(
        self,
        path: str = storage.DEFAULT_DB_PATH,
        *,
        readonly: bool = False,
        existing_key: bytes | None = None,
    ) -> None:
        super().__init__(path, readonly=readonly, existing_key=existing_key)
        raw = self._connection

        class _Proxy:
            def __getattr__(self, name: str) -> Any:
                return getattr(raw, name)

            def __enter__(self) -> Any:  # ``with connection:`` transactions
                raw.__enter__()
                return self

            def __exit__(self, *exc: Any) -> Any:
                committing = raw.in_transaction and exc[0] is None
                result = raw.__exit__(*exc)
                if committing:
                    _CountingStorage.commits += 1
                return result

            def commit(self) -> None:
                committing = raw.in_transaction
                raw.commit()
                if committing:
                    _CountingStorage.commits += 1

            def execute(self, *args: Any) -> Any:
                if not str(args[0]).lstrip().upper().startswith(("SELECT", "PRAGMA")):
                    _CountingStorage.statements += 1
                return raw.execute(*args)

            def executemany(self, *args: Any) -> Any:
                _CountingStorage.statements += 1
                return raw.executemany(*args)

        self._connection = _Proxy()  # type: ignore[assignment]


@contextmanager
def _client_with(
    db_path: str, node_counts: tuple[int, ...]
) -> Iterator[tuple[bot.EpiphyteClient, MagicMock]]:
    """A client wired to a fresh database holding one plant per entry of ``node_counts``."""
    client = bot.EpiphyteClient()
    client._storage_path = db_path
    channel = MagicMock()
    channel.get_partial_message.return_value.edit = AsyncMock()
    channel.get_partial_message.return_value.delete = AsyncMock()
    channel.send = AsyncMock(return_value=MagicMock(id=999))
    client._text_channel = AsyncMock(return_value=channel)  # type: ignore[method-assign]
    now = time.time()
    plants: dict[int, structure.Structure] = {}
    with closing(storage.Storage(db_path)) as store:
        for index, nodes in enumerate(node_counts, start=1):
            plant = plants.setdefault(nodes, plant_of_size(nodes, SEED + nodes))
            state = storage.GuildState(index, plant, 0.6, now, 100 + index, 200 + index)
            store.save(state)
        store.capture_baseline(now)
        store.commission(identity.read_key())
    client._open_storage(db_path)
    try:
        yield client, channel
    finally:
        for guild_storage in client._guild_storages.values():
            guild_storage.close()
        if client._storage is not None:
            client._storage.close()


def _api_calls(channel: MagicMock) -> int:
    """Discord calls made on the mocked channel so far."""
    message = channel.get_partial_message.return_value
    return int(message.edit.await_count + message.delete.await_count + channel.send.await_count)


def tick_and_message(workdir: str) -> dict[str, Any]:
    """One metabolic tick over the production distribution, and one watering."""
    with (
        patch.object(storage, "Storage", _CountingStorage),
        _client_with(os.path.join(workdir, "tick.db"), PRODUCTION_NODES) as (client, channel),
    ):
        # Synthetic last minute before an observed tick. Exclude preparation and delivery.
        now = time.time()
        for guild, state in client._states.items():
            clock = observation.Clock(now, 3540)
            store = client._guild_storage(guild)
            assert store is not None
            with store._connection as db:
                db.execute("UPDATE observation SET wall=?,elapsed=3540 WHERE guild_id=?", (now, guild))
            client._states[guild] = replace(state, clock=clock)
            client._boundaries[guild] = observation.Boundary(now - 60, time.monotonic() - 60)
            client._last_sweep[guild] = now
        requests: list[int] = []
        _CountingStorage.statements = 0
        _CountingStorage.commits = 0
        start = time.perf_counter()
        with patch.object(client, "_request", requests.append):
            asyncio.run(client.metabolic_tick())
        tick_s = time.perf_counter() - start
        assert len(requests) == len(PRODUCTION_NODES)
        assert all(state.clock and state.clock.ticks == 1 for state in client._states.values())
        tick = {
            "guilds": len(PRODUCTION_NODES),
            "wall_ms": round(tick_s * 1000, 1),
            "db_statements": _CountingStorage.statements,
            "db_commits": _CountingStorage.commits,
            "discord_calls": _api_calls(channel),
        }
        _CountingStorage.statements = 0
        _CountingStorage.commits = 0
        asyncio.run(client.water_plant(5, 4242, time.time(), message=55))
        message = {"db_statements": _CountingStorage.statements, "db_commits": _CountingStorage.commits}
    return {"tick": tick, "message": message}


def plant_command(workdir: str, repeat: int = 15) -> dict[str, Any]:
    """Ack and completion latency of ``/plant`` for the largest production body."""
    with (
        _client_with(os.path.join(workdir, "plant.db"), (max(PRODUCTION_NODES),)) as (client, _),
        patch.object(client, "living_message_needs_reanchor", return_value=False),
        patch.object(bot, "client", client),
    ):
        return _measure_private_snapshots(repeat)


def _measure_private_snapshots(repeat: int) -> dict[str, Any]:
    # The callback bypasses the command tree, and with it the per-user cooldown.
    command = bot.plant.callback
    acks: list[float] = []
    dones: list[float] = []
    for _ in range(repeat):
        marks: dict[str, float] = {}

        def mark(name: str, marks: dict[str, float] = marks) -> Any:
            async def record(*_args: Any, **_kwargs: Any) -> None:
                marks.setdefault(name, time.perf_counter())

            return record

        interaction = MagicMock()
        interaction.guild_id = 1
        interaction.user.id = 42
        interaction.response.defer = AsyncMock(side_effect=mark("ack"))
        interaction.response.send_message = AsyncMock(side_effect=mark("ack"))
        interaction.followup.send = AsyncMock(side_effect=mark("followup"), return_value=MagicMock())
        interaction.original_response = AsyncMock(return_value=MagicMock())
        start = time.perf_counter()
        asyncio.run(command(interaction))  # type: ignore[call-arg]
        end = time.perf_counter()
        interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
        interaction.followup.send.assert_awaited_once()
        reply = interaction.followup.send.await_args.kwargs
        assert reply["ephemeral"] and reply["file"].fp.read(8) == b"\x89PNG\r\n\x1a\n"
        assert marks["ack"] <= marks["followup"] <= end
        acks.append(marks["ack"] - start)
        dones.append(end - start)
    return {"nodes": max(PRODUCTION_NODES), "ack": _percentiles(acks), "done": _percentiles(dones)}


def loop_lag(nodes: int = 37762) -> dict[str, Any]:
    """Event-loop wake-up lateness while one render runs in the default executor."""
    plant = plant_of_size(nodes)
    genome = structure.genome_from_seed(plant.seed)

    async def scenario() -> list[float]:
        lags: list[float] = []
        done = asyncio.Event()

        async def ticker() -> None:
            while not done.is_set():
                before = time.perf_counter()
                await asyncio.sleep(0.001)
                lags.append(time.perf_counter() - before - 0.001)

        task = asyncio.create_task(ticker())
        await asyncio.sleep(0.05)
        for _ in range(3):
            await asyncio.to_thread(render.render, plant, 0.7, genome, 0.0, False)
        done.set()
        await task
        return lags

    return {"nodes": len(plant.nodes), **_percentiles(asyncio.run(scenario()))}


_STARTUP_CHILD = """
import sys, time
sys.path.insert(0, {root!r})
import storage

def rss_kb():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1])

before = rss_kb()
start = time.perf_counter()
s = storage.Storage({db!r})
loaded = (s.start(bytes(range(32))), s.load_all_author_presence(), s.load_all_daily_activity(),
          s.load_all_reactor_presence(), s.load_all_thread_activity(),
          s.load_all_voice_presence(), s.load_all_yearly_rings())
elapsed = time.perf_counter() - start
print(elapsed, before, rss_kb())
"""


def startup(workdir: str) -> dict[str, Any]:
    """Load time and resident memory of a fresh process opening the production distribution."""
    db = os.path.join(workdir, "startup.db")
    with _client_with(db, PRODUCTION_NODES):
        pass  # The child must reopen the commissioned file on its own.
    out = subprocess.run(
        [sys.executable, "-c", _STARTUP_CHILD.format(root=str(ROOT), db=db)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    elapsed, rss_before_kb, rss_after_kb = float(out[0]), int(out[1]), int(out[2])
    return {
        "load_ms": round(elapsed * 1000, 1),
        "rss_after_load_mb": round(rss_after_kb / 1024, 1),
        "rss_growth_mb": round((rss_after_kb - rss_before_kb) / 1024, 1),
    }


def main() -> None:
    """Run every measurement and write ``bench/results/<label>.json``."""
    label = sys.argv[1] if len(sys.argv) > 1 else "scratch"
    results: dict[str, Any] = {
        "label": label,
        "python": sys.version.split()[0],
        "cpu": next(
            (
                line.split(":", 1)[1].strip()
                for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")
            ),
            "unknown",
        ),
    }
    with tempfile.TemporaryDirectory() as workdir:
        key = Path(workdir) / "bench.key"
        key.touch(mode=0o600)
        key.write_bytes(bytes(range(32)))  # synthetic only
        os.environ[identity.KEY_ENV] = str(key)
        print("by_size", flush=True)
        results["by_size"] = by_size()
        print("tick/message", flush=True)
        results.update(tick_and_message(workdir))
        print("plant_command", flush=True)
        results["plant_command"] = plant_command(workdir)
        print("loop_lag", flush=True)
        results["loop_lag"] = loop_lag()
        print("startup", flush=True)
        results["startup"] = startup(workdir)
    results["bench_peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    out = ROOT / "bench" / "results" / f"{label}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "by_size"}, indent=2))


if __name__ == "__main__":
    main()
