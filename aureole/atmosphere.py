"""An empty, cool room with light held low above a dark reflecting plane."""

from __future__ import annotations

import random
from functools import cache

from PIL import Image, ImageChops

from jadeweave import SIZE
from jadeweave.material import Colour, ramp

# Stop the radial falloff inside the inscribed circle before any filtering.
_SPOT = Image.radial_gradient("L").point(lambda v: 255 * max(0, 1 - (v / 178) ** 2) ** 3)


def field(size: tuple[int, int]) -> Image.Image:
    """Resize a private elliptic light mask for the room or pool."""
    return _SPOT.resize(size, Image.Resampling.BILINEAR)


def _glaze(image: Image.Image, x: int, y: int, rx: int, ry: int, colour: Colour) -> None:
    mask = Image.new("L", image.size)
    mask.paste(field((2 * rx, 2 * ry)), (x - rx, y - ry))
    lamp = mask.point([round(i * c / 255) for c in colour for i in range(256)], "RGB")
    image.paste(ImageChops.screen(image, lamp))


@cache
def _sky() -> Image.Image:
    # Private input-free master canvas. Shape the broad light on a half grid.
    w, h = SIZE[0] // 2, SIZE[1] // 2
    sky = Image.new("RGB", (1, h))
    sky.putdata(
        ramp(
            (0, (5, 15, 28)),
            (92, (10, 28, 44)),
            (161, (15, 39, 55)),
            (193, (25, 57, 70)),
            (201, (33, 68, 82)),
            (204, (27, 60, 74)),
            (216, (20, 47, 63)),
            (252, (15, 37, 56)),
            (299, (9, 25, 42)),
        )
    )
    sky = sky.resize((w, h))
    _glaze(sky, 118, 123, 193, 206, (13, 46, 54))
    _glaze(sky, 121, 122, 124, 141, (19, 43, 32))
    _glaze(sky, 118, 184, 228, 48, (14, 23, 21))
    _glaze(sky, 131, 202, 209, 10, (12, 20, 19))
    _glaze(sky, 122, 247, 205, 76, (13, 28, 31))
    mist = random.Random("aureole:1:mist")
    for nx, ny in ((7, 9), (24, 28), (45, 59)):
        clouds = Image.frombytes("L", (nx, ny), mist.randbytes(nx * ny))
        variation = clouds.resize(sky.size, Image.Resampling.BICUBIC)
        sky = ImageChops.screen(sky, variation.point([i // 78 for i in range(256)] * 3, "RGB"))
    return sky.resize(SIZE, Image.Resampling.BILINEAR)


def room() -> Image.Image:
    """Return a private writable copy, including for overlapping renders."""
    return _sky().copy()
