"""Independent geometric checks of the historical contour and the actual annual resampler."""

from __future__ import annotations

import hashlib
import math
import random
import struct
from itertools import pairwise

import render
from lab import comparison
from lab.control import Report

_Box = tuple[int, int, int, int]
_RECORD = struct.Struct(">4I8d")


def _historical(seed: int) -> Report:
    size = render.RING_SIZE * render.SUPERSAMPLE
    centre = size / 2
    radius = centre - render._RING_PADDING
    rng = random.Random(f"rings:{seed}")
    phases = tuple(rng.uniform(0, math.tau) for _ in render._RING_WOBBLE)
    path = render._ring_outline((centre, centre), radius, phases)
    if len(path) != 240:
        raise ValueError("Incomplete historical section")
    points = [(x - centre, y - centre) for x, y in path]
    for (x, y), (a, b) in pairwise([*points, points[0]]):
        turn = math.atan2(x * b - y * a, x * a + y * b)
        if not (0 < math.hypot(x, y) < centre and abs(turn - math.tau / 240) < 1e-12):
            raise ValueError("Misordered historical section")
    return dict(seed=seed, domain="rings/1", vertices=len(path), sha256=comparison.digest(path))


def _slopes(box: _Box, radii: tuple[float, ...], centre: int) -> list[float]:
    # Pillow corner order is NW, SW, SE, NE. For a bilinear radius R,
    # Q = x R_x + y R_y is itself bilinear (about the pith). Q/R at
    # positive R is a weighted mean of the corresponding corner ratios,
    # with weights proportional to the radius and interpolation weight.
    x, y, p, q = box
    u, v = (x - centre) / (p - x), (y - centre) / (q - y)
    a, b, c, d = radii
    derivatives = (
        u * (d - a) + v * (b - a),
        u * (c - b) + (v + 1) * (b - a),
        (u + 1) * (c - b) + (v + 1) * (c - d),
        (u + 1) * (d - a) + v * (c - d),
    )
    result = []
    for r, slope in zip(radii, derivatives, strict=True):
        if r == 0 and slope == 0:
            continue
        if not (r > 0 and 0 < slope / r < math.inf):
            raise ValueError("Reversed annual section")
        result.append(slope / r)
    return result


def _current(seed: int) -> Report:
    # Vesper can run the same study without importing the later renderer.
    from aureole import heartwood as h

    cells = h.mesh(seed)
    stream = iter(cells)
    axis = sorted({h.SIDE + direction * r for r in h.AXIS for direction in (-1, 1)})
    if axis[0] != 0 or axis[-1] != 2 * h.SIDE or h.SIDE not in axis:
        raise ValueError("Invalid annual grid")
    offsets = h.phases(seed)
    vertices = {}
    for y in axis:
        for x in axis:
            dx, dy = (x - h.SIDE) / 2, (y - h.SIDE) / 2
            angle = math.atan2(dy, dx)
            distance = math.hypot(dx, dy) * h.DENSITY / h.scale(angle, offsets)
            vertices[x, y] = distance, (angle / math.tau + 0.5) * h.TURNS + 1

    digest = hashlib.sha256()
    low, high = math.inf, 0.0
    for y, q in pairwise(axis):
        for x, p in pairwise(axis):
            corners = (x, y), (x, q), (p, q), (p, y)
            radii = tuple(vertices[corner][0] for corner in corners)
            if min(radii) > h.EDGE * h.DENSITY:
                continue
            cell = next(stream, None)
            if cell is None or cell[0] != (x, y, p, q) or cell[1][::2] != radii:
                raise ValueError("Incomplete or discontinuous annual mesh")
            box, quad = cell
            for point, turn in zip(corners, quad[1::2], strict=True):
                expected = vertices[point][1]
                if point == (h.SIDE, h.SIDE):
                    angle = math.atan2(q + y - 2 * h.SIDE, p + x - 2 * h.SIDE)
                    expected = (0.5 + angle / math.tau) * h.TURNS + 1
                elif point[1] == h.SIDE and point[0] < h.SIDE and y < h.SIDE:
                    expected = 1
                if not (1 <= turn <= h.TURNS + 1 and turn == expected):
                    raise ValueError("Incorrect annual seam")
            slopes = _slopes(box, radii, h.SIDE)
            low = min(low, *slopes)
            high = max(high, *slopes)
            digest.update(_RECORD.pack(*box, *quad))
    if next(stream, None) is not None or not 0 < low <= high < math.inf:
        raise ValueError("Unaccounted annual cell")
    return dict(
        seed=seed,
        domain="rings/2",
        cells=len(cells),
        minimum_slope=low,
        maximum_slope=high,
        sha256=digest.hexdigest(),
    )


def outlines(seed: int) -> tuple[Report, Report]:
    """Record both domains without inferring any seasons or creating a plant."""
    original = _historical(seed)
    if render.RINGS == "rings/1":
        return original, original
    if render.RINGS != "rings/2":
        raise ValueError("Unknown annual version")
    return original, _current(seed)
