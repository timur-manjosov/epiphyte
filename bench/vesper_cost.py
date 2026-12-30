"""Isolated media experiments, using only the actual synthetic review openings.

    python bench/vesper_cost.py series
    python bench/vesper_cost.py profile
    python bench/vesper_cost.py codec
    python bench/vesper_cost.py parallel

Optional positional trial names and --repeat N. Linux only. One fresh child
per row, sampled from its parent after loading the bodies. No network or bot.
"""

from __future__ import annotations

import argparse
import asyncio
import gc
import hashlib
import io
import json
import os
import platform
import resource
import sys
import threading
import time
from collections import Counter, defaultdict
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import asdict
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import patch

from PIL import Image, ImageChops, features

sys.path.insert(0, str(Path(__file__).resolve().parent))

import jadeweave_cost as jc
import lumenflow_cost as lumen
import vesper_study as study
from lumenflow_cost import Clock, Report

import flow
from aureole import portrait, scene, water
from jadeweave import anatomy, light
from jadeweave import portrait as body
from structure import Structure
from vesper import media, motion

ROOT = Path(__file__).resolve().parents[1]
TRIALS = {t.name: t for t in study.TRIALS}
TRIALS[study.BOUNDARY.name] = study.BOUNDARY
SUBSET = ("stem", "cups", "late", "long")
DEFAULTS = {
    "series": (tuple(t.name for t in study.TRIALS), 12),
    "profile": (SUBSET, 8),
    "codec": (study.STUDIES, 5),
    "parallel": (SUBSET, 8),
}
LIMITS = (15, 30, 50, 100, 200)


def _identity(data: bytes) -> Report:
    with Image.open(io.BytesIO(data)) as reader:
        frames = getattr(reader, "n_frames", 1)
        assert 1 < frames <= len(media.DURATIONS)
        return dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), frames=frames)


def _movie(trial: study.Trial, p: Structure) -> bytes:
    data = media.animate(p, trial.water, trial.voice, trial.wind, trial.phase, trial.kind)
    assert data is not None
    return data


def series(trial: study.Trial, p: Structure, n: int) -> Report:
    """Whole uninstrumented calls. Repeat without clearing sky and material tables."""
    cold: list[float] = []
    warm: list[float] = []
    cpu = []
    digests = set()
    for block in (cold, warm):
        for _ in range(n):
            if block is cold:
                jc.reset()
            c = time.process_time()
            start = Clock()
            data = _movie(trial, p)
            block.append(jc.ms(start))
            if block is cold:
                cpu.append(round(1000 * (time.process_time() - c), 4))
            digests.add(hashlib.sha256(data).digest())
    assert len(digests) == 1
    return dict(wall_ms=jc.stats(cold), warm_ms=jc.stats(warm), cpu_ms=jc.stats(cpu), **_identity(data))


def codec(trial: study.Trial, p: Structure, n: int, variant: str) -> Report:
    """From the common scene to the final bytes, including any control RGB list."""
    save = Image.Image.save
    total, encode, writes = [], [], []
    digests = set()

    def timed(*args: Any, **kwargs: Any) -> None:
        start = Clock()
        save(*args, **kwargs)
        writes.append(jc.ms(start))

    with patch.object(Image.Image, "save", timed):
        for _ in range(n):
            jc.reset()
            start = Clock()
            take = trial.expose(p)
            t = Clock()
            if variant == "resonance":
                data = media.encode(take)
            else:
                data = study.alternate(variant, take, study.frames(take))
            encode.append(jc.ms(t))
            total.append(jc.ms(start))
            assert data
            digests.add(hashlib.sha256(data).digest())
            del take
    assert data and len(digests) == 1 and len(writes) == n
    return dict(
        wall_ms=jc.stats(total), encode_ms=jc.stats(encode), save_ms=jc.stats(writes), **_identity(data)
    )


