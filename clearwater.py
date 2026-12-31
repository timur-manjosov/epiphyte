"""Commission or verify a stopped installation. No Discord imports or credentials."""

from __future__ import annotations

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import backup
import baseline
import identity
import ledger
import storage


def verify(path: Path, key: bytes) -> tuple[int, int]:
    """Reopen read-only, verify the installation and count usable and blocked lives."""
    backup.verify(path)
    with closing(storage.Storage(str(path), readonly=True)) as store:
        store._connection.execute("BEGIN")
        ledger.verify(store._connection, key)
        states, blocked = store.load_all_states()
        return len(states), len(blocked)


def expect(path: Path, count: int) -> None:
    """Check a stopped mount against an independent inventory, including unreadable rows."""
    if type(count) is not int or count < 0:
        raise ValueError("Invalid expected population")
    with closing(sqlite3.connect(backup.read_only_uri(path), uri=True)) as db:
        if db.execute("SELECT COUNT(*) FROM plant_state").fetchone()[0] != count:
            raise ValueError("Unexpected plant population")


def _truncate(store: storage.Storage) -> None:
    result = store.checkpoint(2)
    if result.busy:
        raise RuntimeError("Checkpoint busy, check for other processes")
    if result.log_frames or result.checkpointed_frames:
        raise RuntimeError("Incomplete WAL truncation")


def checkpoint(path: Path, key: bytes) -> tuple[int, int]:
    """Complete an interrupted checkpoint only on a stopped, fully verified installation."""
    prior = verify(path, key)
    if prior[1]:
        raise ValueError("Unresolved quarantine")
    with closing(storage.Storage(str(path), existing_key=key)) as store:
        _truncate(store)
    if verify(path, key) != prior:
        raise ValueError("Coverage changed, hold activation")
    return prior


def upgrade(path: Path, destination: Path, key: bytes) -> tuple[int, int]:
    """Run the cumulative Firstlight and Clearwater path once, then verify only."""
    identity.checked(key)
    with closing(sqlite3.connect(backup.read_only_uri(path), uri=True)) as db:
        if ledger.exists(db):
            return verify(path, key)
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='plant_state'").fetchone():
            raise ValueError("Expected a plant database")
    baseline.capture(path, destination)
    expected = baseline.verify(path)
    with closing(storage.Storage(str(path))) as store:
        store.commission(key)
        _truncate(store)
    result = verify(path, key)
    if result != expected:
        raise ValueError("Coverage changed, hold activation")
    return result


def main() -> None:
    """Run one offline action. No unreviewed quarantine is a successful release."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--expect-plants", type=int, help="require this total before and after the action")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--backup", type=Path, help="new original backup before commissioning")
    action.add_argument("--verify", action="store_true", help="read-only verification")
    action.add_argument(
        "--checkpoint", action="store_true", help="stopped recovery only, verify and truncate WAL"
    )
    args = parser.parse_args()
    try:
        key = identity.read_key()
        if args.expect_plants is not None:
            expect(args.database, args.expect_plants)
        if args.backup:
            healthy, bad = upgrade(args.database, args.backup, key)
        elif args.checkpoint:
            healthy, bad = checkpoint(args.database, key)
        else:
            healthy, bad = verify(args.database, key)
        if args.expect_plants is not None and healthy + bad != args.expect_plants:
            raise ValueError("Unexpected result population")
    except (ValueError, RuntimeError, sqlite3.Error, OSError) as exc:
        raise SystemExit(f"Hold activation. Offline check failed ({type(exc).__name__}).") from None
    print(f"Clearwater v1 verified {healthy} plants. Quarantined {bad}.")
    if bad:
        raise SystemExit("Hold activation for explicit quarantine review.")
    if args.checkpoint:
        print("WAL truncation and independent verification complete.")


if __name__ == "__main__":
    main()
