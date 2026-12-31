"""Run the historical static workloads with a fresh process pair per case and block.

    python -I bench/lucent_cost.py series --base ../vesper
    python -I bench/lucent_cost.py series dense --base ../vesper --blocks 24 --repeat 12
    python -I bench/lucent_cost.py profile --base ../vesper --blocks 3 --repeat 8
    python -I bench/lucent_cost.py parallel --base ../vesper --blocks 8 --repeat 8
    python -I bench/lucent_cost.py cache --base ../vesper --blocks 8 --repeat 12

Use a separate trusted git archive of d0a5eb0. JSON goes to stdout. Only
series alternates each cold pair. Other tasks, including the additional
warm draws, alternate whole blocks. Parallel replays the original ticker
and reports aggregate lag. The event experiments keep individual wakes.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
import zlib
from pathlib import Path

from PIL import Image, features

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aureole_cost as ac
import lumenflow_cost as lumen
import vesper_baseline as baseline

import aureole
from lab import control
from lab.control import Report
from lab.system import capture
from lab.trace import Timeline


def measure(base: Path, task: str, tag: str, jobs: int, n: int, reverse: bool) -> Report:
    """Let each revision load and paint its own case before comparing any output."""
    start = time.monotonic_ns()
    pulse = Timeline()
    initial = capture(pulse)._asdict()
    if task == "series":
        pair = baseline._series(base, tag, n, reverse)
    else:
        trees = (("before", base), ("after", ac.CURRENT))
        pair = {
            arm: lumen.isolated(root, task, tag, n, arm, jobs, driver=str(root / "bench" / "aureole_cost.py"))
            for arm, root in (reversed(trees) if reverse else trees)
        }
    final = capture(pulse)._asdict()
    control.static(pair, task, n, aureole.VERSION)
    return dict(
        tag=tag,
        jobs=jobs,
        starts="after" if reverse else "before",
        parent_begin=initial,
        parent_end=final,
        elapsed_ns=time.monotonic_ns() - start,
        **pair,
    )


def experiment(base: Path, task: str, tags: tuple[str, ...], blocks: int, repeat: int) -> Report:
    """Keep process-pair order and raw rows. Fail immediately on drift within an arm."""
    if not __debug__:
        raise RuntimeError("Enable the worker and parity assertions")
    base = control.vesper(base)
    if repeat < 1 or (task == "series" and repeat % 2):
        raise ValueError("Use a positive repeat count, even for cold AB/BA")
    if task != "series" and set(tags).intersection(ac.PHASES):
        raise ValueError("Select series for explicit atmospheric phases")
    work = []
    collected: dict[str, list[Report]] = {}
    for i, tag, reverse in control.plan(tags, blocks):
        for jobs in (1, 2) if task == "parallel" else (1,):
            row = measure(base, task, tag, jobs, repeat, reverse != (jobs == 2))
            row["block"] = i
            name = f"{tag}/{jobs}"
            batch = collected.setdefault(name, [])
            if batch:
                for arm in ("before", "after"):
                    for key in (
                        "inputs",
                        "projection",
                        "phase",
                        "fingerprint",
                        "png_sha256",
                        "png_bytes",
                        "calls",
                    ):
                        if row[arm].get(key) != batch[0][arm].get(key):
                            raise ValueError(f"{name} {arm} changed {key} across blocks")
            batch.append(row)
            work.append(row)
            print(i, name, row["starts"], round(row["elapsed_ns"] / 1e9, 2), file=sys.stderr, flush=True)
    return dict(
        python=platform.python_version(),
        platform=platform.platform(),
        pillow=Image.__version__,
        zlib=features.version_codec("zlib"),
        python_zlib=zlib.ZLIB_RUNTIME_VERSION,
        baseline=control.VESPER,
        projection=aureole.VERSION,
        task=task,
        blocks=blocks,
        repeat=repeat,
        cases=work,
        comparisons={name: control.summarise(rows[0]["tag"], task, rows) for name, rows in collected.items()},
    )


def main() -> None:
    """Execute one Linux experiment and print a complete finite report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("series", "profile", "parallel", "cache"))
    parser.add_argument("tags", nargs="*")
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--repeat", type=int, default=8)
    parser.add_argument("--blocks", type=int, default=12)
    args = parser.parse_args()
    defaults, _ = ac.BATCHES[args.task]
    tags = tuple(args.tags or defaults)
    result = experiment(args.base, args.task, tags, args.blocks, args.repeat)
    print(json.dumps(result, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
