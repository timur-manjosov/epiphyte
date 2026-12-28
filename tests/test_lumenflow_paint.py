"""Inspect real intermediate masks independently of ambient and reflected colour."""

import math
from dataclasses import replace
from itertools import pairwise

import pytest
from PIL import Image, ImageChops
from test_lumenflow_light import DEAD, LIVE, TIP, tree

import structure as s
from jadeweave import (
    SIZE,
    anatomy,
    composition,
    foliage,
    leaves,
    light,
    material,
    organs,
    portrait,
    roots,
    wood,
)


def frame(p, water, spread=0, wind=False):
    """Expose the actual marks onto an inspectable, short-lived canvas."""
    bodies = anatomy.analyse(p, s.genome_from_seed(p.seed))
    layers = anatomy.project(bodies, water, wind)
    image = composition.Canvas(material.backdrop())
    portrait.expose(image, layers, portrait.arrange(layers, water), water, spread, (245, 158, 191))
    return image, layers


def test_transmission_and_occlusion_precede_both_scatter_scales():
    rear = Image.new("RGBA", (90, 90), (42, 48, 84, 255))
    source = Image.new("RGB", rear.size, (255, 0, 0))
    silver = Image.new("RGBA", rear.size, (214, 230, 240, 255))
    leaf = Image.new("RGBA", rear.size, (82, 205, 131, 171))
    image = composition.Canvas(material.backdrop())
    image.deposit(rear, (100, 100), source)
    image.deposit(leaf, (130, 100), Image.new("RGB", rear.size, (0, 255, 0)))
    image.deposit(silver, (160, 100))
    assert image.visible.getpixel((115, 145)) == (255, 0, 0)
    assert image.visible.getpixel((145, 145)) == (84, 171, 0)
    assert image.visible.getpixel((175, 145)) == (0, 0, 0)
    assert image.surface.getpixel((175, 145)) == (214, 230, 240)
    # A fully occulted vein cannot leak into the final image even indirectly.
    image.deposit(silver, (100, 100))
    assert not image.visible.getbbox()
    assert not composition.scatter(image.visible).getbbox()
    assert image.finish() == image.surface.resize(SIZE, Image.Resampling.LANCZOS)


def test_luminous_daylight_pigments_cannot_emit_from_dry_or_dead_organs():
    g = s.genome_from_seed(42)
    green = s.grow(s.germinate(42), g, 0.7, 100)
    dying = s.grow(green, g, 0, 6)
    dead = s.grow(green, g, 0, 250)
    assert not dying.active_tips and not s.is_dead(dying) and s.is_dead(dead)
    for p, m in ((green, 0), (dying, 0), (dead, 1)):
        image, layers = frame(p, m, 1, True)
        assert not image.visible.getbbox()
        assert ImageChops.difference(material.backdrop(), image.surface).getbbox()
        canopy, _ = frame(p, m, 0, True)
        assert ImageChops.difference(canopy.surface, image.surface).getbbox()
        assert roots.fibres(layers[0], 1)
    tipless, layers = frame(dying, 1)
    assert tipless.visible.getbbox()
    assert not any(isinstance(m.shape, leaves.Blade) for m in portrait.arrange(layers, 1))


def test_a_dead_segment_stays_dark_across_both_transition_directions():
    p = tree([None, 0, 1, 2, 3, 4], [LIVE, LIVE, DEAD, LIVE, LIVE, DEAD])
    image, (layer,) = frame(p, 1)
    arms = anatomy.branches(layer)
    assert [arm.dead for arm in arms] == [False, True, False, True]
    for arm in arms:
        cross = anatomy.sections(arm)
        assert all(q.owner in arm.ids[1:] for q in cross)
        assert all((p.nodes[q.owner].state is DEAD) == arm.dead for q in cross)
    # Inspect the actual scene across the four runs. Exclude neither scar
    # from the material nor the living island from the optical field.
    for i in range(1, 6):
        x, y = layer.at(i)
        mid = round((y + layer.y[i - 1]) * material.SAMPLE / 2)
        box = (round(x * 2) - 18, mid - 6, round(x * 2) + 18, mid + 6)
        assert bool(image.visible.crop(box).getbbox()) == (p.nodes[i].state is LIVE)
        assert ImageChops.difference(image.surface.crop(box), material.backdrop().crop(box)).getbbox()


