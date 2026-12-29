"""Alternate two offline trees, including identical Aureole load and readers.

    python bench/vesper_delivery.py mixed --base ../aureole
    python bench/vesper_delivery.py voice --base ../aureole
    python bench/vesper_delivery.py ack --base ../aureole --motion cups --queued
    python bench/vesper_delivery.py ack --base ../aureole --motion boundary --queued

Every result comes from a fresh interpreter. The unmodified 1.5 mixed run
has no GIF and the same three 16-guild rounds. The extra reader cases keep
the same two physical permits. A local transport replaces every API call.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

sys.path.insert(
    0,
    str(Path(sys.argv[2]) / "bench")
    if __name__ == "__main__" and sys.argv[1:2] == ["_child"]
    else str(Path(__file__).resolve().parent),
)

import jadeweave_cost as jc
import jadeweave_delivery as fixtures
import lumenflow_cost as lumen
import lumenflow_delivery as legacy
from lumenflow_cost import Clock, Report

import bot
import flow
import observation
import presentation
import storage
import voice


def language() -> Report:
    """One block mean per operation, in microseconds per actual synthetic portrait."""
    cases = fixtures.population()
    for tag in ("bloom", "dead", "fruit", "tipless"):
        case, _ = lumen.fixture(tag)
        cases.append((case.p, case.water))
    states = [voice.read_state(p, m) for p, m in cases]
    result: Report = dict(
        inputs=[(flow._body(p).hex(), m) for p, m in cases],
        count=len(cases),
        passes=64,
    )

    def selection() -> None:
        for state in states:
            voice.title(state)
            voice.passage(state)
            voice.milestone_lines(state)

    def signature() -> None:
        for p, _ in cases:
            voice.signature(p.seed)

    def panel() -> None:
        for p, m in cases:
            presentation.compose(p, m, observation.STEP)

    def greeting() -> None:
        for p, _ in cases:
            voice.germination_greeting(p.seed)

    def state() -> None:
        for p, m in cases:
            voice.read_state(p, m)

    for fn in (state, selection, panel, greeting, signature):
        if fn is signature and not hasattr(voice, "signature"):
            continue
        fn()
        start = time.perf_counter_ns()
        for _ in range(result["passes"]):
            fn()
        result[fn.__name__ + "_us"] = (time.perf_counter_ns() - start) / (
            1000 * len(cases) * result["passes"]
        )
    return result


async def mixed(root: Path) -> Report:
    """Use the original test, checking that pressure actually prevented motion."""
    if not hasattr(bot, "_animate"):
        return await legacy.mixed(root)
    # Enabled, identical synthetic population. The original harness stages
    # all requests together, so ordinary work waits ahead of any opening.
    with (
        patch.dict(os.environ, {bot.GIF_ENV: "1"}),
        patch.object(bot, "_animate", wraps=bot._animate) as observer,
    ):
        result = await legacy.mixed(root)
    assert not observer.called
    return dict(result, animations=observer.call_count)


async def reading(tag: str, queued: bool) -> Report:
    """Same timing as legacy.ack. Admit motion first, never add a third worker."""
    import vesper_study as study

    import vesper

    trial = next(item for item in study.READINGS if item.name == tag)
    subject = trial.transition()[1].plant
    assert vesper.affordable(subject)
    drawing = bot._Drawing(*trial.inputs(subject))
    case = jc.scenario("71472")
    p, water = case.p, case.water
    wall = 1_798_761_600.0
    state = storage.GuildState(1, p, water, wall, 100, 55, clock=observation.Clock(wall))
    client = bot.client
    client._states[1] = state
    loop = asyncio.get_running_loop()
    started = asyncio.Event()

    def signal() -> None:
        loop.call_soon_threadsafe(started.set)

    gate = threading.Barrier(2, action=signal, timeout=30)
    cache = client._cache
    expected = flow._body(p)

    def animate() -> bytes:
        gate.wait()
        clip = bot._animate(drawing, trial.kind)
        assert clip is not None
        return clip.data

    def still(wind: bool) -> asyncio.Task[bytes]:
        key = flow.fingerprint(p, water, 0.0, (), wind)
        draw = case.draw("production", wind)
        return asyncio.create_task(cache.get(key, draw if wind else partial(jc.simultaneous, gate, draw)))

    # Prepare the ordinary key before releasing the barrier. A second
    # static request can wait for either worker to finish in the queue case.
    motion = asyncio.create_task(cache.try_animation(animate))
    pending = [still(False)]
    if queued:
        pending.append(still(True))
    await asyncio.wait_for(started.wait(), timeout=30)
    assert cache.peak == 2 + queued and flow.RENDERS == 2
    late, entered, complete, private = [], [], [], []
    callback: Any = bot.plant.callback
    done = asyncio.Event()
    samples: list[float] = []
    probe = asyncio.create_task(jc.lag_probe(done, samples))

    async def invoke(due: float) -> None:
        await asyncio.sleep(max(0, due - Clock()))

        async def defer(*, ephemeral: bool, thinking: bool) -> None:
            assert ephemeral and thinking
            now = Clock()
            late.append(round(1000 * (now - due), 4))
            entered.append(round(1000 * (now - arrival), 4))

        async def reply(**kwargs: Any) -> None:
            file = kwargs["file"]
            assert kwargs["ephemeral"] and file.filename == "plant.png"
            private.append(file.fp.getvalue())
            kwargs["view"].stop()

        interaction = SimpleNamespace(
            guild_id=1,
            user=SimpleNamespace(id=1),
            extras={},
            response=SimpleNamespace(defer=defer),
            followup=SimpleNamespace(send=reply),
        )
        arrival = Clock()
        await callback(interaction)
        complete.append(jc.ms(due))

    with patch.object(bot, "time", SimpleNamespace(time=lambda: wall, monotonic=time.monotonic)):
        start = Clock()
        await asyncio.gather(motion, *pending, *(invoke(start + i * 0.0125) for i in range(8)))
    done.set()
    await probe
    data = motion.result()
    assert data and len(late) == len(entered) == len(complete) == len(private) == 8
    assert client.state(1) == state and flow._body(p) == expected
    assert cache.misses == 1 + queued and cache.shared + cache.hits == 8
    assert all(png == pending[0].result() for png in private)
    result = dict(
        tag=case.tag,
        scheduled_ms=late,
        callback_ms=entered,
        done_ms=complete,
        lag_ms=jc.stats(samples),
        lag_over_ms={k: sum(t > k for t in samples) for k in (15, 30, 50, 100, 200)},
        body=expected.hex(),
        guest=len(p.epiphyte.structure.nodes) if p.epiphyte else 0,
        shared=cache.shared,
        hits=cache.hits,
        misses=cache.misses,
        peak=cache.peak,
        animation=hashlib.sha256(data).hexdigest(),
        trial=tag,
    )
    await client.close()
    return result


def worker(root: Path, task: str, mode: str, tag: str) -> Report:
    """Import only one tree in the measurement process."""
    for module in (bot, flow, storage, voice, presentation):
        assert module.__file__ and Path(module.__file__).resolve().parent == root
    if task == "voice":
        return language()
    if task == "mixed":
        with tempfile.TemporaryDirectory() as work:
            return asyncio.run(mixed(Path(work)))
    if mode in ("before", "after"):
        # Retain every wake for the pooled percentiles. The original
        # workload calls stats only after stopping its probe.
        original = jc.stats

        def retain(values: list[float], *, ticker: bool = False) -> Report:
            return original(values)

        with patch.object(jc, "stats", retain):
            return asyncio.run(legacy.ack("71472"))
    return asyncio.run(reading(tag, mode == "queued"))


def run() -> None:
    """Order-balanced blocks with the same warmup and identical inputs."""
    import vesper_study as study
    from vesper_baseline import BASE, CURRENT, verify

    if not __debug__:
        raise RuntimeError("Enable load and parity checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("voice", "mixed", "ack"))
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--repeat", type=int, default=6)
    parser.add_argument("--motion", choices=[t.name for t in study.READINGS], default="cups")
    parser.add_argument("--queued", action="store_true", help="Also retain the second static request")
    args = parser.parse_args()
    task = args.task
    if args.repeat < 1:
        parser.error("Use a positive repeat count")
    revisions = [("before", verify(args.base)), ("after", CURRENT)]
    if task == "ack":
        revisions.append(("during", CURRENT))
        if args.queued:
            revisions.append(("queued", CURRENT))
    rows = []
    for i in range(args.repeat):
        row: Report = dict(run=i + 1)
        offset = i % len(revisions)
        order = revisions[offset:] + revisions[:offset]
        if len(revisions) > 2 and (i // len(revisions)) % 2:
            order.reverse()
        for name, path in order:
            cmd = [sys.executable, "-I", __file__, "_child", str(path), task, name, args.motion]
            env = os.environ | {"EPIPHYTE_VESPER_GIF": "1"}
            sample = json.loads(subprocess.check_output(cmd, env=env))
            row[name] = sample
            summary = sample[{"voice": "panel_us", "mixed": "medians", "ack": "scheduled_ms"}[task]]
            print(task, i + 1, name, summary, file=sys.stderr, flush=True)
        for key in {
            "voice": ("inputs",),
            "ack": ("body", "guest"),
            "mixed": ("inputs", "portraits", "final"),
        }[task]:
            assert all(row[name][key] == row["before"][key] for name, _ in revisions)
        if args.queued and task == "ack":
            assert row["during"]["animation"] == row["queued"]["animation"]
        rows.append(row)
    print(json.dumps(dict(baseline=BASE, task=task, cases=rows), indent=2))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_child"]:
        print(json.dumps(worker(Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5])))
    else:
        run()
