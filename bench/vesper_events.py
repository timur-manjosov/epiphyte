"""Follow actual committed openings through the public outbox, fully offline.

    python bench/vesper_events.py --repeat 6
    python bench/vesper_events.py mixed burst --repeat 12

Synthetic time jumps across the display hold. All timers for measured work
use the real performance clock. The simulated remote accepts a single edit,
including when acknowledgement fails. No command, Discord or production I/O.
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from collections import Counter, defaultdict
from collections.abc import Callable
from contextlib import ExitStack, closing
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, patch

import discord

sys.path.insert(0, str(Path(__file__).resolve().parent))

import jadeweave_cost as jc
from jadeweave_delivery import population
from lumenflow_cost import Clock, Report

import bot
import clearwater
import flow
import history
import identity
import moisture
import observation
import storage
import structure
import vesper
from vesper import media

CASES = ("growth", "bloom", "mixed", "burst", "encoder", "lost", "cancel", "shutdown", "restart")
KEY = bytes(range(32))  # synthetic only


class Transport:
    """One existing message per guild. There is deliberately no post method."""

    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.wall = 1_798_761_600.0 + 40 * 86400
        self.blocked = asyncio.Event()
        self.remote: dict[int, SimpleNamespace] = {}
        self.edits: Counter[str] = Counter()
        self.changes: list[float] = []
        self.ends: dict[int, float] = {}

    def channel(self, channel_id: int) -> SimpleNamespace:
        """Emulate the visible edit and the subsequent attachment evidence."""
        guild = channel_id - 1000
        message = self.remote.setdefault(
            guild, SimpleNamespace(id=2000 + guild, author=SimpleNamespace(id=99), attachments=[])
        )

        async def edit(*, embed: discord.Embed, attachments: list[discord.File]) -> SimpleNamespace:
            start = Clock()
            (file,) = attachments
            file.reset(seek=0)
            assert file.uri == embed.image.url
            fmt = file.filename.split(".")[-1]
            assert fmt in ("gif", "png")
            message.embeds = [embed]
            assert isinstance(file.fp, io.BytesIO)
            message.attachments = [
                SimpleNamespace(
                    filename=file.filename,
                    content_type=f"image/{fmt}",
                    description=file.description,
                    size=len(file.fp.getvalue()),
                )
            ]
            self.edits[fmt] += 1
            self.ends[guild] = Clock()
            self.changes.append(jc.ms(start))
            if fmt == "gif":
                if self.mode == "lost":
                    raise OSError("simulated lost response")
                if self.mode in ("shutdown", "cancel"):
                    self.blocked.set()
                    await asyncio.Future()
            return message

        def partial(number: int) -> SimpleNamespace:
            assert number == message.id
            return SimpleNamespace(edit=edit)

        async def read(number: int) -> SimpleNamespace:
            assert number == message.id
            return message

        return SimpleNamespace(
            guild=SimpleNamespace(me=message.author),
            permissions_for=lambda _: discord.Permissions.all(),
            get_partial_message=partial,
            fetch_message=read,
        )

    def open(self, path: Path) -> bot.EpiphyteClient:
        """Construct a client with commissioned SQLite and the local channel adapter."""
        client = bot.EpiphyteClient()
        client._open_storage(str(path))
        client._connection.user = SimpleNamespace(id=99)  # type: ignore[assignment]
        client._text_channel = AsyncMock(side_effect=self.channel)  # type: ignore[method-assign]
        client._online = True
        for g in client._states:
            client._resume(g)
        return client


def _seeds() -> list[tuple[structure.Structure, float]]:
    """First sixteen distinct seeds that actually cross on this staged hour."""
    plants = []
    level = moisture.decay(1.0, observation.STEP)
    for seed in range(256):
        p = structure.germinate(seed)
        next_p = structure.grow(
            p,
            structure.genome_from_seed(seed),
            level,
            1,
            structure.author_breadth(()),
            structure.temporal_rhythm(()),
            0.0,
            structure.thread_depth(0),
        )
        if history.transitions(p, next_p, 0) == ["first_growth"]:
            plants.append((p, 1.0))
            if len(plants) == 16:
                return plants
    raise AssertionError("Expected sixteen openings")


def _prepare(path: Path, transport: Transport) -> int:
    """Keep the original 16-guild population intact when adding one opening."""
    mode = transport.mode
    seed = structure.germinate(42)
    if mode in ("bloom", "mixed"):
        seed = structure.grow(seed, structure.genome_from_seed(seed.seed), 1.0, 335)
    plants = _seeds() if mode == "burst" else [(seed, 1.0)]
    count = len(plants)
    if mode == "mixed":
        plants.extend(population())
    with closing(storage.Storage(str(path))) as store:
        for i, (plant, water) in enumerate(plants, 1):
            store.save(storage.GuildState(i, plant, water, transport.wall, 1000 + i, 2000 + i))
    assert clearwater.upgrade(path, path.with_suffix(".before"), KEY) == (len(plants), 0)
    return count


def _stage(client: bot.EpiphyteClient, g: int, wall: float) -> None:
    """Checkpoint in actual accepted intervals up to one second before the edge."""
    state = client.state(g)
    store = client._guild_storage(g)
    assert state and state.clock and store
    clock = state.clock
    target = observation.STEP - 1
    while clock.elapsed < target:
        delta = min(observation.MAX_INTERVAL, target - clock.elapsed)
        clock = clock.progress(wall - 1 - (target - clock.elapsed - delta), delta)
        store.checkpoint_time(g, clock)
    client._states[g] = replace(state, clock=clock)
    client._boundaries[g] = observation.Boundary(wall - 1, wall - 1)


def _observe(stack: ExitStack, begin: asyncio.Event) -> dict[str, list[float]]:
    """Nested probes, not additive. The query span runs from SQLite trace to writer return."""
    samples: defaultdict[str, list[float]] = defaultdict(list)
    local = threading.local()
    loop = asyncio.get_running_loop()

    def trace(sql: str) -> None:
        if sql.startswith("SELECT step,seed,version FROM life_event"):
            local.query = Clock()

    def wrap(fn: Callable[..., Any], label: str) -> Callable[..., Any]:
        def measured(*args: Any, **kwargs: Any) -> Any:
            if label == "motion":
                loop.call_soon_threadsafe(begin.set)
            if label == "commit":
                local.query = None
                args[0]._connection.set_trace_callback(trace)
            start = Clock()
            try:
                result = fn(*args, **kwargs)
            finally:
                end = Clock()
                samples[label + "_ms"].append(round(1000 * (end - start), 6))
                if label == "commit":
                    args[0]._connection.set_trace_callback(None)
                    assert local.query is not None
                    samples["witness_ms"].append(round(1000 * (end - local.query), 6))
            if label == "consider" and result:
                # Another guild may take a slot vacated on a fallback. Count
                # the simultaneous windows separately from total admissions.
                samples["windows"].append(len(args[0]._openings))
            return result

        return measured

    for module, name, label in (
        (history, "transitions", "transitions"),
        (storage.Storage, "save_tick", "commit"),
        (bot.EpiphyteClient, "_consider", "consider"),
        (bot.EpiphyteClient, "_still_current", "current"),
        (bot, "_animate", "motion"),
        (flow, "paint", "still"),
        (vesper, "visible", "visible"),
    ):
        stack.enter_context(patch.object(module, name, wrap(getattr(module, name), label)))
    return samples


async def exercise(folder: Path, mode: str) -> Report:
    """Trace delivery from the input boundary through recovery of the static file."""
    path = folder / "observed.db"
    key = folder / "synthetic.key"
    key.touch(mode=0o600)
    key.write_bytes(KEY)
    endpoint = Transport(mode)
    n = _prepare(path, endpoint)
    clock = SimpleNamespace(time=lambda: endpoint.wall, monotonic=lambda: endpoint.wall)
    with (
        patch.dict(os.environ, {bot.GIF_ENV: "1", identity.KEY_ENV: str(key)}),
        patch.object(bot, "time", clock),
        ExitStack() as patches,
    ):
        client = endpoint.open(path)
        try:
            for g in range(1, n + 1):
                await client.refresh_channel_message(g)
            assert endpoint.edits == {"png": n}
            endpoint.edits.clear()
            endpoint.changes.clear()
            endpoint.ends.clear()
            endpoint.wall += observation.STEP
            for g in range(1, n + 1):
                _stage(client, g, endpoint.wall)
            client._cache.stop()
            client._cache = flow.RenderCache()
            begin = asyncio.Event()
            if mode == "encoder":
                patches.enter_context(patch.object(media, "_write", side_effect=ValueError("test encoder")))
            measured = _observe(patches, begin)
            done = asyncio.Event()
            lags: list[float] = []
            probe = asyncio.create_task(jc.lag_probe(done, lags))
            await asyncio.sleep(0)
            start = Clock()
            await client.advance_life(1, endpoint.wall)
            first = jc.ms(start)
            await asyncio.wait_for(begin.wait(), 10)
            if mode == "mixed":
                # The first half arrives as the flower is painted. The
                # remaining eight compete with its return to the still.
                for g in range(2, 10):
                    client._request(g)
            if mode == "burst":
                await asyncio.gather(*(client.advance_life(g, endpoint.wall) for g in range(2, n + 1)))
            biology = jc.ms(start)
            recovery = restart = arrival = 0.0
            if mode in ("cancel", "shutdown"):
                await asyncio.wait_for(endpoint.blocked.wait(), 10)
                if mode == "cancel":
                    (delivery,) = client._outbox.tasks
                    delivery.cancel()
                    await asyncio.gather(delivery, return_exceptions=True)
            if mode != "shutdown":
                await client._outbox.join()
            shown = jc.ms(start)
            peak = client._cache.peak
            if mode in ("restart", "shutdown"):
                await client.close()
                t = Clock()
                client = endpoint.open(path)
                restart = jc.ms(t)
                client._request(1, reconcile=True)
                await client._outbox.join()
            elif mode not in ("encoder", "lost", "cancel"):
                assert client._openings and endpoint.edits["gif"] > 0
                endpoint.wall += vesper.DISPLAY
                t = Clock()
                if mode == "mixed":
                    for g in range(10, 18):
                        client._request(g)
                client._expire_openings()
                await client._outbox.join()
                recovery = jc.ms(t)
                arrival = round(1000 * (endpoint.ends[1] - t), 4)
                assert 0 < arrival <= recovery
            through = jc.ms(start)
            done.set()
            await probe

            assert not client._openings and not client._dirty and not client._retries
            assert not client._return_timer and not client._cache.animating
            store = client._storage
            assert store
            count = store._connection.execute(
                "SELECT COUNT(*) FROM life_event WHERE kind IN ('first_growth', 'flowering')"
            ).fetchone()[0]
            assert count == len(measured["commit_ms"]) == n
            assert endpoint.edits["png"] == len(client._states) == len(endpoint.ends)
            assert all(m.attachments[0].filename == "plant.png" for m in endpoint.remote.values())
            assert len(measured["motion_ms"]) == 1 and endpoint.edits["gif"] == int(mode != "encoder")
            assert peak <= flow.PENDING
            windows = measured.pop("windows")
            assert 1 <= max(windows) <= flow.DELIVERIES and len(windows) <= n
            for g in range(1, n + 1):
                state = client._states[g]
                assert state.clock and state.clock.ticks == 1
                receipt = client._receipts[g]
                assert receipt.status == "sent"
                # Other burst participants sent their only PNG at the
                # original edge, twenty synthetic seconds before the return.
                if mode == "burst" and g != 1:
                    assert receipt.image == flow.fingerprint(state.structure, state.moisture, 0.0, (), False)
                else:
                    assert receipt.image == flow.fingerprint(*client._drawing(state, endpoint.wall))
            return dict(
                tag=mode,
                events=n,
                admitted=len(windows),
                peak_windows=int(max(windows)),
                animations=len(measured["motion_ms"]),
                peak_pending=peak,
                edits=dict(endpoint.edits),
                change_ms=endpoint.changes,
                first_commit_ms=first,
                through_admission_ms=biology,
                first_wave_ms=shown,
                restart_ms=restart,
                return_ms=recovery,
                restored_edit_ms=arrival,
                through_ms=through,
                lag_ms=jc.stats(lags),
                lag_over_ms={k: sum(t > k for t in lags) for k in (15, 30, 50, 100, 200)},
                **measured,
            )
        finally:
            await client.close()


def run() -> None:
    """Use one disposable interpreter and database per observation."""
    if not __debug__:
        raise RuntimeError("Enable load and recovery checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--repeat", type=int, default=3)
    args = parser.parse_args()
    if args.repeat < 1 or any(tag not in CASES for tag in args.cases):
        parser.error(f"Use positive repeats and one or more of {CASES}")
    tags = args.cases or list(CASES)
    rows = []
    for i in range(args.repeat):
        for tag in tags if i % 2 == 0 else reversed(tags):
            cmd = [sys.executable, "-I", __file__, "_child", tag]
            row = json.loads(subprocess.check_output(cmd))
            rows.append(row)
            print(tag, i + 1, row["through_ms"], row["edits"], file=sys.stderr, flush=True)
    print(json.dumps(dict(repeat=args.repeat, cases=rows), indent=2))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_child"]:
        with tempfile.TemporaryDirectory() as work:
            print(json.dumps(asyncio.run(exercise(Path(work), sys.argv[2]))))
    else:
        run()