def test_a_folded_run_maps_support_by_retained_distal_owner():
    p = tree([None, 0, 1, 2, 3, 4, 5, 3, 5], [LIVE] * 6 + [TIP, TIP, DEAD])
    p = replace(p, nodes=tuple(replace(n, y=1) if n.id == 2 else n for n in p.nodes))
    s.validate(p)
    (b,) = anatomy.analyse(p, s.genome_from_seed(p.seed))
    (layer,) = anatomy.project([b], 0.9, False)
    levels = light.support(p)
    run = anatomy.branches(layer)[0]
    assert 2 not in run.ids and 3 in run.ids
    assert b.ends[3] == 3 and b.ends[5] == 2  # retain the dead terminal in the radius
    sections = anatomy.sections(run)
    assert levels[2] == levels[3] > levels[4] == levels[5]
    assert {q.owner for q in sections} == set(run.ids[1:])
    for q in sections:
        assert levels[q.owner] == (levels[3] if q.y >= layer.y[3] else levels[4])


def test_real_silver_run_occludes_a_coincident_vessel_in_painter_order():
    # Two distinct runs at the same depth and coordinates. Birth order
    # puts the mineral surface in front. Keep only the two actual limbs.
    p = tree([None, 0, 1, 0, 3], [LIVE, LIVE, TIP, DEAD, DEAD])
    p = replace(p, nodes=tuple(replace(n, y=n.id - 2) if n.id > 2 else n for n in p.nodes))
    s.validate(p)
    layers = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), 1, False)
    layer = layers[0]
    arms = [m.shape for m in portrait.arrange(layers, 1) if isinstance(m.shape, anatomy.Arm)]
    assert [a.dead for a in arms] == [False, True]
    canvas = composition.Canvas(material.backdrop())
    ink = composition.pigments(light.field(layer.body, 1))
    dye = wood.pigments(1, False)
    x, y = (round(v * material.SAMPLE) for v in layer.at(1))
    box = (x - 11, y - 15, x + 11, y + 15)
    wood.paint_arm(canvas, arms[0], dye, 0, ink)
    assert canvas.visible.crop(box).getbbox()
    wood.paint_arm(canvas, arms[1], dye, 0, ink)
    assert not canvas.visible.crop(box).getbbox()
    r, g, b = canvas.surface.getpixel((x, y))
    assert 0 < r < g < b


def test_each_scattering_shoulder_is_bounded_and_preserves_darkness():
    for curve, limit in ((composition._NEAR, 108), (composition._FAR, 68)):
        assert curve[0] == 0 and curve[1] > 0
        assert curve[:256] == curve[256:512] == curve[512:]
        assert all(0 <= a <= b <= limit for a, b in pairwise(curve[:256]))
    full = Image.new("RGB", material.backdrop().size, (255, 255, 255))
    assert all(0 < high < 160 for _, high in composition.scatter(full).getextrema())


def test_a_dead_host_adds_no_light_under_an_independent_guest():
    dead = tree([None, 0], [DEAD, DEAD])
    guest = tree([None, 0], [LIVE, TIP], s._epiphyte_seed(dead.seed))
    p = replace(dead, epiphyte=s.Epiphyte(1, guest))
    s.validate(p)
    outer, layers = frame(p, 0.92, 1)
    assert layers[0].at(1) == layers[1].at(0)
    assert not roots.fibres(layers[1], 1)
    assert outer.visible.getbbox()
    again, _ = frame(s.deserialize(s.serialize(p)), 0.92, 1)
    assert again.visible == outer.visible
    assert again.finish() == outer.finish()
    # The upper organism may light the rim, but the basal host has no source.
    assert outer.visible.getbbox()[3] < round(layers[0].y[0] * material.SAMPLE)


