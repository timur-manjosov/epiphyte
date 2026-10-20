"""Event-loop lag while ``render.render`` runs in a worker thread: two versions, alternating.

Usage, from the repository root::

    git show 01ac108:render.py > /tmp/render_old.py
    python bench/compare_loop_lag.py /tmp/render_old.py 7

Each run renders the one-year synthetic body three times through
``asyncio.to_thread`` while a 1 ms ticker on the event loop records how late it
wakes up. Runs alternate between the given old render module and the current
one, so drift in the machine's state hits both equally. Prints, per version,
the median and the range across runs of each run's p50, p95 and maximum
lateness. A single run is not enough: on CPython the p50 is bimodal, sitting
either near zero or near the 5 ms GIL switch interval.
"""

from __future__ import annotations

import asyncio
import importlib.util
import statistics
import sys
import time
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))

import bench  # noqa: E402
import render  # noqa: E402
import structure  # noqa: E402

#: The one-year projection used throughout the bench.
BODY_NODES = 37762


def _load(path: str) -> ModuleType:
    """Import a render module from an arbitrary file under a private name."""
    spec = importlib.util.spec_from_file_location("render_compared", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def one_run(module: ModuleType, plant: structure.Structure) -> tuple[float, float, float]:
    """p50, p95 and max wake-up lateness (ms) of a 1 ms ticker during three renders."""
    genome = structure.genome_from_seed(plant.seed)

    async def scenario() -> list[float]:
        lags: list[float] = []
        done = asyncio.Event()

        async def ticker() -> None:
            while not done.is_set():
                before = time.perf_counter()
                await asyncio.sleep(0.001)
                lags.append((time.perf_counter() - before - 0.001) * 1000)

        task = asyncio.create_task(ticker())
        await asyncio.sleep(0.05)
        for _ in range(3):
            await asyncio.to_thread(module.render, plant, 0.7, genome, 0.0, False)
        done.set()
        await task
        return lags

    lags = sorted(asyncio.run(scenario()))
    return statistics.median(lags), lags[round(0.95 * (len(lags) - 1))], lags[-1]


def main() -> None:
    """Alternate the two versions and print the per-statistic medians and ranges."""
    old_path, runs = sys.argv[1], int(sys.argv[2])
    versions = {"old": _load(old_path), "current": render}
    plant = bench.plant_of_size(BODY_NODES)
    results: dict[str, list[tuple[float, float, float]]] = {name: [] for name in versions}
    for _ in range(runs):
        for name, module in versions.items():
            results[name].append(one_run(module, plant))
    print(f"Python {sys.version.split()[0]}, {runs} alternating runs, {BODY_NODES} nodes")
    for name, rows in results.items():
        for index, label in enumerate(("p50", "p95", "max")):
            values = [row[index] for row in rows]
            print(
                f"{name:8s} {label}: median {statistics.median(values):6.2f} ms, "
                f"range {min(values):6.2f}-{max(values):6.2f}"
            )


if __name__ == "__main__":
    main()
