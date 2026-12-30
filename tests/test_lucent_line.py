"""A three-hour dead phase with a real dormant neighbour and a committed final portrait."""

import asyncio

import pytest

import structure as s
from lab import line


def test_the_fresh_heir_releases_the_old_graph_and_has_exactly_one_final_capture():
    g = s.genome_from_seed(42)
    parent = s.grow(s.grow(s.germinate(42), g, 1, 6), g, 0, 100)
    assert s.is_dead(parent)
    report = asyncio.run(line.follow(1, parent))
    assert report["hours"] == 3 and report["observations"] == 360
    assert [sample["dead_ticks"] for sample in report["readings"]] == [1, 2, 0]
    assert [sample["generation"] for sample in report["readings"]] == [1, 1, 2]
    assert report["events"] == {"baseline": 1, "germination": 1, "succession": 1}
    assert len(report["finals"]) == 1
    assert report["watched"]["body"] == 4  # One retired parent and three retired dry readings.
    assert report["after_close"]["stores"] == 0
    assert report["dry_uploads"] == 1


@pytest.mark.parametrize("count", (0, 17))
def test_line_pressure_is_bounded_even_on_an_unexpected_history(count):
    with pytest.raises(ValueError):
        asyncio.run(line.follow(count))
