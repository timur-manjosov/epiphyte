"""The offline experiment has fixed sources, calendar samples and a finite population."""

from pathlib import Path

import pytest

import structure as s
from lab import nord


def test_a_mixed_legacy_export_is_not_an_allowed_author(tmp_path):
    other = tmp_path / "source"
    other.mkdir()
    (other / "storage.py").write_text("raise AssertionError()")
    with pytest.raises(ValueError, match=nord.COMMIT):
        nord.pin(other)
    assert nord.COMMIT.startswith("85070cc")
    assert set(tmp_path.iterdir()) == {other}


def test_the_recipe_closes_the_calendar_at_real_growth_boundaries():
    cases = nord.recipes()
    assert len({c.label for c in cases}) == len(cases) == 16
    assert [case.label.split("-")[0] for case in cases[:8]] == ["sleep"] * 8
    for case in cases:
        assert case.dead_ticks == (2 if case.label == "handover" else 0)
        if case.steps > 400:
            continue
        p, years = nord.grow(case)
        assert p.step_count == sum(row.ticks for row in years.values()) == case.steps
        assert s.dead_node_count(p) == sum(row.wood_lost for row in years.values())
        assert all(y in (2025, 2026) for y in years)
        if case.label.startswith("sleep"):
            assert s.is_germ(p)
        if case.label == "tipless":
            assert not p.active_tips and not s.is_dead(p)
        if case.label == "handover":
            assert s.is_dead(p)
        if case.label == "flower":
            assert s.is_blooming(p, case.moisture)
        if case.label == "scar":
            assert s.dead_node_count(p) > 10 and not s.is_dead(p)
        s.validate(p)


def test_refuse_an_unknown_child_mode_even_in_an_empty_directory(tmp_path):
    with pytest.raises(ValueError):
        nord.launch(tmp_path, Path.cwd(), "other")
    assert not list(tmp_path.iterdir())


def test_interruption_cohort_uses_unmodified_steps_of_the_main_recipes():
    cases = nord.recipes()
    assert nord.cohort(True) == ((2, cases[1]), (9, cases[8]), (16, cases[15]))
    assert nord.cohort(False) == tuple(enumerate(cases, 1))
    assert tuple(c.label for _, c in nord.cohort(True)) == ("sleep-2", "shoot", "handover")
