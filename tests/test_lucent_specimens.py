"""Independent correspondence from biological recipe to final local PNG, words and GIF."""

import hashlib
import io
import json
from dataclasses import replace
from pathlib import Path

import pytest
from PIL import Image

import bot
import flow
import render
import structure as s
import vesper
from lab import specimens


@pytest.fixture(autouse=True)
def scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))


def test_repeated_smoke_includes_fixed_annual_inputs_and_a_real_edge():
    series = specimens.smoke()
    assert [r.name for r in series] == ["closed", "first", "day", "annual"]
    assert s.is_germ(series[0].drawing.plant) and series[0].drawing.water == 1
    assert series[1].event == "first_growth"
    assert series[2].drawing.plant.step_count == 24
    assert series[3].kind == "constructed-annual" and series[3].drawing.rings
    assert specimens.smoke() == series
    images = []
    for case in series:
        row, metrics, files = specimens.examine(case, repeat=True)
        assert not row["motion"]
        assert row == json.loads(json.dumps(row, allow_nan=False))
        assert files.keys() == {case.name + ".png"}
        data = files[case.name + ".png"]
        record = row["image"]
        assert record["file"] == case.name + ".png"
        assert record["sha256"] == hashlib.sha256(data).hexdigest()
        assert record["bytes"] == len(data)
        assert record["projection"] == render.projection(case.drawing.plant, case.drawing.rings)
        with Image.open(io.BytesIO(data)) as decoded:
            assert [*decoded.size] == record["size"]
            assert hashlib.sha256(decoded.convert("RGB").tobytes()).hexdigest() == record["rgb"]
        p = case.drawing.plant
        assert row["biology"]["body"] == flow._body(p).hex()
        assert row["biology"]["nodes"] == len(p.nodes)
        assert row["inputs"]["seed"] == p.seed
        assert row["inputs"]["recipe"] == case.recipe
        assert row["image"]["key"] == flow.fingerprint(*case.drawing).hex()
        assert row["words"]["alt"] == bot._describe(case.drawing)[2]
        assert all(m > 0 for m in metrics.values())
        images.append(record["key"])
    assert len(set(images)) == len(series)


def test_opening_requires_a_real_one_step_transition_and_binds_the_gif():
    case = next(r for r in specimens.openings() if r.name == "stem")
    item, metrics, files = specimens.examine(case)
    assert case.event == "first_growth"
    assert item["motion"]["version"] == vesper.VERSION
    assert item["motion"]["sha256"] == hashlib.sha256(files["stem.gif"]).hexdigest()
    assert item["motion"]["file"] == "stem.gif" and metrics["motion_ms"] > 0
    assert item["motion"]["duration_ms"] == 3600 and 12 <= item["motion"]["frames"] <= 17
    assert item["motion"]["key"] != item["image"]["key"]
    assert item["motion"]["alt"].endswith(item["words"]["alt"])
    with pytest.raises(ValueError):
        specimens.examine(replace(case, event="flowering"))
    with pytest.raises(ValueError):
        specimens.examine(replace(case, before=None))
    with pytest.raises(ValueError):
        specimens.examine(replace(case, before=case.drawing.plant))


def test_unbounded_invalid_and_duplicate_recipes_are_rejected():
    trial = specimens.smoke()[0]
    for bad in ("", "child/leaf", "../leaf", "stem~1", "x" * 100):
        with pytest.raises(ValueError):
            specimens.examine(replace(trial, name=bad))
    for changes in (dict(water=-0.1), dict(voice=float("nan")), dict(wind=1), dict(phase=True)):
        with pytest.raises(ValueError):
            specimens.examine(replace(trial, drawing=trial.drawing._replace(**changes)))
    with pytest.raises(ValueError):
        specimens.validate([trial, trial])


def test_standard_has_twelve_distinct_fixed_drivers_and_required_special_states():
    series = specimens.standard()
    specimens.validate(series)
    cases = {item.name: item for item in series}
    assert len({q.drawing.plant.seed for k, q in cases.items() if k.startswith("habit-")}) == 12
    assert len(cases["dense"].drawing.plant.nodes) == 218
    p = cases["tipless"].drawing.plant
    assert not p.active_tips and not s.is_dead(p)
    assert s.is_dead(cases["death"].drawing.plant)
    assert s.germinate_successor(cases["death"].drawing.plant) == cases["child"].drawing.plant
    assert cases["host"].drawing.plant.epiphyte is not None
    assert cases["year"].drawing.rings and not cases["host"].drawing.rings
    assert cases["year"].drawing.plant == cases["host"].drawing.plant
    assert cases["cups"].event == "flowering" and cases["cups"].before
    assert s.has_seeded(cases["host"].drawing.plant)
    assert any(q.drawing.water == 0 for q in series)
