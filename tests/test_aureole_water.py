"""Examine the body's actual reflection independently of the room."""

import random
from dataclasses import replace
from itertools import pairwise

import pytest
from PIL import Image, ImageChops

import render
import structure as s
from aureole import scene, water
from jadeweave import SIZE, anatomy, composition
from scripts.jadeweave_study import standard, start


def capture(p, m, v):
    g = s.genome_from_seed(p.seed)
    return scene.capture(p, m, g, v, False, render._parch(render._bloom_color(g), m))


def test_two_patches_invert_and_compress_with_no_light_from_the_front_silver():
    frame = scene.frame(anatomy.Envelope(420, 448, (380, 390)))
    plate = composition.Plate((960, 1200))
    leaf = Image.new("RGBA", (90, 100), (53, 144, 95, 255))
    silver = Image.new("RGBA", leaf.size, (160, 181, 202, 255))
    lamp = Image.new("RGB", leaf.size, (255, 201, 88))
    top = (130, 149)
    foot = (715, 995)
    plate.deposit(leaf, top, lamp)
    plate.deposit(leaf, foot, lamp)
    plate.deposit(silver, foot)
    subject = scene.focus(plate, frame)
    mirror = water.reflect(subject, 42)
    assert mirror == water.reflect(subject, 42)
    assert mirror.top == frame.water_y
    assert mirror.light.mode == mirror.material.mode == "RGB"
    assert mirror.light.size == mirror.material.size == (SIZE[0], SIZE[1] - mirror.top)
    k = water.compression(frame)
    assert 0 < k < 0.25
    assert 0 < max(peak for _, peak in mirror.light.getextrema()) < 95

    def patch(where):
        x, y = frame.point(((where[0] + 45) / 2, (where[1] + 50) / 2))
        u = round((frame.water_y - y) * k)
        return (round(x) - 7, u - 2, round(x) + 7, u + 2)

    high, low = patch(top), patch(foot)
    assert high[1] > low[3]
    assert mirror.material.crop(high).getbbox()
    assert mirror.material.crop(low).getbbox()
    assert mirror.light.crop(high).getbbox()
    assert not mirror.light.crop(low).getbbox()
    assert mirror.light.getbbox()[2] < SIZE[0] // 2
    # The reflected material or light cannot include the non-black room.
    assert not mirror.material.crop((197, 0, 290, mirror.material.height)).getbbox()
    room = Image.new("RGB", SIZE, (15, 54, 72))
    initial = room.copy()
    mirror.paint(room)
    area = ImageChops.difference(room, initial).getbbox()
    assert area and area[1] >= frame.water_y and area[3] <= SIZE[1]
    assert subject.source.material != subject.source.lit


def test_a_silver_body_may_reflect_without_becoming_a_source_at_any_water_level():
    living = start(42).advance(100)
    tipless = living.advance(6, 0)
    dead = living.advance(250, 0)
    assert s.is_dead(dead.plant) and not tipless.plant.active_tips and not s.is_dead(tipless.plant)
    for life, m, emits in ((living, 0, False), (tipless, 0.82, True), (dead, 0, False), (dead, 1, False)):
        for v in (0, 1):
            subject = capture(life.plant, m, v)
            mirror = water.reflect(subject, life.plant.seed)
            assert mirror.material.getbbox()
            assert (subject.source.lit != subject.source.material) == emits
            assert bool(subject.diffuse.getbbox()) == emits
            assert bool(mirror.light.getbbox()) == emits
            assert max(hi for _, hi in mirror.material.getextrema()) < 96


def test_a_living_passenger_is_the_only_reflected_source_on_a_dead_host():
    p = standard(2688).plant
    p = replace(p, nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in p.nodes), active_tips=())
    s.validate(p)
    assert s.is_dead(p) and p.epiphyte and not s.is_dead(p.epiphyte.structure)
    subject = capture(p, 1, 1)
    guest = water.reflect(subject, p.seed)
    assert guest.light.getbbox()
    # With the same frame and material, suppress just the two biological planes.
    dark = replace(
        subject, source=replace(subject.source, lit=subject.source.material), diffuse=Image.new("RGB", SIZE)
    )
    shadow = water.reflect(dark, p.seed)
    assert guest.material == shadow.material and not shadow.light.getbbox()
    host = capture(replace(p, epiphyte=None), 1, 1)
    only = water.reflect(host, p.seed)
    assert not only.light.getbbox() and only.material.getbbox()
    assert not water.reflect(capture(p, 0, 1), p.seed).light.getbbox()


