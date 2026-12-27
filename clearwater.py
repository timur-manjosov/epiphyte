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
    backup.verify(path)
    with closing(storage.Storage(str(path), readonly=True)) as store:
        store._connection.execute("BEGIN")
        ledger.verify(store._connection, key)
        states, blocked = store.load_all_states()
        return len(states), len(blocked)


def upgrade(path: Path, destination: Path, key: bytes) -> tuple[int, int]:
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
        if store.checkpoint(2).busy:
            raise RuntimeError("Checkpoint busy, check for other processes")
    result = verify(path, key)
    if result != expected:
        raise ValueError("Coverage changed, hold activation")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--backup", type=Path, help="new original backup before commissioning")
    action.add_argument("--verify", action="store_true", help="read-only verification")
    args = parser.parse_args()
    key = identity.read_key()
    try:
        healthy, bad = upgrade(args.database, args.backup, key) if args.backup else verify(args.database, key)
    except (ValueError, RuntimeError, sqlite3.Error, OSError) as exc:
        raise SystemExit(f"Hold activation. Offline check failed ({type(exc).__name__}).") from None
    print(f"Clearwater v1 verified {healthy} plants. Quarantined {bad}.")
    if bad:
        raise SystemExit("Hold activation for explicit quarantine review.")


if __name__ == "__main__":
    main()
