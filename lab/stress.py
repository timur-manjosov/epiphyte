"""Replayable local pressure cases. The caller supplies one isolated process per case.

This is a functional and ownership profile. The smaller paired performance
runners are the source of latency comparisons. The full raw measurements
here stay separate from the reproducible application verdicts.
"""

from __future__ import annotations

import asyncio
import gc
import sys
import time
from collections.abc import Sequence
from dataclasses import replace

from lab import offline
from lab.control import Report

CASES = (
    "owners",
    "succession",
    "population-16",
    "population-64",
    "population-256",
    "events",
    "private",
    "large",
    "day",
    "eviction",
)


def divide(row: Report, keys: Sequence[str]) -> Report:
    """Promote only named, complete, repeatable fields to the invariant record."""
    if len(set(keys)) != len(keys) or set(keys).difference(row):
        raise ValueError("Missing or repeated evidence field")
    return dict(
        evidence={k: row[k] for k in keys},
        observations={k: v for k, v in row.items() if k not in keys},
    )


def _readings(report: Report) -> Report:
    scientific, variable = [], []
    for row in report["blocks"]:
        pair = divide(row, ("answers", "renders", "cancelled", "water", "nodes", "body", "images"))
        scientific.append(pair["evidence"])
        variable.append(pair["observations"])
    return dict(evidence=scientific, observations=dict(report, blocks=variable))


async def _crowd(count: int) -> Report:
    from lab import crowd

    runs = []
    for active in (False, True):
        raw = await crowd.exercise(count, active, repairs=16, starts=4)
        runs.append(divide(raw, ("count", "motion", "unchanged", "recovered", "final")))
    if runs[0]["evidence"]["final"] != runs[1]["evidence"]["final"]:
        raise ValueError("Optional motion changed the final history or portrait")
    return dict(evidence=[r["evidence"] for r in runs], observations=[r["observations"] for r in runs])


async def _events() -> Report:
    import vesper_events

    records = {}
    for name in vesper_events.CASES:
        with offline.work() as root:
            data = await vesper_events.exercise(root, name)
            records[name] = divide(data, ("tag", "events", "animations", "edits"))
    return dict(
        evidence={k: v["evidence"] for k, v in records.items()},
        observations={k: v["observations"] for k, v in records.items()},
    )


async def _private() -> Report:
    import jadeweave_cost as jc
    import vesper_study

    import bot
    from lab import events, loads

    large, dense = jc.scenario("71472"), jc.scenario("dense")
    trial = next(item for item in vesper_study.READINGS if item.name == "cups")
    clip = bot._Drawing(*trial.inputs(trial.transition()[1].plant)), trial.kind
    scientific, variable = {}, {}
    for name, load in loads.CASES.items():
        fixture = large if load.tag == large.tag else dense
        row = await loads.run(load, replace(fixture.p), fixture.water, False, clip if load.motion else None)
        events.check(load, row)
        keys = ["body", "water", "workers", "answers", "images", "misses", "writer"]
        if load.readers:
            keys.append("response")
        report = divide(row, keys)
        scientific[name] = report["evidence"]
        variable[name] = report["observations"]
    return dict(evidence=scientific, observations=variable)


def _experiment(case: str) -> Report:
    import jadeweave_cost as jc
    from jadeweave_delivery import population

    from lab import batches, control, endurance, line

    if case == "succession":
        return divide(
            asyncio.run(line.follow(6)),
            ("hours", "observations", "readings", "events", "finals", "dry_uploads"),
        )
    if case in ("owners", "large"):
        large, dense = jc.scenario("71472"), jc.scenario("dense")
        if (
            len(large.p.nodes) != 71_472
            or not large.p.epiphyte
            or len(large.p.epiphyte.structure.nodes) != 8_260
            or len(dense.p.nodes) != 218
        ):
            raise ValueError("Unexpected pressure input")
        if case == "owners":
            return _readings(asyncio.run(endurance.painters(large.p, dense.p, 48)))
        # Extend the same genuine life to three and four years, including
        # a body exceeding the writer's 1,024 * 128 indexing budget.
        three = large.life.advance(365 * 24)
        four = three.advance(365 * 24)
        if not len(four.plant.nodes) > 131_072 > len(three.plant.nodes) > len(large.p.nodes):
            raise ValueError("Unexpected limit case")
        return _readings(asyncio.run(endurance.painters(four.plant, three.plant, 4)))
    if case == "eviction":
        # Reopen the current edition without a projection change. A cold
        # process must also be able to skip work after an upgrade. The
        # actual cross-process upgrade lives in bench/lucent_service.py.
        with offline.work() as root:
            samples = population()
            prime = asyncio.run(batches.transition(root, "before", samples))
            reopen = asyncio.run(batches.transition(root, "after", samples))
            if prime["renders"] != 16 or reopen["actions"] != ["keep"] * 16 or reopen["renders"]:
                raise ValueError("Unexpected work on cold restart")
            return dict(
                evidence=dict(
                    rows=prime["rows"], start=prime["calls"], reopen=reopen["calls"], saved=reopen["saved"]
                ),
                observations=dict(initial_ms=prime["ms"], reopen_ms=reopen["ms"]),
            )
    if case == "day":
        with offline.work() as root:
            day = asyncio.run(batches.observed(root, population(), 12))
        control.service(day, day, 12)
        return divide(
            day,
            (
                "minutes",
                "saved",
                "inputs",
                "nodes",
                "final",
                "portraits",
                "samples",
                "years",
                "events",
                "images",
                "calls",
                "animations",
                "renders",
            ),
        )
    if case == "private":
        return asyncio.run(_private())
    if case == "events":
        return asyncio.run(_events())
    if case.startswith("population-"):
        return asyncio.run(_crowd(int(case.split("-")[1])))
    raise ValueError("Unknown stress case")


def run(case: str) -> Report:
    """Use one disposable interpreter. Never trigger a collection during the work."""
    if case not in CASES:
        raise ValueError("Unknown stress case")
    sys.path[:0] = [str(offline.ROOT / name) for name in ("bench", "scripts")]
    offline.check_imports(offline.ROOT, ("bot", "flow", "structure", "storage", "jadeweave_cost"))
    from lab import resources

    async def census() -> Report:
        return resources.sample()

    start = asyncio.run(census())
    began, cpu = time.perf_counter_ns(), time.process_time_ns()
    report = _experiment(case)
    elapsed, used = time.perf_counter_ns() - began, time.process_time_ns() - cpu
    drained = asyncio.run(census())
    # One terminal diagnostic in this disposable process, after the last
    # workload and all its executor joins. Distinguish cycles from live
    # references without giving later measurements an artificial head start.
    finalised = gc.collect()
    after = asyncio.run(census())
    if drained["threads"] != start["threads"] or after["types"]["clients"] != start["types"]["clients"]:
        raise ValueError("A client or worker survived the experiment")
    if after["types"]["bodies"] > start["types"]["bodies"]:
        raise ValueError("A completed test retained an organism")
    return dict(
        case=case,
        **report,
        process=dict(
            before=start,
            drained=drained,
            finalised=finalised,
            after_collection=after,
            wall_ms=elapsed / 1e6,
            cpu_ms=used / 1e6,
        ),
    )
