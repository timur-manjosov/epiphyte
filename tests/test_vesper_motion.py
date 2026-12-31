"""Vesper borrows the actual suspended exposure and leaves its sources intact."""

import math
from contextlib import ExitStack
from dataclasses import replace
from io import BytesIO
from itertools import pairwise
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops

import flow
import structure as s
from aureole import atmosphere, halo, scene, water
from jadeweave import anatomy, composition, leaves, light, portrait, roots
from vesper import motion


def _grown(steps, moisture=1.0, seed=42):
    return s.grow(s.germinate(seed), s.genome_from_seed(seed), moisture, steps)


@pytest.mark.parametrize(
    ("steps", "kind", "moisture", "seed", "phase"),
    [
        (1, "first_growth", 1.0, 42, 0),
        (45, "first_growth", 0.105, 42, 1),
        (5, "first_growth", 1.0, 43, 2),
        (336, "flowering", 1.0, 42, 3),
    ],
)
def test_one_actual_exposure_for_any_frame_order_and_an_exact_rest(steps, kind, moisture, seed, phase):
    plant = _grown(steps, moisture, seed)
    if moisture == 0.105:
        assert not leaves.count(s.genome_from_seed(seed), moisture)
    record = flow.fingerprint(plant, moisture, 0.6, (), True, phase)
    png = flow.paint(plant, moisture, 0.6, (), True, phase)
    still = Image.open(BytesIO(png)).convert("RGB")
    stages = [
        (anatomy, "analyse"),
        (anatomy, "project"),
        (portrait, "arrange"),
        (portrait, "expose"),
        (light, "support"),
        (roots, "paint"),
        (scene, "focus"),
        (atmosphere, "room"),
        (atmosphere, "particles"),
        (halo, "paint"),
        (water, "ripples"),
    ]
    with ExitStack() as stack:
        stages = [stack.enter_context(patch.object(m, f, wraps=getattr(m, f))) for m, f in stages]
        capture = stack.enter_context(patch.object(water, "mirror", wraps=water.mirror))
        planes = stack.enter_context(patch.object(water, "_project", wraps=water._project))
        mirrors = stack.enter_context(
            patch.object(water.Mirror, "reflect", autospec=True, side_effect=water.Mirror.reflect)
        )
        study = motion.prepare(plant, moisture, 0.6, True, phase, kind)
        assert study is not None
        peak = study.frame(0.38)
        assert len({study.frame(i / 16).tobytes() for i in range(17)}) >= 12
        study.frame(0).paste("red", (0, 0, 50, 50))
        assert study.frame(1).tobytes() == study.frame(0).tobytes() == still.tobytes()
        assert study.frame(0.38).tobytes() == peak.tobytes()
        for stage in stages:
            stage.assert_called_once()
        capture.assert_called_once()
        subject, key = capture.call_args.args
        assert key == plant.seed
        material, lit = planes.call_args_list
        assert material.args[0] is subject.source.material and lit.args[0] is subject.source.lit
        assert material.args[1:] == lit.args[1:] == (subject.box, subject.frame)
        assert mirrors.call_count == 4
        surface, diffuse = mirrors.call_args_list[0].args
        assert surface.frame is subject.frame and diffuse is subject.diffuse
        for call in mirrors.call_args_list[1:]:
            assert call.args[0] is surface and call.args[1] != diffuse
    assert peak.size == still.size == (480, 600)
    assert not ImageChops.subtract(still, peak).getbbox()
    delta = ImageChops.difference(still, peak)
    assert not delta.crop((0, 0, 35, scene.WATER_Y)).getbbox()
    assert not delta.crop((445, 0, 480, scene.WATER_Y)).getbbox()
    assert delta.crop((36, 0, 444, scene.WATER_Y)).getbbox()
    if moisture == 1:
        assert delta.crop((0, scene.WATER_Y, 480, 600)).getbbox()
    assert flow.fingerprint(plant, moisture, 0.6, (), True, phase) == record
    assert flow.paint(plant, moisture, 0.6, (), True, phase) == png


