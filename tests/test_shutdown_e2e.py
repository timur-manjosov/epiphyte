"""End-to-end shutdown under the worst case, in a real process.

Docker sends SIGKILL ten seconds after SIGTERM. Everything that can stretch a
shutdown happens at once here:

* the gateway's websocket ``close()`` never returns (discord.py would wait up
  to its 30 s ws_close timeout);
* a metabolic tick is in flight inside a slow ``advance_life``, driven by the
  real ``metabolic_tick``;
* a render is in flight in a worker thread and keeps running for 20 s.

The process runs the real ``bot.main()``, with only ``client.start`` replaced by
a stand-in that does what a connected bot would have done: open the database,
hold an aiohttp session as ``login()`` would, attach the hanging websocket, and
start the tick and the render. The budget from SIGTERM to process exit is
asserted at 7 s, leaving 3 s of margin to SIGKILL.
"""

from __future__ import annotations

import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

import storage
from test_persistence import _commissioned

ROOT = Path(__file__).resolve().parents[1]

#: Asserted ceiling from SIGTERM to process exit. Docker kills at 10 s.
BUDGET_SECONDS = 7.0

_CHILD = textwrap.dedent(
    """
    import asyncio, io, os, sys, time
    sys.path.insert(0, {root!r})
    import aiohttp, discord, bot, render

    class HangingWebSocket:
        open = True
        async def close(self, code=1000):
            database_closed = bot.client._storage is None and not bot.client._guild_storages
            print(f"GATEWAY-CLOSE database_closed={{database_closed}}", flush=True)
            await asyncio.sleep(30)  # discord.py's ws_close timeout

    def slow_render(*args, **kwargs):
        time.sleep(20)  # a render still running in a worker thread
        return io.BytesIO(b"png")

    async def slow_advance(guild_id, now):
        await asyncio.sleep(30)  # a tick in flight, mid-guild

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        bot.client._online = True
        bot.client._resume(1001)
        bot.client.http._HTTPClient__session = aiohttp.ClientSession()  # what login() creates
        bot.client.ws = HangingWebSocket()
        bot.client.advance_life = slow_advance
        render.render = slow_render
        asyncio.create_task(bot.client.metabolic_tick())
        if {render_in_flight!r}:
            state = bot.client._states[1001]
            asyncio.create_task(bot.client._render_bytes(state.structure, 0.5))
        await asyncio.sleep(0.2)  # let both get going
        print("READY", flush=True)
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    """
)


@pytest.mark.parametrize(
    "render_in_flight",
    [
        True,  # the worst case: exit has to leave a busy worker thread behind
        False,  # nothing left behind: the interpreter exits normally, finalizers run,
        # and an unclosed aiohttp session would be reported on stderr
    ],
)
def test_worst_case_shutdown_ends_within_budget_with_the_database_closed_first(
    tmp_path, render_in_flight: bool
) -> None:
    db = _commissioned("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _CHILD.format(root=str(ROOT), db=db, render_in_flight=render_in_flight)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
    )
    assert child.stdout is not None
    for line in child.stdout:
        if line.strip() == "READY":
            break
    started = time.monotonic()
    child.send_signal(signal.SIGTERM)
    try:
        output, _ = child.communicate(timeout=15)
    except subprocess.TimeoutExpired:
        child.kill()
        output, _ = child.communicate()
    elapsed = time.monotonic() - started

    assert child.returncode == 0, output
    assert elapsed <= BUDGET_SECONDS, f"shutdown took {elapsed:.2f} s\n{output}"
    assert "GATEWAY-CLOSE database_closed=True" in output, output
    assert "Unclosed client session" not in output, output
    assert "Unclosed connector" not in output, output
    wal = Path(db + "-wal")
    assert not wal.exists() or wal.stat().st_size == 0


# --- an external reader holds the database during shutdown (third review, M1) -------

_READER_CHILD = textwrap.dedent(
    """
    import dataclasses, os, sys, time, asyncio
    sys.path.insert(0, {root!r})
    import bot

    async def hold_a_guild_lock(seconds):
        # A write still running when shutdown begins: close() has to wait for
        # this guild's lock until `seconds` after the signal.
        async with bot.client._guild_db_lock(1002):
            print("LOCKED", flush=True)
            while bot.client._shutdown_started is None or (
                time.monotonic() < bot.client._shutdown_started + seconds
            ):
                await asyncio.sleep(0.01)

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        bot.client._online = True
        bot.client._resume(1001)
        state = bot.client._states[1001]
        await bot.client.set_channel(1001,4242)  # frames in the WAL
        bot.client._guild_storage(1002)  # a second guild connection close() must take in turn
        if {hold_seconds!r}:
            asyncio.create_task(hold_a_guild_lock({hold_seconds!r}))
            await asyncio.sleep(0.05)
        print("READY", flush=True)
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    """
)

