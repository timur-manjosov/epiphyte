"""Offline commissioning, integrity and the human input boundary."""

from __future__ import annotations

import asyncio
import json
import sqlite3
import subprocess
import sys
import threading
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

import backup
import bot
import clearwater
import history
import identity
import ledger
import moisture
import observation
import storage
import structure
from test_persistence import _captured, _commissioned, _restore, _stored_bodies

NOW = 1_798_761_600.0
USER = 8_470_000_123_456_789
KEY = bytes(range(32))  # synthetic only


class Time:
    wall = NOW
    mono = 0.0

    def time(self):
        return self.wall

    def monotonic(self):
        return self.mono

    def add(self, seconds):
        self.wall += seconds
        self.mono += seconds


def client_at(path, clock, monkeypatch):
    client = bot.EpiphyteClient()
    client._open_storage(str(path))
    monkeypatch.setattr(bot, "time", clock)
    client._online = True
    client.refresh_channel_message = AsyncMock()
    for guild in client._states:
        client._resume(guild)
    return client


@pytest.fixture
def live(tmp_path, monkeypatch):
    clock = Time()
    path = tmp_path / "plants.db"
    client = client_at(path, clock, monkeypatch)
    asyncio.run(client.germinate_plant(1, 100, clock.wall))
    yield client, clock, path
    asyncio.run(client._close_storage())


def person(user=USER, bot=False):
    return NS(id=user, bot=bot, system=False, guild=NS(id=1, afk_channel=None))


def visible_guild():
    channel = NS(permissions_for=lambda _: NS(view_channel=True))
    return NS(id=1, unavailable=False, me=object(), channels=[channel])


def message(i=1, actor=None):
    return NS(
        id=i,
        guild=NS(id=1),
        webhook_id=None,
        application_id=None,
        author=actor or person(),
        type=discord.MessageType.default,
        channel=NS(id=100),
    )


def reaction(i=2):
    return NS(guild_id=1, message_id=i, message_author_id=USER + 1, user_id=USER, member=person())


def test_scoped_pseudonyms_and_domains():
    outputs = {
        identity.pseudonym(KEY, d, g, u)
        for d in identity.DOMAINS
        for g, u in ((1, 23), (12, 3), (12, 23), (1, 3))
    }
    assert len(outputs) == 16 and all(type(b) is bytes and len(b) == 32 for b in outputs)
    assert identity.pseudonym(KEY, "water", 1, 23) == identity.pseudonym(identity.read_key(), "water", 1, 23)
    assert identity.replay(KEY, 1, 23) not in outputs
    for invalid in [True, 0, -1, 1.0, 2**63, "1"]:
        with pytest.raises(ValueError):
            identity.pseudonym(KEY, "water", 1, invalid)


@pytest.mark.parametrize("data", [None, b"", b"x" * 32, b"x" * 33, b"short", KEY])
def test_bad_provisioning_fails_before_file_creation(tmp_path, monkeypatch, caplog, data):
    name = tmp_path / "test.key"
    monkeypatch.setenv(identity.KEY_ENV, str(name))
    if data is not None:
        name.write_bytes(data)
        name.chmod(0o644 if data == KEY else 0o600)
    with pytest.raises(identity.KeyErrorConfig):
        bot.EpiphyteClient()._open_storage(str(tmp_path / "new.db"))
    assert not (tmp_path / "new.db").exists()
    assert KEY.hex() not in caplog.text and "short" not in caplog.text


def archives(p):
    with closing(sqlite3.connect(p)) as db:
        return [
            db.execute(f"SELECT * FROM {name} ORDER BY rowid").fetchall()
            for name in ("plant_portrait", "life_event")
        ]


