"""Stop the actual Vesper release with a GIF visible. Restore a static Lucent writer."""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import control, offline
from lab.control import Report

EDGES = ("first_growth", "flowering")


async def display(root: Path, kind: str) -> Report:
    """Perform a real hour on one confirmed route. No animation evidence is injected."""
    import flow
    import observation
    import structure as s
    import vesper
    from lab import receipts, transport

    if kind not in EDGES or any(root.iterdir()):
        raise ValueError("Expected one isolated opening and an empty volume")
    clock, book = transport.Clock(), transport.Messages()
    steps = 0 if kind == "first_growth" else s.BLOOM_HEALTHY_STEPS - 1
    plant = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, steps)
    path, key = receipts.prepare(root, [(plant, 1.0)], clock)
    async with transport.session(path, key, clock, book, motion=True) as client:
        await transport.publish(client)
        for _ in range(observation.STEP // observation.PULSE):
            clock.advance(observation.PULSE)
            await client.metabolic_tick()
        await client._outbox.join()
        book.confirm(client)
        moment = client._openings[1].moment
        if (
            book.calls["gif"] != 1
            or book.calls["posts"] != 1
            or book.calls["edits"] != 1
            or moment.event.kind != kind
            or not moment.displayed(clock.mono)
        ):
            raise ValueError("Missing or repeated opening")
        body = flow._body(client._states[1].structure).hex()
        remote = receipts.record_remote(client, book)
    if remote[0]["filename"] != "plant.gif" or book.at(1001).attachment.filename != "plant.gif":
        raise ValueError("Expected an outstanding GIF after shutdown")
    return dict(
        event=kind,
        body=body,
        version=vesper.VERSION,
        stopped=clock.wall,
        remote=remote,
        calls=dict(book.calls),
        gif=remote[0]["content"],
        bytes=remote[0]["size"],
    )


async def reopen(root: Path, before: Report) -> Report:
    """Match the old confirmed edit to a CURRENT static rendering after a real restore."""
    import backup
    import bot
    import clearwater
    import flow
    from lab import preservation, receipts, transport

    clock, book = transport.Clock(before["stopped"] + 2 * 86400), transport.Messages()
    source, key = root / "population.db", root / "synthetic.key"
    with offline.work() as safe, offline.work() as fresh:
        saved = backup.backup(source, safe / "current.db")
        replica = backup.backup(saved, fresh / "restored.db")
        if clearwater.verify(replica, key.read_bytes()) != (1, 0):
            raise ValueError("Unexpected Vesper restore verdict")
        with (
            patch.object(bot, "_animate", side_effect=AssertionError("Replayed animation")) as attempt,
        ):
            async with transport.session(replica, key, clock, book) as client:
                book.current.update(receipts.restore_remote(client, before["remote"]).current)
                await transport.publish(client, verify=True)
                (view,) = receipts.views(client, book, clock)
                state = client._states[1]
                if (
                    view.body != before["body"]
                    or book.calls["gif"]
                    or book.calls["posts"]
                    or book.calls["edits"] != 1
                    or book.calls["png"] != 1
                    or not state.clock
                    or state.clock.ticks != 1
                    or state.clock.wall != before["stopped"]
                    or client._openings
                    or attempt.called
                ):
                    raise ValueError("Unrecovered opening or wrong observation boundary")
                await receipts.prime(client, clock)
                skips = await receipts.stable(client, book, verify=True)
                result = dict(
                    event=before["event"],
                    body=view.body,
                    ticks=state.clock.ticks,
                    skips=skips,
                    attempts=attempt.call_count,
                    calls=dict(book.calls),
                    projection=view.projection,
                    png=view.content,
                )
        with preservation.read(saved) as old, preservation.read(replica) as new:
            for table in ("plant_state", "life_event", "plant_portrait", "yearly_ring", "observation"):
                sql = f"SELECT * FROM {table} ORDER BY rowid"
                if old.execute(sql).fetchall() != new.execute(sql).fetchall():
                    raise ValueError("Changed history on static recovery")
            events = list(new.execute("SELECT kind,step FROM life_event ORDER BY step"))
            if events[-1] != (before["event"], state.structure.step_count):
                raise ValueError("Missing original edge")
            result["events"] = flow.digest(events).hex()
        return result


def _child(tree: Path, kind: str) -> None:
    offline.isolate()
    here = Path.cwd()
    if not here.name.startswith("lucent-") or here != Path.home() or str(here) != os.getenv("TMPDIR"):
        raise ValueError("Expected private working directory")
    sys.path.insert(0, str(control.vesper(tree)))
    offline.check_imports(tree, ("structure", "bot", "flow", "render", "storage", "vesper"))
    print(json.dumps(asyncio.run(display(here, kind)), allow_nan=False))


def transition(tree: Path, kind: str) -> Report:
    """Only the disposable writer and the confirmed attachment metadata cross processes."""
    with offline.work() as root:
        cmd = [sys.executable, "-I", "-B", __file__, str(control.vesper(tree)), kind]
        before = json.loads(
            subprocess.check_output(cmd, cwd=root, env=offline.environment(root), timeout=180)
        )
        after = asyncio.run(reopen(root, before))
        del before["remote"]
        return dict(before=before, after=after, baseline=control.VESPER)


if __name__ == "__main__":
    _child(Path(sys.argv[1]), sys.argv[2])
