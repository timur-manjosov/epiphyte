"""Anatomical contracts. Hand-built graphs probe geometry, never simulated history."""

import math
import sys
from dataclasses import replace
from itertools import pairwise

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import structure as s
from jadeweave import anatomy as a


def chain(points, seed=7, *, dead_at=None):
    nodes = tuple(
        s.Node(
            i,
            i - 1 if i else None,
            x,
            y,
            90.0,
            i,
            0,
            s.NodeState.DEAD if dead_at is not None and i >= dead_at else s.NodeState.WOODY,
        )
        for i, (x, y) in enumerate(points)
    )
    plant = s.Structure(nodes, len(nodes), seed)
    s.validate(plant)
    return plant


def projected(plant, m=1, wind=False):
    return a.project(a.analyse(plant, s.genome_from_seed(plant.seed)), m, wind)


def test_support_includes_dead_and_woody_ends_and_every_fork_is_kept():
    g = s.genome_from_seed(42)
    original = s.grow(s.germinate(42), g, 0.7, 100)
    plant = s.grow(original, g, 0, 6)
    assert not plant.active_tips and not s.is_dead(plant)
    (layer,) = projected(plant)
    assert layer.body.ends == projected(original)[0].body.ends
    parents = {n.parent_id for n in plant.nodes}
    assert layer.body.ends[0] == sum(n.id not in parents for n in plant.nodes)
    covered = []
    anchors = set()
    for arm in a.branches(layer):
        anchors.update(arm.ids)
        # Walk the *input* parents independently, including any skipped samples.
        i = arm.end
        while i != arm.ids[0]:
            node = plant.nodes[i]
            assert (node.state is s.NodeState.DEAD) == arm.dead
            covered.append(i)
            i = node.parent_id
    assert sorted(covered) == list(range(1, len(plant.nodes)))
    assert all(i in anchors for i, keep in enumerate(layer.body.protected) if keep)


def test_subpixel_runs_keep_both_sides_of_a_scar_and_host_and_do_not_recurse():
    p = chain([(0, i) for i in range(24_000)], dead_at=11_999)
    plant = replace(p, epiphyte=s.Epiphyte(5217, s.germinate(s._epiphyte_seed(p.seed))))
    s.validate(plant)
    host, guest = projected(plant, 0.0, True)
    living, dead = a.branches(host)
    assert not living.dead and dead.dead and living.end == dead.ids[0] == 11_998
    assert dead.ids[1] == 11_999 and dead.end == 23_999
    assert 5217 in living.ids and host.at(5217) == guest.at(0)
    assert 10 < len(living.ids) < 2000
    assert {arm.end for arm in (living, dead)} == {11_998, 23_999}
    for arm in (living, dead):
        for i, j in pairwise(arm.ids):
            assert all(math.dist(host.at(k), host.at(i)) <= a.TOLERANCE for k in range(i + 1, j))
        assert a.sections(arm)


def test_radial_bounds_and_local_depth_are_stable_as_the_tree_grows():
    genome = s.genome_from_seed(105)
    plant = s.grow(s.germinate(105), genome, 1, 150)
    grown = s.grow(plant, genome, 1, 10)
    before, after = (projected(p)[0] for p in (plant, grown))
    old, new = [{arm.ids[:2]: arm.depth for arm in a.branches(layer)} for layer in (before, after)]
    assert len(set(old.values())) > 2 and old.items() <= new.items()
    assert all(-1 <= v <= 1 for v in new.values())
    for layer in (before, after):
        widths = [a.radius(layer, n) for n in range(1, layer.body.ends[0] + 1)]
        assert 0 < min(widths) < max(widths) <= 20
        assert widths == sorted(widths)


@pytest.mark.parametrize("wind", [False, True])
@pytest.mark.parametrize("water", [0.0, 0.4, 1.0])
def test_actual_passenger_is_registered_at_the_warped_host(wind, water):
    # A translated, nonzero local origin is also possible in legacy data.
    plant = chain([(3, 5), (10, 30), (8, 41)])
    guest = chain([(12, -9), (24, 10)], s._epiphyte_seed(plant.seed))
    p = replace(plant, epiphyte=s.Epiphyte(1, guest))
    s.validate(p)
    before = s.serialize(p)
    main, other = projected(p, water, wind)
    assert main.at(1) == other.at(0)
    assert other.body.genome == s.epiphyte_genome(p.seed)
    assert other.body.stream("depth", 1).random() != main.body.stream("depth", 1).random()
    assert s.serialize(p) == before


def test_quadratic_wind_is_small_and_gentler_than_droop():
    p = chain([(0, i) for i in range(31)])
    calm, wind, dry = [projected(p, m, w)[0] for m, w in [(1, False), (1, True), (0, False)]]
    assert wind.at(0) == calm.at(0)
    assert wind.y == calm.y
    assert abs(wind.x[30] - calm.x[30]) == pytest.approx(4)
    assert abs(wind.x[15] - calm.x[15]) == pytest.approx(1)
    assert dry.y[30] - calm.y[30] == pytest.approx(58)
    assert all(b < a for a, b in pairwise(dry.y))


