"""Firstlight continuity, using only synthetic rows, real WAL and offline portraits."""

from __future__ import annotations

import asyncio
import json
import sqlite3
import threading
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

import backup
import baseline
import bot
import history
import moisture
import render
import storage
import structure
from test_persistence import _captured, _restore, _stored_bodies, beat, commission, prime

NOW = 1_782_864_000.0


def _events(store: storage.Storage, guild: int = 1) -> list[tuple]:
    return [
        tuple(row)
        for row in store._connection.execute(
            "SELECT kind,generation,step,lost FROM life_event WHERE guild_id=? ORDER BY rowid", (guild,)
        )
    ]


@pytest.mark.parametrize(
    ("fixture", "count", "bad"),
    [
        ("legacy_phase7.sql", 2, 0),
        ("current_01ac108.sql", 4, 0),
        ("corrupt_guilds.sql", 1, 4),
    ],
)
def test_preflight_backup_origin_and_restart(tmp_path, fixture, count, bad):
    path = Path(_restore(fixture, tmp_path))
    original = _stored_bodies(str(path))
    with pytest.raises(history.HistoryError, match="baseline"):
        bot.EpiphyteClient()._open_storage(str(path))
    copy = tmp_path / "before.db"
    assert baseline.capture(path, copy) == (count, bad)
    with pytest.raises(FileExistsError):
        baseline.capture(path, copy)
    assert baseline.verify(path) == (count, bad)
    assert original == _stored_bodies(str(path)) == _stored_bodies(str(copy))
    with closing(storage.Storage(str(path))) as store:
        assert store.capture_baseline(NOW + 100) == (0, bad)
        assert store._connection.execute("SELECT COUNT(*) FROM life_event").fetchone()[0] == count
        assert store._connection.execute("SELECT COUNT(*) FROM plant_portrait").fetchone()[0] == count
    with pytest.raises(history.HistoryError):
        baseline.verify(copy)
    recovered = backup.backup(path, tmp_path / "restored.db")
    assert baseline.verify(recovered) == (count, bad)
    client = bot.EpiphyteClient()
    client._open_storage(commission(str(recovered)))
    assert len(client._states) == count and len(client._quarantined) == bad
    asyncio.run(client._close_storage())


def test_lossless_portrait_of_host_and_original_sprout(tmp_path):
    path = _restore("current_01ac108.sql", tmp_path)
    original = _stored_bodies(path)
    with closing(storage.Storage(path)) as store:
        for i in range(10):
            with store._connection as db:
                db.execute("INSERT INTO voice_presence VALUES(?,?,?,?)", (1002, 8123400 + i, 0.85, NOW))
        store.capture_baseline(NOW)
        for guild, raw, parameters, png in store._connection.execute(
            "SELECT guild_id, structure, parameters, png FROM plant_portrait ORDER BY guild_id"
        ):
            assert raw == original[guild]
            meta = json.loads(parameters)
            state = store.load_all()[guild]
            assert meta["sample"] == state.moisture and meta["last_update"] == state.last_update
            assert meta["moisture"] == moisture.decay(state.moisture, NOW - state.last_update)
            assert meta["death_time"] is None and meta["observed_wind"] is None
            assert meta["origin"] == "offline_capture" and not meta["wind"]
            assert "81234" not in parameters and "channel" not in parameters and "user" not in parameters
            assert meta["voice_activity"] == (1 if guild == 1002 else 0)
            if guild == 1002:
                assert state.structure.epiphyte is not None
                assert meta["years"] == [[2026, 1, 0.83, 0]]
            assert (
                png
                == render.render_legacy(
                    state.structure,
                    meta["moisture"],
                    structure.genome_from_seed(state.structure.seed),
                    meta["voice_activity"],
                ).getvalue()
            )
            assert _events(store, guild) == [
                ("baseline", state.structure.generation, state.structure.step_count, None)
            ]