def profile(trial: study.Trial, p: Structure, n: int) -> Report:
    """Exclusive nested spans. Time fallback, including its PNG, separately."""
    boundaries = (
        (scene, "expose", "exposure"),
        (anatomy, "analyse", "anatomy"),
        (anatomy, "project", "projection"),
        (body, "arrange", "sort_and_geometry"),
        (body, "expose", "material"),
        (light, "field", "optical_graph"),
        (motion.Plate, "organ", "tag_and_deposit"),
        (motion.Plate, "deposit", "deposit"),
        (scene, "focus", "focus"),
        (portrait, "background", "room"),
        (motion, "_scatter", "modulation"),
        (water, "mirror", "reflection"),
        (water.Mirror, "reflect", "reflection"),
        (water.Reflection, "paint", "reflection"),
        (motion, "_responses", "composite"),
        (motion.Exposure, "frame", "frame"),
        (media, "_palette", "palette"),
        (media, "_moving", "mask"),
        (media, "_threshold", "bayer"),
        (ImageChops, "add", "offset"),
        (Image.Image, "quantize", "quantize"),
        (media, "_changes", "sparse"),
        (media, "_write", "encoder"),
        (media, "encode", "validation"),
        (motion, "prepare", "setup"),
    )
    sums: defaultdict[str, float] = defaultdict(float)
    stack = ["other"]
    calls: Counter[str] = Counter()

    def wrap(fn: Callable[..., Any], label: str) -> Callable[..., Any]:
        def measured(*args: Any, **kwargs: Any) -> Any:
            group = label
            if label == "offset":
                if kwargs.get("offset") != -128:
                    return fn(*args, **kwargs)
                group = "bayer"
            if label == "quantize":
                if stack[-1] == "palette":
                    return fn(*args, **kwargs)
                if kwargs["dither"] == Image.Dither.FLOYDSTEINBERG:
                    group = "diffusion_and_mapping"
            calls[group] += 1
            stack.append(group)
            t = Clock()
            try:
                return fn(*args, **kwargs)
            finally:
                dt = Clock() - t
                sums[stack.pop()] += dt
                sums[stack[-1]] -= dt

        return measured

    draw = trial.inputs(p)
    expected = _movie(trial, p)
    rounds, times = [], []
    with ExitStack() as patches:
        for module, name, group in boundaries:
            patches.enter_context(patch.object(module, name, wrap(getattr(module, name), group)))
        for _ in range(n):
            calls.clear()
            sums.clear()
            jc.reset()
            t = Clock()
            data = _movie(trial, p)
            dt = Clock() - t
            sums["other"] += dt
            times.append(round(dt * 1000, 4))
            assert abs(sum(sums.values()) - dt) < 1e-6 and data == expected
            assert calls["anatomy"] == calls["projection"] == calls["sort_and_geometry"] == 1
            assert calls["optical_graph"] == 1 + (p.epiphyte is not None)
            assert calls["reflection"] == 1 + 4 + 4 and calls["composite"] == 1
            assert calls["frame"] == len(media.DURATIONS) and calls["encoder"] == 1
            rounds.append({k: round(v * 1000, 4) for k, v in sums.items()})
    pngs, keys = [], []
    for _ in range(n):
        jc.reset()
        t = Clock()
        key = media.fingerprint(flow.fingerprint(*draw), trial.kind)
        keys.append(jc.ms(t))
        t = Clock()
        png = flow.paint(*draw)
        pngs.append(jc.ms(t))
    return dict(
        wall_ms=jc.stats(times),
        calls=calls,
        stages={k: jc.stats([r[k] for r in rounds]) for k in rounds[0]},
        fallback_ms=jc.stats(pngs),
        fingerprint_ms=jc.stats(keys),
        fingerprint=key.hex(),
        png_sha256=hashlib.sha256(png).hexdigest(),
        **_identity(expected),
    )


