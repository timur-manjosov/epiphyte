"""Build the stopped synthetic population using the actual Nord writer and painter.

Only a clean export of the reviewed historical tree is a valid source. The
child imports that tree before any application code. It can create or reopen
one disposable file with a fixed name. It cannot commission an installation.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from collections.abc import Callable, Iterator
from contextlib import closing
from dataclasses import asdict, dataclass
from functools import partial
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import control, offline
from lab.control import Report

if TYPE_CHECKING:
    import storage
    import structure as s

COMMIT = "85070ccca585152af330c7c134cd4a876a70c016"
_SOURCE = "2f022661b5d8c14b03f53cdfdaea70559f0957bfe15520565a6a2b6b5610117e"
NAME = "synthetic-nord.db"
UPDATED = 1_767_232_800.0  # 02:00 UTC, 1 January 2026
CAPTURE = UPDATED + 7200
_STANDARD = 0x5A5A_1234_ABCD_0F0F
TABLES = (
    "plant_state",
    "yearly_ring",
    "guild_command_cleanup",
    "daily_activity",
    "author_presence",
    "reactor_presence",
    "voice_presence",
    "thread_activity",
)


def pin(tree: Path) -> Path:
    """Check all 37 tracked Python sources, including legacy test fixtures."""
    tree = tree.resolve()
    if control.sources(tree) != _SOURCE:
        raise ValueError(f"Expected a separate clean export of {COMMIT}")
    return tree


@dataclass(frozen=True)
class Season:
    """A constant signal interval on Nord's ordinary hourly grid."""

    steps: int
    water: float
    breadth: float = 0.8
    rhythm: float = 0.5
    warmth: float = 0.5
    depth: float = 0.5


@dataclass(frozen=True)
class Specimen:
    """Stored moisture is an explicit last sample. Dead waits have no growth step."""

    label: str
    seed: int
    seasons: tuple[Season, ...]
    moisture: float
    dead_ticks: int = 0

    @property
    def steps(self) -> int:
        """Total observed steps in the current body."""
        return sum(phase.steps for phase in self.seasons)


def recipes() -> tuple[Specimen, ...]:
    """The original dense, scarred, flowering, tipless and giant controls plus quiet lives."""
    return (
        *(Specimen(f"sleep-{i + 1}", 300 + i, (Season(i, 0.0),), 0.0 if i else 1.0) for i in range(8)),
        Specimen("shoot", 1, (Season(2, 1.0),), 1.0),
        Specimen("dense", (1 << 63) - 1, (Season(45, 1.0),), 1.0),
        Specimen("flower", _STANDARD, (Season(360, 0.7, warmth=1.0),), 0.86),
        Specimen("year", _STANDARD, (Season(2688, 0.7),), 0.7),
        Specimen(
            "scar",
            0x43C5_B7AA_22BF_21D2,
            (
                Season(90, 0.81, 0.76, 0.72, 0.72, 0.78),
                Season(7, 0.0),
                Season(42, 0.89, 0.5, 0.5, 0.0),
            ),
            0.81,
        ),
        Specimen("tipless", 42, (Season(100, 0.7), Season(6, 0.0)), 0.0),
        Specimen("passenger", _STANDARD, (Season(17520, 0.7),), 0.7),
        Specimen("handover", 42, (Season(6, 1.0), Season(10, 0.0)), 0.0, 2),
    )


def _hours(case: Specimen) -> Iterator[tuple[int, Season, int]]:
    import structure as s

    start = UPDATED - (case.steps + case.dead_ticks) * 3600
    for phase in case.seasons:
        times = (start + k * 3600 for k in range(1, phase.steps + 1))
        for year, ticks in groupby(times, s.calendar_year):
            if phase.water:
                yield year, phase, sum(1 for _ in ticks)
            else:
                for _ in ticks:
                    yield year, phase, 1
        start += 3600 * phase.steps


