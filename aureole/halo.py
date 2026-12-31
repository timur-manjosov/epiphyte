"""An inherited family of four polar contours, behind the actual body."""

from __future__ import annotations

import random
from dataclasses import dataclass
from math import cos, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from aureole.scene import Frame
from firstlight import Identity
from jadeweave import SIZE
from jadeweave.anatomy import Point
from jadeweave.material import Colour, mix

# Fixed rays make corresponding chords nest as well as their endpoints.
_SAMPLES = 384
_RAYS = tuple((tau * i / _SAMPLES, cos(tau * i / _SAMPLES), sin(tau * i / _SAMPLES)) for i in range(_SAMPLES))
_SAMPLE = 3
_GAUGE = 176  # original Firstlight radius, in display pixels
# cy <= 254.136, outer radius < 223.62. Leave room for both the
# supersampled stroke and its two shoulders on the quarter grid.
_FOIL = (SIZE[0], 504)
_PAPER = _FOIL[0] + 96, _FOIL[1] + 96
_GRAIN = Image.frombytes(
    "L", _PAPER, random.Random("aureole:1:filings").randbytes(_PAPER[0] * _PAPER[1])
).point(lambda i: 190 + 0.25 * i)


@dataclass(frozen=True, slots=True)
class Signature:
    """One primary trait per original allele. Angles in radians, depths in radii."""

    lean: float
    fourth: float
    spiral: float
    oval: float
    third: float
    angle: float
    weight: float
    gap: float
    tint: float

    def gold(self) -> Colour:
        """Range from pale honey to cool champagne."""
        return mix((250, 221, 163), (246, 232, 191), self.tint)

    def contours(self) -> list[list[Point]]:
        """Closed normalized outlines, from the broad inner stroke outwards."""
        rings: list[list[Point]] = [[], [], [], []]
        # Narrow families share proportionally less modulation so the strokes
        # retain air at every azimuth. Even at minimum pitch the gap exceeds
        # (4/176) * (1 - (0.009 + 0.8/176)/0.036) > 0.014 radii.
        relief = min(1.0, self.gap / 0.036)
        for a, x, y in _RAYS:
            r = (
                1
                + self.lean * x
                + self.oval * sin(2 * a + self.angle)
                + 1.4 / _GAUGE * cos(4 * a + self.fourth)
            )
            gap = self.gap + relief * (
                self.third * sin(3 * a + self.angle) + 0.8 / _GAUGE * cos(5 * a - self.angle + self.spiral)
            )
            for ring in rings:
                ring.append((x * r, y * r))
                r += gap
        for ring in rings:
            ring.append(ring[0])
        return rings


def signature(shape: Identity) -> Signature:
    """Read the same nine projections as the closed seed, without hashing them."""
    return Signature(
        0.009 * shape.lean / 84,
        2.8 * shape.hook / 130,
        shape.spiral,
        0.011 + 0.012 * (shape.height - 228) / 55,
        0.003 + 0.006 * (shape.fullness - 0.55) / 0.256,
        shape.angle,
        1.60 + 0.46 * (shape.radius - 63) / 31.8,
        shape.gap / _GAUGE,
        shape.tint,
    )


def foil(frame: Frame, trait: Signature, seed: int) -> Image.Image:
    """Lay the four strokes on a single supersampled mask with fine patina."""
    w, h = _FOIL
    mask = Image.new("L", (w * _SAMPLE, h * _SAMPLE))
    draw = ImageDraw.Draw(mask)
    cx, cy = (v * _SAMPLE for v in frame.centre)
    radius = frame.radius * _SAMPLE
    rng = random.Random(f"aureole:1:foil:{seed}")
    flash = 0.19 * sin(rng.uniform(0, tau))
    weights = (trait.weight, 0.75, 0.57, 0.4)
    for i, ring in enumerate(trait.contours()):
        phase = -0.9 * i - 0.45 * trait.angle + flash
        ripple = rng.uniform(0, tau)
        fleck = rng.uniform(0, tau)
        points = [(cx + x * radius, cy + y * radius) for x, y in ring]
        # Sample the sheen at the midpoint of three chords. Keep every vertex.
        for j in range(0, _SAMPLES, 3):
            a = tau * (j + 1.5) / _SAMPLES
            glint = (0.5 + 0.5 * cos(3 * a + phase + 0.13 * cos(7 * a + ripple))) ** 2
            leaf = 1 + 0.08 * sin(11 * a + fleck) + 0.09 * sin(23 * a + ripple)
            strength = min(1.0, (0.50 + 0.47 * glint) * leaf * (1 if not i else 0.76))
            width = max(1, round(weights[i] * _SAMPLE * (0.78 + 0.43 * glint)))
            draw.line(points[j : j + 4], round(255 * strength), width=width)
    left = rng.randrange(_GRAIN.width - w + 1)
    top = rng.randrange(_GRAIN.height - h + 1)
    grain = _GRAIN.crop((left, top, left + w, top + h))
    satin = mask.reduce(_SAMPLE).filter(ImageFilter.BoxBlur(0.11))
    # Let the larger crown keep the highlights, especially in small views.
    return ImageChops.multiply(satin, grain).point(lambda i: i * 0.88)


def paint(room: Image.Image, frame: Frame, trait: Signature, seed: int) -> None:
    """Add two quiet shoulders of reflected room light and the foil itself."""
    mask = foil(frame, trait, seed)
    small = mask.reduce(4)
    halo = small.filter(ImageFilter.BoxBlur(2.45)).point(lambda i: i * 1.60)
    glow = ImageChops.add(small.point(lambda i: i * 0.35), halo).resize(_FOIL, Image.Resampling.BILINEAR)
    room.paste(Image.new("RGB", _FOIL, trait.gold()), (0, 0), ImageChops.screen(mask, glow))
