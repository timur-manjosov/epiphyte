"""Aureole and a trusted export of 67d4e7e, one Linux experiment at a time.

    python bench/aureole_cost.py series --base ../lumenflow
    python bench/aureole_cost.py profile --base ../lumenflow
    python bench/aureole_cost.py parallel --base ../lumenflow
    python bench/aureole_cost.py cache --base ../lumenflow
    python bench/aureole_cost.py study

Each task accepts a list of scenario names and --repeat N. JSON on stdout.
Only the parent orchestrates the two revisions. Each child imports a single
checkout, including its synthetic body generator and its real render cache.
"""

from __future__ import annotations

import argparse
import asyncio
import gc
import hashlib
import json
import os
import platform
import resource
import sys
import time
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from PIL import Image, features

sys.path.insert(
    0,
    str(Path(sys.argv[2]) / "bench")
    if __name__ == "__main__" and sys.argv[1:2] == ["_child"]
    else str(Path(__file__).resolve().parent),
)

import jadeweave_cost as jc

# The target's own case library has now resolved its subjects and renderer.
# Use a single measurement harness in both workers, including the finer
# source/occlusion boundaries that the original 1.4 probe didn't expose.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import lumenflow_cost as lumen
from lumenflow_cost import Clock, Report, fixture

import flow
import jadeweave
import render
import structure as s

CURRENT = Path(__file__).resolve().parents[1]
CHILD = __name__ == "__main__" and sys.argv[1:2] == ["_child"]
ROOT = Path(sys.argv[2]) if CHILD else CURRENT
PHASES = ("phase0", "phase1", "phase2", "phase3")
BATCHES = {
    "series": (lumen.SIZES + lumen.STATES + lumen.SEEDS + PHASES, 48),
    "profile": (("first", "dense", "voice6", "scar", "bloom", "11926", "71472"), 12),
    "parallel": (("dense", "37762", "71472"), 12),
    "cache": (("seed75", *lumen.SIZES), 48),
    "study": (("first", "dense", "scar", "bloom", "tipless", "dead", "dry", "11926", "71472"), 24),
}


def reset() -> None:
    """Use each revision's own lazy tables. Imports and body loading stay outside."""
    jc.reset()


def profile(tag: str, n: int) -> Report:
    """Time exclusive spans. Nested coverage excludes the two original paste operations."""
    from jadeweave import composition, foliage, wood

    # Each painter binds the palette converter at import time.
    common = (
        (getattr(jadeweave, "lamina", foliage), "radiance", "leaf_radiance"),
        (wood, "radiance", "wood_radiance"),
        (Image.Image, "paste", "visible_paste"),
    )
    if ROOT != CURRENT:
        return lumen.profile(tag, n, common, reset)

    from aureole import atmosphere, halo, scene, water

    return lumen.profile(
        tag,
        n,
        (
            *common,
            (composition.Plate, "__init__", "allocation"),
            (composition.Plate, "deposit", "coverage"),
            (composition.Plate, "transfer", "transfer"),
            (scene, "focus", "isolation"),
            (scene.Subject, "over", "scene"),
            (atmosphere, "room", "atmosphere"),
            (atmosphere, "particles", "particles"),
            (halo.Signature, "contours", "halo_geometry"),
            (halo, "paint", "halo_raster"),
            (water, "reflect", "reflection"),
            (water.Reflection, "paint", "water_composite"),
            (water, "ripples", "ripples"),
        ),
        reset,
    )


def _trial(case: jc.Case, voice: float, phase: int, n: int, sync: bool) -> Report:
    """Cold and repeated draws, separately from fingerprinting and command exchange."""
    p, m = case.p, case.water
    g = s.genome_from_seed(p.seed)
    phases = (phase,) if ROOT == CURRENT else ()

    def draw() -> bytes:
        return render.render(p, m, g, voice, False, *phases).getvalue()

    def key() -> bytes:
        return flow.fingerprint(p, m, voice, (), False, *phases)

    wall, cpu, identity, warm = [], [], [], []
    expected = draw()
    semantic = key()
    if sync:
        print("ready", flush=True)
    for _ in range(n):
        if sync:
            assert input() == "draw"
        reset()
        start_cpu = time.process_time()
        start = Clock()
        png = draw()
        wall.append(jc.ms(start))
        cpu.append(round(1000 * (time.process_time() - start_cpu), 4))
        assert png == expected
        start = Clock()
        actual = key()
        identity.append(jc.ms(start))
        assert actual == semantic
        if sync:
            print("done", flush=True)
    # Once all cold pairs have been completed, both workers are still warm.
    # The parent permits one additional block at a time.
    if sync:
        assert input() == "warm"
        for _ in range(n):
            start = Clock()
            png = draw()
            warm.append(jc.ms(start))
            assert png == expected
    return dict(
        wall_ms=jc.stats(wall),
        cpu_ms=jc.stats(cpu),
        warm_ms=jc.stats(warm) if warm else None,
        fingerprint_ms=jc.stats(identity),
        fingerprint=semantic.hex(),
        png_bytes=len(expected),
        png_sha256=hashlib.sha256(expected).hexdigest(),
    )


