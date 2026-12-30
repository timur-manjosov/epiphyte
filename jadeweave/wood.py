"""Cross-sectional relief for boughs, twigs, scars and inner vessels."""

from __future__ import annotations

import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from jadeweave.anatomy import STRAIGHT, Arm, Layer, Section, radius, sections
from jadeweave.composition import Canvas, Ink, radiance
from jadeweave.material import SAMPLE, mix, pigment, ramp, tint
from structure import NodeState

# Zero is transparent. There are fewer ridges on a thin twig, independent
# of its node count. Each knot gives a normal coordinate and reflected tone.
Profile = tuple[tuple[float, int], ...]
_BARK: Profile = (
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
# Area means of runs [0:1], [1:4], [4:7], [7:10], [10:14],
# [14:16], [16:17] on the unpleated cross section. Retain both banks.
BOUGH: Profile = ((-1.0, 7), (-0.94, 163), (-0.68, 141), (-0.24, 116), (0.03, 57), (0.72, 105), (0.94, 21))
_TWIG = ((-1.0, 17), (-0.81, 162), (-0.43, 113), (0.06, 49), (0.72, 106))
_DRY = ramp((0, (9, 24, 39)), (71, (52, 83, 78)), (146, (146, 151, 108)), (255, (233, 216, 157)))
_JADE = ramp(
    (0, (6, 24, 41)),
    (56, (11, 55, 65)),
    (107, (28, 102, 101)),
    (153, (71, 155, 134)),
    (195, (123, 201, 164)),
    (230, (191, 224, 172)),
    (255, (243, 245, 206)),
)
_MIST = ramp((0, (10, 22, 44)), (56, (21, 56, 85)), (150, (75, 153, 187)), (255, (200, 232, 231)))
_OPACITY = [min(243, i * 7) for i in range(256)]
_SILVER = pigment(
    ramp(
        (0, (12, 26, 43)),
        (43, (39, 61, 80)),
        (82, (79, 104, 126)),
        (117, (135, 157, 176)),
        (167, (187, 200, 214)),
        (205, (212, 223, 226)),
        (255, (243, 244, 241)),
    ),
    [min(255, i * 10) for i in range(256)],
)


def pigments(water: float, passenger: bool) -> bytes:
    """A wet/dry ramp for living wood. Scars use their own fixed palette."""
    dye = _MIST if passenger else _JADE
    return pigment([mix(a, b, water) for a, b in zip(_DRY, dye, strict=True)], _OPACITY)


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


def _vessel(
    cross: list[Section],
    ridges: list[tuple[float, float, float, float, float]],
    ink: Ink,
    size: tuple[int, int],
    fine: int,
    gain: float,
    cut: bool,
) -> Image.Image:
    """Follow the pleated inner bank of the very same sampled surface.

    On a run, omitted nodes have exactly one child of the same material.
    Only a protected fork or material change can alter upstream support.
    Use the distal owner, never the light value of the shared parent.
    """
    w, h = size
    mask = Image.new("L", (w * fine, h * fine))
    draw = ImageDraw.Draw(mask)
    points = []
    levels = ink.field.support
    power = 255 * ink.field.power * min(1.0, gain)
    # Bundle consecutive sections of equal power and apparent width.
    # This keeps line calls proportional to visible changes on a long twig.
    group = None
    for q, (x, y, dx, dy, p) in zip(cross, ridges, strict=True):
        radius_px = math.hypot(dx, dy)
        width = min(4.05 * fine, 0.35 * radius_px)
        value = round(power * levels[q.owner] ** 0.83 * (1 - round(p * p * 22) / 12) * min(1.0, 0.32 + width))
        style = value, max(1, round(width))
        if group is not None and style != group:
            if len(points) > 1:
                draw.line(points, *group)
            points = points[-1:]
        group = style
        points.append((x + 0.78 * p * dx, y + 0.78 * p * dy))
    if group and len(points) > 1:
        draw.line(points, *group)
    if cut:
        # A living run can start on a dead parent in an older, valid graph.
        # Leave the actual junction dark even when its centre is degenerate.
        x, y = ridges[0][:2]
        draw.circle((x, y), max(1.0, cross[0].radius * SAMPLE) * fine, 0)
    if fine > 1:
        mask = mask.resize(size, Image.Resampling.BOX)
    return radiance(mask, ink.wood)


def _paint(
    image: Canvas,
    cross: list[Section],
    light: float,
    phase: float,
    dye: bytes,
    ink: Ink,
    base: bool,
    spread: float,
    lateral: bool = False,
    dead: bool = False,
    cut: bool = False,
    medium: Profile = _BARK,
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
    # The finest unpleated band is 0.06 radii wide. Below one working
    # sample, group its neighbours before applying the very same pleat.
    profile = _BARK if wide >= 1 / (0.06 * SAMPLE) else medium
    for u, level in profile if wide > 3.2 else _TWIG:
        draw.polygon(contour(u) + last, round(light * level))
    if fine > 1:
        field = field.resize((w, h), Image.Resampling.BICUBIC)
    elif wide > 1.25:
        field = field.filter(ImageFilter.BoxBlur(min(2.35, wide * 0.33)))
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
    patch = tint(field, dye)
    if base and spread and not dead:
        # Reveal the strands through the very end of a living basal cap.
        sleeve = Image.new("L", (w, h), 255)
        brush = ImageDraw.Draw(sleeve)
        for k in range(10, 0, -1):
            brush.circle(
                (ridges[0][0] / fine, ridges[0][1] / fine),
                wide * SAMPLE * 1.3 * k / 10,
                255 - round(163 * spread * (1 - k / 11)),
            )
        patch.putalpha(ImageChops.multiply(patch.getchannel("A"), sleeve))
    if lateral and wide > 1.5 and distance > 3 and not dead:
        # A local sleeve lets the bark of the supporting limb show
        # through a young lateral. Never fade a scar into its parent.
        joint = round(cross[0].x * SAMPLE) - left, round(cross[0].y * SAMPLE) - top
        sleeve = Image.new("L", (w, h), 255)
        mask = ImageDraw.Draw(sleeve)
        size = min(wide * 1.65, distance * 0.5) * SAMPLE
        for i in range(12, 0, -1):
            mask.circle(joint, size * i / 12, 91 + i * 13)
        patch.putalpha(ImageChops.multiply(patch.getchannel("A"), sleeve))
    source = None
    if not dead and ink.field.power:
        source = _vessel(cross, ridges, ink, (w, h), fine, light, cut)
    image.organ("wood", patch, (left, top), source)


def _samples(arm: Arm) -> Arm:
    """Keep the original run intact. Pair only unresolved straight chords for ink."""
    ids, layer = arm.ids, arm.layer
    if len(ids) < 5:
        return arm
    x, y = layer.x, layer.y
    protect = layer.body.protected
    # Never skip two consecutive samples or shift parity when one chord
    # changes. Retain the first and last edges and neighbours of all
    # junctions, material boundaries and the epiphyte attachment.
    kept: list[int] = []
    start = 0
    for j in range(2, len(ids) - 2, 2):
        a, b, c = ids[j - 1], ids[j], ids[j + 1]
        if protect[a] or protect[b] or protect[c]:
            continue
        dx, dy = x[c] - x[a], y[c] - y[a]
        length2 = dx * dx + dy * dy
        if not length2 or math.hypot(dx, dy) >= STRAIGHT:
            continue
        # b must land in the middle half, less than 1/32 projected
        # pixel from ac. Neither old chord nor ac can become a cubic.
        u, v = x[b] - x[a], y[b] - y[a]
        along = u * dx + v * dy
        area = u * dy - v * dx
        if length2 * 0.25 < along < length2 * 0.75 and area * area < length2 / 1024:
            kept.extend(ids[start:j])
            start = j + 1
    if not start:
        return arm
    kept.extend(ids[start:])
    return Arm(layer, tuple(kept), arm.depth, arm.dead)


def paint_arm(
    image: Canvas, arm: Arm, dye: bytes, spread: float, ink: Ink, *, medium: Profile = _BARK
) -> None:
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
        sections(arm if medium is _BARK else _samples(arm)),
        light,
        phase,
        _SILVER if arm.dead else dye,
        ink,
        base,
        0 if body.passenger else spread,
        lateral,
        arm.dead,
        first.state is NodeState.DEAD and not arm.dead,
        medium=medium,
    )


def paint_base(image: Canvas, layer: Layer, dye: bytes, spread: float, ink: Ink) -> None:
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
    _paint(
        image, cross, 1, 0, _SILVER if dead else dye, ink, True, 0 if body.passenger else spread, dead=dead
    )
