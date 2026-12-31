"""A stress report must keep timing variations away from biological release evidence."""

from copy import deepcopy

import pytest

from lab import stress


def _result():
    return dict(
        nodes=[1, 2, 3],
        wall_ms=2.1,
        media="image",
        rows=[dict(status="stable", latency=2.0), dict(status="complete", latency=4.0)],
        samples=[1, 2, 3],
    )


def test_closed_whitelist_for_scientific_evidence():
    row = _result()
    report = stress.divide(row, ("nodes", "media"))
    assert report["evidence"] == dict(nodes=[1, 2, 3], media="image")
    assert set(report["observations"]) == {"rows", "wall_ms", "samples"}
    assert row == _result()
    changed = deepcopy(row)
    changed["wall_ms"] = 100
    changed["new"] = {"status": "inferred"}
    assert stress.divide(changed, ("nodes", "media"))["evidence"] == report["evidence"]
    with pytest.raises(ValueError):
        stress.divide(row, ("media", "missing"))
    with pytest.raises(ValueError):
        stress.divide(row, ("media", "media"))


def test_a_large_route_count_and_a_known_controlled_failure_are_in_the_matrix():
    assert {
        "population-64",
        "population-256",
        "private",
        "owners",
        "succession",
        "events",
        "eviction",
    } <= set(stress.CASES)
    assert len(set(stress.CASES)) == len(stress.CASES)
    with pytest.raises(ValueError):
        stress.run("256000")