@pytest.mark.parametrize("overlap", [-1, 0, 1, 4])
@pytest.mark.parametrize("cell,top,line", [(17, 2, 508), (19, 0, 518)])
def test_project_once_but_keep_the_water_behind_overlapping_tissue(overlap, cell, top, line):
    """Make even the first row of the pool matter, with a translucent lower edge."""
    frame = scene.Frame(cell, top, (240, 238), 172, 240, line)
    bottom = frame.water_y + overlap
    box = (240 - 4 * cell, bottom - 4 * cell, 240 + 4 * cell, bottom)
    plate = composition.Plate((320, 160))
    plate.deposit(
        Image.new("RGBA", plate.surface.size, (74, 128, 87, 190)),
        (0, 0),
        Image.new("RGB", plate.surface.size, (70, 38, 21)),
    )
    room = Image.new("RGB", motion.SIZE, (11, 37, 42))
    body = scene.Subject(frame, box, plate.transfer(), Image.new("RGB", motion.SIZE, (11, 24, 9)))
    extras = [Image.new("RGB", motion.SIZE, rgb) for rgb in [(30, 21, 14), (3, 21, 68), (7, 42, 62)]]

    def full_view(subject):
        private = room.copy()
        water.reflect(subject, 42).paint(private)
        return subject.over(private)

    rest = full_view(body)
    wrong_order = room.copy()
    wrong_order.paste(body.source.over(wrong_order.crop(box)), box)
    water.reflect(body, 42).paint(wrong_order)
    assert (ImageChops.screen(wrong_order, body.diffuse) != rest) == (overlap > 0)
    expected = []
    for extra in extras:
        lit = replace(body, diffuse=ImageChops.screen(body.diffuse, extra))
        expected.append(ImageChops.subtract(full_view(lit), rest))

    with (
        patch.object(scene, "focus", return_value=body),
        patch.object(motion.portrait, "background", return_value=room.copy()),
        patch.object(motion, "_scatter", return_value=extras),
        patch.object(water, "_project", wraps=water._project) as project,
        patch.object(water, "_refract", wraps=water._refract) as refract,
        patch.object(water, "offsets", wraps=water.offsets) as drift,
        patch.object(
            composition.Transfer, "over", autospec=True, side_effect=composition.Transfer.over
        ) as direct,
    ):
        actual = motion.prepare(_grown(1), 1.0, 0.6, False, 0, "first_growth")
    assert actual == motion.Exposure(rest, *expected)
    assert project.call_count == 2  # One projection of material and one of direct emission.
    drift.assert_called_once_with(frame, 42)
    assert refract.call_count == 5  # Fixed material, then four real light increments.
    assert direct.call_count == (4 if overlap > 0 else 1)


def test_weights_form_a_continuous_one_way_transfer():
    values = [motion.weights(i / 1000) for i in range(1001)]
    for v, p, q in values:
        assert all(0 <= x <= 1 for x in (v, p, q))
    assert values[0] == (0, 0, 0)
    assert values[-1] == (0, 1, 1)
    assert max(a for a, _, _ in values) == 1
    for (v, p, q), (w, r, s_) in pairwise(values):
        assert abs(v - w) < 0.006 and 0 <= r - p < 0.006 and 0 <= s_ - q < 0.006


@pytest.mark.parametrize("u", [-0.00001, 1.00001, -math.inf, math.inf, math.nan, True])
def test_time_is_explicit_finite_and_inside_the_unit_interval(u):
    with pytest.raises(ValueError):
        motion.weights(u)


def test_no_extra_source_survives_an_opaque_cover_or_comes_from_a_different_organ():
    plate = motion.Plate("flowering")
    at = (57, 14)
    opaque = Image.new("RGBA", (32, 32), "white")
    source = Image.new("RGB", opaque.size, (171, 60, 8))
    plate.organ("wood", opaque, at, source)
    plate.deposit(opaque, at, source)
    assert plate.signal.getbbox() is None
    plate.organ("flower", opaque, at, source)
    assert plate.signal.getpixel(at) == 171
    plate.organ("wood", Image.new("RGBA", opaque.size, (55, 6, 6, 128)), at, None)
    assert plate.signal.getpixel(at) == 85
    plate.deposit(opaque, at, source)
    assert plate.signal.getbbox() is None
    assert plate.visible.getpixel(at) == (171, 60, 8)


