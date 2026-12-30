"""A fixed factorial design, stratified coverage and the original Vesper families.

All 640 plants go through growth, irreversible loss, renewed water and
multiple real codec boundaries. All wet crowns go through the full
geometry pass. Sample raster cost separately on the standard profile.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, astuple, fields
from itertools import pairwise

import aureole
import firstlight
import flow
import structure as s
import voice
from aureole import halo, scene
from jadeweave import SIZE, anatomy, leaves, light, portrait, roots
from lab import lifetimes, radial
from lab.control import Report

FIELDS = tuple(f.name for f in fields(s.Genome))
DRIVERS = (0.8, 0.5, 0.5, 0.5)
PHASES = ((45, 1.0), (6, 0.0), (17, 0.89))
AXES = {"branch_angle": "register", "internode_length": "cadence", "bloom_hue": "motif"}


def plan() -> dict[str, int]:
    """Cross both endpoints of all nine genes, then visit each level once per column."""
    trials = {
        f"corner-{mask:03}": sum(127 << (7 * j) for j in range(9) if mask & (1 << j)) for mask in range(512)
    }
    rng = random.Random("lucent:alleles:1")
    columns = [rng.sample(range(128), 128) for _ in FIELDS]
    for i, row in enumerate(zip(*columns, strict=True)):
        trials[f"stratum-{i:03}"] = sum(x << (7 * j) for j, x in enumerate(row))
    if len(set(trials.values())) != 640:
        raise ValueError("Repeated genotype")
    return trials


def _signature(seed: int) -> Report:
    germ = firstlight.identity(seed)
    for i in range(161):
        t = i / 160
        radius = germ.section(t)[1]
        if not (radius > 0 if 0 < t < 1 else radius == 0):
            raise ValueError("Invalid germ section")
        for side in (-1, 1):
            x, y = germ.point(t, side)
            if not (
                5 < x - firstlight.X0 < firstlight.TILE[0] - 5
                and 5 < y - firstlight.Y0 < firstlight.TILE[1] - 5
            ):
                raise ValueError("Germ outside tile")
    ornament = halo.signature(germ)
    contours = ornament.contours()
    if len(contours) != 4 or any(len(c) != 385 or c[0] != c[-1] for c in contours):
        raise ValueError("Unclosed orbit")
    clearance = math.inf
    for ray in zip(*contours, strict=True):
        for (x, y), (u, v) in pairwise(ray):
            gap = math.hypot(u, v) - math.hypot(x, y)
            if not (0.014 < gap < 0.074 and x * u + y * v > 0 and abs(x * v - y * u) < 1e-14):
                raise ValueError("Invalid orbit nesting")
            clearance = min(clearance, gap)
    sig = voice.signature(seed)
    return dict(
        germ=asdict(germ),
        halo=asdict(ornament),
        clearance=clearance,
        timbre=[sig.motif.name, sig.cadence.name, sig.register.name],
    )


def _change(a: int, b: int, column: int) -> None:
    def traits(seed: int) -> tuple[tuple[float, ...], tuple[float, ...]]:
        return astuple(s.genome_from_seed(seed)), astuple(halo.signature(firstlight.identity(seed)))

    for left, right in zip(traits(a), traits(b), strict=True):
        if [i for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y] != [column]:
            raise ValueError("Inheritance crossed gene fields")
    u, v = asdict(voice.signature(a)), asdict(voice.signature(b))
    if any(u[k] != v[k] and k != AXES.get(FIELDS[column]) for k in u):
        raise ValueError("Unrelated change in voice")


def lineage() -> Report:
    """Verify every one-gene axis and distinguish edits from observed death and succession."""
    from jadeweave_study import STANDARD
    from vesper_voices import controls, successions

    axis = {}
    for i, gene in enumerate(FIELDS):
        shift = 7 * i
        base = STANDARD & ~(127 << shift)
        values = []
        for j in range(128):
            allele = base | (j << shift)
            if allele != STANDARD:
                _change(STANDARD, allele, i)
            trait = astuple(halo.signature(firstlight.identity(allele)))[i]
            values.append(trait)
        if not all(x < y for x, y in pairwise(values)):
            raise ValueError("Non-monotone organ identity")
        axis[gene] = dict(base=base, shift=shift, low=values[0], high=values[-1], levels=len(values))
    editing, generations = controls(), successions()
    for edit, rows in ((True, editing), (False, generations)):
        if {pair["gene"] for pair in rows} != set(FIELDS):
            raise ValueError("Missing axis in family study")
        for pair in rows:
            a, b = (int(speaker["seed"], 16) for speaker in (pair["before"], pair["after"]))
            if pair["synthetic_edit"] != edit or (not edit and b != s.mutate(a)):
                raise ValueError("Wrong provenance in family study")
            _change(a, b, FIELDS.index(pair["gene"]))
    return dict(axis=axis, controls=editing, successors=generations)


def _paths(seed: int) -> tuple[s.Structure, list[Report]]:
    p = s.germinate(seed)
    genome = s.genome_from_seed(seed)
    records = []
    wet = p
    for steps, water in PHASES:
        end = s.grow(p, genome, water, steps, *DRIVERS)
        split = 1 + seed % (steps - 1)
        mid = s.grow(p, genome, water, split, *DRIVERS)
        copy = s.deserialize(s.serialize(mid))
        again = s.grow(copy, genome, water, steps - split, *DRIVERS)
        if mid != copy or again != end or end.step_count != p.step_count + steps:
            raise ValueError("Growth differed after chunk or codec boundary")
        s.validate(mid)
        s.validate(end)
        s.validate_continuation(p, mid)
        s.validate_continuation(mid, end)
        support = light.support(end)
        for node, power in zip(end.nodes, support, strict=True):
            if not 0 <= power <= 1 or (power == 0) != (node.state is s.NodeState.DEAD):
                raise ValueError("Invalid source on living or dead tissue")
        records.append(
            dict(
                step=end.step_count,
                water=water,
                steps=steps,
                split=split,
                body=flow._body(end).hex(),
                canonical=lifetimes.roundtrip(end),
                nodes=len(end.nodes),
                tips=len(end.active_tips),
                dead=s.dead_node_count(end),
                stats=asdict(end.stats),
            )
        )
        if not p.step_count:
            wet = end
        p = end
    return wet, records


def _tile(blade: leaves.Blade) -> int:
    if aureole.VERSION == "aureole/1":
        return 0
    from jadeweave import foliage, lamina, material

    tile = lamina._tile(blade)
    rows = max(3, round(tile.length))
    for j, a, b, c in zip(foliage._rows(rows), tile.shade, tile.rib, tile.sun, strict=True):
        for side, (x, y) in ((-blade.face, a), (0, b), (blade.face, c)):
            u, v = blade.point(j / rows, side)
            if (
                not 0 < x < tile.size[0] - 1
                or not 0 < y < tile.size[1] - 1
                or abs(x + tile.at[0] - material.SAMPLE * u) > 1e-9
                or abs(y + tile.at[1] - material.SAMPLE * v) > 1e-9
            ):
                raise ValueError("Clipped or misplaced adaptive boundary")
    return rows


def _twigs(arm: anatomy.Arm) -> int:
    """Audit the sampling path separately from all intrinsic sections."""
    from jadeweave import wood

    sampled = arm if aureole.VERSION == "aureole/1" else wood._samples(arm)
    original, ink = arm.ids, sampled.ids
    kept = set(ink)
    if (
        ink[:2] != original[:2]
        or ink[-2:] != original[-2:]
        or tuple(i for i in original if i in kept) != ink
        or sampled.dead != arm.dead
        or sampled.layer is not arm.layer
        or sampled.depth != arm.depth
    ):
        raise ValueError("Missing or altered optical anchor")
    for j, i in enumerate(original):
        if i not in kept:
            left, right = original[j - 1], original[j + 1]
            if j % 2 or any(arm.layer.body.protected[k] for k in (left, i, right)):
                raise ValueError("Sampled over a protected optical anchor")
            x, y = arm.layer.at(left)
            a, b = arm.layer.at(right)
            u, v = arm.layer.at(i)
            chord = math.hypot(a - x, b - y)
            area = abs((u - x) * (b - y) - (v - y) * (a - x))
            along = (u - x) * (a - x) + (v - y) * (b - y)
            if not (0 < chord < 1.5 and 32 * area < chord and 0.25 < along / chord**2 < 0.75):
                raise ValueError("Unresolved error on a shortened chord")
    return len(ink)


def _geometry(p: s.Structure) -> tuple[Report, Report]:
    g = s.genome_from_seed(p.seed)
    bodies = anatomy.analyse(p, g)
    wet, dry = (anatomy.project(bodies, w, wind)[0] for w, wind in ((1.0, True), (0.0, False)))
    frame = scene.frame(wet.envelope)
    if frame != scene.frame(dry.envelope):
        raise ValueError("Unstable structural camera")
    marks = portrait.arrange([wet], 1.0)
    if not marks or marks != sorted(marks, key=portrait.Mark.key):
        raise ValueError("Missing or unordered organs")
    slots = set()
    retained = {0}
    samples = []
    twigs = sections = 0
    digest = hashlib.sha256()
    for mark in marks:
        shape = mark.shape
        digest.update(repr((mark.key(), mark.depth)).encode())
        if isinstance(shape, anatomy.Arm):
            twigs += _twigs(shape)
            retained.update(shape.ids)
            for cut in anatomy.sections(shape):
                sections += 1
                if not (
                    0 < cut.x < SIZE[0]
                    and 0 < cut.y < SIZE[1]
                    and cut.radius > 0
                    and abs(math.hypot(cut.nx, cut.ny) - 1) < 1e-9
                ):
                    raise ValueError("Invalid material section")
                digest.update(repr(cut).encode())
        if isinstance(shape, leaves.Blade):
            if (mark.node, mark.slot) in slots or wet.at(mark.node) != shape.origin or not shape.length > 0:
                raise ValueError("Repeated or unanchored organ")
            slots.add((mark.node, mark.slot))
            for j in range(1, 24):
                t = j / 24
                if not shape.offset(t, -1) < shape.offset(t, 0) < shape.offset(t, 1):
                    raise ValueError("Inverted membrane")
            samples.append(_tile(shape))
            digest.update(repr(shape).encode())
    expected = {(i, j) for i in p.active_tips for j in range(leaves.count(g, 1.0))}
    if slots != expected or any(v and i not in retained for i, v in enumerate(wet.body.protected)):
        raise ValueError("Missing organ or structural anchor")
    fibres = roots.fibres(wet, 1.0)
    if roots.fibres(wet, 0.0) or len(fibres) != 14:
        raise ValueError("Wrong voice response")
    for path in fibres:
        if any(not (0 < x < SIZE[0] and 0 < y < SIZE[1]) for x, y in path.path):
            raise ValueError("Misplaced intrinsic aerial root")
        digest.update(repr(path).encode())
    # Keep the original fan in the inherited geometry control, including
    # in the isolated 1.6 process. Audit what this camera actually paints.
    limit = float(SIZE[1])
    visible = fibres
    if aureole.VERSION != "aureole/1":
        limit = frame.root_limit
        visible = roots.fibres(wet, 1.0, limit)
        if roots.fibres(wet, 0.0, limit) or len(visible) != len(fibres):
            raise ValueError("Missing or extra aerial roots")
    for side, stem in zip(visible[::2], visible[1::2], strict=True):
        if stem.path[0] != wet.at(0) or side.path[0] not in stem.path:
            raise ValueError("Detached aerial root")
        for fibre in (side, stem):
            for point in fibre.path:
                u, v = frame.point(point)
                if not (0 < point[1] <= limit and 0 < u < SIZE[0] and 0 < v < frame.water_y):
                    raise ValueError("Misplaced aerial root")
    intrinsic = dict(sha256=digest.hexdigest(), sections=sections, blades=len(slots), roots=len(fibres))
    optics = dict(
        wet=asdict(frame),
        dry=asdict(scene.frame(dry.envelope)),
        checked=sum(k > 0 for k in samples),
        rows=[min(samples, default=0), max(samples, default=0)],
        twigs=twigs,
        root_limit=limit,
        root_sha256=hashlib.sha256(repr(visible).encode()).hexdigest(),
    )
    return intrinsic, optics


def examine(seed: int) -> Report:
    """Check all domains on one founder. A split remains inside its constant-input phase."""
    signature = _signature(seed)
    mutation = s.mutate(seed)
    _change(seed, mutation, ((seed ^ mutation).bit_length() - 1) // 7)
    wet, records = _paths(seed)
    intrinsic, optics = _geometry(wet)
    original, section = radial.outlines(seed)
    return dict(
        seed=seed,
        genes=asdict(s.genome_from_seed(seed)),
        mutation=mutation,
        signature=signature,
        drivers=list(DRIVERS),
        history=records,
        geometry=intrinsic,
        optics=json.loads(json.dumps(optics, allow_nan=False)),
        historical_section=original,
        section=section,
    )
