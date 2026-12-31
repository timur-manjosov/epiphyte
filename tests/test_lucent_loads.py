"""Verify the workload, including the zero-reader control and a concurrent real writer."""

import asyncio

import pytest

import bot
import flow
import structure as s
from lab import loads
from lab.trace import Edge, Phase


def _small():
    return s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, 3)


@pytest.mark.parametrize(
    ("scenario", "misses", "private"),
    [
        ("hit", 1, 8),
        ("miss", 1, 8),
        ("single", 1, 8),
        ("double", 2, 8),
        ("hot", 2, 8),
        ("two", 2, 0),
        ("tick", 3, 8),
    ],
)
def test_complete_work_through_the_last_local_answer(scenario, misses, private):
    results = asyncio.run(loads.run(loads.CASES[scenario], _small(), 0.7, True))
    assert results["misses"] == misses
    assert results["shared"] + results["hits"] == private - int(scenario == "miss")
    assert results["answers"] == private
    assert len(results["scheduled_ms"]) == len(results["done_ms"]) == private
    assert all(t <= u for t, u in zip(results["scheduled_ms"], results["done_ms"], strict=True))
    marks = results["trace"]["rows"]
    assert sum(m.phase == Phase.INTERACTION for m in marks) == private
    assert sum(m.phase == Phase.DEFER and m.edge == Edge.END for m in marks) == private
    assert sum(m.phase == Phase.REPLY and m.edge == Edge.END for m in marks) == private
    assert sum(m.phase == Phase.SAVE and m.edge == Edge.END for m in marks) == int(scenario == "tick")
    assert sum(m.phase == Phase.MOCK and m.edge == Edge.END for m in marks) == int(scenario == "tick")
    assert sum(m.phase == Phase.PNG and m.edge == Edge.END for m in marks) == misses - int(
        scenario in ("hot", "hit")
    )
    assert results["lag"]["n"] and results["lag"]["n"] == len(results["wakes_ms"])
    if scenario == "tick":
        assert results["writer"]["ticks"] == results["writer"]["uploads"] == 1
        assert results["writer"]["before"] != results["writer"]["after"]


def test_a_late_job_owns_its_slot_and_counts_as_a_withdrawal(monkeypatch):
    import vesper

    now = 0.0
    gate = flow.AnimationGuard
    checkpoints = []

    def late(reading, kind, check):
        nonlocal now
        checkpoints.append(now)
        now = vesper.WORK_SECONDS
        check()
        raise AssertionError("A late render continued")

    monkeypatch.setattr(flow, "AnimationGuard", lambda **kw: gate(**kw, work_clock=lambda: now))
    monkeypatch.setattr(bot, "_animate", late)
    motion = (_small(), bot._Drawing(_small(), 0.7, 0.0, (), False, 0), "first_growth")
    result = asyncio.run(loads.run(loads.CASES["opening"], motion[0], 0.7, True, motion[1:]))
    assert result["answers"] == 8 and result["misses"] == 1
    assert result["animation"]["result"] == "withdrawn"
    assert checkpoints == [0] and result["animation"]["worker_ms"] > 0
    assert result["wall_ms"] >= result["animation"]["worker_ms"]


def test_an_optical_failure_cannot_be_counted_as_a_success(monkeypatch):
    monkeypatch.setattr(bot, "_animate", lambda *args: None)
    scene = bot._Drawing(_small(), 0.7, 0.0, (), False, 0)
    with pytest.raises(ValueError):
        asyncio.run(loads.run(loads.CASES["clip"], scene.plant, 0.7, False, (scene, "first_growth")))
    assert flow.RENDERS == 2
