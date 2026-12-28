"""Reproducible, offline review of the same pixels delivered by the bot."""

import hashlib
from pathlib import Path

import pytest

import flow
import structure as s
from scripts import aureole_baseline, aureole_study, lumenflow_baseline


def test_comparison_refuses_a_mixed_tree_before_starting_any_painter(tmp_path):
    assert aureole_baseline.BASE == "67d4e7eceb01ef2ad87b01fcdf558f7028679e6f"
    assert aureole_baseline.SOURCE != lumenflow_baseline.SOURCE
    for root in (tmp_path, Path(__file__).resolve().parents[1]):
        with pytest.raises(ValueError, match=aureole_baseline.BASE):
            aureole_baseline.verify(root)


def test_timing_probes_replay_the_production_painter_and_count_one_body(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    import aureole_cost

    row = aureole_cost.profile("first", 2)
    assert row["inputs"]["nodes"] == 2
    calls = row["calls"]
    for stage in (
        "anatomy",
        "projection",
        "marks_and_sort",
        "optical_graph",
        "scattering",
        "transfer",
        "atmosphere",
        "halo_geometry",
        "halo_raster",
        "particles",
        "reflection",
        "ripples",
        "scene",
        "png",
        "identity",
    ):
        assert calls[stage] == 1
        assert row["stages"][stage]["n"] == 2
    assert calls["coverage"] == calls["occlusion"] > 1
    case, voice = aureole_cost.fixture("first")
    png = flow.paint(case.p, case.water, voice, (), False)
    assert row["png_sha256"] == hashlib.sha256(png).hexdigest()


def test_offline_treatments_change_the_room_but_leave_no_style_switch_or_body_change():
    body = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 2)
    before = s.serialize(body)
    args = body, 0.85, 1, (), True, 0
    original = flow.paint(*args)
    designs = {}
    for name in aureole_study.VARIANTS:
        with aureole_study.study(name):
            designs[name] = flow.paint(*args)
            assert designs[name] == flow.paint(*args)
        assert s.serialize(body) == before
    assert len(set(designs.values())) == 3
    assert flow.paint(*args) == original == designs["aureole"]
    with pytest.raises(ValueError), aureole_study.study("unknown"):
        pass
