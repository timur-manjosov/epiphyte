"""A small, transient skirt of aerial fibres on the host's projected base."""

from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image, ImageDraw

from jadeweave import SIZE
from jadeweave.anatomy import Layer, Point, radius
from jadeweave.composition import Canvas
from jadeweave.light import Field
from jadeweave.material import SAMPLE, mix
from structure import NodeState

_ALPHA = 247
FULL = SIZE[1]


@dataclass(frozen=True, slots=True)
class Fibre:
    """One taper, in final pixels. A lateral shares a point with its parent."""

    path: tuple[Point, ...]
    thickness: float
    opacity: float

    def width(self, t: float) -> float:
        """Horizontal width on the monotone descent, down to a hairline."""
        return self.thickness * math.pow(1 - t, 1.59)


def fibres(layer: Layer, spread: float, limit: float = FULL) -> list[Fibre]:
    """Scale fixed individual curves within the room below the existing cap."""
    if spread <= 0 or layer.body.passenger or len(layer.x) < 2:
        return []
    gain = spread**0.42
    # Even the thickest fibre would round to zero opacity. In particular,
    # one ulp above the voice threshold all curve samples coincide.
    if round(_ALPHA * gain) == 0:
        return []
    x, y = layer.at(0)
    # At full extension |lean| + curl + lateral offset < 1.6.
    # Reserve 14 pixels on each side and 17 below for tips and filtering.
    width = min(64, (min(x, SIZE[0] - x) - 14) / 1.6) * spread**0.79
    if not math.isfinite(limit) or limit <= y:
        raise ValueError("No room for aerial roots")
    # Preserve the neutral plate's original envelope. When the pool is
    # closer, draw in the fan half as quickly (in relative terms) as
    # its reach. Both dimensions still follow the same spread curves.
    maximum = min(132, SIZE[1] - y - 17)
    room = min(maximum, limit - y)
    width *= math.sqrt(room / maximum)
    depth = room * spread**0.86
    heft = radius(layer, layer.body.ends[0]) * 0.49 * math.sqrt(spread)
    result = []
    # Paint the outer threads first. No additional biological nodes.
    for index, direction in enumerate((-1, 1, 0.66, -0.65, -0.32, 0.34, 0)):
        rng = layer.body.stream("lumenflow:root", index)
        lean = direction * rng.uniform(0.82, 1.03) + rng.uniform(-0.06, 0.06)
        reach = depth * (1 - 0.34 * abs(direction)) * rng.uniform(0.83, 1)
        bend = rng.uniform(0.094, 0.156)
        phase = rng.uniform(0, math.tau)
        arc = rng.uniform(1.05, 1.77)
        path = []
        for j in range(33):
            t = j / 32
            turn = (1 - (1 - t) ** 2.85) * (0.44 + 0.56 * t)
            curl = bend * t**0.77 * math.sin(phase + math.tau * arc * t)
            path.append((x + width * (lean * turn + curl), y + reach * t))
        k = rng.randint(8, 19)
        u, v = path[k]
        length = (y + depth - v) * rng.uniform(0.34, 0.70)
        sign = -1 if rng.random() < 0.5 else 1
        drift = sign * rng.uniform(0.12, 0.245)
        # A cubic leaves along the local tangent. Its first handle fits
        # an ellipse of radii width/4 and length/3. All four controls
        # stay within 0.31 widths and have strictly increasing heights.
        dx = path[k + 1][0] - path[k - 1][0]
        dy = path[k + 1][1] - path[k - 1][1]
        step = 1 / math.hypot(4 * dx / width, 3 * dy / length)
        bow = drift + 0.065 * math.cos(phase + 2)
        twin = []
        for j in range(17):
            t = j / 16
            a = 3 * t * (1 - t) ** 2 * step
            b = 3 * t * t * (1 - t)
            twin.append(
                (
                    u + a * dx + width * (b * bow + t**3 * drift),
                    v + a * dy + length * (b * (2 / 3) + t**3),
                )
            )
        weight = heft * (1 - 0.34 * abs(direction)) * rng.uniform(0.85, 1.0)
        result.append(Fibre(tuple(twin), weight * 0.25, gain * 0.64))
        result.append(Fibre(tuple(path), weight, gain * rng.uniform(0.85, 1.0)))
    return result


def paint(image: Canvas, layer: Layer, spread: float, field: Field, limit: float = FULL) -> None:
    """Lay the whole root fan behind the body. Its cap can occult the light."""
    paths = fibres(layer, spread, limit)
    if not paths:
        return
    power = field.root()
    dead = layer.body.plant.nodes[0].state is NodeState.DEAD
    shade = (70, 92, 115) if dead else mix((111, 105, 73), (57, 134, 135), field.power)
    gleam = (183, 202, 214) if dead else mix((203, 199, 151), (139, 218, 180), field.power)
    for fibre in paths:
        # Deposit each fibre in turn. Drawing the whole fan into a single
        # RGBA tile would punch transparent holes at crossing tips.
        points = fibre.path
        left = math.floor((min(x for x, _ in points) - 9) * SAMPLE)
        top = math.floor((min(y for _, y in points) - 9) * SAMPLE)
        w = math.ceil((max(x for x, _ in points) + 9) * SAMPLE) - left
        h = math.ceil((max(y for _, y in points) + 9) * SAMPLE) - top
        patch = Image.new("RGBA", (w, h))
        colour = ImageDraw.Draw(patch)
        source = Image.new("RGB", (w, h)) if power else None
        rays = ImageDraw.Draw(source) if source is not None else None
        last = None
        for j, (x, y) in enumerate(fibre.path):
            t = j / (len(fibre.path) - 1)
            width = SAMPLE * fibre.width(t)
            x, y = x * SAMPLE - left, y * SAMPLE - top
            section = (
                (x - 0.68 * width, y),
                (x + 0.32 * width, y),
                (x - 0.34 * width, y),
                (x + 0.21 * width, y),
            )
            if last:
                alpha = round(_ALPHA * fibre.opacity * (1 - t) ** 0.52)
                quad = [last[0], last[1], section[1], section[0]]
                lane = [last[2], last[3], section[3], section[2]]
                colour.polygon(quad, (*shade, alpha))
                colour.polygon(lane, (*gleam, alpha))
                if rays:
                    a = power * (1 - t) ** 1.2 * (0.42 + 0.58 * math.sin(math.pi * min(0.5, t * 1.65)))
                    rays.polygon(quad, (round(85 * a), round(166 * a), round(131 * a)))
                    rays.polygon(lane, (round(255 * a), round(223 * a), round(119 * a)))
            last = section
        image.deposit(patch, (left, top), source)
