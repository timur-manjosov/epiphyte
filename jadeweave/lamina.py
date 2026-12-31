"""Aureole's turned membranes, shaded directly between the three projected curves.

The earlier, intrinsic two-panel sampler remains in foliage for Lumenflow.
Both projections share the exact leaf, palette, vascular potential and row
schedule. Only a fixed illumination texture and integer schedules are reusable.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from jadeweave import foliage, material
from jadeweave.anatomy import Point
from jadeweave.composition import Canvas, Ink, Origin, radiance
from jadeweave.leaves import Blade

_CURVES = (0.39, 0.49, 0.21, 0.29, 0.59, 0.67, 0.10, 0.15)
_W, _H = 80, 72
_WIDTH = 3.9


@cache
def _relief() -> Image.Image:
    # Private, immutable after construction. A soft patch near the tip
    # and a shorter crest on the opposite face. No edge or seam in this
    # texture. Both must follow the actual, twisted surface.
    columns = []
    for i in range(_W):
        u = (i / (_W - 1) - 0.5) * _WIDTH
        spot = math.exp(-(((u + 0.42) / 0.39) ** 2))
        crest = math.exp(-(((u - 0.29) / 0.34) ** 2))
        columns.append((spot, crest, u * 2.9, u * 16.5))
    values = bytearray()
    sin = math.sin
    for j in range(_H):
        t = j / (_H - 1)
        tip = 65 * math.exp(-(((t - 0.805) / 0.177) ** 2))
        fold = 52 * math.exp(-(((t - 0.56) / 0.24) ** 2))
        wave, groove = t * 10.8 - 3.5, t * 5.7
        light = 140 + 99 * t
        row = [
            round(light + tip * spot + fold * crest + 19 * sin(wave - p) + 6 * sin(groove + q))
            for spot, crest, p, q in columns
        ]
        values.extend([x if x < 255 else 255 for x in row])
    # At full coverage the darkest band is 118. Subtracting up to
    # 255 - 115 (both waves at their minima) could punch a hole in it.
    # Lift the shadows with a horizontal tangent at 115 and join the
    # unmodified curve at 180 with unit slope. The minimum becomes 148.
    knee = [round(v + max(0, 180 - v) ** 2 / 130) for v in range(256)]
    return Image.frombytes("L", (_W, _H), bytes(values)).point(knee)


@dataclass(frozen=True, slots=True)
class _Tile:
    at: Origin
    size: tuple[int, int]
    origin: Point
    axis: Point
    length: float
    shade: list[Point]
    rib: list[Point]
    sun: list[Point]

    def project(self, blade: Blade, t: float, u: float) -> Point:
        # Same basis as Blade.point, already turned and in working pixels.
        x, y = self.origin
        c, s = self.axis
        a, b = material.SAMPLE * blade.offset(t, u), self.length * t
        return x + c * a + s * b, y + s * a - c * b


def _tile(blade: Blade, pad: int = 0) -> _Tile:
    c, s = math.cos(blade.angle), math.sin(blade.angle)
    length = material.SAMPLE * blade.length
    n = max(3, round(length))
    shade, rib, sun = [], [], []
    left = top = right = bottom = 0.0
    for row in foliage._rows(n):
        t = row / n
        drift, width, kink = blade.section(t)
        x, y = length * (c * drift + s * t), length * (s * drift - c * t)
        dx, dy = length * c * width, length * s * width
        ax, ay = blade.face * dx, blade.face * dy
        shade.append((x - ax, y - ay))
        rib.append((x + kink * dx, y + kink * dy))
        sun.append((x + ax, y + ay))
        left = min(left, x - abs(dx))
        top = min(top, y - abs(dy))
        right = max(right, x + abs(dx))
        bottom = max(bottom, y + abs(dy))
    # Keep the entire finite filter support and at least one black
    # sample outside the widest stroke. The light mask is clipped by alpha.
    margin = pad + 2 + math.ceil(max(_blur(length * blade.breadth), length * 0.006))
    px, py = material.SAMPLE * blade.origin[0], material.SAMPLE * blade.origin[1]
    a, b = math.floor(px + left) - margin, math.floor(py + top) - margin
    w, h = math.ceil(px + right) - a + margin + 1, math.ceil(py + bottom) - b + margin + 1
    ox, oy = px - a, py - b

    def local(points: list[Point]) -> list[Point]:
        return [(ox + x, oy + y) for x, y in points]

    return _Tile((a, b), (w, h), (ox, oy), (c, s), length, local(shade), local(rib), local(sun))


def _blur(half_width: float) -> float:
    return min(7.0, max(0.55, half_width * 0.057))


def _between(a: list[Point], b: list[Point], t: float) -> list[Point]:
    return [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(a, b, strict=True)]


def _shade(tile: _Tile, blade: Blade) -> Image.Image:
    field = Image.new("L", tile.size)
    draw = ImageDraw.Draw(field)
    a, b, d = tile.shade, tile.rib, tile.sun
    far = d[::-1]
    # Nested bands avoid gaps along shared edges of strongly curved sheets.
    draw.polygon(a + far, 226)
    draw.polygon(_between(a, b, 0.30) + far, 177)
    draw.polygon(_between(a, b, 0.76) + far, 118)
    draw.polygon(b + far, 242)
    draw.polygon(_between(b, d, 0.23) + far, 189)
    draw.polygon(_between(b, d, 0.73) + far, 240)

    # Invert the projected growth basis, shearing the light in the
    # direction of the inherited hook. The angular crease above stays put.
    n = tile.length
    width = n * blade.breadth
    x, y = tile.origin
    c, s = tile.axis
    sy = (_H - 1) / n
    sx = (_W - 1) * blade.face / (_WIDTH * width)
    slope = blade.hook * 0.57
    mid = blade.bow * 0.73 - slope * 0.5
    # Pillow samples at pixel centres in 16.16 on this nearest path.
    # Align its increments *before* translating to the local crop.
    # Thus an integer pad moves a whole number of steps. A half-step
    # is still exactly representable. Geometry and keys stay unrounded.
    unit = 1 << 15
    i = round((c - s * slope) * sx * unit) / unit
    j = round((s + c * slope) * sx * unit) / unit
    tx = round(sy * s * unit) / unit
    ty = round(-sy * c * unit) / unit
    inverse = (i, j, _W / 2 - i * x - j * y - sx * n * mid, tx, ty, 0.5 - tx * x - ty * y)
    wash = _relief().transform(tile.size, Image.Transform.AFFINE, inverse, fillcolor=180)
    # Subtractive shading preserves zero outside the sheet and cannot
    # consume the palette entries for pearl inclusions and gold.
    softened = field.filter(ImageFilter.BoxBlur(_blur(width)))
    return ImageChops.add(softened, wash, offset=-255)


def _threads(field: Image.Image, tile: _Tile, blade: Blade, power: float) -> Image.Image | None:
    draw = ImageDraw.Draw(field)
    n = tile.length
    seam = max(1, round(n * 0.009))
    rim = max(1, round(n * 0.006))
    draw.line(tile.shade, 41, seam)
    draw.line(tile.sun, 33, seam)
    draw.line(_between(tile.shade, tile.rib, 0.06), 247, rim)
    upper = _between(tile.sun, tile.rib, 0.058)
    draw.line(upper, 231, rim)
    start = round(len(upper) * (0.18 + 0.07 * blade.grain))
    draw.line(upper[start : start + len(upper) // 2], 255, max(1, round(n * 0.011)))
    draw.line(tile.rib, 181, rim)

    for i in range(round(n / 32)):
        t = 0.21 + 0.61 * ((blade.grain + i * 0.831) % 1)
        u = 0.62 * math.sin(blade.grain + i * 12.23)
        x, y = tile.project(blade, t, u)
        r = n * (0.0017 + 0.002 * math.sin(57 * t) ** 2)
        draw.ellipse((x - r, y - r, x + r, y + r), 248)
    mask = Image.new("L", tile.size) if power else None
    rays = ImageDraw.Draw(mask) if mask is not None else None
    # Add neighbouring veins in a fixed order. Grow the newest arc
    # over eight samples so an entire bright line never switches on.
    detail = max(3, round(0.37 * math.sqrt(n)))
    for i, t in enumerate(_CURVES):
        reach = min(1.0, (n - 29 * (i + 1) + 4) / 8)
        if reach <= 0:
            break
        t += 0.016 * math.sin(3 * i + blade.grain)
        span = min((0.993 - t) / 1.05, 0.27 + 0.063 * math.sin(i + blade.twist * 3))
        sign = 1 if i % 2 else -1
        vein = []
        for j in range(detail + 1):
            v = reach * j / detail
            vein.append(tile.project(blade, t + span * v, sign * 0.91 * v * v * (2.45 - 1.45 * v)))
        draw.line(vein, 184, max(1, round(n * 0.0038)))
        if rays:
            rays.line(vein, round(power * (218 - 9 * i)), rim)
        reach = min(1.0, (n - max(168 + 3 * i, 29 * (i + 1))) / 16)
        if reach > 0:
            # Start on the parent vein at v=1/2.
            fork = []
            for j in range(7):
                v = reach * j / 6
                fork.append(tile.project(blade, t + span * (0.5 + 0.55 * v), sign * (0.3924375 + 0.19 * v)))
            draw.line(fork, 218, 1)
            if rays:
                rays.line(fork, round(108 * power), 1)
    return mask


def _transmit(mask: Image.Image, tile: _Tile, power: float, ink: Ink) -> Image.Image:
    # Exactly the same projected lines as the surface. The light does
    # not inherit any of the reflected colour of the rim or inclusions.
    rays = ImageDraw.Draw(mask)
    rib = tile.rib
    width = max(1.69, tile.length * 0.018)
    rays.line(rib[: len(rib) * 3 // 5], round(110 * power), round(width * 2.85))
    rays.line(rib, round(179 * power), max(1, round(width * 0.7)))
    rays.line(rib[: len(rib) * 3 // 4], round(251 * power), round(width))
    rays.line(rib[: len(rib) * 2 // 5], round(255 * power), round(width * 1.7))
    return radiance(mask, ink.leaf)


def paint_leaf(image: Canvas, blade: Blade, fields: list[bytes], ink: Ink, node: int) -> None:
    """Deposit one full-size membrane and its own visible vessels in a single pass."""
    tile = _tile(blade)
    field = _shade(tile, blade)
    power = ink.field.leaf(node, blade.depth, blade.grain)
    mask = _threads(field, tile, blade, power)
    grade = max(0, min(5, round(blade.depth * 4 + 3.55)))
    patch = material.tint(field, fields[grade])
    source = _transmit(mask, tile, power, ink) if mask is not None else None
    image.organ(blade, patch, tile.at, source)
