"""Tests for shutdown: graceful on SIGTERM, and safe when killed outright.

Two real processes are involved in the last two tests, because the property
is about process death: one is sent SIGTERM the way ``docker compose`` stops
the container, the other is SIGKILLed while it commits as fast as it can.
Neither talks to Discord: the client's ``start`` is replaced by a stand-in
that opens the database and then waits, exactly where the gateway would be.
"""

from __future__ import annotations

import asyncio
import dataclasses
import os
import signal
import sqlite3
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from unittest.mock import AsyncMock

import discord
import pytest

import bot
import storage
from test_persistence import _restore

ROOT = Path(__file__).resolve().parents[1]


def _client(path: str) -> bot.EpiphyteClient:
    client = bot.EpiphyteClient()
    client._open_storage(path)
    return client


def _wal_is_empty(path: str) -> bool:
    wal = Path(path + "-wal")
    return not wal.exists() or wal.stat().st_size == 0


def test_close_waits_for_a_slow_tick_through_the_real_metabolic_tick(tmp_path) -> None:
    """A tick that is mid-guild when shutdown begins finishes that guild's write,
    stops before the next guild, and only then is the database closed."""
    path = _restore("current_01ac108.sql", tmp_path)
    client = _client(path)
    visited: list[int] = []
    entered = asyncio.Event()

    async def slow_advance(guild_id: int, now: float) -> None:
        visited.append(guild_id)
        entered.set()
        await asyncio.sleep(0.3)
        state = client._states[guild_id]
        await client._store(dataclasses.replace(state, moisture=0.99, last_update=now))

    client.advance_life = slow_advance  # type: ignore[method-assign]
    client.refresh_channel_message = AsyncMock()  # type: ignore[method-assign]

    async def scenario() -> None:
        tick = asyncio.create_task(client.metabolic_tick())
        await entered.wait()
        await client.close()
        await tick

    asyncio.run(scenario())
    assert len(visited) == 1, "the tick must stop between guilds once shutdown began"
    assert client._storage is None and not client._guild_storages
    assert client._guild_storage(visited[0]) is None  # detached: no reopening after close
    assert _wal_is_empty(path)
    reloaded = storage.Storage(path)
    try:
        assert reloaded.load_all()[visited[0]].moisture == pytest.approx(0.99)
    finally:
        reloaded.close()


def _hanging_gateway(monkeypatch, client: bot.EpiphyteClient, seen: list[bool]) -> None:
    """Make the gateway close hang for 30 s, as aiohttp's ws_close timeout allows,
    recording whether the database was already closed when it was reached."""

    async def slow_close(self: discord.Client) -> None:
        seen.append(client._storage is None and not client._guild_storages)
        await asyncio.sleep(30)

    monkeypatch.setattr(discord.Client, "close", slow_close)


def test_the_database_is_closed_before_the_gateway(monkeypatch, tmp_path) -> None:
    path = _restore("current_01ac108.sql", tmp_path)
    client = _client(path)
    asyncio.run(client._store(client._states[1001]))  # opens a guild connection
    seen: list[bool] = []
    _hanging_gateway(monkeypatch, client, seen)
    monkeypatch.setattr(bot, "SHUTDOWN_CLOSE_SECONDS", 0.5)

    started = time.monotonic()
    asyncio.run(asyncio.wait_for(client.close(), 5))
    assert time.monotonic() - started < 2.0
    assert seen == [True], "the gateway was reached before the database was closed"
    assert _wal_is_empty(path)


