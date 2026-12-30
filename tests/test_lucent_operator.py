"""Operator checks for an expected volume and recovery after a committed busy checkpoint."""

import sqlite3
import sys
from contextlib import closing
from unittest.mock import patch

import pytest

import clearwater
import identity
import storage
import structure as s


def _prepared(tmp_path, *, active=False):
    path = tmp_path / "synthetic.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, s.germinate(42), 0.0, 900.0, 1001, None))
        if active:
            store.commission(identity.read_key())
    return path


def _cli(path, *args):
    with patch.object(sys, "argv", ["clearwater.py", str(path), *map(str, args)]):
        clearwater.main()


@pytest.mark.parametrize("count", [0, 2, -1])
def test_unexpected_populations_hold_before_reserving_a_name_or_converting(tmp_path, count):
    path = _prepared(tmp_path)
    previous = tmp_path / "new.db"
    with pytest.raises(SystemExit) as exit:
        _cli(path, "--backup", previous, "--expect-plants", count)
    assert "Hold" in str(exit.value)
    assert not previous.exists()
    with closing(sqlite3.connect(path)) as db:
        assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='clearwater'").fetchall()


def test_explicit_recovery_checkpoint_is_separate_from_verify_and_upgrade(tmp_path):
    path = _prepared(tmp_path)
    original = tmp_path / "copy.db"
    count = ("--expect-plants", 1)
    with pytest.raises(SystemExit) as exit:
        _cli(path, "--checkpoint", *count)
    assert "Hold" in str(exit.value)
    _cli(path, "--backup", original, *count)
    stamp = original.read_bytes()
    with patch.object(storage.Storage, "checkpoint", side_effect=AssertionError):
        _cli(path, "--verify", *count)
        _cli(path, "--backup", original, *count)
    _cli(path, "--checkpoint", *count)
    _cli(path, "--verify", *count)
    assert original.read_bytes() == stamp


@pytest.mark.parametrize("damaged", [False, True])
def test_busy_or_unresolved_quarantine_cannot_report_success(tmp_path, damaged):
    path = _prepared(tmp_path, active=True)
    if damaged:
        with closing(storage.Storage(str(path))) as store:
            store.start(identity.read_key())
            with store._connection as db:
                db.execute("UPDATE observation SET elapsed=-1")
    busy = storage.CheckpointResult(True, 40, 0)
    with (
        patch.object(storage.Storage, "checkpoint", return_value=busy) as checkpoint,
        pytest.raises(SystemExit) as exit,
    ):
        _cli(path, "--checkpoint", "--expect-plants", 1)
    assert "Hold" in str(exit.value)
    assert checkpoint.call_count == int(not damaged)
