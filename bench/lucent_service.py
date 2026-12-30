"""Replay the three-hour control, a complete observed day segment or a delivery upgrade.

    python -I -B bench/lucent_service.py original --base ../vesper --blocks 16
    python -I -B bench/lucent_service.py observed --base ../vesper --blocks 8
    python -I -B bench/lucent_service.py upgrade --base ../vesper

Only upgrade deliberately shares one disposable directory across three
successive processes. It never writes to either code tree. JSON to stdout.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import control, offline
from lab.control import Report
from lab.statistics import compare


async def run_worker(tree: Path, task: str) -> Report:
    """Use only the selected tree's implementation and its own historical fixtures."""
    sys.path[:0] = [str(tree / name) for name in ("bench", "scripts", "")]
    offline.check_imports(
        tree,
        ("structure", "bot", "flow", "render", "storage", "jadeweave", "aureole", "vesper"),
    )
    from jadeweave_delivery import population
    from vesper_delivery import mixed

    from lab import batches

    offline.check_imports(tree, ("jadeweave_delivery", "vesper_delivery", "lumenflow_delivery"))
    root = Path.cwd()
    if not root.name.startswith("lucent-") or root != Path.home() or root != Path(os.environ["TMPDIR"]):
        raise RuntimeError("Expected disposable working directory")
    if task == "original":
        return await mixed(root)
    if task == "observed":
        return await batches.observed(root, population(), 12)
    return await batches.transition(root, task, population())


def worker(tree: Path, task: str) -> None:
    """Validate old sources before loading them. Never accept a third revision."""
    offline.isolate()
    tree = tree.resolve()
    if tree != offline.ROOT:
        control.vesper(tree)
    started, cpu = time.perf_counter_ns(), time.process_time_ns()
    report = asyncio.run(run_worker(tree, task))
    report.update(
        worker_ms=(time.perf_counter_ns() - started) / 1e6,
        worker_cpu_ms=(time.process_time_ns() - cpu) / 1e6,
    )
    print(json.dumps(report, allow_nan=False))


def launch(tree: Path, task: str, root: Path) -> Report:
    """Wait for one clean interpreter to exit successfully before reading its report."""
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "_child", str(tree), task]
    result: Report = json.loads(
        subprocess.check_output(command, cwd=root, env=offline.environment(root), timeout=600)
    )
    return result


def experiment(base: Path, task: str, blocks: int) -> Report:
    """Keep ordered raw trials and compute intervals on whole pairs of processes."""
    base = control.vesper(base)
    if task == "upgrade":
        with offline.work() as root:
            stages = {
                name: launch(base if name == "before" else offline.ROOT, name, root)
                for name in ("before", "after", "restart")
            }
        return dict(task=task, baseline=control.VESPER, **stages)
    hours = 3 if task == "original" else 12
    pairs: list[Report] = []
    for i, _, reverse in control.plan((task,), blocks):
        stages = {}
        for arm in ("after", "before") if reverse else ("before", "after"):
            with offline.work() as root:
                result = launch(base if arm == "before" else offline.ROOT, task, root)
            stages[arm] = result
            print(task, i, arm, result["through_delivery_ms"], file=sys.stderr, flush=True)
        a, b = stages["before"], stages["after"]
        control.service(a, b, hours)
        if pairs:
            control.service(pairs[0]["before"], a, hours)
        pairs.append(dict(starts="after" if reverse else "before", **stages))
    comparisons = {}
    for key in ("through_delivery_ms", "biology_ms"):
        comparisons[key] = compare(
            [list(zip(r["before"][key], r["after"][key], strict=True)) for r in pairs],
            (2400,) if key == "through_delivery_ms" else (),
        )
    if task == "observed":
        for key in ("combined_cpu_ms", "biology_cpu_ms", "checkpoints_ms", "delivery_ms"):
            comparisons[key] = compare(
                [
                    [
                        (a[key], b[key])
                        for a, b in zip(r["before"]["rounds"], r["after"]["rounds"], strict=True)
                    ]
                    for r in pairs
                ]
            )
    return dict(task=task, baseline=control.VESPER, hours=hours, pairs=pairs, comparisons=comparisons)


def main() -> None:
    """Run one protocol using the verified historical source export."""
    if sys.argv[1:2] == ["_child"]:
        worker(Path(sys.argv[2]), sys.argv[3])
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("upgrade", "original", "observed"))
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--blocks", type=int, default=8, choices=range(1, 65))
    args = parser.parse_args()
    print(json.dumps(experiment(args.base, args.task, args.blocks), allow_nan=False))


if __name__ == "__main__":
    main()
