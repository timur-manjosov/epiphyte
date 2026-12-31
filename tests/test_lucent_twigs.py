"""Optical sampling preserves real forks, scar changes and the guest's seat."""

import math
from dataclasses import replace
from itertools import pairwise
from unittest.mock import patch

from PIL import Image

import structure as s
from jadeweave import anatomy, composition, light, wood


def _trunk(n, *, scar=None, seat=None):
    nodes = tuple(
        s.Node(
            i,
            i - 1 if i else None,
            float(i),
            0.0,
            0.0,
            i,
            0,
            s.NodeState.DEAD if scar and i >= scar else s.NodeState.WOODY,
        )
        for i in range(n)
    )
    plant = s.Structure(nodes, n, 7)
    if seat:
        plant = replace(plant, epiphyte=s.Epiphyte(seat, s.germinate(s._epiphyte_seed(7))))
    s.validate(plant)
    layer = anatomy.project(anatomy.analyse(plant, s.genome_from_seed(7)), 1.0, False)[0]
    layer.x[:] = [40 + 0.5 * i for i in range(n)]
    layer.y[:] = [64.0] * n
    return layer


def test_sampling_is_local_bounded_and_does_not_change_the_arm():
    layer = _trunk(22, scar=14, seat=6)
    arms = anatomy.branches(layer)
    live, dead = (wood._samples(arm) for arm in arms)
    assert live.ids == (0, 1, 3, 5, 6, 7, 9, 11, 12, 13)
    assert dead.ids == (13, 14, 15, 16, 18, 20, 21)
    assert (live.dead, dead.dead) == (False, True)
    assert arms[0].ids == tuple(range(14))
    for arm, view in zip(arms, (live, dead), strict=True):
        assert replace(view, ids=arm.ids) == arm
        assert all(b - a <= 2 for a, b in pairwise(view.ids))
    # No phase shift down the twig when the very first candidate moves.
    layer.y[2] += 0.032
    assert wood._samples(arms[0]).ids == (0, 1, 2, *live.ids[2:])


def test_sampling_never_crosses_a_cusp_a_fork_or_a_cubic():
    layer = _trunk(7)
    (arm,) = anatomy.branches(layer)
    assert wood._samples(arm).ids == (0, 1, 3, 5, 6)
    y = 64 + 1 / 32
    layer.y[2] = y
    assert 2 in wood._samples(arm).ids
    layer.y[2] = math.nextafter(y, 64.0)
    assert 2 not in wood._samples(arm).ids
    layer.y[2] = 64.0
    original = layer.body
    protected = bytearray(original.protected)
    protected[3] = 1
    layer.body = replace(original, protected=bytes(protected))
    assert wood._samples(arm) is arm
    layer.body = original
    layer.x[2] = layer.x[3] + 0.1
    assert 2 in wood._samples(arm).ids
    layer.x[3] = layer.x[1]
    assert 2 in wood._samples(arm).ids
    layer.x[1:4] = [41.0, 41.75, 42.5]
    assert 2 in wood._samples(arm).ids


def test_only_the_current_painter_resamples_and_a_scar_never_glows():
    layer = _trunk(58, scar=32, seat=12)
    ink = composition.pigments(light.field(layer.body, 0.74))
    dye = wood.pigments(0.74, False)
    active, scar = anatomy.branches(layer)
    image = composition.Canvas(Image.new("RGB", (160, 160)))
    with patch.object(wood, "sections", wraps=wood.sections) as resolve:
        wood.paint_arm(image, active, dye, 0.0, ink)
        assert resolve.call_args.args[0] is active
        wood.paint_arm(image, active, dye, 0.0, ink, medium=wood.BOUGH)
        assert resolve.call_args.args[0] == wood._samples(active)
        assert image.visible.getbbox()
        clean = composition.Canvas(Image.new("RGB", (160, 160)))
        wood.paint_arm(clean, scar, dye, 0.0, ink, medium=wood.BOUGH)
        assert resolve.call_args.args[0] == wood._samples(scar)
        assert clean.surface.getbbox() and not clean.visible.getbbox()
