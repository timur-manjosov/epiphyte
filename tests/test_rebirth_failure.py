"""What happens to a rebirth or a tick whose database write fails.

The storage layer makes each of them one transaction (``tests/test_atomicity.py``).
These tests cover the bot layer above it: a failed write must leave memory exactly
where the disk is, not one step ahead. Otherwise the next successful write would
persist a successor that still carries its predecessor's rings and crowd, or a
year that counts a tick the disk never recorded.
"""

from __future__ import annotations

import asyncio
import dataclasses
import sqlite3
import threading
import time

import pytest

import bot
import storage
from test_persistence import _restore

DEAD = 1003  # the fixture's dead plant
#: A Unix time inside 2026, after every timestamp in the fixture.
NOW = 1_790_000_000.0


def _boot(tmp_path) -> tuple[bot.EpiphyteClient, str]:
    """A client on the 01ac108 fixture whose dead plant is one tick from rebirth,
    with a crowd and a ring of its own on disk and in memory."""
    path = _restore("current_01ac108.sql", tmp_path)
    seed = storage.Storage(path)
    dead = seed.load_all()[DEAD]
    seed.save(dataclasses.replace(dead, dead_ticks=bot.DEAD_PHASE_TICKS - 1, last_update=NOW - 60.0))
    seed.upsert_author_presence(DEAD, 9_000_500, 0.9, NOW - 60.0)
    seed.record_year_tick(DEAD, 2026, 0.4, 7)
    seed.close()
    client = bot.EpiphyteClient()
    client._open_storage(path)
    return client, path


def _close(client: bot.EpiphyteClient) -> None:
    for guild_storage in client._guild_storages.values():
        guild_storage.close()
    if client._storage is not None:
        client._storage.close()


def _disk(path: str) -> tuple[storage.GuildState, dict, dict]:
    store = storage.Storage(path)
    try:
        return (
            store.load_all()[DEAD],
            store.load_all_author_presence().get(DEAD, {}),
            store.load_all_yearly_rings().get(DEAD, {}),
        )
    finally:
        store.close()


def test_a_failed_rebirth_changes_nothing_and_the_next_tick_retries(tmp_path) -> None:
    client, path = _boot(tmp_path)
    try:
        before_state = client._states[DEAD]
        before_crowd = dict(client._author_presence[DEAD])
        before_years = dict(client._yearly[DEAD])
        guild_storage = client._guild_storage(DEAD)
        assert guild_storage is not None
        real_rebirth = guild_storage.rebirth

        def locked(_state: storage.GuildState) -> None:
            raise sqlite3.OperationalError("database is locked")

        guild_storage.rebirth = locked  # type: ignore[method-assign]
        with pytest.raises(sqlite3.OperationalError):
            asyncio.run(client.advance_life(DEAD, NOW))

        # Memory is exactly where the disk is: still the dead plant, its crowd, its ring.
        assert client._states[DEAD] == before_state
        assert client._author_presence[DEAD] == before_crowd
        assert client._yearly[DEAD] == before_years
        disk_state, disk_crowd, disk_years = _disk(path)
        assert disk_state == before_state
        assert disk_crowd == before_crowd and disk_years == before_years

        # The dead phase has not advanced past its end, so the next tick retries.
        guild_storage.rebirth = real_rebirth  # type: ignore[method-assign]
        asyncio.run(client.advance_life(DEAD, NOW + 3600.0))
        successor = client._states[DEAD]
        assert successor.structure.generation == before_state.structure.generation + 1
        assert DEAD not in client._author_presence and DEAD not in client._yearly

        # And the successor's first growing tick records only its own year.
        asyncio.run(client.advance_life(DEAD, NOW + 7200.0))
        grown = client._states[DEAD]
    finally:
        _close(client)
    disk_state, disk_crowd, disk_years = _disk(path)
    assert disk_state == grown
    assert disk_crowd == {}
    assert {year: record.ticks for year, record in disk_years.items()} == {2026: 1}


def test_events_during_the_rebirth_write_are_neither_lost_nor_credited_to_the_dead(tmp_path) -> None:
    """A message landing while the successor is being written waters the successor
    and joins the successor's crowd. Memory and disk agree afterwards."""
    client, path = _boot(tmp_path)
    guild_storage = client._guild_storage(DEAD)
    assert guild_storage is not None
    real_rebirth = guild_storage.rebirth
    entered, release = threading.Event(), threading.Event()

    def slow(state: storage.GuildState) -> None:
        entered.set()
        release.wait(5)
        real_rebirth(state)

    guild_storage.rebirth = slow  # type: ignore[method-assign]
    watered_at = NOW + 1.0

    async def scenario() -> None:
        rebirth = asyncio.create_task(client.advance_life(DEAD, NOW))
        while not entered.is_set():
            await asyncio.sleep(0.005)
        message = asyncio.create_task(client.water_plant(DEAD, 9_000_600, watered_at))
        await asyncio.sleep(0.05)
        # The crowd is wiped as part of the rebirth; a new voice must wait for it.
        assert 9_000_600 not in client._author_presence.get(DEAD, {})
        release.set()
        await rebirth
        await message

    try:
        asyncio.run(scenario())
        reborn = client._states[DEAD]
        crowd = dict(client._author_presence[DEAD])
    finally:
        _close(client)

    assert reborn.structure.generation == 2
    assert reborn.last_update == watered_at  # the watering is part of the successor
    assert set(crowd) == {9_000_600}  # credited to the successor, the old crowd gone
    disk_state, disk_crowd, disk_years = _disk(path)
    assert disk_state == reborn
    assert set(disk_crowd) == {9_000_600}
    assert disk_years == {}


def test_a_failed_tick_write_does_not_count_the_tick_in_memory(tmp_path) -> None:
    client, path = _boot(tmp_path)
    living = 1001
    try:
        guild_storage = client._guild_storage(living)
        assert guild_storage is not None

        def full(*_args: object) -> None:
            raise sqlite3.OperationalError("database or disk is full")

        guild_storage.save_tick = full  # type: ignore[method-assign]
        before = dict(client._yearly.get(living, {}))
        with pytest.raises(sqlite3.OperationalError):
            asyncio.run(client.advance_life(living, time.time()))
        assert client._yearly.get(living, {}) == before
    finally:
        _close(client)
    store = storage.Storage(path)
    try:
        assert store.load_all_yearly_rings().get(living, {}) == before
    finally:
        store.close()
