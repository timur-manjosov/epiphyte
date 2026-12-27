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
import moisture
import storage
import structure
from test_persistence import _captured, beat, commission, prime

DEAD = 1003  # the fixture's dead plant
#: A Unix time inside 2026, after every timestamp in the fixture.
NOW = 1_790_000_000.0


def _boot(tmp_path) -> tuple[bot.EpiphyteClient, str]:
    """A client on the 01ac108 fixture whose dead plant is one tick from rebirth,
    with a crowd and a ring of its own on disk and in memory."""
    path = _captured("current_01ac108.sql", tmp_path)
    seed = storage.Storage(path)
    dead = seed.load_all()[DEAD]
    seed.save(dataclasses.replace(dead, dead_ticks=bot.DEAD_PHASE_TICKS - 1, last_update=NOW - 60.0))
    with seed._connection as db:
        db.execute("INSERT INTO author_presence VALUES(?,?,?,?)", (DEAD, 9_000_500, 0.9, NOW - 60.0))
    seed.record_year_tick(DEAD, 2026, 0.4, 7)
    seed.close()
    client = bot.EpiphyteClient()
    client._open_storage(commission(path))
    prime(client, DEAD, NOW)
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

        def locked(_state: storage.GuildState, _at: float) -> None:
            raise sqlite3.OperationalError("database is locked")

        guild_storage.rebirth = locked  # type: ignore[method-assign]
        with pytest.raises(sqlite3.OperationalError):
            asyncio.run(beat(client, DEAD, NOW))

        # Memory is exactly where the disk is: still the dead plant, its crowd, its ring.
        assert client._states[DEAD] == before_state
        assert client._author_presence[DEAD] == before_crowd
        assert client._yearly[DEAD] == before_years
        disk_state, disk_crowd, disk_years = _disk(path)
        assert disk_state == before_state
        assert disk_crowd == before_crowd and disk_years == before_years

        # The dead phase has not advanced past its end, so the next tick retries.
        guild_storage.rebirth = real_rebirth  # type: ignore[method-assign]
        asyncio.run(beat(client, DEAD, NOW + 3600.0))
        successor = client._states[DEAD]
        assert successor.structure.generation == before_state.structure.generation + 1
        assert DEAD not in client._author_presence and DEAD not in client._yearly

        # And the successor's first growing tick records only its own year.
        asyncio.run(beat(client, DEAD, NOW + 7200.0))
        grown = client._states[DEAD]
    finally:
        _close(client)
    disk_state, disk_crowd, disk_years = _disk(path)
    assert disk_state == grown
    assert disk_crowd == {}
    assert {year: record.ticks for year, record in disk_years.items()} == {2026: 1}


def test_events_during_the_rebirth_write_are_neither_lost_nor_credited_to_the_dead(tmp_path) -> None:
    """A message landing while the successor is being written waters the successor
    and joins the successor's crowd. Memory and disk agree afterwards.

    A guard, not a proof of the D1 fix: this succeeding case also passed with the
    old memory-first order. The failing-write case below is the one that does not.
    """
    client, path = _boot(tmp_path)
    guild_storage = client._guild_storage(DEAD)
    assert guild_storage is not None
    real_rebirth = guild_storage.rebirth
    entered, release = threading.Event(), threading.Event()

    def slow(state: storage.GuildState, at: float) -> None:
        entered.set()
        release.wait(5)
        real_rebirth(state, at)

    guild_storage.rebirth = slow  # type: ignore[method-assign]
    watered_at = NOW + 1.0

    async def scenario() -> None:
        rebirth = asyncio.create_task(beat(client, DEAD, NOW))
        while not entered.is_set():
            await asyncio.sleep(0.005)
        message = asyncio.create_task(client.water_plant(DEAD, 9_000_600, watered_at))
        await asyncio.sleep(0.05)
        # The crowd is wiped as part of the rebirth; a new voice must wait for it.
        assert client._person("water", DEAD, 9_000_600) not in client._author_presence.get(DEAD, {})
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
    assert set(crowd) == {client._person("water", DEAD, 9_000_600)}
    disk_state, disk_crowd, disk_years = _disk(path)
    assert disk_state == reborn
    assert set(disk_crowd) == {client._person("water", DEAD, 9_000_600)}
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
        prime(client, living, time.time())
        original = client._states[living]
        before = dict(client._yearly.get(living, {}))
        with pytest.raises(sqlite3.OperationalError):
            asyncio.run(beat(client, living, time.time()))
        assert client._yearly.get(living, {}) == before
        assert client._states[living] == original
        asyncio.run(client._store(client._states[living]))
    finally:
        _close(client)
    store = storage.Storage(path)
    try:
        assert store.load_all_yearly_rings().get(living, {}) == before
        assert store.load_all()[living] == original
    finally:
        store.close()


