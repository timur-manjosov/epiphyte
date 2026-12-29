"""An inherited ornament. Topology is independent of growth and colour."""

import math
import random
from dataclasses import astuple, fields
from itertools import pairwise

from hypothesis import given, settings
from hypothesis import strategies as st
from PIL import Image, ImageChops

import firstlight
import structure as s
from aureole import halo, scene
from jadeweave import SIZE, anatomy
from scripts.jadeweave_study import SEEDS, start


def shape(seed):
    return halo.signature(firstlight.identity(seed))


def test_successors_lose_only_the_mutated_allele_including_across_actual_death():
    # One example per bit field using the original mutate(), in gene order.
    names = ("lean", "fourth", "spiral", "oval", "third", "angle", "weight", "gap", "tint")
    for gene, i in enumerate((44, 1, 0, 36, 39, 35, 2, 38, 12)):
        steps = 360 if i == 12 else 104
        left = start(SEEDS[i]).advance(steps, 0.82, 0.62, 0.49, 0.95)
        after = left.advance(550, 0)
        right = after.successor().advance(steps, 0.82, 0.62, 0.49, 0.95)
        assert s.is_dead(after.plant)
        a, b = left.plant.seed, right.plant.seed
        assert s.mutate(a) == b and ((a ^ b).bit_length() - 1) // 7 == gene
        parent, child = shape(a), shape(b)
        assert tuple(field.name for field in fields(parent)) == names
        assert [
            j for j, (u, v) in enumerate(zip(astuple(parent), astuple(child), strict=True)) if u != v
        ] == [gene]
        assert shape(after.plant.seed) == parent
        assert (parent.contours() == child.contours()) == (gene in (6, 8))
        for index in range(9):
            edited = shape(a ^ (127 << (7 * index)))
            assert [
                j for j, (u, v) in enumerate(zip(astuple(parent), astuple(edited), strict=True)) if u != v
            ] == [index]


def test_each_field_keeps_all_128_levels_without_changing_the_other_eight():
    # Distinguish the continuous coordinates from their eventual quantization
    # to strokes. Two distinct angles, for instance, can wrap to the same ray.
    seed = SEEDS[27]
    original = astuple(shape(seed))
    for i, initial in enumerate(original):
        fixed = seed & ~(127 << (7 * i))
        values = []
        for allele in range(128):
            traits = astuple(shape(fixed | (allele << (7 * i))))
            assert traits[:i] + traits[i + 1 :] == original[:i] + original[i + 1 :]
            values.append(traits[i])
        assert values[0] <= initial <= values[-1]
        assert all(a < b for a, b in pairwise(values))


def check(sig):
    assert all(map(math.isfinite, astuple(sig)))
    assert 4 / 176 - 1e-10 <= sig.gap <= 10.4 / 176 + 1e-10
    assert 0 < sig.oval <= 0.023001
    assert 0 < sig.third <= 0.009001
    assert all(120 < channel < 256 for channel in sig.gold())
    rings = sig.contours()
    assert len(rings) == 4 and all(len(c) == 385 for c in rings)
    assert all(c[0] == c[-1] for c in rings)
    assert sig.contours() == rings
    for points in zip(*rings, strict=True):
        # Nesting between samples requires matching rays as well as ordered radii.
        x, y = points[0]
        for u, v in points[1:]:
            assert x * u + y * v > 0 and abs(x * v - y * u) < 1e-14
        radii = [math.hypot(*p) for p in points]
        assert 0.959 < min(radii) <= max(radii) < 1.26
        for a, b in pairwise(radii):
            assert 0.014 < b - a < 0.074
    for orbit in rings:
        for (x, y), (u, v) in pairwise(orbit):
            assert x * v - y * u > 0
            assert math.hypot(x - u, y - v) < 0.025


def test_extreme_genotypes_close_four_nested_rings_with_a_positive_clearance():
    signatures = set()
    for bits in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if bits & (1 << i))
        sig = shape(seed)
        check(sig)
        signatures.add(sig)
    assert len(signatures) == 512


@given(st.integers(0, (1 << 63) - 1))
@settings(max_examples=28, deadline=None)
def test_interior_alleles_follow_the_same_positive_angular_order(seed):
    check(shape(seed))


def test_geometry_never_touches_the_crop_and_foil_is_an_independent_decision():
    sig = shape(SEEDS[7])

    state = random.getstate()
    for seed in (SEEDS[7], 0, 2**63 - 1):
        for base in ((30, 52), (450, 500)):
            frame = scene.frame(anatomy.Envelope(420, 448, base))
            cx, cy = frame.centre
            assert cx - 1.26 * frame.radius >= 4
            assert cy - 1.26 * frame.radius >= 4
            assert cx + 1.26 * frame.radius <= SIZE[0] - 4
            assert cy + 1.26 * frame.radius <= frame.water_y - 4
            blank = Image.new("RGB", SIZE, (15, 35, 60))
            a, b, c = blank.copy(), blank.copy(), blank.copy()
            halo.paint(a, frame, shape(seed), seed)
            halo.paint(b, frame, shape(seed), seed)
            halo.paint(c, frame, shape(seed), seed ^ 123)
            assert a == b and a != c
            assert ImageChops.difference(blank, a).getbbox()
            assert a.getpixel((round(cx), round(cy))) == blank.getpixel((0, 0))
    assert sig == shape(SEEDS[7]) and state == random.getstate()


def test_the_foil_tile_has_a_clear_lower_edge_and_never_touches_the_pool():
    for seed in (0, 2**63 - 1, SEEDS[4], SEEDS[19]):
        frame = scene.frame(anatomy.Envelope(420, 448, (450, 500)))
        mask = halo.foil(frame, shape(seed), seed)
        assert mask.getbbox()[3] + 15 < mask.height < frame.water_y
        room = Image.new("RGB", SIZE)
        halo.paint(room, frame, shape(seed), seed)
        assert room.getbbox()[3] < mask.height


def test_short_highlights_follow_every_inherited_chord_including_the_four_seams(monkeypatch):
    from PIL import ImageDraw

    frame = scene.frame(anatomy.Envelope(395, 407, (142, 288)))
    trait = shape(SEEDS[7])
    strokes = []
    line = ImageDraw.ImageDraw.line

    def trace(brush, points, *args, **kwargs):
        strokes.append(points)
        return line(brush, points, *args, **kwargs)

    monkeypatch.setattr(ImageDraw.ImageDraw, "line", trace)
    assert halo.foil(frame, trait, SEEDS[7]).getbbox()
    cx, cy = (v * halo._SAMPLE for v in frame.centre)
    r = frame.radius * halo._SAMPLE
    expected = []
    for orbit in trait.contours():
        expected.extend(pairwise((cx + x * r, cy + y * r) for x, y in orbit))
    assert [segment for arc in strokes for segment in pairwise(arc)] == expected
    assert 0 < len(strokes) <= len(expected) // 2
    assert all(len(arc) <= 5 for arc in strokes)


def test_seeded_gold_uses_private_cuts_from_one_unmodified_sheet():
    from concurrent.futures import ThreadPoolExecutor

    blank = halo._GRAIN.copy()
    assert blank.mode == "L" and blank.width * blank.height < 350_000
    frame = scene.frame(anatomy.Envelope(412, 310, (300, 240)))

    def paint(seed):
        return halo.foil(frame, shape(21), seed).tobytes()

    expected = [paint(seed) for seed in range(4)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(paint, range(4))) == expected
    assert len(set(expected)) == 4 and blank == halo._GRAIN
