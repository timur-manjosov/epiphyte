"""Token-free Jadeweave experiments. Run from the root, one experiment at a time.

    python bench/jadeweave_cost.py series    > series.json
    python bench/jadeweave_cost.py parallel  > parallel.json
    python bench/jadeweave_cost.py art       > art.json
    python bench/jadeweave_cost.py cache     > cache.json

Linux /proc supplies sampled resident memory. Workers use this script in fresh
interpreters. No runner imports a Discord client or opens a production database.
No measurement is a test threshold.

Run the c87b8cb edition to reproduce the original 1.3 results. Here the
historical "jadeweave" comparison slot runs the current production painter.
The single-sample control changes the anatomical grid only. The room and
its final output dimensions stay fixed. For a comparison across complete
revisions of 1.4 and 1.5 use aureole_cost.py.
"""

from __future__ import annotations

import argparse
import asyncio
import gc
import hashlib
import json
import math
import os
import platform
import resource
import select
import statistics
import subprocess
import sys
import threading
import time
from collections import defaultdict
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import patch

from PIL import Image, features

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import jadeweave_study as study

import flow
import render
import structure as s
from aureole import atmosphere, scene
from aureole import portrait as room_portrait
from jadeweave import anatomy, composition, foliage, lamina, leaves, material, organs, portrait, roots, wood

Report = dict[str, Any]
Clock = time.perf_counter
STANDARD = {"236": 96, "1449": 360, "4112": 960, "11926": 2688, "37762": 8760, "71472": 17520}
SIZES = ("first", "early", "young", *STANDARD)
EXTRA = ("dense", "scar", "drought", "bloom", "fruit", "dry", "middle", "wet")


def ms(start: float) -> float:
    return round(1000 * (Clock() - start), 4)


def stats(values: list[float], *, ticker: bool = False) -> Report:
    """Nearest-rank upper percentiles only with enough observations."""
    ordered = sorted(values)
    n = len(ordered)
    report: Report = dict(n=n, min=ordered[0], median=statistics.median(ordered), max=ordered[-1])
    if n >= 20:
        report["p95"] = ordered[math.ceil(0.95 * n) - 1]
    if n >= 100:
        report["p99"] = ordered[math.ceil(0.99 * n) - 1]
    if not ticker:
        report["samples"] = values
    return report


@dataclass(frozen=True)
class Case:
    """One already loaded input."""

    tag: str
    life: study.Life
    water: float

    @property
    def p(self) -> s.Structure:
        return self.life.plant

    def metadata(self) -> Report:
        p = self.p
        return dict(
            tag=self.tag,
            nodes=len(p.nodes),
            tips=len(p.active_tips),
            dead=s.dead_node_count(p),
            guest=len(p.epiphyte.structure.nodes) if p.epiphyte else 0,
            flowers=sum(leaves.flower(p, self.water, k) for k in p.active_tips),
            heads=sum(leaves.fruit(p, k) for k in p.active_tips),
            water=self.water,
            step=p.step_count,
            simulation=self.life.source,
            body=flow._body(p).hex(),
        )

    def draw(self, mode: str, wind: bool = False) -> Callable[[], bytes]:
        """Construct arguments outside the timed interval, as in bench.py."""
        g, p, m = s.genome_from_seed(self.p.seed), self.p, self.water
        if mode == "flat":
            return lambda: study.flat(p, m, 0.0, wind)
        painter = render.render_legacy if mode == "nord" else render.render
        return lambda: painter(p, m, g, 0.0, wind).getvalue()


def scenario(tag: str) -> Case:
    """Resolve just one scenario, so other organisms cannot inflate its RSS."""
    if tag in STANDARD:
        case = Case(tag, study.standard(STANDARD[tag]), 0.7)
        assert len(case.p.nodes) == int(tag)
        return case
    if tag in ("first", "early"):
        return Case(tag, study.start(1).advance(2 if tag == "first" else 10, 1), 1.0)
    if tag == "young":
        return Case(tag, study.start(study.SEEDS[24]).advance(40, 0.83, 0.82, 0.33, 0.24, 0.75), 0.95)
    if tag == "dense":
        return Case(tag, study.start((1 << 63) - 1).advance(45, 1), 1.0)
    if tag == "scar":
        return Case(tag, study.scarred(6, 7), 0.81)
    if tag == "drought":
        return Case(tag, study.start(42).advance(100).advance(35, 0), 0.0)
    if tag == "bloom":
        return Case(tag, study.standard(360, 1), 0.86)
    if tag == "fruit":
        return Case(tag, study.standard(504, 0.9), 0.72)
    return Case(tag, study.standard(360), {"dry": 0.0, "middle": 0.4, "wet": 1.0}[tag])


