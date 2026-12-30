"""Annual wood in the light of the room.

Use the same closed, strictly positive silhouette at every radius. Unroll the
record along one radius and integrate its pigment over each sample. Even many
very fine years in a single sample all contribute. The raster can still lose
their distinction. No boundary is rounded to a whole pixel or drawn on top
of a neighbour.
"""

from __future__ import annotations

import math
import random
from collections.abc import Iterable, Iterator
from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from aureole import atmosphere
from jadeweave.material import Colour, mix
from structure import Ring, ring_layout

SIDE = 480
# Pith, outer limit of the record and outer limit of the binding in display pixels.
EYE, WOOD, EDGE = 10, 190, 196
# Three radial samples per pixel and just over one angular sample per
# pixel around a circle of radius 196. Reconstruct at twice display size.
DENSITY, TURNS = 3, 1344
_SIZE = EDGE * DENSITY, TURNS
WAVES = ((0.031, 1), (0.023, 2), (0.023, 3), (0.011, 5), (0.007, 7), (0.003, 12), (0.00075, 23))
# Half of a symmetric grid. In the 2x plane, make cells finer at the pith.
AXIS = (*range(0, 12, 2), *range(12, 48, 4), *range(48, 120, 8), *range(120, SIDE, 12), SIDE)
_Cell = tuple[tuple[int, int, int, int], tuple[float, ...]]
_Stop = tuple[float, Colour]


def phases(seed: int) -> tuple[float, ...]:
    """Keep the same outline when the record grows."""
    stream = random.Random(f"lucent:cut:{seed}")
    return tuple(stream.uniform(-pi, pi) for _ in WAVES)


def scale(angle: float, offsets: tuple[float, ...]) -> float:
    """The common radial multiplier, bounded between 0.901 and 1.099."""
    return 1 + sum(a * sin(n * angle + p) for (a, n), p in zip(WAVES, offsets, strict=True))


def mesh(seed: int) -> list[_Cell]:
    """Return a continuous, radially increasing inverse for Pillow's quad sampler.

    Share corner radii exactly. Each half of the negative x axis meets
    its own end of the periodic strip. Angle is undefined at the origin
    so stay inside the relevant quadrant there. The inner pith has no
    angular variation. See docs/LUCENT.md for the interpolation bound.
    """
    offsets = phases(seed)
    axis = [SIDE - x for x in AXIS[:0:-1]] + [SIDE + x for x in AXIS]

    def at(x: int, y: int) -> tuple[float, float]:
        dx, dy = (x - SIDE) / 2, (y - SIDE) / 2
        angle = atan2(dy, dx)
        return hypot(dx, dy) * DENSITY / scale(angle, offsets), (angle / tau + 0.5) * TURNS + 1

    cells = []
    top = [at(x, 0) for x in axis]
    for y, q in pairwise(axis):
        bottom = [at(x, q) for x in axis]
        for i, (x, p) in enumerate(pairwise(axis)):
            corners = top[i], bottom[i], bottom[i + 1], top[i + 1]
            # Bilinear interpolation is a convex combination. None of
            # this cell can reach the wood if every vertex is outside.
            if min(c[0] for c in corners) > _SIZE[0]:
                continue
            quad: list[float] = []
            for r, t in corners:
                if y < SIDE and t == TURNS + 1:
                    t = 1
                if r == 0:
                    t = (0.5 + atan2(y + q - 2 * SIDE, x + p - 2 * SIDE) / tau) * TURNS + 1
                quad.extend((r, t))
            cells.append(((x, y, p, q), tuple(quad)))
        top = bottom
    return cells


def pigment(vitality: float, scarred: bool) -> Colour:
    """Pale to dense on an absolute scale, silver only where wood was lost."""
    v = min(1.0, max(0.0, vitality))
    if scarred:
        return mix((180, 197, 216), (75, 106, 139), v)
    return mix((151, 187, 144), (11, 75, 63), v)


