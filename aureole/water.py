"""An optical reflection of this exposure and the pool's own grazing light."""

from __future__ import annotations

import random
from dataclasses import dataclass
from math import cos, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from aureole import atmosphere
from aureole.scene import WATER_Y, Frame, Subject
from jadeweave import SIZE
from jadeweave.composition import Box

_WIDTH, _HEIGHT = SIZE
_BAND = 72
_SAMPLE = 3
_ARC = tuple((tau * i / 128, cos(tau * i / 128), sin(tau * i / 128)) for i in range(128))


def _wash(size: tuple[int, int], gain: float, variation: float) -> Image.Image:
    """Horizontal glints of room light, independent of any tissue or emission."""
    stream = random.Random("aureole:1:caustic")

    def streaks(w: int, h: int) -> Image.Image:
        noise = Image.frombytes("L", (w, h), stream.randbytes(w * h))
        return noise.resize(size, Image.Resampling.BICUBIC)

    facets = ImageChops.add(streaks(9, 21), streaks(23, 51), scale=2)
    light = facets.point(lambda i: round(255 * gain * (1 - variation + 2 * variation * (i / 255) ** 2)))
    return ImageChops.multiply(atmosphere.field(size), light)


_SHEEN = _wash((520, 134), 0.31, 0.50)
_GLINT = _wash((300, 76), 0.42, 0.43)


def compression(frame: Frame) -> float:
    """Map each complete working cell to three reflected rows."""
    return 3 / frame.cell


def offsets(frame: Frame, seed: int) -> list[int]:
    """Two long undulations and a shorter capillary wave, in display pixels."""
    stream = random.Random(f"aureole:1:drift:{seed}")
    a, b, c = (stream.uniform(0, tau) for _ in range(3))
    return [
        round(1.7 * sin(j * 0.25 + a) + 2.4 * sin(j * 0.61 + b) + 1.2 * cos(j * 1.65 + c))
        for j in range(_HEIGHT - frame.water_y)
    ]


@dataclass(frozen=True, slots=True)
class Reflection:
    """Only illuminated tissue can contribute to light. Material can be silver."""

    top: int
    material: Image.Image
    light: Image.Image

    def paint(self, room: Image.Image) -> None:
        """Consume no pixels above the water plane."""
        box = (0, self.top, _WIDTH, _HEIGHT)
        result = ImageChops.screen(room.crop(box), ImageChops.add(self.material, self.light))
        room.paste(result, box)


def _project(source: Image.Image, box: Box, frame: Frame) -> Image.Image:
    # First integrate exact 2 x 10 working-pixel cells. Both divide the
    # 40-pixel crop lattice, so extension of roots cannot move a leaf.
    x, y, u, v = box
    scale = compression(frame)
    compressed = source.reduce((2, 10)).resize((u - x, round((v - y) * scale)), Image.Resampling.BILINEAR)
    result = Image.new("RGB", (_WIDTH, _HEIGHT - frame.water_y))
    result.paste(
        compressed.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (x, round((frame.water_y - v) * scale))
    )
    return result


def _attenuation(height: int) -> Image.Image:
    # Hold the tip reflection back near the surface and soften the distant crown.
    falloff = Image.new("L", (1, height))
    levels = []
    for j in range(height):
        t = j / (height - 1)
        ramp = min(1.0, t * 5)
        fade = min(1.0, (1 - t) * 3.45)
        facets = 0.89 + 0.11 * cos(1.8 * j + 2.2 * sin(0.37 * j))
        levels.append(round(255 * (0.19 + 0.20 * ramp) * (1 - 0.39 * t * t) * fade * facets))
    falloff.putdata(levels)
    return falloff.resize((_WIDTH, height), Image.Resampling.NEAREST).point(
        [round(c * i) for c in (0.82, 0.96, 1.0) for i in range(256)], "RGB"
    )


_GAINS = _attenuation(_HEIGHT - WATER_Y)


def _refract(strip: Image.Image, drift: list[int], attenuation: Image.Image) -> Image.Image:
    if strip.getbbox() is None:
        return strip
    # Shift the packed RGB scanlines within a single band. Clip the source
    # at both margins, leaving zero at the exposed end of each row.
    raw = strip.tobytes()
    stride = 3 * strip.width
    out = bytearray(len(raw))
    for j, dx in enumerate(drift):
        lo, hi = j * stride, (j + 1) * stride
        left, right = max(0, 3 * dx), min(0, 3 * dx)
        out[lo + left : hi + right] = raw[lo - right : hi - left]
    rippled = Image.frombytes("RGB", strip.size, out)
    # Blur preferentially along the surface. Keep the narrow vertical foreshortening.
    soft = rippled.filter(ImageFilter.BoxBlur((2.25, 0.66)))
    return ImageChops.multiply(soft, attenuation)


