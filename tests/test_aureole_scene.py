"""Source-over, headroom and the stable camera on real optical plates."""

import math
from dataclasses import replace

from PIL import Image, ImageChops, ImageFilter, ImageStat

import render
import structure as s
from aureole import scene, water
from jadeweave import SIZE, anatomy, composition, light, material, portrait, roots

SEED = 0x5A5A1234ABCD0F0F


def test_separated_material_occlusion_and_uncovered_background():
    plate = composition.Plate((5, 1))
    # Front alpha in each column. The third and fourth sit over an emitting leaf.
    jade = Image.new("RGBA", (2, 1), (64, 224, 96, 128))
    glow = Image.new("RGB", jade.size, (250, 46, 22))
    plate.deposit(jade, (2, 0), glow)
    silver = Image.new("RGBA", (5, 1), (166, 188, 210, 0))
    silver.putalpha(Image.frombytes("L", (5, 1), bytes((0, 128, 128, 255, 1))))
    plate.deposit(silver, (0, 0))
    # Never paste a straight-alpha patch onto itself through that same alpha.
    assert plate.coverage.tobytes() == bytes((0, 128, 192, 255, 1))
    assert list(plate.surface.get_flattened_data()) == [
        (0, 0, 0),
        (83, 94, 105),
        (99, 150, 129),
        (166, 188, 210),
        (1, 1, 1),
    ]
    assert list(plate.visible.get_flattened_data()) == [
        (0, 0, 0),
        (0, 0, 0),
        (62, 11, 5),
        (0, 0, 0),
        (0, 0, 0),
    ]
    for ground in ((255, 255, 255), (15, 83, 99), (0, 0, 0)):
        background = Image.new("RGB", (5, 1), ground)
        exposed = plate.transfer().over(background)
        # Reconstruct the expected result in floats from the original sources.
        for x, opacity in enumerate((0, 128, 128, 255, 1)):
            a = (128 / 255) if x in (2, 3) else 0
            b = opacity / 255
            for i, channel in enumerate(exposed.getpixel((x, 0))):
                rear = (1 - a) * ground[i] + a * jade.getpixel((0, 0))[i]
                front = (1 - b) * rear + b * silver.getpixel((x, 0))[i]
                light = (1 - b) * a * glow.getpixel((0, 0))[i]
                assert abs(channel - (front + light * (1 - front / 255))) <= 2
        assert exposed.getpixel((0, 0)) == ground
        assert exposed.getpixel((3, 0)) == (166, 188, 210)


def test_separated_plate_reassembles_on_the_unmodified_neutral_room():
    g = s.genome_from_seed(SEED)
    living = s.grow(s.germinate(SEED), g, 0.7, 360, 0.8, 0.5, 1)
    for p, m in ((living, 0.89), (living, 0), (s.grow(living, g, 0, 550), 1)):
        layers = anatomy.project(anatomy.analyse(p, g), m, True)
        args = layers, portrait.arrange(layers, m), m, 1, render._parch(render._bloom_color(g), m)
        room = material.backdrop()
        old = composition.Canvas(room.copy())
        portrait.expose(old, *args)
        plate = composition.Plate(room.size)
        portrait.expose(plate, *args)
        assert plate.visible == old.visible
        assert bool(plate.visible.getbbox()) == (m > 0 and not s.is_dead(p))
        assert plate.coverage.getbbox()
        lit = plate.transfer().over(room)
        resized = lit.resize(SIZE, Image.Resampling.LANCZOS)
        replay = ImageChops.screen(resized, composition.scatter(plate.visible))
        delta = ImageChops.difference(old.finish(), replay)
        assert max(hi for _, hi in delta.getextrema()) <= 4
        assert max(ImageStat.Stat(delta).mean) < 0.12
        assert room == material.backdrop()


def test_envelope_uses_both_skeletons_and_survives_weather_and_death():
    g = s.genome_from_seed(SEED)
    p = s.grow(s.germinate(SEED), g, 0.7, 2688, 0.8, 0.5, 0.5)
    assert p.epiphyte
    layers = anatomy.project(anatomy.analyse(p, g), 1, False)
    envelope = layers[0].envelope
    assert envelope.base == layers[0].at(0)
    assert 0 < envelope.width <= anatomy.SPAN_X + 1e-8
    assert 0 < envelope.height <= anatomy.SPAN_Y + 1e-8
    for layer in layers:
        assert layer.envelope is envelope
        assert max(abs(x - anatomy.CENTRE[0]) for x in layer.x) <= envelope.width / 2 + 1e-8
        assert max(abs(y - anatomy.CENTRE[1]) for y in layer.y) <= envelope.height / 2 + 1e-8
    dead = replace(p, nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in p.nodes), active_tips=())
    s.validate(dead)
    for plant in (p, dead):
        for m in (0, 0.12, 0.4, math.nextafter(1, 0), 1):
            for wind in (False, True):
                assert anatomy.project(anatomy.analyse(plant, g), m, wind)[0].envelope == envelope