def grow(
    case: Specimen, record: Callable[[int, float, int], None] | None = None
) -> tuple[s.Structure, dict[int, s.YearRecord]]:
    """Run all hours. Batch only lossless steps within one UTC year and signal interval."""
    import structure as s

    body = s.germinate(case.seed)
    genome = s.genome_from_seed(body.seed)
    years: dict[int, s.YearRecord] = {}
    for year, phase, count in _hours(case):
        prior = years.get(year, s.YearRecord(year, 0, 0.0, 0))
        before = s.dead_node_count(body)
        body = s.grow(
            body, genome, phase.water, count, phase.breadth, phase.rhythm, phase.warmth, phase.depth
        )
        lost = s.dead_node_count(body) - before
        if lost and count > 1:
            raise ValueError("A tissue loss requires a single observed step")
        total = prior.moisture_sum
        for _ in range(count):
            total += phase.water
            if record:
                record(year, phase.water, lost)
        years[year] = s.YearRecord(year, prior.ticks + count, total, prior.wood_lost + lost)
    s.validate(body)
    if body.step_count != case.steps or s.is_dead(body) != bool(case.dead_ticks):
        raise ValueError("Unexpected Nord lifespan")
    return body, years


class _Writes(Protocol):
    """The four historical APIs retired by Clearwater."""

    def upsert_author_presence(self, g: int, p: int, weight: float, last: float) -> None: ...
    def upsert_reactor_presence(self, g: int, p: int, weight: float, last: float) -> None: ...
    def upsert_voice_presence(self, g: int, p: int, weight: float, last: float) -> None: ...
    def upsert_thread_activity(self, g: int, t: int, p: int, last: float, inc: bool) -> None: ...
    def increment_daily_activity(self, g: int, day: int) -> None: ...


def _community(store: _Writes, guild: int) -> None:
    import structure as s

    # Synthetic persisted ledger samples, separate from the historical
    # growth drivers. Cross the 512-row conversion batch in every domain.
    for j in range(66):
        person = 40_000 + j
        last = UPDATED - 300 - 60 * j
        store.upsert_author_presence(guild, person, (j + 1) / 66, last)
        store.upsert_reactor_presence(guild, person, (66 - j) / 66, last)
        store.upsert_voice_presence(guild, person, (j % 3 + 1) / 12, last)
        store.upsert_thread_activity(guild, 60_000 + guild, person, last - 90, False)
        store.upsert_thread_activity(guild, 60_000 + guild, person, last, True)
        store.increment_daily_activity(guild, s.day_bucket(last))


def cohort(small: bool) -> tuple[tuple[int, Specimen], ...]:
    """Keep the original numbers, drivers and routing for the interruption cohort."""
    return tuple((i, case) for i, case in enumerate(recipes(), 1) if not small or i in (2, 9, 16))


def _build(store: storage.Storage, small: bool) -> None:
    import storage

    for i, recipe in cohort(small):
        with store._connection:
            p, years = grow(recipe, partial(store._add_year_tick, i))
        if store.load_all_yearly_rings().get(i, {}) != years:
            raise ValueError("Nord calendar fold mismatch")
        store.save(
            storage.GuildState(
                i,
                p,
                recipe.moisture,
                UPDATED,
                1000 + i,
                2000 + i if i % 2 else None,
                recipe.dead_ticks,
                UPDATED - 10 if i == 10 else None,
            )
        )
        if i > 8:
            _community(cast(_Writes, store), i)
    store.mark_guild_command_cleanup_done()


def fingerprint(value: object) -> str:
    """A stable local check of the fixture, independent of SQLite page placement."""
    raw = json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def tables(db: sqlite3.Connection) -> Report:
    """Record count and logical content without exporting ledger or routing identifiers."""
    result = {}
    for table in TABLES:
        rows = [tuple(row) for row in db.execute(f"SELECT * FROM {table} ORDER BY rowid")]
        result[table] = dict(rows=len(rows), sha256=fingerprint(rows))
    return result


