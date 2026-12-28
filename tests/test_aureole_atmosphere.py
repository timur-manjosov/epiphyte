"""An empty sky owns no biological or server inputs."""

import io
import random
from concurrent.futures import ThreadPoolExecutor

import pytest
from PIL import Image, ImageChops, ImageStat

import render
import structure as s
from aureole import atmosphere, portrait, scene
from jadeweave import SIZE


def test_a_deep_cool_room_with_separate_working_surfaces():
    saved = random.getstate()
    a = atmosphere.room()
    assert a.mode == "RGB" and a.size == SIZE
    for x in (100, 240, 380):
        high, middle, mist, bottom = [a.getpixel((x, y)) for y in (30, 240, 400, 582)]
        assert all(r < g and r < b < 150 for r, g, b in (high, middle, mist, bottom))
        assert min(sum(middle), sum(mist)) > max(sum(high), sum(bottom))
    assert sum(a.getpixel((240, 240))) > sum(a.getpixel((20, 240)))
    # Give fine branches value contrast at the crown in every light.
    for phase in range(4):
        grey = atmosphere.room(phase).convert("L")
        assert grey.getpixel((240, 240)) + 25 < grey.getpixel((240, 405))

    def alter(i):
        image = atmosphere.room()
        assert ImageChops.difference(image, a).getbbox() is None
        image.paste((i, 7, 9), (0, 0, *SIZE))
        return image.getpixel((80, 80))

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(alter, range(8))) == [(i, 7, 9) for i in range(8)]
    assert a == atmosphere.room()
    assert saved == random.getstate()


def test_four_small_temperature_and_haze_shifts_leave_the_clouds_in_place():

    atmosphere._sky.cache_clear()
    with ThreadPoolExecutor(max_workers=2) as pool:
        renders = list(pool.map(atmosphere.room, (0, 0, 1, 1, 2, 2, 3, 3)))
    for a, b in zip(renders[::2], renders[1::2], strict=True):
        assert a == b and a is not b
    stored = [im.tobytes() for im in renders[::2]]
    assert len(set(stored)) == 4
    for a in renders[::2]:
        for b in renders[::2]:
            if a is b:
                continue
            delta = ImageChops.difference(a, b)
            assert max(high for _, high in delta.getextrema()) <= 12
            assert 0.1 < max(ImageStat.Stat(delta).mean) < 5
    for i, phase in enumerate((0, 3, 2, 1)):
        atmosphere.particles(renders[i], 1)
        assert atmosphere.room(phase).tobytes() == stored[phase]
    assert atmosphere._sky.cache_info().currsize == 4
    for invalid in (-1, 4, 0.0, True, None, "2", float("nan"), 10**100):
        with pytest.raises(ValueError):
            atmosphere.room(invalid)
    assert atmosphere._sky.cache_info().currsize == 4


def test_stable_sparse_points_have_a_fixed_local_footprint_at_all_extremes():
    state = random.getstate()
    distinct = set()
    for bits in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if bits & (1 << i))
        points = atmosphere.motes(seed)
        assert points == atmosphere.motes(seed) and len(points) == 48
        distinct.add(tuple(points))
        for x, y, kind in points:
            assert 7 <= x < 473 and 7 <= y < 475
            assert 0 <= kind < 3
    assert len(distinct) == 512
    a, b, c = [Image.new("RGB", SIZE) for _ in range(3)]
    atmosphere.particles(a, 1)
    atmosphere.particles(b, 2)
    atmosphere.particles(c, 1)
    assert a == c and a != b
    mask = a.convert("L")
    changed = mask.histogram()
    assert 20 < sum(changed[1:]) < 48 * 13**2
    assert 64 < mask.getextrema()[1] < 184
    assert state == random.getstate()


def test_only_the_background_changes_at_different_phases_of_the_same_exposure():
    g = s.genome_from_seed(1)
    p = s.grow(s.germinate(1), g, 1, 2)
    args = p, 0.85, g, 0.75, True, render._parch(render._bloom_color(g), 0.85)
    subject = scene.capture(*args)
    assert len(subject.box) == 4
    original = tuple(
        plane.tobytes()
        for plane in (subject.source.material, subject.source.lit, subject.source.extinction, subject.diffuse)
    )
    phases = [portrait.paint(subject, p.seed, phase) for phase in range(4)]
    for phase, im in enumerate(phases):
        out = portrait.portrait(*args, phase)
        assert out.tell() == 0
        data = out.getvalue()
        with Image.open(io.BytesIO(data)) as file:
            assert file.format == "PNG" and file.mode == "RGB" and file.size == im.size == SIZE
            assert file.tobytes() == im.tobytes()
    assert len({im.tobytes() for im in phases}) == 4
    assert original == tuple(
        plane.tobytes()
        for plane in (subject.source.material, subject.source.lit, subject.source.extinction, subject.diffuse)
    )
    # Fully opaque material extinguishes the room at every phase.
    x, y, u, v = subject.box
    stencil = subject.source.extinction.resize((u - x, v - y), Image.Resampling.HAMMING)
    opaque = stencil.point(lambda token: 255 if token == 255 else 0)
    assert opaque.getbbox()
    for phase in phases[1:]:
        delta = ImageChops.difference(phase, phases[0]).crop(subject.box)
        assert not ImageChops.multiply(delta, opaque).getbbox()
