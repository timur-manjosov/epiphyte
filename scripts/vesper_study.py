"""Synthetic openings, a second optical treatment and codec controls. Offline only."""

from __future__ import annotations

import io
from dataclasses import dataclass, replace
from typing import NamedTuple

from jadeweave_study import STANDARD, Life, start
from PIL import Image, ImageChops, features

import history
import render
import structure as s
import vesper
from aureole import portrait, scene, water
from jadeweave import SIZE, composition
from jadeweave.composition import Organ, Origin
from jadeweave.material import SAMPLE
from vesper import media, motion


class Inputs(NamedTuple):
    """One exact reading, shared with the ordinary static projection."""

    plant: s.Structure
    water: float
    voice: float
    rings: tuple[s.Ring, ...]
    wind: bool
    phase: int


@dataclass(frozen=True)
class Trial:
    """A fixed simulation path with independent explicit presentation readings."""

    name: str
    seed: int
    steps: int
    water: float
    voice: float
    wind: bool
    phase: int
    warmth: float
    prelude: int = 0

    @property
    def kind(self) -> str:
        """The journal edge required from this specific path."""
        return "flowering" if self.steps == s.BLOOM_HEALTHY_STEPS else "first_growth"

    def transition(self) -> tuple[Life, Life]:
        """Run the last real biological step separately and check its actual edge."""
        life = start(self.seed)
        if self.prelude:
            life = life.advance(self.prelude, 0.54, 0.5)
            assert life.plant.stats.healthy_steps == 0
        if self.steps > 1:
            life = life.advance(self.steps - 1, self.water, 0.5, 0.5, self.warmth)
        after = life.advance(1, self.water, 0.5, 0.5, self.warmth)
        old, p = life.plant, after.plant
        s.validate_step(old, p)
        assert old.stats.bloom_count == 0 and not s.dead_node_count(p)
        assert history.transitions(old, p, 0) == [self.kind]
        assert vesper.visible(self.kind, p, self.water)
        return life, after

    def inputs(self, plant: s.Structure) -> Inputs:
        """Use identical water, spread, wind and room for both portraits."""
        return Inputs(plant, self.water, self.voice, (), self.wind, self.phase)

    def expose(self, plant: s.Structure) -> motion.Exposure:
        """Use the unmodified public optical code on the selected body."""
        view = motion.prepare(plant, self.water, self.voice, self.wind, self.phase, self.kind)
        assert view is not None
        return view


# Two groups of six distinct seeds plus two additional limits. The last
# two long lives grow below the reserve threshold before their first bloom.
TRIALS = (
    Trial("stem", 42, 1, 1.0, 0.0, False, 0, 0.0),
    Trial("fork", STANDARD, 1, 0.98, 0.8, False, 1, 0.6),
    Trial("fan", 2**63 - 1, 5, 0.85, 1.0, True, 2, 0.6),
    Trial("wait", 43, 21, 0.24, 0.42, False, 3, 0.6),
    Trial("lean", 0x6A21_07B6_0308_F879, 2, 0.59, 0.48, True, 2, 0.6),
    Trial("fold", 0x21C9_34FF_DBBA_83AA, 1, 0.95, 0.8, False, 3, 0.6),
    Trial("veiled", 42, 336, 1.0, 0.75, False, 1, 0.0),
    Trial("single", 0x1786_85B5_E234_70A5, 336, 0.89, 0.38, False, 0, 0.0),
    Trial("crown", 2**63 - 1, 336, 0.82, 0.81, True, 0, 0.92),
    Trial("cups", STANDARD, 336, 0.83, 0.56, False, 3, 0.65),
    Trial("cluster", 0x6A21_07B6_0308_F879, 336, 0.59, 0.48, True, 2, 0.83),
    Trial("late", 0x21C9_34FF_DBBA_83AA, 336, 0.95, 0.8, False, 1, 0.83, 4200),
    Trial("bare", 42, 45, 0.1001, 0.0, False, 0, 0.0),
    Trial("long", STANDARD, 336, 0.95, 0.8, False, 1, 0.83, 23500),
)

# Keep the 84,520-node stress control intact. Give the reader benchmark
# the same path with an earlier first flower inside the live work limit.
BOUNDARY = replace(TRIALS[-1], name="boundary", prelude=6500)
READINGS = (*TRIALS[:-1], BOUNDARY)

