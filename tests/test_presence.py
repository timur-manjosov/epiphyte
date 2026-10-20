"""Tests for the pure presence and thread helpers lifted out of ``bot.py``.

Each helper replaced code that was duplicated inline in the adapter. The
reference functions below are that inline code, copied verbatim in spirit
(same arithmetic, same order), and Hypothesis checks the helpers against them
on arbitrary ledgers, so the move cannot have changed a single reading.
"""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

import moisture
import structure

_TIME = st.floats(min_value=0.0, max_value=1e7, allow_nan=False)
_WEIGHT = st.floats(min_value=0.0, max_value=1.0, allow_nan=False)
_LEDGER = st.dictionaries(st.integers(1, 10**6), st.tuples(_WEIGHT, _TIME), max_size=40)


def _old_credit(entry, amount, now):
    weight, last_seen = entry if entry is not None else (0.0, now)
    decayed = moisture.decay(weight, now - last_seen, structure.AUTHOR_PRESENCE_HALF_LIFE_SECONDS)
    return moisture.water(decayed, amount), now


def _old_sweep(entries, now, floor):
    stale, weights = [], []
    for person_id, (weight, last_seen) in entries.items():
        decayed = moisture.decay(weight, now - last_seen, structure.AUTHOR_PRESENCE_HALF_LIFE_SECONDS)
        if decayed < floor:
            stale.append(person_id)
        else:
            weights.append(decayed)
    return weights, stale


@given(st.one_of(st.none(), st.tuples(_WEIGHT, _TIME)), st.floats(0.0, 0.1), _TIME)
def test_credit_presence_matches_the_inline_arithmetic_it_replaced(entry, amount, now) -> None:
    assert structure.credit_presence(entry, amount, now) == _old_credit(entry, amount, now)


@given(_LEDGER, st.floats(min_value=1e7, max_value=2e7), st.sampled_from([0.0, 0.01]))
def test_decay_presence_matches_the_inline_sweep_it_replaced(ledger, now, floor) -> None:
    assert structure.decay_presence(ledger, now, floor) == _old_sweep(ledger, now, floor)


def test_decay_presence_with_a_zero_floor_never_prunes() -> None:
    ledger = {1: (0.5, 0.0), 2: (0.0001, 0.0)}
    weights, stale = structure.decay_presence(ledger, 10 * structure.AUTHOR_PRESENCE_HALF_LIFE_SECONDS, 0.0)
    assert stale == [] and len(weights) == 2


_ROW = st.tuples(st.integers(0, 6), _TIME, _TIME).map(
    lambda row: (row[0], min(row[1], row[2]), max(row[1], row[2]))
)
_THREADS = st.dictionaries(
    st.integers(1, 10**6),
    st.dictionaries(st.integers(1, 50), _ROW, min_size=1, max_size=5),
    max_size=20,
)


def _old_census(threads, now):
    cutoff = now - structure.THREAD_RECENCY_SECONDS
    stale = [tid for tid, rows in threads.items() if max(r[2] for r in rows.values()) < cutoff]
    live = {tid: rows for tid, rows in threads.items() if tid not in stale}
    qualifying = sum(
        1
        for rows in live.values()
        if structure.thread_qualifies(
            [r[0] for r in rows.values()],
            min(r[1] for r in rows.values()),
            max(r[2] for r in rows.values()),
        )
    )
    return qualifying, stale


@given(_THREADS, st.floats(min_value=0.0, max_value=2e7, allow_nan=False))
def test_thread_census_matches_the_inline_aggregation_it_replaced(threads, now) -> None:
    assert structure.thread_census(threads, now) == _old_census(threads, now)


def test_one_lagging_participant_never_makes_a_live_thread_stale() -> None:
    now = 10 * structure.THREAD_RECENCY_SECONDS
    threads = {7: {1: (3, 0.0, 1.0), 2: (3, 1.0, now - 60.0)}}
    assert structure.thread_census(threads, now)[1] == []