@pytest.mark.parametrize("firstlight", [False, True])
@pytest.mark.parametrize("fixture", ["current_01ac108.sql", "legacy_phase7.sql"])
def test_real_cli_cumulative_backup_restore(tmp_path, firstlight, fixture):
    path = Path((_captured if firstlight else _restore)(fixture, tmp_path))
    original = _stored_bodies(str(path))
    if firstlight:
        before = archives(path)
    copy = tmp_path / "original.db"

    def run(*args):
        return subprocess.run(
            [sys.executable, "clearwater.py", str(path), *map(str, args)],
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    assert "Quarantined 0" in run("--backup", copy)
    backup.verify(copy)
    assert original == _stored_bodies(str(copy)) == _stored_bodies(str(path))
    if firstlight:
        assert archives(path) == before
    after = archives(path)
    assert all(KEY.hex() not in str(a) and str(USER) not in str(a) for a in after)
    assert "Quarantined 0" in run("--verify")
    assert "Quarantined 0" in run("--backup", copy)
    assert archives(path) == after
    restored = backup.backup(path, tmp_path / "recovered.db")
    assert clearwater.verify(restored, KEY) == (len(original), 0)
    assert archives(restored) == after
    with pytest.raises(identity.KeyErrorConfig):
        clearwater.verify(path, bytes(reversed(KEY)))
    with closing(sqlite3.connect(path)) as db:
        for table, col in ledger.PEOPLE.values():
            assert not db.execute(f"SELECT 1 FROM {table} WHERE typeof({col})!='blob'").fetchall()
        if len(original) == 4:
            assert db.execute(
                "SELECT weight,last_seen FROM author_presence WHERE author_id=?",
                (identity.pseudonym(KEY, "water", 1001, 9_000_001),),
            ).fetchone() == (0.35, 1_782_863_000.0)
        with pytest.raises(sqlite3.OperationalError, match="cw_writer"):
            db.execute("UPDATE plant_state SET moisture=0 WHERE guild_id=1001")
        with pytest.raises(sqlite3.OperationalError):
            db.execute("INSERT INTO author_presence VALUES(1,22,0.5,2)")


@pytest.mark.parametrize("mode", ["collision", "mixed", "interrupted"])
def test_no_half_identity_pass(tmp_path, monkeypatch, mode):
    path = Path(_captured("current_01ac108.sql", tmp_path))
    before = archives(path)
    with closing(storage.Storage(str(path))) as store:
        db = store._connection
        if mode == "mixed":
            with db:
                db.execute("UPDATE voice_presence SET user_id=zeroblob(32)")
        elif mode == "collision":
            monkeypatch.setattr(identity, "pseudonym", lambda *_: bytes(32))
        else:
            db.execute(
                "CREATE TEMP TRIGGER fail BEFORE UPDATE ON thread_activity "
                "BEGIN SELECT RAISE(ABORT,'stop'); END"
            )
        rows = list(db.execute("SELECT * FROM author_presence"))
        with pytest.raises((ValueError, sqlite3.IntegrityError)):
            store.commission(KEY)
        assert not ledger.exists(db)
        assert list(db.execute("SELECT * FROM author_presence")) == rows
        assert archives(path) == before
    with pytest.raises(history.HistoryError):
        bot.EpiphyteClient()._open_storage(str(path))


@pytest.mark.parametrize(
    ("field", "bad"),
    [
        ("x", float("inf")),
        ("y", float("-inf")),
        ("axis_angle", True),
        ("angle", "90"),
        ("id", False),
        ("birth_step", -1),
        ("order", 1.1),
        ("parent_id", 0),
    ],
)
def test_node_contract(field, bad):
    body = structure.serialize(structure.germinate(31))
    body["nodes"][0][field] = bad
    with pytest.raises(storage.UnreadableBodyError):
        storage.decode_structure(json.dumps(body))
    body = structure.serialize(structure.germinate(31))
    body["nodes"][0]["x"] = 0
    assert storage.decode_structure(json.dumps(body)).nodes[0].x == 0


@pytest.mark.parametrize(
    ("field", "bad"),
    [
        ("generation", False),
        ("generation", 2),
        ("seed", 2**63),
        ("parent_seed", 42),
        ("step_count", 1.0),
        ("lineage_blooms", -1),
        ("active_tips", []),
        ("stats", {"in_bloom": 1}),
        ("stats", {"healthy_steps": True}),
        ("stats", {"bloom_intensity": float("nan")}),
    ],
)
def test_body_contract(field, bad):
    body = structure.serialize(structure.germinate(31))
    body[field] = bad
    with pytest.raises(storage.UnreadableBodyError):
        storage.decode_structure(json.dumps(body))


def test_false_successor_and_tip_cache(tmp_path):
    with closing(storage.Storage(_captured("current_01ac108.sql", tmp_path))) as store:
        state = store.load_all()[1001]
        plant = state.structure
        with pytest.raises(ValueError):
            structure.validate(replace(plant, active_tips=(False,)))
        grown = structure.grow(plant, structure.genome_from_seed(plant.seed), 0.7, 1)
        shifted = replace(grown, nodes=(replace(grown.nodes[0], x=80), *grown.nodes[1:]))
        with pytest.raises(ValueError):
            store.save_tick(replace(state, structure=shifted), 2026, 0.7, 0)
        with pytest.raises(history.HistoryError):
            store.save_tick(replace(state, structure=grown, last_update=0), 2026, 0.7, 0)
        dead = store.load_all()[1003].structure
        with pytest.raises(ValueError):
            structure.validate_continuation(
                dead,
                replace(
                    dead, nodes=(replace(dead.nodes[0], state=structure.NodeState.WOODY), *dead.nodes[1:])
                ),
            )
        assert store.load_all()[1001] == state


@pytest.mark.parametrize(
    "change",
    [
        "UPDATE plant_state SET moisture=3",
        "UPDATE plant_state SET seed=42",
        "UPDATE observation SET elapsed=-1",
        "UPDATE life_event SET observed_at=-1",
        "UPDATE plant_portrait SET png=x'00'",
        "UPDATE yearly_ring SET ticks=-1",
        "UPDATE author_presence SET weight=2",
    ],
)
def test_isolated_guard_on_all_connections(tmp_path, change):
    path = _commissioned("current_01ac108.sql", tmp_path)
    with closing(sqlite3.connect(path)) as db, db:
        db.create_function("cw_writer", 1, lambda _: 1)  # deliberate fixture damage
        db.execute(change + " WHERE guild_id=1001")
    client = bot.EpiphyteClient()
    client._open_storage(path)
    assert set(client._quarantined) == {1001} and len(client._states) == 3
    store = client._guild_storage(1001)
    db = store._connection
    state = replace(client.state(1004), guild_id=1001)
    for operation in (
        lambda: store.save(state),
        lambda: store.save_moisture(state),
        lambda: store.save_tick(state, 2026, 0, 0),
        lambda: store.rebirth(state),
        lambda: store.contribute(state, [], NOW, None, None, False),
        lambda: store.delete_author_presence(1001, [bytes(32)]),
        lambda: store.prune_thread_activity(1001, NOW),
        lambda: store.expire(1001, NOW),
        lambda: store.checkpoint_time(1001, state.clock),
        lambda: store.route(state, ledger.Receipt("failed")),
    ):
        with pytest.raises(history.HistoryError):
            operation()
    with pytest.raises(sqlite3.IntegrityError), db:
        history.record(db, 1001, state.structure, NOW, "death")
    store.expire(1004, NOW)
    asyncio.run(client._close_storage())


@pytest.mark.parametrize(
    "case",
    [
        "DM",
        "unknown",
        "bot",
        "own",
        "webhook",
        "application",
        "system",
        "starter",
        "system_user",
        "unknown_actor",
        "command",
    ],
)
def test_ineligible_messages_never_sample(live, case):
    client, clock, _ = live
    msg = message()
    if case == "DM":
        msg.guild = None
    if case == "unknown":
        msg.guild.id = 42
    if case == "bot":
        msg.author.bot = True
    if case == "own":
        client._connection.user = person()
    if case == "webhook":
        msg.webhook_id = 123
    if case == "application":
        msg.application_id = 123
    if case == "system":
        msg.type = discord.MessageType.pins_add
    if case == "starter":
        msg.type = discord.MessageType.thread_starter_message
    if case == "system_user":
        msg.author.system = True
    if case == "unknown_actor":
        msg.author.bot = None
    if case == "command":
        msg.type = discord.MessageType.chat_input_command
    state = client.state(1)
    clock.add(30)
    asyncio.run(client.on_message(msg))
    assert state == client.state(1) and not client._windows


def test_reactions_thread_wind_and_replay(live, monkeypatch):
    client, clock, path = live
    t = MagicMock(spec=discord.Thread)
    t.id, t.guild, t.owner, t.owner_id = 88, NS(id=1), person(bot=True), USER
    asyncio.run(client.on_thread_create(t))
    asyncio.run(client.on_typing(t, t.owner, None))
    assert not client._thread_activity and not client._typing
    t.owner = person()
    asyncio.run(client.on_thread_create(t))
    asyncio.run(client.on_typing(t, t.owner, None))
    assert client._wind(1, clock.wall)
    m = message()
    m.channel, m.type = t, discord.MessageType.reply
    asyncio.run(client.on_message(m))
    asyncio.run(client.on_message(m))
    assert list(client._thread_activity[1][88].values()) == [(1, NOW, NOW)]
    for member in [None, person(bot=True), person(USER + 1), person(bot=None)]:
        r = reaction()
        r.member = member
        asyncio.run(client.on_raw_reaction_add(r))
    r = reaction()
    r.message_author_id = USER
    asyncio.run(client.on_raw_reaction_add(r))
    assert not client._reactor_presence
    asyncio.run(client.on_raw_reaction_add(reaction()))
    asyncio.run(client._close_storage())
    reopened = client_at(path, clock, monkeypatch)
    asyncio.run(reopened.on_raw_reaction_add(reaction()))
    asyncio.run(reopened.on_message(m))
    assert reopened._daily_activity == {1: {structure.day_bucket(NOW): 1}}
    assert [w.count for w in reopened._reaction_windows.values()] == [1]
    asyncio.run(reopened.on_raw_reaction_add(reaction(3)))
    assert list(reopened._reactor_presence[1].values()) == [(pytest.approx(0.075), NOW)]
    assert not reopened._typing
    asyncio.run(reopened._close_storage())


def test_atomic_limits_concurrent_restart_expire(live, monkeypatch):
    client, clock, path = live
    store = client._guild_storage(1)
    db = store._connection
    db.execute("CREATE TEMP TRIGGER fail BEFORE INSERT ON daily_activity BEGIN SELECT RAISE(ABORT,'x'); END")
    before = client.state(1)
    with pytest.raises(sqlite3.IntegrityError):
        asyncio.run(client.on_message(message()))
    assert not client._windows and client.state(1) == before == store.load_all()[1]
    assert not store.contributions() and not list(db.execute("SELECT * FROM replay"))
    db.execute("DROP TRIGGER fail")

    async def concurrent():
        await asyncio.gather(
            *(client.on_message(message(i)) for i in range(1, 22)),
            client.on_message(message(1)),
            client.on_message(message(22, person(USER + 1))),
        )

    asyncio.run(concurrent())
    assert sorted(w.count for w in client._windows.values()) == [1, 21]
    assert 0.14999 < client.state(1).moisture <= 0.15
    assert all(isinstance(row[2], bytes) for row in store.contributions())
    assert str(USER) not in "\n".join(db.iterdump())
    asyncio.run(client._close_storage())
    client = client_at(path, clock, monkeypatch)
    asyncio.run(client.on_message(message(23)))
    assert sorted(w.count for w in client._windows.values()) == [1, 22]
    clock.add(moisture.WATERING_WINDOW_SECONDS)
    asyncio.run(client._close_storage())
    client = client_at(path, clock, monkeypatch)
    asyncio.run(client.metabolic_tick())
    assert not client._windows and not client._storage.contributions()
    asyncio.run(client.on_message(message(24)))
    assert client.state(1).moisture == pytest.approx(0.20, abs=1e-6)
    asyncio.run(client._close_storage())


@pytest.mark.parametrize("fail", [True, False])
def test_cancelled_input_waits_for_sql(live, monkeypatch, fail):
    client, _, _ = live
    store = client._guild_storage(1)
    commit = store.contribute
    entered, go = threading.Event(), threading.Event()

    def blocked(*args):
        entered.set()
        assert go.wait(4)
        if fail:
            raise sqlite3.OperationalError("interrupted")
        return commit(*args)

    monkeypatch.setattr(store, "contribute", blocked)

    async def run():
        task = asyncio.create_task(client.on_message(message()))
        assert await asyncio.to_thread(entered.wait, 4)
        task.cancel()
        go.set()
        with pytest.raises(sqlite3.OperationalError if fail else asyncio.CancelledError):
            await task
        assert store.load_all()[1] == client.state(1)
        assert bool(store.contributions()) == bool(client._windows) == (not fail)

    asyncio.run(run())


async def advance(client, clock, seconds, guild=1):
    while seconds > 0:
        n = min(150, seconds)
        clock.add(n)
        await client.advance_life(guild, clock.wall)
        seconds -= n


@pytest.mark.parametrize("gap", [3600, 9 * 86400, 400 * 86400])
def test_silence_disconnect_resume_and_replay(live, gap):
    client, clock, _ = live
    guild = visible_guild()
    client._connection._guilds[1] = guild

    async def run():
        await client.on_message(message())
        await advance(client, clock, 3450)
        state = client.state(1)
        await client.on_disconnect()
        clock.add(gap)
        await client.on_message(message(2))
        await client.metabolic_tick()
        assert state == client.state(1) and not client._yearly
        assert client._display(state, clock.wall) == moisture.decay(0.05, 3450)
        await client.on_resumed()
        await client.on_message(message())
        if gap == 3600:
            assert client.state(1).moisture == 0.05  # still inside replay horizon
        else:
            assert client.state(1).moisture > 0.05
        clock.add(150)
        await client.advance_life(1, clock.wall)
        ticked = client.state(1)
        assert ticked.structure.step_count == ticked.clock.ticks == 1
        await client.advance_life(1, clock.wall)
        assert ticked == client.state(1)
        assert list(client._yearly[1]) == [structure.calendar_year(clock.wall)]
        assert next(iter(client._yearly[1].values())).ticks == 1
        if gap == 3600:
            assert ticked.moisture == pytest.approx(moisture.decay(0.05, 3600))

    asyncio.run(run())


def test_crash_and_controlled_stop_do_not_lease_time(tmp_path, monkeypatch):
    clock = Time()
    path = tmp_path / "test.db"
    first = client_at(path, clock, monkeypatch)
    asyncio.run(first.germinate_plant(1, 100, clock.wall))
    asyncio.run(first.on_message(message()))
    asyncio.run(advance(first, clock, 3300))
    checkpoint = first.state(1)
    clock.add(60)
    # Copy an open writer, simulating loss of all pending process state.
    restored = backup.backup(path, tmp_path / "restart.db")
    asyncio.run(first.close())
    clock.add(86400)
    for name in (path, restored):
        restart = client_at(name, clock, monkeypatch)
        assert checkpoint == restart.state(1)
        asyncio.run(advance(restart, clock, 300))
        assert restart.state(1).clock.ticks == 1
        assert restart.state(1).moisture == pytest.approx(moisture.decay(0.05, 3600))
        asyncio.run(restart.close())


def test_ready_twice_unavailable_and_unknown_clock_jumps(live):
    client, clock, _ = live
    guild = visible_guild()
    client._connection._guilds[1] = guild
    client._rotate_presence = MagicMock()
    client._clear_guild_command_duplicates = AsyncMock()

    async def run():
        await client.on_ready()
        clock.add(30)
        await client.on_ready()
        await client.advance_life(1, clock.wall)
        assert client.state(1).clock.elapsed == 30
        guild.unavailable = True
        await client.on_guild_unavailable(guild)
        clock.add(7200)
        await client.metabolic_tick()
        assert client.state(1).clock.elapsed == 30
        guild.unavailable = False
        await client.on_guild_available(guild)
        for jump in (-3600, 7200, 10**9):
            clock.wall += jump
            await client.advance_life(1, clock.wall)
            assert client.state(1).clock.elapsed == 30
        clock.add(600)
        await client.advance_life(1, clock.wall)
        assert client.state(1).clock.elapsed == 30
        clock.add(120)
        await client.advance_life(1, clock.wall)
        assert client.state(1).clock.elapsed == 150

    asyncio.run(run())


@pytest.mark.parametrize("invalid", [-1, False, "0", float("nan"), float("inf"), 253402300800])
def test_bad_calendar_or_counter(invalid):
    with pytest.raises(ValueError):
        observation.Clock(invalid)
    with pytest.raises(ValueError):
        observation.Clock(NOW, 0, 0, invalid)
    assert observation.Clock(253402300799).ticks == 0


def test_late_step_before_watering_and_durable_retry(live, monkeypatch):
    client, clock, path = live

    async def run():
        await advance(client, clock, 3570)
        clock.add(150)
        await client.on_message(message())
        await client.on_message(message())
        state = client.state(1)
        assert state.clock.elapsed == 3720 and state.clock.ticks == 1
        assert next(iter(client._yearly[1].values())).moisture_sum == 0
        assert state.moisture == 0.05
        await advance(client, clock, 3480)
        assert client.state(1).clock.ticks == 2
        await client._close_storage()

    asyncio.run(run())
    reopened = client_at(path, clock, monkeypatch)
    asyncio.run(reopened.advance_life(1, clock.wall))
    assert reopened.state(1).clock.ticks == 2 and next(iter(reopened._yearly[1].values())).ticks == 2
    asyncio.run(reopened._close_storage())


def test_voice_is_observed_once_per_room_and_survives_as_a_cap(live, monkeypatch):
    client, clock, path = live

    def state(channel, mute=False):
        return NS(channel=channel, mute=mute, self_mute=False, deaf=False, self_deaf=False)

    async def join(c, who, mute=False):
        await c.on_voice_state_update(who, state(None), state(NS(id=50), mute))

    async def run():
        await join(client, person())
        await join(client, person(USER + 1, True))
        await join(client, person(USER + 2), True)
        await advance(client, clock, 900)
        assert not client._voice_windows
        await join(client, person(USER + 3))
        await join(client, person(USER + 3))
        await advance(client, clock, 900)
        assert [w.count for w in client._voice_windows.values()] == [1, 1]
        await client.on_disconnect()
        clock.add(14400)
        await client._close_storage()
        reopened = client_at(path, clock, monkeypatch)
        assert not reopened._voice_sessions
        await join(reopened, person())
        await advance(reopened, clock, 900)
        assert [w.count for w in reopened._voice_windows.values()] == [1, 1]
        await join(reopened, person(USER + 3))
        await advance(reopened, clock, 900)
        assert [w.count for w in reopened._voice_windows.values()] == [2, 2]
        await reopened._close_storage()

    asyncio.run(run())


def test_expiring_bounded_replay(live, monkeypatch):
    client, clock, _ = live
    monkeypatch.setattr(ledger, "MAX_REPLAY", 3)
    for i in range(1, 20):
        asyncio.run(client.on_message(message(i)))
    db = client._storage._connection
    assert db.execute("SELECT COUNT(*) FROM replay").fetchone()[0] == 3
    clock.add(ledger.RETENTION + 1)
    asyncio.run(client.on_disconnect())
    asyncio.run(client.metabolic_tick())
    for name in ["replay", "author_presence", "contribution", "daily_activity"]:
        assert not list(db.execute(f"SELECT * FROM {name}"))


def test_last_visible_channel_and_queued_disconnect(live):
    client, clock, _ = live
    guild = visible_guild()
    client._connection._guilds[1] = guild
    other = NS(id=102, guild=guild)

    async def run():
        await advance(client, clock, 60)
        async with client._serial(1):
            queued = asyncio.create_task(client.on_message(message()))
            await asyncio.sleep(0)
            visible = guild.channels
            guild.channels = []
            await client.on_guild_channel_delete(other)
            clock.add(120)
            assert 1 not in client._boundaries
            guild.channels = visible
            await client.on_guild_channel_create(other)
        await queued
        await advance(client, clock, 60)
        assert not client._windows
        assert client.state(1).clock.elapsed == 120
        await client.on_message(message(2))
        assert client.state(1).moisture == 0.05

    asyncio.run(run())


def test_same_instant_does_not_authorize_stale_quote(live):
    client, clock, _ = live
    store = client._guild_storage(1)
    actor = client._person("water", 1, USER)
    credit, _ = client._quote(1, "water", actor, clock.wall)
    asyncio.run(client.on_message(message()))
    first = client.state(1)
    with pytest.raises(ValueError, match="Stale contribution"):
        store.contribute(first, [credit], clock.wall, bytes(32), None, True)
    credit, _ = client._quote(1, "water", actor, clock.wall)
    with pytest.raises(ValueError, match="Stale moisture"):
        store.contribute(first, [credit], clock.wall, bytes(32), None, True)
    assert store.load_all()[1] == first
    assert len(list(store._connection.execute("SELECT * FROM replay"))) == 1
    assert store.contributions()[0][-1] == 1


def test_bad_step_sample_rolls_back_clock_and_year(live):
    client, clock, _ = live
    asyncio.run(advance(client, clock, 3540))
    store = client._guild_storage(1)
    state = client.state(1)
    clock.add(60)
    target = state.clock.progress(clock.wall, 60)
    grown = structure.grow(state.structure, structure.genome_from_seed(state.structure.seed), 0, 1)
    invalid = replace(state, structure=grown, last_update=clock.wall, moisture=1.0, clock=target)
    with pytest.raises(history.HistoryError, match="Inconsistent observed sample"):
        store.save_tick(invalid, structure.calendar_year(clock.wall), 1.0, 0)
    assert store.load_all()[1] == state and not store.load_all_yearly_rings()
    asyncio.run(client.advance_life(1, clock.wall))
    assert store.load_all()[1].clock.ticks == 1


def test_fragment_expiry_and_failed_departure(live, monkeypatch):
    client, clock, _ = live

    def voice(channel, suppressed=False):
        return NS(
            channel=channel, mute=False, self_mute=False, deaf=False, self_deaf=False, suppress=suppressed
        )

    async def run():
        room = voice(NS(id=50))
        await client.on_voice_state_update(person(), voice(None), room)
        await client.on_voice_state_update(person(USER + 1), voice(None), voice(room.channel, True))
        await advance(client, clock, 60)
        assert not client._voice_seconds
        await client.on_voice_state_update(person(USER + 2), voice(None), room)
        await advance(client, clock, 60)
        assert list(client._voice_seconds.values()) == [60, 60]
        client._prune_watering_windows(clock.wall + 86400)
        assert not client._voice_seconds and not client._fragment_at
        monkeypatch.setattr(
            client, "_checkpoint_observation", AsyncMock(side_effect=sqlite3.OperationalError)
        )
        with pytest.raises(sqlite3.OperationalError):
            await client.on_voice_state_update(person(), room, voice(None))
        assert not client._voice_sessions

    asyncio.run(run())


def test_error_filter_leaves_context_only():
    import logging

    exc = ValueError(str(USER))
    record = logging.LogRecord("epiphyte", 40, "", 1, "Guild %s", (1,), (ValueError, exc, None))
    assert bot._private_errors(record)
    assert logging.Formatter().format(record) == "Guild 1 (ValueError)"


def test_uncommissioned_startup_is_read_only(tmp_path):
    path = _restore("legacy_phase7.sql", tmp_path)

    def schema():
        with closing(sqlite3.connect(path)) as db:
            return list(db.execute("SELECT name,sql FROM sqlite_master ORDER BY name"))

    before = schema()
    with pytest.raises(history.HistoryError, match="baseline"):
        bot.EpiphyteClient()._open_storage(path)
    assert schema() == before


def test_empty_day_requires_observed_coverage(live, monkeypatch):
    client, clock, _ = live
    day = structure.day_bucket(NOW) - 1
    with client._storage._connection as db:
        db.execute("INSERT INTO coverage VALUES(?,?,?)", (1, day, 86400))
        db.execute("INSERT INTO coverage VALUES(?,?,?)", (1, day - 1, 45000))
    client._daily_activity[1] = {day - 2: 5}
    values = []
    monkeypatch.setattr(structure, "temporal_rhythm", lambda counts: values.extend(counts))
    asyncio.run(client._guild_rhythm(1, clock.wall))
    assert values == [5, 0]


def test_shutdown_waits_for_succession(tmp_path, monkeypatch):
    from test_rebirth_failure import DEAD, NOW, _boot

    client, path = _boot(tmp_path)
    store = client._guild_storage(DEAD)
    rebirth = store.rebirth
    started, release = threading.Event(), threading.Event()

    def hold(*args):
        started.set()
        assert release.wait(5)
        rebirth(*args)

    monkeypatch.setattr(store, "rebirth", hold)

    async def run():
        task = asyncio.create_task(client.advance_life(DEAD, NOW))
        assert await asyncio.to_thread(started.wait, 4)
        closing_task = asyncio.create_task(client.close())
        await asyncio.sleep(0.02)
        assert not closing_task.done()
        release.set()
        await asyncio.wait_for(asyncio.gather(task, closing_task), 4)

    asyncio.run(run())
    assert client.shutdown_failure() is None
    with closing(storage.Storage(path)) as db:
        state = db.load_all()[DEAD]
        assert state == client.state(DEAD) and state.structure.generation == 2
        assert state.clock.ticks == 1
        assert (
            db._connection.execute(
                "SELECT count(*) FROM plant_portrait WHERE guild_id=? AND kind='final'", (DEAD,)
            ).fetchone()[0]
            == 1
        )
