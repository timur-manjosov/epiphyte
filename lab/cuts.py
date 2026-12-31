"""Inspect the durable prefix after each real child exit. Run on synthetic Nord data only."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

import backup
import baseline
import clearwater
import history
import identity
import ledger
import storage
from lab import interruption as cut
from lab import nord, offline, preservation, recovery, transport
from lab.control import Report


def _probe(path: Path, key: bytes, guild: int) -> Report:
    """Distinguish empty capture tables from complete pairs and a usable key binding."""
    backup.verify(path)
    with preservation.read(path) as db:
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        active = ledger.exists(db)
        archived = "plant_portrait" in tables
        events = dict(db.execute("SELECT kind,COUNT(*) FROM life_event GROUP BY kind")) if archived else {}
        images = (
            list(db.execute("SELECT kind,digest FROM plant_portrait ORDER BY guild_id,kind"))
            if archived
            else []
        )
        proofs = [digest for kind, digest in images if kind == "baseline"]
        states = list(
            db.execute("SELECT generation,step_count,dead_ticks,structure FROM plant_state ORDER BY guild_id")
        )
        years = list(
            db.execute("SELECT year,ticks,moisture_sum,wood_lost FROM yearly_ring ORDER BY guild_id,year")
        )
        elapsed = ledger.clock(db, guild).elapsed if active else None
        if active and any(
            row[0] for row in db.execute("SELECT elapsed FROM observation WHERE guild_id<>?", (guild,))
        ):
            raise ValueError("Credited unobserved subjects")
    try:
        captured = baseline.verify(path)
    except history.HistoryError:
        if images or events:
            raise
        captured = None
    try:
        ready = clearwater.verify(path, key)
    except identity.KeyErrorConfig:
        if active:
            raise
        ready = None
    if (
        (captured is None) != (not proofs)
        or captured not in (None, (3, 0))
        or ready != ((3, 0) if active else None)
        or events.get("baseline", 0) != len(proofs)
    ):
        raise ValueError("Inconsistent historical or commissioning verdict")
    return dict(
        schema="clearwater" if active else "firstlight" if archived else "nord",
        commissioned=active,
        healthy=ready[0] if ready else None,
        baseline=len(proofs),
        final=len(images) - len(proofs),
        proofs=nord.fingerprint(proofs),
        events=events,
        elapsed=elapsed,
        lives=[r[:3] for r in states],
        bodies=nord.fingerprint(states),
        years=nord.fingerprint(years),
    )


async def _resume(path: Path, fixture: Path, point: str) -> None:
    """Recover forward. A boundary at 3,599 s still needs one *observed* second."""
    clock = transport.Clock(nord.CAPTURE + 4 * 86400)
    book = transport.Messages()
    async with transport.session(path, fixture, clock, book) as client:
        guild = cut.subject(point)
        if point in cut.PENDING:
            clock.advance(1)
        await client.advance_life(guild, clock.wall)
        await client._outbox.join()
        state = client._states[guild]
        if (
            not state.clock
            or state.clock.elapsed != 3600
            or state.clock.ticks != 1
            or (state.structure.generation, state.structure.step_count) != ((2, 0) if guild == 16 else (1, 3))
            or book.calls["gif"]
        ):
            raise ValueError("Unexpected progress across a process exit")


def _check_prefix(evidence: Report, source: Report, point: str, initial: tuple[str, str], path: Path) -> None:
    commissioned = point not in cut.UNCOMMITTED
    elapsed = 3599 if point in cut.PENDING else 3600 if point in cut.DONE else 0
    if (
        commissioned != evidence["commissioned"]
        or evidence["elapsed"] != (elapsed if commissioned else None)
        or evidence["baseline"] != (0 if point in cut.NOT_CAPTURED else 3)
        or evidence["final"] != int(point == "successor-committed")
        or (point not in cut.DONE and (evidence["bodies"], evidence["years"]) != initial)
    ):
        raise ValueError("Unexpected durable prefix")
    if not commissioned:
        with preservation.read(path) as db:
            if nord.tables(db) != source["logical"]:
                raise ValueError("Incomplete legacy rollback")
    if point in cut.DONE and evidence["bodies"] == initial[0]:
        raise ValueError("Committed activity missing")


def _original(previous: Path, source: Report, point: str) -> tuple[str, str | None]:
    if point == "before-backup" and not previous.exists():
        return "absent", None
    if point == "copying" and previous.stat().st_size == 0:
        try:
            backup.verify(previous)
        except backup.BackupError:
            return "reservation", None
        raise ValueError("Empty reservation was mistaken for a backup")
    return "verified", preservation.original(previous, source)


def _stop(root: Path, point: str) -> Report:
    command = [sys.executable, "-I", "-B", cut.__file__, point]
    result = subprocess.run(
        command, cwd=root, env=offline.environment(root), stdout=subprocess.PIPE, timeout=90
    )
    if result.returncode != cut.code(point):
        raise ValueError(f"Child missed interruption at {point}")
    witness: Report = json.loads(result.stdout)
    if witness["point"] != point:
        raise ValueError("Wrong boundary")
    return witness


def _checkpoint(path: Path, key: bytes) -> storage.CheckpointResult:
    seen = []
    actual = storage.Storage.checkpoint

    def observe(store: storage.Storage, timeout: float) -> storage.CheckpointResult:
        seen.append(actual(store, timeout))
        return seen[-1]

    with patch.object(storage.Storage, "checkpoint", observe):
        if clearwater.checkpoint(path, key) != (3, 0):
            raise ValueError("Unexpected checkpoint coverage")
    if seen != [storage.CheckpointResult(False, 0, 0)]:
        raise ValueError("Checkpoint is still incomplete")
    return seen[0]


def rehearse(source: Path, point: str) -> Report:
    """Run one interruption and guarded, isolated retry. No caller path is written."""
    if point not in cut.POINTS:
        raise ValueError("Unknown cut")
    with offline.work() as root:
        path = backup.backup(source, root / nord.NAME)
        previous = root / cut.PREVIOUS
        with preservation.read(path) as db:
            expected = dict(
                schema=dict(db.execute("SELECT name,sql FROM sqlite_master WHERE type='table'")),
                logical=nord.tables(db),
            )
        fixture = offline.key_file(root)
        key = fixture.read_bytes()
        guild = cut.subject(point)
        start = _probe(path, key, guild)
        if start["commissioned"] or start["baseline"] or start["lives"] != [(1, 1, 0), (1, 2, 0), (1, 16, 2)]:
            raise ValueError("Expected the original interruption cohort")
        witness = _stop(root, point)
        wal = Path(f"{path}-wal")
        sizes = dict(
            wal_bytes=wal.stat().st_size if wal.exists() else None,
            main_bytes=path.stat().st_size,
            temporary=len(list(root.glob(".*.tmp*"))),
        )
        status, stamp = _original(previous, expected, point)
        at_exit = _probe(path, key, guild)
        _check_prefix(at_exit, expected, point, (start["bodies"], start["years"]), path)
        # Keep the current committed state too, *before* any further writes.
        prefix = backup.backup(path, root / "at-exit.db")
        if _probe(prefix, key, guild) != at_exit:
            raise ValueError("Lost committed changes in the WAL")
        if at_exit["commissioned"]:
            recovery.compare(path, prefix)
        if previous.exists():
            try:
                baseline.capture(path, previous)
            except FileExistsError:
                pass
            else:
                raise ValueError("Replaced a prior rollback point")
        retry = root / "new-target.db"
        with patch.object(baseline, "time", transport.Clock(nord.CAPTURE + 60)):
            if clearwater.upgrade(path, retry, key) != (3, 0):
                raise ValueError("Unsuccessful controlled retry")
        if retry.exists() == at_exit["commissioned"]:
            raise ValueError("Wrong branch on retry")
        if retry.exists() and _probe(retry, key, guild) != at_exit:
            raise ValueError("Wrong retry backup")
        # A verify-only retry cannot guarantee truncation. Require a real
        # stopped checkpoint after all readers have left the rehearsal.
        checkpoint = _checkpoint(path, key)
        action = "verify-and-checkpoint" if at_exit["commissioned"] else "fresh-target"
        if point in cut.ADVANCING:
            action = "observe-last-second" if point in cut.PENDING else "no-replay"
            asyncio.run(_resume(path, fixture, point))
        after = _probe(path, key, guild)
        if (
            after["healthy"] != 3
            or after["baseline"] != 3
            or after["elapsed"] != (3600 if point in cut.ADVANCING else 0)
            or after["final"] != int(point in cut.ADVANCING and guild == 16)
            or (at_exit["baseline"] and at_exit["proofs"] != after["proofs"])
            or (point not in cut.PENDING and at_exit["bodies"] != after["bodies"])
            or (point in cut.DONE and after != at_exit)
            or (status, stamp) != _original(previous, expected, point)
        ):
            raise ValueError("Retry damaged history or the original")
        return dict(
            at_exit=at_exit,
            after=after,
            previous=status,
            action=action,
            exit=witness,
            checkpoint=asdict(checkpoint),
            files=sizes,
        )


def exercise(source: Path) -> Report:
    """Run the entire finite matrix with one fresh copy per child."""
    return {point: rehearse(source, point) for point in cut.POINTS}
