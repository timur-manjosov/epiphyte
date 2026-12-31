"""Independent paired event blocks against a trusted, clean Vesper archive.

    python -I -B bench/lucent_events.py original --base ../vesper --blocks 32
    python -I -B bench/lucent_events.py double --base ../vesper --blocks 16 --repeat 4
    python -I -B bench/lucent_events.py tick --base ../vesper --blocks 2 --trace

Original is the old two-wind, eight-reader protocol, once per process as
before. Other cases include the full job window, omit setup and verification
and report every response in deadline order. Keep --trace results separate.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import control, offline
from lab.control import Report
from lab.statistics import describe


def rounds(tree: Path, case: str, repeat: int, diagnostics: bool, trial: str) -> list[Report]:
    """Select the runtime before importing any part of either bot in this worker."""
    sys.path[:0] = [str(tree / name) for name in ("bench", "scripts", "")]
    offline.check_imports(
        tree,
        (
            "structure",
            "bot",
            "flow",
            "render",
            "storage",
            "jadeweave",
            "aureole",
            "vesper",
            "jadeweave_cost",
            "vesper_study",
            "lumenflow_delivery",
            "vesper_delivery",
        ),
    )
    import jadeweave_cost
    import vesper_delivery
    import vesper_study

    import bot
    import flow
    import vesper
    from lab import events, loads, windows

    if case == "original":
        row = vesper_delivery.worker(tree, "ack", "after" if tree == offline.ROOT else "before", trial)
        wakes = row["lag_ms"]["samples"]
        if row["misses"] != 2 or any(len(row[k]) != 8 for k in ("scheduled_ms", "callback_ms", "done_ms")):
            raise ValueError("Incomplete legacy control")
        row.update(answers=8, water=0.7, writer=None, animation=None, wakes_ms=wakes)
        row["lag"] = describe(wakes, windows.LIMITS)
        del row["lag_ms"]
        return [row]

    load = loads.CASES[case]
    fixture = jadeweave_cost.scenario(load.tag)
    motion = None
    motion_input = None
    if load.motion:
        recipe = next(x for x in vesper_study.READINGS if x.name == trial)
        body = recipe.transition()[1].plant
        if not vesper.affordable(body):
            raise ValueError("Inadmissible animated load")
        drawing = bot._Drawing(*recipe.inputs(body))
        motion = drawing, recipe.kind
        motion_input = flow.digest((flow._body(body).hex(), recipe.kind, drawing[1:])).hex()
    results = []
    for _ in range(repeat):
        # Release all client state, loop resources and weak facts between
        # rounds. Keep the resident immutable fixture and ordinary hot tables.
        result = asyncio.run(loads.run(load, replace(fixture.p), fixture.water, diagnostics, motion))
        events.check(load, result)
        result["motion_input"] = motion_input
        results.append(result)
    return results


def worker(tree: Path, case: str, repeat: int, diagnostics: bool, trial: str) -> None:
    """Never select an arbitrary other revision or run outside an isolated child."""
    offline.isolate()
    tree = tree.resolve()
    if tree != offline.ROOT:
        control.vesper(tree)
    started, cpu = time.perf_counter_ns(), time.process_time_ns()
    rows = rounds(tree, case, repeat, diagnostics, trial)
    report = dict(
        rounds=rows,
        process_ms=(time.perf_counter_ns() - started) / 1e6,
        process_cpu_ms=(time.process_time_ns() - cpu) / 1e6,
    )
    print(json.dumps(report, allow_nan=False, separators=(",", ":")))


def launch(tree: Path, case: str, repeat: int, diagnostics: bool, trial: str) -> Report:
    """Wait for one clean interpreter to exit successfully before considering its report."""
    command = [
        sys.executable,
        "-I",
        "-B",
        str(Path(__file__).resolve()),
        "_child",
        str(tree),
        case,
        str(repeat),
        str(int(diagnostics)),
        trial,
    ]
    with offline.work() as root:
        result: Report = json.loads(
            subprocess.check_output(command, cwd=root, env=offline.environment(root), timeout=900)
        )
    if len(result["rounds"]) != repeat:
        raise ValueError("Wrong number of rounds")
    return result


def experiment(
    base: Path, case: str, blocks: int, repeat: int, diagnostics: bool, trial: str = "cups"
) -> Report:
    """Alternate the leading revision and retain every round, including late work."""
    from lab import events

    base = control.vesper(base)
    if case == "original" and (diagnostics or repeat != 1):
        raise ValueError("The original workload runs once without additional instrumentation")
    if diagnostics and blocks * repeat > 16:
        raise ValueError("Split diagnostic batches into at most sixteen paired windows")
    pairs: list[Report] = []
    for i, _, reverse in control.plan((case,), blocks):
        stages: Report = dict(starts="after" if reverse else "before")
        for arm in ("after", "before") if reverse else ("before", "after"):
            result = launch(base if arm == "before" else offline.ROOT, case, repeat, diagnostics, trial)
            stages[arm] = result.pop("rounds")
            stages[f"{arm}_cost"] = result
            print(case, i, arm, round(result["process_ms"], 1), file=sys.stderr, flush=True)
        pairs.append(stages)
    return dict(
        baseline=control.VESPER,
        case=case,
        diagnostics=diagnostics,
        trial=trial,
        pairs=pairs,
        **events.summary(pairs),
    )


def main() -> None:
    """Choose one case for each JSON file."""
    if sys.argv[1:2] == ["_child"]:
        worker(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), bool(int(sys.argv[5])), sys.argv[6])
        return
    from lab.loads import CASES

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("original", *CASES))
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--blocks", type=int, default=8, choices=range(1, 129))
    parser.add_argument("--repeat", type=int, default=1, choices=range(1, 17))
    parser.add_argument("--trial", default="cups")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    result = experiment(args.base, args.case, args.blocks, args.repeat, args.trace, args.trial)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