@dataclass(frozen=True, slots=True)
class Mirror:
    """The fixed material and direct light in one subject's reflection."""

    frame: Frame
    material: Image.Image
    lit: Image.Image
    silver: Image.Image
    drift: list[int]
    gains: Image.Image

    def reflect(self, diffuse: Image.Image) -> Reflection:
        """Resolve this view's scatter through the same water as the material."""
        line = self.frame.water_y
        image = diffuse.resize(
            (_WIDTH, round(line * compression(self.frame))),
            Image.Resampling.BILINEAR,
            box=(0, 0, _WIDTH, line),
        ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        spill = Image.new("RGB", self.lit.size)
        spill.paste(image.point([round(i * 0.40) for i in range(256)] * 3))
        # Subtraction after screening isolates the true light increment.
        light = ImageChops.subtract(ImageChops.screen(self.lit, spill), self.material)
        return Reflection(line, self.silver, _refract(light, self.drift, self.gains))


def mirror(subject: Subject, seed: int) -> Mirror:
    """Project this material and its direct emission without the room or halo."""
    frame = subject.frame
    source = subject.source
    material = _project(source.material, subject.box, frame)
    lit = _project(source.lit, subject.box, frame)
    drift = offsets(frame, seed)
    gains = _GAINS if lit.height == _GAINS.height else _attenuation(lit.height)
    return Mirror(frame, material, lit, _refract(material, drift, gains), drift, gains)


def reflect(subject: Subject, seed: int) -> Reflection:
    """Reflect the lit exposure, without ever seeing the room or the halo."""
    return mirror(subject, seed).reflect(subject.diffuse)


@dataclass(frozen=True, slots=True)
class Wave:
    """One rim on the water. Geometry and grazing highlights are separate."""

    x: float
    y: float
    radius: float
    slope: float
    phase: float
    gleam: float
    strength: float

    def samples(self) -> list[tuple[float, float]]:
        """A closed, gently varied ellipse in final pixels."""
        points = []
        for a, c, s in _ARC:
            radius = self.radius * (1 + 0.012 * sin(3 * a + self.phase) + 0.006 * cos(5 * a - self.phase))
            points.append((self.x + radius * c, self.y + radius * self.slope * s))
        points.append(points[0])
        return points

    def highlight(self, index: int) -> int:
        """Opacity at one point of the water surface."""
        a, _, s = _ARC[index]
        grazing = (0.5 + 0.5 * cos(3 * a + self.gleam + 0.92 * sin(5 * a + self.phase))) ** 2
        return round(self.strength * (0.10 + 0.9 * grazing) * (0.84 + 0.16 * s))


def waves(frame: Frame, seed: int) -> list[Wave]:
    """One quiet pool, with eight bounded rims for every organism."""
    stream = random.Random(f"aureole:1:pool:{seed}")
    phase = stream.uniform(0, tau)
    size = 0.85 + 0.15 * frame.radius / 176
    return [
        Wave(
            frame.water_x,
            frame.water_y,
            r * size,
            0.127 + 0.005 * i,
            phase + i * 0.41,
            stream.uniform(0, tau),
            170 * (1 - 0.086 * i),
        )
        for i, r in enumerate((31, 56, 87, 98, 143, 192, 258, 345))
    ]


def ripples(room: Image.Image, frame: Frame, seed: int) -> None:
    """Wash only the pool band. Let the outer circles run off the canvas."""
    top = frame.water_y - _BAND
    height = 2 * _BAND
    bounds = (0, top, _WIDTH, top + height)
    surface = room.crop(bounds)
    x = round(frame.water_x)
    for mask, colour in ((_SHEEN, (90, 176, 168)), (_GLINT, (182, 200, 152))):
        rx, ry = mask.width // 2, mask.height // 2
        surface.paste(Image.new("RGB", mask.size, colour), (x - rx, _BAND - ry), mask)
    mask = Image.new("L", (_WIDTH * _SAMPLE, height * _SAMPLE))
    draw = ImageDraw.Draw(mask)
    for i, wave in enumerate(waves(frame, seed)):
        width = 3 if i in (1, 2, 4, 6) else 2
        points = [(x * _SAMPLE, (y - top) * _SAMPLE) for x, y in wave.samples()]
        for j in range(0, len(_ARC), 2):
            draw.line(points[j : j + 3], fill=wave.highlight(j + 1), width=width)
    rims = mask.reduce(_SAMPLE)
    mist = rims.filter(ImageFilter.BoxBlur((2.5, 1.5)))
    surface.paste(Image.new("RGB", surface.size, (118, 202, 192)), (0, 0), mist.point(lambda i: i * 1.70))
    surface.paste(Image.new("RGB", surface.size, (241, 220, 170)), (0, 0), rims)
    room.paste(surface, bounds)
