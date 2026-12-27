"""Petals and seed heads on the host's selected living tips."""

from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image, ImageDraw

from jadeweave.anatomy import Layer, Point
from jadeweave.material import PARCHMENT, SAMPLE, Colour, mix

_OUTLINE = (41, 58, 60)
_POLLEN = (253, 236, 168)
_IVORY = (250, 250, 229)


@dataclass(frozen=True, slots=True)
class Position:
    """An inclined local frame, positive y towards the crown."""

    x: float
    y: float
    angle: float
    size: float

    def at(self, u: float, v: float) -> Point:
        """Local units to working pixels."""
        c, s = math.cos(self.angle) * self.size, math.sin(self.angle) * self.size
        return self.x + c * u + s * v, self.y + s * u - c * v


def _petal(draw: ImageDraw.ImageDraw, frame: Position, colour: Colour, width: float) -> None:
    # Each petal folds around a bowed seam. The two sides catch different
    # amounts of the same ambient light. The original dye stays exposed.
    shadow = mix(colour, _OUTLINE, 0.43)
    highlight = mix(colour, _IVORY, 0.71)
    rim = mix(colour, PARCHMENT, 0.58)
    right = []
    left = []
    fold = []
    for i in range(13):
        t = i / 12
        w = width * math.sin(math.pi * t) ** 0.78
        left.append(frame.at(-w, t))
        right.append(frame.at(w, t))
        fold.append(frame.at(w * (0.62 - t), t))
    draw.polygon(left + right[::-1], colour, shadow, width=max(1, SAMPLE))
    draw.polygon(fold + right[::-1], mix(colour, highlight, 0.55))
    draw.line(right, rim, width=SAMPLE)
    draw.line(fold, highlight, width=max(1, round(frame.size * 0.055)))


def _joint(draw: ImageDraw.ImageDraw, start: Point, end: Point, bend: float, width: float) -> None:
    x, y = start
    path = [
        (x + (end[0] - x) * t + bend * math.sin(math.pi * t), y + (end[1] - y) * t)
        for t in (i / 12 for i in range(13))
    ]
    draw.line(path, _OUTLINE, max(2, round(width + SAMPLE)))
    draw.line(path, (196, 199, 144), max(1, round(width)))


def _position(layer: Layer, node: int, fruit: bool) -> Position:
    body = layer.body
    pose = body.stream("fruit" if fruit else "blossom", node)
    lean = math.radians(math.remainder(90 - body.plant.nodes[node].angle, 360))
    angle = max(-0.49, min(0.49, lean * 0.50)) + pose.uniform(-0.14, 0.14)
    if fruit:
        angle += -1.06 if angle > 0 else 1.06
    return Position(layer.x[node] * SAMPLE, layer.y[node] * SAMPLE, angle, layer.length * SAMPLE)


def blossom(image: Image.Image, layer: Layer, node: int, dye: Colour) -> None:
    """Open five petals and a small eye with the inherited hue and size law."""
    stem = _position(layer, node, False)
    draw = ImageDraw.Draw(image)
    x, y = stem.at(0, 0.31)
    size = stem.size * 0.235 * (0.6 + 0.4 * layer.body.plant.stats.bloom_intensity)
    _joint(draw, (stem.x, stem.y), (x, y), -size * 0.11, size * 0.112)
    for angle, length in ((-0.09, 1.35), (-0.79, 1.12), (0.72, 1.17)):
        _petal(draw, Position(x, y, stem.angle + angle, size * length), dye, 0.30)
    for i in (-1, 0, 1):
        a, b = stem.at(i * 0.21 * size / stem.size, 0.31 + (0.83 - 0.13 * abs(i)) * size / stem.size)
        draw.line(((x, y), (a, b)), _POLLEN, SAMPLE)
        r = 0.085 * size
        draw.ellipse((a - r, b - r, a + r, b + r), _IVORY)
    for angle in (-1.20, 1.14):
        _petal(draw, Position(x, y, stem.angle + angle, size * 0.95), mix(dye, _IVORY, 0.15), 0.29)
    r = 0.20 * size
    draw.ellipse((x - r, y - r, x + r, y + r), _IVORY, _POLLEN)


def head(image: Image.Image, layer: Layer, node: int) -> None:
    """Three small, pale nutlets on a splayed stalk. No bloom is required."""
    draw = ImageDraw.Draw(image)
    stem = _position(layer, node, True)
    base = stem.at(0, 0.09)
    _joint(draw, (stem.x, stem.y), base, 0, stem.size * 0.021)
    for sign, length in ((-1, 0.26), (1, 0.27), (0, 0.35)):
        end = stem.at(sign * 0.087, length)
        _joint(draw, base, end, sign * stem.size * 0.021, stem.size * 0.011)
        angle = stem.angle + sign * 0.47
        seed = Position(*end, angle, stem.size * 0.15)
        outline = [
            seed.at(0.29 * math.sin(math.tau * j / 20), 0.5 + 0.5 * math.cos(math.tau * j / 20))
            for j in range(20)
        ]
        draw.polygon(outline, (226, 221, 193), _OUTLINE, width=max(1, round(SAMPLE * 0.75)))
        draw.line([seed.at(-0.07, 0.29), seed.at(0.03, 0.85)], _IVORY, SAMPLE)