def test_the_shutdown_phases_nest_inside_one_budget() -> None:
    """Every phase is a deadline from the same start, in order, and the last one
    leaves at least 3 s to Docker's SIGKILL at 10 s. The one wait a deadline
    cannot cut, the final checkpoint's, still fits before the end together with
    the HTTP close that follows a cut-off close()."""
    assert (
        bot.SHUTDOWN_TICK_GRACE_SECONDS
        < bot.SHUTDOWN_CLOSE_SECONDS
        < bot.SHUTDOWN_CLOSE_SECONDS + bot.SHUTDOWN_HTTP_CLOSE_SECONDS
        <= bot.SHUTDOWN_GATEWAY_SECONDS
        < bot.SHUTDOWN_BUDGET_SECONDS
        <= 7.0
    )
    assert (
        bot.SHUTDOWN_CLOSE_SECONDS + bot.SHUTDOWN_CHECKPOINT_BUSY_SECONDS + bot.SHUTDOWN_HTTP_CLOSE_SECONDS
        <= bot.SHUTDOWN_BUDGET_SECONDS
    )


def test_a_hanging_gateway_cannot_hold_close_past_its_deadline(monkeypatch, tmp_path) -> None:
    """With the real deadline; the whole process is covered by test_shutdown_e2e."""
    client = _client(_restore("current_01ac108.sql", tmp_path))
    seen: list[bool] = []
    _hanging_gateway(monkeypatch, client, seen)
    started = time.monotonic()
    asyncio.run(asyncio.wait_for(client.close(), 15))
    assert time.monotonic() - started < bot.SHUTDOWN_CLOSE_SECONDS + bot.SHUTDOWN_HTTP_CLOSE_SECONDS + 0.2
    assert seen == [True]


def test_close_is_idempotent(tmp_path) -> None:
    client = _client(_restore("current_01ac108.sql", tmp_path))

    async def twice() -> None:
        await client.close()
        await client.close()

    asyncio.run(twice())


def test_a_tick_stops_between_guilds_once_shutdown_begins(tmp_path) -> None:
    client = _client(_restore("current_01ac108.sql", tmp_path))
    visited: list[int] = []

    async def advance(guild_id: int, _now: float) -> None:
        visited.append(guild_id)
        client._shut_down = True

    client.advance_life = advance  # type: ignore[method-assign]
    asyncio.run(client.metabolic_tick())
    assert len(visited) == 1
    for guild_storage in client._guild_storages.values():
        guild_storage.close()
    if client._storage is not None:
        client._storage.close()


# --- real processes -----------------------------------------------------------------

_SIGTERM_CHILD = textwrap.dedent(
    """
    import asyncio, os, sys, time
    sys.path.insert(0, {root!r})
    import bot

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        await bot.client.water_plant(1001, 9_000_123, time.time())
        print("READY", flush=True)
        while not bot.client.is_closed():  # what the gateway's connect loop does
            await asyncio.sleep(0.05)

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    print("EXITED", flush=True)
    """
)


def test_sigterm_shuts_down_cleanly_and_keeps_every_write(tmp_path) -> None:
    db = _restore("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _SIGTERM_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp_path,
    )
    assert child.stdout is not None
    assert child.stdout.readline().strip() == "READY"
    started = time.monotonic()
    child.send_signal(signal.SIGTERM)
    output, _ = child.communicate(timeout=10)
    elapsed = time.monotonic() - started

    assert child.returncode == 0, output
    assert elapsed < 5.0, f"shutdown took {elapsed:.1f}s"
    assert "Shutdown signal received." in output
    assert "Shut down cleanly." in output
    assert "EXITED" in output
    wal = Path(db + "-wal")
    assert not wal.exists() or wal.stat().st_size == 0
    connection = sqlite3.connect(db)
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert connection.execute(
            "SELECT count(*) FROM author_presence WHERE guild_id = 1001 AND author_id = 9000123"
        ).fetchone() == (1,)
    finally:
        connection.close()


_SIGKILL_CHILD = textwrap.dedent(
    """
    import dataclasses, sys
    sys.path.insert(0, {root!r})
    import storage, structure

    store = storage.Storage({db!r})
    state = store.load_all()[1001]
    genome = structure.genome_from_seed(state.structure.seed)
    while True:
        state = dataclasses.replace(state, structure=structure.grow(state.structure, genome, 0.7, 1))
        store.save_tick(state, 2027, 0.5, 0)
        print(state.structure.step_count, flush=True)
    """
)


