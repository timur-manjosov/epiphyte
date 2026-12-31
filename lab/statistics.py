"""Paired experimental summaries. The experimental unit is a fresh process pair.

Pass one *whole* sequence per block, pairing like for like within each
sequence. Variable numbers of loop ticks are not pairs. Describe all wake
samples separately and compare paired per-round lag summaries instead.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from itertools import chain
from statistics import median
from typing import TypedDict

Pair = tuple[float, float]
Block = Sequence[Pair]
_RESAMPLES = 4096


class Sample(TypedDict):
    """Nearest-rank upper percentiles and strict threshold counts."""

    n: int
    median: float
    p95: float | None
    p99: float | None
    max: float
    above: dict[str, int]


class Contrast(TypedDict):
    """Changes of marginal statistics together with medians of paired changes."""

    before: Sample
    after: Sample
    median_ms: float
    median_pct: float | None
    p95_ms: float | None
    p95_pct: float | None
    paired_ms: float
    paired_pct: float | None


class Comparison(Contrast):
    """Each interval has a low and high endpoint in the units of its named contrast."""

    blocks: int
    per_block: list[Contrast]
    intervals: dict[str, list[float]] | None


def _rank(ordered: Sequence[float], percentile: int) -> float:
    return ordered[(len(ordered) * percentile - 1) // 100]


def describe(values: Sequence[float], limits: Sequence[float] = ()) -> Sample:
    """Describe every reading. Do not silently drop non-finite, slow or failed rows."""
    if not values or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("Expected finite non-negative measurements")
    ordered = sorted(values)
    n = len(ordered)
    return Sample(
        n=n,
        median=median(ordered),
        p95=_rank(ordered, 95) if n >= 20 else None,
        p99=_rank(ordered, 99) if n >= 100 else None,
        max=ordered[-1],
        above={str(k): sum(v > k for v in ordered) for k in limits},
    )


def _contrast(pairs: Block, limits: Sequence[float]) -> Contrast:
    a = describe([a for a, _ in pairs], limits)
    b = describe([b for _, b in pairs], limits)
    x, y = a["median"], b["median"]
    u, v = a["p95"], b["p95"]
    return Contrast(
        before=a,
        after=b,
        median_ms=y - x,
        median_pct=100 * (y - x) / x if x else None,
        p95_ms=v - u if u is not None and v is not None else None,
        p95_pct=100 * (v - u) / u if u and v is not None else None,
        paired_ms=median([new - old for old, new in pairs]),
        paired_pct=median([100 * (new - old) / old for old, new in pairs])
        if all(old for old, _ in pairs)
        else None,
    )


def _intervals(blocks: Sequence[Block], tail: bool) -> dict[str, list[float]]:
    # Keep both arms, every burst and original order together when
    # resampling. These descriptive intervals do not model future hosts.
    rng = random.Random("lucent:process-pairs:1")
    samples: dict[str, list[float]] = {"median_ms": [], "paired_ms": []}
    if tail:
        samples["p95_ms"] = []
    for _ in range(_RESAMPLES):
        batch = list(chain.from_iterable(rng.choices(blocks, k=len(blocks))))
        left = sorted(a for a, _ in batch)
        right = sorted(b for _, b in batch)
        samples["median_ms"].append(median(right) - median(left))
        samples["paired_ms"].append(median([b - a for a, b in batch]))
        if tail:
            samples["p95_ms"].append(_rank(right, 95) - _rank(left, 95))
    result = {}
    for name, values in samples.items():
        values.sort()
        result[name] = [values[math.ceil(q * _RESAMPLES) - 1] for q in (0.025, 0.975)]
    return result


def compare(blocks: Sequence[Block], limits: Sequence[float] = ()) -> Comparison:
    """Summarise milliseconds. Add 95% block-bootstrap intervals from eight blocks."""
    per_block = [_contrast(block, limits) for block in blocks]
    combined = _contrast(list(chain.from_iterable(blocks)), limits)
    return Comparison(
        **combined,
        blocks=len(blocks),
        per_block=per_block,
        intervals=_intervals(blocks, combined["p95_ms"] is not None) if len(blocks) >= 8 else None,
    )
