"""One disposable, ordered scene per grown portrait. No biological writes."""

from __future__ import annotations

import io
import math
import time
import zlib
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from PIL import Image

import structure
from jadeweave import anatomy, composition, foliage, leaves, light, material, organs, roots, wood
from jadeweave.anatomy import Arm, Layer
from jadeweave.leaves import Blade
from jadeweave.material import Colour
from structure import Genome, Structure

LeafPainter = Callable[[composition.Canvas, Blade, list[bytes], composition.Ink, int], None]


@dataclass(frozen=True, slots=True)
class Crown:
    """Optional reproductive organs sharing a living tip."""

    flower: bool
    fruit: bool


@dataclass(frozen=True, slots=True)
class Mark:
    """One primitive at a stable depth. A null shape denotes the basal closure."""

    layer: Layer
    node: int
    slot: int
    depth: float
    shape: Arm | Blade | Crown | None

    def key(self) -> tuple[int, bool, int, int]:
        """Resolve near ties by role, birth order and organ slot."""
        return round(self.depth * 4096), self.layer.body.passenger, self.node, self.slot


def arrange(layers: list[Layer], water: float, pause: anatomy.Checkpoint = None) -> list[Mark]:
    """Place limbs, then local organs at the depth of their supporting limb."""
    marks = []
    anchor = 0.0
    for layer in layers:
        body = layer.body
        plant = body.plant
        depths = {0: anchor}
        marks.append(Mark(layer, 0, -2, anchor, None))
        for arm in anatomy.branches(layer, anchor, pause):
            marks.append(Mark(layer, arm.ids[1], -1, arm.depth, arm))
            depths[arm.end] = arm.depth
            if plant.epiphyte and plant.epiphyte.host_node_id in arm.ids[1:]:
                anchor = arm.depth
        if plant.epiphyte:
            anchor += 0.26
        count = leaves.count(body.genome, water) if plant.active_tips else 0
        for node in plant.active_tips:
            depth = depths[node]
            pose = leaves.posture(layer, node) if count else None
            for k in range(count):
                blade = leaves.blade(layer, node, k, water, depth, pose)
                marks.append(Mark(layer, node, k, blade.depth + 0.18, blade))
            if not body.passenger:
                top = Crown(leaves.flower(plant, water, node), leaves.fruit(plant, node))
                if top.flower or top.fruit:
                    marks.append(Mark(layer, node, len(leaves.FAN), depth + 0.46, top))
    marks.sort(key=Mark.key)
    return marks


def paint(layers: list[Layer], marks: list[Mark], water: float, spread: float, bloom: Colour) -> Image.Image:
    """Resolve visible sources before scattering them into the room."""
    image = composition.Canvas(material.backdrop())
    expose(image, layers, marks, water, spread, bloom)
    return image.finish()


def expose(
    image: composition.Canvas,
    layers: list[Layer],
    marks: list[Mark],
    water: float,
    spread: float,
    bloom: Colour,
    leaf: LeafPainter | None = None,
    bough: wood.Profile | None = None,
    root_limit: float = roots.FULL,
) -> None:
    """Keep 1.4's neutral exposure replayable with its own intrinsic sampler."""
    paint = foliage.paint_leaf if leaf is None else leaf
    limb = wood.paint_arm if bough is None else partial(wood.paint_arm, medium=bough)
    inks = [composition.pigments(light.field(layer.body, water, share_worker)) for layer in layers]
    roots.paint(image, layers[0], spread, inks[0].field, root_limit)
    bark = [wood.pigments(water, layer.body.passenger) for layer in layers]
    dyes: dict[bool, list[bytes]] = {}
    for mark in marks:
        layer = mark.layer
        role = layer.body.passenger
        ink = inks[role]
        shape = mark.shape
        if isinstance(shape, Arm):
            limb(image, shape, bark[role], spread, ink)
        elif isinstance(shape, Blade):
            if role not in dyes:
                dyes[role] = foliage.membranes(layer.body.genome.bloom_hue, water, role)
            paint(image, shape, dyes[role], ink, mark.node)
        elif isinstance(shape, Crown):
            if shape.flower:
                organs.blossom(image, layer, mark.node, bloom, ink.field.blossom(mark.node))
            if shape.fruit:
                organs.head(image, layer, mark.node)
        else:
            wood.paint_base(image, layer, bark[role], spread, ink)


def share_worker() -> None:
    """Release the GIL briefly without reading time or changing global scheduling."""
    time.sleep(0)


def readings(moisture: float, voice: float) -> tuple[float, float]:
    """Keep exact water and derived spread identical for painting and cache keys."""
    # Check before either clamp. min(1.0, NaN) silently gives full strength.
    if not math.isfinite(moisture) or not math.isfinite(voice):
        raise ValueError("Expected finite portrait readings")
    return moisture, structure.root_spread(voice)


def portrait(
    plant: Structure, moisture: float, genome: Genome, voice: float, wind: bool, bloom: Colour
) -> io.BytesIO:
    """Return one lossless, rewound RGB portrait of a validated grown organism."""
    water, spread = readings(moisture, voice)
    water = max(0.0, min(1.0, water))
    bodies = anatomy.analyse(plant, genome, share_worker)
    layers = anatomy.project(bodies, water, wind, share_worker)
    marks = arrange(layers, water, share_worker)
    image = paint(layers, marks, water, spread, bloom)
    buffer = io.BytesIO()
    # The filtered rows have long runs of near-flat colour. Restrict
    # deflate to distance one for these portraits only.
    image.save(buffer, format="PNG", compress_level=1, compress_type=zlib.Z_RLE)
    buffer.seek(0)
    return buffer
