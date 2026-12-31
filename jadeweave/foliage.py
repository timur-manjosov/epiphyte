"""Light on a folded blade. The only grids here are in leaf coordinates."""

from __future__ import annotations

import math
from functools import cache, lru_cache
from itertools import pairwise

from PIL import Image, ImageChops, ImageDraw

from jadeweave.anatomy import Point
from jadeweave.composition import Canvas, Ink, radiance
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
    sin = math.sin
    for y in range(ROWS):
        t = y / (ROWS - 1)
        glint = 69 * _falloff(t, 0.79, 0.17)
        ridge = 51 * _falloff(t, 0.54, 0.29)
        light = 92 * (t - 0.32)
        wave, coarse, fine = t * 11, t * 5, t * 13
        row = [
            round(
                (
                    v
                    + light
                    + (glint * spot + ridge * crest + 22 * sin(wave - a))
                    + (7 * sin(b + coarse) + 2.4 * sin(c - fine))
                )
                * 0.945
            )
            for v, spot, crest, a, b, c in columns
        ]
        values.extend([1 if v < 1 else 242 if v > 242 else v for v in row])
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
            (35, (8, 48, 62)),
            (71, (8, 76, 91)),
            (108, (15, 129, 123)),
            (148, (41 + round(42 * hue), 169, 141)),
            (191, (103 + round(44 * hue), 208, 166)),
            (231, (163, 235, 190)),
            (255, (227, 233, 163)),
        )
    dry = ramp((0, (23, 37, 51)), (106, (106, 125, 104)), (225, (199, 202, 160)), (255, (248, 227, 170)))
    dyes = [mix(d, c, 0.23 + 0.77 * water) for c, d in zip(wet, dry, strict=True)]
    # Zero is transparent. The highest levels are reserved for veins and rims.
    colours = [dyes[round(i * 255 / 242)] for i in range(243)]
    colours += [(147, 226, 182)] * 7 + [(245, 220, 154)] * 6
    alpha = [round(234 - 45 * math.sin(i / 255 * math.pi) ** 2) for i in range(256)]
    for i in range(61):
        alpha[i] = round(alpha[i] * (i / 61) ** 0.65)
    return [pigment(colours, alpha, 0.52 + grade * 0.096) for grade in range(6)]


@lru_cache(maxsize=128)
def _rows(n: int) -> tuple[int, ...]:
    # Only the existing integer sampling schedule is shared. No profile,
    # folded cross section, colour or optical field is keyed by length.
    count = max(7, round(1.26 * math.sqrt(n)))
    return tuple(dict.fromkeys(round(n * (1 - math.cos(math.pi * i / count)) / 2) for i in range(count + 1)))


def _tile(blade: Blade) -> tuple[Image.Image, list[Point], list[Point]]:
    # Fit the outline, seam and lighting to the same nonuniform grid.
    # Spend more strips near the two cusps. A strip is one inverse bilinear
    # patch of each half of the lamina, bounded in that half's coordinates.
    n = max(3, round(blade.length * SAMPLE))
    xs: list[tuple[int, float, float, float]] = []
    extent = 0.0
    for row in _rows(n):
        drift, width, rib = blade.section(row / n)
        x, z = n * (drift - width), n * (drift + width)
        xs.append((row, x, n * (drift + width * rib), z))
        extent = max(extent, -x, z)
    half = math.ceil(extent) + 4
    size = 2 * half, n + 4
    panels = []
    # Small blades can point-sample the intrinsic satin texture.
    # Both their relief and the rim still turn with bilinear filtering.
    method = Image.Resampling.NEAREST if n < 160 else Image.Resampling.BILINEAR
    relief = _relief()
    scale = blade.face * HALF
    offset = 0 if blade.face > 0 else HALF
    for side in (1, 2):
        mesh = []
        # The lower edge of a strip is also the next upper edge. Each
        # inverse slope needs one division, including at the closed cusp.
        y0, lo = 0, 0.0
        x0, end0 = xs[0][side], xs[0][side + 1]
        m0 = scale / max(0.5, end0 - x0)
        for b in xs[1:]:
            x1, end1, y1 = b[side], b[side + 1], b[0]
            m1 = scale / max(0.5, end1 - x1)
            left = math.floor(x0 if x0 < x1 else x1) - 1
            right = math.ceil(end0 if end0 > end1 else end1) + 1
            hi = y1 * ROWS / n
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
            x0, end0, y0, lo, m0 = x1, end1, y1, hi, m1
        source = relief[side - 1 if blade.face > 0 else 2 - side]
        panels.append(source.transform(size, Image.Transform.MESH, mesh, method))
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
    midrib = [(half + v[2], 2.0 + v[0]) for v in xs]
    draw.line(midrib, 173, max(1, round(n * 0.006)))
    bounds = [(x, float(y)) for y, left_edge, _, right_edge in xs for x in (left_edge, right_edge)]
    return tile, midrib, bounds


