"""Own a SQLite handle from its cold open through the real end of maintenance."""

import asyncio
import sqlite3
import threading
from contextlib import closing

import pytest
from test_shutdown import _client

import identity
import storage
from test_persistence import _commissioned


async def _next_turn():
    loop = asyncio.get_running_loop()
    resumed = loop.create_future()
    loop.call_soon(resumed.set_result, None)
    await resumed


def test_a_failed_cold_activation_does_not_leave_a_second_handle_open(tmp_path, monkeypatch):
    path = _commissioned("current_01ac108.sql", tmp_path)
    with closing(storage.Storage(path)) as parent:
        parent.start(identity.read_key())
        attempted = []

        def fail(store, key, bad):
            attempted.append(store._connection)
            raise sqlite3.OperationalError("interrupted during cold open")

        monkeypatch.setattr(storage.Storage, "_authorize", fail)
        with pytest.raises(sqlite3.OperationalError, match="interrupted"):
            parent.fork(path)
        assert parent._connection.execute("SELECT 1").fetchone()[0] == 1
        assert len(attempted) == 1
        with pytest.raises(sqlite3.ProgrammingError):
            attempted[0].execute("SELECT 1")


@pytest.mark.parametrize("fail", [False, True])
def test_the_final_checkpoint_follows_even_an_unpublished_cold_connection(tmp_path, monkeypatch, fail):
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    root = client._storage
    opened, release = asyncio.Event(), threading.Event()
    log = []
    fork = root.fork
    checkpoint = root.checkpoint
    close = storage.Storage.close

    async def run():
        loop = asyncio.get_running_loop()

        def held(path):
            child = fork(path)
            loop.call_soon_threadsafe(opened.set)
            assert release.wait(10)
            return child

        def record(store):
            close(store)
            log.append("root" if store is root else "child")
            if fail and store is not root:
                raise sqlite3.OperationalError("late close")

        def flush(limit):
            log.append("checkpoint")
            return checkpoint(limit)

        monkeypatch.setattr(storage.Storage, "close", record)
        monkeypatch.setattr(root, "checkpoint", flush)
        monkeypatch.setattr(root, "fork", held)
        start = asyncio.create_task(client._connect(1001))
        await asyncio.wait_for(opened.wait(), 4)
        finish = asyncio.create_task(client._close_storage())
        try:
            await _next_turn()
            assert client._storage_path is None
            assert client._guild_db_lock(1001).locked()
            assert not finish.done() and not log
            start.cancel()
            await _next_turn()
            assert client._guild_db_lock(1001).locked()
        finally:
            release.set()
            result = await asyncio.gather(start, finish, return_exceptions=True)
            await client.close()
        assert isinstance(result[0], asyncio.CancelledError) and result[1] is None
        assert log == ["child", "checkpoint", "root"]
        assert not client._guild_storages
        assert bool(client.shutdown_failure()) == fail

    asyncio.run(run())


def test_cancelled_reclamation_holds_the_shared_handle_until_vacuum_ends(tmp_path, monkeypatch):
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    shared = client._storage
    started, release = asyncio.Event(), threading.Event()
    vacuum = shared.vacuum
    order = []

    async def run():
        loop = asyncio.get_running_loop()

        def held():
            loop.call_soon_threadsafe(started.set)
            assert release.wait(10)
            vacuum()
            order.append("vacuum")

        monkeypatch.setattr(shared, "vacuum", held)
        work = asyncio.create_task(client._reclaim_after_reseed())
        await asyncio.wait_for(started.wait(), 4)
        try:
            work.cancel()
            await _next_turn()
            assert not work.done() and client._db_lock.locked()
            work.cancel()
            await _next_turn()
            assert client._db_lock.locked()
        finally:
            release.set()
            result = await asyncio.gather(work, return_exceptions=True)
            await loop.shutdown_default_executor()
            await client.close()
        assert isinstance(result[0], asyncio.CancelledError)
        assert order == ["vacuum"]
        assert not client._db_lock.locked() and client.shutdown_failure() is None

    asyncio.run(run())


@pytest.mark.parametrize("stage", ["wal", "schema"])
def test_failed_storage_construction_closes_its_actual_handle(tmp_path, monkeypatch, stage):
    """The constructor can fail before the caller can enter a closing context."""
    seen = []
    connect = sqlite3.connect

    class Interrupted(sqlite3.Connection):
        def execute(self, query, *args):
            if (stage == "wal" and query.startswith("PRAGMA journal")) or (
                stage == "schema" and "CREATE TABLE IF NOT EXISTS plant_state" in query
            ):
                seen.append(self)
                raise sqlite3.OperationalError("startup interrupted")
            return super().execute(query, *args)

    def interrupted(*args, **kwargs):
        return connect(*args, **kwargs, factory=Interrupted)

    path = str(tmp_path / "cold.db")
    with monkeypatch.context() as mock:
        mock.setattr(storage.sqlite3, "connect", interrupted)
        with pytest.raises(sqlite3.OperationalError, match="startup interrupted"):
            storage.Storage(path)
    assert len(seen) == 1
    try:
        with pytest.raises(sqlite3.ProgrammingError):
            seen[0].execute("SELECT 1")
    finally:
        seen[0].close()
    with closing(storage.Storage(path)) as reopened:
        assert reopened.load_all() == {}


@pytest.mark.parametrize("stage", ["receipts", "contributions", "load_all_yearly_rings"])
def test_startup_publishes_neither_half_a_life_nor_a_handle_if_a_late_read_fails(
    tmp_path, monkeypatch, stage
):
    import bot

    path = _commissioned("current_01ac108.sql", tmp_path)
    seen = []
    client = bot.EpiphyteClient()

    def failure(store):
        seen.append(store._connection)
        raise sqlite3.OperationalError("cannot read the final table")

    with monkeypatch.context() as mock:
        mock.setattr(storage.Storage, stage, failure)
        with pytest.raises(sqlite3.OperationalError, match="cannot read"):
            client._open_storage(path)
    assert len(seen) == 1
    try:
        if client._key is not None:
            pytest.fail("A failed read published the activation")
        assert client._storage is None and client._storage_path is None
        assert not client._states and not client._yearly and not client._receipts
        assert not client._windows and not client._reaction_windows and not client._voice_windows
        with pytest.raises(sqlite3.ProgrammingError):
            seen[0].execute("SELECT 1")
    finally:
        seen[0].close()
    client._open_storage(path)
    assert client.state(1001)
    asyncio.run(client.close())
    assert client.shutdown_failure() is None
