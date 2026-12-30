"""Measure the shared delivery path with disposable inputs and local transports.

    python bench/lumenflow_delivery.py mixed --base ../base --repeat 5
    python bench/lumenflow_delivery.py ack --base ../base --repeat 4

Compare Aureole to the Lumenflow merge. For the historical comparison
to Jadeweave run the 67d4e7e edition instead. The driver alternates
fresh interpreters. No client connects to Discord.
"""

from __future__ import annotations

import argparse
import asyncio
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
import jadeweave_delivery as delivery

import bot
import flow
import identity
import observation
import storage
import structure

Report = dict[str, Any]
Clock = time.perf_counter


def _coverage(spans: list[tuple[float, float]]) -> Report:
    """Sum worker time separately from the wall time covered by their union."""
    end = covered = total = 0.0
    for a, b in sorted(spans):
        covered += max(0, b - max(end, a))
        total += b - a
        end = max(b, end)
    return dict(calls=len(spans), sum_ms=round(total * 1000, 4), union_ms=round(covered * 1000, 4))


async def mixed(root: Path) -> Report:
    """Trace actual painter and mock endpoint intervals in the Jadeweave run."""
    original, endpoint = flow.paint, delivery.Endpoint.channel
    tick = bot.EpiphyteClient.metabolic_tick
    paints: list[list[tuple[float, float]]] = [[]]
    sends: list[list[tuple[float, float]]] = [[]]
    portraits: list[list[tuple[structure.Structure, float, float, bool]]] = [[]]
    # The 1.3 harness samples wall time once at setup and once before
    # staging each tick. Give both checkouts identical observation times.
    # perf_counter, the loop clock and the cache clock stay real.
    epoch = 1_798_761_600.0
    hour = -1

    def stage() -> float:
        nonlocal hour
        hour += 1
        return epoch + hour * 3600

    def monotonic() -> float:
        return 600 + hour * 3600

    def render(
        p: structure.Structure,
        m: float,
        voice: float,
        rings: tuple[structure.Ring, ...],
        wind: bool,
        *phase: int,
    ) -> bytes:
        assert not rings and phase in ((), (0,))  # January for either checkout
        start = Clock()
        png = original(p, m, voice, rings, wind, *phase)
        paints[-1].append((start, Clock()))
        portraits[-1].append((p, m, voice, wind))
        return png

    def channel(self: delivery.Endpoint, number: int) -> SimpleNamespace:
        ch = endpoint(self, number)
        post, edit = ch.send, ch.get_partial_message(0).edit

        async def send(**kwargs: Any) -> Any:
            start = Clock()
            result = await post(**kwargs)
            sends[-1].append((start, Clock()))
            return result

        async def change(**kwargs: Any) -> Any:
            start = Clock()
            result = await edit(**kwargs)
            sends[-1].append((start, Clock()))
            return result

        return SimpleNamespace(send=send, get_partial_message=lambda _: SimpleNamespace(edit=change))

    async def biology(self: bot.EpiphyteClient) -> None:
        # The previous publish has fully drained before each tick.
        paints.append([])
        sends.append([])
        portraits.append([])
        await tick(self)

    key = root / "synthetic.key"
    key.touch(mode=0o600)
    key.write_bytes(bytes(range(32)))
    synthetic = SimpleNamespace(time=lambda: epoch + hour * 3600, monotonic=monotonic)
    schedule = SimpleNamespace(time=stage, monotonic=monotonic, perf_counter=Clock)
    with (
        patch.dict(os.environ, {identity.KEY_ENV: str(key)}),
        patch.object(delivery, "time", schedule),
        patch.object(bot, "time", synthetic),
        patch.object(flow, "paint", render),
        patch.object(delivery.Endpoint, "channel", channel),
        patch.object(bot.EpiphyteClient, "metabolic_tick", biology),
    ):
        result = await delivery.run(root)
    assert hour == 3 and len(paints) == len(sends) == 4 and result["saved"] == 48
    assert sum(map(len, paints[1:])) == result["renders"]
    result["paints"] = [_coverage(spans) for spans in paints]
    result["mock"] = [_coverage(spans) for spans in sends]
    # Compare every exposure independently of worker completion order.
    # Hash the immutable inputs only after the timed delivery is over.
    result["portraits"] = [
        flow.digest(sorted((flow._body(p).hex(), m, v, w) for p, m, v, w in batch)).hex()
        for batch in portraits
    ]
    return result