@pytest.mark.parametrize("failure", ["image", "insert", "concurrent"])
def test_failed_capture_is_not_activation(tmp_path, monkeypatch, failure):
    path = _restore("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as store:
        db = store._connection
        real = render.render_legacy

        def interrupted(*args):
            if args[0].epiphyte:
                if failure == "image":
                    raise OSError("no image")
                if failure == "concurrent":
                    with closing(sqlite3.connect(path)) as writer, writer:
                        writer.execute("UPDATE plant_state SET moisture=0 WHERE guild_id=1001")
            return real(*args)

        monkeypatch.setattr(render, "render_legacy", interrupted)
        if failure == "insert":
            db.execute("""CREATE TEMP TRIGGER fail BEFORE INSERT ON life_event WHEN NEW.guild_id=1002
                          BEGIN SELECT RAISE(ABORT,'interrupted'); END""")
        with pytest.raises((OSError, sqlite3.Error)):
            store.capture_baseline(NOW)
        assert db.execute("SELECT COUNT(*) FROM plant_portrait").fetchone()[0] == 0
        assert not _events(store, 1001)
        with pytest.raises(history.HistoryError):
            store.require_history(store.load_all())
    monkeypatch.undo()
    with closing(storage.Storage(path)) as store:
        assert store.capture_baseline(NOW) == (4, 0)


@pytest.mark.parametrize(
    "change", ["DELETE FROM plant_portrait", "UPDATE plant_portrait SET png=x'00'", "DELETE FROM life_event"]
)
def test_damaged_history_fails_closed(tmp_path, change):
    path = _captured("legacy_phase7.sql", tmp_path)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(change + " WHERE guild_id=1001")
    with pytest.raises(history.HistoryError):
        bot.EpiphyteClient()._open_storage(path)
    with closing(storage.Storage(path)) as store, pytest.raises(history.HistoryError):
        store.capture_baseline(NOW)


def _state(plant: structure.Structure) -> storage.GuildState:
    return storage.GuildState(1, plant, 1.0, NOW, 2, 3)


def _next(state: storage.GuildState, m: float) -> storage.GuildState:
    p = state.structure
    grown = structure.grow(p, structure.genome_from_seed(p.seed), m, 1)
    return replace(state, structure=grown, last_update=state.last_update + 3600, moisture=m)


def test_founder_tick_and_replay(tmp_path):
    path = str(tmp_path / "fresh.db")
    s = _state(structure.germinate(42))
    with closing(storage.Storage(path)) as store:
        assert store.capture_baseline(NOW) == (0, 0)
        store.save(s)
        grown = _next(s, 1.0)
        store.save_tick(grown, 2026, 1.0, 0)
        assert _events(store) == [("germination", 1, 0, None), ("first_growth", 1, 1, None)]
    with closing(storage.Storage(path)) as store:
        store.save_tick(grown, 2026, 1.0, 0)
        assert len(_events(store)) == 2 and store.load_all_yearly_rings()[1][2026].ticks == 1
        with pytest.raises(history.HistoryError):
            store.save(s)
        with pytest.raises(history.HistoryError):
            store.save_tick(_next(_next(grown, 1.0), 1.0), 2026, 1.0, 0)
        assert store.load_all()[1] == grown


def test_failed_growth_event_rolls_back_body_and_year():
    with closing(storage.Storage(":memory:")) as store:
        state = _state(structure.germinate(42))
        store.save(state)
        store._connection.execute("""CREATE TRIGGER fail BEFORE INSERT ON life_event
                                    BEGIN SELECT RAISE(ABORT,'event'); END""")
        with pytest.raises(sqlite3.IntegrityError):
            store.save_tick(_next(state, 1.0), 2026, 1.0, 0)
        assert store.load_all()[1] == state
        assert store.load_all_yearly_rings() == {}
        assert _events(store) == [("germination", 1, 0, None)]


def test_biological_edges_only_once_and_no_hourly_duplicates():
    seed = 0x5A5A_1234_ABCD_0F0F
    genome = structure.genome_from_seed(seed)
    # Approach each boundary using the real kernel, then commit that single step.
    p = structure.germinate(seed)
    seen = set()
    for _ in range(2500):
        q = structure.grow(p, genome, 1.0, 1)
        if q.stats.bloom_count > p.stats.bloom_count:
            kind = "flowering"
        elif not structure.has_seeded(p) and structure.has_seeded(q):
            kind = "seed_formation"
        elif p.epiphyte is None and q.epiphyte:
            kind = "settlement"
        else:
            p = q
            continue
        if kind not in seen:
            with closing(storage.Storage(":memory:")) as store:
                store.save(_state(p))
                store.capture_baseline(NOW)
                state = _next(_state(p), 1.0)
                store.save_tick(state, 2026, 1.0, 0)
                store.save_tick(_next(state, 1.0), 2026, 1.0, 0)
                assert [e[0] for e in _events(store)].count(kind) == 1
            seen.add(kind)
        p = q
        if len(seen) == 3:
            break
    assert seen == {"flowering", "seed_formation", "settlement"}


def test_dry_life_and_succession(tmp_path):
    path = tmp_path / "line.db"
    with closing(storage.Storage(str(path))) as store:
        state = _state(structure.germinate(42))
        store.save(state)
        for _ in range(40):
            state = _next(state, 0.0)
            store.save_tick(state, 2026, 0.0, 0)
        assert len(_events(store)) == 1
        for m in [1.0] * 25 + [0.0] * 200:
            previous = state
            state = _next(state, m)
            lost = structure.dead_node_count(state.structure) - structure.dead_node_count(previous.structure)
            store.save_tick(state, 2026, m, lost)
            if structure.is_dead(state.structure):
                break
        assert structure.is_dead(state.structure)
        events = _events(store)
        losses = [e[3] for e in events if e[0] == "tissue_loss"]
        assert sum(losses) == len(state.structure.nodes) and max(losses) > 1
        assert events[-1][0] == "death"
        heir = replace(state, structure=structure.germinate_successor(state.structure))
        with pytest.raises(history.HistoryError):
            store.save(heir)
        store.rebirth(heir)
        with pytest.raises(history.HistoryError):
            store.rebirth(heir)
        assert store.load_all_yearly_rings() == {}
        assert _events(store)[-2:] == [
            ("succession", 1, state.structure.step_count, None),
            ("germination", 2, 0, None),
        ]
        raw, params = store._connection.execute(
            "SELECT structure,parameters FROM plant_portrait WHERE kind='final'"
        ).fetchone()
        assert storage.decode_structure(raw) == state.structure
        assert json.loads(params)["years"][0][3] == len(state.structure.nodes)
    assert baseline.verify(backup.backup(path, tmp_path / "line-copy.db")) == (1, 0)


@pytest.mark.parametrize(
    "statement",
    ["INSERT ON plant_portrait", "INSERT ON life_event", "UPDATE ON plant_state", "DELETE ON yearly_ring"],
)
def test_succession_is_one_transaction(tmp_path, statement):
    path = _captured("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as store:
        dead = store.load_all()[1003]
        store.record_year_tick(1003, 2026, 0.0, 1)
        child = replace(dead, structure=structure.germinate_successor(dead.structure), dead_ticks=0)
        db = store._connection
        db.execute(f"CREATE TEMP TRIGGER fail BEFORE {statement} BEGIN SELECT RAISE(ABORT,'stop'); END")
        with pytest.raises(sqlite3.IntegrityError):
            store.rebirth(child)
        assert store.load_all()[1003] == dead
        assert len(_events(store, 1003)) == 1
        assert db.execute("SELECT COUNT(*) FROM plant_portrait WHERE kind='final'").fetchone()[0] == 0
        assert store.load_all_yearly_rings()[1003][2026].ticks == 1
    with closing(storage.Storage(path)) as store:
        store.rebirth(child)
        assert store.load_all()[1003] == child and len(_events(store, 1003)) == 3
        store.require_history(store.load_all())


@pytest.mark.parametrize("failure", ["stale", "image"])
def test_predecessor_cannot_change_under_its_portrait(tmp_path, monkeypatch, failure):
    path = _captured("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as store:
        dead = store.load_all()[1003]
        real = render.render_legacy

        def render_during_write(*args):
            assert not store._connection.in_transaction
            if failure == "image":
                raise OSError("interrupted")
            with closing(storage.Storage(path)) as other:
                other.save_moisture(replace(dead, moisture=0.25))
            return real(*args)

        monkeypatch.setattr(render, "render_legacy", render_during_write)
        with pytest.raises((history.HistoryError, OSError)):
            store.rebirth(replace(dead, structure=structure.germinate_successor(dead.structure)))
        assert store.load_all()[1003].structure == dead.structure
        assert len(_events(store, 1003)) == 1


def test_cancelled_rebirth_publishes_worker_commit_before_unlock(tmp_path, monkeypatch):
    path = _captured("current_01ac108.sql", tmp_path)
    client = bot.EpiphyteClient()
    client._open_storage(commission(path))
    store = client._guild_storage(1003)
    real = store.rebirth
    entered, release = threading.Event(), threading.Event()

    def wait(state, at):
        entered.set()
        assert release.wait(5)
        real(state, at)

    monkeypatch.setattr(store, "rebirth", wait)

    async def scenario():
        task = asyncio.create_task(beat(client, 1003, NOW))
        assert await asyncio.to_thread(entered.wait, 5)
        task.cancel()
        await asyncio.sleep(0)
        assert client._guild_db_lock(1003).locked()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert client.state(1003) == store.load_all()[1003]
        assert client.state(1003).structure.generation == 2
        await client._close_storage()

    asyncio.run(scenario())
    assert baseline.verify(Path(path)) == (4, 0)


def test_non_finite_archival_input_blocks_batch(tmp_path):
    path = _restore("legacy_phase7.sql", tmp_path)
    with closing(storage.Storage(path)) as store:
        with store._connection as db:
            db.execute("UPDATE plant_state SET last_update=? WHERE guild_id=1002", (float("inf"),))
        with pytest.raises(history.HistoryError):
            store.capture_baseline(NOW)
        assert _events(store, 1001) == []


def test_failed_founder_keeps_the_guild_available(tmp_path):
    client = bot.EpiphyteClient()
    client._open_storage(str(tmp_path / "new.db"))
    store = client._guild_storage(1)
    store._connection.execute("""CREATE TEMP TRIGGER fail BEFORE INSERT ON plant_state
                                 BEGIN SELECT RAISE(ABORT,'stop'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        asyncio.run(client.germinate_plant(1, 2, NOW))
    assert not _events(store) and client.state(1) is None
    store._connection.execute("DROP TRIGGER fail")
    assert asyncio.run(client.germinate_plant(1, 2, NOW))
    assert _events(store) == [("germination", 1, 0, None)]
    asyncio.run(client._close_storage())


def test_backup_cannot_replace_the_databases_own_sidecars(tmp_path):
    path = Path(_restore("legacy_phase7.sql", tmp_path))
    for suffix in ["", "-wal", "-shm", "-journal"]:
        with pytest.raises(ValueError, match="separate"):
            baseline.capture(path, Path(str(path) + suffix))
    backup.verify(path)


def test_later_sample_never_becomes_a_fictitious_observation_time(tmp_path):
    client = bot.EpiphyteClient()
    path = _captured("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as offline:
        offline.save(replace(offline.load_all()[1003], last_update=NOW + 90))
    client._open_storage(commission(path))
    guild = 1003
    store = client._guild_storage(guild)
    asyncio.run(beat(client, guild, NOW))
    assert client.state(guild) == store.load_all()[guild]
    assert client.state(guild).last_update == NOW + 90
    db = store._connection
    params = json.loads(
        db.execute("SELECT parameters FROM plant_portrait WHERE guild_id=1003 AND kind='final'").fetchone()[0]
    )
    assert params["captured_at"] == NOW and params["last_update"] == NOW + 90
    assert params["origin"] == "succession_capture"
    observations = db.execute(
        "SELECT observed_at FROM life_event WHERE guild_id=1003 AND kind IN ('germination','succession')"
    )
    assert [row[0] for row in observations] == [NOW, NOW]
    asyncio.run(client._close_storage())


def test_failed_dead_phase_countdown_cannot_hasten_succession(tmp_path):
    client = bot.EpiphyteClient()
    path = _captured("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as offline:
        offline.save(replace(offline.load_all()[1003], dead_ticks=1))
    client._open_storage(commission(path))
    store = client._guild_storage(1003)
    prime(client, 1003, NOW)
    state = client.state(1003)
    store._connection.execute("""CREATE TEMP TRIGGER fail BEFORE UPDATE ON plant_state
                                 BEGIN SELECT RAISE(ABORT,'stop'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        asyncio.run(beat(client, 1003, NOW))
    assert state == client.state(1003) == store.load_all()[1003]
    store._connection.execute("DROP TRIGGER fail")
    asyncio.run(beat(client, 1003, NOW + 60))
    assert client.state(1003).dead_ticks == 2
    assert len(_events(store, 1003)) == 1
    asyncio.run(client._close_storage())
