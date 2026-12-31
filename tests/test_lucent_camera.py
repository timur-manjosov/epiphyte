"""Direct, reflected and airborne light share the same structural reserve."""

import io
import math
from dataclasses import replace
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops

import render
import structure as s
from aureole import halo, scene, water
from aureole import portrait as room
from jadeweave import SIZE, anatomy, composition, portrait, roots


def _host():
    g = s.genome_from_seed(42)
    return g, s.grow(s.germinate(42), g, 1.0, 100)


def test_lucent_uses_the_integer_lattice_and_retains_every_voice_fibre():
    g, p = _host()
    bodies = anatomy.analyse(p, g)
    wet = anatomy.project(bodies, 1, False)[0]
    frame = scene.frame(wet.envelope)
    assert frame.box == (12, 0, 468, 570)
    assert frame.water_y == scene.WATER_Y == 518
    assert frame.point((0, frame.root_limit))[1] == pytest.approx(frame.water_y - 1)
    assert all(wave.y == frame.water_y and wave.x == frame.water_x for wave in water.waves(frame, p.seed))
    assert frame.cell * water.compression(frame) == 3
    assert round(frame.water_y * water.compression(frame)) == SIZE[1] - frame.water_y
    assert water._GAINS.height == SIZE[1] - frame.water_y
    assert frame.water_y + water._BAND <= SIZE[1]
    # At full spread, simply enlarging the old exposure would immerse the tips.
    old = roots.fibres(wet, 1.0)
    assert max(frame.point(f.path[-1])[1] for f in old) > frame.water_y + 30
    for m in (1.0, 0.32, 0.0):
        layer = anatomy.project(bodies, m, True)[0]
        assert scene.frame(layer.envelope) == frame
        base = layer.at(0)
        assert not roots.fibres(layer, 0.0, frame.root_limit)
        previous = [base[1]] * 14
        for spread in (0.01, 0.35, 0.99, 1):
            fibres = roots.fibres(layer, spread, frame.root_limit)
            assert len(fibres) == 14
            for side, stem in zip(fibres[::2], fibres[1::2], strict=True):
                assert stem.path[0] == base and side.path[0] in stem.path
            for i, fibre in enumerate(fibres):
                assert all(a[1] < b[1] for a, b in pairwise(fibre.path))
                assert previous[i] < fibre.path[-1][1] <= frame.root_limit
                previous[i] = fibre.path[-1][1]
                for point in fibre.path:
                    x, y = frame.point(point)
                    assert 0 < x < SIZE[0] and 0 < y < frame.water_y - 1


def test_the_new_reserve_is_only_used_by_the_suspended_exposure():
    g, p = _host()
    dye = render.bloom_dye(g, 1.0)
    plate = composition.Plate((960, 1200))
    with patch.object(roots, "fibres", wraps=roots.fibres) as capture:
        frame = scene.expose(plate, p, 1.0, g, 1.0, False, dye)
        capture.assert_called_once()
        layer = capture.call_args.args[0]
        assert capture.call_args.args[1:] == (1, frame.root_limit)
    # Legacy neutral portraits must still have the long fan and the same controls.
    original = roots.fibres(layer, 1)
    assert original == roots.fibres(layer, 1, SIZE[1])
    limit = layer.at(0)[1]
    for bad in (limit, limit - 1, math.nan, math.inf):
        with pytest.raises(ValueError):
            roots.fibres(layer, 1, bad)
    with patch.object(roots, "fibres", wraps=roots.fibres) as capture:
        portrait.expose(composition.Plate((960, 1200)), [layer], [], 1.0, 1.0, dye)
        assert roots.fibres(*capture.call_args.args) == original
    assert frame.point((0, plate.coverage.getbbox()[3] / 2))[1] < frame.water_y
    actual = scene.focus(plate, frame)
    # Transparent padding may cross the pool even when none of the paths do.
    assert actual.box[3] > frame.water_y
    full = replace(actual, source=plate.transfer(), box=frame.box)
    assert water.reflect(actual, p.seed) == water.reflect(full, p.seed)
    assert room.paint(actual, p.seed, 2) == room.paint(full, p.seed, 2)


