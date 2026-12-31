"""An orthographic camera and disjoint edge runs over the immutable body.

All distances after projection are final pixels. A branch owns a consecutive
chain of edges, including its initial attachment but sharing no edge with
any other branch. No derived value ever goes back into a Structure.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, field

import structure
from structure import Genome, NodeState, Structure

Point = tuple[float, float]
Checkpoint = Callable[[], None] | None
# The painter may relinquish a worker's GIL between chunks of Python work.
# Geometry has no clock, scheduler or worker dependency.
CHUNK = 1024
MAX_SWAY = 4.0
MAX_SAG = 58.0
# A camera may enlarge an internode this far. Larger bodies share the
# remaining frame with the wet leaf envelope and the possible basal skirt.
MAX_PITCH = 148.0
SPAN_X, SPAN_Y = 420.0, 448.0
CENTRE = (240.0, 276.0)
TOLERANCE = 0.45
STRAIGHT = 1.5  # first chord length in pixels that needs a sampled cubic
TERMINAL = -2  # -1 means children, but none in the same material run


@dataclass(frozen=True, slots=True)
class Bounds:
    """Unscaled extrema in the common graph coordinates."""

    left: float
    right: float
    low: float
    high: float


@dataclass(frozen=True, slots=True, weakref_slot=True)
class Body:
    """Unprojected anatomy in original node order. Each view owns a separate Layer."""

    plant: Structure
    genome: Genome
    passenger: bool
    x: tuple[float, ...]
    y: tuple[float, ...]
    ends: tuple[int, ...]
    continuation: tuple[int, ...]
    protected: bytes
    skeleton: Bounds
    terminals: Bounds

    def stream(self, domain: str, i: int) -> random.Random:
        """A separate stable stream per role, plant, decision and node."""
        return random.Random(f"jadeweave:1:{int(self.passenger)}:{self.plant.seed}:{domain}:{i}")


def _offset(value: float, base: float) -> float:
    # Two origins plus the range of their sum must fit in binary64, even
    # for opposing DBL_MAX coordinates. Subtract integer origins exactly.
    if type(value) is int and type(base) is int:
        return (value - base) / 8
    return value * 0.125 - base * 0.125


def _analyse(plant: Structure, genome: Genome, anchor: Point | None, pause: Checkpoint) -> Body:
    nodes = plant.nodes
    n = len(nodes)
    ox, oy = anchor or (0.0, 0.0)
    base = nodes[0]
    x = [0.0] * n
    y = [0.0] * n
    ends = [0] * n
    continuation = [TERMINAL] * n
    keep = bytearray(n)
    keep[0] = 1
    if plant.epiphyte:
        keep[plant.epiphyte.host_node_id] = 1
    # A float origin always takes the scaled subtraction. For integer
    # origins keep _offset's exact difference, even beyond 2**53.
    real = type(base.x) is float and type(base.y) is float
    if real:
        bx, by = base.x * 0.125, base.y * 0.125
    dead = NodeState.DEAD
    left = lower = tip_left = tip_low = math.inf
    right = upper = tip_right = tip_high = -math.inf
    for node in reversed(nodes):
        i, parent = node.id, node.parent_id
        if pause and i and i % CHUNK == 0:
            pause()
        if real:
            px = ox + (node.x * 0.125 - bx)
            py = oy + (node.y * 0.125 - by)
        else:
            px = ox + _offset(node.x, base.x)
            py = oy + _offset(node.y, base.y)
        x[i], y[i] = px, py
        # Reverse order and inclusive ties preserve the first extremum,
        # including its sign at zero. Child counts already identify all
        # terminals, including dead ends and the last edge of a guest.
        if px <= left:
            left = px
        if px >= right:
            right = px
        if py <= lower:
            lower = py
        if py >= upper:
            upper = py
        if not ends[i]:
            if px <= tip_left:
                tip_left = px
            if px >= tip_right:
                tip_right = px
            if py <= tip_low:
                tip_low = py
            if py >= tip_high:
                tip_high = py
            ends[i] = 1
            keep[i] = 1
        if parent is None:
            continue
        if ends[parent]:
            keep[parent] = 1
        else:
            continuation[parent] = -1
        ends[parent] += ends[i]
        stem = nodes[parent]
        if (node.state is dead) != (stem.state is dead):
            keep[i] = keep[parent] = 1
        elif node.order == stem.order:
            # First eligible child in birth order. Later insertions on
            # this limb cannot reshuffle an existing continuation.
            continuation[parent] = i
    return Body(
        plant,
        genome,
        anchor is not None,
        tuple(x),
        tuple(y),
        tuple(ends),
        tuple(continuation),
        bytes(keep),
        Bounds(left, right, lower, upper),
        Bounds(tip_left, tip_right, tip_low, tip_high),
    )


def analyse(plant: Structure, genome: Genome, pause: Checkpoint = None) -> list[Body]:
    """Read the validated, ordered tree and its optional locally rooted guest."""
    main = _analyse(plant, genome, None, pause)
    if plant.epiphyte is None:
        return [main]
    host = plant.epiphyte.host_node_id
    guest = _analyse(
        plant.epiphyte.structure, structure.epiphyte_genome(plant.seed), (main.x[host], main.y[host]), pause
    )
    return [main, guest]


def blade_length(genome: Genome, pitch: float) -> float:
    """Maximum length of a wet blade at this camera scale, in final pixels."""
    # Slightly compress the upper end of the inherited size range. Even
    # the densest fans retain negative space. Small guest blades keep
    # their full biological size reduction.
    size = genome.leaf_size / (1 + 0.40 * max(0.0, genome.leaf_size - 0.8))
    return (78 + 1.09 * pitch) * size


def _fit(bodies: list[Body]) -> float:
    width = max(b.skeleton.right for b in bodies) - min(b.skeleton.left for b in bodies)
    height = max(b.skeleton.high for b in bodies) - min(b.skeleton.low for b in bodies)
    unit = bodies[0].genome.internode_length / 8
    # The wet crown gets the same space across leaf-count thresholds.
    # A smooth optical limit avoids blowing up the first internode.
    return 1 / math.hypot(unit / MAX_PITCH, max(width / SPAN_X, height / SPAN_Y))


@dataclass(frozen=True, slots=True)
class Envelope:
    """Wet terminal reserve about CENTRE and the basal anchor before posture."""

    width: float
    height: float
    base: Point


@dataclass(slots=True)
class Layer:
    """A projected body. Positions refer to node centres, including the host."""

    body: Body
    x: list[float]
    y: list[float]
    pitch: float
    length: float
    distal: list[float]
    envelope: Envelope = field(init=False)

    def at(self, i: int) -> Point:
        """Position in output pixels, y down."""
        return self.x[i], self.y[i]


def project(bodies: list[Body], water: float, wind: bool, pause: Checkpoint = None) -> list[Layer]:
    """Fit the whole skeleton with a common, monotone drought and wind map."""
    scale = _fit(bodies)
    upper = max(b.skeleton.high for b in bodies) * scale
    left = right = top = bottom = 0.0
    layers = []
    for body in bodies:
        pitch = scale * body.genome.internode_length / 8
        length = blade_length(body.genome, pitch)
        # Multiplication by a positive scale preserves extrema. Read
        # those directly and form the scaled coordinates just once,
        # during the interruptible projection below.
        whole, tips = body.skeleton, body.terminals
        # Reserve the same breathing room after a terminal dies. A change
        # of state must not zoom or recrop an old skeleton.
        reach = length * 1.1
        left = min(left, whole.left * scale, tips.left * scale - reach)
        right = max(right, whole.right * scale, tips.right * scale + reach)
        top = min(top, -whole.high * scale, -tips.high * scale - reach)
        bottom = max(bottom, -whole.low * scale, -tips.low * scale + 0.65 * reach)
        n = len(body.x)
        layers.append(Layer(body, [0.0] * n, [0.0] * n, pitch, length, [0.0] * n))
    factor = min(1.0, SPAN_X / max(1.0, right - left), SPAN_Y / max(1.0, bottom - top))
    sag = min(MAX_SAG, 0.21 * upper * factor) * (1 - water)
    cx = CENTRE[0] - factor * (left + right) * 0.5
    cy = CENTRE[1] - factor * (top + bottom) * 0.5
    envelope = Envelope((right - left) * factor, (bottom - top) * factor, (cx, cy))
    # Settle the very first bare axis closer to the centre as leaves fall.
    bare = not any(b.plant.active_tips for b in bodies)
    settle = 1.0 if bare else max(0.0, 1 - water * 3)
    cy += min(0.0, CENTRE[1] + upper * factor / 2 - cy) * settle
    sway = (MAX_SWAY if bodies[0].plant.seed % 2 == 0 else -MAX_SWAY) if wind else 0.0
    for layer in layers:
        layer.envelope = envelope
        layer.pitch *= factor
        layer.length *= factor
        x, y, distal = layer.x, layer.y, layer.distal
        raw = layer.body.x
        for i, value in enumerate(layer.body.y):
            if pause and i and i % CHUNK == 0:
                pause()
            v = -value * scale
            h = -v / upper if v < 0 and upper > 1e-9 else 0.0
            x[i] = cx + raw[i] * scale * factor + sway * h * h
            y[i] = cy + factor * v + sag * h**1.25
        # Distance to the farthest terminal. A tiny continuation beside
        # a long lateral or a scar cannot pinch the supporting fork.
        for node in reversed(layer.body.plant.nodes):
            j = node.parent_id
            if j is not None:
                i = node.id
                if pause and i % CHUNK == 0:
                    pause()
                length = math.hypot(x[i] - x[j], y[i] - y[j]) + distal[i]
                if length > distal[j]:
                    distal[j] = length
    return layers


@dataclass(frozen=True, slots=True)
class Arm:
    """One material and depth run, starting at an existing node."""

    layer: Layer
    ids: tuple[int, ...]
    depth: float
    dead: bool

    @property
    def end(self) -> int:
        """Local id of the last retained anchor."""
        return self.ids[-1]


def branches(layer: Layer, host_depth: float = 0.0, pause: Checkpoint = None) -> list[Arm]:
    """Visit each edge once, dropping only unresolved centres within tolerance."""
    body = layer.body
    nodes = body.plant.nodes
    x, y = layer.x, layer.y
    # A parent precedes its children. Each edge can extend the parent's
    # run in place or start a new one. Even a skipped centre knows which
    # run owns it, so a fork inherits the correct depth. O(nodes) space.
    owners: list[tuple[list[int], float, bool] | None] = [None] * len(nodes)
    starts = []
    keep, continuation = body.protected, body.continuation
    for node in nodes:
        i, parent = node.id, node.parent_id
        if parent is None:
            continue
        if pause and i % CHUNK == 0:
            pause()
        prior = owners[parent]
        if prior is not None and continuation[parent] == i:
            ids = prior[0]
            last = ids[-1]
            if keep[i] or continuation[i] < 0 or math.hypot(x[i] - x[last], y[i] - y[last]) > TOLERANCE:
                ids.append(i)
            owners[i] = prior
            continue
        z = host_depth if prior is None else prior[1]
        if continuation[parent] != i and node.order != nodes[parent].order:
            z = 0.48 * z + body.stream("depth", i).uniform(-0.52, 0.52)
        run = ([parent, i], z, node.state is NodeState.DEAD)
        starts.append(run)
        owners[i] = run
    return [Arm(layer, tuple(ids), z, dead) for ids, z, dead in starts]


def radius(layer: Layer, support: int) -> float:
    """Screen radius using *all* terminal descendants, independent of death."""
    close = layer.pitch / MAX_PITCH
    high = 11 + 9 * close
    low = 1.0 + 1.8 * close
    size = 0.38 if layer.body.passenger else 1.0
    return size * (low + (high - low) * math.pow(support / layer.body.ends[0], 0.45))


def _unit(a: Point, b: Point) -> Point:
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if d < 1e-8:
        return 0.0, 0.0
    return dx / d, dy / d


def _bisector(a: Point, b: Point) -> Point:
    x, y = a[0] + b[0], a[1] + b[1]
    # Shorten continuously to zero at a reversal. When just one direction
    # exists, rounding a unit length below one must not erase the handle.
    norm = max(1.0, math.hypot(x, y))
    return x / norm, y / norm


def span(a: Point, b: Point, before: Point, after: Point, bend: float) -> list[Point]:
    """Sample a clipped cubic up to and including b. Identical endpoints are legal.

    Direction vectors are for the incoming and outgoing spans. Half planes
    normal to the chord contain the control polygon between both end planes.
    """
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if d < STRAIGHT:
        return [b]
    direction = (dx / d, dy / d)
    tx, ty = _bisector(before, direction)
    ux, uy = _bisector(direction, after)
    handle = min(d * 0.30, 21.0)
    # A gentle inherited S on long, otherwise ruler-straight internodes.
    bow = min(max(d - 42, 0) * 0.15, 17) * bend
    cx, cy = a[0] + handle * tx - bow * direction[1], a[1] + handle * ty + bow * direction[0]
    ex, ey = b[0] - handle * ux + bow * direction[1], b[1] - handle * uy - bow * direction[0]
    samples = max(2, math.ceil(d / 4))
    points: list[Point] = []
    for j in range(1, samples):
        t = j / samples
        u = 1 - t
        p, q, r, s = u**3, 3 * t * u * u, 3 * u * t * t, t**3
        points.append((p * a[0] + q * cx + r * ex + s * b[0], p * a[1] + q * cy + r * ey + s * b[1]))
    points.append(b)
    return points


@dataclass(frozen=True, slots=True)
class Section:
    """A cross section with a unit normal in projected pixel coordinates."""

    x: float
    y: float
    nx: float
    ny: float
    radius: float
    owner: int = 0  # distal retained node of this span, zero for a separate basal cap


def _tangent(line: list[Point], i: int, width: float) -> Point:
    # A subpixel wobble in the centreline must not produce a multi-pixel
    # jump in the two banks of a broad limb. Estimate the direction over
    # a short, tapered stencil. Never relocate the centre itself.
    last = len(line) - 1
    dx, dy = _unit(line[max(0, i - 1)], line[min(i + 1, last)])
    diameter = 2 * min(7.0, 1.1 + width)
    for k in range(2, min(last, 7) + 1):
        a = line[i - k if i >= k else 0]
        b = line[i + k if i + k < last else last]
        x, y = b[0] - a[0], b[1] - a[1]
        distance = math.hypot(x, y)
        if distance >= diameter:
            break
        if distance < 1e-8:  # _unit would contribute a zero vector
            continue
        x /= distance
        y /= distance
        if dx * x + dy * y >= 0:
            weight = 1 - distance / diameter
            dx += x * weight
            dy += y * weight
    d = math.hypot(dx, dy)
    return (dx / d, dy / d) if d > 1e-8 else (0.0, -1.0)


def sections(arm: Arm) -> list[Section]:
    """Resolve local tapers over an edge run, including long and collapsed spans."""
    layer, ids = arm.layer, arm.ids
    body = layer.body
    x, y = layer.x, layer.y
    nodes = body.plant.nodes
    points = [(x[i], y[i]) for i in ids]
    start = nodes[ids[0]].parent_id
    centres = [points[0]]
    owners = [ids[1]]
    support = body.ends[ids[1]]
    end = radius(layer, support)
    widths = [end]
    forks: dict[int, float] = {}
    bend = (body.genome.angle_jitter - 6.5) / 2.5
    for j in range(1, len(ids)):
        a, b = points[j - 1], points[j]
        node = ids[j]
        if support != body.ends[node]:
            support = body.ends[node]
            end = radius(layer, support)
        initial = widths[-1]
        if math.dist(a, b) < STRAIGHT:
            # The single sample is b. Keep even the interpolation order
            # of the old one-element curve at a change of support.
            centres.append(b)
            owners.append(node)
            widths.append(initial + (end - initial))
        else:
            if j > 1:
                before = _unit(points[j - 2], a)
            else:
                before = _unit(layer.at(start), a) if start is not None else (0.0, 0.0)
            after = _unit(b, points[j + 1]) if j + 1 < len(ids) else (0.0, 0.0)
            curve = span(a, b, before, after, bend)
            centres.extend(curve)
            owners.extend([node] * len(curve))
            widths.extend(initial + (end - initial) * k / len(curve) for k in range(1, len(curve) + 1))
        if body.protected[node]:
            forks[len(centres) - 1] = layer.distal[node]
    # Resolve the tip in screen space, independent of sampling density.
    distance = layer.distal[ids[-1]]
    result = []
    bx, by = centres[-1]
    for j in range(len(centres) - 1, -1, -1):
        px, py = centres[j]
        distance = max(forks.get(j, 0.0), distance + math.hypot(bx - px, by - py))
        bx, by = px, py
        r = widths[j]
        taper = 1 - math.exp(-distance / (4.6 * r + 5.0))
        radius_here = max(0.45, r * (0.11 + 0.89 * taper**0.72))
        dx, dy = _tangent(centres, j, radius_here)
        result.append(Section(px, py, -dy, dx, radius_here, owners[j]))
    result.reverse()
    return result
