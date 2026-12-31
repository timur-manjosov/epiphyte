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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import AsyncMock

import discord
import pytest
from aiohttp import web

import bot
import identity
import storage
from test_persistence import _captured, _commissioned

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
    path = _commissioned("current_01ac108.sql", tmp_path)
    client = _client(path)
    visited: list[int] = []
    entered = asyncio.Event()

    async def slow_advance(guild_id: int, now: float) -> None:
        visited.append(guild_id)
        entered.set()
        await asyncio.sleep(0.3)
        await client.set_channel(guild_id, 9900)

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
        assert reloaded.load_all()[visited[0]].channel_id == 9900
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
    path = _commissioned("current_01ac108.sql", tmp_path)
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
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    seen: list[bool] = []
    _hanging_gateway(monkeypatch, client, seen)
    started = time.monotonic()
    asyncio.run(asyncio.wait_for(client.close(), 15))
    assert time.monotonic() - started < bot.SHUTDOWN_CLOSE_SECONDS + bot.SHUTDOWN_HTTP_CLOSE_SECONDS + 0.2
    assert seen == [True]


def test_close_is_idempotent(tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))

    async def twice() -> None:
        await client.close()
        await client.close()

    asyncio.run(twice())


def test_a_tick_stops_between_guilds_once_shutdown_begins(tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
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
        bot.client._online = True
        bot.client._resume(1001)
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
    db = _commissioned("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _SIGTERM_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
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
            "SELECT count(*) FROM author_presence WHERE guild_id = 1001 AND author_id = ?",
            (identity.pseudonym(identity.read_key(), "water", 1001, 9_000_123),),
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
    db = _captured("current_01ac108.sql", tmp_path)
    base = storage.Storage(db)
    base_steps = base.load_all()[1001].structure.step_count
    base.close()
    child = subprocess.Popen(
        [sys.executable, "-c", _SIGKILL_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE,
        text=True,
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
    sys.path.insert(0, {root!r})
    import aiohttp, bot

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        bot.client._online = True
        bot.client._resume(1001)
        print("READY", flush=True)
        # Still "in setup_hook" when SIGTERM lands: the next Discord call fails
        # because close() has shut the HTTP session underneath it, with what
        # aiohttp really raises for a call in flight then.
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)
        raise aiohttp.ClientConnectionError("Connector is closed.")

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    print("EXITED", flush=True)
    """
)


def test_sigterm_during_startup_exits_cleanly(tmp_path) -> None:
    db = _commissioned("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _STARTUP_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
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
    path = _commissioned("current_01ac108.sql", tmp_path)
    client = _client(path)
    warnings: list[tuple] = []
    monkeypatch.setattr(bot._log, "warning", lambda *args, **kwargs: warnings.append(args))
    asyncio.run(client.close())

    for _ in range(3):
        asyncio.run(client.water_plant(1001, 123, time.time()))
    asyncio.run(client.water_plant(1002, 123, time.time()))

    dropped = [args for args in warnings if "dropped" in args[0]]
    assert sorted(args[1] for args in dropped) == [1001, 1002]


def test_a_tick_cut_off_by_the_grace_period_logs_its_dropped_write(monkeypatch, tmp_path) -> None:
    """A tick slower than SHUTDOWN_TICK_GRACE_SECONDS cannot write after the
    database is closed: its write is dropped, the disk keeps its last committed
    state, and the loss is logged rather than silent."""
    path = _commissioned("current_01ac108.sql", tmp_path)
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
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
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
        # Exactly what the installed discord.py and aiohttp raise when close()
        # shuts the session under a call (see the closed-session tests below).
        'aiohttp.ClientConnectionError("Connector is closed.")',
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
    [
        _HTTP_500,
        'discord.Forbidden(MagicMock(status=403, reason="Forbidden"), "Missing Access")',
        'discord.HTTPException(MagicMock(status=429, reason="Too Many Requests"), "rate limited")',
        "aiohttp.ClientConnectorDNSError(MagicMock(host='discord.com', port=443, ssl=True), "
        "OSError(-3, 'Temporary failure in name resolution'))",
        'aiohttp.ClientConnectionError("connection reset")',
        'ValueError("a genuine bug")',
        'RuntimeError("something else entirely")',
        'KeyError("x")',
    ],
)
def test_any_other_error_after_the_signal_finishes_the_shutdown_and_exits_1(tmp_path, failure) -> None:
    code, output = _run_failure(tmp_path, failure, when="after-signal")
    assert code == 1, output
    assert "Unexpected error after the shutdown signal" in output, output
    assert "Traceback" in output
    assert "Shut down cleanly." in output  # the shutdown itself still ran to the end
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


# --- what closing the session really raises (third review, N2) -----------------------
#
# Run against the installed discord.py and aiohttp: a local server that never
# answers stands in for Discord, and the HTTP client is closed under each kind of
# call startup makes. If a dependency update changes what is raised, these fail
# instead of a genuine error being swallowed, or a clean shutdown exiting 1.


async def _stalling_discord(monkeypatch, *, login_answers: bool = True) -> web.AppRunner:
    async def handle(request: web.Request) -> web.Response:
        if login_answers and request.path.endswith("/users/@me"):
            return web.json_response({"id": "1", "username": "x", "discriminator": "0", "avatar": None})
        await asyncio.sleep(30)
        return web.json_response({})

    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", handle)
    runner = web.AppRunner(app, shutdown_timeout=0.1)  # do not wait out the stalled handlers
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = runner.addresses[0][1]
    monkeypatch.setattr(discord.http.Route, "BASE", f"http://127.0.0.1:{port}/api/v10")
    return runner


async def _raised_when_closed(call, close) -> BaseException:
    task = asyncio.create_task(call)
    await asyncio.sleep(0.2)
    await close()
    try:
        await task
    except Exception as error:  # noqa: BLE001 — the point is what it is
        return error
    raise AssertionError("closing the session did not fail the call")


@pytest.mark.parametrize("call", ["request in flight", "request after close", "sync in flight"])
def test_closing_the_session_raises_only_what_counts_as_shutdown_fallout(monkeypatch, call) -> None:
    async def scenario() -> BaseException:
        runner = await _stalling_discord(monkeypatch)
        try:
            client = discord.Client(intents=discord.Intents.default())
            await client.http.static_login("not-a-real-token")
            if call == "request after close":
                await client.http.close()
                try:
                    await client.http.request(discord.http.Route("GET", "/gateway"))
                except Exception as error:  # noqa: BLE001
                    return error
                raise AssertionError("a request on a closed session did not fail")
            if call == "sync in flight":
                client._connection.application_id = 1
                tree = discord.app_commands.CommandTree(client)
                return await _raised_when_closed(tree.sync(), client.http.close)
            return await _raised_when_closed(
                client.http.request(discord.http.Route("GET", "/gateway")), client.http.close
            )
        finally:
            await runner.cleanup()

    error = asyncio.run(scenario())
    assert bot._is_shutdown_fallout(error), repr(error)


def test_closing_the_client_under_an_in_flight_login_counts_as_shutdown_fallout(monkeypatch) -> None:
    async def scenario() -> BaseException:
        runner = await _stalling_discord(monkeypatch, login_answers=False)
        try:
            client = discord.Client(intents=discord.Intents.default())
            return await _raised_when_closed(client.login("not-a-real-token"), client.close)
        finally:
            await runner.cleanup()

    error = asyncio.run(scenario())
    assert bot._is_shutdown_fallout(error), repr(error)


# --- the exit status rule (third review, N1) -----------------------------------------


def test_a_clean_shutdown_may_exit_0(tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    asyncio.run(client.close())
    assert client.shutdown_failure() is None


def test_a_busy_checkpoint_still_exits_0(monkeypatch, tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    monkeypatch.setattr(
        storage.Storage, "checkpoint", lambda self, busy_timeout: storage.CheckpointResult(True, 7, 7)
    )
    asyncio.run(client.close())
    assert client._final_checkpoint == "busy"
    assert client.shutdown_failure() is None


def test_a_failed_checkpoint_exits_1(monkeypatch, tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))

    def fail(self, busy_timeout):
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(storage.Storage, "checkpoint", fail)
    asyncio.run(client.close())
    assert client.shutdown_failure() == "the final WAL checkpoint failed"


def test_a_connection_that_cannot_be_closed_exits_1_after_closing_the_rest(monkeypatch, tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    asyncio.run(client._store(client._states[1001]))  # opens a guild connection
    real_close = storage.Storage.close
    refusing = client._guild_storages[1001]
    closed: list[storage.Storage] = []

    def close(self):
        closed.append(self)
        if self is refusing:
            raise sqlite3.OperationalError("unable to close")
        real_close(self)

    monkeypatch.setattr(storage.Storage, "close", close)
    asyncio.run(client.close())
    assert len(closed) == 2, "the shared connection must still be closed"
    assert client.shutdown_failure() == "the database was not closed"
    real_close(refusing)


def test_a_deadline_before_the_database_was_closed_exits_1(monkeypatch, tmp_path) -> None:
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    monkeypatch.setattr(bot, "SHUTDOWN_CLOSE_SECONDS", 0.2)

    async def scenario() -> None:
        async with client._guild_db_lock(1001):  # a write that never finishes
            client._guild_storage(1001)
            await client.close()

    asyncio.run(scenario())
    assert client.shutdown_failure() == "the database was not closed"
    for guild_storage in client._guild_storages.values():
        guild_storage.close()
    if client._storage is not None:
        client._storage.close()


# --- errors raised while the loop's leftover tasks are cancelled (third review, N5) --


def test_a_task_failing_while_cancelled_at_teardown_is_logged(monkeypatch) -> None:
    monkeypatch.setattr(bot, "client", bot.EpiphyteClient())  # no shutdown under way
    warnings: list[tuple[tuple, dict]] = []
    monkeypatch.setattr(bot._log, "warning", lambda *args, **kwargs: warnings.append((args, kwargs)))

    async def fails_when_cancelled() -> None:
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            raise RuntimeError("teardown boom") from None

    left_running: list[asyncio.Task] = []

    async def serve(token: str) -> None:
        left_running.append(asyncio.create_task(fails_when_cancelled(), name="fails-when-cancelled"))
        left_running.append(asyncio.create_task(asyncio.sleep(3600), name="cancelled-quietly"))
        await asyncio.sleep(0)

    monkeypatch.setattr(bot, "_serve", serve)
    with ThreadPoolExecutor() as executor:
        bot._run_event_loop("not-a-real-token", executor)

    assert len(warnings) == 1, warnings
    args, kwargs = warnings[0]
    assert "fails-when-cancelled" in args
    assert isinstance(kwargs["exc_info"], RuntimeError)


# --- setup_hook racing a shutdown (third review, N6) --------------------------------


def _no_connection_left(client: bot.EpiphyteClient) -> bool:
    return client._storage is None and not client._guild_storages and client._scheduler is None


def test_setup_hook_after_a_finished_close_leaves_no_connection_open(monkeypatch, tmp_path) -> None:
    """close() ran to the end before the login task got to setup_hook: the
    database setup_hook opens is closed again at once, and no tick starts."""
    monkeypatch.chdir(tmp_path)  # setup_hook opens storage.DEFAULT_DB_PATH relative to CWD
    client = bot.EpiphyteClient()
    client.tree.sync = AsyncMock()  # type: ignore[method-assign]

    async def scenario() -> None:
        await client.close()
        await client.setup_hook()

    asyncio.run(scenario())
    try:
        assert _no_connection_left(client)
        assert client.shutdown_failure() is None
    finally:
        if client._storage is not None:
            client._storage.close()


def test_setup_hook_whose_sync_returns_after_close_leaves_no_connection_open(monkeypatch, tmp_path) -> None:
    """Shutdown begins while the command sync is in flight and the sync still
    returns normally after close() has finished."""
    monkeypatch.chdir(tmp_path)
    client = bot.EpiphyteClient()
    entered = asyncio.Event()
    release = asyncio.Event()

    async def sync(*args, **kwargs) -> list:
        entered.set()
        await release.wait()
        return []

    client.tree.sync = sync  # type: ignore[method-assign]

    async def scenario() -> None:
        starting = asyncio.create_task(client.setup_hook())
        await entered.wait()
        await client.close()
        release.set()
        await starting

    asyncio.run(scenario())
    try:
        assert _no_connection_left(client)
    finally:
        if client._storage is not None:
            client._storage.close()


def test_closing_the_storage_twice_at_once_closes_each_connection_once(monkeypatch, tmp_path) -> None:
    """setup_hook's close of what it opened can overlap close()'s own."""
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    asyncio.run(client._store(client._states[1001]))  # opens a guild connection
    real_close = storage.Storage.close
    closed: list[storage.Storage] = []

    def close(self):
        closed.append(self)
        real_close(self)

    monkeypatch.setattr(storage.Storage, "close", close)

    async def scenario() -> None:
        async with client._guild_db_lock(1001):  # a write in flight: both closes queue behind it
            first = asyncio.create_task(client._close_storage())
            second = asyncio.create_task(client._close_storage())
            await asyncio.sleep(0.05)
        await asyncio.gather(first, second)

    asyncio.run(scenario())
    assert len(closed) == len(set(map(id, closed))) == 2
    assert client._storage is None and not client._guild_storages


# --- a write queued behind the shutdown's close (third review, side finding) --------


@pytest.mark.parametrize("write", ["watering", "full save", "presence"])
def test_a_write_queued_behind_the_close_is_dropped_with_one_warning(monkeypatch, tmp_path, write) -> None:
    """A write that queues for its guild's lock behind close() finds the
    database detached instead of using the connection close() has just closed:
    one warning, no exception, no traceback. This holds because every writer
    takes the connection and the lock with no await in between (see
    _guild_db_lock); the test pins it for three kinds of writer."""
    client = _client(_commissioned("current_01ac108.sql", tmp_path))
    asyncio.run(client._store(client._states[1001]))  # opens the guild connection
    warnings: list[tuple] = []
    errors: list[tuple] = []
    monkeypatch.setattr(bot._log, "warning", lambda *args, **kwargs: warnings.append(args))
    monkeypatch.setattr(bot._log, "exception", lambda *args, **kwargs: errors.append(args))
    state = client._states[1001]
    writes = {
        "watering": lambda: client.water_plant(1001, 123, time.time()),
        "full save": lambda: client._store(dataclasses.replace(state, moisture=0.5)),
        "presence": lambda: client._receive(1001, 9_000_777, time.time(), "reaction", 1),
    }

    async def scenario() -> list[object]:
        async with client._guild_db_lock(1001):  # a write in flight
            closing = asyncio.create_task(client.close())
            await asyncio.sleep(0.05)  # close() now waits for this guild's lock
            queued = asyncio.create_task(writes[write]())
            await asyncio.sleep(0.05)  # and the new write waits behind it
        return await asyncio.gather(closing, queued, return_exceptions=True)

    results = asyncio.run(scenario())
    assert results == [None, None], results
    assert [args[1] for args in warnings if "dropped" in args[0]] == [1001]
    assert errors == []


@pytest.mark.parametrize("write", ["watering", "full save"])
def test_a_write_that_took_its_connection_before_the_close_is_written_first(tmp_path, write) -> None:
    """The other side of the same invariant: a write that has its connection
    when close() begins is already queued ahead of it, so it lands on disk
    before that connection is closed."""
    path = _commissioned("current_01ac108.sql", tmp_path)
    client = _client(path)
    asyncio.run(client._store(client._states[1001]))  # opens the guild connection
    client._online = True
    client._resume(1001)
    original = client.state(1001)
    writes = {
        "watering": lambda: client.water_plant(1001, 123, original.last_update),
        "full save": lambda: client.set_channel(1001, 4321),
    }

    async def scenario() -> list[object]:
        async with client._guild_db_lock(1001):  # a write in flight
            queued = asyncio.create_task(writes[write]())
            await asyncio.sleep(0)  # the write takes its connection
            closing = asyncio.create_task(client.close())
            await asyncio.sleep(0.2)
        return await asyncio.gather(queued, closing, return_exceptions=True)

    assert asyncio.run(scenario()) == [None, None]
    reloaded = storage.Storage(path)
    try:
        committed = reloaded.load_all()[1001]
        if write == "watering":
            assert committed.moisture == pytest.approx(original.moisture + 0.05)
        else:
            assert committed.channel_id == 4321
    finally:
        reloaded.close()
