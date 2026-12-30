"""Measure Firstlight persistence, one isolated process per synthetic body size.

Run from the root with e.g. python bench/continuity.py 11888. No real files
are accepted. Timings are wall milliseconds, sizes are bytes, RSS is Linux KiB.
"""

from __future__ import annotations

import json
import resource
import statistics
import sys
import tempfile
import time
from contextlib import closing
from dataclasses import replace
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))

import baseline
import history
import storage
import structure
from bench import plant_of_size

NOW = 1_782_864_000.0


def _rss() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _journal(store: storage.Storage) -> dict[str, float]:
    """Isolate a v1 event insert inside a transaction, excluding the existing commit."""
    plant = structure.germinate(42)
    timings = []
    with store._connection as db:
        db.execute("BEGIN")
        for i in range(1000):
            body = replace(plant, step_count=i)
            start = time.perf_counter_ns()
            history.record(db, 2, body, NOW, "tissue_loss", 1)
            timings.append((time.perf_counter_ns() - start) / 1000)
        db.rollback()
    return {"median_us": statistics.median(timings), "p95_us": sorted(timings)[949]}


def measure(target: int, folder: Path) -> dict[str, object]:
    """Compare a legacy file, its captured version, and one real succession."""
    path = folder / "test.db"
    body = plant_of_size(target)
    state = storage.GuildState(1, body, 0.6, NOW, None, None)
    with closing(storage.Storage(str(path))) as store:
        store.save(state)
        store.record_year_tick(1, 2026, 0.6, 0)
        # Reproduce pre-Firstlight schema even for a newly inserted single tip.
        with store._connection as db:
            db.execute("DROP TABLE plant_portrait")
            db.execute("DROP TABLE life_event")
        store.vacuum()
    original_size = path.stat().st_size
    peak = _rss()
    start = time.perf_counter()
    captured = baseline.capture(path, folder / "before.db")
    assert captured == (1, 0)
    assert baseline.verify(path) == (1, 0)
    elapsed = time.perf_counter() - start
    size = path.stat().st_size
    results: dict[str, object] = {
        "nodes": len(body.nodes),
        "original": original_size,
        "backup_capture_verify_ms": elapsed * 1000,
        "baseline_added": size - original_size,
        "rss_before_peak": peak,
        "rss_peak": _rss(),
    }
    with closing(storage.Storage(str(path))) as store:
        results["journal"] = _journal(store)
        results["portrait_bytes"] = store._connection.execute(
            "SELECT length(png) FROM plant_portrait"
        ).fetchone()[0]
        if len(body.nodes) == 1:
            return results
        # A synthetic last state for the cost experiment. No drought history is fabricated.
        dead = replace(
            body, nodes=tuple(replace(n, state=structure.NodeState.DEAD) for n in body.nodes), active_tips=()
        )
        with store._connection as db:
            db.execute("UPDATE plant_state SET structure=?", (json.dumps(structure.serialize(dead)),))
        child = replace(state, structure=structure.germinate_successor(dead), last_update=NOW + 3600)
        start = time.perf_counter()
        store.rebirth(child)
        results["succession_ms"] = (time.perf_counter() - start) * 1000
        results["succession_rss_peak"] = _rss()
        store.vacuum()
    results["added_after_succession_and_vacuum"] = path.stat().st_size - size
    assert baseline.verify(path) == (1, 0)
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        print(json.dumps(measure(int(sys.argv[1]), Path(work))))
