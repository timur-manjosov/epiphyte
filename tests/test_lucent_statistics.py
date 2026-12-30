"""The offline comparison must not flatten blocks, discard tails or hide short series."""

import math
import random

import pytest

from lab.statistics import compare, describe


@pytest.mark.parametrize("row", [[], [-1], [float("nan")], [float("inf")], [False]])
def test_bad_timing_is_not_a_zero_cost_run(row) -> None:
    with pytest.raises(ValueError):
        describe(row)


def test_tails_and_strict_threshold_counts() -> None:
    for n in (1, 19, 20, 99, 100, 103):
        series = list(range(n))
        row = describe(series, (15, 50, 100))
        assert row["n"] == n and row["median"] == (n - 1) / 2 and row["max"] == n - 1
        assert row["p95"] == (math.ceil(n * 0.95) - 1 if n >= 20 else None)
        assert row["p99"] == (math.ceil(n * 0.99) - 1 if n >= 100 else None)
        assert row["above"] == {str(q): max(0, n - q - 1) for q in (15, 50, 100)}


def test_paired_contrast_and_marginal_change_are_different_quantities() -> None:
    row = compare([[(1.0, 100.0), (100.0, 1.0), (101.0, 2.0)]])
    assert row["paired_ms"] == -99
    assert row["paired_pct"] == pytest.approx(-9900 / 101)
    assert row["median_ms"] == -98
    assert row["median_pct"] == -98
    assert row["p95_ms"] is None and row["intervals"] is None
    zero = compare([[(0.0, 0.0)]])
    assert zero["paired_pct"] is None and zero["median_pct"] is None


def test_resample_process_pairs_with_their_entire_bursts_or_not_at_all() -> None:
    blocks = [[(10.0, 10.0 + k)] * 20 for k in (-8.0, 8.0) * 4]
    state = random.getstate()
    a = compare(blocks, (15, 20))
    assert a == compare(blocks, (15, 20))
    assert random.getstate() == state
    assert a["blocks"] == 8
    assert a["before"]["n"] == a["after"]["n"] == 160
    assert a["intervals"]["paired_ms"] == [-8.0, 8.0]
    assert a["intervals"]["median_ms"] == [-8.0, 8.0]
    assert a["after"]["above"] == {"15": 80, "20": 0}
    assert [b["paired_ms"] for b in a["per_block"]] == [-8.0, 8.0] * 4
    with pytest.raises(ValueError):
        compare([[], [(1.0, 2.0)]])