def reset() -> None:
    """Empty all derived tables and sampling schedules, separate from RenderCache."""
    atmosphere._sky.cache_clear()
    material._sky.cache_clear()
    foliage._relief.cache_clear()
    foliage._rows.cache_clear()
    lamina._relief.cache_clear()


def rss(pid: int) -> int:
    """Current RSS in KiB. No production process is sampled."""
    pages = int(Path(f"/proc/{pid}/statm").read_text().split()[1])
    return pages * os.sysconf("SC_PAGE_SIZE") // 1024


async def lag_probe(done: asyncio.Event, lags: list[float]) -> None:
    """One millisecond scheduled wakes while render workers run."""
    while not done.is_set():
        t = Clock()
        await asyncio.sleep(0.001)
        lags.append(max(0.0, ms(t) - 1.0))


def simultaneous(barrier: threading.Barrier, paint: Callable[[], bytes]) -> bytes:
    """Synchronize independent painter calls in worker threads."""
    barrier.wait()
    return paint()


async def workload(case: Case, mode: str, jobs: int, repeat: int) -> Report:
    """Two distinct winds on one immutable, already resident body.

    Synchronize entry into the painter. Use actual Clearwater worker and
    in-flight limits. The per-round cache starts empty and keys are precomputed.
    """
    assert 1 <= jobs <= flow.RENDERS
    results: list[float] = []
    per_round = []
    all_lags: list[float] = []
    expected: list[str] = []
    for _ in range(repeat):
        cache = flow.RenderCache()
        barrier = threading.Barrier(jobs, timeout=30)
        lags: list[float] = []
        done = asyncio.Event()
        pending = []
        for j in range(jobs):
            fn = case.draw(mode, bool(j))
            # Local benchmark namespace. No key is persisted.
            key = flow.digest((mode, j, case.tag))
            pending.append(cache.get(key, partial(simultaneous, barrier, fn)))
        ticker = asyncio.create_task(lag_probe(done, lags))
        await asyncio.sleep(0)
        start = Clock()
        pngs = await asyncio.gather(*pending)
        results.append(ms(start))
        done.set()
        await ticker
        assert cache.misses == jobs and cache.peak == jobs and cache.shared == cache.hits == 0
        all_lags.extend(lags)
        per_round.append(stats(lags, ticker=True))
        digests = [hashlib.sha256(png).hexdigest() for png in pngs]
        if expected:
            assert digests == expected
        expected = digests
        cache.stop()
    return dict(
        wall_ms=stats(results),
        lag_ms=stats(all_lags, ticker=True),
        lag_by_round=per_round,
        png_sha256=expected,
        png_bytes=[len(png) for png in pngs],
    )


