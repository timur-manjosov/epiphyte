"""One bounded laboratory job per fresh interpreter. Use scripts/lucent_lab.py."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import platform
import random
import sqlite3
import subprocess
import sys
import time
import zlib
from pathlib import Path
from typing import TypeVar

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import comparison, control, nord, offline, stress
from lab.control import Report

PAIRED = ("smoke", "standard", "exhaustive", "lifecycle")
PROFILES = (*PAIRED, "stress", "migration")
_SOURCES = ("aureole", "jadeweave", "vesper", "bench", "lab", "scripts", "tests")
_LIMITS = {"smoke": 120, "standard": 600, "exhaustive": 1200, "lifecycle": 7200, "migration": 1800}
T = TypeVar("T")


def checkout() -> Report:
    """Identify both Git HEAD and actual Python inputs. Report local development changes."""
    root = offline.ROOT

    def git(*args: str) -> str:
        command = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args]
        env = dict(
            PATH=os.defpath,
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_NO_LAZY_FETCH="1",
            GIT_ALLOW_PROTOCOL="",
        )
        return subprocess.check_output(command, cwd=root, env=env, timeout=30, text=True).strip()

    if not (root / ".git").exists() or Path(git("rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Run from a local Git checkout of Epiphyte")
    rev = git("rev-parse", "--verify", "HEAD")
    paths = list(root.glob("*.py"))
    for name in _SOURCES:
        paths.extend((root / name).rglob("*.py"))
    check = hashlib.sha256()
    for path in sorted(paths):
        if not path.is_file() or path.resolve() != path:
            raise ValueError("Expected ordinary candidate sources")
        check.update(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes())
    return dict(commit=rev, sources=check.hexdigest(), clean=not git("status", "--porcelain", "--", "*.py"))


def _edition(root: Path) -> Report:
    import discord
    import PIL
    from PIL import features

    import aureole
    import flow
    import render
    import vesper
    import voice

    if root == offline.ROOT:
        info = dict(role="candidate", **checkout())
    else:
        info = dict(role="vesper", commit=control.VESPER, sources=control.sources(root), clean=True)
    return dict(
        **info,
        python=platform.python_version(),
        implementation=sys.implementation.name,
        pillow=PIL.__version__,
        zlib=features.version_codec("zlib"),
        python_zlib=zlib.ZLIB_RUNTIME_VERSION,
        sqlite=sqlite3.sqlite_version,
        discord=discord.__version__,
        model={
            f: hashlib.sha256((root / (f + ".py")).read_bytes()).hexdigest()
            for f in ("structure", "observation", "moisture", "history")
        },
        flow=flow.VERSION[0],
        runtime=list(flow.GROWN_RUNTIME),
        seed=render.FIRSTLIGHT,
        grown=aureole.VERSION,
        annual=render.RINGS,
        annual_runtime=list(flow.RINGS_RUNTIME) if hasattr(flow, "RINGS_RUNTIME") else None,
        voice=voice.VERSION,
        annual_voice=getattr(voice, "ANNUAL_VERSION", "ring-voice/1"),
        media=vesper.VERSION,
    )


def _order(items: list[T], reverse: bool) -> list[T]:
    return items[::-1] if reverse else items


def _run(job: str, reverse: bool, base: Path | None, legacy: Path | None) -> Report:
    if base:
        base = control.vesper(base)
    tree = base if job in PAIRED and base else offline.ROOT
    sys.path[:0] = [str(tree / q) for q in ("", "scripts", "bench")]
    offline.check_imports(
        tree,
        (
            "bot",
            "flow",
            "render",
            "voice",
            "structure",
            "storage",
            "observation",
            "jadeweave",
            "aureole",
            "firstlight",
            "vesper",
            "history",
            "identity",
        ),
    )
    edition = _edition(tree)
    trials: Report = {}
    samples: Report = {}
    details: Report = {}
    metrics: Report = {}
    rng = 9283 if reverse else 41
    settings = dict(
        hash_seed=int(os.environ["PYTHONHASHSEED"]),
        timezone=os.environ["TZ"],
        zone_offset_s=time.timezone,
        order="reverse" if reverse else "forward",
        rng=rng,
        os=platform.system(),
        kernel=platform.release(),
        machine=platform.machine(),
        cpus=os.cpu_count(),
        pid_cpu_clock="process_time_ns",
        wall_clock="perf_counter_ns",
    )
    random.seed(rng)
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    if job in ("smoke", "standard", "lifecycle"):
        from lab import lifetimes, specimens

        if job == "lifecycle":
            cases: list[specimens.Sample] = []
            for plan in _order(list(lifetimes.FAMILIES), reverse):
                views: list[lifetimes.View] = []
                trials["life-" + plan.name] = asyncio.run(lifetimes.follow(plan, views.append))
                cases.extend(specimens.writer(plan, view) for view in views)
            cases.sort(key=lambda q: q.name)
        else:
            cases = specimens.smoke() if job == "smoke" else specimens.standard()
            offline.check_imports(tree, ("jadeweave_study", "vesper_study"))
        specimens.validate(cases)
        for item in _order(cases, reverse):
            row, measure, assets = specimens.examine(item, repeat=job == "smoke")
            samples[item.name], metrics[item.name] = row, measure
            for name, data in assets.items():
                with Path(name).open("xb") as file:
                    file.write(data)
    elif job == "exhaustive":
        from lab import genetics

        for name, seed in _order(list(genetics.plan().items()), reverse):
            trials[name] = genetics.examine(seed)
        trials["lineage"] = genetics.lineage()
        offline.check_imports(tree, ("jadeweave_study", "vesper_voices"))
    elif job == "migration" and base and legacy:
        from lab import passage

        report = passage.run(legacy, base)
        trials[job], details[job] = report["evidence"], report["observations"]
    elif job in stress.CASES:
        report = stress.run(job)
        trials[job] = report["evidence"]
        details[job] = dict(process=report["process"], raw=report["observations"])
    else:
        raise ValueError("Unknown job or missing pinned inputs")
    wall_ms = (time.perf_counter_ns() - start) / 1e6
    cpu_ms = (time.process_time_ns() - cpu) / 1e6
    if edition != _edition(tree):
        raise ValueError("Sources changed during replay")
    return dict(
        edition=edition,
        evidence=dict(trials=trials, samples=samples),
        observations=dict(
            settings=settings, wall_ms=wall_ms, cpu_ms=cpu_ms, metrics=metrics, details=details
        ),
    )


def launch(
    job: str, dest: Path, reverse: bool, base: Path | None = None, legacy: Path | None = None
) -> Report:
    """Run a trusted local task. Copy only generated media out of its disposable home."""
    if job not in (*_LIMITS, *stress.CASES):
        raise ValueError("Unknown job")
    if base:
        base = control.vesper(base)
    if legacy:
        legacy = nord.pin(legacy)
    if (job == "migration" and not (base and legacy)) or (
        job != "migration" and (legacy or (base and job not in PAIRED))
    ):
        raise ValueError("Unexpected job inputs")
    command = [
        sys.executable,
        "-P",
        "-s",
        "-B",
        str(Path(__file__).resolve()),
        job,
        "reverse" if reverse else "forward",
        str(base or ""),
        str(legacy or ""),
    ]
    with offline.work(dest.parent) as temp:
        env = {
            **offline.environment(temp),
            "TZ": "GMT+11" if reverse else "UTC",
            "PYTHONHASHSEED": "378119" if reverse else "7801",
        }
        data = subprocess.check_output(command, cwd=temp, env=env, timeout=_LIMITS.get(job, 3600))
        result: Report = json.loads(data)
        for file in temp.iterdir():
            if file.suffix not in (".png", ".gif") or not file.is_file() or file.is_symlink():
                raise RuntimeError("Unexpected temporary output")
            with (dest / file.name).open("xb") as out:
                out.write(file.read_bytes())
        return result


if __name__ == "__main__":
    offline.replay()
    logging.basicConfig(level=logging.CRITICAL)
    task, order, control_root, nord_root = sys.argv[1:]
    reply = _run(
        task,
        order == "reverse",
        Path(control_root) if control_root else None,
        Path(nord_root) if nord_root else None,
    )
    sys.stdout.buffer.write(comparison.canonical(reply))
