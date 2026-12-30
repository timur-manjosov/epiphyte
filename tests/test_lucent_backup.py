"""The reservation of a rollback name must never pass as an original database."""

import sqlite3
from contextlib import closing

import pytest

import backup
import baseline


def _source(tmp_path):
    path = tmp_path / "synthetic.db"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE sample (n INTEGER)")
        db.execute("INSERT INTO sample VALUES(42)")
    return path


def test_a_failed_reservation_is_not_a_verifiable_backup(tmp_path, monkeypatch):
    source = _source(tmp_path)
    root = tmp_path / "archive"
    target = root / "reserved.db"

    def interrupted(*args):
        raise backup.BackupError("synthetic interruption")

    monkeypatch.setattr(backup, "backup", interrupted)
    with pytest.raises(backup.BackupError):
        baseline.capture(source, target)
    assert target.is_file() and target.stat().st_size == 0
    assert backup.main(["--verify", str(target)]) == 1
    with pytest.raises(FileExistsError):
        baseline.capture(source, target)


def test_an_empty_source_cannot_replace_the_last_good_snapshot(tmp_path):
    valid = _source(tmp_path)
    before = valid.read_bytes()
    empty = tmp_path / "blank"
    empty.touch()
    assert backup.main([str(empty), str(valid)]) == 1
    assert valid.read_bytes() == before
    backup.verify(valid)


@pytest.mark.parametrize("suffix", ["", "-wal", "-shm", "-journal"])
def test_online_copy_cannot_replace_its_own_database_family(tmp_path, suffix):
    source = _source(tmp_path)
    before = source.read_bytes()
    with pytest.raises(backup.BackupError):
        backup.backup(source, str(source) + suffix)
    assert source.read_bytes() == before and list(tmp_path.iterdir()) == [source]


@pytest.mark.parametrize("suffix", ["-wal", "-shm", "-journal"])
def test_a_new_backup_name_must_not_inherit_displaced_sidecars(tmp_path, suffix):
    source = _source(tmp_path)
    destination = tmp_path / "snapshot"
    sidecar = tmp_path / f"snapshot{suffix}"
    sidecar.write_bytes(b"displaced test data")
    with pytest.raises(backup.BackupError):
        backup.backup(source, destination)
    assert not destination.exists()
    assert sidecar.read_bytes() == b"displaced test data"
