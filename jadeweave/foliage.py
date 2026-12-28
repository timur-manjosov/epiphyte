"""Light on a folded blade. The only grids here are in leaf coordinates."""

from __future__ import annotations

import math
from functools import cache
from itertools import pairwise

from PIL import Image, ImageChops, ImageDraw

from jadeweave.leaves import Blade
from jadeweave.material import SAMPLE, mix, pigment, ramp, tint

# A relief in normalized surface coordinates. Its two panels are stretched
# separately, so the creased midrib always follows the displaced centre.
HALF, ROWS = 64, 112


def _falloff(u: float, centre: float, width: float) -> float:
    return math.exp(-(((u - centre) / width) ** 2))


@cache
def _relief() -> tuple[Image.Image, Image.Image]:
    # Private, read-only after construction. Independent of body and camera.
    knots = (
        (0, 18),
        (3, 116),
        (7, 155),
        (15, 115),
        (28, 92),
        (48, 76),
        (59, 103),
        (63, 47),
        (64, 211),
        (69, 157),
        (87, 116),
        (101, 122),
        (116, 170),
        (123, 227),
        (127, 91),
    )
    profile = [a + (b - a) * (i - x) / (y - x) for (x, a), (y, b) in pairwise(knots) for i in range(x, y)]
    profile.append(float(knots[-1][1]))
    # Each highlight is separable. Evaluate its cross section once, then
    # scale it along the leaf. The same applies to the striation phases.
    columns = []
    for x, v in enumerate(profile):
        u = x / (2 * HALF - 1)
        columns.append((v, _falloff(u, 0.21, 0.20), _falloff(u, 0.64, 0.15), u * 7, u * 34, u * 138))
    values = bytearray()
    for y in range(ROWS):
        t = y / (ROWS - 1)
        glint = 69 * _falloff(t, 0.79, 0.17)
        ridge = 51 * _falloff(t, 0.54, 0.29)
        light = 92 * (t - 0.32)
        wave, coarse, fine = t * 11, t * 5, t * 13
        for v, spot, crest, a, b, c in columns:
            pearl = glint * spot + ridge * crest + 22 * math.sin(wave - a)
            satin = 7 * math.sin(b + coarse) + 2.4 * math.sin(c - fine)
            value = v + light + pearl + satin
            values.append(max(1, min(242, round(value * 0.945))))
    tile = Image.frombytes("L", (2 * HALF, ROWS), bytes(values))
    return tile.crop((0, 0, HALF, ROWS)), tile.crop((HALF, 0, 2 * HALF, ROWS))


def membranes(hue: float, water: float, passenger: bool) -> list[bytes]:
    """Six depth grades, each with a front and reverse. Local to one body."""
    if passenger:
        wet = ramp(
            (0, (7, 29, 53)),
            (53, (20, 84, 124)),
            (146, (87, 176, 213)),
            (219, (177, 241, 233)),
            (255, (226, 250, 231)),
        )
    else:
        wet = ramp(
            (0, (5, 29, 47)),
            (35, (10, 68, 77)),
            (71, (24, 113, 116)),
            (108, (40, 160, 147)),
            (148, (81 + round(49 * hue), 196, 163)),
            (191, (143 + round(53 * hue), 230, 193)),
            (231, (199, 244, 211)),
            (255, (254, 238, 173)),
        )
    dry = ramp((0, (23, 37, 51)), (106, (106, 125, 104)), (225, (199, 202, 160)), (255, (248, 227, 170)))
    dyes = [mix(d, c, 0.23 + 0.77 * water) for c, d in zip(wet, dry, strict=True)]
    # Zero is transparent. The highest levels are reserved for veins and rims.
    colours = [dyes[round(i * 255 / 242)] for i in range(243)]
    colours += [(195, 249, 213)] * 7 + [(255, 234, 162)] * 6
    alpha = [round(234 - 45 * math.sin(i / 255 * math.pi) ** 2) for i in range(256)]
    for i in range(61):
        alpha[i] = round(alpha[i] * (i / 61) ** 0.65)
    return [pigment(colours, alpha, 0.64 + grade * 0.072) for grade in range(6)]