def _water_during_write(
    client: bot.EpiphyteClient, watered_at: float, fail: bool
) -> None:
    """Run the dead plant's rebirth tick, landing a message while its write is in
    progress; the write itself succeeds or, with ``fail``, raises afterwards."""
    guild_storage = client._guild_storage(DEAD)
    assert guild_storage is not None
    real_rebirth = guild_storage.rebirth
    entered, release = threading.Event(), threading.Event()

    def slow(state: storage.GuildState, at: float) -> None:
        entered.set()
        release.wait(5)
        if fail:
            raise sqlite3.OperationalError("database is locked")
        real_rebirth(state, at)

    guild_storage.rebirth = slow  # type: ignore[method-assign]

    async def scenario() -> None:
        rebirth = asyncio.create_task(beat(client, DEAD, NOW))
        while not entered.is_set():
            await asyncio.sleep(0.005)
        message = asyncio.create_task(client.water_plant(DEAD, 9_000_600, watered_at))
        await asyncio.sleep(0.05)
        release.set()
        try:
            await rebirth
        except sqlite3.OperationalError:
            assert fail
        await message

    try:
        asyncio.run(scenario())
    finally:
        guild_storage.rebirth = real_rebirth  # type: ignore[method-assign]


def test_a_watering_during_a_failed_rebirth_write_leaves_memory_and_disk_agreeing(tmp_path) -> None:
    """The case that separates disk-first from memory-first (review round 2, R8).

    Memory-first put the successor in memory before the write; the watering then
    landed on the successor in memory but, once the rebirth's transaction rolled
    back, on the dead plant's row on disk. This test fails on the commit before the
    D1 fix for exactly that reason. Disk-first leaves both on the dead plant, both
    with the watering, and the retry carries the watering into the successor.
    """
    client, path = _boot(tmp_path)
    watered_at = NOW + 1.0
    try:
        _water_during_write(client, watered_at, fail=True)
        in_memory = client._states[DEAD]
        assert structure.is_dead(in_memory.structure)
        assert in_memory.last_update == watered_at
        assert _disk(path)[0] == in_memory

        asyncio.run(beat(client, DEAD, NOW + 3600.0))  # the retry
        reborn = client._states[DEAD]
    finally:
        _close(client)
    assert reborn.structure.generation == 2
    assert reborn.moisture == pytest.approx(moisture.decay(in_memory.moisture, 1.0))
    assert _disk(path)[0] == reborn


def test_a_watering_survives_the_clock_stepping_back_during_the_write(tmp_path) -> None:
    """R4: a watering stamped *earlier* than the tick (an NTP step backwards) is
    still adopted into the successor, in memory and on disk, and still there after
    the next tick."""
    client, path = _boot(tmp_path)
    watered_at = NOW - 1800.0  # the clock went back half an hour mid-write
    try:
        before = client._states[DEAD]
        expected_moisture = moisture.water(
            moisture.decay(before.moisture, 3600), moisture.DEFAULT_WATER_AMOUNT
        )
        _water_during_write(client, watered_at, fail=False)
        reborn = client._states[DEAD]
        assert reborn.structure.generation == 2
        assert reborn.last_update == NOW  # preserve the later committed sample stamp
        assert reborn.moisture == pytest.approx(expected_moisture)
        assert _disk(path)[0] == reborn

        asyncio.run(beat(client, DEAD, NOW + 3600.0))  # the next, ordinary tick
        ticked = client._states[DEAD]
    finally:
        _close(client)
    assert ticked.moisture == pytest.approx(moisture.decay(expected_moisture, 3600.0))
    assert _disk(path)[0] == ticked


def test_a_cancelled_tick_write_that_still_commits_keeps_memory_and_disk_agreeing(tmp_path) -> None:
    """Second review, R6: cancellation is not a failure.

    A cancelled waiter must keep the database lock until its worker finishes
    and publish the committed body, ring and journal before propagating cancellation.
    """
    client, path = _boot(tmp_path)
    living = 1001
    guild_storage = client._guild_storage(living)
    assert guild_storage is not None
    real_save_tick = guild_storage.save_tick
    entered, release, committed = threading.Event(), threading.Event(), threading.Event()

    def slow_save_tick(*args: object) -> None:
        entered.set()
        release.wait(5)
        real_save_tick(*args)  # type: ignore[arg-type]
        committed.set()

    guild_storage.save_tick = slow_save_tick  # type: ignore[method-assign]
    now = time.time()
    year = structure.calendar_year(now)

    async def scenario() -> None:
        tick = asyncio.create_task(beat(client, living, now))
        while not entered.is_set():
            await asyncio.sleep(0.005)
        tick.cancel()
        await asyncio.sleep(0)
        assert client._guild_db_lock(living).locked()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await tick
        assert committed.is_set()

    try:
        before = client._yearly.get(living, {}).get(year)
        asyncio.run(scenario())
        in_memory = client._yearly[living][year]
    finally:
        _close(client)
    store = storage.Storage(path)
    try:
        on_disk = store.load_all_yearly_rings()[living][year]
    finally:
        store.close()
    assert in_memory.ticks == (before.ticks if before else 0) + 1
    assert on_disk == in_memory
