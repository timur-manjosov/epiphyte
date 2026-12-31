"""Transparent tile removal must be invisible to all optical planes and their observers."""

import random

import pytest
from PIL import Image, ImageDraw

from jadeweave import composition
from vesper.motion import Plate as MotionPlate


def _reference(surface, visible, coverage, patch, at, source):
    x, y = at
    box = x, y, x + patch.width, y + patch.height
    surface.paste(patch, at, patch)
    if source is not None:
        visible.paste(source, at, patch)
    else:
        visible.paste((0, 0, 0), box, patch)
    coverage.paste(255, box, patch)


@pytest.mark.parametrize("at", [(0, 0), (12, -32), (-34, 7), (80, 320), (-512, -480)])
@pytest.mark.parametrize("role", ["wood", "flower"])
def test_ragged_edges_straddling_bands_still_apply_exactly_once(at, role):
    rng = random.Random(42)
    plate = MotionPlate("flowering")
    surface, visible, coverage = plate.surface.copy(), plate.visible.copy(), plate.coverage.copy()
    signal = Image.new("L", plate.signal.size)
    for i, size in enumerate(((120, 149), (120, 150), (63, 512), (480, 321), (273, 227), (380, 574))):
        w, h = size
        patch = Image.new("RGBA", size, (171, 82, 137, 0))
        alpha = Image.new("L", size)
        pen = ImageDraw.Draw(alpha)
        pen.line((3, 0, w - 4, h - 1), 171, width=5)
        for y in range(63, h, 64):
            pen.line((2, y, 4, y + 1), 255)
            pen.point((w - 4, y + 1), 1)
        if i == 2:
            alpha = Image.frombytes("L", size, rng.randbytes(w * h))
        elif i == 3:
            alpha = Image.new("L", size)
        elif i == 4:
            alpha = Image.new("L", size)
            ImageDraw.Draw(alpha).ellipse((40, 80, 142, 131), 87)
        patch.putalpha(alpha)
        source = None if i % 3 == 2 else Image.frombytes("RGB", size, rng.randbytes(w * h * 3))
        _reference(surface, visible, coverage, patch, at, source)
        if source and role == "flower":
            signal.paste(source.getchannel("R"), at, patch)
        else:
            signal.paste(0, (*at, at[0] + w, at[1] + h), patch)
        plate.organ(role, patch, at, source)
        assert surface == plate.surface and visible == plate.visible and coverage == plate.coverage
        assert signal == plate.signal


def test_a_long_diagonal_deposits_one_organ_but_no_longer_blends_the_entire_rectangle(monkeypatch):
    plate = composition.Plate((960, 1200))
    sizes = []
    observed = []
    paste = Image.Image.paste
    deposit = composition.Canvas.deposit

    def track(self, im, box=None, mask=None):
        if self is plate.surface:
            sizes.append(im.width * im.height)
        paste(self, im, box, mask)

    def visit(self, patch, at, source):
        observed.append((patch, at, source))
        deposit(self, patch, at, source)

    monkeypatch.setattr(Image.Image, "paste", track)
    monkeypatch.setattr(composition.Canvas, "deposit", visit)
    patch = Image.new("RGBA", (600, 901), (255, 60, 200, 0))
    ImageDraw.Draw(patch).line((0, 0, 599, 900), (42, 52, 83, 169), 7)
    glow = Image.new("RGB", patch.size, (255, 146, 117))
    plate.organ("wood", patch, (6, 8), glow)
    assert observed == [(patch, (6, 8), glow)]
    assert 0 < sum(sizes) < patch.width * patch.height // 5
    assert min(plate.coverage.getpixel((6, 8)), plate.coverage.getpixel((605, 908))) == 169
