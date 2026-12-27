"""Time a single germ path in a fresh Linux process, matching the pre-change probe."""

from __future__ import annotations

import argparse
import json
import resource
import statistics
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))

import render
import structure

SEEDS = (0, 42, 0x5A5A1234ABCD0F0F, 2**63 - 1, 0x15B6179F75414861, 0x2BADCAFECA7DADEE)


def measure(name: str) -> None:
    draw = getattr(render, name)
    costs, sizes = [], []
    start = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    for i in range(3):
        for seed in SEEDS:
            plant = structure.germinate(seed)
            genome = structure.genome_from_seed(seed)
            for m in [0, 0.08, 0.15, 0.4, 0.75, 1]:
                t = time.perf_counter()
                buf = draw(plant, m, genome)
                dt = (time.perf_counter() - t) * 1000
                if i:  # discard a full warm-up pass
                    costs.append(dt)
                    sizes.append(len(buf.getvalue()))
    print(
        json.dumps(
            {
                "fn": name,
                "size": Image.open(buf).size,
                "n": len(costs),
                "median": statistics.median(costs),
                "p95": sorted(costs)[68],
                "mx": max(costs),
                "png": [min(sizes), statistics.median(sizes), max(sizes)],
                "rss_delta_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss - start,
                "times": costs,
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renderer", choices=["render_legacy", "render"])
    measure(parser.parse_args().renderer)
