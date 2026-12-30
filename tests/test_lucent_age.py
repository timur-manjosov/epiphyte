"""Read the actual panels on both sides of each day boundary."""

import pytest

import bot
import moisture
import presentation as p
import structure as s

HOUR = bot.TICK_INTERVAL_SECONDS
EDGES = ((0, ""), (1, ""), (23, ""), (24, "1 day"), (25, "1 day"), (47, "1 day"), (48, "2 days"))


def _reading(panel: p.Panel, key: str) -> str:
    return next(field.value for field in panel.fields if field.name == key)


@pytest.mark.parametrize(("hours", "duration"), EDGES)
def test_age_in_both_footers_and_readings(hours: int, duration: str) -> None:
    plant = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, hours)
    front = p.compose(plant, 1.0, HOUR)
    back = p.compose_instruments(plant, 1.0, HOUR)
    assert front.footer == back.footer
    assert front.footer.split(" · ")[2] == (duration or "first day")
    assert _reading(back, "Age") == (duration or "less than a day")


@pytest.mark.parametrize(("hours", "duration"), EDGES[2:])
def test_lifetime_after_loss(hours: int, duration: str) -> None:
    genome = s.genome_from_seed(42)
    rooted = s.grow(s.germinate(42), genome, 1.0, 1)
    dead = s.grow(rooted, genome, 0.0, hours - 1)
    assert all(node.state is s.NodeState.DEAD for node in dead.nodes)
    front = p.compose(dead, 0.0, HOUR)
    back = p.compose_instruments(dead, 0.0, HOUR)
    assert front.footer == back.footer
    assert front.footer.split(" · ")[2] == "lived " + (duration or "less than a day")
    assert _reading(back, "Age") == (duration or "less than a day")


def test_the_guest_keeps_its_own_age() -> None:
    genome = s.genome_from_seed(42)
    joined = s.grow(s.germinate(42), genome, 1.0, s.EPIPHYTE_MIN_AGE)
    for hours, duration in EDGES:
        host = s.grow(joined, genome, 1.0, hours)
        assert host.epiphyte is not None and host.epiphyte.structure.step_count == hours
        back = p.compose_instruments(host, 1.0, HOUR)
        assert _reading(back, "Age") == f"{host.step_count // 24} days"
        assert _reading(back, "Epiphyte") == (duration + " old" if duration else "newly settled")


def test_ring_and_crown_counts() -> None:
    seed = s.germinate(42)
    assert _reading(p.compose_instruments(seed, 0.5, HOUR), "Crown") == "1 growing tip"
    plant = s.grow(seed, s.genome_from_seed(42), 1.0, 24)
    rings = (s.Ring(1, 0.6, False), s.Ring(2, 0.5, True))
    for years, duration in ((1, "1 year"), (2, "2 years")):
        front = p.compose(plant, 0.5, HOUR, rings[:years])
        back = p.compose_instruments(plant, 0.5, HOUR, rings[:years])
        assert _reading(front, "Rings") == _reading(back, "Rings") == duration
        assert _reading(back, "Crown") == "4 growing tips"


def test_help_uses_singular_for_a_one_unit_duration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(moisture, "DEFAULT_HALF_LIFE_SECONDS", 8 * 3600)
    monkeypatch.setattr(moisture, "WATERING_WINDOW_SECONDS", 3600)
    monkeypatch.setattr(s, "WIND_LINGER_SECONDS", 1)
    text = "\n".join(page.description or "" for page in bot.build_help_pages())
    for phrase in ("about 1 day of real quiet", "within 1 hour,", "1 second after"):
        assert phrase in text
