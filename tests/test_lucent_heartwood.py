"""Follow the wood from accepted calendar rows to the delivered square."""

import math
import random
from dataclasses import astuple, replace
from itertools import pairwise

import pytest
from PIL import Image, ImageStat

import flow
import render
import structure as s

SEED = 0x5A5A_1234_ABCD_0F0F


def _years():
    n = s.RING_MIN_TICKS
    return s.rings(
        (
            s.YearRecord(2023, n, 0.9 * n, 1),
            s.YearRecord(2022, n - 1, 0.3 * n, 1),
            s.YearRecord(2024, n, 1.0 * n, 1),
            s.YearRecord(2020, n, 0.1 * n, 0),
        ),
        2024,
    )


def test_annual_receipt_changes_with_the_projection_but_never_with_weather():
    record = _years()
    assert [r.year for r in record] == [2020, 2023]
    p = s.germinate(SEED)
    assert render.projection(p, record) == "rings/2"
    frozen = [astuple(r) for r in record]
    key = flow.digest((flow.VERSION, "rings/2", flow.RINGS_RUNTIME, SEED, frozen))
    assert key != flow.digest((flow.VERSION, "rings/1", SEED, frozen))
    assert flow.fingerprint(p, 0.1, 0.2, record, False, 0) == key
    assert flow.fingerprint(p, 1, 1, record, True, 3) == key
    for changed in (
        replace(record[0], year=2019),
        replace(record[0], scarred=True),
        replace(record[0], vitality=math.nextafter(record[0].vitality, 0)),
    ):
        assert flow.fingerprint(p, 1, 1, (changed, *record[1:]), True, 3) != key
    historic = render.render_rings_legacy(record, SEED).getvalue()
    rng = random.getstate()
    png = render.render_rings(record, SEED)
    assert png.tell() == 0 and png.getvalue() != historic
    assert png.getvalue() == flow.paint(p, 1, 1, record, True, 3)
    assert random.getstate() == rng
    with Image.open(png) as image:
        assert image.mode == "RGB" and image.size == (480, 480) and image.n_frames == 1
        assert image.format == "PNG" and len(png.getvalue()) < flow.MAX_ENTRY
    with pytest.raises(ValueError, match="recorded year"):
        render.render_rings((), SEED)


def test_one_positive_closed_shape_is_ordered_even_on_the_interpolating_mesh():
    from aureole import heartwood as h

    amplitude = sum(a for a, _ in h.WAVES)
    lower, upper = 1 - amplitude, 1 + amplitude
    slope = sum(a * n for a, n in h.WAVES) / lower
    assert all(a > 0 and type(n) is int and n > 0 for a, n in h.WAVES)
    assert lower > 0 and h.EDGE * upper < h.SIDE / 2
    assert upper < math.sqrt(2) * lower
    assert slope < lower / (lower + math.sqrt(2) * upper) < 0.5
    positive = h.AXIS
    assert positive[0] == 0 and positive[-1] == h.SIDE
    assert all(0 < a < b <= 2 * a for a, b in pairwise(positive[1:]))
    for seed in (0, 42, SEED, 2**63 - 1):
        phases = h.phases(seed)
        radii = [h.scale(math.tau * i / 2048, phases) for i in range(2049)]
        assert math.isclose(radii[0], radii[-1], abs_tol=1e-14)
        assert lower <= min(radii) < max(radii) <= upper


def test_the_radial_integral_counts_every_subpixel_year():
    from aureole import heartwood as h

    marks = tuple(s.Ring(i, i % 23 / 22, i % 13 == 3) for i in range(1, 9999))
    widths = s.ring_layout(marks)
    stops = iter(h.stops(marks))
    knots = list(stops)
    # Every boundary appears as a real point on the radial profile, even
    # when over a dozen individual bands need to share a single sample.
    radii = {r for r, _ in knots}
    assert {h.EYE + (h.WOOD - h.EYE) * end for _, end in widths} <= radii
    assert all(a[0] <= b[0] for a, b in pairwise(knots))
    assert knots[0][0] == 0 and knots[-1][0] == h.EDGE
    data = h.integrate(iter(knots))
    assert len(data) == 3 * h.EDGE * h.DENSITY
    for channel in range(3):
        area = math.fsum((b - a) * (x[channel] + y[channel]) / 2 for (a, x), (b, y) in pairwise(knots))
        samples = data[channel::3]
        assert abs(sum(samples) / len(samples) - area / h.EDGE) <= 0.5
    # A fractional stripe between all sample centres still contributes.
    black, white = (0, 0, 0), (255, 255, 255)
    sliver = 0.125 / h.DENSITY
    sample = h.integrate(iter([(0.0, white), (sliver, white), (sliver, black), (h.EDGE, black)]))
    assert sample == bytes([32] * 3) + bytes(len(sample) - 3)


