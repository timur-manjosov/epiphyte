"""Control selection, parity and distribution checks for local Lucent experiments.

Use trusted, separate git exports. The source pin detects an accidental
mixed or stale checkout. It cannot confer trust on an unknown directory.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

from lab.statistics import Comparison, compare, describe

VESPER = "d0a5eb0c495932c2fd0f464338ab13b962d8e6d5"
_SOURCE = "43d9952019b280657f17fbf16771694cb825f9ce3944e1ef5f6225680930dd34"
Report = dict[str, Any]
# Preserve both earlier Aureole lines and Lucent's stricter 300 ms aim.
LIMITS = {
    "first": (220, 350),
    "dense": (300, 350, 400),
    "236": (300, 400),
    "1449": (400, 550),
    "4112": (500, 700),
    "11926": (700, 1000),
    "37762": (1000, 1500),
    "71472": (1500, 2000),
}
_MEASURES = {
    "series": ("wall_ms", "cpu_ms", "warm_ms", "fingerprint_ms"),
    "parallel": ("wall_ms",),
    "cache": ("warm_ms", "identity_ms", "lookup_ms"),
    "profile": (),
}
_ORGANS = (
    "anatomy",
    "projection",
    "runs",
    "sections",
    "blade_geometry",
    "membrane",
    "wood_and_silver",
    "root_geometry",
    "petals",
    "nectar",
    "seed_heads",
    "coverage",
    "png",
)


def sources(tree: Path) -> str:
    """Hash all Python sources in a clean export, including the test fixtures."""
    check = hashlib.sha256()
    for path in sorted(tree.rglob("*.py")):
        if path.is_symlink() or not path.is_file():
            raise ValueError("Expected ordinary source files in a trusted export")
        check.update(path.relative_to(tree).as_posix().encode() + b"\0" + path.read_bytes())
    return check.hexdigest()


def vesper(tree: Path) -> Path:
    """Require the reviewed merge's exact 131-source control before starting it."""
    tree = tree.resolve()
    if sources(tree) != _SOURCE:
        raise ValueError(f"Expected a separate clean export of {VESPER}")
    return tree


def plan(tags: Sequence[str], blocks: int) -> Iterator[tuple[int, str, bool]]:
    """Rotate case order. Alternate the lead arm per case even on even-length lists."""
    if blocks < 1 or not tags or len(set(tags)) != len(tags):
        raise ValueError("Use distinct cases and at least one block")
    for i in range(blocks):
        for j in range(len(tags)):
            index = (i + j) % len(tags)
            yield i, tags[index], bool((index + i) % 2)


def _parity(a: Report, b: Report, keys: Sequence[str]) -> None:
    for key in keys:
        if a.get(key) != b.get(key):
            raise ValueError(f"Unmatched {key} in paired comparison")


def static(pair: Report, task: str, repeat: int, grown: str) -> None:
    """Enforce input parity, organ counts, completeness and projection boundaries."""
    a, b = pair["before"], pair["after"]
    _parity(a, b, ("inputs", "phase", "jobs"))
    seed = a["inputs"]["tag"].startswith("seed")
    expected = ("firstlight/2", "firstlight/2") if seed else ("aureole/1", grown)
    if (a["projection"], b["projection"]) != expected or (a["phase"] is None) != seed:
        raise ValueError("Unmatched renderer domains")
    if task == "series" and (a["fingerprint"] == b["fingerprint"]) != (expected[0] == expected[1]):
        raise ValueError("Unexpected change or reuse of semantic fingerprint")
    if task == "cache":
        _parity(a, b, ("calls", "hits", "shared", "misses", "retained"))
        for side in (a, b):
            if (side["calls"], side["misses"], side["shared"], side["hits"]) != (1, 1, 7, repeat):
                raise ValueError("Incomplete cache delivery")
            if side["full_bytes"] > 8 * 1024**2 or side["full_entries"] > 32:
                raise ValueError("Cache exceeded its capacity")
    elif expected[0] == expected[1]:
        _parity(a, b, ("png_sha256", "png_bytes"))
    if task == "profile":
        _parity(a["calls"], b["calls"], _ORGANS)
        if a["inputs"]["tag"] == "dense" and (a["calls"]["membrane"], a["calls"]["coverage"]) != (160, 188):
            raise ValueError("Expected all 188 patches in the dense control")
    for side in (a, b):
        for key in _MEASURES[task]:
            values = side[key]
            if values["n"] != repeat or describe(values["samples"])["n"] != repeat:
                raise ValueError(f"Incomplete {key} sample")
        if task == "parallel" and len(side["lag_by_round"]) != repeat:
            raise ValueError("Incomplete wake sampling")


def summarise(tag: str, task: str, blocks: Sequence[Report]) -> dict[str, Comparison]:
    """Pair measurements within their original process pairs, including the tails."""
    result = {}
    for key in _MEASURES[task]:
        pairs = [
            list(zip(row["before"][key]["samples"], row["after"][key]["samples"], strict=True))
            for row in blocks
        ]
        limits = LIMITS.get(tag, ()) if key in ("wall_ms", "cpu_ms", "warm_ms") and task == "series" else ()
        result[key] = compare(pairs, limits)
    return result


def service(before: Report, after: Report, hours: int) -> None:
    """Reject missing observations, altered drivers or a speedup from dropping work."""
    for name in ("inputs", "final", "nodes", "portraits", "samples", "events", "years"):
        if before.get(name) != after.get(name):
            raise ValueError(f"Different {name} across stages")
    for row in (before, after):
        # The two fully dry seeds never change appearance. The other
        # fourteen lives have a new image after each of these hours.
        if (
            row["saved"] != 48
            or row["animations"] != 0
            or len(row["inputs"]) != 16
            or len(row["final"]) != 16
            or len(row["portraits"]) != hours + 1
            or row["calls"]["uploads"] != 14 * hours
            or row["calls"]["edits"] != 14 * hours
            or row["renders"] != 14 * hours
            or len(row["biology_ms"]) != hours
            or len(row["through_delivery_ms"]) != hours
        ):
            raise ValueError("Incomplete observation comparison")
