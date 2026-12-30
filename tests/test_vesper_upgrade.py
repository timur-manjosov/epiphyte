"""A restored cumulative upgrade may recover an attachment, never replay the edge."""

import asyncio
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from test_clearwater import KEY, Time, archives
from test_vesper_delivery import Destination, drained, reopen
from test_vesper_recovery import confirm_png

import backup
import baseline
import bot
import clearwater
import structure as s
from test_persistence import _restore, _stored_bodies, prime


def test_pre_firstlight_life_through_commissioning_a_new_opening_and_restored_backup(tmp_path, monkeypatch):
    clock = Time()
    clock.wall += 40 * 86400
    monkeypatch.setattr(bot, "time", clock)
    monkeypatch.setattr(baseline, "time", clock)
    monkeypatch.setenv(bot.GIF_ENV, "1")
    path = Path(_restore("current_01ac108.sql", tmp_path))
    old = tmp_path / "before.db"
    restored = tmp_path / "restored.db"

    # Add an actual predecessor to the four original, untouched fixture
    # lives. Use the old table directly, before any history tables exist.
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, s.BLOOM_HEALTHY_STEPS - 1)
    assert not p.stats.in_bloom and not p.stats.bloom_count
    with closing(sqlite3.connect(path)) as db, db:
        assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='life_event'").fetchall()
        db.execute(
            "INSERT INTO plant_state(guild_id,seed,structure,step_count,moisture,last_update,"
            "channel_id,message_id) VALUES(1,42,?,?,1.0,?,100,55)",
            (json.dumps(s.serialize(p)), p.step_count, clock.wall),
        )

    original = _stored_bodies(str(path))
    assert clearwater.upgrade(path, old, KEY) == (5, 0)
    assert original == _stored_bodies(str(old)) == _stored_bodies(str(path))
    portraits, events = archives(path)
    assert len(portraits) == len(events) == 5
    assert all(row[3] == "baseline" for row in events)
    dest = Destination()

    async def open_flower():
        client = reopen(path, dest)
        try:
            assert client.state(1).structure == p
            await client.refresh_channel_message(1)
            assert dest.names == ["plant.png"]
            clock.add(3600)
            prime(client, 1, clock.wall)
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert dest.names == ["plant.png", "plant.gif"]
            assert client._openings[1].moment.displayed(clock.mono)
        finally:
            await client.close()

    asyncio.run(open_flower())
    at_stop = archives(path)
    assert at_stop[0] == portraits and at_stop[1][:-1] == events
    assert at_stop[1][-1][:5] == (1, 1, s.BLOOM_HEALTHY_STEPS, "flowering", 42)
    assert len(at_stop[1]) == len(events) + 1
    backup.backup(path, restored)
    assert clearwater.verify(restored, KEY) == baseline.verify(restored) == (5, 0)
    unexpected = Mock(side_effect=AssertionError)
    monkeypatch.setattr(bot, "_animate", unexpected)

    async def recover():
        clock.add(2 * 86400)
        client = reopen(restored, dest)
        try:
            assert not client._openings
            client._request(1, reconcile=True)
            await drained(client)
            confirm_png(client, clock, dest)
            assert client.state(1).clock.ticks == 1
            assert client.state(1).structure.stats.bloom_count == 1
            assert dest.names == ["plant.png", "plant.gif", "plant.png"]
            dest.channel.send.assert_not_awaited()
            unexpected.assert_not_called()
        finally:
            await client.close()

    asyncio.run(recover())
    assert archives(restored) == at_stop
    bodies = _stored_bodies(str(restored))
    assert bodies == _stored_bodies(str(path)) and bodies[1] != original[1]
    assert all(bodies[g] == original[g] for g in original.keys() - {1})
    assert clearwater.verify(restored, KEY) == (5, 0)
