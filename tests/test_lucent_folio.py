"""A review print must be attributable to a real exposure in every revision."""

from copy import deepcopy
from pathlib import Path

import pytest

import structure as s
from lab import specimens


@pytest.fixture(autouse=True)
def locations(monkeypatch):
    for directory in ("scripts", "bench"):
        monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / directory))


def test_review_changes_only_the_display_reading_for_each_crown():
    from lab import folio

    items = list(folio.habits())
    assert len(items) == 72
    assert len({q.drawing.plant.seed for q in items}) == 12
    for i in range(12):
        line = items[6 * i : 6 * (i + 1)]
        d = line[0].drawing
        assert d.plant.step_count == 96
        assert [v.drawing.water for v in line] == [0, 0.15, 0.4, 0.7, 0.95, 1]
        assert [v.name for v in line] == [f"line-{i + 1:02}-{m:03}" for m in (0, 15, 40, 70, 95, 100)]
        for v in line:
            assert v.kind == "optical" and v.recipe == line[0].recipe
            assert v.drawing.plant is d.plant and v.drawing._replace(water=0.0) == d
    specimens.validate(items)


def test_disclose_all_constructed_sections_and_vary_one_input_at_a_time():
    from lab import folio

    items = {q.name: q for q in folio.sections()}
    specimens.validate(list(items.values()))
    assert all(v.kind == "constructed-annual" for v in items.values())
    assert len(items["years-many"].drawing.rings) == 350
    assert len(items["years-opening"].drawing.rings) == 2
    low, high, scar, other = (items["years-" + k].drawing for k in ("low", "high", "scar", "other"))
    assert [r.year for r in low.rings] == list(range(2016, 2024))
    assert low.plant == high.plant == scar.plant and high.plant.seed != other.plant.seed
    assert other.rings == high.rings
    assert [r.vitality for r in low.rings] == [0.05] * 8
    assert [r.vitality for r in high.rings] == [r.vitality for r in scar.rings] == [0.94] * 8
    assert [r.year for r in scar.rings if r.scarred] == [2019]
    assert not any(r.scarred for r in high.rings)


def test_short_and_absent_voice_have_the_same_living_host():
    from lab import folio

    a, b, c = [folio.example(name).drawing for name in ("first", "short", "full")]
    assert a.plant == b.plant == c.plant and len(a.plant.nodes) == 2
    assert s.root_spread(a.voice) == 0 < s.root_spread(b.voice) < 0.09
    assert s.root_spread(c.voice) == 1
    assert b._replace(voice=a.voice) == c._replace(voice=a.voice) == a


def test_reject_drift_in_equivalent_and_revised_prints():
    from lab import folio

    # Minimal records isolate the four-way grouping from the separate
    # lab.validation check of keys, source pins, decoded frames and media.
    a = dict(
        inputs={"water": 0.4, "rings": []},
        biology={"body": "same"},
        words={"alt": "one"},
        history={"old": "a"},
        image={"projection": "aureole/1", "key": "1", "sha256": "aa", "rgb": "xx", "file": "a.png"},
        motion=None,
    )
    b = dict(a, image={"projection": "aureole/2", "key": "2", "sha256": "bb", "rgb": "yy", "file": "a.png"})
    c = dict(a, image={"projection": "aureole/2", "key": "3", "sha256": "cc", "rgb": "zz", "file": "a.png"})
    folio.correspondence("control", a, deepcopy(a), b, c)
    with pytest.raises(ValueError, match="control"):
        folio.correspondence("control", a, b, b, c)
    for wrong in (
        dict(b, biology={"body": "different"}),
        dict(b, inputs={"water": 0.41}),
        dict(b, image=dict(b["image"], key="1")),
        dict(b, history={"old": "q"}),
        dict(b, words={"alt": "two"}),
    ):
        with pytest.raises(ValueError, match="control"):
            folio.correspondence("control", a, a, wrong, c)
        with pytest.raises(ValueError, match="control"):
            folio.correspondence("control", a, a, b, wrong)


def test_only_the_two_reviewed_earlier_steps_can_be_intermediate_sources(tmp_path):
    import lucent_prints as prints

    for label in ("vesper", "exact", "detail", "candidate", "unknown"):
        with pytest.raises(ValueError):
            prints.source(label, tmp_path)
    (tmp_path / "bot.py").write_text("raise AssertionError()")
    with pytest.raises(ValueError):
        prints.source("detail", tmp_path)


def test_refuse_an_unpaired_or_stale_lab_before_making_a_sheet():
    import lucent_prints as prints

    from lab import control

    old = dict(commit=control.VESPER, clean=True)
    tested = dict(sources="current", clean=True)
    manifest = dict(profile="lifecycle", hold=False, arms=dict(candidate=tested, vesper=old))
    prints.require(manifest, "lifecycle", "current")
    for record in (
        dict(manifest, hold=True),
        dict(manifest, profile="standard"),
        dict(manifest, arms={"candidate": tested}),
        dict(manifest, arms=dict(candidate=tested, vesper=dict(old, commit="older"))),
        dict(manifest, arms=dict(candidate=dict(tested, clean=False), vesper=old)),
    ):
        with pytest.raises(ValueError):
            prints.require(record, "lifecycle", "current")
    with pytest.raises(ValueError):
        prints.require(manifest, "lifecycle", "stale")
