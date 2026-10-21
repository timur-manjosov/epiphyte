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

from test_persistence import _restore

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
    db = _restore("current_01ac108.sql", tmp_path)
    child = subprocess.Popen(
        [sys.executable, "-c", _CHILD.format(root=str(ROOT), db=db, render_in_flight=render_in_flight)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp_path,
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