def test_the_framed_subject_uses_one_exposure_and_never_zooms_with_roots(monkeypatch):

    calls = []

    def spy(module, name):
        fn = getattr(module, name)

        def wrapped(*args, **kwargs):
            calls.append(name)
            return fn(*args, **kwargs)

        monkeypatch.setattr(module, name, wrapped)

    for mod, func in (
        (anatomy, "analyse"),
        (anatomy, "project"),
        (portrait, "arrange"),
        (portrait, "expose"),
        (light, "field"),
        (roots, "fibres"),
        (composition, "scatter"),
    ):
        spy(mod, func)
    g = s.genome_from_seed(SEED)
    p = s.grow(s.germinate(SEED), g, 0.7, 2688, 0.8, 0.5, 0.5)
    assert p.epiphyte
    saved = s.serialize(p)
    frames = []
    portraits = []
    for voice, wind, m in ((0, False, 0.8), (1, False, 0.8), (1, True, 0.1)):
        calls.clear()
        subject = scene.capture(p, m, g, voice, wind, render._parch(render._bloom_color(g), m))
        assert calls == ["analyse", "project", "arrange", "expose", "field", "field", "fibres", "scatter"]
        frame = subject.frame
        assert 480 <= frame.water_y <= 526
        assert 80 < frame.water_x < 400
        assert 145 <= frame.radius < 193
        assert frame.point((240, 276))[0] == 240
        assert subject.diffuse.size == SIZE
        assert subject.source.lit.size == subject.source.material.size == subject.source.extinction.size
        assert subject.source.lit != subject.source.material
        assert subject.source.extinction.getbbox()
        background = Image.new("RGB", SIZE, (15, 50, 62))
        image = subject.over(background)
        area = ImageChops.difference(Image.new("RGB", SIZE, (15, 50, 62)), image).getbbox()
        x0, y0, x1, y1 = area
        assert 5 < x0 < x1 < SIZE[0] - 5 and 5 < y0 < y1 <= frame.water_y + 6
        frames.append(frame)
        portraits.append(image)
    assert s.serialize(p) == saved
    assert len(set(frames)) == 1
    delta = ImageChops.difference(*portraits[:2])
    assert delta.getbbox()[1] > 0.35 * SIZE[1]


def test_bounded_work_crop_has_no_visible_seams_at_translucent_edges():

    frame = scene.frame(anatomy.Envelope(420, 448, (83, 500)))
    plate = composition.Plate((960, 1200))
    patch = Image.new("RGBA", (81, 87), (183, 199, 215, 83))
    source = Image.new("RGB", patch.size, (255, 13, 57))
    for x, y in ((330, 247), (840, 1070), (55, 99)):
        plate.deposit(patch, (x, y), source)
        body = scene.focus(plate, frame)
        room = Image.new("RGB", SIZE, (255, 155, 91))
        full = plate.transfer()
        entire = full.over(room.crop(frame.box))
        room.paste(entire, frame.box)
        expected = ImageChops.screen(room, body.diffuse)
        observed = body.over(Image.new("RGB", SIZE, (255, 155, 91)))
        assert expected == observed
        uncropped = replace(body, source=full, box=frame.box)
        assert water.reflect(body, 19) == water.reflect(uncropped, 19)


def test_filtered_body_has_no_ringing_outside_the_range_of_a_flat_material_edge():
    """A positive footprint keeps constant silver from acquiring a luminous rim."""
    plate = composition.Plate((400, 400))
    pigment = (172, 190, 218)
    flat = Image.new("RGBA", (147, 147), (*pigment, 255))
    plate.deposit(flat, (81, 103))
    exposed = plate.transfer()
    reduced = exposed.over(Image.new("RGB", (170, 170)))
    assert reduced.getextrema() == tuple((0, value) for value in pigment)
    identical_room = Image.new("RGB", (170, 170), pigment)
    delta = ImageChops.difference(identical_room, exposed.over(identical_room))
    assert max(hi for _, hi in delta.getextrema()) <= 2


def test_scatter_bounds_the_two_filters_without_losing_a_single_edge_sample(monkeypatch):
    seen = []
    original = Image.Image.filter

    def observe(image, kernel):
        if isinstance(kernel, ImageFilter.GaussianBlur):
            seen.append(image.width * image.height)
        return original(image, kernel)

    monkeypatch.setattr(Image.Image, "filter", observe)
    for location in ((404, 825), (0, 0), (879, 1112), (135, 0), (0, 260), (958, 100)):
        plate = Image.new("RGB", (960, 1200))
        plate.paste(Image.new("RGB", (81, 88), (18, 188, 255)), location)
        small = plate.reduce(4)
        near = small.filter(ImageFilter.GaussianBlur(1.16)).point(composition._NEAR)
        far = small.filter(ImageFilter.GaussianBlur(6.25)).point(composition._FAR)
        reference = ImageChops.screen(near, far)
        reference.paste((0, 0, 0), (0, 0, *reference.size), composition._WINDOW)
        seen.clear()
        for size in (SIZE, (408, 510), (456, 570)):
            expected = reference.resize(size, Image.Resampling.BILINEAR)
            assert composition.scatter(plate, size) == expected
        assert len(seen) == 6 and max(seen) < small.width * small.height // 10
    seen.clear()
    assert not composition.scatter(Image.new("RGB", plate.size)).getbbox()
    assert not seen
