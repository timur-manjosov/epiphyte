"""Terminate only a dedicated test process, on a fresh and validated three-life fixture.

No path argument or production option. The parent in lab.cuts owns the
directory, records the expected exit code, reopens SQLite and removes the
fixture. The interrupted process cannot tidy up or roll back in Python.
"""

from __future__ import annotations

import asyncio
import json
import os
import sqlite3
import sys
from collections.abc import Callable
from contextlib import ExitStack, closing
from dataclasses import asdict
from functools import partial
from pathlib import Path
from typing import Never
from unittest.mock import patch

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import backup
import baseline
import clearwater
import history
import ledger
import observation
import storage
from lab import nord, offline, preservation, transport

NOT_CAPTURED = ("before-backup", "copying", "backed-up", "capturing", "out-of-space")
UNCOMMITTED = (*NOT_CAPTURED, "before-commission", "commissioning")
COMMISSIONED = ("before-checkpoint", "busy", "before-verify", "loading")
PENDING = ("archiving", "writing-tick")
DONE = ("successor-committed", "tick-committed")
ADVANCING = (*PENDING, *DONE)
POINTS = (*UNCOMMITTED, *COMMISSIONED, *ADVANCING)
PREVIOUS = "rollback.db"


def subject(point: str) -> int:
    """The shoot for normal growth and the dead individual for succession."""
    return 16 if point in ("archiving", "successor-committed") else 9


def code(point: str) -> int:
    """Separate an expected abrupt exit from a tool error or an unrelated signal."""
    return 71 + POINTS.index(point)


def _exit(point: str, **facts: object) -> Never:
    os.write(1, json.dumps(dict(point=point, **facts), allow_nan=False).encode())
    os._exit(code(point))


class _Pages(sqlite3.Connection):
    """Request a callback between real SQLite backup pages."""

    def backup(
        self,
        target: sqlite3.Connection,
        *,
        pages: int = -1,
        progress: Callable[[int, int, int], object] | None = None,
        name: str = "main",
        sleep: float = 0.25,
    ) -> None:
        def copied(status: int, remaining: int, total: int) -> None:
            if 0 < remaining < total and status == sqlite3.SQLITE_OK:
                _exit("copying", remaining=remaining, total=total)

        super().backup(target, pages=1, progress=copied, name=name, sleep=sleep)


def _capture(value: history.Portrait, db: sqlite3.Connection) -> None:
    _insert(value, db)
    if db.in_transaction:
        _exit("capturing" if value.kind == "baseline" else "archiving")


_insert = history.Portrait.insert


def _markers(db: sqlite3.Connection, key: bytes, bad: set[int]) -> None:
    _convert(db, key, bad)
    if db.in_transaction and ledger.exists(db):
        _exit("commissioning")


_convert = ledger.migrate


def _stage(stack: ExitStack, path: Path, point: str) -> None:
    """Place one cut. A busy reader and a full page budget use actual SQLite errors."""
    capture = storage.Storage.capture_baseline
    original = storage.Storage.commission
    copy = backup.backup
    limit = storage.Storage.checkpoint

    def stop(*args: object, **kwargs: object) -> Never:
        _exit(point)

    def backed_up(source: Path, target: Path) -> Never:
        copy(source, target)
        _exit(point)

    def limited(store: storage.Storage, at: float) -> tuple[int, int]:
        db = store._connection
        pages = db.execute("PRAGMA page_count").fetchone()[0]
        if db.execute(f"PRAGMA max_page_count={pages}").fetchone()[0] != pages:
            raise ValueError("Missing SQLite page limit")
        try:
            return capture(store, at)
        except sqlite3.OperationalError as error:
            if error.sqlite_errorcode != sqlite3.SQLITE_FULL:
                raise
            _exit(point, pages=pages, error="SQLITE_FULL")

    def pinned(store: storage.Storage, key: bytes) -> None:
        reader = stack.enter_context(closing(sqlite3.connect(backup.read_only_uri(path), uri=True)))
        reader.execute("BEGIN")
        reader.execute("SELECT COUNT(*) FROM plant_state").fetchone()
        original(store, key)

    def obstructed(store: storage.Storage, timeout: float) -> storage.CheckpointResult:
        result = limit(store, timeout)
        if result.busy:
            _busy.update(asdict(result))
        return result

    targets = {
        "before-backup": (baseline, "capture", stop),
        "copying": (sqlite3, "connect", partial(sqlite3.connect, factory=_Pages)),
        "backed-up": (backup, "backup", backed_up),
        "capturing": (history.Portrait, "insert", _capture),
        "out-of-space": (storage.Storage, "capture_baseline", limited),
        "before-commission": (storage.Storage, "commission", stop),
        "commissioning": (ledger, "migrate", _markers),
        "before-checkpoint": (storage.Storage, "checkpoint", stop),
        "before-verify": (clearwater, "verify", stop),
        "loading": (storage.Storage, "load_all_yearly_rings", stop),
    }
    if point == "busy":
        stack.enter_context(patch.object(storage.Storage, "commission", pinned))
        stack.enter_context(patch.object(storage.Storage, "checkpoint", obstructed))
    elif point in targets:
        owner, attr, operation = targets[point]
        stack.enter_context(patch.object(owner, attr, operation))