def test_reflected_roots_belong_to_the_same_fan_and_no_ambient_pattern():
    p = start(1).advance(2, 1).plant
    subjects = [capture(p, 0.92, v) for v in (0, 0.5, 1)]
    a, b, c = [water.reflect(subject, p.seed) for subject in subjects]
    assert a == b
    assert a.light.getbbox() and a.material.getbbox()
    assert c.light.getbbox()[1] < a.light.getbbox()[1] - 4
    assert c.material.getbbox()[1] < a.material.getbbox()[1] - 4
    assert not a.material.crop((0, 0, SIZE[0], 7)).getbbox()
    # Changing the crop to include the fan must not move any canopy reflection.
    for left, right in ((a.material, c.material), (a.light, c.light)):
        change = ImageChops.difference(left, right).getbbox()
        assert change and change[3] < 42
        assert left.crop((0, 42, SIZE[0], left.height)).getbbox()


def test_waves_are_closed_and_clipped_and_displacement_is_bounded_at_every_corner():
    state = random.getstate()
    for bits in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if bits & (1 << i))
        g = s.genome_from_seed(seed)
        p = s.grow(s.germinate(seed), g, 1, 45, 0.8, 0.5, 0.5, 0.5)
        body = anatomy.analyse(p, g)
        a, b = [
            scene.frame(anatomy.project(body, m, wind)[0].envelope) for m, wind in ((1, False), (0, True))
        ]
        assert a == b
        waves = water.waves(a, seed)
        assert waves == water.waves(b, seed)
        assert len(waves) == 8
        assert all(w.radius < other.radius for w, other in pairwise(waves))
        for wave in waves:
            assert 0.1 < wave.slope < 0.19
            assert 25 < wave.radius < 360
            lines = wave.samples()
            assert lines[0] == lines[-1]
            for j, (x, y) in enumerate(lines[:-1]):
                assert a.water_x - 370 < x < a.water_x + 370
                assert a.water_y - 65 < y < a.water_y + 65
                assert 0 <= wave.highlight(j) <= 200
        assert 0 < water.compression(a) * a.water_y <= SIZE[1] - a.water_y
        drift = water.offsets(a, seed)
        assert drift == water.offsets(b, seed)
        assert max(map(abs, drift)) <= 6
        if bits in (0, 1, 17, 50, 220, 511):
            room = Image.new("RGB", SIZE, (24, 37, 48))
            old = room.copy()
            water.ripples(room, a, seed)
            box = ImageChops.difference(old, room).getbbox()
            assert box and a.water_y - 74 <= box[1] < box[3] <= a.water_y + 74
    assert state == random.getstate()


def test_reflection_requires_the_actual_reproductive_organs_and_differentiates_both_light_planes(monkeypatch):
    from jadeweave import organs

    p = standard(504, 0.9).plant
    assert s.has_seeded(p)
    full = capture(p, 0.72, 0)
    actual = water.reflect(full, p.seed)
    no_scatter = water.reflect(replace(full, diffuse=Image.new("RGB", SIZE)), p.seed)
    no_direct = water.reflect(replace(full, source=replace(full.source, lit=full.source.material)), p.seed)
    assert actual.material == no_direct.material == no_scatter.material
    assert no_scatter.light.getbbox() and no_direct.light.getbbox()
    assert no_scatter.light != actual.light != no_direct.light
    # Remove each class of marks in turn. No separate approximation can
    # retain the same response if these local surfaces are really present.
    for name in ("blossom", "head"):
        with monkeypatch.context() as m:
            m.setattr(organs, name, lambda *_: None)
            without = water.reflect(capture(p, 0.72, 0), p.seed)
            assert without.material != actual.material
            assert without.light != actual.light


def test_a_mineral_occluder_extinguishes_both_reflected_lighting_terms():
    plate = composition.Plate((960, 1200))
    tile = Image.new("RGBA", (100, 110), (160, 182, 213, 255))
    lamp = Image.new("RGB", tile.size, (230, 217, 85))
    frame = scene.frame(anatomy.Envelope(346, 290, (115, 329)))
    plate.deposit(tile, (240, 666), lamp)
    before = water.reflect(scene.focus(plate, frame), 1003)
    plate.deposit(tile, (240, 666))
    after = water.reflect(scene.focus(plate, frame), 1003)
    assert after.material == before.material and before.material.getbbox()
    assert before.light.getbbox() and not after.light.getbbox()


