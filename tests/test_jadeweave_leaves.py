"""Sampled folded surfaces and the discrete biology of the leaf fan."""

import math
from dataclasses import fields, replace
from itertools import pairwise

import pytest

import structure as s
from jadeweave import anatomy as a
from jadeweave import leaves as leaf


def shoot(seed, angle=90.0):
    (root,) = s.germinate(seed).nodes
    p = s.Structure(
        (
            replace(root, state=s.NodeState.WOODY),
            replace(root, id=1, parent_id=0, angle=angle, y=8, birth_step=1),
        ),
        1,
        seed,
        active_tips=(1,),
    )
    s.validate(p)
    return p


def wet(plant):
    return a.project(a.analyse(plant, s.genome_from_seed(plant.seed)), 1, True)[0]


def test_nine_gene_corners_both_sides_and_cusps():
    """All 2^9 corners, not a proof over all intermediate phenotypes."""
    angles = (-1e300, 0.0, 13.0, 90.0, 175.0, 260.0, 1e300)
    for mask in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if mask & (1 << i))
        layer = wet(shoot(seed, angles[mask % len(angles)]))
        for k in range(len(leaf.FAN)):
            b = leaf.blade(layer, 1, k, 1, 0)
            assert b.origin == layer.at(1)
            assert b.length > 0
            assert b.point(0, -1) == b.point(0, 1) == layer.at(1)
            assert b.point(1, -1) == b.point(1, 1)
            assert math.dist(b.origin, b.point(1, 0)) == pytest.approx(b.length)
            for i in range(1, 24):
                t = i / 24
                left, centre, right = (b.offset(t, u) for u in (-1, 0, 1))
                assert left < centre < right
                assert abs(b.section(t)[2]) <= 0.535
                for u in (-1, 1):
                    x, y = b.point(t, u)
                    assert 18 < x < 462 and 20 < y < 570
                    assert math.dist((x, y), b.origin) <= 1.1 * b.length


def test_neighbouring_rounded_counts_preserve_the_original_leaf_lottery():
    for density in range(128):
        g = s.genome_from_seed(density << 49)
        samples = [0.0, 1.0, 5e-324, 0.08, 0.15, 0.4, 0.75]
        for k in range(len(leaf.FAN) + 1):
            t = ((k + 0.5) / (g.leaf_density * 7)) ** (1 / 1.2)
            if t < 1:
                samples.extend((math.nextafter(t, 0), t, math.nextafter(t, 1)))
        for water in samples:
            assert leaf.count(g, water) == round(g.leaf_density * 7 * water**1.2) <= len(leaf.FAN)


def test_opening_keeps_existing_slots_and_changes_only_size_and_pose():
    seed = 0x5A5A1234ABCD0F0F
    p = shoot(seed)
    g = s.genome_from_seed(seed)
    lengths = []
    for water in (0.25, 0.4, 0.75, 1.0):
        (layer,) = a.project(a.analyse(p, g), water, False)
        b = leaf.blade(layer, 1, 0, water, 0.2)
        assert b.origin == layer.at(1)
        lengths.append(b.length)
        full = leaf.blade(wet(p), 1, 0, 1, 0.2)
        assert b == replace(full, origin=b.origin, length=b.length)
        assert b.length == pytest.approx(full.length * (0.55 + 0.45 * water))
    assert all(x < y for x, y in pairwise(lengths))
    size = [a.blade_length(replace(g, leaf_size=i / 100), 140) for i in range(80, 141)]
    assert all(x < y for x, y in pairwise(size))


def test_a_new_lateral_leaves_the_existing_fan_intact():
    p = shoot(42)
    new = replace(p.nodes[1], id=2, x=-12, order=1, angle=115)
    extended = replace(p, nodes=(*p.nodes, new), active_tips=(1, 2))
    s.validate(extended)
    for k in range(5):
        old = leaf.blade(wet(p), 1, k, 1, 0)
        after = leaf.blade(wet(extended), 1, k, 1, 0)
        assert after == replace(old, origin=after.origin, length=after.length)
        assert after.grain != leaf.blade(wet(extended), 2, k, 1, 0).grain


def test_successors_retain_unmutated_genetic_traits():
    for seed in range(0, 2**63, 2**57 + 1234567):
        parent = shoot(seed)
        dead = s.grow(parent, s.genome_from_seed(seed), 0, 100)
        assert s.is_dead(dead)
        child = s.germinate_successor(dead)
        a1, a2 = wet(parent), wet(shoot(child.seed))
        first, second = (layer.body.genome for layer in (a1, a2))
        (changed,) = [f.name for f in fields(first) if getattr(first, f.name) != getattr(second, f.name)]
        u, v = (leaf.blade(layer, 1, 0, 1, 0) for layer in (a1, a2))
        assert u.grain != v.grain
        if changed != "gravitropism":
            assert u.fullness == v.fullness
        if changed != "leaf_density":
            assert leaf.count(first, 0.75) == leaf.count(second, 0.75)
        if changed != "leaf_size":
            assert a.blade_length(first, 20) == a.blade_length(second, 20)
