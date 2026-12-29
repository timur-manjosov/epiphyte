"""Two discarded room studies around the very same Lumenflow exposure.

The review and cost driver run these in a single thread, outside the bot.
There is no alternate painter, preference or quality level in the product.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from unittest.mock import patch

from PIL import Image, ImageChops

import firstlight
from aureole import atmosphere, halo, portrait, scene, water
from jadeweave import SIZE, anatomy
from jadeweave.material import ramp

VARIANTS = ("vellum", "undertow", "aureole")
ROOTED = ("first", "dense", "scar", "11926")


def _blue() -> Image.Image:
    """A low shaft of light over a long, bright reservoir."""
    base = Image.new("RGB", (1, 150))
    base.putdata(
        ramp(
            (0, (5, 9, 22)),
            (59, (11, 21, 43)),
            (88, (21, 56, 76)),
            (95, (53, 86, 102)),
            (101, (21, 41, 65)),
            (125, (12, 31, 57)),
            (149, (7, 16, 36)),
        )
    )
    sky = base.resize((120, 150))
    atmosphere._glaze(sky, 74, 48, 43, 89, (15, 30, 37))
    atmosphere._glaze(sky, 65, 77, 94, 34, (21, 47, 42))
    atmosphere._glaze(sky, 60, 94, 128, 9, (34, 45, 59))
    return sky.resize(SIZE, Image.Resampling.BICUBIC)


@contextmanager
def study(name: str) -> Iterator[None]:
    """Use a different spatial model while keeping all biological inputs."""
    if name not in VARIANTS:
        raise ValueError(f"Unknown control {name}")
    if name == "aureole":
        yield
        return
    vellum = name == "vellum"
    waves = water.waves

    def frame(envelope: anatomy.Envelope) -> scene.Frame:
        if vellum:
            return scene.Frame(15, 36, (240, 244), 164, 240, 490)
        x, y = envelope.base
        centre = (240 + 0.14 * (x - 240), 205 + 0.08 * (y - 276))
        radius = 138 + 0.018 * (envelope.width + envelope.height)
        return scene.Frame(16, 0, centre, radius, 240 + 0.80 * (x - 240), 476)

    def perspective(f: scene.Frame, seed: int) -> list[water.Wave]:
        circles = waves(f, seed)
        if vellum:
            return [
                replace(w, slope=0.082, strength=w.strength * 0.71) for i, w in enumerate(circles) if i != 3
            ]
        return [
            replace(w, radius=w.radius * 0.82, slope=0.185 + 0.007 * i, strength=w.strength * 1.26)
            for i, w in enumerate(circles)
        ]

    def mirror_scale(f: scene.Frame) -> float:
        return (3 if vellum else 4) / f.cell

    def paint(subject: scene.Subject, seed: int, phase: int) -> Image.Image:
        shape = firstlight.identity(seed)
        sig = halo.signature(shape)
        if vellum:
            room = firstlight._atmosphere(shape, 0.45)
            sig = replace(sig, weight=1.16, oval=sig.oval * 0.22, third=sig.third * 0.35, lean=0.0)
        else:
            room = _blue()
            sig = replace(sig, weight=2.55, oval=sig.oval * 3, lean=sig.lean * 2.5, gap=sig.gap * 1.08)
        atmosphere.particles(room, seed)
        halo.paint(room, subject.frame, sig, seed)
        water.ripples(room, subject.frame, seed)
        reflected = water.reflect(subject, seed)
        gain = 0.52 if vellum else 1.50
        image = ImageChops.add(reflected.light, reflected.material)
        adjusted = image.point([round(i * gain) for i in range(256)] * 3)
        area = (0, reflected.top, SIZE[0], SIZE[1])
        room.paste(ImageChops.screen(room.crop(area), adjusted), area)
        return subject.over(room)

    with (
        patch.object(scene, "frame", frame),
        patch.object(portrait, "paint", paint),
        patch.object(water, "waves", perspective),
        patch.object(water, "compression", mirror_scale),
    ):
        yield