def _describe(store: storage.Storage, at: float, small: bool) -> Report:
    import moisture
    import render
    import structure as s

    states = store.load_all()
    years = store.load_all_yearly_rings()
    voice = store.load_all_voice_presence()
    rows = []
    for (number, case), (i, state) in zip(cohort(small), sorted(states.items()), strict=True):
        if number != i:
            raise ValueError("Unexpected Nord cohort")
        plant = state.structure
        raw = store._connection.execute(
            "SELECT structure FROM plant_state WHERE guild_id=?", (i,)
        ).fetchone()[0]
        activity = s.author_breadth(
            [
                moisture.decay(weight, at - last, s.AUTHOR_PRESENCE_HALF_LIFE_SECONDS)
                for weight, last in voice.get(i, {}).values()
            ]
        )
        wet = moisture.decay(state.moisture, at - state.last_update)
        png = render.render(plant, wet, s.genome_from_seed(plant.seed), activity, False).getvalue()
        rows.append(
            dict(
                recipe=asdict(case),
                step=plant.step_count,
                nodes=len(plant.nodes),
                guest=len(plant.epiphyte.structure.nodes) if plant.epiphyte else 0,
                tips=len(plant.active_tips),
                dead=s.is_dead(plant),
                lost=s.dead_node_count(plant),
                blooming=s.is_blooming(plant, state.moisture),
                seeded=s.has_seeded(plant),
                posted=bool(state.message_id),
                unreachable=state.channel_unreachable_since,
                years=[asdict(x) for _, x in sorted(years.get(i, {}).items())],
                raw=hashlib.sha256(raw.encode()).hexdigest(),
                moisture=wet,
                voice=activity,
                png=hashlib.sha256(png).hexdigest(),
            )
        )
    db = store._connection
    schema = dict(db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' ORDER BY name"))
    if set(schema) != set(TABLES) or db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise ValueError("Unexpected or invalid Nord schema")
    return dict(
        commit=COMMIT, schema=schema, logical=tables(db), plants=rows, captured_at=at, updated=UPDATED
    )


def _child(tree: Path, mode: str, at: float) -> None:
    offline.isolate()
    here = Path.cwd()
    if (
        not here.name.startswith("lucent-")
        or here != Path.home()
        or str(here) != os.getenv("TMPDIR")
        or mode not in ("build", "restore", "sample")
    ):
        raise ValueError("Expected disposable storage")
    sys.path.insert(0, str(pin(tree)))
    offline.check_imports(tree, ("storage", "structure", "render", "moisture"))
    import storage

    path = here / NAME
    if mode != "restore":
        if any(here.iterdir()):
            raise ValueError("Expected an empty Nord work directory")
        path.touch(mode=0o600, exist_ok=False)
    elif not path.is_file() or path.is_symlink() or set(here.iterdir()) != {path}:
        raise ValueError("Restore only the isolated, verified snapshot")
    with closing(storage.Storage(str(path))) as store:
        if mode != "restore":
            _build(store, mode == "sample")
        result = _describe(store, at, mode == "sample")
        wal = Path(f"{path}-wal")
        result["wal"] = dict(
            mode=store._connection.execute("PRAGMA journal_mode").fetchone()[0],
            before=wal.stat().st_size if wal.exists() else 0,
            checkpoint=asdict(store.checkpoint(2)),
        )
        if result["wal"]["checkpoint"]["busy"]:
            raise ValueError("Busy Nord checkpoint")
    result["bytes"] = path.stat().st_size
    result["wal"]["closed"] = wal.stat().st_size if wal.exists() else 0
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))


def launch(root: Path, tree: Path, mode: str = "build", at: float = CAPTURE) -> Report:
    """Run only the pinned local writer or its pre-activity restore readback."""
    if mode not in ("build", "restore", "sample"):
        raise ValueError("Unknown Nord work item")
    cmd = [sys.executable, "-I", "-B", __file__, str(pin(tree)), mode, str(at)]
    result: Report = json.loads(
        subprocess.check_output(cmd, cwd=root, env=offline.environment(root), timeout=600)
    )
    return result


if __name__ == "__main__":
    _child(Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]))