def test_real_guest_and_host_recover_the_same_lighting_and_order_on_reload():
    seed = 0x5A5A1234ABCD0F0F
    p = s.grow(s.germinate(seed), s.genome_from_seed(seed), 0.7, 2688, 0.8, 0.5, 0.5)
    assert p.epiphyte
    saved = s.serialize(p)

    def observe(plant):
        image, layers = frame(plant, 0.79, 1, True)
        keys = [m.key() for m in portrait.arrange(layers, 0.79)]
        fields = [light.field(layer.body, 0.79) for layer in layers]
        paths = [roots.fibres(layer, 1) for layer in layers]
        assert keys == sorted(keys) and len(paths[0]) == 14 and not paths[1]
        assert image.visible.getbbox() and fields[0].root() > 0 and not fields[1].root()
        return keys, fields, paths, image.visible, image.surface

    assert observe(p) == observe(s.deserialize(saved))
    assert s.serialize(p) == saved


def test_reflected_leaf_rims_stay_dark_and_inner_light_tracks_the_fold():
    p = tree([None, 0], [LIVE, TIP], 0x5A5A1234ABCD0F0F)
    (layer,) = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), 1, False)
    f = light.field(layer.body, 1)
    fields = foliage.membranes(layer.body.genome.bloom_hue, 1, False)
    ink = composition.pigments(f)
    for k in (0, 1, 4, 9):
        blade = leaves.blade(layer, 1, k, 1, 0)
        canvas = composition.Canvas(material.backdrop())
        foliage.paint_leaf(canvas, blade, fields, ink, 1)
        for t in (0.18, 0.35, 0.55, 0.82):
            x, y = (round(v * material.SAMPLE) for v in blade.point(t, 0))
            assert canvas.visible.crop((x - 3, y - 3, x + 4, y + 4)).getbbox()
        x, y = (round(v * material.SAMPLE) for v in blade.point(0.5, blade.face * 0.94))
        assert not canvas.visible.crop((x - 1, y - 1, x + 2, y + 2)).getbbox()
        assert canvas.surface.getpixel((x, y)) != material.backdrop().getpixel((x, y))


def test_the_seed_head_casts_no_nectar_glow_and_petal_colour_survives():
    p = tree([None, 0], [LIVE, TIP])
    p = replace(p, stats=replace(p.stats, bloom_intensity=1))
    (layer,) = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), 1, False)
    ambient = material.backdrop()
    seeds = composition.Canvas(ambient.copy())
    organs.head(seeds, layer, 1)
    assert not seeds.visible.getbbox()
    assert ImageChops.difference(ambient, seeds.surface).getbbox()
    a, b = (composition.Canvas(ambient.copy()) for _ in range(2))
    organs.blossom(a, layer, 1, (195, 109, 245), 1)
    organs.blossom(b, layer, 1, (235, 171, 117), 1)
    assert a.visible == b.visible
    red, green, blue = (hi for _, hi in a.visible.getextrema())
    assert 255 >= red > green > blue > 0
    assert a.finish() != b.finish()


