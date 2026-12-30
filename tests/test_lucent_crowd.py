"""A larger population still needs actual opens, repairs and stopped restarts."""

import asyncio

import pytest

from lab import crowd


def test_repeated_loss_and_motion_repair_do_not_multiply_the_population():
    async def run():
        off = await crowd.exercise(4, False, repairs=4, starts=2)
        on = await crowd.exercise(4, True, repairs=4, starts=2)
        assert off["final"] == on["final"]
        assert off["calls"].get("gif", 0) == 0 and on["calls"]["gif"] == 1
        for report in off, on:
            assert report["first"]["peak_queue"] == report["first"]["stores"] - 1 == 4
            assert report["calls"]["posts"] == 4 + 4
            assert report["calls"]["histories"] == 2
            assert report["unchanged"] == [12, 12]
            assert len(report["closed"]) == 2
            assert all(sample["stores"] == sample["cache"] == 0 for sample in report["closed"])
            assert report["recovered"] == ["lost", "incomplete"] * 2

    asyncio.run(run())


def test_large_cases_scale_the_original_route_count_without_changing_the_caps():
    for n in 16, 64, 256:
        plants = crowd.population(n)
        assert len(plants) == n == len({plant.seed for plant, _ in plants})
        assert sum(water == 0 for _, water in plants) == n - n // 16 - 1
    for n in 0, 1, 257:
        with pytest.raises(ValueError):
            crowd.population(n)
