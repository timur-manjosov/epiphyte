"""Isolated, offline comparisons of two complete trees with identical bodies.

    python bench/lumenflow_cost.py series --base ../base > series.json
    python bench/lumenflow_cost.py parallel --base ../base > parallel.json
    python bench/lumenflow_cost.py cache --base ../base > cache.json
    python bench/lumenflow_cost.py study > studies.json
    python bench/lumenflow_cost.py profile > stages.json

Use these commands at 67d4e7e for the historical comparison. The Aureole
driver reuses the process, sampling and profiling tools in this module.
Use a trusted git archive of the Jadeweave merge for --base. Each experiment
also accepts positional scenario names and --repeat N. Run one at a time.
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
import select
import subprocess
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, ExitStack, contextmanager, nullcontext
from pathlib import Path
from typing import Any

from PIL import Image, features

# Under -I, start with the chosen checkout's benchmark, which imports
# its own project and synthetic scenarios. Never mix the two packages.
sys.path.insert(
    0,
    str(Path(sys.argv[2]) / "bench")
    if __name__ == "__main__" and sys.argv[1:2] == ["_child"]
    else str(Path(__file__).resolve().parent),
)

import jadeweave_cost as jc
import jadeweave_study as lives

import flow
import jadeweave
import render
import structure as s

CURRENT = Path(__file__).resolve().parents[1]
CHILD = __name__ == "__main__" and sys.argv[1:2] == ["_child"]
ROOT = Path(sys.argv[2]) if CHILD else CURRENT
Report = dict[str, Any]
Clock = time.perf_counter
SIZES = ("first", "dense", *jc.STANDARD)
STATES = ("dry", "middle", "wet", "voice0", "voice5", "voice6", "scar", "bloom", "fruit", "tipless", "dead")
SEEDS = ("seed00", "seed40", "seed75", "seed100")
EXPOSURES = ("flower08", "flower15", "flower40", "flower86")
PLATES = ("first", "dense", "scar", "bloom", "tipless", "dead", "dry", "11926", *EXPOSURES)
BATCHES = {
    "series": (SIZES + STATES + SEEDS, 24),
    "study": (PLATES, 24),
    "profile": (("first", "dense", "voice6", "scar", "bloom", "11926", "71472"), 5),
    "parallel": (("dense", "37762", "71472"), 9),
    "cache": (("seed75", *SIZES), 24),
}


def fixture(tag: str) -> tuple[jc.Case, float]:
    """Resolve the same synthetic case within either revision."""
    if tag in SEEDS:
        return jc.Case(tag, lives.start(0x5C3BD2E568EC61EE), int(tag[4:]) / 100), 0.0
    if tag in EXPOSURES:
        return jc.Case(tag, lives.standard(360, 1), int(tag[6:]) / 100), 1.0
    if tag in ("tipless", "dead"):
        life = lives.start(42).advance(100).advance(6 if tag == "tipless" else 250, 0)
        assert not life.plant.active_tips and s.is_dead(life.plant) == (tag == "dead")
        return jc.Case(tag, life, 0.8), 1.0
    if tag in ("voice0", "voice5", "voice6"):
        return jc.Case(tag, lives.standard(700), 0.75), int(tag[-1]) / 6
    if tag not in jc.SIZES + jc.EXTRA:
        raise ValueError(f"Unknown scenario {tag}")
    return jc.scenario(tag), 0.0


def _trial(case: jc.Case, voice: float, count: int) -> Report:
    """One warmup, then one permit per call. IPC is outside the timings."""
    p, water = case.p, case.water
    g = s.genome_from_seed(p.seed)
    times, identity, cpu = [], [], []
    expected = render.render(p, water, g, voice, False).getvalue()
    key = flow.fingerprint(p, water, voice, (), False)
    print("ready", flush=True)
    for _ in range(count):
        assert input() == "draw"
        jc.reset()
        c = time.process_time()
        t = Clock()
        png = render.render(p, water, g, voice, False).getvalue()
        times.append(jc.ms(t))
        cpu.append(round(1000 * (time.process_time() - c), 4))
        assert png == expected
        t = Clock()
        actual = flow.fingerprint(p, water, voice, (), False)
        identity.append(jc.ms(t))
        assert key == actual
        print("done", flush=True)
    return dict(
        wall_ms=jc.stats(times),
        cpu_ms=jc.stats(cpu),
        fingerprint_ms=jc.stats(identity),
        png_bytes=len(expected),
        png_sha256=hashlib.sha256(expected).hexdigest(),
    )


def worker(task: str, tag: str, variant: str, jobs: int, n: int) -> None:
    """Expose the measurement boundary after the loaded body and imports."""
    case, voice = fixture(tag)
    assert Path(render.__file__).resolve().parent == ROOT
    assert Path(jadeweave.__file__).resolve().parents[1] == ROOT
    context: AbstractContextManager[None]
    if task == "study":
        from lumenflow_study import study

        context = study(variant)
    else:
        context = nullcontext()
    inputs = case.metadata() | dict(seed=case.p.seed, voice=voice, spread=s.root_spread(voice), wind=False)
    gc.collect()
    print(
        json.dumps(
            dict(
                inputs=inputs,
                projection=render.projection(case.p),
                jobs=jobs,
                variant=variant,
                loaded_kib=jc.rss(os.getpid()),
                prior_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            )
        ),
        flush=True,
    )
    assert input() == "go"
    with context:
        if task == "parallel":
            assert not voice
            result = asyncio.run(jc.workload(case, "production", jobs, n))
        elif task == "cache":
            assert not voice
            result = asyncio.run(jc.reuse(case, n))
        elif task == "study":
            # The parent samples RSS independently, including the first draw.
            timings = []
            digests = set()
            p, water = case.p, case.water
            g = s.genome_from_seed(p.seed)
            for _ in range(n):
                jc.reset()
                start = Clock()
                png = render.render(p, water, g, voice, False).getvalue()
                timings.append(jc.ms(start))
                digests.add(hashlib.sha256(png).hexdigest())
            assert len(digests) == 1
            result = dict(wall_ms=jc.stats(timings), png_sha256=digests.pop(), png_bytes=len(png))
        else:
            result = _trial(case, voice, n)
    result.update(final_kib=jc.rss(os.getpid()), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(result), flush=True)


class Peer:
    """One disposable interpreter and its line-oriented synchronization pipe."""

    def __init__(self, process: subprocess.Popen[str]) -> None:
        self.process = process
        self.row: Report = json.loads(self.receive())

    def send(self, line: str) -> None:
        assert self.process.stdin
        print(line, file=self.process.stdin, flush=True)

    def receive(self) -> str:
        assert self.process.stdout
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError(f"Worker exited with status {self.process.wait()}")
        return line.strip()

    def finish(self) -> Report:
        self.row.update(json.loads(self.receive()))
        assert self.process.wait() == 0
        return self.row


@contextmanager
def peer(
    root: Path, task: str, tag: str, n: int, variant: str, jobs: int = 1, *, driver: str = __file__
) -> Iterator[Peer]:
    """Do not leave a child waiting for a command if a comparison fails."""
    cmd = [sys.executable, "-I", driver, "_child", str(root), task, tag, variant, str(jobs), str(n)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        try:
            yield Peer(proc)
        finally:
            if proc.poll() is None:
                proc.terminate()


def alternate(root: Path, tag: str, n: int) -> Report:
    """Match inputs before measuring. Balance A/B and B/A to reduce drift."""
    with peer(root, "series", tag, n, "before") as a, peer(CURRENT, "series", tag, n, "after") as b:
        assert a.row["inputs"] == b.row["inputs"] and a.row["projection"] != b.row["projection"]
        for proc in (a, b):
            proc.send("go")
            assert proc.receive() == "ready"
        for i in range(n):
            for proc in (a, b) if i % 2 == 0 else (b, a):
                proc.send("draw")
                assert proc.receive() == "done"
        before, after = a.finish(), b.finish()
    return dict(tag=tag, before=before, after=after)


def isolated(
    root: Path, task: str, tag: str, n: int, variant: str, jobs: int, *, driver: str = __file__
) -> Report:
    """Sample current resident pages from outside the measured process."""
    with peer(root, task, tag, n, variant, jobs, driver=driver) as proc:
        readings = [proc.row["loaded_kib"]]
        proc.send("go")
        source = proc.process.stdout
        assert source
        while not select.select([source], [], [], 0.002)[0]:
            readings.append(jc.rss(proc.process.pid))
        result = proc.finish()
    result.update(
        resident_samples=len(readings),
        sampled_peak_kib=max(readings),
        extra_kib=max(readings) - readings[0],
        high_water_change_kib=result["peak_kib"] - result["prior_peak_kib"],
    )
    return result


def profile(
    tag: str,
    n: int,
    extra: tuple[tuple[Any, str, str], ...] = (),
    reset: Callable[[], None] = jc.reset,
) -> Report:
    """Exclusive nested wall times, replayed separately from normal calls."""
    from unittest.mock import patch

    from jadeweave import (
        anatomy,
        composition,
        foliage,
        leaves,
        light,
        material,
        organs,
        portrait,
        roots,
        wood,
    )

    case, voice = fixture(tag)
    g = s.genome_from_seed(case.p.seed)

    def draw() -> bytes:
        return render.render(case.p, case.water, g, voice, False).getvalue()

    # Each child uses its own renderer. Lucent projects the membranes
    # directly, earlier checkouts use the two intrinsic panels.
    membranes = getattr(jadeweave, "lamina", foliage)
    boundaries: list[tuple[Any, str, str]] = [
        (light, "field", "optical_graph"),
        (anatomy, "analyse", "anatomy"),
        (anatomy, "project", "projection"),
        (anatomy, "branches", "runs"),
        (portrait, "arrange", "marks_and_sort"),
        (leaves, "blade", "blade_geometry"),
        (wood, "sections", "sections"),
        (wood, "paint_arm", "wood_and_silver"),
        (wood, "paint_base", "wood_and_silver"),
        (wood, "_vessel", "vessels"),
        (membranes, "paint_leaf", "membrane"),
        (membranes, "_threads", "shared_veins"),
        (membranes, "_transmit", "vein_sources"),
        (Image.Image, "transform", "leaf_mesh_and_affine"),
        (roots, "fibres", "root_geometry"),
        (roots, "paint", "root_surface_and_source"),
        (organs, "blossom", "petals"),
        (organs, "_nectar", "nectar"),
        (organs, "head", "seed_heads"),
        (composition.Canvas, "deposit", "occlusion"),
        (composition, "scatter", "scattering"),
        (composition.Canvas, "finish", "final"),
        (material, "backdrop", "room"),
        (Image.Image, "save", "png"),
        (flow, "fingerprint", "identity"),
        *extra,
    ]
    if hasattr(jadeweave, "lamina"):
        from aureole import portrait as room_portrait

        boundaries.append((room_portrait, "encode", "png"))
    if hasattr(leaves, "posture"):
        boundaries.append((leaves, "posture", "fan_posture"))
    total: defaultdict[str, float] = defaultdict(float)
    stack = ["setup"]
    calls: Counter[str] = Counter()
    visible = surface = 0
    strip: tuple[int, tuple[int, int]] | None = None
    first = False

    def timed(fn: Callable[..., Any], name: str) -> Callable[..., Any]:
        def measured(*args: Any, **kwargs: Any) -> Any:
            nonlocal visible, surface, strip, first
            # One deposit may split into several disjoint mask pairs.
            # Count both sides but subtract only the visible source's
            # paste. Do not retain either image.
            if name == "visible_paste":
                if stack[-1] != "occlusion" or id(args[0]) not in (surface, visible):
                    return fn(*args, **kwargs)
                mask, origin = args[3], args[2][:2]
                if id(args[0]) == surface:
                    assert strip is None
                    strip = id(mask), origin
                    calls["surface_paste"] += 1
                    calls["blended_pixels"] += mask.width * mask.height
                    return fn(*args, **kwargs)
                assert strip == (id(mask), origin)
                strip = None
                if first:
                    calls["visibility_deposits"] += 1
                    first = False
            calls[name] += 1
            if name == "occlusion":
                visible = id(args[0].visible)
                surface = id(args[0].surface)
                first = True
                patch = args[1]
                calls["tile_pixels"] += patch.width * patch.height
            if name == "leaf_mesh_and_affine":
                size = args[1]
                calls["mesh_pixels" if args[2] == Image.Transform.MESH else "affine_pixels"] += (
                    size[0] * size[1]
                )
            stack.append(name)
            start = Clock()
            try:
                return fn(*args, **kwargs)
            finally:
                dt = Clock() - start
                total[stack.pop()] += dt
                total[stack[-1]] -= dt
                if name == "occlusion":
                    assert strip is None

        return measured

    expected = draw()
    rounds = []
    with ExitStack() as patches:
        for module, attribute, group in boundaries:
            patches.enter_context(patch.object(module, attribute, timed(getattr(module, attribute), group)))
        for _ in range(n):
            reset()
            total.clear()
            calls.clear()
            start = Clock()
            png = draw()
            flow.fingerprint(case.p, case.water, voice, (), False)
            total["setup"] += Clock() - start
            assert png == expected
            rounds.append({k: round(dt * 1000, 4) for k, dt in total.items()})
    return dict(
        tag=tag,
        inputs=case.metadata(),
        voice=voice,
        calls=calls,
        png_bytes=len(expected),
        png_sha256=hashlib.sha256(expected).hexdigest(),
        stages={k: jc.stats([r[k] for r in rounds]) for k in rounds[0]},
    )


def run() -> None:
    """Print JSON on stdout and one progress line per completed case on stderr."""
    from lumenflow_baseline import BASE, verify
    from lumenflow_study import VARIANTS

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
    if task not in ("study", "profile") and args.base is None:
        parser.error("Supply --base with the trusted Jadeweave export")
    base = verify(args.base) if args.base else CURRENT
    rows = []
    for i, tag in enumerate(args.tags or defaults):
        if task == "series":
            row = alternate(base, tag, n)
            rows.append(row)
            print(
                tag, *(row[v]["wall_ms"]["median"] for v in ("before", "after")), file=sys.stderr, flush=True
            )
        elif task == "profile":
            rows.append(profile(tag, n))
            print(tag, "profiled", file=sys.stderr, flush=True)
        else:
            for jobs in (1, 2) if task == "parallel" else (1,):
                if task == "study":
                    order = [(name, CURRENT) for name in VARIANTS]
                else:
                    order = [("before", base), ("after", CURRENT)]
                offset = (i + jobs - 1) % len(order)
                group = {}
                for name, root in order[offset:] + order[:offset]:
                    result = isolated(root, task, tag, n, name, jobs)
                    print(tag, name, jobs, result["extra_kib"], file=sys.stderr, flush=True)
                    group[name] = result
                assert all(item["inputs"] == result["inputs"] for item in group.values())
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
