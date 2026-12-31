"""An annual outline is independent of the grown camera and the shape's history."""

from copy import deepcopy

import pytest

import render
from aureole import heartwood
from lab import comparison, genetics, radial, validation


def test_the_genotype_sweep_checks_the_actual_annual_inverse_and_old_outline():
    seed = 0x5A5A_1234_ABCD_0F0F
    result = genetics.examine(seed)
    old = result["historical_section"]
    assert old["domain"] == "rings/1" and old["vertices"] == 240
    assert old["seed"] == seed and len(old["sha256"]) == 64
    current = result["section"]
    assert current["domain"] == "rings/2" and current["seed"] == seed
    assert len(current["sha256"]) == 64 and current["sha256"] != old["sha256"]
    assert current["cells"] == len(heartwood.mesh(seed))
    assert 0 < current["minimum_slope"] <= 1 <= current["maximum_slope"] < 2


def test_missing_cell_cannot_be_mistaken_for_a_new_annual_treatment(monkeypatch):
    cells = heartwood.mesh(0)
    # Omit an interior cell rather than an expendable corner outside the wood.
    cells.pop(next(i for i, (_, xy) in enumerate(cells) if min(xy[::2]) == 0))
    monkeypatch.setattr(heartwood, "mesh", lambda seed: cells)
    with pytest.raises(ValueError, match="annual"):
        genetics.examine(0)


def test_logarithmic_slope_accounts_for_the_pith_and_checks_each_corner():
    # R=x+y on the first unit square has Q=R everywhere. Omit the undefined 0/0.
    assert radial._slopes((0, 0, 1, 1), (0.0, 1.0, 2.0, 1.0), 0) == [1, 1, 1]
    # R=xy on [1,2] x [2,4] has Q=2R, even with unequal cell dimensions.
    assert radial._slopes((1, 2, 2, 4), (2.0, 4.0, 8.0, 4.0), 0) == [2] * 4
    with pytest.raises(ValueError, match="Reversed annual"):
        radial._slopes((1, 2, 2, 4), (2.0, 4.0, 1.0, 4.0), 0)


@pytest.mark.parametrize("change", (0, 1))
def test_a_backwards_patch_or_an_open_seam_in_the_interpolant_fails(monkeypatch, change):
    cells = heartwood.mesh(0)
    box, corners = cells[len(cells) // 3]
    broken = list(corners)
    broken[change] = 0 if not change else 2 * heartwood.TURNS
    cells[len(cells) // 3] = box, tuple(broken)
    monkeypatch.setattr(heartwood, "mesh", lambda seed: cells)
    with pytest.raises(ValueError, match="annual"):
        genetics.examine(0)


def test_a_permuted_historical_polygon_is_detected_before_any_timing_or_version_comparison(monkeypatch):
    original = render._ring_outline

    def reversed_edge(*args):
        path = original(*args)
        path[2], path[3] = path[3], path[2]
        return path

    monkeypatch.setattr(render, "_ring_outline", reversed_edge)
    with pytest.raises(ValueError, match="historical"):
        genetics.examine(42)


def test_annual_geometry_is_classified_separately_and_only_in_its_own_domain():
    old = dict(domain="rings/1", seed=0, sha256="01", vertices=240)
    trial = dict(seed=0, history=[1], optics={"rows": [9]}, historical_section=old, section=old)
    arm = dict(edition=dict(voice="vesper-voice/1", grown="aureole/1", annual="rings/1"))
    arm.update(samples={}, trials={"corner-000": trial})
    curr = deepcopy(arm)
    curr["edition"].update(grown="aureole/2", annual="rings/2")
    t = curr["trials"]["corner-000"]
    t["section"] = dict(domain="rings/2", seed=0, sha256="02", cells=9000)
    t["optics"] = dict(rows=[10])

    def findings():
        return {r.contract: r.finding for r in comparison.matrix({"vesper": arm, "candidate": curr})}

    assert findings() == dict(
        genetics="same", optics="expected", historical_section="same", section="expected"
    )
    t["section"]["domain"] = "aureole/2"
    assert findings()["section"] == "unexpected"
    curr["edition"]["annual"] = "rings/1"
    t["section"]["domain"] = "rings/1"
    assert findings()["section"] == "unexpected"
    curr["edition"]["annual"] = "rings/3"
    t["section"]["domain"] = "rings/3"
    assert findings()["section"] == "review"
    curr["edition"]["annual"] = "rings/2"
    t["section"]["domain"] = "rings/2"
    t["historical_section"]["sha256"] = "03"
    assert findings()["historical_section"] == "unexpected"
    t["seed"] = 1
    assert findings()["genetics"] == "unexpected" and findings()["section"] == "review"


def test_readback_requires_the_whole_genotype_section_from_the_selected_edition(tmp_path, monkeypatch):
    root = tmp_path / "candidate"
    root.mkdir()
    monkeypatch.setattr(genetics, "plan", lambda: {"corner-000": 0})
    edition = dict(role="candidate", commit="a" * 40, sources="b" * 64, annual="rings/2")
    old = dict(domain="rings/1", seed=0, sha256="0" * 64, vertices=240)
    new = dict(domain="rings/2", seed=0, sha256="1" * 64, cells=9010, minimum_slope=0.8, maximum_slope=1.2)
    correct = dict(seed=0, historical_section=old, section=new)

    def check(row):
        ev = dict(edition=edition, samples={}, trials={"lineage": {}, "corner-000": row})
        return validation.arm(root, "exhaustive", ev, {"exhaustive": {}})

    assert check(correct) == set()
    for bad in (
        dict(seed=0, historical_section=old),
        dict(correct, historical_section=dict(old, vertices=239)),
        dict(correct, historical_section=dict(old, sha256="short")),
        dict(correct, section=old),
        dict(correct, section=dict(new, seed=1)),
        dict(correct, section=dict(new, cells=0)),
        dict(correct, section=dict(new, minimum_slope=0)),
        dict(correct, section=dict(new, maximum_slope=float("inf"))),
    ):
        with pytest.raises(ValueError, match="annual"):
            check(bad)
    edition["annual"] = "rings/1"
    assert check(dict(correct, section=old)) == set()
    with pytest.raises(ValueError, match="annual"):
        check(dict(correct, section=dict(old, sha256="2" * 64)))
