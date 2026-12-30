"""Counts for dissimilar wake traces, dependent rounds and complete reader bursts."""

from copy import deepcopy

import pytest

from lab import events
from lab.loads import CASES
from lab.statistics import describe
from lab.windows import LIMITS


def _sample():
    return dict(
        body="a",
        water=0.7,
        workers=2,
        misses=2,
        shared=6,
        hits=2,
        writer=None,
        animation=None,
        images=["one", "two"],
        answers=8,
        entry_ms=[0.1] * 8,
        scheduled_ms=[0.2] * 8,
        callback_ms=[0.1] * 8,
        confirmed_ms=[0.22] * 8,
        done_ms=[250.0] * 8,
        wall_ms=300,
        cpu_ms=400,
        wakes_ms=[1] * 130 + [250],
        lag=describe([1] * 130 + [250], LIMITS),
        peak=2,
        response="one",
    )


def test_different_wake_counts_compare_by_round_and_pool_all_samples():
    a, b = _sample(), _sample()
    b.update(scheduled_ms=[0.15] * 8, entry_ms=[0.05] * 8, wakes_ms=[0.5] * 70)
    b["lag"] = describe(b["wakes_ms"], LIMITS)
    b["hits"] = 0
    b["shared"] = 8
    for side in a, b:
        events.check(CASES["double"], side)
    blocks = [dict(before=[a, a], after=[b, b]), dict(before=[a, a], after=[b, b])]
    result = events.summary(blocks)
    assert result["pooled"]["before"]["n"] == 524 and result["pooled"]["after"]["n"] == 280
    assert result["pooled"]["before"]["above"]["200"] == 4
    stats = result["comparisons"]
    assert stats["round_p95_ms"]["before"]["n"] == 4
    assert stats["round_max_ms"]["paired_ms"] == -249.5
    assert stats["scheduled_ms"]["blocks"] == 2 and stats["scheduled_ms"]["before"]["n"] == 32
    assert stats["scheduled_ms"]["p95_pct"] == pytest.approx(-25)
    b["body"] = "different"
    with pytest.raises(ValueError):
        events.summary(blocks)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("workers", 3),
        ("hits", 3),
        ("answers", 7),
        ("misses", 1),
        ("scheduled_ms", [0.2] * 7),
        ("done_ms", [0.1] * 8),
        ("wakes_ms", [1] * 130),
        ("writer", {"wrong": True}),
        ("response", "other"),
        ("images", ["one"]),
        ("peak", 1),
    ],
)
def test_incomplete_or_duplicate_work_fails_independently_of_the_other_arm(key, value):
    fake = deepcopy(_sample())
    fake[key] = value
    with pytest.raises(ValueError):
        events.check(CASES["double"], fake)
