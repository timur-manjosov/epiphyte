"""Shared synthetic lives and an offline material experiment for the review and bench.

No production module imports this file. The study keeps the production camera,
branches, organ selection and painter order, changing the leaf construction.
Reproduce historical plates at the recorded revision.
"""

from __future__ import annotations

import io
import random
from contextlib import ExitStack
from dataclasses import dataclass, replace
from unittest.mock import patch

from PIL import Image, ImageDraw

import render
import structure as s
from jadeweave import (
    SIZE,
    anatomy,
    composition,
    foliage,
    leaves,
    light,
    material,
    organs,
    portrait,
    roots,
    wood,
)

STANDARD = 0x5A5A_1234_ABCD_0F0F
GIANTS = (2688, 8760, 17520)


def _seeds() -> tuple[int, ...]:
    rng = random.Random("jadeweave:review:1")
    return tuple(rng.getrandbits(63) for _ in range(48))


SEEDS = _seeds()


@dataclass(frozen=True)
class Life:
    """A real simulation and ordered provenance, separate from the image inputs."""

    plant: s.Structure
    source: str

    def advance(
        self,
        steps: int,
        moisture: float = 0.7,
        breadth: float = 0.8,
        rhythm: float = 0.5,
        warmth: float = 0.5,
        depth: float = 0.5,
    ) -> Life:
        """Apply one constant phase of the existing simulation."""
        genome = s.genome_from_seed(self.plant.seed)
        plant = s.grow(self.plant, genome, moisture, steps, breadth, rhythm, warmth, depth)
        args = f"{steps} {moisture} {breadth} {rhythm} {warmth} {depth}"
        return Life(plant, f"{self.source} / grow {args}")

    def successor(self) -> Life:
        """Generate the real next generation after complete dieback."""
        assert s.is_dead(self.plant)
        return Life(s.germinate_successor(self.plant), self.source + " / germinate_successor")


def start(seed: int) -> Life:
    """First generation from an explicit synthetic seed."""
    return Life(s.germinate(seed), f"germinate {seed:016x}")


def native(plant: s.Structure, water: float) -> bytes:
    """Local reference at 1x. The offline review process is single-threaded."""
    material._sky.cache_clear()
    try:
        with ExitStack() as context:
            for module in (material, composition, foliage, organs, roots, wood):
                context.enter_context(patch.object(module, "SAMPLE", 1))
            return render.render(plant, water, s.genome_from_seed(plant.seed)).getvalue()
    finally:
        material._sky.cache_clear()


def standard(steps: int, warmth: float = 0.5) -> Life:
    """Same seed and growth inputs as bench.plant_of_size, without chunk boundaries."""
    return start(STANDARD).advance(steps, warmth=warmth)


def scarred(index: int, dry: int) -> Life:
    """Withhold water, then give surviving tips 42 steps of good conditions."""
    lush = start(SEEDS[index]).advance(90, 0.81, 0.76, 0.72, 0.72, 0.78)
    return lush.advance(dry, 0).advance(42, 0.89, 0.5, 0.5, 0)


def _fan(draw: ImageDraw.ImageDraw, original: leaves.Blade, moisture: float, guest: bool) -> None:
    # Alternative A. A wide, unrolled sheet with two translucent washes.
    blade = replace(original, breadth=original.breadth * 1.38, twist=0.0)

    def xy(t: float, u: float) -> anatomy.Point:
        x, y = blade.point(t, u)
        return material.SAMPLE * x, material.SAMPLE * y

    def line(u: float) -> list[anatomy.Point]:
        return [xy(i / 24, u) for i in range(25)]

    dye = (49, 146, 181) if guest else (57, 178, 129)
    draw.polygon(line(-1) + line(1)[::-1], (*material.mix((118, 120, 105), dye, moisture), 147))
    for k in (-1, 1):
        tint = (115, 231, 201, 110) if k == blade.face else (21, 103, 116, 132)
        draw.polygon(line(k) + line(0)[::-1], tint)
        draw.line(line(k), (210, 245, 201, 169), material.SAMPLE)
    draw.line(line(0), (215, 254, 214, 177), material.SAMPLE)
    for i in range(6):
        sign = 1 if i % 2 else -1
        curve = [xy(0.15 + 0.09 * i + 0.23 * j / 12, sign * 0.92 * (j / 12) ** 1.43) for j in range(13)]
        draw.line(curve, (215, 254, 214, 122), 1)


