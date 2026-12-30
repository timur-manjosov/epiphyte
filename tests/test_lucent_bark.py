"""Preserve limb geometry, internal light and bare silver across sampling levels."""

import math
from itertools import pairwise

import pytest
from PIL import ImageChops, ImageStat

import structure as s
from aureole import scene
from jadeweave import anatomy, composition, light, material, wood


def test_each_unresolved_group_keeps_its_width_weighted_tone():
    knots = (*wood._BARK, (1.0, 0))
    merged = []
    for lo, hi in pairwise([0, 1, 4, 7, 10, 14, 16, 17]):
        volume = sum(knots[i][1] * (knots[i + 1][0] - knots[i][0]) for i in range(lo, hi))
        merged.append((knots[lo][0], round(volume / (knots[hi][0] - knots[lo][0]))))
    assert tuple(merged) == wood.BOUGH


class Strip:
    def organ(self, role, patch, at, source):
        assert role == "wood"
        self.material = patch
        self.at = at
        self.source = source


def _draw(width, dead, adaptive):
    cross = [
        anatomy.Section(37 + 5.2 * math.sin(i * 0.13), 72 - i, 1, 0, width * (1 - 0.007 * i))
        for i in range(60)
    ]
    ink = composition.pigments(light.Field((1.0,), 1.0, 0.64, False, 0))
    strip = Strip()
    options = dict(medium=wood.BOUGH) if adaptive else {}
    dye = wood._SILVER if dead else wood.pigments(0.7, False)
    wood._paint(strip, cross, 0.93, 2.67, dye, ink, False, 0, dead=dead, **options)
    return strip


@pytest.mark.parametrize("dead", [False, True])
def test_adjacent_radii_keep_the_full_silhouette_and_the_same_unassociated_light(dead):
    large = 1 / (0.06 * material.SAMPLE)
    for width in [3.2, math.nextafter(3.2, 4), 4.1, 6.7, math.nextafter(large, 0), large, 13]:
        before = _draw(width, dead, False)
        after = _draw(width, dead, True)
        assert before.at == after.at and before.material.size == after.material.size
        assert before.source == after.source
        assert (after.source is None) == dead
        if width <= 3.2 or width >= large:
            assert before.material == after.material
        else:
            assert before.material != after.material
            mask, current = (v.material.getchannel("A") for v in (before, after))
            assert mask.getbbox() == current.getbbox()
            assert ImageStat.Stat(ImageChops.difference(mask, current)).mean[0] < 2


def test_the_new_projection_selects_by_projected_radius_even_on_a_dense_crown(monkeypatch):
    seed = 2**63 - 1
    g = s.genome_from_seed(seed)
    p = s.grow(s.germinate(seed), g, 1.0, 45, 0.8, 0.5, 0.5, 0.5)
    widths = []
    paint = wood._paint

    def trace(image, cross, *args, **kwargs):
        if kwargs.get("medium") is not None:
            widths.append((max(q.radius for q in cross), kwargs["medium"]))
        paint(image, cross, *args, **kwargs)

    monkeypatch.setattr(wood, "_paint", trace)
    scene.expose(composition.Plate((960, 1200)), p, 1.0, g, 0, False, (238, 191, 170))
    assert len(widths) == 28 and all(k == wood.BOUGH for _, k in widths)
    assert sum(3.2 < w < 1 / (0.06 * material.SAMPLE) for w, _ in widths) == 19
