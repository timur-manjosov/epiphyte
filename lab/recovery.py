"""Prove a post-activity restore without rolling the disposable writer back."""

from __future__ import annotations

import os
import time
from itertools import zip_longest
from pathlib import Path
from unittest.mock import patch

import backup
import baseline
import clearwater
import identity
import ledger
from lab import nord, offline, preservation
from lab.control import Report


def compare(left: Path, right: Path) -> dict[str, int]:
    """Compare every stored row, including identifiers in memory only, and the complete schema."""
    counts: dict[str, int] = {}
    tables = sorted((*nord.TABLES, "life_event", "plant_portrait", "clearwater", *ledger.SCHEMA))
    with preservation.read(left) as a, preservation.read(right) as b:
        schema = "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
        expected = a.execute(schema).fetchall()
        if expected != b.execute(schema).fetchall() or [r[1] for r in expected if r[0] == "table"] != tables:
            raise ValueError("Missing or different schema")
        for table in tables:
            sql = f"SELECT rowid,* FROM {table} ORDER BY rowid"
            counts[table] = 0
            for row, copy in zip_longest(a.execute(sql), b.execute(sql)):
                if row != copy:
                    raise ValueError(f"Missing or different {table} row")
                counts[table] += 1
    return counts


def _read(fixture: Path) -> bytes:
    with patch.dict(os.environ, {identity.KEY_ENV: str(fixture)}):
        return identity.read_key()


def _reject(path: Path, key: bytes) -> list[str]:
    rejected = []
    with offline.work() as root:
        item = offline.key_file(root)
        for case in ("missing", "permissions", "other", "short"):
            item.chmod(0o640 if case == "permissions" else 0o600)
            if case == "short":
                with item.open("rb+") as f:
                    f.truncate(31)
            try:
                wrong = _read(root / "absent" if case == "missing" else item)
            except identity.KeyErrorConfig:
                if case != "other":
                    rejected.append(case)
                    continue
                raise
            if case != "other":
                raise ValueError("Invalid fixture accepted")
            try:
                clearwater.verify(path, wrong)
            except identity.KeyErrorConfig:
                rejected.append(case)
            else:
                raise ValueError("Restore accepted an unrelated key")
        # A separate, closed, initially verified test copy. The current
        # writer, the recovery point and the real replica remain untouched.
        broken = backup.backup(path, root / "truncated.db")
        with broken.open("rb+") as f:
            f.truncate(broken.stat().st_size // 2)
        try:
            clearwater.verify(broken, key)
        except backup.BackupError:
            rejected.append("damaged")
        else:
            raise ValueError("A truncated backup passed the restore check")
    return rejected


def _fresh(source: Path, target: Path) -> float:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.touch(mode=0o600, exist_ok=False)
    start = time.perf_counter_ns()
    backup.backup(source, target)
    backup.verify(target)
    return (time.perf_counter_ns() - start) / 1e6


def recover(path: Path, saved: Path, replica: Path, fixture: Path, count: int) -> Report:
    """Save current history, restore on separate storage, check key, rows and both verifiers."""
    key = _read(fixture)
    times = dict(save=_fresh(path, saved))
    stamp = preservation.file_digest(saved)
    times["restore"] = _fresh(saved, replica)
    rejected = _reject(replica, key)
    rows = compare(path, saved)
    if rows != compare(saved, replica) or preservation.file_digest(saved) != stamp:
        raise ValueError("Recovery point changed")
    for item in (saved, replica):
        if baseline.verify(item) != (count, 0) or clearwater.verify(item, key) != (count, 0):
            raise ValueError("Unexpected restore verdict")
    return dict(rows=rows, rejected=rejected, elapsed_ms=times, bytes=saved.stat().st_size)
