"""Offline Firstlight commissioning and archive verification on a stopped database."""

from __future__ import annotations

import argparse
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import backup
import history
import storage


def capture(path: Path, destination: Path) -> tuple[int, int]:
    """Take a fresh verified pre-migration backup, then capture the stopped database."""
    reserved = {Path(str(path.resolve()) + suffix) for suffix in ("", "-wal", "-shm", "-journal")}
    if not path.is_file() or destination.resolve() in reserved:
        raise ValueError("Expected an existing database and a separate, new backup path")
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Reserve the name exclusively so a retry never overwrites the pre-upgrade backup.
    destination.touch(mode=0o600, exist_ok=False)
    backup.backup(path, destination)
    with closing(storage.Storage(str(path))) as store:
        return store.capture_baseline(time.time())


def verify(path: Path) -> tuple[int, int]:
    """Independently reopen read-only. Check all readable lives and archived bytes."""
    backup.verify(path)
    with closing(sqlite3.connect(backup.read_only_uri(path), uri=True)) as db:
        db.execute("BEGIN")
        tables = {name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"plant_state", "life_event", "plant_portrait"} <= tables:
            raise history.HistoryError("Missing Firstlight schema")
        checked = quarantined = 0
        for guild, raw in db.execute("SELECT guild_id, structure FROM plant_state"):
            try:
                plant = storage.decode_structure(raw)
            except storage.UnreadableBodyError:
                quarantined += 1
                continue
            if not history.check_origin(db, guild, plant):
                raise history.HistoryError("Missing Firstlight baseline")
            checked += 1
        return checked, quarantined


def main() -> None:
    """Print counts only. Invalid or partial history produces a nonzero exit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--backup", type=Path, help="new pre-capture backup path")
    action.add_argument("--verify", action="store_true", help="read-only integrity and coverage check")
    args = parser.parse_args()
    if args.backup:
        added, _ = capture(args.database, args.backup)
        print(f"Captured {added} new historical portraits.")
    checked, quarantined = verify(args.database)
    print(f"Verified {checked} readable plants. Quarantined and excluded {quarantined}.")


if __name__ == "__main__":
    main()