async def _parallel(case: jc.Case, jobs: int, n: int) -> Report:
    """Replay the original job barrier. Count delayed wakes outside the measured interval."""
    lag_probe = jc.lag_probe
    samples: list[float] = []

    async def probe(done: asyncio.Event, timings: list[float]) -> None:
        await lag_probe(done, timings)
        samples.extend(timings)

    with patch.object(jc, "lag_probe", probe):
        result = await jc.workload(case, "production", jobs, n)
    assert len(samples) == result["lag_ms"]["n"]
    result["lag_over_ms"] = {k: sum(t > k for t in samples) for k in (15, 30, 50, 100, 200)}
    return result


async def _cache(case: jc.Case, n: int) -> Report:
    """Measure shared calls, then evict actual PNGs under distinct synthetic keys."""
    from types import SimpleNamespace

    result = await jc.reuse(case, n)
    cache = flow.RenderCache()
    tick = 0.0
    p, water = case.p, case.water
    key = flow.fingerprint(p, water, 0.0, (), False)
    draw = case.draw("production")
    with patch.object(flow, "time", SimpleNamespace(monotonic=lambda: tick, sleep=time.sleep)):
        data = await cache.get(key, draw)
        tick += flow.TTL
        start = Clock()
        assert await cache.get(key, draw) == data
        result["expiry_ms"] = jc.ms(start)
        for i in range(flow.MAX_CACHE + 1):
            # Charge unique byte objects to the same LRU rules without
            # timing unrelated bodies or simulating invalid production hits.
            await cache.get(flow.digest(("filler", i)), lambda: memoryview(data).tobytes())
        assert key not in cache.entries and cache.hits == 0
        result.update(full_bytes=cache.size, full_entries=len(cache.entries))
        start = Clock()
        assert await cache.get(key, draw) == data
        result["eviction_ms"] = jc.ms(start)
        assert cache.misses == flow.MAX_CACHE + 4
    cache.stop()
    return result


def worker(task: str, tag: str, variant: str, jobs: int, n: int) -> None:
    """Load exactly one case and signal the memory baseline to the parent."""
    case, voice = fixture("bloom" if tag in PHASES else tag)
    if task == "study":
        from aureole_study import ROOTED

        voice = float(tag in ROOTED)
    phase = int(tag[-1]) if tag in PHASES else 0
    assert Path(lumen.__file__).resolve().parents[1] == CURRENT
    for mod in (flow, render, s):
        assert mod.__file__ and Path(mod.__file__).resolve().parent == ROOT
    for mod in (jc, jadeweave, lumen.lives):
        assert mod.__file__ and Path(mod.__file__).resolve().parents[1] == ROOT
    inputs = case.metadata() | dict(seed=case.p.seed, voice=voice, spread=s.root_spread(voice), wind=False)
    gc.collect()
    print(
        json.dumps(
            dict(
                inputs=inputs,
                projection=render.projection(case.p),
                phase=phase if ROOT == CURRENT and not s.is_germ(case.p) else None,
                jobs=jobs,
                variant=variant,
                loaded_kib=jc.rss(os.getpid()),
                prior_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            )
        ),
        flush=True,
    )
    assert input() == "go"
    if task == "profile":
        # Reuse the loaded instance in both workers.
        with patch.object(lumen, "fixture", return_value=(case, voice)):
            result = profile(tag, n)
        result.pop("inputs")  # keep the more detailed identity above
    elif task == "parallel":
        assert not voice
        result = asyncio.run(_parallel(case, jobs, n))
    elif task == "cache":
        assert not voice
        result = asyncio.run(_cache(case, n))
    else:
        if task == "study":
            from aureole_study import study

        with study(variant) if task == "study" else nullcontext():
            result = _trial(case, voice, phase, n, task == "series")
    result.update(final_kib=jc.rss(os.getpid()), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(result), flush=True)