@pytest.mark.parametrize("seed", [0, 42, 2**63 - 1])
def test_root_paths_scale_in_place_instead_of_redrawing_a_new_fan(seed):
    p = tree([None, 0], [LIVE, TIP], seed)
    bodies = anatomy.analyse(p, s.genome_from_seed(seed))
    (layer,) = anatomy.project(bodies, 1, True)
    base = layer.at(0)
    assert not roots.fibres(layer, s.root_spread(0.5))
    tiny = s.root_spread(math.nextafter(0.5, 1))
    assert tiny > 0 and not roots.fibres(layer, tiny)
    full = roots.fibres(layer, 1)
    assert full == roots.fibres(anatomy.project(bodies, 1, False)[0], 1)
    assert len(full) == 14
    for v in (0.51, 0.65, 0.75, 0.9):
        spread = s.root_spread(v)
        part = roots.fibres(layer, spread)
        for a, b in zip(part, full, strict=True):
            assert 0 < a.thickness < b.thickness and 0 < a.opacity < b.opacity <= 1
            for (x, y), (u, w) in zip(a.path, b.path, strict=True):
                assert x - base[0] == pytest.approx((u - base[0]) * spread**0.79)
                assert y - base[1] == pytest.approx((w - base[1]) * spread**0.86)


def test_all_allele_corners_bound_roots_and_their_coverage():
    for pattern in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if pattern & (1 << i))
        p = tree([None, 0], [LIVE, TIP], seed)
        (layer,) = anatomy.project(anatomy.analyse(p, s.genome_from_seed(seed)), (pattern % 4) / 3, True)
        ink = composition.pigments(light.field(layer.body, (pattern % 4) / 3))
        for table in (ink.wood, ink.leaf):
            assert len(table) == 3 * 256 and table[:3] == bytes(3)
            for i in range(3):
                assert all(a <= b for a, b in pairwise(table[i::3]))
        paths = roots.fibres(layer, 1)
        for fine, main in zip(paths[::2], paths[1::2], strict=True):
            assert main.path[0] == layer.at(0)
            assert fine.path[0] in main.path
            assert 0 < fine.thickness < main.thickness <= 10
            for f in (fine, main):
                widths = [f.width(i / 32) for i in range(33)]
                assert widths[0] == f.thickness and widths[-1] == 0
                assert all(a > b for a, b in pairwise(widths))
                assert all(12 < x < SIZE[0] - 12 and 12 < y < SIZE[1] - 12 for x, y in f.path)
                assert all(math.isfinite(x + y) for x, y in f.path)
                assert all(v[1] > u[1] for u, v in pairwise(f.path))


def test_fading_root_does_not_cut_a_hole_in_an_earlier_fibre(monkeypatch):
    p = tree([None, 0], [LIVE, TIP])
    (layer,) = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), 1, False)
    field = light.field(layer.body, 1)
    x, y = layer.at(0)
    # The front fibre crosses the rear one in its last, transparent span.
    back = roots.Fibre(tuple((x, y + 20 * i) for i in range(6)), 6, 1)
    front = roots.Fibre(((x, y), (x + 12, y + 14), (x, y + 26), (x, y + 36)), 4, 0.6)

    def paint(paths):
        monkeypatch.setattr(roots, "fibres", lambda *_: paths)
        image = composition.Canvas(material.backdrop())
        roots.paint(image, layer, 1, field)
        at = round(x * material.SAMPLE), round((y + 31) * material.SAMPLE)
        return image.visible.getpixel(at), image.surface.getpixel(at)

    assert paint([back])[0] != (0, 0, 0)
    assert paint([back, front]) == paint([back])


def test_lateral_fibres_leave_along_the_local_descent_at_all_allele_corners():
    for pattern in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if pattern & (1 << i))
        g = s.genome_from_seed(seed)
        p = s.grow(s.germinate(seed), g, 1, 45, 0.8, 0.5, 0.5, 0.5)
        (layer,) = anatomy.project(anatomy.analyse(p, g), 1, True)
        paths = roots.fibres(layer, 1)
        for side, main in zip(paths[::2], paths[1::2], strict=True):
            i = main.path.index(side.path[0])
            x, y = main.path[i - 1]
            u, v = main.path[i + 1]
            a, b = side.path[0]
            c, d = side.path[1]
            # The continuous tangent is exact. The renderer samples at 1/16.
            assert abs(math.atan2(u - x, v - y) - math.atan2(c - a, d - b)) < math.radians(20)
