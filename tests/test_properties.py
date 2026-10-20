"""Property-based tests for the kernel's invariants (Hypothesis).

The example-based suites pin particular lives; these state what must hold for
*every* life. Each property names the invariant it checks, numbered as in
``docs/refactor-plan.md`` §3.2:

* I1 — moisture never leaves ``[0, 1]``.
* I2 — decay never adds moisture, and negative elapsed time counts as none.
* I3 — one person's waterings within one window stay below twice the base amount.
* I4 — ``nodes[i].id == i`` and every parent precedes its child.
* I5 — dead wood never revives, and nodes are never removed or moved.
* I6 — growth is chunk-invariant: n steps at once equal n steps in two calls.
* I7 — every call advances ``step_count`` by exactly the steps requested.
* I8 — the active-tips cache equals a fresh scan for ``TIP`` nodes, ascending.
* I10 — flowering counters only ever rise; the health reserve never goes negative.

Grown bodies are kept small (a few hundred steps at most) so the suite stays
fast; the properties are about the rules, not about size.
"""

from __future__ import annotations

import json

from hypothesis import given, settings
from hypothesis import strategies as st

import moisture
import structure

#: Moisture readings including the exact edges and the dieback regime.
_MOISTURE = st.floats(min_value=0.0, max_value=1.0, allow_nan=False)
#: Readings of the four side signals, each in ``[0, 1]``.
_SIGNAL = st.floats(min_value=0.0, max_value=1.0, allow_nan=False)
_SEED = st.integers(min_value=0, max_value=(1 << 63) - 1)

#: One chapter of a life: (moisture, steps, breadth, rhythm, warmth, depth).
_CHAPTER = st.tuples(_MOISTURE, st.integers(0, 40), _SIGNAL, _SIGNAL, _SIGNAL, _SIGNAL)
_LIFE = st.lists(_CHAPTER, min_size=1, max_size=4)

_KERNEL = settings(max_examples=60, deadline=None)


def _grow(plant: structure.Structure, chapter: tuple) -> structure.Structure:
    """Apply one chapter of :data:`_LIFE` to ``plant``."""
    moisture_value, steps, breadth, rhythm, warmth, depth = chapter
    genome = structure.genome_from_seed(plant.seed)
    return structure.grow(plant, genome, moisture_value, steps, breadth, rhythm, warmth, depth)


def _bodies(plant: structure.Structure) -> list[structure.Structure]:
    """The plant and, if it carries one, its epiphyte — both obey the same rules."""
    return [plant] + ([plant.epiphyte.structure] if plant.epiphyte is not None else [])


# --- moisture: I1, I2, I3 ---------------------------------------------------------


@given(_MOISTURE, st.floats(min_value=-1e9, max_value=1e9, allow_nan=False))
def test_i1_decay_stays_in_range(value: float, elapsed: float) -> None:
    assert 0.0 <= moisture.decay(value, elapsed) <= 1.0


@given(_MOISTURE, st.floats(min_value=0.0, max_value=10.0, allow_nan=False))
def test_i1_watering_stays_in_range(value: float, amount: float) -> None:
    assert 0.0 <= moisture.water(value, amount) <= 1.0


@given(
    _MOISTURE,
    st.floats(min_value=0.0, max_value=1e8, allow_nan=False),
    st.floats(min_value=0.0, max_value=1e8, allow_nan=False),
)
def test_i2_longer_silence_never_leaves_more_moisture(
    value: float, shorter: float, extra: float
) -> None:
    assert moisture.decay(value, shorter + extra) <= moisture.decay(value, shorter)


@given(_MOISTURE, st.floats(min_value=-1e9, max_value=0.0, allow_nan=False))
def test_i2_negative_elapsed_time_is_no_time(value: float, elapsed: float) -> None:
    assert moisture.decay(value, elapsed) == value


