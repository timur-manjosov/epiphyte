"""Pre-deploy check: which stored plants would the new code quarantine?

The quarantine introduced with ``storage.decode_structure`` is stricter than
the loader it replaces: besides unreadable JSON it also rejects bodies whose
tree invariants do not hold (see :func:`structure.validate`). Run this against
a *backup copy* of the production database before deploying, so that no guild
is quarantined by surprise.

It opens the copy read-only, uses exactly the decoding the bot uses, prints
one line per guild and exits with status 1 if any guild would be quarantined.
It needs no third-party packages, so the bare production base image runs it
straight from the checked-out source:

    docker run --rm -v "$PWD":/app:ro -v "$PWD/data/backup":/check:ro -w /app \\
        python:3.11-slim python scripts/check_states.py /check/pre-deploy.db

``--anonymous`` prints a running index instead of each guild id.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import storage
from backup import read_only_uri


def check(path: str, anonymous: bool) -> int:
    """Print a verdict per stored plant; return how many would be quarantined."""
    connection = sqlite3.connect(read_only_uri(path), uri=True)
    try:
        rows = connection.execute("SELECT guild_id, structure FROM plant_state ORDER BY rowid").fetchall()
    finally:
        connection.close()
    failures = 0
    for index, (guild_id, text) in enumerate(rows, start=1):
        label = f"#{index}" if anonymous else str(guild_id)
        try:
            body = storage.decode_structure(text)
        except storage.UnreadableBodyError as error:
            failures += 1
            print(f"{label}: QUARANTINE ({error})")
            continue
        print(f"{label}: ok ({len(body.nodes)} nodes, generation {body.generation})")
    print(f"{len(rows)} plant(s) checked, {failures} would be quarantined.")
    return failures


def main(argv: list[str]) -> int:
    """Command-line entry point; returns the process exit status."""
    anonymous = "--anonymous" in argv
    paths = [arg for arg in argv if arg != "--anonymous"]
    if len(paths) != 1:
        print("usage: python scripts/check_states.py [--anonymous] DATABASE_COPY", file=sys.stderr)
        return 2
    return 1 if check(paths[0], anonymous) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