def series(root: Path, tag: str, n: int) -> Report:
    """Alternate cold A/B and B/A. Warm blocks never overlap another worker."""
    with (
        lumen.peer(root, "series", tag, n, "before", driver=__file__) as a,
        lumen.peer(CURRENT, "series", tag, n, "after", driver=__file__) as b,
    ):
        assert a.row["inputs"] == b.row["inputs"]
        seed = tag in lumen.SEEDS
        assert (a.row["projection"], b.row["projection"]) == (
            ("firstlight/2", "firstlight/2") if seed else ("lumenflow/1", "aureole/2")
        )
        for proc in (a, b):
            proc.send("go")
            assert proc.receive() == "ready"
        for i in range(n):
            for proc in (a, b) if i % 2 == 0 else (b, a):
                proc.send("draw")
                assert proc.receive() == "done"
        a.send("warm")
        before = a.finish()
        b.send("warm")
        after = b.finish()
    for field in ("fingerprint", "png_sha256"):
        assert (before[field] == after[field]) == seed
    return dict(tag=tag, before=before, after=after)


def run() -> None:
    """Write all samples and matching source identities to stdout."""
    from aureole_baseline import BASE, verify

    if not __debug__:
        raise RuntimeError("The benchmark requires its synchronization and equality checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=BATCHES)
    parser.add_argument("tags", nargs="*")
    parser.add_argument("--base", type=Path)
    parser.add_argument("--repeat", type=int)
    args = parser.parse_args()
    task = args.task
    defaults, count = BATCHES[task]
    n = args.repeat if args.repeat is not None else count
    if n < 1:
        parser.error("Use a positive repeat count")
    if task != "series" and any(tag in PHASES for tag in args.tags):
        parser.error("Use series for explicit phase comparisons")
    if task != "study" and not args.base:
        parser.error("Supply --base with the trusted Lumenflow export")
    base = verify(args.base) if args.base else CURRENT
    rows = []
    for i, tag in enumerate(args.tags or defaults):
        if task == "series":
            row = series(base, tag, n)
            rows.append(row)
            print(
                tag, *(row[v]["wall_ms"]["median"] for v in ("before", "after")), file=sys.stderr, flush=True
            )
            continue
        for jobs in (1, 2) if task == "parallel" else (1,):
            if task == "study":
                from aureole_study import VARIANTS

                order = [(name, CURRENT) for name in VARIANTS]
            else:
                order = [("before", base), ("after", CURRENT)]
            offset = (i + jobs - 1) % len(order)
            group = {}
            for name, root in order[offset:] + order[:offset]:
                result = lumen.isolated(root, task, tag, n, name, jobs, driver=__file__)
                print(tag, name, jobs, result["extra_kib"], file=sys.stderr, flush=True)
                group[name] = result
            assert all(item["inputs"] == result["inputs"] for item in group.values())
            if task == "profile" and tag not in lumen.SEEDS:
                previous, now = (group[name]["calls"] for name in ("before", "after"))
                for stage in (
                    "anatomy",
                    "projection",
                    "optical_graph",
                    "marks_and_sort",
                    "blade_geometry",
                    "sections",
                    "membrane",
                    "leaf_radiance",
                    "wood_radiance",
                    "occlusion",
                    "visibility_deposits",
                ):
                    assert previous.get(stage) == now.get(stage), (tag, stage)
                assert previous["occlusion"] == previous["visible_paste"] == now["coverage"]
                assert previous["tile_pixels"] == previous["blended_pixels"]
                assert now["blended_pixels"] <= now["tile_pixels"]
                assert now["surface_paste"] == now["visible_paste"] >= now["visibility_deposits"]
            rows.append(dict(tag=tag, jobs=jobs, **group))
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                platform=platform.platform(),
                pillow=Image.__version__,
                zlib=features.version_codec("zlib"),
                baseline=BASE if args.base else None,
                task=task,
                repeat=n,
                cases=rows,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    if CHILD:
        worker(sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7]))
    else:
        run()
