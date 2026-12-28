"""Invariants of the optical graph before any projection or raster operation."""

import math
from dataclasses import replace
from fractions import Fraction
from itertools import pairwise

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

import structure as s
from jadeweave import anatomy, light

LIVE, TIP, DEAD = s.NodeState.WOODY, s.NodeState.TIP, s.NodeState.DEAD


def tree(parents, states, seed=7):
    """Synthesize a topologically sorted, validated edge fixture."""
    nodes = tuple(
        s.Node(i, parent, 0, i, 90, i, 0, state)
        for i, (parent, state) in enumerate(zip(parents, states, strict=True))
    )
    p = s.Structure(nodes, len(nodes), seed, active_tips=tuple(n.id for n in nodes if n.state is TIP))
    s.validate(p)
    return p


def test_forks_only_conduct_via_connected_living_edges():
    # A legacy-shaped live tip beyond a dead edge cannot support the base.
    p = tree([None, 0, 0, 2, 1, 1, 1], [LIVE, LIVE, DEAD, TIP, TIP, LIVE, DEAD])
    a = light.support(p)
    assert a[2] == a[6] == 0
    assert a[5] == light.REST > 0
    assert a[0] == a[1] == a[3] == a[4] > a[5]
    assert light.support(tree([None, 0, 1], [LIVE, DEAD, TIP])) == (light.REST, 0, a[3])
    q = light.support(tree([None, 0, 0], [LIVE, TIP, TIP]))
    assert q[0] == pytest.approx(1 - (1 - light.REST) * (1 - light.TIP_SHARE) ** 2)
    assert 1 > q[0] > a[0] and q[1:] == (a[0], a[0])


def test_live_wood_without_tips_neither_goes_dark_nor_gains_from_subdivision():
    p = tree([None, 0, 0, 1], [LIVE, LIVE, LIVE, DEAD])
    assert light.support(p) == (light.REST, light.REST, light.REST, 0)
    n = 80_000
    long = tree([None, *range(n - 1)], [LIVE] * (n - 1) + [TIP])
    pauses = []
    levels = light.support(long, lambda: pauses.append(1))
    assert len(pauses) == (n - 1) // anatomy.CHUNK
    assert len(levels) == n and len(set(levels)) == 1
    assert levels[0] == light.support(tree([None, 0], [LIVE, TIP]))[0]
    assert light.support(tree([None] + [0] * 2000, [LIVE] + [TIP] * 2000))[0] == 1.0


def test_the_active_branch_is_stable_when_its_sibling_forks():
    old = light.support(tree([None, 0, 0, 1], [LIVE, LIVE, TIP, TIP]))
    new = light.support(tree([None, 0, 0, 1, 3, 3], [LIVE, LIVE, TIP, LIVE, TIP, TIP]))
    assert new[2] == old[2] and new[4] == new[5] == old[3]
    assert new[0] > old[0] and new[1] > old[1]
    assert new[0] - old[0] < new[1] - old[1]


@given(st.lists(st.sampled_from([TIP, DEAD, LIVE]), min_size=1, max_size=100))
def test_reference_union_on_a_star(children):
    p = tree([None] + [0] * len(children), [LIVE, *children])
    field = light.support(p)
    assert field == light.support(s.deserialize(s.serialize(p)))
    assert field[0] == pytest.approx(1 - (1 - light.REST) * (1 - light.TIP_SHARE) ** children.count(TIP))
    assert all(0 <= v <= 1 and (v == 0) == (n.state is DEAD) for n, v in zip(p.nodes, field, strict=True))


@given(st.lists(st.tuples(st.integers(0, 127), st.sampled_from([TIP, LIVE, DEAD])), min_size=1, max_size=64))
def test_arbitrary_forks_and_living_islands_match_a_walk_from_each_tip(entries):
    parents = [None] + [slot % i for i, (slot, _) in enumerate(entries, 1)]
    states = [LIVE, *(state for _, state in entries)]
    for parent in parents[1:]:
        if states[parent] is TIP:
            states[parent] = LIVE
    p = tree(parents, states)
    tips = [0] * len(states)
    for i in p.active_tips:
        while i is not None and states[i] is not DEAD:
            tips[i] += 1
            i = parents[i]
    reference = [
        0.0 if state is DEAD else 1 - (1 - light.REST) * (1 - light.TIP_SHARE) ** n
        for state, n in zip(states, tips, strict=True)
    ]
    assert light.support(p) == pytest.approx(reference)