def test_no_motion_from_old_growth_or_ineligible_dry_missing_or_hidden_organs():
    with patch.object(anatomy, "analyse", side_effect=AssertionError):
        for plant, w, kind in [
            (_grown(0), 1.0, "first_growth"),
            (_grown(1), 0.0, "first_growth"),
            (_grown(1), 1.0, "settlement"),
            (_grown(2), 1.0, "first_growth"),
            (_grown(336), 0.05, "flowering"),
            (_grown(336, seed=0), 1.0, "flowering"),
            (_grown(336), 0.0, "flowering"),
        ]:
            assert motion.prepare(plant, w, 0.0, False, 0, kind) is None
    place = portrait.expose

    def cover(canvas, *args):
        place(canvas, *args)
        canvas.deposit(Image.new("RGBA", canvas.surface.size, "white"), (0, 0))

    with patch.object(portrait, "expose", cover):
        assert motion.prepare(_grown(336), 1.0, 0.0, False, 1, "flowering") is None


def test_the_optical_trace_also_obeys_real_drought_death_and_scar_boundaries():
    from test_lumenflow_light import DEAD, LIVE, tree

    sequence = tree([None, 0, 1, 2, 3, 4], [LIVE, LIVE, DEAD, LIVE, LIVE, DEAD])
    g = s.genome_from_seed(sequence.seed)
    body = _grown(100)
    corpse = s.grow(body, s.genome_from_seed(body.seed), 0.0, 250)
    assert s.is_dead(corpse)
    for plant, w in ((corpse, 1.0), (body, 0.0)):
        for kind in ("first_growth", "flowering"):
            plate = motion.Plate(kind)
            scene.expose(plate, plant, w, s.genome_from_seed(plant.seed), 1.0, True, (230, 185, 158))
            assert plate.coverage.getbbox()
            assert not plate.visible.getbbox() and not plate.signal.getbbox()
            assert motion.prepare(plant, w, 1.0, True, 0, kind) is None

    # Probe the same plate on a constructed living island. This is a material
    # test only. That organism has no right to an actual public animation.
    plate = motion.Plate("first_growth")
    scene.expose(plate, sequence, 1.0, g, 0.0, False, (230, 185, 158))
    (layer,) = anatomy.project(anatomy.analyse(sequence, g), 1.0, False)
    for i, node in enumerate(sequence.nodes[1:], 1):
        x, y = layer.at(i)
        col, row = round(x * 2), round(y + layer.y[i - 1])
        # Inspect the middle half of each run. The dark safety cut on the
        # island can extend past its centre even though the distal end is lit.
        radius = round(abs(y - layer.y[i - 1]) / 2)
        area = (col - 16, row - radius, col + 16, row + radius)
        assert plate.coverage.crop(area).getbbox()
        assert bool(plate.signal.crop(area).getbbox()) == (node.state is LIVE)
        assert plate.signal.getchannel("R").crop(area) == plate.visible.getchannel("G").crop(area)
    cut = round(2 * layer.y[2])
    assert not plate.signal.crop((460, cut - 8, 500, cut + 8)).getbbox()


def test_the_blade_axis_tracks_the_vein_but_cannot_add_biological_light():
    for angle in (-1.84, 0.0, 0.96, 1.84):
        blade = leaves.Blade((240, 180), angle, 90, 0.23, 0.7, 0.035, 0.16, 0.28, 1, 0.12, 0)
        plate = motion.Plate("first_growth")
        patch = Image.new("RGBA", (420, 420), "white")
        origin = 270, 150
        plate.organ(blade, patch, origin, Image.new("RGB", patch.size, (63, 151, 88)))
        for u in (-1, 0, 1):
            values = []
            for t in (0.03, 0.22, 0.52, 0.79, 0.92):
                x, y = blade.point(t, u)
                pos = round(2 * x), round(2 * y)
                stem, base, tip = plate.signal.getpixel(pos)
                assert stem == 0 and base + tip == 151
                assert plate.visible.getpixel(pos) == (63, 151, 88)
                values.append(tip)
            assert values[0] == 0 and values[-1] == 151
            assert values == sorted(values)
