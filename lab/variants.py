"""Synthetic mount, partial capture, hold and quarantine decisions for Passage."""

from __future__ import annotations

import asyncio
import io
import os
import sqlite3
import sys
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import backup
import baseline
import bot
import clearwater
import history
import identity
import ledger
import observation
import storage
from lab import nord, offline, preservation, transport
from lab.control import Report

HOLDS = {
    # Deliberately incomplete **test** records, all before commissioning.
    "missing-event": "DELETE FROM life_event WHERE guild_id=9 AND kind='baseline'",
    "lost-portrait": "DELETE FROM plant_portrait WHERE guild_id=9",
    "event-reference": "UPDATE life_event SET observed_at=observed_at+1 WHERE guild_id=9",
    "origin-digest": "UPDATE plant_portrait SET digest='inconsistent' WHERE guild_id=9",
    "wrong-step": "UPDATE plant_state SET step_count=step_count+1 WHERE guild_id=9",
    "invalid-ledger": "UPDATE author_presence SET weight=2 WHERE guild_id=9",
    "orphan": "INSERT INTO daily_activity VALUES(33,1,1)",
}
AFTER = {
    "lost-clock": "DELETE FROM observation WHERE guild_id=9",
    "damaged-portrait": "UPDATE plant_portrait SET png=x'00' WHERE guild_id=9",
    "wrong-event": "UPDATE life_event SET seed=seed+1 WHERE guild_id=9",
}


def _command(path: Path, key: Path, dest: Path | None, *, count: int = 3) -> str:
    """Run the actual argument parser with a fixed capture clock and no production environment."""
    args = ["clearwater.py", str(path), "--expect-plants", str(count)]
    args.extend(["--backup", str(dest)] if dest else ["--verify"])
    stream = io.StringIO()
    with (
        patch.dict(os.environ, {identity.KEY_ENV: str(key)}),
        patch.object(sys, "argv", args),
        patch.object(baseline, "time", transport.Clock(nord.CAPTURE + 3600)),
        redirect_stdout(stream),
    ):
        try:
            clearwater.main()
        except SystemExit as error:
            if not str(error).startswith("Hold activation"):
                raise
            return "hold"
    if stream.getvalue().strip() != f"Clearwater v1 verified {count} plants. Quarantined 0.":
        raise ValueError("Unexpected CLI result")
    return "verified"


def mounts() -> Report:
    """A fresh install is explicit. Never infer one from a missing old mount."""
    result: Report = {}
    for kind in ("missing", "blank", "unrelated", "new"):
        with offline.work() as root:
            path, target = root / nord.NAME, root / "expected.db"
            fixture = offline.key_file(root)
            key = fixture.read_bytes()
            if kind == "new":
                with closing(storage.Storage(str(path))) as store:
                    if store.start(key) != ({}, {}):
                        raise ValueError("Unexpected data on a fresh install")
                if _command(path, fixture, None, count=0) != "verified":
                    raise ValueError("Failed new installation")
                if _command(path, fixture, target) != "hold" or target.exists():
                    raise ValueError("Accepted zero when an old population was expected")
                storage.check_activation(str(path), key, require_existing=True)
                result[kind] = "empty"
                continue
            if kind == "blank":
                path.touch()
            elif kind == "unrelated":
                with closing(sqlite3.connect(path)) as db:
                    db.execute("CREATE TABLE unrelated(n INTEGER)")
            initial = path.read_bytes() if path.exists() else None
            try:
                storage.check_activation(str(path), key, require_existing=True)
            except (history.HistoryError, identity.KeyErrorConfig):
                result[kind] = _command(path, fixture, target)
            if (
                result.get(kind) != "hold"
                or target.exists()
                or (path.read_bytes() if path.exists() else None) != initial
            ):
                raise ValueError("Changed the wrong volume")
    return result


def _records(path: Path) -> dict[int, list[tuple[object, ...]]]:
    # Keep incomplete pairs visible too. A join could hide the remaining
    # half of a broken archive in the deliberate fault fixtures.
    records: dict[int, list[tuple[object, ...]]] = {}
    with preservation.read(path) as db:
        for name in ("plant_portrait", "life_event"):
            for row in db.execute(f"SELECT * FROM {name} ORDER BY rowid"):
                records.setdefault(row[0], []).append((name, *row))
    return records


