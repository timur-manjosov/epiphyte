"""The offline genotype design includes observable failures, not just seed labels."""

import json
import random
from pathlib import Path

import pytest

import firstlight
import flow
import structure as s
import voice
from aureole import halo
from jadeweave import leaves, roots, wood
from lab import genetics


def test_complete_corners_and_stratified_intermediate_values():
    state = random.getstate()
    design = genetics.plan()
    assert random.getstate() == state and design == genetics.plan()
    assert len(set(design.values())) == 512 + 128
    targets = {sum(127 << (7 * j) for j in range(9) if i & (1 << j)) for i in range(512)}
    assert targets == {seed for k, seed in design.items() if k.startswith("corner-")}
    middle = [v for k, v in design.items() if k.startswith("stratum-")]
    for col in range(9):
        assert sorted((seed >> (7 * col)) & 127 for seed in middle) == list(range(128))
    assert len({voice.signature(seed) for seed in middle}) == 12


@pytest.mark.parametrize("seed", [0, 2**63 - 1, 0x5A5A_1234_ABCD_0F0F])
def test_actual_growth_and_reserve_at_three_chunk_boundaries(seed):
    row = genetics.examine(seed)
    assert row == json.loads(json.dumps(row, allow_nan=False)) == genetics.examine(seed)
    player = s.germinate(seed)
    g = s.genome_from_seed(seed)
    for result, (steps, water) in zip(row["history"], [(45, 1.0), (6, 0.0), (17, 0.89)], strict=True):
        player = s.grow(player, g, water, steps, 0.8, 0.5, 0.5, 0.5)
        assert result["body"] == flow._body(player).hex()
        assert result["nodes"] == len(player.nodes)
        assert result["dead"] == s.dead_node_count(player)
    crown = row["geometry"]
    assert crown["blades"] == row["history"][0]["tips"] * leaves.count(g, 1.0)
    assert crown["roots"] == 14 and crown["sections"] >= 2
    assert row["signature"]["clearance"] > 0.014
    assert row["optics"]["wet"] == row["optics"]["dry"]
    assert 0 < row["optics"]["twigs"] <= crown["sections"]
    assert row["optics"]["root_limit"] < 550
    assert len(row["optics"]["root_sha256"]) == 64
    if seed == 2**63 - 1:
        assert row["history"][0]["nodes"] == 218 and crown["blades"] == 160
        assert row["optics"]["checked"] == 160


def test_collapsed_orbit_lost_blade_and_bad_codec_are_all_detected(monkeypatch):
    contour = halo.Signature.contours
    seed = 0x5A5A_1234_ABCD_0F0F
    with monkeypatch.context() as m:
        m.setattr(halo.Signature, "contours", lambda self: [contour(self)[0]] * 4)
        with pytest.raises(ValueError, match="orbit"):
            genetics.examine(seed)
    with monkeypatch.context() as m:
        m.setattr(genetics.portrait, "arrange", lambda *args: [])
        with pytest.raises(ValueError, match="organ"):
            genetics.examine(seed)
    with monkeypatch.context() as m:
        m.setattr(s, "deserialize", lambda fields: s.germinate(seed))
        with pytest.raises(ValueError, match=r"chunk|codec"):
            genetics.examine(seed)


def test_missing_optical_anchors_and_flooded_root_tips_are_detected(monkeypatch):
    from dataclasses import replace

    seed = 0x5A5A_1234_ABCD_0F0F
    with monkeypatch.context() as m:
        m.setattr(wood, "_samples", lambda arm: replace(arm, ids=arm.ids[1:]))
        with pytest.raises(ValueError, match="anchor"):
            genetics.examine(seed)
    original = roots.fibres

    def flood(layer, spread, limit=None):
        if limit is None or not spread:
            return original(layer, spread)
        paths = original(layer, spread, limit)
        paths[1] = replace(paths[1], path=(*paths[1].path[:-1], (100, 550)))
        return paths

    monkeypatch.setattr(roots, "fibres", flood)
    with pytest.raises(ValueError, match="aerial"):
        genetics.examine(seed)


def test_all_nine_real_mutations_are_separate_from_one_at_a_time_edits(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    results = genetics.lineage()
    assert len(results["axis"]) == 9
    for name in ("successors", "controls"):
        rows = results[name]
        assert len(rows) == (12 if name == "successors" else 9)
        assert len({p["gene"] for p in rows}) == 9
        for pair in rows:
            a = int(pair["before"]["seed"], 16)
            b = int(pair["after"]["seed"], 16)
            assert pair["synthetic_edit"] == (name == "controls")
            if name == "successors":
                assert b == s.mutate(a)
                assert pair["dead"]["mood"] == "dead"
                assert pair["newborn"]["generation"] == 2
            assert len(pair["changed"]) <= 1
            assert halo.signature(firstlight.identity(a)) != halo.signature(firstlight.identity(b))
