"""Resonance. The camera gathers a little more of an opening's scattered light.

One ordinary exposure. A fourth, co-occluded plane identifies light already
present on the selected tissue. Precompute three local responses including
their water images. The only operation at a new time is raster composition.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

from PIL import Image, ImageChops, ImageFilter

import render
import vesper
from aureole import check_phase, portrait, scene, water
from jadeweave import SIZE, composition
from jadeweave.composition import Organ, Origin
from jadeweave.leaves import Blade
from jadeweave.material import SAMPLE, Colour
from structure import Structure, genome_from_seed


def _ease(value: float) -> float:
    x = max(0.0, min(1.0, value))
    return x * x * (3 - 2 * x)


def weights(u: float) -> tuple[float, float, float]:
    """Return envelope, first transfer and second transfer, each in [0, 1]."""
    if isinstance(u, bool) or not 0 <= u <= 1:
        raise ValueError("Expected a finite animation phase from 0 to 1")
    # Reach full strength before the first transfer ends. Leave more
    # time for extinction than for the initial gathering of light.
    strength = _ease(u / 0.29) * _ease((1 - u) / 0.415)
    return strength, _ease((u - 0.10) / 0.34), _ease((u - 0.39) / 0.33)


@dataclass(frozen=True, slots=True)
class Exposure:
    """Registered RGB differences from the still. No graph or drawing commands."""

    rest: Image.Image
    heart: Image.Image
    fold: Image.Image
    edge: Image.Image

    def frame(self, u: float) -> Image.Image:
        """Mix whole exposures, always with identical weights for body and reflection."""
        strength, first, second = weights(u)
        if not strength:
            return self.rest.copy()
        local = Image.blend(Image.blend(self.heart, self.fold, first), self.edge, second)
        return ImageChops.add(self.rest, local.point([round(i * strength) for i in range(256)] * 3))


# A smooth division of the visible vein field, full at about 3/4 of
# a blade. Keep half a blade of padding on either side of t in [0,1].
_AXIS = Image.new("L", (1, 512))
_AXIS.putdata([round(255 * _ease((i - 128 - 25.6) / 170)) for i in range(512)])


def _distal(blade: Blade, at: Origin, vein: Image.Image) -> Image.Image:
    # Dot the patch with the growth direction in Blade.point. Lateral
    # bow, fullness and twist are all perpendicular to this coordinate.
    x, y = blade.origin
    rate = 256 / (SAMPLE * blade.length)
    a, b = rate * math.sin(blade.angle), -rate * math.cos(blade.angle)
    start = 128 + a * (at[0] - x * SAMPLE) + b * (at[1] - y * SAMPLE)
    weight = _AXIS.transform(vein.size, Image.Transform.AFFINE, (0, 0, 0.5, a, b, start))
    return ImageChops.multiply(vein, weight)


class Plate(composition.Plate):
    """Trace nectar alone, or split the green signal into wood, base and apex."""

    def __init__(self, kind: str, check: Callable[[], None] = vesper.no_deadline) -> None:
        super().__init__((SIZE[0] * SAMPLE, SIZE[1] * SAMPLE))
        self._check = check
        self.flower = kind == "flowering"
        self.signal = Image.new("L" if self.flower else "RGB", self.surface.size)
        self._started = False

    def deposit(self, patch: Image.Image, at: Origin, source: Image.Image | None = None) -> None:
        """Unselected organs, bare material and scars can all obstruct the view."""
        self._check()
        super().deposit(patch, at, source)
        if self._started:
            box = (*at, at[0] + patch.width, at[1] + patch.height)
            self.signal.paste(0, box, patch)

    def organ(self, role: Organ, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        """Use only the original source and exactly the original material alpha."""
        if source is None or self.flower != (role == "flower"):
            self.deposit(patch, at, source)
            return
        self._check()
        super().deposit(patch, at, source)
        self._started = True
        if self.flower:
            signal = source.getchannel("R")
        else:
            green = source.getchannel("G")
            blank = Image.new("L", green.size)
            if isinstance(role, Blade):
                tip = _distal(role, at, green)
                signal = Image.merge("RGB", (blank, ImageChops.subtract(green, tip), tip))
            else:
                signal = Image.merge("RGB", (green, blank, blank))
        self.signal.paste(signal, at, patch)


def _spread(source: Image.Image, radius: float, gain: float = 1.0) -> Image.Image:
    """Gaussian in Jadeweave pixels, optional saturating shoulder before tinting."""
    blur = source.filter(ImageFilter.GaussianBlur(radius))
    if gain == 1:
        return blur
    return blur.point([round(255 * (1 - math.exp(-gain * i / 255))) for i in range(256)])


def _tint(mask: Image.Image, frame: scene.Frame, limit: Colour) -> Image.Image:
    """Respect a per-channel optical ceiling and the ordinary camera transform."""
    ink = mask.point([round(i * c / 255) for c in limit for i in range(256)], "RGB")
    x, y, right, bottom = frame.box
    room = Image.new("RGB", SIZE)
    room.paste(ink.resize((right - x, bottom - y), Image.Resampling.BILINEAR), (x, y))
    return room


def _scatter(signal: Image.Image, frame: scene.Frame) -> tuple[Image.Image, Image.Image, Image.Image]:
    if signal.mode == "L":
        # The same small amber eye in each real cup. Compress overlapping
        # clusters early, keep a progressively smaller core as the light spreads.
        near = _spread(_spread(signal, 2.5, 22), 3.2)
        middle = _spread(_spread(near, 5.3, 5.4), 3.5)
        far = _spread(_spread(near, 9.8, 7.8), 6.6)
        return (
            _tint(near, frame, (203, 119, 51)),
            ImageChops.screen(_tint(near, frame, (78, 46, 16)), _tint(middle, frame, (140, 84, 38))),
            ImageChops.screen(_tint(near, frame, (51, 31, 11)), _tint(far, frame, (105, 66, 34))),
        )

    wood, base, tip = signal.split()
    core = _spread(wood, 3.7, 6.9)
    heart = _tint(_spread(core, 4.5), frame, (194, 182, 89))
    if not base.getbbox() and not tip.getbbox():
        # A first extension can be leafless. Stay on that vessel.
        return (
            heart,
            _tint(_spread(core, 6.8), frame, (157, 165, 92)),
            _tint(_spread(core, 10.1), frame, (105, 133, 87)),
        )

    def vein(src: Image.Image, gain: float, colour: Colour) -> Image.Image:
        rays = ImageChops.screen(_spread(src, 1.07, gain), _spread(src, 5.4, gain - 0.1))
        return _tint(rays, frame, colour)

    inner = vein(base, 3.2, (171, 159, 83))
    outer = vein(tip, 3.9, (146, 143, 89))
    return (
        heart,
        ImageChops.screen(inner, heart.point(lambda x: x * 0.30)),
        ImageChops.screen(outer, inner.point(lambda x: x * 0.28)),
    )


def prepare(
    plant: Structure,
    moisture: float,
    voice: float,
    wind: bool,
    phase: int,
    kind: str,
    check: Callable[[], None] = vesper.no_deadline,
) -> Exposure | None:
    """Expose a frozen poststate. An empty or entirely hidden opening stays still."""
    check_phase(phase)
    if not vesper.visible(kind, plant, moisture):
        return None
    genome = genome_from_seed(plant.seed)
    check()
    plate = Plate(kind, check)
    dye = render.bloom_dye(genome, moisture)
    placement = scene.expose(plate, plant, moisture, genome, voice, wind, dye)
    check()
    signal = plate.signal.reduce(SAMPLE)
    if not signal.getbbox():
        return None
    subject = scene.focus(plate, placement)
    del plate
    check()
    room = portrait.background(placement, plant.seed, phase)
    check()
    return _responses(subject, room, signal, plant.seed, check)


def _responses(
    subject: scene.Subject, room: Image.Image, signal: Image.Image, seed: int, check: Callable[[], None]
) -> Exposure:
    mirror = water.mirror(subject, seed)
    # Placement and reflection commute only when their rectangles are
    # disjoint. At the waterline even one row can transmit a changed pool.
    overlap = subject.box[3] > subject.frame.water_y
    if not overlap:
        subject.place(room)

    def show(diffuse: Image.Image) -> Image.Image:
        check()
        back = room.copy()
        mirror.reflect(diffuse).paint(back)
        if overlap:
            subject.place(back)
        return ImageChops.screen(back, diffuse)

    rest = show(subject.diffuse)

    def increment(extra: Image.Image) -> Image.Image:
        # Keep material and direct emission identical. Only scatter increases,
        # within the channel headroom of the same subject and the same pool.
        lit = ImageChops.screen(subject.diffuse, extra)
        return ImageChops.subtract(show(lit), rest)

    check()
    heart, fold, edge = _scatter(signal, subject.frame)
    return Exposure(rest, increment(heart), increment(fold), increment(edge))