@pytest.mark.skipif(os.name != "posix", reason="needs SIGKILL")
def test_sigkill_mid_write_leaves_the_last_committed_tick(tmp_path) -> None:
    """Killed with no warning while committing ticks back to back, the database
    is intact and holds a whole tick: body and year record agree exactly."""
    db = _restore("current_01ac108.sql", tmp_path)
    base = storage.Storage(db)
    base_steps = base.load_all()[1001].structure.step_count
    base.close()
    child = subprocess.Popen(
        [sys.executable, "-c", _SIGKILL_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE, text=True,
    )
    assert child.stdout is not None
    last = 0
    while last < base_steps + 40:
        last = int(child.stdout.readline())
    child.send_signal(signal.SIGKILL)
    child.wait(timeout=10)

    store = storage.Storage(db)
    try:
        assert store._connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        steps = store.load_all()[1001].structure.step_count
        ticks = store.load_all_yearly_rings()[1001][2027].ticks
    finally:
        store.close()
    assert steps >= last  # nothing reported as committed was lost
    assert ticks == steps - base_steps  # and no tick is half-stored


# --- shutdown that begins during startup ------------------------------------------


def test_setup_hook_does_not_start_the_tick_once_shutdown_began(monkeypatch, tmp_path) -> None:
    monkeypatch.chdir(tmp_path)  # setup_hook opens storage.DEFAULT_DB_PATH relative to CWD
    client = bot.EpiphyteClient()
    client.tree.sync = AsyncMock()  # type: ignore[method-assign]
    client._shut_down = True
    try:
        asyncio.run(client.setup_hook())
        assert client._scheduler is None
    finally:
        if client._storage is not None:
            client._storage.close()


_STARTUP_CHILD = textwrap.dedent(
    """
    import asyncio, os, sys
    from unittest.mock import MagicMock
    sys.path.insert(0, {root!r})
    import discord, bot

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        print("READY", flush=True)
        # Still "in setup_hook" when SIGTERM lands: the next Discord call fails
        # because close() has shut the HTTP session underneath it.
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)
        raise discord.HTTPException(MagicMock(status=500, reason="closed"), "session is closed")

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    print("EXITED", flush=True)
    """
)


def test_sigterm_during_startup_exits_cleanly(tmp_path) -> None:
    db = _restore("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _STARTUP_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp_path,
    )
    assert child.stdout is not None
    for line in child.stdout:
        if line.strip() == "READY":
            break
    child.send_signal(signal.SIGTERM)
    output, _ = child.communicate(timeout=10)
    assert child.returncode == 0, output
    # Logged on purpose, with its traceback (exc_info) for the maintainer; what
    # matters is that main() returned normally and the exit status is 0.
    assert "Startup was interrupted by the shutdown" in output
    assert "EXITED" in output
    assert _wal_is_empty(db)


# --- writes that arrive after the database was detached -----------------------------


def test_writes_after_shutdown_are_dropped_with_one_warning_per_guild(monkeypatch, tmp_path) -> None:
    path = _restore("current_01ac108.sql", tmp_path)
    client = _client(path)
    warnings: list[tuple] = []
    monkeypatch.setattr(bot._log, "warning", lambda *args, **kwargs: warnings.append(args))
    asyncio.run(client.close())

    for _ in range(3):
        asyncio.run(client._store_watering(dataclasses.replace(client._states[1001], moisture=0.5)))
    asyncio.run(client._record_daily_activity(1002, time.time()))

    dropped = [args for args in warnings if "dropped" in args[0]]
    assert sorted(args[1] for args in dropped) == [1001, 1002]


def test_a_tick_cut_off_by_the_grace_period_logs_its_dropped_write(monkeypatch, tmp_path) -> None:
    """A tick slower than SHUTDOWN_TICK_GRACE_SECONDS cannot write after the
    database is closed: its write is dropped, the disk keeps its last committed
    state, and the loss is logged rather than silent."""
    path = _restore("current_01ac108.sql", tmp_path)
    client = _client(path)
    before = client._states[1001].moisture
    monkeypatch.setattr(bot, "SHUTDOWN_TICK_GRACE_SECONDS", 0.05)
    warnings: list[tuple] = []
    monkeypatch.setattr(bot._log, "warning", lambda *args, **kwargs: warnings.append(args))
    entered = asyncio.Event()

    async def very_slow_advance(guild_id: int, now: float) -> None:
        entered.set()
        await asyncio.sleep(0.3)
        await client._store(dataclasses.replace(client._states[guild_id], moisture=0.99))

    client.advance_life = very_slow_advance  # type: ignore[method-assign]
    client.refresh_channel_message = AsyncMock()  # type: ignore[method-assign]

    async def scenario() -> None:
        tick = asyncio.create_task(client.metabolic_tick())
        await entered.wait()
        await client.close()
        await tick

    asyncio.run(scenario())
    assert any("dropped" in args[0] and args[1] == 1001 for args in warnings)
    reloaded = storage.Storage(path)
    try:
        assert reloaded.load_all()[1001].moisture == pytest.approx(before)
    finally:
        reloaded.close()


# --- which startup failures a shutdown may swallow (second review, R3) --------------

_FAILURE_CHILD = textwrap.dedent(
    """
    import asyncio, os, sys
    from unittest.mock import MagicMock
    sys.path.insert(0, {root!r})
    import aiohttp, discord, bot

    def failure():
        return {failure}

    async def fake_start(token, *, reconnect=True):
        if {when!r} == "at-once":
            raise failure()
        if {when!r} == "storage":
            bot.client._open_storage({unopenable!r})
        print("READY", flush=True)
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)
        raise failure()

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    print("EXITED", flush=True)
    """
)


def _run_failure(tmp_path: Path, failure: str, when: str) -> tuple[int, str]:
    """Run bot.main() with a start() that fails as described; SIGTERM it once ready."""
    child = subprocess.Popen(
        [
            sys.executable,
            "-c",
            _FAILURE_CHILD.format(
                root=str(ROOT), failure=failure, when=when, unopenable=str(tmp_path / "no" / "such" / "x.db")
            ),
        ],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp_path,
    )
    assert child.stdout is not None
    lines: list[str] = []
    for line in child.stdout:
        lines.append(line)
        if line.strip() == "READY":
            child.send_signal(signal.SIGTERM)
            break
    rest, _ = child.communicate(timeout=15)
    return child.returncode, "".join(lines) + rest


_HTTP_500 = 'discord.HTTPException(MagicMock(status=500, reason="x"), "session closed")'


@pytest.mark.parametrize(
    "failure",
    [
        _HTTP_500,
        'aiohttp.ClientConnectionError("connection closed")',
        'RuntimeError("Session is closed")',
    ],
)
def test_the_fallout_of_closing_the_session_is_swallowed_after_the_signal(tmp_path, failure) -> None:
    code, output = _run_failure(tmp_path, failure, when="after-signal")
    assert code == 0, output
    assert "Startup was interrupted by the shutdown" in output
    assert "EXITED" in output


@pytest.mark.parametrize(
    "failure",
    ['ValueError("a genuine bug")', 'RuntimeError("something else entirely")', 'KeyError("x")'],
)
def test_any_other_error_after_the_signal_is_reraised(tmp_path, failure) -> None:
    code, output = _run_failure(tmp_path, failure, when="after-signal")
    assert code != 0, output
    assert "Traceback" in output
    assert "EXITED" not in output


def test_an_invalid_token_exits_non_zero_with_a_traceback(tmp_path) -> None:
    code, output = _run_failure(
        tmp_path, 'discord.LoginFailure("Improper token has been passed.")', when="at-once"
    )
    assert code != 0, output
    assert "Traceback" in output and "LoginFailure" in output


def test_a_database_that_cannot_be_opened_exits_non_zero(tmp_path) -> None:
    code, output = _run_failure(tmp_path, _HTTP_500, when="storage")
    assert code != 0, output
    assert "Traceback" in output and "OperationalError" in output
