"""Guard the exact traversal and work bounds before revising optical details."""

import math
from dataclasses import replace
from itertools import pairwise
from unittest.mock import patch

import pytest

import structure as s
from jadeweave import anatomy as a


def _trunk(n: int) -> a.Layer:
    big = 10**80
    nodes = tuple(
        s.Node(
            i,
            i - 1 if i else None,
            big + i,
            big + i // 8,
            90.0,
            i,
            0,
            s.NodeState.DEAD if i >= n // 2 else s.NodeState.WOODY,
        )
        for i in range(n)
    )
    plant = s.Structure(nodes, n, 7)
    guest = s.germinate(s._epiphyte_seed(7))
    plant = replace(plant, epiphyte=s.Epiphyte(n // 3, guest))
    s.validate(plant)
    layer, occupant = a.project(a.analyse(plant, s.genome_from_seed(7)), 1.0, False)
    assert layer.at(n // 3) == occupant.at(0)
    return layer


def test_compress_runs_in_one_bounded_pass_and_keep_both_sides_of_scars() -> None:
    n = 6 * a.CHUNK + 1
    layer = _trunk(n)
    turns = 0

    def handoff() -> None:
        nonlocal turns
        turns += 1

    alive, dead = a.branches(layer, pause=handoff)
    assert alive.ids[:2] == (0, 1)
    assert n // 3 in alive.ids
    assert alive.end == dead.ids[0] == n // 2 - 1 and dead.ids[1] == n // 2 and dead.end == n - 1
    assert not alive.dead and dead.dead
    for arm in (alive, dead):
        for i, j in pairwise(arm.ids):
            assert all(math.dist(layer.at(i), layer.at(k)) <= a.TOLERANCE for k in range(i + 1, j))
    assert turns == (n - 1) // a.CHUNK


def test_collapsed_spans_keep_their_centres_without_constructing_cubics() -> None:
    layer = _trunk(4096)
    with patch.object(a, "span", side_effect=AssertionError("all chords smaller than one sample interval")):
        for arm in a.branches(layer):
            assert all(math.dist(layer.at(i), layer.at(j)) < 1.5 for i, j in pairwise(arm.ids))
            cross = a.sections(arm)
            assert [(q.x, q.y) for q in cross] == [layer.at(i) for i in arm.ids]
            assert [q.owner for q in cross] == [arm.ids[1], *arm.ids[1:]]
            assert all(0.45 <= q.radius <= 20 for q in cross)


@pytest.mark.parametrize("r", [0.45, 1.0, 5.9, 15.0])
def test_local_stencil_agrees_with_a_direct_distance_reference(r: float) -> None:
    points = [(0.0, 0.0), (1e-10, 0.0), (1e-10, 0.0), (0.0, 0.0)] + [(math.cos(i), i / 3) for i in range(10)]
    n = len(points) - 1
    for j in range(len(points)):
        direction = a._unit(points[max(0, j - 1)], points[min(n, j + 1)])
        dx, dy = direction
        for k in range(2, 8):
            left, right = points[max(0, j - k)], points[min(n, j + k)]
            distance = math.dist(left, right)
            diameter = 2 * min(7.0, 1.1 + r)
            if distance >= diameter:
                break
            x, y = a._unit(left, right)
            if dx * x + dy * y >= 0:
                dx += x * (1 - distance / diameter)
                dy += y * (1 - distance / diameter)
        d = math.hypot(dx, dy)
        assert a._tangent(points, j, r) == ((dx / d, dy / d) if d > 1e-8 else (0.0, -1.0))


def test_both_envelopes_use_actual_extrema_including_scars_and_passengers():
    host = _trunk(3 * a.CHUNK + 27).body.plant
    dense = s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, 100, 0.8, 0.5, 0.5, 0.5)
    bare = s.grow(dense, s.genome_from_seed(42), 0, 6)
    assert not bare.active_tips and not s.is_dead(bare)
    for plant in (host, dense, bare, s.germinate(0)):
        for b in a.analyse(plant, s.genome_from_seed(plant.seed)):
            nodes = b.plant.nodes
            supports = {node.parent_id for node in nodes}
            leaves = [node.id for node in nodes if node.id not in supports]
            for bounds, ids in ((b.skeleton, range(len(nodes))), (b.terminals, leaves)):
                xs = [b.x[k] for k in ids]
                ys = [b.y[k] for k in ids]
                direct = min(xs), max(xs), min(ys), max(ys)
                observed = bounds.left, bounds.right, bounds.low, bounds.high
                assert tuple(v.hex() for v in observed) == tuple(v.hex() for v in direct)
