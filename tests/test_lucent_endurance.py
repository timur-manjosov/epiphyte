"""A cancellation still entails two finishes, eight readers and no ownership of the old graph."""

import asyncio

import pytest

import structure as s
from lab import endurance


def test_alternate_independent_bodies_through_two_slots_and_cancelled_owners():
    small = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, 3)
    crown = s.grow(s.germinate(645), s.genome_from_seed(645), 1.0, 5)
    result = asyncio.run(endurance.painters(crown, small, 2))
    assert len(result["blocks"]) == 2
    for i, block in enumerate(result["blocks"], 1):
        assert block["answers"] == 8
        assert block["renders"] == 2 and block["cancelled"] == 1
        assert block["resources"]["peak_keys"] == 2
        assert block["resources"]["misses"] == 2 * i
        assert block["resources"]["shared"] + block["resources"]["hits"] == 9 * i
        assert not any(block["retained"].values())
    assert result["watched"]["body"] == 2
    assert result["watched"]["plate"] == result["watched"]["diffuse"] == 4
    assert result["watched"]["future"] >= 20
    assert result["after_close"]["cached_bytes"] == 0
    assert not result["after_close"]["pending"]


@pytest.mark.parametrize("count", (0, 1, 257))
def test_retention_experiments_have_a_bounded_repeat_count(count):
    with pytest.raises(ValueError):
        asyncio.run(endurance.painters(s.germinate(42), s.germinate(43), count))