def worker(mode: str, tag: str, jobs: int, repeat: int) -> None:
    """Run an isolated measurement and announce when body construction is done."""
    if mode == "single":
        # Offline, fresh interpreter only. There is no product quality switch.
        material.SAMPLE = foliage.SAMPLE = organs.SAMPLE = wood.SAMPLE = 1
        composition.SAMPLE = roots.SAMPLE = 1
    case = scenario(tag)
    info = case.metadata()
    gc.collect()
    info.update(
        mode=mode,
        jobs=jobs,
        loaded_kib=rss(os.getpid()),
        prior_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    print(json.dumps(info), flush=True)
    assert sys.stdin.readline().strip() == "go"
    if mode == "nord" or jobs > 1 or tag in ("37762", "71472"):
        result = asyncio.run(workload(case, mode, jobs, repeat))
    else:
        draw = case.draw(mode)
        durations = []
        for _ in range(repeat):
            reset()
            t = Clock()
            png = draw()
            durations.append(ms(t))
        result = dict(
            wall_ms=stats(durations), png_bytes=[len(png)], png_sha256=[hashlib.sha256(png).hexdigest()]
        )
    result.update(final_kib=rss(os.getpid()), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(result), flush=True)


def isolated(mode: str, tag: str, jobs: int, repeat: int) -> Report:
    """Sample from the parent so measuring RSS does not interrupt the ticker."""
    cmd = [sys.executable, __file__, "worker", mode, tag, str(jobs), "--repeat", str(repeat)]
    with subprocess.Popen(cmd, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        assert proc.stdout and proc.stdin
        result: Report = json.loads(proc.stdout.readline())
        loads = [int(result["loaded_kib"])]
        proc.stdin.write("go\n")
        proc.stdin.flush()
        while proc.poll() is None:
            try:
                loads.append(rss(proc.pid))
            except (FileNotFoundError, ProcessLookupError, IndexError):
                break
            if select.select([proc.stdout], [], [], 0.002)[0]:
                break
        result.update(json.loads(proc.stdout.readline()))
        assert proc.wait() == 0
    result.update(
        resident_samples=len(loads),
        sampled_peak_kib=max(loads),
        extra_kib=max(loads) - loads[0],
        high_water_change_kib=result["peak_kib"] - result["prior_peak_kib"],
    )
    print(tag, mode, jobs, result["extra_kib"], result["wall_ms"]["median"], file=sys.stderr, flush=True)
    return result


def _stages(case: Case, mode: str, expected: bytes) -> dict[str, float]:
    """One separate, instrumented replay. Nested spans charge only the innermost step."""
    total: defaultdict[str, float] = defaultdict(float)
    scopes = ["other"]
    draw = case.draw(mode)

    def wrap(fn: Callable[..., Any], label: str) -> Callable[..., Any]:
        def measured(*args: Any, **kwargs: Any) -> Any:
            start = Clock()
            scopes.append(label)
            try:
                return fn(*args, **kwargs)
            finally:
                dt = Clock() - start
                total[scopes.pop()] += dt
                total[scopes[-1]] -= dt

        return measured

    boundaries: list[tuple[Any, str, str]] = [(Image.Image, "save", "png")]
    if mode == "nord":
        # The enclosing _draw_structure includes the camera and projection
        # of every node. Its separately timed child calls are subtracted.
        boundaries += [
            (render, "_draw_structure", "projection_and_setup"),
            (render, "_subtree_tip_counts", "analysis"),
            (render, "_stem_segments", "branch_geometry"),
            (render, "_draw_segments", "wood"),
            (render, "_draw_crown", "crown"),
            (Image.Image, "resize", "resample"),
        ]
    else:
        boundaries += [
            (room_portrait, "encode", "png"),
            (anatomy, "analyse", "analysis"),
            (anatomy, "project", "projection_and_setup"),
            (portrait, "arrange", "assembly_and_depth_sort"),
            (anatomy, "branches", "runs"),
            (wood, "sections", "branch_geometry"),
            (leaves, "posture", "fan_posture"),
            (leaves, "blade", "leaf_geometry"),
            (portrait, "expose", "composition"),
            (scene, "focus", "composition"),
            (room_portrait, "paint", "composition"),
            (wood, "paint_arm", "wood"),
            (lamina, "paint_leaf", "crown"),
            (atmosphere, "room", "room"),
            (Image.Image, "resize", "resample"),
        ]
    with ExitStack() as stack:
        for module, name, category in boundaries:
            stack.enter_context(patch.object(module, name, wrap(getattr(module, name), category)))
        reset()
        start = Clock()
        png = draw()
        total["other"] += Clock() - start
    assert png == expected
    return {k: round(v * 1000, 4) for k, v in total.items()}


def _key(case: Case, mode: str) -> bytes:
    if mode == "nord":
        # Verbatim grown preimage from Clearwater. _body and digest are unchanged.
        return flow.digest(
            (flow.VERSION, "nord/1", flow._body(case.p).hex(), case.water, s.root_spread(0.0), False)
        )
    return flow.fingerprint(case.p, case.water, 0.0, (), False)


def _depth_sort(case: Case, repeat: int) -> Report:
    """Replay the actual sort in isolation, charged also to assembly in the stage probe."""
    bodies = anatomy.analyse(case.p, s.genome_from_seed(case.p.seed))
    layers = anatomy.project(bodies, case.water, False)
    # Equal keys leave the original insertion order intact in a stable sort.
    with patch.object(portrait.Mark, "key", lambda _: 0):
        source = portrait.arrange(layers, case.water)
    timings = []
    for _ in range(repeat):
        marks = source.copy()
        start = Clock()
        marks.sort(key=portrait.Mark.key)
        timings.append(ms(start))
    assert marks == portrait.arrange(layers, case.water)
    return dict(marks=len(source), sort_ms=stats(timings))


def paired(case: Case, repeat: int) -> Report:
    """Full, uninstrumented calls in balanced order. Replay with diagnostics afterwards."""
    techniques = ("nord", "jadeweave")
    painting: defaultdict[str, list[float]] = defaultdict(list)
    identity: defaultdict[str, list[float]] = defaultdict(list)
    baseline: dict[str, bytes] = {}
    for mode in techniques:
        baseline[mode] = case.draw(mode)()
    assert baseline["nord"] != baseline["jadeweave"]
    for i in range(repeat):
        for mode in techniques if i % 2 == 0 else reversed(techniques):
            draw = case.draw(mode)
            reset()
            t = Clock()
            png = draw()
            painting[mode].append(ms(t))
            assert png == baseline[mode]
            t = Clock()
            _key(case, mode)
            identity[mode].append(ms(t))
    result = case.metadata()
    for mode in techniques:
        png = baseline[mode]
        breakdown = [_stages(case, mode, png) for _ in range(min(5, repeat))]
        result[mode] = dict(
            wall_ms=stats(painting[mode]),
            fingerprint_ms=stats(identity[mode]),
            bytes=len(png),
            png_sha256=hashlib.sha256(png).hexdigest(),
            diagnostics_ms={k: stats([d[k] for d in breakdown]) for k in breakdown[0]},
        )
    result["ratio"] = statistics.median(painting["jadeweave"]) / statistics.median(painting["nord"])
    result["depth"] = _depth_sort(case, repeat)
    print(case.tag, result["nodes"], result["jadeweave"]["wall_ms"]["median"], file=sys.stderr, flush=True)
    return result


async def reuse(case: Case, repeat: int) -> Report:
    """Real fingerprint, cache miss, simultaneous waiters, then identical warm calls."""
    p, m = case.p, case.water
    samples, identity, lookups = [], [], []
    calls = 0

    def draw() -> bytes:
        nonlocal calls
        calls += 1
        return flow.paint(p, m, 0.0, (), False)

    cache = flow.RenderCache()
    start = Clock()
    key = await asyncio.to_thread(_key, case, "jadeweave")
    pngs = await asyncio.gather(*(cache.get(key, draw) for _ in range(8)))
    first = ms(start)
    assert all(png == pngs[0] for png in pngs)
    for _ in range(repeat):
        t = Clock()
        actual = await asyncio.to_thread(_key, case, "jadeweave")
        identity.append(ms(t))
        look = Clock()
        assert actual == key and await cache.get(actual, draw) == pngs[0]
        lookups.append(ms(look))
        samples.append(ms(t))
    assert cache.hits == repeat and calls == cache.misses == 1 and cache.shared == 7
    report = case.metadata()
    report.update(
        first_batch_ms=first,
        warm_ms=stats(samples),
        identity_ms=stats(identity),
        lookup_ms=stats(lookups),
        calls=calls,
        misses=cache.misses,
        hits=cache.hits,
        shared=cache.shared,
        size=cache.size,
        retained=len(cache.entries),
    )
    cache.stop()
    return report


def main() -> None:
    """Emit machine-readable samples to stdout and progress to stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=("series", "parallel", "art", "cache", "worker"))
    parser.add_argument("parameters", nargs="*")
    parser.add_argument("--repeat", type=int)
    args = parser.parse_args()
    if args.repeat is not None and args.repeat < 1:
        parser.error("Use a positive sample count")
    if args.experiment == "worker":
        mode, tag, jobs = args.parameters
        worker(mode, tag, int(jobs), args.repeat)
        return
    cases: list[Report] = []
    if args.experiment == "parallel":
        for tag in ("37762", "71472"):
            for jobs in (1, 2):
                for mode in ("nord", "jadeweave"):
                    cases.append(isolated(mode, tag, jobs, args.repeat or 7))
    elif args.experiment == "art":
        for tag in ("first", "dense", "bloom", "11926"):
            for mode in ("flat", "single", "jadeweave"):
                cases.append(isolated(mode, tag, 1, args.repeat or 20))
    elif args.experiment == "series":
        for tag in args.parameters or SIZES + EXTRA:
            cases.append(paired(scenario(tag), args.repeat or 24))
    else:
        for tag in ("first", "236", "1449", "11926", "37762", "71472"):
            cases.append(asyncio.run(reuse(scenario(tag), args.repeat or 24)))
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                platform=platform.platform(),
                pillow=Image.__version__,
                zlib=features.version_codec("zlib"),
                experiment=args.experiment,
                cases=cases,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