async def parallel(trial: study.Trial, p: Structure, n: int, large: jc.Case | None) -> Report:
    """The real idle admission, with an optional 71,472 + 8,260 node still."""
    samples: list[float] = []
    rounds: list[Report] = []
    total: list[float] = []
    movies: list[float] = []
    stills: list[float] = []
    digests = set()
    jobs = 2 if large else 1

    def timed(work: Callable[[], bytes], spans: list[float]) -> bytes:
        # Start inside the worker, after both have reached the barrier.
        start = Clock()
        data = work()
        spans.append(jc.ms(start))
        return data

    for _ in range(n):
        cache = flow.RenderCache()
        barrier = threading.Barrier(jobs, timeout=30)
        movie = partial(jc.simultaneous, barrier, partial(timed, partial(_movie, trial, p), movies))
        done = asyncio.Event()
        lag: list[float] = []
        ticker = asyncio.create_task(jc.lag_probe(done, lag))
        await asyncio.sleep(0)
        t = Clock()
        clip = asyncio.create_task(cache.try_animation(movie))
        if large:
            await asyncio.sleep(0)
            assert cache.animating
            draw = partial(jc.simultaneous, barrier, partial(timed, large.draw("production"), stills))
            png = await cache.get(flow.digest(("large", large.tag)), draw)
        data = await clip
        total.append(jc.ms(t))
        done.set()
        await ticker
        assert data and not cache.animating and cache.peak == jobs
        assert cache.misses == jobs - 1 and not cache.hits and not cache.shared
        digests.add((hashlib.sha256(data).digest(), hashlib.sha256(png).digest() if large else None))
        cache.stop()
        samples.extend(lag)
        rounds.append(jc.stats(lag, ticker=True))
    assert data and len(digests) == 1
    return dict(
        wall_ms=jc.stats(total),
        movie_ms=jc.stats(movies),
        still_ms=jc.stats(stills) if stills else None,
        peak=cache.peak,
        lag_ms=jc.stats(samples, ticker=True),
        lag_over_ms={k: sum(t > k for t in samples) for k in LIMITS},
        lag_by_round=rounds,
        png_sha256=hashlib.sha256(png).hexdigest() if large else None,
        **_identity(data),
    )


def worker(task: str, tag: str, variant: str, jobs: int, n: int) -> None:
    """Announce RSS only after constructing the real inputs for this row."""
    trial = TRIALS[tag]
    life = trial.transition()[1]
    large = jc.scenario("71472") if jobs == 2 else None
    description = dict(
        inputs=jc.Case(tag, life, trial.water).metadata(),
        trial=asdict(trial),
        kind=trial.kind,
        jobs=jobs,
        still=large.metadata() if large else None,
        variant=variant,
    )
    gc.collect()
    description.update(
        loaded_kib=jc.rss(os.getpid()),
        prior_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    print(json.dumps(description), flush=True)
    assert input() == "go"
    if task == "parallel":
        result = asyncio.run(parallel(trial, life.plant, n, large))
    elif task == "profile":
        result = profile(trial, life.plant, n)
    elif task == "codec":
        result = codec(trial, life.plant, n, variant)
    else:
        result = series(trial, life.plant, n)
    result.update(final_kib=jc.rss(os.getpid()), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(result), flush=True)


def run() -> None:
    """Report unrounded observations where meaningful and raw timing series."""
    if not __debug__:
        raise RuntimeError("Enable worker synchronization and parity checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=DEFAULTS)
    parser.add_argument("tags", nargs="*")
    parser.add_argument("--repeat", type=int)
    args = parser.parse_args()
    defaults, count = DEFAULTS[args.task]
    n = args.repeat if args.repeat is not None else count
    if n < 1 or any(tag not in TRIALS for tag in args.tags):
        parser.error(f"Use positive repeats and one or more of {tuple(TRIALS)}")
    rows = []
    for i, tag in enumerate(args.tags or defaults):
        variants = ("resonance",) + (study.CONTROLS if args.task == "codec" else ())
        for name in variants if i % 2 == 0 else reversed(variants):
            for jobs in (1, 2) if args.task == "parallel" else (1,):
                row = lumen.isolated(ROOT, args.task, tag, n, name, jobs, driver=__file__)
                print(
                    tag, name, jobs, row["wall_ms"]["median"], row["extra_kib"], file=sys.stderr, flush=True
                )
                rows.append(row)
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                platform=platform.platform(),
                pillow=Image.__version__,
                zlib=features.version_codec("zlib"),
                webp=features.version("webp"),
                task=args.task,
                repeat=n,
                cases=rows,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["_child"]:
        worker(sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7]))
    else:
        run()
