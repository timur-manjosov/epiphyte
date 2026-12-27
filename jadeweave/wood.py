"""Cross-sectional relief for boughs, twigs, scars and the voice skirt."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from jadeweave.anatomy import Arm, Layer, Section, radius, sections
from jadeweave.material import SAMPLE, Colour, mix, ramp
from structure import NodeState

# Zero is transparent. There are fewer ridges on a thin twig, independent
# of its node count. Each knot gives a normal coordinate and reflected tone.
_BARK = (
    (-1.0, 7),
    (-0.94, 90),
    (-0.85, 172),
    (-0.78, 223),
    (-0.68, 166),
    (-0.55, 142),
    (-0.44, 125),
    (-0.24, 97),
    (-0.10, 124),
    (-0.04, 147),
    (0.03, 71),
    (0.20, 66),
    (0.43, 52),
    (0.56, 35),
    (0.72, 81),
    (0.83, 129),
    (0.94, 21),
)
_TWIG = ((-1.0, 17), (-0.81, 162), (-0.43, 113), (0.06, 49), (0.72, 106))
_DRY = ramp((0, (9, 24, 39)), (71, (52, 83, 78)), (146, (146, 151, 108)), (255, (233, 216, 157)))
_JADE = ramp(
    (0, (6, 24, 41)),
    (56, (13, 69, 76)),
    (107, (39, 132, 125)),
    (153, (95, 182, 156)),
    (195, (164, 223, 174)),
    (230, (222, 242, 188)),
    (255, (243, 245, 206)),
)
_MIST = ramp((0, (10, 22, 44)), (56, (21, 56, 85)), (150, (75, 153, 187)), (255, (200, 232, 231)))
_ASH = ramp(
    (0, (15, 28, 47)),
    (51, (73, 71, 94)),
    (98, (141, 128, 132)),
    (146, (206, 181, 161)),
    (197, (223, 204, 179)),
    (255, (238, 222, 194)),
)


def pigments(water: float, passenger: bool) -> list[Colour]:
    """A wet/dry ramp for living wood. Scars use their own fixed palette."""
    dye = _MIST if passenger else _JADE
    return [mix(a, b, water) for a, b in zip(_DRY, dye, strict=True)]


def _foot(start: Section) -> list[Section]:
    # The cross section closes in a short skewed cap below the first node.
    x, y, nx, ny, r = start.x, start.y, start.nx, start.ny, start.radius
    return [
        Section(
            x - r * t * (ny + 0.21 * t * nx),
            y + r * t * (nx - 0.21 * t * ny),
            nx,
            ny,
            r * math.sqrt(1 - t * t) * (1 - 0.22 * t),
        )
        for t in (1, 0.97, 0.86, 0.68, 0.47, 0.24)
    ]


def _paint(
    image: Image.Image,
    cross: list[Section],
    light: float,
    phase: float,
    pigment: list[Colour],
    base: bool,
    spread: float,
    lateral: bool = False,
) -> None:
    wide = max(q.radius for q in cross)
    reach = 2 if not base else 2 + round(wide * SAMPLE * 1.3)
    left = math.floor(min(q.x - q.radius for q in cross) * SAMPLE) - reach - 5
    top = math.floor(min(q.y - q.radius for q in cross) * SAMPLE) - reach - 5
    w = math.ceil(max(q.x + q.radius for q in cross) * SAMPLE) + reach + 6 - left
    h = math.ceil(max(q.y + q.radius for q in cross) * SAMPLE) + reach + 6 - top
    # A two-pixel twig has room for only one light-facing rib. Subsample
    # its scalar relief locally so fractional shifts do not break that rib.
    fine = 2 if wide <= 3.2 and max(w, h) > 40 else 1
    field = Image.new("L", (w * fine, h * fine))
    draw = ImageDraw.Draw(field)
    if base:
        cross = _foot(cross[0]) + cross
    ridges = []
    distance = 0.0
    for i, q in enumerate(cross):
        if i:
            distance += math.hypot(q.x - cross[i - 1].x, q.y - cross[i - 1].y)
        if base:
            gain = 0.65 + 0.35 * min(1.0, distance / (wide * 4))
            # A hint affects only the cap. A full spread reaches into
            # the lower stem and widens it by about six pixels.
            reach_up = wide + 38 * spread
            r = q.radius * gain * (1 + spread * 0.28 * max(0, 1 - distance / reach_up))
        elif lateral:
            # Slip the base of a new branch into the parent bark.
            seam = max(0.18, min(0.7, 1.25 / q.radius))
            r = q.radius * (seam + (1 - seam) * min(1.0, distance / (q.radius * 2.7 + 1)))
        else:
            r = q.radius
        pleat = 0.32 * math.sin(phase + distance / 58) + 0.14 * math.sin(distance / 28)
        ridges.append(
            (
                (q.x * SAMPLE - left) * fine,
                (q.y * SAMPLE - top) * fine,
                q.nx * r * SAMPLE * fine,
                q.ny * r * SAMPLE * fine,
                pleat,
            )
        )

    def contour(u: float) -> list[tuple[float, float]]:
        # Shift the ridges within each contour. The endpoints stay fixed.
        f = 1 - u * u
        return [(x + dx * (u + p * f), y + dy * (u + p * f)) for x, y, dx, dy, p in ridges]

    # Back the strip with its centre. Very sharp reversals can cancel
    # polygons under the even/odd fill rule, but never erase this lane.
    draw.line([(v[0], v[1]) for v in ridges], round(light * 82), width=SAMPLE * fine)
    last = contour(1.0)[::-1]
    for u, level in _BARK if wide > 3.2 else _TWIG:
        draw.polygon(contour(u) + last, round(light * level))
    if fine > 1:
        field = field.resize((w, h), Image.Resampling.BICUBIC)
    elif wide > 1.25:
        field = field.filter(ImageFilter.GaussianBlur(min(1.65, wide * 0.26)))
    if wide > 3.2 and distance > 14:
        # Longitudinal fibres turn with the ridges. They catch the
        # ambient colour in narrow arcs, not beyond the limb.
        draw = ImageDraw.Draw(field)
        for u, level in ((-0.73, 226), (-0.20, 156), (0.03, 170), (0.75, 174)):
            curve = contour(u)
            draw.line(curve, min(255, round(level * light)), 1)
        if wide > 7:
            for i, (x, y, dx, dy, p) in enumerate(ridges):
                f = 0.56 * math.sin(i * 0.081 + phase) + p * 0.74
                draw.point((x + dx * f, y + dy * f), min(255, round(155 * light)))
    channels = [v for band in zip(*pigment, strict=True) for v in band]
    alpha = [min(243, i * 7) for i in range(256)]
    patch = field.point(channels + alpha, "RGBA")
    if lateral and wide > 1.5 and distance > 3 and pigment is not _ASH:
        # A local sleeve lets the bark of the supporting limb show
        # through a young lateral. Never fade a scar into its parent.
        joint = round(cross[0].x * SAMPLE) - left, round(cross[0].y * SAMPLE) - top
        sleeve = Image.new("L", (w, h), 255)
        mask = ImageDraw.Draw(sleeve)
        size = min(wide * 1.65, distance * 0.5) * SAMPLE
        for i in range(12, 0, -1):
            mask.circle(joint, size * i / 12, 91 + i * 13)
        patch.putalpha(ImageChops.multiply(patch.getchannel("A"), sleeve))
    image.paste(patch, (left, top), patch)


def paint_arm(image: Image.Image, arm: Arm, dye: list[Colour], spread: float) -> None:
    """Lay a single run into the scene, using existing chronology for patina."""
    layer = arm.layer
    body = layer.body
    nodes = body.plant.nodes
    step = body.plant.step_count
    # Older limbs are deeper in tone. No death date is inferred.
    age = step - (nodes[arm.ids[1]].birth_step + nodes[arm.end].birth_step) / 2
    light = 0.91 + 0.13 * arm.depth + 0.10 / (1 + age / 80)
    phase = body.stream("grain", arm.ids[1]).uniform(0, math.tau)
    first = nodes[arm.ids[0]]
    base = arm.ids[1] == 1 and arm.dead == (first.state is NodeState.DEAD)
    lateral = first.order != nodes[arm.ids[1]].order
    _paint(
        image,
        sections(arm),
        light,
        phase,
        _ASH if arm.dead else dye,
        base,
        0 if body.passenger else spread,
        lateral,
    )


def paint_base(image: Image.Image, layer: Layer, dye: list[Colour], spread: float) -> None:
    """Close a lone, collapsed or differently coloured root in its own material."""
    body = layer.body
    nodes = body.plant.nodes
    dead = nodes[0].state is NodeState.DEAD
    r = radius(layer, body.ends[0])
    x, y = layer.at(0)
    if len(nodes) > 1:
        different = dead != (nodes[1].state is NodeState.DEAD)
        if not different and math.hypot(layer.x[1] - x, layer.y[1] - y) > 0.6 * r:
            return
        r *= 0.73
    if body.passenger:
        r = min(3.0, r)
    cross = [
        Section(x + 0.2 * r * t * t, y - r * t, 1, 0, r * math.sqrt(1 - t * t))
        for t in (0, 0.2, 0.4, 0.6, 0.8, 0.93, 0.98, 1)
    ]
    _paint(image, cross, 1, 0, _ASH if dead else dye, True, 0 if body.passenger else spread)


def roots(image: Image.Image, layer: Layer, spread: float) -> None:
    """Six short, non-emissive root shadows at the host's foot, as in Nord."""
    if spread <= 0 or len(layer.x) <= 1:
        return
    rng = random.Random(f"root:{layer.body.plant.seed}")
    x, y = layer.at(0)
    limit = min(46, x - 5, image.width / SAMPLE - x - 5)
    width = radius(layer, layer.body.ends[0]) * 0.45
    draw = ImageDraw.Draw(image, "RGBA")
    for index in range(6):
        angle = math.radians(90 + (index * 0.4 - 1) * 54 * rng.uniform(0.75, 1.0))
        length = limit * spread * rng.uniform(0.6, 1)
        r = width * rng.uniform(0.5, 1.0) * math.sqrt(spread)
        curl = 0.2 * rng.uniform(-1, 1)
        dx, dy = math.cos(angle), math.sin(angle)
        left = []
        right = []
        for j in range(17):
            t = j / 16
            u = length * t * (dx + curl * t + 0.09 * math.sin(math.tau * t))
            v = length * t * dy
            w = r * (1 - t)
            left.append(((x + u - w * dy) * SAMPLE, (y + v + w * dx) * SAMPLE))
            right.append(((x + u + w * dy) * SAMPLE, (y + v - w * dx) * SAMPLE))
        draw.polygon(left + right[::-1], (10, 32, 45, round(197 * spread)))
        draw.line(left, (132, 164, 144, round(152 * spread)), SAMPLE)