async def ack(tag: str) -> Report:
    """Schedule eight real slash callbacks just as both rendering slots fill."""
    case = jc.scenario(tag)
    p, water = case.p, case.water
    wall = 1_798_761_600.0
    state = storage.GuildState(1, p, water, wall, 100, 55, clock=observation.Clock(wall))
    client = bot.client
    client._states[1] = state
    loop = asyncio.get_running_loop()
    started = asyncio.Event()

    def both_started() -> None:
        loop.call_soon_threadsafe(started.set)

    gate = threading.Barrier(2, action=both_started, timeout=30)
    cache = client._cache
    expected = flow._body(p)
    pending = []
    for wind in (False, True):
        key = flow.fingerprint(p, water, 0.0, (), wind)
        worker = partial(jc.simultaneous, gate, case.draw("production", wind))
        pending.append(asyncio.create_task(cache.get(key, worker)))
    await asyncio.wait_for(started.wait(), timeout=30)
    assert cache.peak == flow.RENDERS == 2
    late, entered, complete = [], [], []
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
            assert kwargs["ephemeral"] and kwargs["file"].fp.getvalue().startswith(b"\x89PNG")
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

    # Match the wall reading used to prepare the painter keys. The cache,
    # the event loop and all instrument clocks continue to use real time.
    with patch.object(bot, "time", SimpleNamespace(time=lambda: wall, monotonic=time.monotonic)):
        start = Clock()
        await asyncio.gather(*pending, *(invoke(start + i * 0.0125) for i in range(8)))
    done.set()
    await probe
    assert len(late) == len(entered) == len(complete) == 8
    assert client.state(1) == state and flow._body(p) == expected
    assert cache.misses == 2 and cache.shared + cache.hits == 8
    result = dict(
        tag=tag,
        scheduled_ms=late,
        callback_ms=entered,
        done_ms=complete,
        lag_ms=jc.stats(samples, ticker=True),
        lag_over_ms={k: sum(t > k for t in samples) for k in (15, 30, 50, 100, 200)},
        body=expected.hex(),
        guest=len(p.epiphyte.structure.nodes) if p.epiphyte else 0,
        shared=cache.shared,
        hits=cache.hits,
        misses=cache.misses,
    )
    await client.close()
    return result


def run() -> None:
    """Compare the pinned revision and current code in alternating order."""
    from aureole_baseline import BASE, verify

    if not __debug__:
        raise RuntimeError("The benchmark requires its delivery and equality checks")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("mixed", "ack"))
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("Use a positive repeat count")
    revisions = (("before", verify(args.base)), ("after", Path(__file__).resolve().parents[1]))
    rows = []
    for tag in ("dense", "71472") if args.task == "ack" else ("mixed",):
        for i in range(args.repeat):
            row: Report = dict(tag=tag, run=i + 1)
            for name, path in revisions if i % 2 == 0 else reversed(revisions):
                cmd = [sys.executable, "-I", __file__, "_child", str(path), tag]
                sample = json.loads(subprocess.check_output(cmd))
                row[name] = sample
                summary = sample.get("medians", sample.get("scheduled_ms"))
                print(tag, i + 1, name, summary, file=sys.stderr, flush=True)
            if args.task == "mixed":
                assert row["before"]["inputs"] == row["after"]["inputs"]
                assert row["before"]["portraits"] == row["after"]["portraits"]
                assert row["before"]["final"] == row["after"]["final"]
            else:
                assert row["before"]["body"] == row["after"]["body"]
            rows.append(row)
    print(json.dumps(dict(baseline=BASE, task=args.task, cases=rows), indent=2))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_child"]:
        assert Path(bot.__file__).resolve().parent == Path(sys.argv[2])
        with tempfile.TemporaryDirectory() as work:
            tag = sys.argv[3]
            print(json.dumps(asyncio.run(mixed(Path(work)) if tag == "mixed" else ack(tag))))
    else:
        run()
