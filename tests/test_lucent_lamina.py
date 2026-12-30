"""A change in sampling must never select different organs or a second light source."""

import math
from dataclasses import replace

import pytest
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import aureole
import flow
import structure as s
from aureole import scene
from jadeweave import composition, foliage, lamina, light, material
from jadeweave.leaves import Blade

LEAF = Blade((142.17, 135.37), 0.2, 85, 0.245, 0.7, 0.05, 0.31, 0.26, 1, 0.17, 0.8)


def _paint(blade=LEAF, water=1.0, alive=True, passenger=False):
    plate = composition.Plate((560, 520))
    field = light.Field((float(alive),), light.emission(water), 0.7, passenger, 0)
    dye = foliage.membranes(0.7, water, passenger)
    lamina.paint_leaf(plate, blade, dye, composition.pigments(field), 0)
    return plate


@pytest.mark.parametrize("face", [-1, 1])
@pytest.mark.parametrize("angle", [-1.96, -0.3, 0, 0.72, 1.96])
@pytest.mark.parametrize("length", [8.39, 46, 79.7, 80.2, 163.33])
def test_each_side_and_crease_use_the_exact_same_projection(face, angle, length):
    blade = replace(LEAF, face=face, angle=angle, length=length)
    tile = lamina._tile(blade)
    px = blade.length * material.SAMPLE
    n = round(px)
    for row, a, b, c in zip(foliage._rows(n), tile.shade, tile.rib, tile.sun, strict=True):
        for u, (x, y) in ((-face, a), (0, b), (face, c)):
            expected = blade.point(row / n, u)
            assert x + tile.at[0] == pytest.approx(material.SAMPLE * expected[0], abs=1e-10)
            assert y + tile.at[1] == pytest.approx(material.SAMPLE * expected[1], abs=1e-10)
            assert 0 < x < tile.size[0] - 1 and 0 < y < tile.size[1] - 1
    assert tile.length == px


def test_on_the_real_dense_control_each_of_the_160_blades_is_deposited_once(monkeypatch):
    seed = 2**63 - 1
    g = s.genome_from_seed(seed)
    p = s.grow(s.germinate(seed), g, 1.0, 45, 0.8, 0.5, 0.5, 0.5)
    assert len(p.nodes) == 218
    plate = composition.Plate((960, 1200))
    painted = []
    received = []
    original = plate.organ
    project = lamina.paint_leaf

    def track(image, blade, *args):
        painted.append(blade)
        project(image, blade, *args)

    def accept(role, patch, at, source):
        assert patch.getbbox() and source is not None
        received.append(role)
        original(role, patch, at, source)

    monkeypatch.setattr(plate, "organ", accept)
    monkeypatch.setattr(lamina, "paint_leaf", track)
    scene.expose(plate, p, 1.0, g, 0.0, False, (230, 187, 190))
    assert len(received) == 188 and len(painted) == len(set(painted)) == 160
    assert painted == [b for b in received if isinstance(b, Blade)]
    assert aureole.VERSION == "aureole/2"
    assert flow.fingerprint(p, 1.0, 0.0, (), False) != flow.digest(
        (flow.VERSION, "aureole/1", flow.GROWN_RUNTIME, flow._body(p).hex(), 1.0, 0.0, False, 0)
    )


@pytest.mark.parametrize("face", [-1, 1])
def test_no_stray_light_on_the_rim_or_from_scarred_or_dry_tips(face):
    blade = replace(LEAF, face=face)
    host = _paint(blade)
    guest = _paint(blade, passenger=True)
    for t in (0.15, 0.35, 0.55, 0.72, 0.86):
        x, y = (round(2 * v) for v in blade.point(t, 0))
        assert host.visible.crop((x - 2, y - 2, x + 3, y + 3)).getbbox()
    for u in (-0.96, 0.96):
        x, y = (round(2 * v) for v in blade.point(0.5, u))
        assert host.coverage.getpixel((x, y)) > 0
        assert not host.visible.crop((x - 1, y - 1, x + 2, y + 2)).getbbox()
    dark = _paint(blade, alive=False)
    assert dark.coverage == host.coverage == guest.coverage
    assert not dark.visible.getbbox() and not _paint(blade, 0).visible.getbbox()
    assert dark.surface == host.surface != guest.surface
    assert host.visible != guest.visible and guest.visible.getbbox()
    assert not _paint(blade, math.nextafter(0.0, 1.0)).visible.getbbox()


def test_extra_padding_and_unrelated_surface_reuse_do_not_change_any_output(monkeypatch):
    blades = [
        replace(LEAF, angle=a, bow=b, hook=h, face=face)
        for a, b, h, face in ((-1.96, 0.10, -0.5, 1), (0.4, -0.17, 0.54, -1), (0.82, 0.0, -0.19, -1))
    ]
    originals = [_paint(x) for x in blades]
    regular = lamina._tile
    monkeypatch.setattr(lamina, "_tile", lambda blade: regular(blade, pad=16))
    for b, a in reversed(list(zip(blades, originals, strict=True))):
        other = _paint(b)
        for k in ("coverage", "surface", "visible"):
            assert not ImageChops.difference(getattr(a, k), getattr(other, k)).getbbox(), k


def test_a_deep_fold_is_not_a_hole_in_the_membrane():
    # One blade from the standard young portrait with a dark proximal recess.
    blade = Blade(
        (202.10018195813944, 213.06614351047443),
        -0.1201966359266491,
        71.39704574093744,
        0.24052577136652037,
        0.7807874015748032,
        -0.004424133347972099,
        -0.36632533859345423,
        -0.3075600416285355,
        1,
        -0.13228471446181392,
        -1.504763569713103,
    )
    tile = lamina._tile(blade)
    sheet = Image.new("L", tile.size)
    ImageDraw.Draw(sheet).polygon(tile.shade + tile.sun[::-1], 255)
    support = sheet.filter(ImageFilter.BoxBlur(lamina._blur(tile.length * blade.breadth)))
    interior = support.point([0] * 255 + [255])
    assert interior.histogram()[255] > 4_000
    field = lamina._shade(tile, blade)
    lamina._threads(field, tile, blade, 0.7)
    assert not field.histogram(mask=interior)[0]
    assert field.getpixel((0, 0)) == 0
