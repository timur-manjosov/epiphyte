"""Instrument the actual painter without changing its inputs or output."""

from __future__ import annotations

import io
from dataclasses import dataclass
from itertools import pairwise
from unittest.mock import patch

from PIL import Image, ImageChops, ImageDraw

import render
import structure as s
from jadeweave import SIZE, anatomy, composition, light, material, portrait, wood


def replay(p: s.Structure, m: float, voice: float = 0.0, wind: bool = False) -> io.BytesIO:
    """Recheck 1.4 witnesses directly against the original neutral compositor."""
    if s.is_germ(p):
        raise ValueError("Expected a Lumenflow body")
    g = s.genome_from_seed(p.seed)
    return portrait.portrait(p, m, g, voice, wind, render._parch(render._bloom_color(g), m))


class Trace(composition.Canvas):
    """Retain local maxima and the actual alpha taken out of each prior source."""

    def __init__(self) -> None:
        super().__init__(material.backdrop())
        self.raw = Image.new("RGB", self.surface.size)
        self.blocked = Image.new("RGB", self.surface.size)
        self.silver = Image.new("RGB", self.surface.size)
        self.mineral = False
        self.scar_count = 0

    def deposit(self, patch: Image.Image, at: composition.Origin, source: Image.Image | None = None) -> None:
        """Observe the layers before the normal deposition. Never feed them back."""
        x, y = at
        bounds = (x, y, x + patch.width, y + patch.height)
        dark = Image.new("RGB", patch.size)
        if self.mineral:
            self.scar_count += 1
            assert source is None or not source.getbbox()
        self.silver.paste(patch if self.mineral else dark, at, patch)
        if source is not None:
            incoming = Image.composite(source, dark, patch)
            self.raw.paste(ImageChops.lighter(self.raw.crop(bounds), incoming), at)
        hidden = Image.composite(self.visible.crop(bounds), dark, patch)
        self.blocked.paste(ImageChops.lighter(self.blocked.crop(bounds), hidden), at)
        super().deposit(patch, at, source)


def _potential(layers: list[anatomy.Layer]) -> Image.Image:
    # An analytical key at a legible stroke width, not an emission mask.
    scale = material.SAMPLE
    picture = Image.new("RGB", (SIZE[0] * scale, SIZE[1] * scale), (4, 12, 22))
    draw = ImageDraw.Draw(picture)
    for layer in layers:
        potential = light.support(layer.body.plant)
        for arm in anatomy.branches(layer):
            for a, b in pairwise(wood.sections(arm)):
                strength = potential[b.owner]
                if not strength:
                    colour = (76, 89, 116)
                elif layer.body.passenger:
                    colour = material.mix((16, 41, 95), (145, 208, 255), strength)
                else:
                    colour = material.mix((3, 62, 81), (255, 237, 151), strength)
                draw.line(
                    ((a.x * scale, a.y * scale), (b.x * scale, b.y * scale)),
                    colour,
                    max(3, round(1.2 * scale * b.radius)),
                )
    return picture.resize(SIZE, Image.Resampling.LANCZOS)


@dataclass(frozen=True)
class Diagnostic:
    """The guide and six observations of one final exposure."""

    guide: Image.Image
    material: Image.Image
    silver: Image.Image
    raw: Image.Image
    blocked: Image.Image
    visible: Image.Image
    diffuse: Image.Image
    mineral_marks: int


def inspect(p: s.Structure, m: float, voice: float, expected: Image.Image) -> Diagnostic:
    """Prove the instrumented drawing reproduces the public PNG, pixel for pixel."""
    g = s.genome_from_seed(p.seed)
    layers = anatomy.project(anatomy.analyse(p, g), m, False)
    marks = portrait.arrange(layers, m)
    frame = Trace()
    arm, base = wood.paint_arm, wood.paint_base

    def trace_arm(
        image: composition.Canvas, shape: anatomy.Arm, dye: bytes, spread: float, ink: composition.Ink
    ) -> None:
        frame.mineral = shape.dead
        arm(image, shape, dye, spread, ink)
        frame.mineral = False

    def trace_base(
        image: composition.Canvas, layer: anatomy.Layer, dye: bytes, spread: float, ink: composition.Ink
    ) -> None:
        frame.mineral = layer.body.plant.nodes[0].state is s.NodeState.DEAD
        base(image, layer, dye, spread, ink)
        frame.mineral = False

    with patch.object(wood, "paint_arm", trace_arm), patch.object(wood, "paint_base", trace_base):
        portrait.expose(
            frame, layers, marks, m, s.root_spread(voice), render._parch(render._bloom_color(g), m)
        )
    # Pillow equality also compares Python classes and container metadata.
    # A decoded PNG and a working RGB image have different classes.
    final = frame.finish()
    if final.mode != expected.mode or final.size != expected.size or final.tobytes() != expected.tobytes():
        raise ValueError("Diagnostic trace differs from the public portrait")
    return Diagnostic(
        _potential(layers),
        frame.surface.resize(SIZE, Image.Resampling.LANCZOS),
        frame.silver.reduce(material.SAMPLE),
        frame.raw.reduce(material.SAMPLE),
        frame.blocked.reduce(material.SAMPLE),
        frame.visible.reduce(material.SAMPLE),
        composition.scatter(frame.visible),
        frame.scar_count,
    )
