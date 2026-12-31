"""One bounded migration profile from two trusted historical exports, with no live inputs."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import aureole
import backup
import baseline
import clearwater
import render
from lab import (
    afterglow,
    commission,
    control,
    cuts,
    nord,
    offline,
    preservation,
    recovery,
    resumption,
    stress,
    variants,
)
from lab.control import Report
from lab.system import _values

_INPUTS = ("commit", "updated", "captured_at", "schema", "logical", "plants")


def compare(source: Report, restored: Report) -> None:
    """Compare old code, recipe and every logical row. File layout can change on restore."""
    for key in _INPUTS:
        if source[key] != restored[key]:
            raise ValueError(f"Different {key} after restoring Nord")
    if len(source["plants"]) != 16 or source["commit"] != nord.COMMIT:
        raise ValueError("Unexpected Nord population")


@contextmanager
def _timed(result: Report, label: str) -> Iterator[None]:
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    yield
    result[label] = dict(
        wall_ms=(time.perf_counter_ns() - start) / 1e6,
        parent_cpu_ms=(time.process_time_ns() - cpu) / 1e6,
        after=_values(Path("/proc/self/status"), "VmRSS", "VmHWM", "Threads"),
    )


def _population(tree: Path, root: Path, evidence: Report, runtime: Report) -> None:
    timing = runtime["timing"]
    with _timed(timing, "nord"):
        source = nord.launch(root, tree)
    path, fixture = root / nord.NAME, offline.key_file(root)
    previous = root / "cumulative" / "before.db"
    key = fixture.read_bytes()
    with _timed(timing, "inventory"):
        clearwater.expect(path, 16)
        untouched = backup.backup(path, root / "independent" / "original.db")
        initial = preservation.original(untouched, source)
        evidence["source"] = {k: source[k] for k in _INPUTS}
        runtime.update(nord_bytes=source["bytes"], nord_wal=source["wal"], independent=initial)
    with _timed(timing, "cumulative"):
        transcript = commission.observe(path, previous, fixture, 16, nord.CAPTURE)
        runtime.update(commission_ms=transcript.pop("elapsed_ms"), commissioned_bytes=path.stat().st_size)
        evidence["commission"] = transcript
    with _timed(timing, "comparison"):
        stamp = preservation.original(previous, source)
        migrated = preservation.migrated(previous, path, key, source)
        if set(migrated["identities"].values()) != {528}:
            raise ValueError("Unexpected identity cohort")
        evidence["firstlight"] = migrated
        runtime.update(original=stamp, original_bytes=previous.stat().st_size)
    with _timed(timing, "repeat"):
        unused = root / "unused.db"
        if clearwater.upgrade(path, unused, key) != (16, 0) or unused.exists():
            raise ValueError("Existing installation was not verify-only")
        if preservation.migrated(previous, path, key, source) != migrated:
            raise ValueError("Changed a commissioned baseline")
        saved = backup.backup(path, root / "commissioned.db")
        if clearwater.verify(saved, key) != (16, 0) or baseline.verify(saved) != (16, 0):
            raise ValueError("Unusable migration snapshot")
        evidence["before_observation"] = recovery.compare(path, saved)
    with _timed(timing, "rollback"), offline.work() as target:
        backup.backup(previous, target / nord.NAME)
        backup.verify(target / nord.NAME)
        old = nord.launch(target, tree, "restore")
        compare(source, old)
        evidence["reopened"] = nord.fingerprint({k: old[k] for k in _INPUTS})
        runtime.update(restored_bytes=old["bytes"], restored_wal=old["wal"])
    with _timed(timing, "resumption"):
        live = asyncio.run(resumption.exercise(path, fixture, migrated))
        if (
            live["projection"] != {render.FIRSTLIGHT: 8, render.RINGS: 2, aureole.VERSION: 6}
            or live["private"] != 32
            or sorted(r["bands"] for r in live["starts"][0]["private"]) != [0] * 14 + [1, 2]
            or any(r["bands"] for r in live["starts"][1]["private"])
        ):
            raise ValueError("Missing or unexpected annual view")
        runtime["recovery_ms"] = live["recovery"].pop("elapsed_ms")
        runtime["recovery_bytes"] = live["recovery"].pop("bytes")
        evidence["live"] = live
    if stamp != preservation.original(previous, source) or initial != preservation.original(
        untouched, source
    ):
        raise ValueError("Lost an original")


def run(tree: Path, base: Path) -> Report:
    """Run the cumulative path, explicit rollback, forward recovery and all fault cases."""
    tree, base = nord.pin(tree), control.vesper(base)
    evidence: Report = {}
    runtime: Report = {"timing": {}}
    with offline.work() as root:
        _population(tree, root, evidence, runtime)
    with offline.work() as small:
        cohort = nord.launch(small, tree, "sample")
        if cohort["plants"] != [evidence["source"]["plants"][i - 1] for i, _ in nord.cohort(True)]:
            raise ValueError("Different input on the interruption cohort")
        evidence["cohort"] = {k: cohort[k] for k in _INPUTS}
        with _timed(runtime["timing"], "interruptions"):
            raw = cuts.exercise(small / nord.NAME)
            cases = {
                name: stress.divide(row, ("at_exit", "after", "previous", "action", "checkpoint"))
                for name, row in raw.items()
            }
            evidence["interruptions"] = {k: r["evidence"] for k, r in cases.items()}
            runtime["interruptions"] = {k: r["observations"] for k, r in cases.items()}
        with _timed(runtime["timing"], "variants"):
            evidence["variants"] = variants.exercise(small / nord.NAME)
    with _timed(runtime["timing"], "vesper"):
        evidence["vesper"] = {edge: afterglow.transition(base, edge) for edge in afterglow.EDGES}
    return dict(evidence=evidence, observations=runtime)