def test_foil_clearance_and_crop_phase_at_both_extremes_of_the_wet_fit():
    for edge in ((30, 52), (450, 500)):
        frame = scene.frame(anatomy.Envelope(420, 448, edge))
        cx, cy = frame.centre
        bound = 1.26 * frame.radius
        assert min(cx - bound, SIZE[0] - cx - bound) > 4
        assert cy - bound > 20 and cy + bound + 18 < halo._FOIL[1] < frame.water_y
        assert halo._FOIL[1] % 4 == 0
        # Probe both sides of the reflected ten-sample boundary.
        for bottom in (1079, 1080, 1081, 1088):
            plate = composition.Plate((960, 1200))
            size = (69, 92)
            patch = Image.new("RGBA", size, (99, 170, 143, 125))
            plate.deposit(patch, (330, bottom - size[1]), Image.new("RGB", size, (87, 124, 32)))
            body = scene.focus(plate, frame)
            entire = replace(body, box=frame.box, source=plate.transfer())
            reflected = water.reflect(body, 19)
            assert reflected == water.reflect(entire, 19)
            assert reflected.top == frame.water_y and reflected.light.getbbox()
            blank = Image.new("RGB", SIZE, (15, 75, 58))
            result = blank.copy()
            reflected.paint(result)
            assert ImageChops.difference(blank, result).getbbox()[1] >= frame.water_y


def test_review_reconstructs_the_complete_scatter_kernel_at_the_waterline(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_diagnostics as audit

    p = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 36, 0.8, 0.5, 0.5, 0.5)
    sample = audit.expose(p, 1.0, 1.0, False, 0)
    field = sample.subject.diffuse
    line = sample.subject.frame.water_y
    assert field.getbbox()[3] > line
    # The first reflected row sees a triangle centred half a sample above
    # water. Verify its weights independently on the full-resolution field.
    h = sample.light.height
    scale = line / h
    centre = line - 0.5 * scale
    taps = [(y, 1 - abs(y + 0.5 - centre) / scale) for y in range(field.height)]
    taps = [(y, w) for y, w in taps if w > 0]
    assert min(y for y, _ in taps) < line <= max(y for y, _ in taps)
    total = sum(w for _, w in taps)
    intervals = [(y, round(2**22 * w / total)) for y, w in taps]
    row = bytes(
        (sum(field.getpixel((x, y))[c] * w for y, w in intervals) + 2**21) >> 22
        for x in range(field.width)
        for c in range(3)
    )
    spill = Image.frombytes("RGB", (field.width, 1), row).point(lambda i: round(i * 0.4))
    bounds = (0, 0, field.width, 1)
    whole = sample.plate.transfer()
    f = sample.subject.frame
    direct = water._project(whole.lit, f.box, f).crop(bounds)
    material = water._project(whole.material, f.box, f).crop(bounds)
    assert ImageChops.subtract(ImageChops.screen(direct, spill), material) == sample.light.crop(bounds)
    # Physically clipping there renormalises the edge taps and can even
    # change the final reflected light after attenuation and displacement.
    cropped = field.crop((0, 0, field.width, line))
    wrong = water.mirror(sample.subject, p.seed).reflect(cropped)
    assert wrong.material == sample.mirror.material and wrong.light != sample.mirror.light
    with Image.open(io.BytesIO(sample.png)) as portrait:
        sample.verify(portrait, p.seed, 0)
        changed = sample.light.copy()
        changed.putpixel((0, 0), (1, 0, 0))
        with pytest.raises(ValueError, match="source"):
            replace(sample, light=changed).verify(portrait, p.seed, 0)