@pytest.mark.parametrize("legacy", [True, False])
def test_silver_canopy_survives_foreshortening_without_a_second_focal_point(legacy):
    # Project flat white tissue over the full height. Read the actual gain,
    # including grazing facets, at the root tips, trunk and far crown.
    frame = scene.frame(anatomy.Envelope(420, 400, (240, 450)))
    if legacy:
        frame = replace(frame, top=2, cell=17, water_y=508)
    plate = composition.Plate((960, 1200))
    plate.deposit(Image.new("RGBA", (90, 1160), "white"), (440, 16))
    mirror = water.reflect(scene.focus(plate, frame), 42)
    assert not mirror.light.getbbox()
    profile = [mirror.material.getpixel((240, j)) for j in range(mirror.material.height)]
    assert all(r <= g <= b < 0.4 * 255 for r, g, b in profile)
    assert profile[-1] == (0, 0, 0)

    # Read the same fractions of both the old and current reflection bands.
    def mean(a, z):
        i, j = round(a * len(profile) / 92), round(z * len(profile) / 92)
        assert 0 < i < j < len(profile)
        return sum(b for _, _, b in profile[i:j]) / ((j - i) * 255)

    roots, trunk, crown, end = [mean(a, z) for a, z in ((4, 9), (20, 33), (59, 67), (81, 87))]
    assert 0 < end < roots < trunk
    assert 0.22 < crown < trunk


def test_static_sheen_and_room_are_unchanged_under_overlapping_paints():
    from concurrent.futures import ThreadPoolExecutor

    from aureole import atmosphere

    fixed = water._SHEEN.copy()
    attenuation = water._attenuation(SIZE[1] - scene.WATER_Y)
    assert attenuation == water._GAINS
    frame = scene.frame(anatomy.Envelope(420, 400, (63, 485)))

    def paint(seed):
        room = atmosphere.room()
        water.ripples(room, frame, seed)
        mirror = water.reflect(capture(start(seed).advance(4, 1).plant, 1, 0), seed)
        mirror.paint(room)
        return room.tobytes()

    expected = [paint(seed) for seed in range(4)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(paint, range(4))) == expected
    assert len(set(expected)) == 4 and fixed == water._SHEEN
    assert attenuation == water._GAINS


def test_displaced_rows_clip_both_edges_without_sampling_adjacent_rows():
    from PIL import ImageFilter

    stream = random.Random(36)
    for height in (82, 92, 110, 124):
        size = SIZE[0], height
        data = Image.frombytes("RGB", size, stream.randbytes(3 * size[0] * height))
        drift = [i % 13 - 6 for i in range(height)]
        gains = water._attenuation(height)
        ref = Image.new("RGB", size)
        for i, dx in enumerate(drift):
            ref.paste(data.crop((0, i, size[0], i + 1)), (dx, i))
        blurred = ref.filter(ImageFilter.BoxBlur((2.25, 0.66)))
        assert water._refract(data, drift, gains) == ImageChops.multiply(blurred, gains)


def test_row_displacement_does_not_allocate_an_image_per_scanline(monkeypatch):
    calls = []
    crop = Image.Image.crop

    def trace(raster, *args, **kwargs):
        calls.append(raster.size)
        return crop(raster, *args, **kwargs)

    monkeypatch.setattr(Image.Image, "crop", trace)
    source = Image.new("RGB", (480, 92), "white")
    assert water._refract(source, [2] * 92, water._attenuation(92)).getbbox()
    assert len(calls) < 10


def test_short_wave_highlights_keep_the_full_outline(monkeypatch):
    from PIL import ImageDraw

    strokes = []
    line = ImageDraw.ImageDraw.line

    def trace(brush, points, *args, **kwargs):
        strokes.append(points)
        return line(brush, points, *args, **kwargs)

    f = scene.frame(anatomy.Envelope(300, 410, (109, 480)))
    monkeypatch.setattr(ImageDraw.ImageDraw, "line", trace)
    water.ripples(Image.new("RGB", SIZE), f, 43)
    expected = []
    for wave in water.waves(f, 43):
        top = f.water_y - water._BAND
        scale = water._SAMPLE
        expected.extend(pairwise((x * scale, (y - top) * scale) for x, y in wave.samples()))
    assert [segment for arc in strokes for segment in pairwise(arc)] == expected
    assert len(strokes) <= len(expected) // 2