def captures(source: Path, kind: str) -> Report:
    """An incomplete population with intact pairs may be completed once."""
    with offline.work() as root:
        path = backup.backup(source, root / nord.NAME)
        target, fixture = root / "previous.db", offline.key_file(root)
        if kind == "partial":
            # An intentionally staged valid pair. This is a fault fixture,
            # never an alternate way to capture or commission a real store.
            with closing(storage.Storage(str(path))) as store, store._connection as db:
                db.execute("BEGIN")
                p = store.load_all()[9].structure
                snapshot = history.source(db, 9, nord.CAPTURE)
                history.prepare(snapshot, p, nord.CAPTURE, "baseline").insert(db)
                history.record(db, 9, p, nord.CAPTURE, "baseline")
        elif kind == "complete":
            with patch.object(baseline, "time", transport.Clock(nord.CAPTURE)):
                if baseline.capture(path, root / "initial.db") != (3, 0):
                    raise ValueError("Expected three Firstlight captures")
        else:
            raise ValueError("Unknown Firstlight fixture")
        prior = _records(path)
        if len(prior) != (1 if kind == "partial" else 3) or _command(path, fixture, target) != "verified":
            raise ValueError("Incorrect Firstlight intermediate")
        backup.verify(target)
        current = _records(path)
        if len(current) != 3 or prior != _records(target) or any(current[k] != r for k, r in prior.items()):
            raise ValueError("Lost an existing Firstlight pair")
        stamp = preservation.file_digest(target)
        retry = root / "unused.db"
        outcome = _command(path, fixture, retry)
        if (
            outcome != "verified"
            or retry.exists()
            or _records(path) != current
            or preservation.file_digest(target) != stamp
            or baseline.verify(path) != (3, 0)
        ):
            raise ValueError("Repeated commissioning overwrote prior history")
        return dict(retained=len(prior), added=len(current) - len(prior), retry=outcome)


def hold(source: Path, kind: str) -> Report:
    """Create one inconsistent fixture. Require the actual CLI to stop and preserve it."""
    with offline.work() as root:
        path = backup.backup(source, root / nord.NAME)
        target, fixture = root / "held.db", offline.key_file(root)
        with closing(storage.Storage(str(path))) as store:
            store.capture_baseline(nord.CAPTURE)
            with store._connection as db:
                if kind == "marker-only":
                    db.execute("CREATE TABLE clearwater(version INTEGER PRIMARY KEY, verifier BLOB NOT NULL)")
                    db.execute(
                        "INSERT INTO clearwater VALUES(1,?)", (identity.verifier(fixture.read_bytes()),)
                    )
                elif not db.execute(HOLDS[kind]).rowcount:
                    raise ValueError("Missing intended fault")
        before = _records(path)
        with preservation.read(path) as initial:
            tables = nord.tables(initial)
        status = _command(path, fixture, target)
        if status != "hold" or target.exists() == (kind == "marker-only") or _records(path) != before:
            raise ValueError("Unexpected progress on an inconsistent fixture")
        if target.exists():
            backup.verify(target)
            if _records(target) != before:
                raise ValueError("Inconsistent original changed in backup")
        with preservation.read(path) as current:
            if ledger.exists(current) != (kind == "marker-only") or nord.tables(current) != tables:
                raise ValueError("Changed a held population")
        if _command(path, fixture, None) != "hold":
            raise ValueError("Incomplete installation accepted")
        return dict(status=status, backup=target.exists())


def _protected(path: Path) -> list[list[tuple[object, ...]]]:
    with preservation.read(path) as db:
        return [
            db.execute(f"SELECT * FROM {name} WHERE guild_id=9 ORDER BY rowid").fetchall()
            for name in ledger.PROTECTED
        ]