def stops(rings: tuple[Ring, ...]) -> Iterator[_Stop]:
    """Lay out the pith, one bevel per recorded year, then a single gold edge."""
    if not rings:
        raise ValueError("A section needs at least one recorded year")
    deep = (8, 28, 44)
    yield 0, (255, 239, 177)
    yield 1.7, (247, 212, 147)
    yield 4, (91, 127, 99)
    yield 8.8, (11, 52, 61)
    yield EYE, deep
    for (a, b), year in zip(ring_layout(rings), rings, strict=True):
        x = EYE + (WOOD - EYE) * a
        y = EYE + (WOOD - EYE) * b
        width = y - x
        base = pigment(year.vitality, year.scarred)
        shadow = mix(base, (8, 26, 26), 0.67)
        gleam = mix(base, (246, 254, 255) if year.scarred else (182, 245, 222), 0.58)
        lip = min(0.17 * width, 2.7)
        yield x, shadow
        yield x + 0.44 * lip, gleam
        yield x + lip, mix(base, gleam, 0.51)
        yield x + 2 * lip, mix(base, gleam, 0.25)
        yield x + 0.5 * width, base
        yield y - 1.7 * lip, mix(base, shadow, 0.21)
        yield y, shadow
    yield WOOD, deep
    yield 192, (12, 44, 55)
    yield 193, (34, 75, 73)
    yield 194.5, (201, 170, 113)
    yield 195.6, (238, 222, 171)
    yield EDGE, (83, 69, 55)


def integrate(profile: Iterable[_Stop]) -> bytes:
    """Integrate each linear interval exactly before quantising to RGB."""
    bins = [[0.0, 0.0, 0.0] for _ in range(_SIZE[0])]
    for (left, first), (right, last) in pairwise(profile):
        a, b = left * DENSITY, right * DENSITY
        if a == b:
            continue  # Both sides of the same year boundary.
        for j in range(math.floor(a), math.ceil(b)):
            lo, hi = max(a, j), min(j + 1, b)
            # On this overlap, the mean is the value at its midpoint.
            u = ((lo + hi) * 0.5 - a) / (b - a)
            for k in range(3):
                bins[j][k] += (hi - lo) * (first[k] + u * (last[k] - first[k]))
    return bytes(round(v) for colour in bins for v in colour)


def _noise(stream: random.Random, w: int, h: int) -> Image.Image:
    # Each texture period divides the angular resolution. Supply both
    # sides of the wrap to the bicubic kernel before trimming it back.
    step = TURNS // h
    assert step * h == TURNS
    buf = stream.randbytes(w * h)
    field = Image.frombytes("L", (w, h + 4), buf[-2 * w :] + buf + buf[: 2 * w])
    field = field.resize((_SIZE[0], TURNS + 4 * step), Image.Resampling.BICUBIC)
    return field.crop((0, 2 * step, _SIZE[0], TURNS + 2 * step))


def _rays(stream: random.Random) -> Image.Image:
    rays = Image.new("L", _SIZE, 128)
    ink = ImageDraw.Draw(rays)
    for _ in range(182):
        angle = stream.random() * TURNS
        start = stream.uniform(8, 171)
        length = min(193 - start, stream.uniform(19, 138))
        bend = stream.uniform(-35, 35)
        turn = stream.uniform(0, tau)
        intensity = stream.randrange(16, 123) * (-0.51 if stream.random() < 0.30 else 0.69)
        width = stream.uniform(0.25, 1.52)
        prev = (DENSITY * start, angle)
        for part in range(1, 11):
            t = (part - 0.5) / 10
            taper = sin(pi * t) ** 0.66
            w = max(1, round(taper * width * TURNS / (tau * (start + t * length))))
            f = part / 10
            chord = f * length
            offset = bend * (f + sin(5.2 * f + turn) * 0.31) * chord / (20 + chord)
            end = (DENSITY * (start + chord), angle + offset)
            value = 128 + round(intensity * taper)
            ink.line((prev, end), value, width=w)
            if max(prev[1], end[1]) + w >= TURNS or min(prev[1], end[1]) - w < 0:
                shift = -TURNS if angle > TURNS / 2 else TURNS
                ink.line([(u, v + shift) for u, v in (prev, end)], value, width=w)
            prev = end

    # Blur a periodic extension to keep the fine rays continuous too.
    extended = Image.new("L", (_SIZE[0], TURNS + 4))
    extended.paste(rays, (0, 2))
    extended.paste(rays, (0, 2 - TURNS))
    extended.paste(rays, (0, TURNS + 2))
    soft = extended.filter(ImageFilter.BoxBlur((2.5, 2.0))).crop((0, 2, _SIZE[0], TURNS + 2))
    return Image.blend(rays, soft, 0.55)


