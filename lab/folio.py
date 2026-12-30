"""Fixed growth studies and paired prints for the Lucent review.

Import this module only after the study runner has selected its tree.
The historical views use that edition of the simulation and painter.
The current driver specifies only the inputs, the readback and the labels.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterator

import bot
import structure as s
from lab import comparison
from lab.control import Report
from lab.specimens import Sample

WATER = (0, 15, 40, 70, 95, 100)
EXAMPLES = (
    "first",
    "short",
    "full",
    "early",
    "young",
    "dense",
    "scar",
    "drought",
    "tipless",
    "dead",
    "bloom",
    "fruit",
    "old",
    "wind",
    "great",
    "giant",
)


def habits() -> Iterator[Sample]:
    """Grow each seed once over the same 96 steps. Vary only the displayed moisture."""
    from jadeweave_study import SEEDS, start

    for line, i in enumerate((0, 2, 4, 8, 10, 12, 16, 19, 24, 31, 36, 47), 1):
        life = start(SEEDS[i]).advance(96, 0.8, 0.82, 0.48, 0.6, 0.4)
        for level in WATER:
            d = bot._Drawing(life.plant, level / 100, 0.8, (), False, 0)
            yield Sample(f"line-{line:02}-{level:03}", "optical", life.source, d)


def example(name: str) -> Sample:
    """The same problem bodies as the cold benchmarks, with explicit camera controls."""
    from lumenflow_cost import fixture

    if name not in EXAMPLES:
        raise ValueError("Unknown study body")
    tag = {
        "short": "first",
        "full": "first",
        "old": "11926",
        "wind": "11926",
        "great": "37762",
        "giant": "71472",
    }.get(name, name)
    case, voice = fixture(tag)
    reading = {"short": 0.61, "full": 1.0, "wind": 1.0, "great": 1.0, "giant": 1.0}.get(name, voice)
    water = 0.31 if name == "wind" else case.water
    d = bot._Drawing(case.p, water, reading, (), name == "wind", 0)
    return Sample(name, "optical", case.life.source, d)


def sections() -> Iterator[Sample]:
    """Artificial annual inputs on grown hosts, kept separate from the observed lives."""
    from jadeweave_study import start

    # Vary just vitality, just a scar and just the seed. A negative
    # entry is notation for silver in the study, never negative moisture.
    examples = (
        ("morning", 42, [0.71]),
        ("opening", 11, [0.05, 0.95]),
        ("low", 77, [0.05] * 8),
        ("high", 77, [0.94] * 8),
        ("scar", 77, [0.94] * 3 + [-0.94] + [0.94] * 4),
        ("other", 0x5A5A1234ABCD0F0F, [0.94] * 8),
        ("jade", 0x5A5A1234ABCD0F0F, [0.63, 0.37, -0.35, 0.76, 0.98, 0.12, 0.43]),
        (
            "long",
            0x21C934FFDBBA83AA,
            [(0.57 + 0.36 * math.sin(1.7 * i + 0.5)) * (-1 if i % 7 == 3 else 1) for i in range(52)],
        ),
        ("many", 1, [0.57 + 0.36 * math.sin(1.7 * i + 0.5) for i in range(350)]),
    )
    for name, seed, values in examples:
        life = start(seed).advance(96, 0.8, 0.82, 0.48, 0.6, 0.4)
        rings = tuple(s.Ring(2024 - len(values) + i, abs(v), v < 0) for i, v in enumerate(values))
        d = bot._Drawing(life.plant, 0.8, 0.0, rings, False, 0)
        recipe = json.dumps(dict(host=life.source, pattern=name, end=2023), sort_keys=True)
        yield Sample("years-" + name, "constructed-annual", recipe, d)


def correspondence(name: str, old: Report, exact: Report, detail: Report, final: Report) -> None:
    """Require unchanged historical prints, and classify both new recipes against Vesper."""
    if comparison.canonical(old) != comparison.canonical(exact):
        raise ValueError(f"{name} changed during a pixel-equivalent step")
    annual = bool(old["inputs"]["rings"])
    for row, complete in ((detail, False), (final, True)):
        if annual:
            voices = ("ring-voice/1", "ring-voice/2" if complete else "ring-voice/1")
        else:
            voices = ("vesper-voice/1", "vesper-voice/1")
        trial = comparison._Trial(name, True, "same", "samples")
        changes = list(comparison._specimen(trial, old, row, voices, current=complete))
        revised = complete or not annual
        if (
            comparison.holds(changes)
            or (row["image"]["rgb"] != old["image"]["rgb"]) != revised
            or (not revised and row["image"] != old["image"])
        ):
            raise ValueError(f"{name} mismatched print or version")
