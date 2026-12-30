"""The offline experiment must keep both trees apart and retain all cold pairs."""

import copy
from pathlib import Path

import pytest

from lab import control


def test_reject_stale_control_before_import(tmp_path: Path) -> None:
    marker = tmp_path / "imported"
    (tmp_path / "flow.py").write_text(f"open({str(marker)!r},'w').close()")
    with pytest.raises(ValueError, match="d0a5eb0"):
        control.vesper(tmp_path)
    assert not marker.exists()


def test_alternate_every_tag_across_process_starts_and_within_each_block() -> None:
    for size in (1, 2, 3, 11):
        tags = tuple(f"test{i}" for i in range(size))
        schedule = list(control.plan(tags, 4))
        for tag in tags:
            arms = [reverse for _, name, reverse in schedule if tag == name]
            assert len(arms) == 4 and arms == [arms[0], not arms[0]] * 2
        for n in range(4):
            block = [name for i, name, _ in schedule if n == i]
            assert block == list(tags[n % size :] + tags[: n % size])
    with pytest.raises(ValueError):
        list(control.plan(("dense", "dense"), 4))


def _pair():
    inputs = dict(tag="dense", nodes=218, body="original", water=1.0, voice=0.0, wind=False)
    before = dict(
        inputs=inputs,
        projection="aureole/1",
        fingerprint="a",
        phase=0,
        jobs=1,
        png_sha256="b",
        png_bytes=12345,
        wall_ms=dict(n=2, samples=[300, 410]),
        cpu_ms=dict(n=2, samples=[270, 406]),
        warm_ms=dict(n=2, samples=[292, 400]),
        fingerprint_ms=dict(n=2, samples=[2, 3]),
    )
    after = copy.deepcopy(before)
    after.update(projection="aureole/2", fingerprint="c", png_sha256="d", png_bytes=23456)
    after["wall_ms"]["samples"] = [275, 350]
    return dict(before=before, after=after)


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("broken", ["water", "fingerprint", "phase", "lost", "nonfinite", "version"])
def test_visual_revision_does_not_excuse_losing_a_pair_or_changing_an_input(side, broken) -> None:
    row = _pair()
    bad = row[side]
    if broken == "water":
        bad["inputs"]["water"] = 0.95
    elif broken == "fingerprint":
        bad["fingerprint"] = "c" if side == "before" else "a"
    elif broken == "phase":
        bad["phase"] = 2
    elif broken == "lost":
        bad["cpu_ms"]["samples"].pop()
    elif broken == "nonfinite":
        bad["warm_ms"]["samples"][0] = float("nan")
    else:
        bad["projection"] = "firstlight/2"
    with pytest.raises(ValueError):
        control.static(row, "series", 2, "aureole/2")


def test_a_seed_must_keep_its_image_and_fingerprint() -> None:
    row = _pair()
    for part in row.values():
        part.update(projection="firstlight/2", phase=None)
        part["inputs"].update(tag="seed75", nodes=1, water=0.75)
    for field in ("fingerprint", "png_sha256", "png_bytes"):
        with pytest.raises(ValueError):
            control.static(row, "series", 2, "aureole/2")
        row["after"][field] = row["before"][field]
    control.static(row, "series", 2, "aureole/2")


def test_every_reported_sample_contributes_to_the_summary() -> None:
    blocks = [_pair(), _pair()]
    for row in blocks:
        control.static(row, "series", 2, "aureole/2")
    study = control.summarise("dense", "series", blocks)
    assert study["wall_ms"]["before"]["above"] == {"300": 2, "350": 2, "400": 2}
    assert study["wall_ms"]["after"]["above"] == {"300": 2, "350": 0, "400": 0}
    assert study["wall_ms"]["paired_ms"] == -42.5
    assert study["cpu_ms"]["blocks"] == 2
    assert study["warm_ms"]["before"]["n"] == 4
    assert study["fingerprint_ms"]["before"]["n"] == 4


def test_profile_preserves_organ_counts_even_at_a_version_boundary() -> None:
    row = _pair()
    for part in row.values():
        part["calls"] = dict(membrane=160, coverage=188, anatomy=1, blade_geometry=160)
    control.static(row, "profile", 2, "aureole/2")
    row["after"]["calls"]["membrane"] -= 1
    with pytest.raises(ValueError):
        control.static(row, "profile", 2, "aureole/2")