async def _isolation(path: Path, key: Path) -> int:
    """The normal client, its shared writer and a cold guild handle must all refuse replacement."""
    clock = transport.Clock(nord.CAPTURE + 7200)
    settings = {identity.KEY_ENV: str(key), bot.EXISTING_ENV: "1", bot.GIF_ENV: "0"}
    with patch.dict(os.environ, settings), patch.object(bot, "time", clock), patch.object(bot._log, "error"):
        client = bot.EpiphyteClient()
        refused = 0
        try:
            await asyncio.to_thread(client._open_storage, str(path))
            if set(client._states) != {2, 16} or set(client._quarantined) != {9}:
                raise ValueError("Unexpected quarantine partition")
            if await client.germinate_plant(9, 1009, clock.wall) or client.state(9) is not None:
                raise ValueError("Quarantine was silently replaced")
            await client._connect(9)
            assert client._storage
            for store in (client._storage, client._guild_storages[9]):
                try:
                    store.checkpoint_time(9, observation.Clock(clock.wall))
                except history.HistoryError:
                    refused += 1
                try:
                    with store._connection as db:
                        db.execute("UPDATE plant_state SET moisture=moisture WHERE guild_id=9")
                except sqlite3.IntegrityError as exc:
                    if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_TRIGGER:
                        raise
                    refused += 1
            client._online = True
            client._resume(2)
            clock.advance(observation.PULSE)
            await client.advance_life(2, clock.wall)
        finally:
            await client.close()
        if client.shutdown_failure() or refused != 4:
            raise ValueError("Unexpected quarantine writes or close failure")
        return refused


def quarantine(source: Path, kind: str) -> Report:
    """Verify the count, CLI hold and protected rows independently on either side of activation."""
    with offline.work() as root:
        path = backup.backup(source, root / nord.NAME)
        target, fixture = root / "initial.db", offline.key_file(root)
        key = fixture.read_bytes()
        if kind == "unreadable":
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE plant_state SET structure='{' WHERE guild_id=9")
            if _command(path, fixture, target) != "hold":
                raise ValueError("Accepted an unreadable life")
            with preservation.read(target) as old, preservation.read(path) as current:
                for name in set(nord.TABLES).difference(ledger.BLOBS):
                    sql = f"SELECT * FROM {name} ORDER BY rowid"
                    if old.execute(sql).fetchall() != current.execute(sql).fetchall():
                        raise ValueError("Changed the quarantined input")
                preservation.identities(old, current, key)
                for table in ("plant_portrait", "life_event", "observation"):
                    if current.execute(f"SELECT 1 FROM {table} WHERE guild_id=9").fetchone():
                        raise ValueError("Invented data for an unreadable life")
        else:
            if _command(path, fixture, target) != "verified":
                raise ValueError("Invalid fixture before induced fault")
            # Deliberate damage on a separate test copy using its normal
            # authorized writer. Never remove triggers or replace cw_writer.
            with closing(storage.Storage(str(path), existing_key=key)) as store:
                store.start(key)
                with store._connection as db:
                    if db.execute(AFTER[kind]).rowcount != 1:
                        raise ValueError("Missing intended fixture damage")
        before = _protected(path)
        outcome = _command(path, fixture, None)
        unused = root / "unused.db"
        if outcome != "hold" or _command(path, fixture, unused) != "hold" or unused.exists():
            raise ValueError("The CLI accepted unresolved quarantine")
        try:
            baseline_result = baseline.verify(path)
        except history.HistoryError:
            baseline_result = None
        expected = {"unreadable": (2, 1), "lost-clock": (3, 0)}.get(kind)
        if baseline_result != expected or clearwater.verify(path, key) != (2, 1):
            raise ValueError("Unexpected verifier result")
        refused = asyncio.run(_isolation(path, fixture))
        if _protected(path) != before or clearwater.verify(path, key) != (2, 1):
            raise ValueError("Quarantine changed during reactivation")
        with preservation.read(path) as db:
            if ledger.clock(db, 2).elapsed != observation.PULSE:
                raise ValueError("Blocked a healthy observation")
        return dict(
            cli=outcome,
            healthy=2,
            isolated=1,
            baseline=baseline_result,
            healthy_elapsed=observation.PULSE,
            write_refusals=refused,
        )


def exercise(source: Path) -> Report:
    """Run isolated variants from one pristine, stopped interruption cohort."""
    return dict(
        mounts=mounts(),
        firstlight={kind: captures(source, kind) for kind in ("partial", "complete")},
        refused={kind: hold(source, kind) for kind in (*HOLDS, "marker-only")},
        quarantine={kind: quarantine(source, kind) for kind in ("unreadable", *AFTER)},
    )
