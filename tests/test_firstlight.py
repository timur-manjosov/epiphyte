"""Firstlight's contract at the boundary between the seed and the grown tree."""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import sys
from dataclasses import astuple
from itertools import pairwise

import pytest
from hypothesis import given
from hypothesis import strategies as st
from PIL import Image, ImageStat

import aureole
import firstlight as art
import presentation
import render
import structure
from aureole import portrait
from test_persistence import _pixel_digest

SEED = 0x2BADCAFECA7DADEE
MAX = 2**63 - 1


def test_seed_round_trip_and_reference() -> None:
    germ = structure.germinate(SEED)
    genome = structure.genome_from_seed(SEED)
    raw = json.dumps(structure.serialize(germ))
    rng = random.getstate()
    buf = render.render(germ, 0.4, genome)
    assert buf.tell() == 0
    im = Image.open(buf)
    assert (im.format, im.size, im.mode) == ("PNG", (480, 600), "RGB")
    # New decoded reference made with the locked Pillow. No changes to the Nord references.
    assert hashlib.sha256(im.tobytes()).hexdigest() == (
        "ed16df18faf17c2aac138929939c943f4581b106cf09df0e1329a84bed4cf117"
    )
    restored = structure.deserialize(json.loads(raw))
    repeat = render.render(restored, 0.4, genome, voice_activity=1, wind=True)
    assert repeat.getvalue() == buf.getvalue()
    assert Image.open(repeat).tobytes() == im.tobytes()
    assert raw == json.dumps(structure.serialize(germ))
    assert rng == random.getstate()


def test_independent_of_process_hash_and_random_seed() -> None:
    code = """import random, sys
import firstlight
random.seed(int(sys.argv[1]))
sys.stdout.buffer.write(firstlight.portrait(42, 0.75).getvalue())"""
    expected = art.portrait(42, 0.75).getvalue()
    for salt in ("13", "4123"):
        assert (
            subprocess.check_output(
                [sys.executable, "-c", code, salt],
                env={**os.environ, "PYTHONHASHSEED": salt},
            )
            == expected
        )


@given(st.integers(0, MAX))
def test_the_child_inherits_eight_portrait_traits(seed: int) -> None:
    child = structure.germinate_successor(structure.germinate(seed))
    shape = art.identity(seed)
    assert shape == art.identity(seed)
    assert child.seed == structure.mutate(seed)
    traits = zip(astuple(shape)[1:], astuple(art.identity(child.seed))[1:], strict=True)
    assert sum(a != b for a, b in traits) == 1


def test_extreme_combinations_close_in_bounds() -> None:
    # Each gene at either end of its legal range, including the widest,
    # most inclined bodies. Check all the sampled contours, including tips.
    for pattern in range(512):
        shape = art.identity(sum(127 << (7 * i) for i in range(9) if pattern & (1 << i)))
        assert all(math.isfinite(x) for x in astuple(shape))
        folds = [art.membrane(shape, side) for side in (-1, 1)]
        for i in range(161):
            t = i / 160
            _, radius = shape.section(t)
            assert radius > 0 if 0 < t < 1 else radius == 0
            for fold in folds:
                assert -1 <= fold.left(t) < fold.right(t) <= 1
            for side in (-1, 1):
                x, y = shape.point(t, side)
                assert 5 < x - art.X0 < art.TILE[0] - 5
                assert 5 < y - art.Y0 < art.TILE[1] - 5
                assert math.hypot(x - art.CX, y - art.CY) < 165
        assert shape.section(0.5)[1] > 60


def test_bounded_emission_and_visibility() -> None:
    assert art.emission(-1) == art.emission(0) == 0
    assert art.emission(2) == art.emission(1) == 1
    assert all(0 < b - a < 0.003 for a, b in pairwise(art.emission(i / 1000) for i in range(1001)))
    for bad in [math.inf, -math.inf, math.nan]:
        with pytest.raises(ValueError):
            art.emission(bad)
    for invalid in [-1, MAX + 1, True]:
        with pytest.raises(ValueError):
            art.identity(invalid)
    for seed in [0, SEED, MAX]:
        values = []
        for m in (0, 0.08, 0.15, 0.40, 0.75, 1):
            im = Image.open(art.portrait(seed, m)).convert("L")
            values.append(ImageStat.Stat(im.crop((210, 192, 270, 258))).mean[0])
        assert values[0] > 75
        assert all(a < b for a, b in pairwise(values))


def test_a_long_wait_is_not_growth() -> None:
    germ = structure.germinate(1)
    genome = structure.genome_from_seed(1)
    old = structure.grow(germ, genome, 0, 10_000)
    assert old.step_count == 10_000 and old.nodes == germ.nodes
    dry, wet = [render.render(old, m, genome).getvalue() for m in (0, 1)]
    assert dry != wet
    assert dry == art.portrait(1, 0).getvalue()
    assert wet == art.portrait(1, 1).getvalue()
    assert "dry" in presentation.alt_text(old, 0)
    assert "closed jade seed" in presentation.alt_text(old, 1)
    assert old.nodes == germ.nodes and old.step_count == 10_000


def test_first_real_extension_selects_the_grown_path() -> None:
    genome = structure.genome_from_seed(1)
    waiting = structure.grow(structure.germinate(1), genome, 1, 1)
    assert structure.is_germ(waiting)
    assert render.render(waiting, 1, genome).getvalue() == art.portrait(1, 1).getvalue()
    grown = structure.grow(waiting, genome, 1, 1)
    assert len(grown.nodes) > 1 and not structure.is_germ(grown)
    before = json.dumps(structure.serialize(grown))
    assert "closed jade seed" not in presentation.alt_text(grown, 1)
    nord = (
        "e863ff03cca447028a0dbe78494b7ce135bd6c57edb375977363bf76714e7dcc",
        "3b3af75bf89a947b919a228437266a0d41ec97549ee58168b4a166417517ef48",
    )
    assert render.projection(grown) == aureole.VERSION
    for m in (0, 1):
        actual = render.render(grown, m, genome, 0.8, True)
        dye = render._parch(render._bloom_color(genome), m)
        assert actual.getvalue() == portrait.portrait(grown, m, genome, 0.8, True, dye, 0).getvalue()
        assert _pixel_digest(actual) != nord[m]
        assert _pixel_digest(render.render_legacy(grown, m, genome, 0.8, True)) == nord[m]
    assert json.dumps(structure.serialize(grown)) == before
