"""Post-activity recovery requires the right family and key even when both files are sound."""

import json

import pytest

import backup
import clearwater
import identity
import structure as s
from lab import offline, receipts, recovery, transport


def test_a_current_restore_is_exact_and_key_bound(tmp_path):
    path, key = receipts.prepare(tmp_path, [(s.germinate(42), 1.0)], transport.Clock())
    with offline.work() as target:
        saved = target / "verified.db"
        replica = target / "restore" / "active.db"
        result = recovery.recover(path, saved, replica, key, 1)
        assert result["rows"]["plant_state"] == result["rows"]["observation"] == 1
        assert result["rejected"] == ["missing", "permissions", "other", "short", "damaged"]
        report = json.dumps(result)
        assert key.read_bytes().hex() not in report
        assert identity.verifier(key.read_bytes()).hex() not in report
        assert clearwater.verify(saved, key.read_bytes()) == (1, 0)
        assert clearwater.verify(replica, key.read_bytes()) == (1, 0)
        assert key.stat().st_mode & 0o777 == 0o600
        with pytest.raises(FileExistsError):
            recovery.recover(path, saved, target / "new", key, 1)


def test_same_number_of_valid_plants_cannot_hide_a_different_body(tmp_path):
    with offline.work() as a, offline.work() as b:
        x, _ = receipts.prepare(a, [(s.germinate(1), 0.1)], transport.Clock())
        y, _ = receipts.prepare(b, [(s.germinate(2), 0.1)], transport.Clock())
        for path in (x, y):
            backup.verify(path)
        with pytest.raises(ValueError, match="different"):
            recovery.compare(x, y)
