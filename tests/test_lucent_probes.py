"""Verify the diagnostic harness on real work, failures and withdrawals."""

import asyncio
import json
import sqlite3
import threading
from contextlib import closing
from pathlib import Path

import pytest

import bot
import flow
import storage
import structure
from lab.probes import connections, observe
from lab.trace import Edge, Phase, Timeline


def test_observe_real_atomic_commit_rollback_backup_and_lock(tmp_path: Path) -> None:
    trace = Timeline()
    normal = sqlite3.connect
    db = tmp_path / "synthetic.db"
    with connections(trace), closing(sqlite3.connect(db)) as writer, closing(sqlite3.connect(db, 0)) as rival:
        writer.execute("PRAGMA journal_mode=WAL")
        with writer:
            writer.execute("BEGIN")
            writer.execute("CREATE TABLE example (name TEXT)")
            writer.execute("INSERT INTO example VALUES (?)", ("private data",))
        with pytest.raises(RuntimeError), writer:
            writer.execute("BEGIN IMMEDIATE")
            writer.execute("DELETE FROM example")
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                rival.execute("BEGIN IMMEDIATE")
            raise RuntimeError("interrupted after delete")
        assert not writer.in_transaction
        with closing(sqlite3.connect(":memory:")) as copy:
            writer.backup(copy)
            assert copy.execute("SELECT * FROM example").fetchone() == ("private data",)
        assert writer.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() == (0, 0, 0)
    assert normal is sqlite3.connect
    text = json.dumps(trace.export())
    assert all(s not in text for s in ("example", "private data", "DELETE", "interrupted", "synthetic.db"))
    assert [row.phase for row in trace.rows() if row.edge is Edge.ERROR] == [Phase.SQL_BEGIN]
    ended = [row.phase for row in trace.rows() if row.edge is Edge.END]
    assert ended.count(Phase.SQL_BEGIN) == 2
    assert ended.count(Phase.SQL_WRITE) == 3
    for phase in Phase.SQL_ROLLBACK, Phase.SQL_COMMIT, Phase.BACKUP, Phase.SQL_CHECKPOINT:
        assert ended.count(phase) == 1


def test_real_render_and_reading_instrumentation() -> None:
    async def run() -> None:
        p = structure.grow(structure.germinate(42), structure.genome_from_seed(42), 1.0, 2)
        assert not structure.is_germ(p)
        key = flow.fingerprint(p, 1.0, 0.0, (), False)
        first = flow.paint(p, 1.0, 0.0, (), False)
        original = flow.fingerprint
        trace = Timeline()
        client = bot.EpiphyteClient()
        loop = asyncio.get_running_loop()
        try:
            submit = loop.run_in_executor
            with observe(trace), trace.bind(5):
                item = storage.GuildState(1, p, 1.0, 1000, 101, 202)
                client._states[1] = item
                drawing = client._drawing(item, 1000)
                reading = await client._read_portrait(lambda: bot._describe(drawing))
                assert reading[0] == key
                assert await client._render_bytes(*drawing, key=key) == first
                assert await client._render_bytes(*drawing, key=key) == first
            assert flow.fingerprint is original and loop.run_in_executor == submit
            assert client._cache.hits == client._cache.misses == 1
            assert not client._cache.pending
        finally:
            await client.close()
        starts = [s for s in trace.rows() if s.edge is Edge.BEGIN]
        for phase in (
            Phase.SNAPSHOT,
            Phase.KEY,
            Phase.READING,
            Phase.RENDER,
            Phase.ANALYSE,
            Phase.RASTER,
            Phase.PNG,
            Phase.LITERATURE,
            Phase.ALT,
        ):
            (row,) = [s for s in starts if s.phase is phase]
            assert row.group == 5
            assert (row.lane == 0) == (phase is Phase.SNAPSHOT)
        assert len([s for s in starts if s.phase is Phase.MEDIA]) == 2
        assert (
            [s.value for s in starts if s.phase is Phase.WORKER]
            == [s.value for s in trace.rows() if s.phase is Phase.SUBMIT]
            == [1, 2]
        )
        assert not trace.dropped

    asyncio.run(run())


def test_abandoned_animation_still_has_a_real_worker_end() -> None:
    async def run() -> None:
        trace = Timeline()
        loop = asyncio.get_running_loop()
        entered, leave = asyncio.Event(), threading.Event()

        def hold() -> bytes:
            loop.call_soon_threadsafe(entered.set)
            assert leave.wait(timeout=5)
            return b"synthetic"

        cache = flow.RenderCache()
        with observe(trace), trace.bind(9):
            task = asyncio.create_task(cache.try_animation(hold))
            try:
                await asyncio.wait_for(entered.wait(), 5)
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
                assert cache.animating
                assert await cache.try_animation(hold) is None
            finally:
                leave.set()
            async with asyncio.timeout(5):
                while cache.animating:
                    await asyncio.sleep(0)
        facts = [(s.phase, s.edge) for s in trace.rows() if s.group == 9]
        assert facts.count((Phase.WORKER, Edge.BEGIN)) == facts.count((Phase.WORKER, Edge.END)) == 1
        assert facts.index((Phase.ANIMATION, Edge.CANCEL)) < facts.index((Phase.WORKER, Edge.END))
        assert facts.count((Phase.ADMIT, Edge.POINT)) == 1

    asyncio.run(run())
