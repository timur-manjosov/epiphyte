"""Tests for ``backup.py``: consistent online copies and the restore procedure.

The guarantee under test is the one a file-level backup of a live WAL
database cannot give: the copy holds exactly the last committed state —
including commits still sitting in the ``-wal`` file — as one self-contained
file, and a failed attempt never damages the previous good copy.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
import time
from dataclasses import replace
from pathlib import Path

import pytest

import backup
import storage
from test_persistence import _restore


def _load_everything(path: str) -> tuple:
    """Every loader's result for the database at ``path``."""
    store = storage.Storage(path)
    try:
        return (
            store.load_all(),
            store.load_all_author_presence(),
            store.load_all_reactor_presence(),
            store.load_all_voice_presence(),
            store.load_all_daily_activity(),
            store.load_all_thread_activity(),
            store.load_all_yearly_rings(),
            store.guild_command_cleanup_done(),
        )
    finally:
        store.close()


def _live_database(tmp_path: Path) -> tuple[str, storage.Storage]:
    """A populated database held open by a writer, with commits still in the WAL."""
    path = _restore("current_01ac108.sql", tmp_path)
    writer = storage.Storage(path)  # switches the file to WAL and keeps it open
    state = writer.load_all()[1001]
    writer.save(replace(state, moisture=0.77))
    writer.upsert_author_presence(1001, 9_000_042, 0.5, 1.0)
    assert os.path.getsize(path + "-wal") > 0, "test needs uncheckpointed WAL frames"
    return path, writer


def test_backup_includes_commits_still_in_the_wal(tmp_path) -> None:
    path, writer = _live_database(tmp_path)
    try:
        dest = backup.backup(path, tmp_path / "out" / "epiphyte.db")
        expected = (writer.load_all(), writer.load_all_author_presence())
    finally:
        writer.close()

    assert not Path(str(dest) + "-wal").exists()
    loaded = _load_everything(str(dest))
    assert loaded[0] == expected[0]
    assert loaded[0][1001].moisture == pytest.approx(0.77)
    assert loaded[1] == expected[1]


def test_backup_is_one_self_contained_file(tmp_path) -> None:
    path, writer = _live_database(tmp_path)
    try:
        dest = backup.backup(path, tmp_path / "out" / "epiphyte.db")
    finally:
        writer.close()
    connection = sqlite3.connect(f"file:{dest}?mode=ro", uri=True)
    try:
        assert connection.execute("PRAGMA journal_mode").fetchone() == ("delete",)
    finally:
        connection.close()
    assert sorted(os.listdir(dest.parent)) == ["epiphyte.db"]


def test_backup_excludes_an_uncommitted_transaction(tmp_path) -> None:
    path, writer = _live_database(tmp_path)
    other = sqlite3.connect(path)
    try:
        other.execute("BEGIN IMMEDIATE")
        other.execute("UPDATE plant_state SET moisture = 0.01 WHERE guild_id = 1001")
        dest = backup.backup(path, tmp_path / "out" / "epiphyte.db")
        other.rollback()
    finally:
        other.close()
        writer.close()
    assert _load_everything(str(dest))[0][1001].moisture == pytest.approx(0.77)


def test_a_failed_backup_leaves_the_previous_copy_untouched(tmp_path, monkeypatch) -> None:
    path, writer = _live_database(tmp_path)
    dest = tmp_path / "out" / "epiphyte.db"
    try:
        backup.backup(path, dest)
        before = dest.read_bytes()

        def corrupt(_path: object) -> None:
            raise backup.BackupError("simulated integrity failure")

        monkeypatch.setattr(backup, "verify", corrupt)
        writer.save(replace(writer.load_all()[1001], moisture=0.11))
        with pytest.raises(backup.BackupError):
            backup.backup(path, dest)
    finally:
        writer.close()
    assert dest.read_bytes() == before
    assert sorted(os.listdir(dest.parent)) == ["epiphyte.db"]


