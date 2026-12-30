"""A complete synthetic hour belongs to the real observation and storage code."""

import asyncio
import json
from dataclasses import replace

import pytest

import bot
import moisture
import observation
import structure as s
from lab import lifetimes


def test_family_recipes_have_explicit_inputs_and_bounds():
    series = lifetimes.FAMILIES
    assert len({r.name for r in series}) == len({r.seed for r in series}) == len(series) >= 4
    assert max(r.wet for r in series) > s.EPIPHYTE_MIN_AGE
    assert any(r.gap and r.pause >= s.RING_MIN_TICKS for r in series)
    for recipe in series:
        data = json.loads(json.dumps(recipe.inputs()))
        assert data["seed"] == recipe.seed and data["pulse"] == observation.PULSE
        assert data["start"] == recipe.start and data["step"] == observation.STEP
        assert recipe == lifetimes.Plan(**data["plan"])
        for bad in (
            dict(seed=True),
            dict(seed=2**63),
            dict(hours=5000),
            dict(wet=recipe.hours + 1),
            dict(initial=-1),
            dict(room=1),
            dict(gap=-1),
            dict(pause=0, gap=86400),
        ):
            with pytest.raises(ValueError):
                replace(recipe, **bad)


def test_life_replays_every_minute_without_simulating_the_pause(monkeypatch):
    recipe = lifetimes.Plan("trial", 42, 20, 2, 5, 6, 2, 86400)
    count = 0
    original = bot.EpiphyteClient.advance_life

    async def observe(self, guild, now):
        nonlocal count
        count += 1
        await original(self, guild, now)

    monkeypatch.setattr(bot.EpiphyteClient, "advance_life", observe)
    readings = []
    data = asyncio.run(lifetimes.follow(recipe, readings.append))
    other = []
    assert asyncio.run(lifetimes.follow(recipe, other.append)) == data
    assert count == 2 * 5 * observation.STEP // observation.PULSE
    assert readings == other and readings
    assert not list(bot.client._states)
    assert data["inputs"] == recipe.inputs()
    assert data["requests"] == 5 and len(data["series"]) == 5
    assert data["events"][0]["kind"] == "germination"
    assert data["events"][1]["kind"] == "first_growth"
    assert data["series"][0]["moisture"] == moisture.decay(1.0, observation.STEP)
    assert data["series"][0]["voice_credits"] == 24
    assert data["series"][1]["voice_credits"] == 0
    assert data["series"][2]["elapsed"] == 3 * observation.STEP
    assert data["series"][2]["at"] - data["series"][1]["at"] == 86400 + observation.STEP
    assert data["series"][2]["moisture"] == moisture.decay(data["series"][1]["moisture"], observation.STEP)
    assert data["series"][-1]["step"] == 5
    assert sum(y["ticks"] for y in data["years"]) == 5
    assert [r.name for r in readings[:3]] == ["dormant", "wet", "first_growth"]
    assert s.is_germ(readings[0].drawing.plant) and readings[0].drawing.water == 0
    assert s.is_germ(readings[1].drawing.plant) and readings[1].drawing.water == 1
    assert readings[2].hour == 1 and len(readings[2].drawing.plant.nodes) > 1
    assert readings[-1].hour == 5
    assert json.loads(json.dumps(data, allow_nan=False)) == data


def test_a_successor_keeps_the_real_parent_and_waits_for_the_committed_dead_phase():
    plan = lifetimes.Plan("brief", 38, 2, 1, 80, 0)
    views = []
    data = asyncio.run(lifetimes.follow(plan, views.append))
    assert data["series"][-1]["hour"] < plan.hours
    final = data["finals"]
    assert len(final) == 1 and len(final[0]["png"]) == 64 and len(final[0]["digest"]) == 64
    last = data["series"][-4:]
    assert [row["dead_ticks"] for row in last] == [0, 1, 2, 0]
    assert [row["generation"] for row in last] == [1, 1, 1, 2]
    assert not data["years"]
    assert [r["kind"] for r in data["events"][-3:]] == ["death", "succession", "germination"]
    pictures = {r.name: r.drawing.plant for r in views}
    assert pictures["successor"] == s.germinate_successor(pictures["death"])
    assert pictures["successor"].parent_seed == 38


def test_a_seed_that_never_extended_does_not_get_a_false_death_or_successor():
    plan = lifetimes.Plan("still", 42, 3, 1, 24, 0)
    views = []
    data = asyncio.run(lifetimes.follow(plan, views.append))
    assert data["series"][-1]["moisture"] < s.DIEBACK_MOISTURE_THRESHOLD
    assert [r["kind"] for r in data["events"]] == ["germination"]
    assert not data["finals"] and all(s.is_germ(r.drawing.plant) for r in views)
