"""Record what 01ac108's own presence and thread code computed, as a fixture.

Run from the repository root (``python tests/fixtures/record_presence_reference.py``).
It needs the git history and discord.py, which is why its output is checked in
and the tests that use it need neither.

The arithmetic that ``structure.credit_presence``, ``structure.decay_presence``
and ``structure.thread_census`` now hold used to live inline in ``bot.py``
(``_water_author_presence``, ``_guild_author_breadth``, ``_voice_activity`` and
``_guild_thread_depth``). This script checks those modules out of ``01ac108``
with ``git show``, drives the *old* bot methods in a separate interpreter (so
nothing of the current code can leak in), and writes their results for a fixed,
seeded set of inputs to ``presence_reference_01ac108.json``.
``tests/test_presence.py`` then holds the new pure functions to exactly those
results. Regenerating is only ever needed if the input set changes.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
COMMIT = "01ac108"
MODULES = ("bot.py", "moisture.py", "structure.py", "storage.py", "render.py", "voice.py", "presentation.py")
OUT = HERE / "presence_reference_01ac108.json"

DAY = 24 * 60 * 60
NOW = 1_790_000_000.0

#: Runs inside the old checkout. Reads the inputs as JSON on stdin and prints the
#: old methods' results as JSON on stdout.
_DRIVER = r"""
import asyncio, json, sys
sys.path.insert(0, sys.argv[1])
import bot

cases = json.load(sys.stdin)
out = {"credit": [], "sweep": [], "voice": [], "threads": []}

async def run():
    for entry, amount, now in cases["credit"]:
        client = bot.EpiphyteClient()
        if entry is not None:
            client._author_presence[1] = {7: tuple(entry)}
        await client._water_author_presence(1, 7, amount, now)
        out["credit"].append(list(client._author_presence[1][7]))
    for ledger, now in cases["sweep"]:
        client = bot.EpiphyteClient()
        client._author_presence[1] = {int(k): tuple(v) for k, v in ledger.items()}
        breadth = await client._guild_author_breadth(1, now)
        stale = sorted(int(k) for k in ledger if int(k) not in client._author_presence[1])
        out["sweep"].append([breadth, stale])
    for ledger, now in cases["voice"]:
        client = bot.EpiphyteClient()
        client._voice_presence[1] = {int(k): tuple(v) for k, v in ledger.items()}
        out["voice"].append(client._voice_activity(1, now))
    for threads, now in cases["threads"]:
        client = bot.EpiphyteClient()
        client._thread_activity[1] = {
            int(t): {int(a): tuple(row) for a, row in rows.items()} for t, rows in threads.items()
        }
        depth = await client._guild_thread_depth(1, now)
        stale = sorted(int(t) for t in threads if int(t) not in client._thread_activity[1])
        out["threads"].append([depth, stale])

asyncio.run(run())
print(json.dumps(out))
"""


def _inputs() -> dict:
    """A fixed, seeded spread of inputs, including the edges each function has."""
    rng = random.Random(f"presence-reference:{COMMIT}")
    week = 7 * DAY

    def weight() -> float:
        return rng.choice([0.0, 0.004, 0.01, 0.3, 1.0, rng.random()])

    def ledger() -> dict:
        return {
            str(person): [
                weight(),
                NOW - rng.choice([0.0, 1.0, DAY, week, 6 * week, rng.uniform(0, 10 * week)]),
            ]
            for person in rng.sample(range(1, 10_000), rng.randint(0, 12))
        }

    def threads() -> dict:
        result = {}
        for thread in rng.sample(range(1, 10_000), rng.randint(0, 6)):
            rows = {}
            for author in rng.sample(range(1, 100), rng.randint(1, 4)):
                first = NOW - rng.uniform(0, 3 * week)
                last = min(NOW, first + rng.choice([0.0, 60.0, 1800.0, 7200.0, rng.uniform(0, 2 * week)]))
                rows[str(author)] = [rng.randint(0, 5), first, last]
            result[str(thread)] = rows
        return result

    credit = [[None, 0.05, NOW], [[1.0, NOW], 0.05, NOW], [[0.5, NOW - week], 0.025, NOW]]
    credit += [
        [
            rng.choice([None, [weight(), NOW - rng.uniform(0, 4 * week)]]),
            rng.choice([0.05, 0.025, 0.0125, 0.0]),
            NOW,
        ]
        for _ in range(200)
    ]
    return {
        "credit": credit,
        "sweep": [[ledger(), NOW] for _ in range(200)],
        "voice": [[ledger(), NOW] for _ in range(200)],
        "threads": [[threads(), NOW] for _ in range(200)],
    }


def main() -> None:
    """Check out 01ac108, run its methods on the inputs, write inputs and results."""
    inputs = _inputs()
    with tempfile.TemporaryDirectory() as checkout:
        for module in MODULES:
            source = subprocess.run(
                ["git", "-C", str(ROOT), "show", f"{COMMIT}:{module}"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            (Path(checkout) / module).write_text(source, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", "-c", _DRIVER, checkout],
            input=json.dumps(inputs),
            check=True,
            capture_output=True,
            text=True,
        )
    outputs = json.loads(result.stdout)
    OUT.write_text(
        json.dumps({"commit": COMMIT, "inputs": inputs, "outputs": outputs}, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
