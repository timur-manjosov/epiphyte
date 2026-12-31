"""Comparisons for event rounds. A pair of interpreters remains the resampling unit."""

from __future__ import annotations

from collections.abc import Sequence

from lab.control import Report
from lab.loads import Load
from lab.statistics import compare, describe
from lab.windows import LIMITS

_BURST = ("entry_ms", "scheduled_ms", "callback_ms", "confirmed_ms", "done_ms")


def check(load: Load, row: Report) -> None:
    """Refuse a faster run due to missing work, including missing responses or wakes."""
    if (
        row["workers"] != 2
        or row["answers"] != load.readers
        or row["peak"] < load.stills + load.motion
        or len(row["images"]) != load.stills
        or row["misses"] != max(1, load.stills + load.warm) + load.tick
        or row["shared"] + row["hits"] != load.readers - int(not load.stills and not load.warm)
        or row["lag"] != describe(row["wakes_ms"], LIMITS)
        or bool(row["writer"]) != load.tick
        or bool(row["animation"]) != load.motion
    ):
        raise ValueError("Incomplete load")
    if load.readers:
        if load.stills and not load.warm and row["response"] != row["images"][0]:
            raise ValueError("Readers did not receive the shared still")
        for key in _BURST:
            if len(row[key]) != load.readers:
                raise ValueError("Incomplete set of answers")
        for entry, ack, callback, confirmed, done in zip(*(row[key] for key in _BURST), strict=True):
            if not 0 <= entry <= ack <= confirmed <= done or abs(ack - entry - callback) > 1e-6:
                raise ValueError("Contradictory clock boundaries")


def _samples(row: Report) -> dict[str, list[float]]:
    samples = {key: row[key] for key in _BURST if row.get(key)}
    for key in ("wall_ms", "cpu_ms"):
        if key in row:
            samples[key] = [row[key]]
    for key in ("p95", "p99", "max"):
        if row["lag"][key] is not None:
            samples[f"round_{key}_ms"] = [row["lag"][key]]
    if row["animation"]:
        samples.update({k: [v] for k, v in row["animation"].items() if k.endswith("_ms")})
    return samples


def summary(blocks: Sequence[Report]) -> Report:
    """Pool unpaired wake samples, compare paired round statistics and like-for-like bursts."""
    arms = ("before", "after")
    first = blocks[0]["before"][0]
    keys = ("body", "water", "misses", "writer", "answers", "motion_input")
    length = len(blocks[0]["before"])
    pool: dict[str, list[float]] = {arm: [] for arm in arms}
    verdicts: dict[str, list[str]] = {arm: [] for arm in arms}
    complete = set(_samples(first))
    by_block = []
    for group in blocks:
        samples: dict[str, list[dict[str, list[float]]]] = {arm: [] for arm in arms}
        for arm in arms:
            if len(group[arm]) != length:
                raise ValueError("Unequal experiment size")
            for row in group[arm]:
                if any(first.get(k) != row.get(k) for k in keys):
                    raise ValueError("Drift in inputs or outstanding work")
                pool[arm].extend(row["wakes_ms"])
                if row["animation"]:
                    verdicts[arm].append(row["animation"]["result"])
                sample = _samples(row)
                complete.intersection_update(sample)
                samples[arm].append(sample)
        by_block.append(samples)
    comparisons = {}
    for key in sorted(complete):
        # A few short rounds may have too few wakes for p99 or even
        # p95. Never compare a subset selected by the observed duration.
        pairs = [
            [
                (a, b)
                for before, after in zip(record["before"], record["after"], strict=True)
                for a, b in zip(before[key], after[key], strict=True)
            ]
            for record in by_block
        ]
        limits: Sequence[float] = ()
        if key == "scheduled_ms":
            limits = (10, *LIMITS)
        elif key.startswith("round_"):
            limits = LIMITS
        elif key in ("finish_ms", "wait_ms", "worker_ms"):
            limits = (1000, 1500, 2000, 3000)
        comparisons[key] = compare(pairs, limits)
    return dict(
        pooled={arm: describe(pool[arm], LIMITS) for arm in arms},
        comparisons=comparisons,
        verdicts=verdicts,
    )