STUDIES = ("stem", "cups")
CONTROLS: tuple[str, ...] = ("plain", "median", "ordered", "diffusion", "local", "apng")
if features.check("webp"):
    CONTROLS += ("webp", "lossy")


class _Isolate(composition.Plate):
    """Measure the selected part of the unmodified RGB emission after occlusion."""

    def __init__(self, flower: bool) -> None:
        super().__init__((SIZE[0] * SAMPLE, SIZE[1] * SAMPLE))
        self.flower = flower
        self.lamp = Image.new("RGB", self.surface.size)

    def deposit(self, patch: Image.Image, at: Origin, source: Image.Image | None = None) -> None:
        super().deposit(patch, at, source)
        self.lamp.paste(0, (*at, at[0] + patch.width, at[1] + patch.height), patch)

    def organ(self, role: Organ, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        if source is not None and (role == "flower") == self.flower:
            super().deposit(patch, at, source)
            self.lamp.paste(source, at, patch)
        else:
            self.deposit(patch, at, source)


class Unfolding(motion.Exposure):
    """Start with less light on the same material, approach actual static light once."""

    def frame(self, u: float) -> Image.Image:
        """Linearly mix the two registered images with a cubic easing weight."""
        if not 0 <= u <= 1:
            raise ValueError("Phase outside the study")
        gain = 1 - u * u * (3 - 2 * u)
        return ImageChops.subtract(self.rest, self.heart.point([round(i * gain) for i in range(256)] * 3))


def unfolding(trial: Trial, plant: s.Structure) -> Unfolding:
    """Focus twice from one geometry. Same room and reflection law as production."""
    g = s.genome_from_seed(plant.seed)
    plate = _Isolate(trial.kind == "flowering")
    frame = scene.expose(
        plate, plant, trial.water, g, trial.voice, trial.wind, render.bloom_dye(g, trial.water)
    )
    room = portrait.background(frame, plant.seed, trial.phase)

    def focus() -> Image.Image:
        body = scene.focus(plate, frame)
        back = room.copy()
        water.reflect(body, plant.seed).paint(back)
        return body.over(back)

    rest = focus()
    plate.visible = ImageChops.subtract(plate.visible, plate.lamp.point(lambda i: i * 0.74))
    dawn = focus()
    assert not ImageChops.subtract(dawn, rest).getbbox()
    difference = ImageChops.subtract(rest, dawn)
    return Unfolding(rest, difference, difference, difference)


def frames(take: motion.Exposure) -> list[Image.Image]:
    """The full bounded RGB control, at the exact public sample positions."""
    return [take.frame(i / (len(media.DURATIONS) - 1)) for i in range(len(media.DURATIONS))]


def alternate(name: str, take: motion.Exposure, rgb: list[Image.Image]) -> bytes:
    """Encode an actual control file. No production path calls this comparison."""
    if name not in CONTROLS:
        raise ValueError("Unknown format study")
    out = io.BytesIO()
    duration = list(media.DURATIONS)
    if name == "apng":
        rgb[0].save(
            out, "PNG", save_all=True, append_images=rgb[1:], duration=duration, loop=1, disposal=0, blend=0
        )
        return out.getvalue()
    if name in ("webp", "lossy"):
        rgb[0].save(
            out,
            "WEBP",
            save_all=True,
            append_images=rgb[1:],
            duration=duration,
            loop=1,
            method=4,
            lossless=name == "webp",
            quality=88,
        )
        return out.getvalue()
    if name == "local":
        local = [image.quantize(colors=256) for image in rgb]
        local[0].save(
            out, "GIF", save_all=True, append_images=local[1:], duration=duration, disposal=1, optimize=False
        )
        return out.getvalue()

    palette = (
        take.rest.quantize(colors=255)
        if name == "median"
        else media._palette({i: rgb[i] for i in media._SAMPLES})
    )
    threshold = media._threshold()
    indexed: list[Image.Image] = []
    for image in rgb:
        if name == "ordered":
            view = ImageChops.add(image, threshold, offset=-128)
        elif name == "diffusion":
            view = image
        else:
            view = image.point([min(i + 1, 255) for i in range(256)] * 3)
        method = Image.Dither.FLOYDSTEINBERG if name == "diffusion" else Image.Dither.NONE
        indexed.append(view.quantize(palette=palette, dither=method))
    return media._write(*media._changes(iter(indexed)))