@pytest.mark.parametrize("scarred", [False, True])
def test_absolute_vitality_survives_the_light_and_both_pigments(scarred):
    from aureole import heartwood as h

    palette = [h.pigment(i / 256, scarred) for i in range(257)]
    for _, g, b in palette:
        assert b - g >= 18 if scarred else g - b >= 10
    assert all(all(x >= y for x, y in zip(a, b, strict=True)) for a, b in pairwise(palette))
    readings = []
    for v in (0.04, 0.92):
        mark = s.Ring(2025, v, scarred)
        with Image.open(render.render_rings((mark,), 3)) as picture:
            wood = picture.crop((308, 221, 370, 259))
            _, green, blue = ImageStat.Stat(wood).mean
            assert blue - green > 12 if scarred else green - blue > 8
            readings.append(ImageStat.Stat(wood.convert("L")).mean[0])
    assert readings[0] - readings[1] > 45


def test_the_angular_wrap_cannot_cut_a_slot_in_any_recorded_year():
    from aureole import heartwood as h

    # Every square up through r=166 in display space lies entirely
    # within the wood for any of the published silhouettes.
    edge = 2 * h.SIDE
    for seed in (0, SEED):
        quad = h.mesh(seed)
        source = Image.new("L", (h.EDGE * h.DENSITY, h.TURNS + 2), 255)
        disc = source.transform((edge, edge), Image.Transform.MESH, quad, Image.Resampling.BILINEAR)
        for turn in (0, 90, 180, 270):
            assert disc.rotate(turn).crop((150, 470, 490, 490)).getextrema() == (255, 255)
        # Shared vertices must agree in the radial coordinate, even
        # across the periodic angular seam opposite the light.
        vertices = {}
        for (x, y, right, bottom), corners in quad:
            for p, r, t in zip(
                ((x, y), (x, bottom), (right, bottom), (right, y)), corners[::2], corners[1::2], strict=True
            ):
                assert 1 <= t <= h.TURNS + 1
                assert vertices.setdefault(p, r) == r
                if p == (h.SIDE, h.SIDE):
                    assert r == 0
                else:
                    assert r > 0


def test_recorded_order_survives_the_full_painter_on_both_sides():
    from aureole import heartwood as h

    marks = tuple(s.Ring(i, 0.52, i in {2, 5, 6}) for i in range(1, 9))
    with Image.open(render.render_rings(marks, SEED)) as image:
        for i in range(24):
            a = math.tau * i / 24
            for (lo, hi), mark in zip(s.ring_layout(marks), marks, strict=True):
                distance = (h.EYE + (h.WOOD - h.EYE) * (lo + hi) / 2) * h.scale(a, h.phases(SEED))
                x = int(h.SIDE / 2 + math.cos(a) * distance)
                y = int(h.SIDE / 2 + math.sin(a) * distance)
                _, g, b = image.getpixel((x, y))
                assert (b > g) == mark.scarred


def test_subpixel_bevels_do_not_create_large_false_bands(monkeypatch):
    from aureole import heartwood as h

    # A uniform run of 350 years fits almost two years per display pixel.
    # Isolate the material before the angle-dependent grain and inverse map.
    monkeypatch.setattr(h, "_grain", lambda seed: Image.new("L", h._SIZE, 128))
    uniform = tuple(s.Ring(i, 0.5, False) for i in range(1, 351))
    inner, outer = (h.EYE + 2) * h.DENSITY, (h.WOOD - 2) * h.DENSITY
    row = h._strip(uniform, SEED).crop((inner, 1, outer, 2)).convert("L")
    lo, hi = row.getextrema()
    assert hi - lo <= 3
    assert 108 <= ImageStat.Stat(row).mean[0] <= 115