def test_verify_rejects_a_damaged_file(tmp_path) -> None:
    damaged = tmp_path / "damaged.db"
    shutil.copy(_restore("current_01ac108.sql", tmp_path), damaged)
    page_size = 4096
    with open(damaged, "r+b") as handle:
        pages = os.path.getsize(damaged) // page_size
        for page in range(1, pages):  # smash every b-tree page header after the first
            handle.seek(page * page_size)
            handle.write(b"\xff" * 12)
    with pytest.raises(backup.BackupError):
        backup.verify(damaged)


def test_restore_procedure_round_trips_every_table(tmp_path) -> None:
    """The documented restore: stop, copy the backup over the live file, drop the
    stale sidecars, start. Every loader sees exactly the backed-up state."""
    path, writer = _live_database(tmp_path)
    try:
        dest = backup.backup(path, tmp_path / "backup" / "epiphyte.db")
    finally:
        writer.close()
    original = _load_everything(str(dest))

    live = tmp_path / "restored" / "epiphyte.db"
    live.parent.mkdir()
    shutil.copy(dest, live)
    for suffix in ("-wal", "-shm"):
        Path(str(live) + suffix).unlink(missing_ok=True)

    assert _load_everything(str(live)) == original


def test_command_line_reports_success_and_failure(tmp_path, capsys) -> None:
    path, writer = _live_database(tmp_path)
    writer.close()
    dest = str(tmp_path / "cli" / "epiphyte.db")
    assert backup.main([path, dest]) == 0
    assert backup.main(["--verify", dest]) == 0
    assert backup.main([str(tmp_path / "missing.db"), dest]) == 1
    assert backup.main(["only-one-argument"]) == 2
    output = capsys.readouterr()
    assert "ok:" in output.out
    assert "backup failed" in output.err


# --- review findings B1 ------------------------------------------------------------


def test_the_source_connection_is_closed_when_the_target_cannot_be_opened(tmp_path, monkeypatch) -> None:
    path, writer = _live_database(tmp_path)
    writer.close()
    opened: list[object] = []
    real_connect = sqlite3.connect

    def connect(target, *args, **kwargs):
        if opened:  # the second connection is the target
            raise sqlite3.OperationalError("unable to open database file")
        connection = real_connect(target, *args, **kwargs)
        opened.append(connection)
        return connection

    monkeypatch.setattr(backup.sqlite3, "connect", connect)
    with pytest.raises(backup.BackupError):
        backup.backup(path, tmp_path / "out" / "epiphyte.db")
    with pytest.raises(sqlite3.ProgrammingError):  # closed connections refuse work
        opened[0].execute("SELECT 1")  # type: ignore[attr-defined]


def test_stale_temp_files_are_removed_but_a_running_backup_is_not(tmp_path) -> None:
    path, writer = _live_database(tmp_path)
    writer.close()
    out = tmp_path / "out"
    out.mkdir()
    stale = out / ".epiphyte.db.dead1234.tmp"
    fresh = out / ".epiphyte.db.live5678.tmp"
    stale.write_bytes(b"left behind by a killed run")
    fresh.write_bytes(b"another run, in progress right now")
    two_hours_ago = time.time() - 2 * 3600
    os.utime(stale, (two_hours_ago, two_hours_ago))

    backup.backup(path, out / "epiphyte.db")

    assert not stale.exists()
    assert fresh.exists()


@pytest.mark.parametrize("awkward", ["with space", "q?mark", "hash#tag", "per%25cent"])
def test_paths_with_uri_special_characters_work(tmp_path, awkward: str) -> None:
    directory = tmp_path / awkward
    directory.mkdir()
    source = directory / "epiphyte.db"
    shutil.copy(_restore("current_01ac108.sql", tmp_path), source)
    dest = backup.backup(source, directory / "backup" / "epiphyte.db")
    backup.verify(dest)
    assert _load_everything(str(dest))[0]