def _tile(blade: Blade) -> Image.Image:
    # Fit the outline, seam and lighting to the same nonuniform grid.
    # Spend more strips near the two cusps. A strip is one inverse bilinear
    # patch of each half of the lamina, bounded in that half's coordinates.
    n = max(3, round(blade.length * SAMPLE))
    count = 8 + round(math.sqrt(n))
    xs: list[tuple[int, float, float, float]] = []
    for i in range(count + 1):
        row = round(n * (1 - math.cos(math.pi * i / count)) / 2)
        if xs and xs[-1][0] == row:
            continue
        drift, width, rib = blade.section(row / n)
        xs.append((row, n * (drift - width), n * (drift + width * rib), n * (drift + width)))
    half = math.ceil(max(max(-v[1], v[3]) for v in xs)) + 4
    size = 2 * half, n + 4
    panels = []
    for side in (1, 2):
        mesh = []
        for a, b in pairwise(xs):
            # Invert the horizontal span at both ends of this strip.
            # A half-pixel floor handles exactly coincident endpoints.
            x0, x1, y0, y1 = a[side], b[side], a[0], b[0]
            m0 = blade.face * HALF / max(0.5, a[side + 1] - x0)
            m1 = blade.face * HALF / max(0.5, b[side + 1] - x1)
            offset = 0 if blade.face > 0 else HALF
            left = math.floor(min(x0, x1)) - 1
            right = math.ceil(max(a[side + 1], b[side + 1])) + 1
            lo, hi = y0 * ROWS / n, y1 * ROWS / n
            quad = (
                (left - x0) * m0 + offset,
                lo,
                (left - x1) * m1 + offset,
                hi,
                (right - x1) * m1 + offset,
                hi,
                (right - x0) * m0 + offset,
                lo,
            )
            mesh.append(((half + left, 2 + y0, half + right, 2 + y1), quad))
        source = _relief()[side - 1 if blade.face > 0 else 2 - side]
        panels.append(source.transform(size, Image.Transform.MESH, mesh, Image.Resampling.BILINEAR))
    tile = ImageChops.lighter(*panels)
    draw = ImageDraw.Draw(tile)
    for side in (1, 3):
        outer = [(half + v[side], 2 + v[0]) for v in xs]
        draw.line(outer, 32, max(1, round(n * 0.009)))
        rim = 255 if side - 2 == blade.face else 248
        curve = [(half + v[side] * 0.94 + v[2] * 0.06, 2 + v[0]) for v in xs]
        draw.line(curve, rim, max(1, round(n * 0.007)))
        if n > 115:
            start = round(len(xs) * (0.18 + 0.07 * blade.grain))
            draw.line(curve[start : start + len(xs) // 2], rim, round(1 + n * 0.008))
    draw.line([(half + v[2], 2 + v[0]) for v in xs], 248, max(1, round(n * 0.008)))
    return tile


def _threads(tile: Image.Image, blade: Blade) -> None:
    draw = ImageDraw.Draw(tile)
    cx, n = tile.width / 2, tile.height - 4

    def xy(t: float, u: float) -> tuple[float, float]:
        return cx + SAMPLE * blade.offset(t, u), 2 + n * t

    for i in range(n // 20):
        t = 0.21 + 0.61 * ((blade.grain + i * 0.831) % 1)
        u = 0.62 * math.sin(blade.grain + i * 12.23)
        x, y = xy(t, u)
        r = n * (0.002 + 0.0023 * math.sin(57 * t) ** 2)
        draw.ellipse((x - r, y - r, x + r, y + r), 248)
    # Reveal secondary veins in a fixed order as they become resolvable.
    for i, t in enumerate((0.39, 0.49, 0.21, 0.29, 0.59, 0.67, 0.10, 0.15)[: n // 29]):
        t += 0.016 * math.sin(3 * i + blade.grain)
        span = 0.27 + 0.063 * math.sin(i + blade.twist * 3)
        sign = 1 if i % 2 else -1
        vein = []
        for j in range(9):
            v = j / 8
            vein.append(xy(t + span * v, sign * 0.91 * v * v * (2.45 - 1.45 * v)))
        draw.line(vein, 245, max(1, round(n * 0.0038)))
        if n >= 168:
            draw.line(
                [xy(t + span * (0.5 + 0.55 * j / 6), sign * (0.393 + 0.19 * j / 6)) for j in range(7)], 225, 1
            )


def paint_leaf(image: Image.Image, blade: Blade, fields: list[bytes]) -> None:
    """Map two panels and their veins into a tight, rotated local rectangle."""
    grade = max(0, min(5, round(blade.depth * 4 + 3.55)))
    tile = _tile(blade)
    _threads(tile, blade)
    c, s = math.cos(blade.angle), math.sin(blade.angle)
    ox, oy = blade.origin
    half = tile.width / 2
    length = tile.height - 4
    width, height = abs(c) * half + 4, abs(s) * half + 4
    left = math.floor(ox * SAMPLE - width + min(0, s * length))
    top = math.floor(oy * SAMPLE - height - max(0, c * length))
    size = (math.ceil(2 * width + abs(s) * length) + 1, math.ceil(2 * height + abs(c) * length) + 1)
    x, y = left - ox * SAMPLE, top - oy * SAMPLE
    inverse = (c, s, half + x * c + y * s, s, -c, 2 + x * s - y * c)
    turned = tile.transform(size, Image.Transform.AFFINE, inverse, Image.Resampling.BILINEAR)
    # Index zero is transparent in every leaf palette. Exclude the empty
    # margins of a rotated blade before allocating and blending four bands.
    bounds = turned.getbbox()
    if bounds is None:
        return
    left += bounds[0]
    top += bounds[1]
    turned = turned.crop(bounds)
    patch = tint(turned, fields[grade])
    image.paste(patch, (left, top), patch)