_READER = textwrap.dedent(
    """
    import sqlite3, sys, time
    connection = sqlite3.connect(sys.argv[1], isolation_level=None)
    connection.execute("BEGIN")
    connection.execute("SELECT count(*) FROM plant_state").fetchone()
    print("HOLDING", flush=True)
    time.sleep(60)
    """
)

#: Asserted ceiling from SIGTERM to process exit with an external reader present.
READER_BUDGET_SECONDS = 6.5


@pytest.mark.parametrize(
    "hold_seconds",
    [
        0.0,  # the shutdown reaches the checkpoint at once
        4.2,  # the checkpoint starts only after a long wait for a guild's lock
    ],
)
def test_an_external_reader_cannot_hold_the_shutdown_past_its_budget(tmp_path, hold_seconds: float) -> None:
    """A backup or a pre-deploy check reading the database while the bot stops
    blocks the final TRUNCATE checkpoint. The checkpoint gives up within its
    own short busy timeout, says so, and does not claim a clean shutdown; the
    data stays durable in the WAL and is there on the next start."""
    db = _commissioned("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _READER_CHILD.format(root=str(ROOT), db=db, hold_seconds=hold_seconds)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
    )
    assert child.stdout is not None
    for line in child.stdout:
        if line.strip() == "READY":
            break
    # The reader starts only now, so its snapshot includes the bot's frames.
    reader = subprocess.Popen([sys.executable, "-c", _READER, db], stdout=subprocess.PIPE, text=True)
    try:
        assert reader.stdout is not None
        assert reader.stdout.readline().strip() == "HOLDING"
        started = time.monotonic()
        child.send_signal(signal.SIGTERM)
        try:
            output, _ = child.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            child.kill()
            output, _ = child.communicate()
        elapsed = time.monotonic() - started
    finally:
        reader.kill()
        reader.wait()

    assert elapsed <= READER_BUDGET_SECONDS, f"shutdown took {elapsed:.2f} s\n{output}"
    assert "Final WAL checkpoint could not finish" in output, output
    assert "Shut down cleanly." not in output, output
    reopened = storage.Storage(db)
    try:
        assert reopened._connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert reopened.load_all()[1001].channel_id == 4242
    finally:
        reopened.close()


# --- a second SIGINT while main() waits for a busy worker (third review, N4) ---------

_RENDER_CHILD = textwrap.dedent(
    """
    import asyncio, io, os, sys, time
    sys.path.insert(0, {root!r})
    import bot, render

    def slow_render(*args, **kwargs):
        time.sleep(20)  # a render still running in a worker thread
        return io.BytesIO(b"png")

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        bot.client._online = True
        bot.client._resume(1001)
        render.render = slow_render
        state = bot.client._states[1001]
        asyncio.create_task(bot.client._render_bytes(state.structure, 0.5))
        await asyncio.sleep(0.2)
        print("READY", flush=True)
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    """
)


def test_a_second_sigint_while_waiting_for_a_worker_cannot_hold_the_exit(tmp_path) -> None:
    """Ctrl-C twice: the second lands after the event loop is closed, while
    main() waits for a busy render. It must not turn into a KeyboardInterrupt
    that skips the bounded exit and leaves Python joining the thread for good."""
    db = _commissioned("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _RENDER_CHILD.format(root=str(ROOT), db=db)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=tmp_path,
    )
    assert child.stdout is not None
    for line in child.stdout:
        if line.strip() == "READY":
            break
    started = time.monotonic()
    child.send_signal(signal.SIGINT)
    lines: list[str] = []
    for line in child.stdout:
        lines.append(line)
        if "Shut down cleanly." in line:
            break
    time.sleep(0.5)  # the loop is closed by now; main() is joining the worker
    child.send_signal(signal.SIGINT)
    try:
        rest, _ = child.communicate(timeout=25)
    except subprocess.TimeoutExpired:
        child.kill()
        rest, _ = child.communicate()
    elapsed = time.monotonic() - started
    output = "".join(lines) + rest

    assert elapsed <= BUDGET_SECONDS, f"shutdown took {elapsed:.2f} s\n{output}"
    assert child.returncode == 0, output
    assert "KeyboardInterrupt" not in output, output