def _grain(seed: int) -> Image.Image:
    """Inclined light, radial fibres and minute pores on the cut surface."""
    stream = random.Random(f"lucent:ray:{seed}")
    column = []
    for j in range(TURNS):
        a = tau * ((j + 0.5) / TURNS - 0.5)
        slope = cos(a + 2.42)
        facets = sin(5 * a + 0.11) + 0.53 * cos(19 * a + 0.8)
        column.append(round(128 + 17 * slope + 4 * facets))
    light = Image.frombytes("L", (1, TURNS), bytes(column)).resize(_SIZE, Image.Resampling.NEAREST)
    for w, h, strength in ((8, 14, 0.098), (56, 48, 0.078), (19, 448, 0.052), (233, 192, 0.042)):
        texture = _noise(stream, w, h).point([round(128 + strength * (i - 128)) for i in range(256)])
        light = ImageChops.add(light, texture, offset=-128)
    beam = _rays(stream).point([round(128 + 0.68 * (i - 128)) for i in range(256)])
    light = ImageChops.add(light, beam, offset=-128)
    draw = ImageDraw.Draw(light)
    for _ in range(1300):
        x = stream.uniform(11, 191)
        y = stream.uniform(0, TURNS)
        value = stream.randrange(73, 193)
        r = stream.uniform(0.12, 0.77)
        m = TURNS * r / (tau * x)
        left, right = (x - r) * DENSITY, (x + r) * DENSITY
        draw.ellipse((left, y - m, right, y + m), value)
        if y - m < 0 or y + m >= TURNS:
            y += TURNS if y - m < 0 else -TURNS
            draw.ellipse((left, y - m, right, y + m), value)
    fade = bytes(round(255 * min(1, max(0, (k / DENSITY - EYE + 1) / 23))) for k in range(_SIZE[0]))
    weight = Image.frombytes("L", (_SIZE[0], 1), fade).resize(_SIZE, Image.Resampling.NEAREST)
    return Image.composite(light, Image.new("L", _SIZE, 128), weight)


def _strip(rings: tuple[Ring, ...], seed: int) -> Image.Image:
    row = Image.frombytes("RGB", (_SIZE[0], 1), integrate(stops(rings)))
    # Just over half a display pixel of optical blur before mapping
    # to the 2x plane. Very narrow bevels otherwise beat against its
    # sample grid. Keep the pith and binding out of the record.
    wood = (EYE * DENSITY, 0, WOOD * DENSITY, 1)
    row.paste(row.crop(wood).filter(ImageFilter.GaussianBlur((1.6, 0))), wood)
    base = row.resize(_SIZE, Image.Resampling.NEAREST)
    light = _grain(seed)
    cut = ImageChops.add(base, Image.merge("RGB", (light, light, light)), offset=-128)
    # The strip is opaque. One guard sample on either side lets the
    # inverse map interpolate continuously across the negative x axis.
    tile = Image.new("RGBA", (_SIZE[0], TURNS + 2))
    tile.paste(cut, (0, 1))
    tile.paste(cut, (0, 1 - TURNS))
    tile.paste(cut, (0, TURNS + 1))
    return tile


def picture(rings: tuple[Ring, ...], seed: int) -> Image.Image:
    """Expose the annual section on a quiet, still square of shared sky."""
    tile = _strip(rings, seed)
    disc = tile.transform((2 * SIDE, 2 * SIDE), Image.Transform.MESH, mesh(seed), Image.Resampling.BILINEAR)
    disc = disc.resize((SIDE, SIDE), Image.Resampling.LANCZOS)
    sky = atmosphere.room().crop((0, 0, SIDE, SIDE))
    sky = Image.blend(sky, Image.new("RGB", sky.size, (6, 21, 32)), 0.52)
    atmosphere.particles(sky, seed)
    mask = disc.getchannel("A")
    glow = mask.filter(ImageFilter.GaussianBlur(19))
    sky.paste((72, 148, 133), (0, 0, SIDE, SIDE), glow.point([round(i * 0.49) for i in range(256)]))
    sky.paste(disc, (0, 0), mask)
    return sky
