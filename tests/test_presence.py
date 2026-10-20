"""Tests for the pure presence and thread helpers lifted out of ``bot.py``.

Each helper replaced arithmetic that used to run inline in the adapter. The
reference here is not a re-implementation: it is what ``01ac108``'s own bot
methods (``_water_author_presence``, ``_guild_author_breadth``,
``_voice_activity``, ``_guild_thread_depth``) returned for a fixed, seeded set
of 803 inputs, recorded once from a ``git show`` checkout of that commit by
``tests/fixtures/record_presence_reference.py`` and checked in as
``presence_reference_01ac108.json``. So these tests run without git history
(in the 3.11 container too) and fail if the move changed a single reading.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import structure
from bot import AUTHOR_PRESENCE_PRUNE_FLOOR

_REFERENCE = json.loads(
    (Path(__file__).resolve().parent / "fixtures" / "presence_reference_01ac108.json").read_text(
        encoding="utf-8"
    )
)
_INPUTS = _REFERENCE["inputs"]
_OUTPUTS = _REFERENCE["outputs"]


def _ledger(raw: dict) -> dict[int, tuple[float, float]]:
    return {int(person): (weight, seen) for person, (weight, seen) in raw.items()}


def _threads(raw: dict) -> dict[int, dict[int, tuple[int, float, float]]]:
    return {
        int(thread): {int(author): (count, first, last) for author, (count, first, last) in rows.items()}
        for thread, rows in raw.items()
    }


def test_the_reference_was_recorded_from_the_production_version() -> None:
    assert _REFERENCE["commit"] == "01ac108"
    assert {name: len(cases) for name, cases in _INPUTS.items()} == {
        name: len(results) for name, results in _OUTPUTS.items()
    }


@pytest.mark.parametrize("index", range(len(_INPUTS["credit"])))
def test_credit_presence_matches_01ac108(index: int) -> None:
    entry, amount, now = _INPUTS["credit"][index]
    expected = tuple(_OUTPUTS["credit"][index])
    assert structure.credit_presence(None if entry is None else tuple(entry), amount, now) == expected


@pytest.mark.parametrize("index", range(len(_INPUTS["sweep"])))
def test_decay_presence_matches_01ac108s_breadth_and_pruning(index: int) -> None:
    raw, now = _INPUTS["sweep"][index]
    breadth, stale = _OUTPUTS["sweep"][index]
    weights, pruned = structure.decay_presence(_ledger(raw), now, AUTHOR_PRESENCE_PRUNE_FLOOR)
    assert structure.author_breadth(weights) == breadth
    assert sorted(pruned) == stale


@pytest.mark.parametrize("index", range(len(_INPUTS["voice"])))
def test_decay_presence_without_a_floor_matches_01ac108s_voice_reading(index: int) -> None:
    raw, now = _INPUTS["voice"][index]
    weights, pruned = structure.decay_presence(_ledger(raw), now, 0.0)
    assert pruned == []
    assert structure.author_breadth(weights) == _OUTPUTS["voice"][index]


@pytest.mark.parametrize("index", range(len(_INPUTS["threads"])))
def test_thread_census_matches_01ac108s_depth_and_pruning(index: int) -> None:
    raw, now = _INPUTS["threads"][index]
    depth, stale = _OUTPUTS["threads"][index]
    qualifying, pruned = structure.thread_census(_threads(raw), now)
    assert structure.thread_depth(qualifying) == depth
    assert sorted(pruned) == stale


def test_one_lagging_participant_never_makes_a_live_thread_stale() -> None:
    now = 10 * structure.THREAD_RECENCY_SECONDS
    threads = {7: {1: (3, 0.0, 1.0), 2: (3, 1.0, now - 60.0)}}
    assert structure.thread_census(threads, now)[1] == []
