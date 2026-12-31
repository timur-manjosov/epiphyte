"""Tests that multi-row writes commit as one unit.

A rebirth (successor + four wiped tables) and a grown tick (body + year record)
each describe one event. These tests make the database fail between the
statements of each and check that nothing was half-applied, then run both
through the bot against a real file.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import sqlite3
from typing import Any

import pytest

import bot
import moisture
import storage
import structure
from test_persistence import _captured, beat, commission


class _FailOn:
    """A connection proxy that raises on the first statement containing ``marker``."""

    def __init__(self, raw: sqlite3.Connection, marker: str) -> None:
        self._raw = raw
        self._marker = marker

    def __getattr__(self, name: str) -> Any:
        return getattr(self._raw, name)

    def __enter__(self) -> Any:
        return self._raw.__enter__()

    def __exit__(self, *exc: Any) -> Any:
        return self._raw.__exit__(*exc)

    def execute(self, sql: str, *args: Any) -> Any:
        if self._marker in sql:
            raise sqlite3.OperationalError("simulated failure mid-transaction")
        return self._raw.execute(sql, *args)


def _counts(path: str, guild_id: int) -> dict[str, int]:
    connection = sqlite3.connect(path)
    try:
        return {
            table: connection.execute(
                f"SELECT count(*) FROM {table} WHERE guild_id = ?", (guild_id,)
            ).fetchone()[0]
            for table in (
                "author_presence",
                "reactor_presence",
                "voice_presence",
                "yearly_ring",
                "daily_activity",
                "thread_activity",
            )
        }
    finally:
        connection.close()


def _body(path: str, guild_id: int) -> str:
    connection = sqlite3.connect(path)
    try:
        return connection.execute(
            "SELECT structure FROM plant_state WHERE guild_id = ?", (guild_id,)
        ).fetchone()[0]
    finally:
        connection.close()


def _successor(store: storage.Storage) -> storage.GuildState:
    """Give the guild with populated ledgers a real dead predecessor and a related heir."""
    state = store.load_all()[1001]
    dead = structure.grow(state.structure, structure.genome_from_seed(state.structure.seed), 0.0, 500)
    assert structure.is_dead(dead)
    with store._connection as db:
        db.execute(
            "UPDATE plant_state SET structure=?, step_count=? WHERE guild_id=1001",
            (json.dumps(structure.serialize(dead)), dead.step_count),
        )
    return dataclasses.replace(state, structure=structure.germinate_successor(dead), dead_ticks=0)


def test_a_rebirth_that_fails_midway_changes_nothing(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    store = storage.Storage(path)
    successor = _successor(store)
    before_body, before_counts = _body(path, 1001), _counts(path, 1001)
    store._connection = _FailOn(store._connection, "DELETE FROM yearly_ring")  # type: ignore[assignment]
    with pytest.raises(sqlite3.OperationalError):
        store.rebirth(successor)
    store.close()
    assert _body(path, 1001) == before_body
    assert _counts(path, 1001) == before_counts


def test_a_rebirth_wipes_exactly_the_plants_own_records(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    store = storage.Storage(path)
    before = _counts(path, 1001)
    successor = _successor(store)
    store.rebirth(successor)
    store.close()
    after = _counts(path, 1001)
    assert {
        table: after[table]
        for table in ("author_presence", "reactor_presence", "voice_presence", "yearly_ring")
    } == {
        "author_presence": 0,
        "reactor_presence": 0,
        "voice_presence": 0,
        "yearly_ring": 0,
    }
    assert after["daily_activity"] == before["daily_activity"] > 0
    assert after["thread_activity"] == before["thread_activity"] > 0
    assert _counts(path, 1002)["author_presence"] == 1  # another guild is untouched


def test_a_tick_that_fails_midway_counts_no_year_tick(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    store = storage.Storage(path)
    state = store.load_all()[1001]
    state = dataclasses.replace(
        state,
        structure=structure.grow(state.structure, structure.genome_from_seed(state.structure.seed), 0.0, 1),
    )
    before_years = store.load_all_yearly_rings()[1001]
    store._connection = _FailOn(store._connection, "INSERT INTO plant_state")  # type: ignore[assignment]
    with pytest.raises(sqlite3.OperationalError):
        store.save_tick(state, 2026, 0.0, 3)
    store._connection = store._connection._raw  # type: ignore[attr-defined]
    assert store.load_all_yearly_rings()[1001] == before_years
    store.close()


def test_a_tick_stores_body_and_year_together(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    store = storage.Storage(path)
    state = store.load_all()[1001]
    grown = dataclasses.replace(
        state,
        structure=structure.grow(state.structure, structure.genome_from_seed(state.structure.seed), 0.0, 1),
    )
    store.save_tick(grown, 2026, 0.0, 3)
    assert store.load_all()[1001] == grown
    record = store.load_all_yearly_rings()[1001][2026]
    assert (record.ticks, record.wood_lost) == (2, 5)
    assert record.moisture_sum == pytest.approx(0.61)
    wet = dataclasses.replace(
        grown,
        structure=structure.grow(grown.structure, structure.genome_from_seed(grown.structure.seed), 0.5, 1),
    )
    store.save_tick(wet, 2026, 0.5, 0)
    assert store.load_all_yearly_rings()[1001][2026].moisture_sum == pytest.approx(0.61 + 0.5)
    store.close()


# --- through the bot -------------------------------------------------------------------


def _client(path: str) -> bot.EpiphyteClient:
    client = bot.EpiphyteClient()
    client._open_storage(commission(path))
    return client


def _close(client: bot.EpiphyteClient) -> None:
    for guild_storage in client._guild_storages.values():
        guild_storage.close()
    if client._storage is not None:
        client._storage.close()


def test_the_bots_rebirth_wipes_memory_and_disk_together(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    client = _client(path)
    dead = client._states[1003]
    client._states[1003] = dataclasses.replace(dead, dead_ticks=bot.DEAD_PHASE_TICKS - 1)
    client._author_presence[1003] = {9_000_077: (0.5, 0.0)}
    client._yearly[1003] = {2026: structure.YearRecord(2026, 10, 5.0, 3)}
    try:
        asyncio.run(beat(client, 1003, dead.last_update + 60.0))
        successor = client._states[1003]
        assert successor.structure.generation == dead.structure.generation + 1
        assert 1003 not in client._author_presence and 1003 not in client._yearly
    finally:
        _close(client)
    reloaded = storage.Storage(path)
    try:
        assert reloaded.load_all()[1003] == successor
        assert 1003 not in reloaded.load_all_author_presence()
        assert 1003 not in reloaded.load_all_yearly_rings()
    finally:
        reloaded.close()


def test_the_bots_tick_persists_body_and_year_record(tmp_path) -> None:
    path = _captured("current_01ac108.sql", tmp_path)
    client = _client(path)
    state = client._states[1001]
    now = state.last_update + 3600.0
    try:
        asyncio.run(beat(client, 1001, now))
        grown = client._states[1001]
        year = structure.calendar_year(now)
        in_memory = client._yearly[1001][year]
    finally:
        _close(client)
    assert grown.structure.step_count == state.structure.step_count + 1
    assert grown.moisture == pytest.approx(moisture.decay(state.moisture, 3600.0))
    reloaded = storage.Storage(path)
    try:
        assert reloaded.load_all()[1001] == grown
        assert reloaded.load_all_yearly_rings()[1001][year] == in_memory
    finally:
        reloaded.close()