_busy: dict[str, int] = {}


async def _live(path: Path, key: Path, point: str) -> None:
    clock = transport.Clock(nord.CAPTURE)
    guild = subject(point)
    async with transport.session(path, key, clock, transport.Messages()) as client:
        for _ in range(observation.STEP // observation.PULSE - 1):
            clock.advance(observation.PULSE)
            await client.advance_life(guild, clock.wall)
        clock.advance(observation.PULSE - 1)
        await client.advance_life(guild, clock.wall)
        c = client._states[guild].clock
        if not c or c.elapsed != observation.STEP - 1:
            raise ValueError("Missing observation prefix")
        write = storage.Storage._write_state

        def in_transaction(store: storage.Storage, state: storage.GuildState, encoded: str) -> None:
            write(store, state, encoded)
            if store._connection.in_transaction:
                _exit("writing-tick")

        def published(*args: object) -> Never:
            _exit(point)

        with ExitStack() as stack:
            if point == "archiving":
                stack.enter_context(patch.object(history.Portrait, "insert", _capture))
            if point == "writing-tick":
                stack.enter_context(patch.object(storage.Storage, "_write_state", in_transaction))
            if point in DONE:
                stack.enter_context(patch.object(client, "_after_step", published))
            clock.advance(1)
            await client.advance_life(guild, clock.wall)


def _validate(root: Path, path: Path, key: Path) -> None:
    if (
        not root.name.startswith("lucent-")
        or root != Path.home()
        or str(root) != os.getenv("TMPDIR")
        or set(root.iterdir()) != {path, key}
        or any(p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1 for p in (path, key))
    ):
        raise ValueError("Expected disposable storage")
    with preservation.read(path) as db:
        rows = db.execute("SELECT guild_id,structure FROM plant_state ORDER BY guild_id")
        if ledger.exists(db):
            raise ValueError("Expected an uncommissioned cohort")
        for (number, raw), (i, case) in zip(rows, nord.cohort(True), strict=True):
            if number != i or storage.decode_structure(raw) != nord.grow(case)[0]:
                raise ValueError("Unexpected interruption subject")


def _run(point: str) -> None:
    offline.isolate()
    if point not in POINTS:
        raise ValueError("Unknown cut")
    root = Path.cwd()
    path, key = root / nord.NAME, root / "synthetic.key"
    _validate(root, path, key)
    with ExitStack() as stack:
        stack.enter_context(patch.object(baseline, "time", transport.Clock(nord.CAPTURE)))
        _stage(stack, path, point)
        try:
            result = clearwater.upgrade(path, root / PREVIOUS, key.read_bytes())
        except RuntimeError as err:
            if point == "busy" and _busy and str(err).startswith("Checkpoint busy"):
                _exit(point, checkpoint=_busy)
            raise
        if result == (3, 0) and (point == "loading" or point in ADVANCING):
            asyncio.run(_live(path, key, point))
        raise RuntimeError("Expected interruption was never reached")


if __name__ == "__main__":
    _run(*sys.argv[1:])