@given(
    st.lists(
        st.floats(min_value=0.0, max_value=moisture.WATERING_WINDOW_SECONDS * 0.999),
        min_size=1,
        max_size=200,
    )
)
def test_i3_one_window_never_yields_twice_the_base_amount(offsets: list[float]) -> None:
    start: float | None = None
    count = 0
    total = 0.0
    for offset in sorted(offsets):
        amount, start, count = moisture.next_watering(start, count, 1_000_000.0 + offset)
        total += amount
    bound = moisture.DEFAULT_WATER_AMOUNT / (1 - moisture.WATERING_FALLOFF)
    assert total < bound


# --- structure: I4-I8, I10 -----------------------------------------------------------


@_KERNEL
@given(_SEED, _LIFE)
def test_i4_ids_are_indices_and_parents_come_first(seed: int, life: list[tuple]) -> None:
    plant = structure.germinate(seed)
    for chapter in life:
        plant = _grow(plant, chapter)
    for body in _bodies(plant):
        for index, node in enumerate(body.nodes):
            assert node.id == index
            if index == 0:
                assert node.parent_id is None
            else:
                assert node.parent_id is not None and 0 <= node.parent_id < index


@_KERNEL
@given(_SEED, _LIFE, _CHAPTER)
def test_i5_dead_wood_never_revives_and_nothing_moves(
    seed: int, life: list[tuple], chapter: tuple
) -> None:
    before = structure.germinate(seed)
    for earlier in life:
        before = _grow(before, earlier)
    after = _grow(before, chapter)

    assert len(after.nodes) >= len(before.nodes)
    for old in before.nodes:
        new = after.nodes[old.id]
        assert (new.parent_id, new.x, new.y, new.angle, new.birth_step, new.order) == (
            old.parent_id, old.x, old.y, old.angle, old.birth_step, old.order
        )
        if old.state is structure.NodeState.DEAD:
            assert new.state is structure.NodeState.DEAD
        if old.state is structure.NodeState.WOODY:
            assert new.state is not structure.NodeState.TIP


@_KERNEL
@given(_SEED, _LIFE, _CHAPTER, st.integers(0, 40))
def test_i6_growth_is_chunk_invariant(
    seed: int, life: list[tuple], chapter: tuple, split: int
) -> None:
    plant = structure.germinate(seed)
    for earlier in life:
        plant = _grow(plant, earlier)
    steps = chapter[1]
    split = min(split, steps)
    at_once = _grow(plant, chapter)
    in_two = _grow(_grow(plant, (chapter[0], split, *chapter[2:])),
                   (chapter[0], steps - split, *chapter[2:]))
    assert in_two == at_once


@_KERNEL
@given(_SEED, _LIFE)
def test_i7_step_count_advances_by_exactly_the_requested_steps(seed: int, life: list[tuple]) -> None:
    plant = structure.germinate(seed)
    for chapter in life:
        grown = _grow(plant, chapter)
        assert grown.step_count == plant.step_count + chapter[1]
        plant = grown


@_KERNEL
@given(_SEED, _LIFE)
def test_i8_active_tips_cache_matches_a_fresh_scan(seed: int, life: list[tuple]) -> None:
    plant = structure.germinate(seed)
    for chapter in life:
        plant = _grow(plant, chapter)
        for body in _bodies(plant):
            scanned = tuple(
                node.id for node in body.nodes if node.state is structure.NodeState.TIP
            )
            assert body.active_tips == scanned


@_KERNEL
@given(_SEED, _LIFE)
def test_i10_flowering_counters_only_rise(seed: int, life: list[tuple]) -> None:
    plant = structure.germinate(seed)
    for chapter in life:
        grown = _grow(plant, chapter)
        assert grown.stats.bloom_count >= plant.stats.bloom_count
        assert grown.stats.bloom_steps >= plant.stats.bloom_steps
        assert grown.stats.healthy_steps >= 0
        plant = grown


@_KERNEL
@given(_SEED, _LIFE)
def test_serialisation_round_trips_any_grown_plant(seed: int, life: list[tuple]) -> None:
    plant = structure.germinate(seed)
    for chapter in life:
        plant = _grow(plant, chapter)
    assert structure.deserialize(json.loads(json.dumps(structure.serialize(plant)))) == plant
