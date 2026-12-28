"""An empty, cool room with light held low above a dark reflecting plane."""

from __future__ import annotations

import random
from functools import lru_cache
from math import exp

from PIL import Image, ImageChops

from aureole import check_phase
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


# Colour of the broad upper field and of the narrowest horizontal veil.
_LIGHT = (
    ((13, 46, 54), (12, 20, 19)),
    ((14, 50, 51), (16, 25, 22)),
    ((20, 48, 47), (22, 23, 15)),
    ((17, 41, 52), (15, 16, 21)),
)


@lru_cache(maxsize=4)
def _sky(phase: int) -> Image.Image:
    # Private masters. Shape the broad light on a half grid.
    air, veil = _LIGHT[phase]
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
    _glaze(sky, 118, 123, 193, 206, air)
    _glaze(sky, 121, 122, 124, 141, (19, 43, 32))
    _glaze(sky, 118, 184, 228, 48, (14, 23, 21))
    _glaze(sky, 131, 202, 209, 10, veil)
    _glaze(sky, 122, 247, 205, 76, (13, 28, 31))
    mist = random.Random("aureole:1:mist")
    for nx, ny in ((7, 9), (24, 28), (45, 59)):
        clouds = Image.frombytes("L", (nx, ny), mist.randbytes(nx * ny))
        variation = clouds.resize(sky.size, Image.Resampling.BICUBIC)
        sky = ImageChops.screen(sky, variation.point([i // 78 for i in range(256)] * 3, "RGB"))
    return sky.resize(SIZE, Image.Resampling.BILINEAR)


def room(phase: int = 0) -> Image.Image:
    """Return a private writable copy, including for overlapping renders."""
    check_phase(phase)
    return _sky(phase).copy()


def _dust(radius: int, centre: float, haze: float, width: float) -> Image.Image:
    # A small pinprick with a dimmer penumbra, pre-integrated on a local tile.
    side = 2 * radius + 1
    axis = range(-radius, radius + 1)
    data = bytearray()
    for y in axis:
        for x in axis:
            d = x * x + y * y
            data.append(round(centre * exp(-d / width) + haze * exp(-d / 8)))
    return Image.frombytes("L", (side, side), bytes(data))


_DUST = (_dust(6, 16, 5, 8), _dust(5, 57, 9, 1.12), _dust(5, 138, 22, 0.86))


def motes(seed: int) -> list[tuple[int, int, int]]:
    """Stable positions and depth. Growth and the calendar never reseed the air."""
    points = []
    for depth, count in enumerate((16, 24, 8)):
        stream = random.Random(f"aureole:1:dust:{seed}:{depth}")
        for _ in range(count):
            points.append((stream.randrange(8, 472), stream.randrange(22, 474), depth))
    return points


def particles(room: Image.Image, seed: int) -> None:
    """Paint the isolated pinpoints behind the organism and the foil."""
    for x, y, depth in motes(seed):
        tile = _DUST[depth]
        r = tile.width // 2
        room.paste((243, 226, 179), (x - r, y - r, x + r + 1, y + r + 1), tile)
