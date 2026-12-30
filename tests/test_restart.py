"""End-to-end restart tests: old data in, two real process lifetimes, same state out.

* An old-format database (the Phase-7 fixture, and the 01ac108 one) is opened
  by a real bot process, which runs a metabolic tick and a watering and is then
  stopped with SIGTERM, the way ``docker compose`` stops it. A second process
  starts on the same file. Everything the first one held at shutdown must be
  exactly what the second one loads.
* The database this version leaves behind is then read by the *previous*
  version's own ``storage.py`` (checked out from git at ``01ac108``), which is
  evidence of file compatibility only. An older writer cannot preserve Firstlight history.

Discord is never contacted: ``client.start`` is replaced by a stand-in that does
what a connected bot would do with the time — tick and water — and then waits
for shutdown exactly like the gateway's connect loop.
"""

from __future__ import annotations

import json
import shutil
import signal
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

import identity
from test_persistence import _commissioned

ROOT = Path(__file__).resolve().parents[1]
#: The production version this pass started from, and the rollback target.
PREVIOUS = "01ac108"

#: Prints one JSON line describing every persisted table, as the given code loads it.
_DUMP = """
import json, sys
sys.path.insert(0, {code!r})
import storage, structure
s = storage.Storage({db!r})
states = s.load_all()
print(json.dumps({{
    "states": {{str(g): [structure.serialize(st.structure), st.moisture, st.last_update, st.channel_id,
                         st.message_id, st.dead_ticks, st.channel_unreachable_since]
                for g, st in sorted(states.items())}},
    "authors": {{str(g): sorted([str(a), w, t] for a, (w, t) in v.items())
                 for g, v in sorted(s.load_all_author_presence().items())}},
    "days": {{str(g): sorted(v.items()) for g, v in sorted(s.load_all_daily_activity().items())}},
    "years": {{str(g): sorted([y, r.ticks, r.moisture_sum, r.wood_lost] for y, r in v.items())
               for g, v in sorted(s.load_all_yearly_rings().items())}},
}}, sort_keys=True))
s.close()
"""

_LIFETIME = textwrap.dedent(
    """
    import asyncio, os, sys, time
    sys.path.insert(0, {root!r})
    import bot

    async def fake_start(token, *, reconnect=True):
        bot.client._open_storage({db!r})
        bot.client._online = True
        bot.client._resume(1001)

        async def unreachable(_channel_id):
            return None

        bot.client._text_channel = unreachable
        if {active!r}:
            await bot.client.metabolic_tick()
            await bot.client.water_plant(1001, 9_000_321, time.time())
        print("READY", flush=True)
        while not bot.client.is_closed():
            await asyncio.sleep(0.05)

    bot.client.start = fake_start
    os.environ[bot.TOKEN_ENV] = "not-a-real-token"
    bot.main()
    """
)


def _dump(code: Path, db: str) -> dict:
    """Load ``db`` with the ``storage.py`` found in ``code``, in a fresh process."""
    out = subprocess.run(
        [sys.executable, "-c", _DUMP.format(code=str(code), db=db)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return json.loads(out)


def _one_lifetime(db: str, cwd: Path, active: bool = True) -> None:
    """Run the bot on ``db`` until ready, then SIGTERM it and require a clean exit.

    ``active`` runs a metabolic tick and a watering before ready; without it the
    process only starts, loads and shuts down again.
    """
    child = subprocess.Popen(
        [sys.executable, "-c", _LIFETIME.format(root=str(ROOT), db=db, active=active)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=cwd,
    )
    assert child.stdout is not None
    for line in child.stdout:  # log lines may come first
        if line.strip() == "READY":
            break
    else:
        pytest.fail("bot process exited before it was ready")
    child.send_signal(signal.SIGTERM)
    output, _ = child.communicate(timeout=10)
    assert child.returncode == 0, output
    assert "Shut down cleanly." in output


@pytest.mark.parametrize("fixture", ["legacy_phase7.sql", "current_01ac108.sql"])
def test_old_data_survives_two_lifetimes_unchanged(fixture: str, tmp_path) -> None:
    db = _commissioned(fixture, tmp_path)
    _one_lifetime(db, tmp_path)
    after_first = _dump(ROOT, db)
    assert "1001" in after_first["states"]
    expected = identity.pseudonym(identity.read_key(), "water", 1001, 9_000_321)
    assert any(author[0] == str(expected) for author in after_first["authors"]["1001"])

    # A start and a clean stop with nothing happening in between -- a restart
    # on its own -- must leave exactly what the first lifetime left.
    _one_lifetime(db, tmp_path, active=False)
    assert _dump(ROOT, db) == after_first
    _one_lifetime(db, tmp_path)
    after_second = _dump(ROOT, db)
    for guild, state in after_first["states"].items():
        assert after_second["states"][guild][0]["step_count"] >= state[0]["step_count"]


def _previous_version(tmp_path: Path) -> Path:
    """Check out the previous version's pure modules and storage into ``tmp_path``."""
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("needs the git history (not available in the 3.11 test container)")
    target = tmp_path / PREVIOUS
    target.mkdir()
    for module in ("storage.py", "structure.py", "moisture.py"):
        source = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{PREVIOUS}:{module}"],
            capture_output=True,
            text=True,
        )
        if source.returncode != 0:
            pytest.skip(f"{PREVIOUS} is not in this clone's history")
        (target / module).write_text(source.stdout, encoding="utf-8")
    return target


@pytest.mark.parametrize("fixture", ["legacy_phase7.sql", "current_01ac108.sql"])
def test_the_previous_version_reads_what_this_version_writes(fixture: str, tmp_path) -> None:
    """Read compatibility only: 01ac108's own loader reads this version's file
    and sees exactly what this version sees."""
    previous = _previous_version(tmp_path)
    db = _commissioned(fixture, tmp_path)
    _one_lifetime(db, tmp_path)
    assert _dump(previous, db) == _dump(ROOT, db)