def test_bounded_cubic_interpolates_exactly_and_never_leaves_its_chord_slab():
    for length in (0.0, 1e-14, 1.4, 2, 36, 500):
        for u in (-1, 1):
            for v in (-1, 1):
                for bend in (-1, 0, 1):
                    end = (length, 0.0)
                    curve = a.span((0, 0), end, (u, 0), (0, v), bend)
                    assert curve[-1] == end
                    assert all(0 <= x <= length and abs(y) <= min(0.30 * length, 18) for x, y in curve)
                    assert all(p[0] <= q[0] for p, q in pairwise(curve))


@pytest.mark.parametrize(
    "points",
    [
        [(0, 0), (0, 0), (0, 0)],
        [(0, 1), (3, 4), (0, 1), (3, 4.0000001)],
        [(i, 1e-24) for i in range(5)],
        [(10**80 + i, 10**80) for i in range(10)],
        [(x, y) for x in (-sys.float_info.max, sys.float_info.max) for y in (0, -sys.float_info.max)],
    ],
)
def test_collapsed_reversed_flat_and_legacy_sections(points):
    (layer,) = projected(chain(points))
    (arm,) = a.branches(layer)
    if type(points[0][0]) is int and points[0][0] > 2**53:
        assert layer.at(0) != layer.at(1)
    for section in a.sections(arm):
        assert math.hypot(section.nx, section.ny) == pytest.approx(1)
        assert 0 < section.radius <= 20
        assert 10 < section.x < 470 and 10 < section.y < 590


real = st.floats(allow_nan=False, allow_infinity=False)


@given(st.lists(st.tuples(real, real), min_size=2, max_size=25), st.floats(0.0, 1.0), st.booleans())
@settings(max_examples=150, deadline=None)
def test_projection_stays_finite_and_framed(points, moisture, wind):
    (layer,) = projected(chain(points), moisture, wind)
    assert 0 <= layer.pitch <= a.MAX_PITCH * 1.00001
    assert all(24 <= x <= 456 for x in layer.x)
    assert all(48 <= y <= 505 for y in layer.y)


def test_a_short_continuation_does_not_pinch_a_long_lateral():
    # The upper two arms meet at the end of the short stem.
    p = chain([(0, 0), (0, 10), (0, 10.01), (0, 10.01)])
    side = replace(p.nodes[-1], parent_id=1, order=1, x=64, y=40)
    p = replace(p, nodes=(*p.nodes[:-1], side))
    s.validate(p)
    (layer,) = projected(p)
    stem, side_arm = a.branches(layer)
    assert layer.distal[1] == pytest.approx(math.dist(layer.at(1), layer.at(3)))
    assert layer.distal[1] > 100 * math.dist(layer.at(1), layer.at(2))
    joint = next(q for q in a.sections(stem) if (q.x, q.y) == layer.at(1))
    assert joint.radius > 0.94 * a.radius(layer, 2)
    assert (joint.x, joint.y) == layer.at(side_arm.ids[0])


def test_a_missing_tangent_is_continuous_across_float_rounding():
    # In an earlier study a near-unit direction rounded below one and the
    # cubic lost its first handle, flipping the apparently stationary foot.
    end = (2.43, -142.1)
    adjacent = (end[0], math.nextafter(end[1], 0))
    c, d = [a.span((0, 0), t, (0, 0), (0, 0), -1) for t in (end, adjacent)]
    assert max(map(math.dist, c, d)) < 1e-10


def test_a_scar_keeps_the_cross_section_and_camera_scale():
    path = [(0, i) for i in range(10)]
    (live,) = projected(chain(path))
    (scarred,) = projected(chain(path, dead_at=6))
    assert (live.x, live.y, live.distal) == (scarred.x, scarred.y, scarred.distal)
    limb, scar = a.branches(scarred)
    junction = a.sections(limb)[-1]
    other = a.sections(scar)[0]
    assert (junction.x, junction.y, junction.radius) == pytest.approx((other.x, other.y, other.radius))


def test_a_short_dying_fork_keeps_its_taper_across_the_material_boundary():
    p = chain([(0, 0), (0, 10), (0, 10.1), (0, 10.2), (0.1, 10.2)], dead_at=2)
    side = replace(p.nodes[-1], parent_id=2, order=1)
    p = replace(p, nodes=(*p.nodes[:-1], side))
    s.validate(p)
    (layer,) = projected(p)
    live, dead, _ = a.branches(layer)
    junction = a.sections(live)[-1]
    other = a.sections(dead)[0]
    assert layer.body.ends[1] == 2
    assert junction.radius < 0.7 * a.radius(layer, 2)
    assert junction.radius == pytest.approx(other.radius, abs=0.01)
