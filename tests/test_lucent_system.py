"""The offline load trace must be finite even on long or non-Linux runs."""

import json
import sys
import time

from lab.system import Counters, Pulse, capture
from lab.trace import Timeline


def test_unavailable_kernel_samples_are_missing_and_not_guessed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr("lab.system._CPU", tmp_path / "none")
    monkeypatch.setattr("lab.system._SELF", tmp_path)
    sample = capture(Timeline())
    assert sample.threads is None and sample.nr_throttled is None and sample.resident_kib is None
    assert sample.cpu > 0
    (tmp_path / "none").write_text("private 1234567890\nnr_throttled 50\n")
    again = capture(Timeline())
    assert again.nr_throttled == 50 and "private" not in json.dumps(again)
    assert "1234567890" not in json.dumps(again)


def test_pulse_has_a_hard_budget_and_one_clock() -> None:
    trace = Timeline(64)
    pulse = Pulse(trace, 3)
    for _ in range(8):
        pulse.sample()
    assert pulse.dropped == 5 and len(pulse.rows) == 3
    assert 0 < pulse.rows[0].ns <= pulse.rows[-1].ns < time.perf_counter_ns()
    assert pulse.rows[0].cpu <= pulse.rows[-1].cpu
    assert pulse.rows[0]._fields == Counters._fields
    if sys.platform == "linux":
        assert pulse.rows[0].threads and pulse.rows[0].resident_kib
