"""Bounded colour tables and the still room shared by all grown portraits."""

from __future__ import annotations

import random
from functools import cache
from itertools import pairwise

from PIL import Image, ImageChops

from jadeweave import SIZE

Colour = tuple[int, int, int]
SAMPLE = 2
PARCHMENT = (238, 231, 189)


def mix(a: Colour, b: Colour, fraction: float) -> Colour:
    """Interpolate display RGB, keeping the endpoints and rounding to byte values."""
    r, g, blue = a
    return (
        round(r + (b[0] - r) * fraction),
        round(g + (b[1] - g) * fraction),
        round(blue + (b[2] - blue) * fraction),
    )


def ramp(*stops: tuple[int, Colour]) -> list[Colour]:
    """An inclusive lookup table, with linear interpolation between knots."""
    result: list[Colour] = []
    for (x, a), (y, b) in pairwise(stops):
        result.extend(mix(a, b, (i - x) / (y - x)) for i in range(x, y))
    result.append(stops[-1][1])
    return result


def pigment(colours: list[Colour], alpha: list[int], gain: float = 1.0) -> bytes:
    """Pack a 256-entry RGBA table once for all patches at this depth."""
    data = bytearray()
    for (r, g, b), a in zip(colours, alpha, strict=True):
        data.extend((round(r * gain), round(g * gain), round(b * gain), a))
    return bytes(data)


def tint(field: Image.Image, table: bytes) -> Image.Image:
    """Consume a local L mask. Keep Pillow from rebuilding the LUT per patch."""
    field.putpalette(table, "RGBA")
    return field.convert("RGBA")


def backdrop() -> Image.Image:
    """An independent, writable copy of the one constant ambient field."""
    return _sky().copy()


@cache
def _sky() -> Image.Image:
    # Private and input-free. Never give the original to a painter.
    size = (SIZE[0] // 2, SIZE[1] // 2)
    sky = Image.new("RGB", (1, size[1]))
    sky.putdata(ramp((0, (5, 16, 30)), (92, (10, 30, 47)), (207, (19, 47, 64)), (299, (11, 30, 48))))
    sky = sky.resize(size)
    spot = Image.radial_gradient("L").point(
        [round(255 * max(0, 1 - (i / 178) ** 2) ** 3) for i in range(256)]
    )
    for x, y, w, h, light in (
        (115, 129, 188, 219, (21, 61, 65)),
        (118, 130, 120, 146, (16, 35, 29)),
        (116, 205, 250, 53, (20, 38, 40)),
    ):
        field = Image.new("L", size)
        field.paste(spot.resize((2 * w, 2 * h), Image.Resampling.BILINEAR), (x - w, y - h))
        lamp = field.point([round(j * i / 255) for j in light for i in range(256)], "RGB")
        sky = ImageChops.screen(sky, lamp)
    # Very low contrast, fixed-scale variation inside the ambient field.
    grain = random.Random("jadeweave:1:sky")
    for nx, ny in ((7, 9), (24, 26), (60, 83)):
        flecks = Image.frombytes("L", (nx, ny), grain.randbytes(nx * ny))
        variation = flecks.resize(size, Image.Resampling.BICUBIC)
        sky = ImageChops.screen(sky, variation.point([i // 82 for i in range(256)] * 3, "RGB"))
    return sky.resize((SIZE[0] * SAMPLE, SIZE[1] * SAMPLE), Image.Resampling.BILINEAR)