def test_coincident_geometry_and_a_dead_host_do_not_transfer_support_to_a_guest():
    dead = tree([None, 0], [DEAD, DEAD])
    guest = tree([None, 0], [LIVE, TIP], s._epiphyte_seed(dead.seed))
    p = replace(dead, epiphyte=s.Epiphyte(0, guest))
    s.validate(p)
    host, occupant = anatomy.analyse(p, s.genome_from_seed(p.seed))
    assert host.x == occupant.x and host.y == occupant.y
    h, g = (light.field(b, 1) for b in (host, occupant))
    assert h.support == (0, 0) and g.support == light.support(guest)
    assert h.wood(0) == h.root() == g.root() == 0
    assert g.wood(0) > 0 and g.blossom(1) == 0


def test_monotone_sources_at_fixed_state_including_around_thresholds():
    p = tree([None, 0, 0], [LIVE, DEAD, TIP])
    p = replace(p, stats=replace(p.stats, bloom_intensity=0.8))
    (body,) = anatomy.analyse(p, s.genome_from_seed(p.seed))

    def levels(m):
        f = light.field(body, m)
        assert f.wood(1) == 0
        return f.wood(0), f.leaf(2, 0.1, 0.2), f.root(), f.blossom(2)

    assert levels(0) == (0.0,) * 4
    values = [levels(k / 1000) for k in range(1001)]
    for series in zip(*values, strict=True):
        assert all(0 < b - a < 0.003 for a, b in pairwise(series))
        assert series[-1] <= 1
    for m in (1e-14, 0.08, 0.15, 0.40, 0.75, 1.0):
        assert all(0 < value <= 1 for value in levels(m))
        assert levels(math.nextafter(m, 0.0)) == pytest.approx(levels(m), rel=1e-13)
    for invalid in (-math.inf, math.inf, math.nan):
        with pytest.raises(ValueError):
            levels(invalid)


@example(0.0)
@example(math.nextafter(0.0, 1.0))
@example(0.062)
@example(math.nextafter(1.0, 0.0))
@example(1.0)
@given(st.floats(0.0, 1.0))
def test_grown_emission_rounds_the_exact_curve_once(m):
    # Independent reference, including subnormals and both endpoints.
    x = Fraction(m)
    exact = Fraction(8, 5) * x / (Fraction(3, 5) + x)
    assert light.emission(m) == float(exact)


def test_adjacent_moisture_readings_cannot_dim_any_grown_source():
    plant = tree([None, 0, 0], [LIVE, DEAD, TIP])
    plant = replace(plant, stats=replace(plant.stats, bloom_intensity=0.8))
    (host,) = anatomy.analyse(plant, s.genome_from_seed(plant.seed))

    def levels(m):
        f = light.field(host, m)
        return f.power, f.wood(2), f.root(), f.leaf(2, 0.1, 0.2), f.blossom(2)

    # In binary64 even the pair starting at 0.062 used to reverse.
    for i in range(1000):
        m = i / 1000
        newer = math.nextafter(m, 1)
        for low, high in zip(levels(m), levels(newer), strict=True):
            assert 0 <= low <= high <= 1, (m, newer)


def test_all_allele_corners_bound_the_response_and_tint():
    for pattern in range(512):
        seed = sum(127 << (7 * i) for i in range(9) if pattern & (1 << i))
        p = tree([None, 0], [LIVE, TIP], seed)
        (body,) = anatomy.analyse(p, s.genome_from_seed(seed))
        f = light.field(body, 1)
        assert 0 < f.wood(1) <= 1 and 0 < f.root() <= 1
        assert 0 <= f.warmth <= 1
        assert f.blossom(1) == 0
        for z in (-2, 0, 2):
            for phase in (-1.6, 0, 1.6):
                assert 0 < f.leaf(1, z, phase) <= 1