def flat(plant: s.Structure, water: float, voice: float = 0.0, wind: bool = False) -> bytes:
    """Two flat washes. Never selected by public code, even on failure."""
    genome = s.genome_from_seed(plant.seed)
    bodies = anatomy.analyse(plant, genome, portrait.share_worker)
    layers = anatomy.project(bodies, water, wind, portrait.share_worker)
    image = composition.Canvas(material.backdrop())
    draw = ImageDraw.Draw(image.surface, "RGBA")
    spread = s.root_spread(voice)
    inks = [composition.pigments(light.field(layer.body, water)) for layer in layers]
    roots.paint(image, layers[0], spread, inks[0].field)
    dyes = [wood.pigments(water, layer.body.passenger) for layer in layers]
    for mark in portrait.arrange(layers, water, portrait.share_worker):
        m, layer = mark.shape, mark.layer
        guest = layer.body.passenger
        if isinstance(m, anatomy.Arm):
            wood.paint_arm(image, m, dyes[guest], spread, inks[guest])
        elif isinstance(m, leaves.Blade):
            _fan(draw, m, water, guest)
        elif isinstance(m, portrait.Crown):
            if m.flower:
                organs.blossom(
                    image, layer, mark.node, render._parch(render._bloom_color(genome), water), 0.0
                )
            if m.fruit:
                organs.head(image, layer, mark.node)
        else:
            wood.paint_base(image, layer, dyes[guest], spread, inks[guest])
    out = io.BytesIO()
    image.surface.resize(SIZE, Image.Resampling.LANCZOS).save(out, format="PNG", compress_level=2)
    return out.getvalue()


def layers(plant: s.Structure, water: float, wind: bool) -> tuple[Image.Image, ...]:
    """Project the original graph and its anatomical reduction in one camera."""
    genotype = s.genome_from_seed(plant.seed)
    view = anatomy.project(anatomy.analyse(plant, genotype), water, wind)
    marks = portrait.arrange(view, water)
    bare = [m for m in marks if m.shape is None or isinstance(m.shape, anatomy.Arm)]
    support = portrait.paint(view, bare, water, 0, (0, 0, 0))
    graph, paths = material.backdrop(), material.backdrop()
    ink, lines = ImageDraw.Draw(graph), ImageDraw.Draw(paths)
    scale = material.SAMPLE
    for layer in view:
        body = layer.body
        dye = "#8bc6f4" if body.passenger else "#9cd6be"
        for node in body.plant.nodes:
            if node.parent_id is not None:
                endpoints = [tuple(scale * c for c in layer.at(k)) for k in (node.parent_id, node.id)]
                tone = "#efa996" if node.state is s.NodeState.DEAD else dye
                ink.line(endpoints, tone, scale)
        for arm in anatomy.branches(layer):
            pts = [(q.x * scale, q.y * scale) for q in anatomy.sections(arm)]
            lines.line(pts, "#efa996" if arm.dead else dye, scale + 1)
        for i, protected in enumerate(body.protected):
            if protected:
                lines.circle((layer.x[i] * scale, layer.y[i] * scale), scale * 1.7, "#f5d485")
        pen = ImageDraw.Draw(support)
        if body.plant.epiphyte:
            pen.circle(layer.at(body.plant.epiphyte.host_node_id), 7, outline="#a3d8ff", width=2)
        for i in body.plant.active_tips:
            pen.circle(layer.at(i), 4, "#ffe08a", "#493e3a")
    return graph.resize(SIZE, Image.Resampling.LANCZOS), paths.resize(SIZE, Image.Resampling.LANCZOS), support
