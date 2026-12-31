"""Cancelling every task cannot return a slot or lock still in use by a thread."""

import asyncio
import signal
import subprocess
import sys
import threading
from contextlib import closing
from contextvars import ContextVar
from pathlib import Path
from unittest.mock import patch

import pytest
from test_lucent_connections import _next_turn
from test_vesper_delivery import drained, window

import bot
import flow
import identity
import storage
import structure


async def _cancel_others():
    # The same sweep as _run_event_loop on this disposable loop. Let
    # cancellation, shielding and done callbacks all run while held.
    others = asyncio.all_tasks() - {asyncio.current_task()}
    for task in others:
        task.cancel()
    for _ in range(4):
        await _next_turn()


@pytest.mark.parametrize("fail", [False, True])
def test_a_teardown_sweep_cannot_return_a_running_private_read(fail):
    async def run():
        client = bot.EpiphyteClient()
        loop = asyncio.get_running_loop()
        entered = asyncio.Event()
        leave = threading.Event()
        local = ContextVar("reader")
        local.set("witness")
        calls = []

        def read():
            calls.append(local.get())
            loop.call_soon_threadsafe(entered.set)
            assert leave.wait(timeout=8)
            if fail:
                raise RuntimeError("abandoned")
            return 77

        held = asyncio.create_task(client._read_portrait(read))
        try:
            await asyncio.wait_for(entered.wait(), 3)
            await _cancel_others()
            with pytest.raises(asyncio.CancelledError):
                await held
            assert client._descriptions._value == flow.PENDING - 1
        finally:
            leave.set()
            await loop.shutdown_default_executor()
            await client.close()
        assert calls == ["witness"]
        assert client._descriptions._value == flow.PENDING

    asyncio.run(run())


def test_reader_submission_failure_is_recoverable():
    async def run():
        client = bot.EpiphyteClient()
        loop = asyncio.get_running_loop()
        try:
            with (
                patch.object(loop, "run_in_executor", side_effect=RuntimeError("busy")),
                pytest.raises(RuntimeError, match="busy"),
            ):
                await client._read_portrait(lambda: 0)
            assert client._descriptions._value == flow.PENDING
            assert await client._read_portrait(lambda: 22) == 22
        finally:
            await client.close()

    asyncio.run(run())


def test_stopping_preparation_retires_the_worker_before_releasing_the_hour(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch, release=None) as (client, clock, dest, path):
            loop = asyncio.get_running_loop()
            started, release = asyncio.Event(), threading.Event()
            grow = structure.grow
            before = client.state(1)

            def working(*args):
                result = grow(*args)
                loop.call_soon_threadsafe(started.set)
                assert release.wait(10)
                return result

            with monkeypatch.context() as watch:
                watch.setattr(structure, "grow", working)
                task = asyncio.create_task(client.advance_life(1, clock.wall))
                try:
                    await asyncio.wait_for(started.wait(), 4)
                    await _cancel_others()
                    assert client._timelines[1].locked() and not task.done()
                    assert not client._guild_db_lock(1).locked()
                    assert client.state(1) is before
                finally:
                    release.set()
                    with pytest.raises(asyncio.CancelledError):
                        await task
            assert not client._timelines[1].locked()
            dest.edit.assert_not_awaited()
            with closing(storage.Storage(str(path))) as opened:
                states, bad = opened.start(identity.read_key())
                assert states[1] == before and not bad
                assert opened.load_all_yearly_rings() == client._yearly
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert client.state(1).clock.ticks == 1
            assert client._storage.load_all()[1] == client.state(1)

    asyncio.run(run())


@pytest.mark.parametrize("committed", [True, False])
def test_a_teardown_sweep_respects_the_real_commit_boundary(tmp_path, monkeypatch, committed):
    async def run():
        async with window(tmp_path, monkeypatch, release=None) as (client, clock, _, path):
            loop = asyncio.get_running_loop()
            entered = asyncio.Event()
            leave = threading.Event()
            local = ContextVar("writer")
            local.set(123)
            before = client.state(1)
            database = client._guild_storage(1)
            write = database.save_tick

            def held(*args):
                assert local.get() == 123
                opening = write(*args) if committed else None
                loop.call_soon_threadsafe(entered.set)
                assert leave.wait(timeout=10)
                if not committed:
                    raise RuntimeError("write interrupted")
                return opening

            monkeypatch.setattr(database, "save_tick", held)
            task = asyncio.create_task(client.advance_life(1, clock.wall))
            try:
                await asyncio.wait_for(entered.wait(), 3)
                await _cancel_others()
                assert client._guild_db_lock(1).locked()
                assert client._timelines[1].locked() and not task.done()
                assert client.state(1) is before
            finally:
                leave.set()
            with pytest.raises(asyncio.CancelledError if committed else RuntimeError):
                await task
            await drained(client)
            assert not client._guild_db_lock(1).locked() and not client._timelines[1].locked()
            with closing(storage.Storage(str(path))) as opened:
                states, bad = opened.start(identity.read_key())
                assert states[1] == client.state(1) and not bad
                assert opened.load_all_yearly_rings() == client._yearly
            assert client.state(1).clock.ticks == int(committed)

    asyncio.run(run())


_ROOT = Path(__file__).resolve().parents[1]
_CHILD = """
import os, signal, sys, threading
sys.path.insert(0, sys.argv[1])
import aiohttp, bot, ledger, storage

bot.SHUTDOWN_TICK_GRACE_SECONDS = 0.1
bot.SHUTDOWN_CLOSE_SECONDS = 0.3
bot.SHUTDOWN_GATEWAY_SECONDS = 0.45
bot.SHUTDOWN_BUDGET_SECONDS = 0.65
storage.DEFAULT_DB_PATH = sys.argv[2]
original = ledger.verify
def verifying(db, key):
    # The connection exists, but _open_storage has not yet published it.
    print("BARRIER", flush=True)
    os.kill(os.getpid(), signal.SIGTERM)
    threading.Event().wait(3.0)
    print("RETURNED", flush=True)
    return original(db, key)
ledger.verify = verifying

async def start(token):
    bot.client.http._HTTPClient__session = aiohttp.ClientSession()
    await bot.client.setup_hook()

bot.client.start = start
os.environ[bot.TOKEN_ENV] = "local"
bot.main()
"""


@pytest.mark.skipif(not hasattr(signal, "SIGTERM") or sys.platform == "win32", reason="POSIX shutdown")
def test_a_signal_during_a_stalled_open_stays_bounded_and_exits_unclean(tmp_path):
    path = tmp_path / "opening.db"
    with closing(storage.Storage(str(path))) as opened:
        opened.commission(identity.read_key())
    run = subprocess.run(
        [sys.executable, "-I", "-c", _CHILD, str(_ROOT), str(path)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=9,
    )
    assert "BARRIER" in run.stdout and "RETURNED" not in run.stdout, run
    assert run.returncode == 1 and "the database was not closed" in run.stderr, run
    assert "thread(s) still busy" in run.stderr
    with closing(storage.Storage(str(path))) as reopened:
        assert reopened.start(identity.read_key()) == ({}, {})
        assert reopened._connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