Thread = tuple[list[Point], int, int]


def _threads(tile: Image.Image, blade: Blade, power: float) -> list[Thread]:
    draw = ImageDraw.Draw(tile)
    cx, n = tile.width / 2, tile.height - 4

    # Relief includes rims and bright inclusions. Only actual veins
    # contribute to this second field, in the same intrinsic coordinates.
    rays: list[Thread] = []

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
        detail = 5 if n < 132 else 8
        for j in range(detail + 1):
            v = j / detail
            vein.append(xy(t + span * v, sign * 0.91 * v * v * (2.45 - 1.45 * v)))
        width = max(1, round(n * 0.0038))
        draw.line(vein, 184, width)
        if power:
            rays.append((vein, round(power * (218 - 9 * i)), max(1, round(n * 0.006))))
        if n >= 168:
            offshoot = [xy(t + span * (0.5 + 0.55 * j / 6), sign * (0.393 + 0.19 * j / 6)) for j in range(7)]
            draw.line(offshoot, 218, 1)
            if power:
                rays.append((offshoot, round(108 * power), 1))
    return rays


def _transmit(
    size: tuple[int, int],
    threads: list[Thread],
    midrib: list[Point],
    power: float,
    ink: Ink,
    axis: Point,
    origin: Point,
) -> Image.Image:
    # Project each shared vein just once. The blade's material alpha
    # clips the light to the actual membrane at deposition.
    c, s = axis
    x, y = origin
    mask = Image.new("L", size)
    rays = ImageDraw.Draw(mask)
    for points, level, width in threads:
        rays.line([(x + c * u + s * v, y + s * u - c * v) for u, v in points], level, width)
    rib = [(x + c * u + s * v, y + s * u - c * v) for u, v in midrib]
    # The sheath and narrower, brighter core both taper towards the apex.
    thickness = max(1.69, (midrib[-1][1] - 2) * 0.018)
    rays.line(rib[: len(rib) * 3 // 5], round(110 * power), round(thickness * 2.85))
    rays.line(rib, round(179 * power), max(1, round(thickness * 0.7)))
    rays.line(rib[: len(rib) * 3 // 4], round(251 * power), round(thickness))
    rays.line(rib[: len(rib) * 2 // 5], round(255 * power), round(thickness * 1.7))
    return radiance(mask, ink.leaf)


def paint_leaf(image: Canvas, blade: Blade, fields: list[bytes], ink: Ink, node: int) -> None:
    """Map two panels and their veins into a tight, rotated local rectangle."""
    grade = max(0, min(5, round(blade.depth * 4 + 3.55)))
    tile, rib, contour = _tile(blade)
    power = ink.field.leaf(node, blade.depth, blade.grain)
    threads = _threads(tile, blade, power)
    c, s = math.cos(blade.angle), math.sin(blade.angle)
    ox, oy = blade.origin
    half = tile.width / 2
    length = tile.height - 4
    # Project both edges before rotation so the affine sampler can skip
    # the large empty corners. Allow for the rim stroke and filter support.
    horiz = [c * u + s * v for u, v in contour]
    vert = [s * u - c * v for u, v in contour]
    padding = 4 + math.ceil(length * 0.005)
    left = math.floor(ox * SAMPLE + min(horiz)) - padding
    top = math.floor(oy * SAMPLE + min(vert)) - padding
    size = (
        math.ceil(max(horiz) - min(horiz)) + 2 * padding + 1,
        math.ceil(max(vert) - min(vert)) + 2 * padding + 1,
    )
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
    source = None
    if power:
        dx = ox * SAMPLE - left - c * half - 2 * s
        dy = oy * SAMPLE - top - s * half + 2 * c
        source = _transmit(patch.size, threads, rib, power, ink, (c, s), (dx, dy))
    image.organ(blade, patch, (left, top), source)
