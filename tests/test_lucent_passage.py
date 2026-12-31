"""The offline transcript must show the real nested calls, including both independent reopens."""

from contextlib import closing
from unittest.mock import patch

import pytest

import baseline
import clearwater
import storage
import structure as s
from lab import commission, nord, offline, preservation


def _input(root):
    key = offline.key_file(root)
    path, target = root / nord.NAME, root / "initial.db"
    with closing(storage.Storage(str(path))) as store:
        p = s.grow(s.germinate(42), s.genome_from_seed(42), 0.0, 1)
        store.save(storage.GuildState(1, p, 0.0, nord.UPDATED, 1001, None))
    return path, target, key


def test_checkpoint_and_reopen_come_after_the_exclusive_transaction(tmp_path):
    path, previous, key = _input(tmp_path)
    trace = commission.observe(path, previous, key, 1, nord.CAPTURE)
    calls = trace["sequence"]
    assert calls.index("-backup.verify") < calls.index("-backup.backup") < calls.index("+capture_baseline")
    assert calls.index("-capture_baseline") < calls.index("-baseline.verify") < calls.index("+commission")
    assert calls.index("-ledger.migrate") < calls.index("-commission") < calls.index("+checkpoint")
    assert calls.index("-checkpoint") < calls.index("+clearwater.verify") < calls.index("-upgrade")
    assert trace["capture"] == (1, 0)
    assert trace["checkpoint"] == dict(busy=False, log_frames=0, checkpointed_frames=0)
    assert all(ms >= 0 for row in trace["elapsed_ms"].values() for ms in row)
    assert clearwater.verify(path, key.read_bytes()) == (1, 0)
    assert baseline.verify(path) == (1, 0)
    stamp = preservation.file_digest(previous)
    with pytest.raises(FileExistsError):
        baseline.capture(path, previous)
    assert stamp == preservation.file_digest(previous)


@pytest.mark.parametrize("module", [baseline, clearwater])
def test_reporting_the_right_counts_without_reopening_does_not_pass(module, tmp_path):
    inputs = _input(tmp_path)
    with patch.object(module, "verify", lambda *args: (1, 0)), pytest.raises(ValueError, match="order"):
        commission.observe(*inputs, 1, nord.CAPTURE)
