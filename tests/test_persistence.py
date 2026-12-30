"""Characterisation tests for the persisted format and the growth kernel.

These pin what the code did at ``01ac108`` — the version running in production
when they were written — so that any refactor which changes it fails loudly
instead of silently. Three groups:

* **Loading old data.** The checked-in fixtures in ``tests/fixtures`` (see
  ``build_fixtures.py`` there) reproduce every on-disk shape a production
  database can be in: the Phase-7 table without the lifecycle columns and with
  pre-``axis_angle`` bodies, and the full current schema.
* **Round trip.** Loading a fixture and saving it again must reproduce every
  stored body byte for byte, and a fresh database must have exactly the columns
  of ``schema_snapshot.json``. Together these are the rollback guarantee: if
  neither the schema nor the bytes change, the previous version reads whatever
  this one writes.
* **The kernel.** Digests of whole lives grown through drought, scarring, death
  and rebirth, and of the pixels they render to, so that a refactor of
  :mod:`structure` or :mod:`render` cannot move a single node or pixel
  unnoticed.

What the digests are, and are not: they pin the *current* behaviour as it was
recorded at ``01ac108``. They are not a statement that this behaviour is
correct, and they cannot catch a bug that was already there. The body digests
depend only on this code and on :class:`random.Random` seeded with strings,
which is stable across Python versions. The pixel digests are computed over
decoded pixels, so PNG compression settings do not matter, but they still
depend on Pillow's drawing and resampling: they **will fail on a Pillow
upgrade** (and on any change to the zlib or resampling code it bundles) even
when nothing in Epiphyte changed. After such an upgrade, look at the rendered
images, and only if they are right, re-record ``_RENDER_DIGESTS`` in the same
commit as the upgrade.
"""

from __future__ import annotations

import hashlib
import io
import json
import sqlite3
import sys
from pathlib import Path

import pytest
from PIL import Image

import render
import storage
import structure

FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(FIXTURES))

import build_fixtures  # noqa: E402


def _restore(name: str, tmp_path: Path) -> str:
    """Materialise the SQL fixture ``name`` as a database file; return its path."""
    path = tmp_path / f"{name}.db"
    connection = sqlite3.connect(path)
    connection.executescript((FIXTURES / name).read_text(encoding="utf-8"))
    connection.close()
    return str(path)


def _captured(name: str, tmp_path: Path) -> str:
    """Commission a real old fixture before exercising the Firstlight bot."""
    path = _restore(name, tmp_path)
    store = storage.Storage(path)
    try:
        store.capture_baseline(build_fixtures.NOW)
    finally:
        store.close()
    return path


def _stored_bodies(path: str) -> dict[int, str]:
    """Return the raw stored body text per guild, exactly as it sits on disk."""
    connection = sqlite3.connect(path)
    try:
        return dict(connection.execute("SELECT guild_id, structure FROM plant_state"))
    finally:
        connection.close()


# --- loading old data -----------------------------------------------------------


def test_phase7_database_gains_the_lifecycle_columns_with_their_defaults(tmp_path) -> None:
    """A Phase-7 file opens, is migrated in place, and loads every guild."""
    path = _restore("legacy_phase7.sql", tmp_path)
    store = storage.Storage(path)
    try:
        states = store.load_all()
    finally:
        store.close()

    assert set(states) == {1001, 1002}
    first = states[1001]
    assert first.moisture == pytest.approx(0.42)
    assert first.last_update == pytest.approx(build_fixtures.NOW - 3600.0)
    assert (first.channel_id, first.message_id) == (5001, 6001)
    assert first.dead_ticks == 0
    assert first.channel_unreachable_since is None
    assert states[1002].message_id is None


def test_phase7_bodies_load_as_plants_that_have_not_reached_later_phases(tmp_path) -> None:
    """Missing lineage, stats, epiphyte and axis bearings take their fresh values."""
    path = _restore("legacy_phase7.sql", tmp_path)
    store = storage.Storage(path)
    try:
        plant = store.load_all()[1002].structure
    finally:
        store.close()

    assert plant.seed == 12
    assert plant.step_count == 3
    assert plant.generation == 1
    assert plant.parent_seed is None
    assert plant.lineage_blooms == 0
    assert plant.stats == structure.LifeStats()
    assert plant.epiphyte is None
    assert all(node.axis_angle == node.angle for node in plant.nodes)
    assert [node.state for node in plant.nodes] == [
        structure.NodeState.WOODY,
        structure.NodeState.WOODY,
        structure.NodeState.DEAD,
        structure.NodeState.TIP,
    ]
    assert plant.active_tips == (3,)


def test_migrated_phase7_table_has_every_current_column(tmp_path) -> None:
    """After migration the old table carries the same columns a fresh one does."""
    path = _restore("legacy_phase7.sql", tmp_path)
    storage.Storage(path).close()
    snapshot = json.loads((FIXTURES / "schema_snapshot.json").read_text(encoding="utf-8"))
    connection = sqlite3.connect(path)
    try:
        migrated = {row[1] for row in connection.execute("PRAGMA table_info(plant_state)")}
    finally:
        connection.close()
    assert migrated == {column[1] for column in snapshot["tables"]["plant_state"]}


def test_current_database_loads_every_table(tmp_path) -> None:
    """Every loader returns exactly what the fixture holds."""
    path = _restore("current_01ac108.sql", tmp_path)
    store = storage.Storage(path)
    try:
        states = store.load_all()
        authors = store.load_all_author_presence()
        reactors = store.load_all_reactor_presence()
        voices = store.load_all_voice_presence()
        days = store.load_all_daily_activity()
        threads = store.load_all_thread_activity()
        years = store.load_all_yearly_rings()
        cleanup_done = store.guild_command_cleanup_done()
    finally:
        store.close()

    assert set(states) == {1001, 1002, 1003, 1004}
    assert states[1002].structure.stats.in_bloom
    assert states[1002].structure.epiphyte is not None
    assert states[1002].structure.generation == 3
    assert structure.is_dead(states[1003].structure)
    assert states[1003].dead_ticks == 2
    assert states[1004].channel_unreachable_since == pytest.approx(build_fixtures.NOW - 43200.0)

    assert set(authors[1001]) == {9_000_001, 9_000_002}
    assert reactors == {1001: {9_000_002: (0.12, build_fixtures.NOW - 500.0)}}
    assert voices == {1002: {9_000_003: (0.2, build_fixtures.NOW - 2000.0)}}
    today = structure.day_bucket(build_fixtures.NOW)
    assert days == {1001: {today: 3, today - 1: 1, today - 5: 7}}
    assert threads[1001][7_000_001] == {
        9_000_001: (1, build_fixtures.NOW - 4000.0, build_fixtures.NOW - 3000.0),
        9_000_002: (1, build_fixtures.NOW - 2000.0, build_fixtures.NOW - 2000.0),
    }
    assert years[1001][2026] == structure.YearRecord(2026, 1, 0.61, 2)
    assert cleanup_done


# --- round trip ------------------------------------------------------------------


@pytest.mark.parametrize("fixture", ["current_01ac108.sql", "legacy_phase7.sql"])
def test_load_then_save_preserves_every_guild(fixture: str, tmp_path) -> None:
    """Load, save into a fresh file, load again: the same plants come back."""
    source = storage.Storage(_restore(fixture, tmp_path))
    try:
        loaded = source.load_all()
    finally:
        source.close()

    target_path = str(tmp_path / "roundtrip.db")
    target = storage.Storage(target_path)
    try:
        for state in loaded.values():
            target.save(state)
        reloaded = target.load_all()
    finally:
        target.close()

    assert reloaded == loaded


def test_current_bodies_are_rewritten_byte_for_byte(tmp_path) -> None:
    """A body saved by the current code is exactly the body that was loaded.

    Check the serializer itself too. A metadata save can reuse the original
    JSON, and a pre-history reader understands only the live body.
    """
    path = _restore("current_01ac108.sql", tmp_path)
    before = _stored_bodies(path)
    store = storage.Storage(path)
    try:
        for state in store.load_all().values():
            assert json.dumps(structure.serialize(state.structure)) == before[state.guild_id]
            store.save(state)
    finally:
        store.close()
    assert _stored_bodies(path) == before


def test_fresh_schema_matches_the_snapshot() -> None:
    """No table, column, type, default or key may change without a deliberate migration."""
    snapshot = json.loads((FIXTURES / "schema_snapshot.json").read_text(encoding="utf-8"))
    store = storage.Storage(":memory:")
    try:
        tables = build_fixtures.schema_snapshot(store._connection)
    finally:
        store.close()
    assert json.loads(json.dumps(tables)) == snapshot["tables"]


def test_serialised_body_keys_match_the_snapshot() -> None:
    """The stored body's shape — top level, stats, epiphyte, node — is frozen."""
    snapshot = json.loads((FIXTURES / "schema_snapshot.json").read_text(encoding="utf-8"))
    body = structure.serialize(build_fixtures._blooming_host_with_epiphyte())
    assert sorted(body) == snapshot["body_keys"]
    assert sorted(body["stats"]) == snapshot["stats_keys"]
    assert sorted(body["epiphyte"]) == snapshot["epiphyte_keys"]
    assert sorted(body["nodes"][0]) == snapshot["node_keys"]


# --- the kernel ---------------------------------------------------------------------

#: A life in weekly-ish chapters: (moisture, steps, breadth, rhythm, warmth, depth).
_LIFE = (
    (0.75, 200, 0.8, 0.6, 0.3, 0.7),
    (0.30, 120, 0.4, 0.5, 0.0, 0.5),
    (0.03, 60, 0.5, 0.5, 0.0, 0.5),  # drought: dieback leaves scars
    (0.65, 150, 0.9, 0.9, 0.9, 0.9),
)


def _live(seed: int) -> structure.Structure:
    """Grow one deterministic life through every chapter of :data:`_LIFE`."""
    plant = structure.germinate(seed)
    genome = structure.genome_from_seed(seed)
    for moisture_value, steps, breadth, rhythm, warmth, depth in _LIFE:
        plant = structure.grow(plant, genome, moisture_value, steps, breadth, rhythm, warmth, depth)
    return plant


def _digest(plant: structure.Structure) -> str:
    """SHA-256 of the body exactly as storage would write it."""
    return hashlib.sha256(json.dumps(structure.serialize(plant)).encode()).hexdigest()


def _pixel_digest(png: io.BytesIO) -> str:
    """SHA-256 of decoded pixels, independent of PNG encoder settings."""
    return hashlib.sha256(Image.open(png).convert("RGB").tobytes()).hexdigest()


#: Recorded at 01ac108. A change here is a change to what every plant becomes.
_KERNEL_DIGESTS = {
    7: "3843a6e26ac7512d64893642f160e01655f17e26eea6e616e6282e130c8aa860",
    0x5A5A_1234: "49c17d79dfe9e8562b0cdd883ea19a0e59e36ee644ac37087eec860a5881fc18",
    (1 << 62) + 99: "9f622872a12931b9afd1376f7c5add6d8d4144e75d1892a2d0adad4047124560",
}


@pytest.mark.parametrize("seed", sorted(_KERNEL_DIGESTS))
def test_a_whole_life_grows_into_exactly_the_recorded_body(seed: int) -> None:
    """Growth, scarring and recovery are pinned node for node."""
    assert _digest(_live(seed)) == _KERNEL_DIGESTS[seed]


def test_death_and_rebirth_are_pinned() -> None:
    """A drought that never lifts kills the plant; its successor is a pinned relative."""
    seed = 0x5A5A_1234
    plant = structure.grow(_live(seed), structure.genome_from_seed(seed), 0.0, 400)
    assert structure.is_dead(plant)
    successor = structure.germinate_successor(plant)
    assert (successor.seed, successor.generation, successor.parent_seed) == (
        _SUCCESSOR_SEED,
        2,
        seed,
    )
    assert _digest(plant) == _DEAD_DIGEST


_SUCCESSOR_SEED = 30_506_881_588
_DEAD_DIGEST = "a9998498af0272ee4569700d8fe8f166bc08581be452828090f56b5653ec475b"


# --- image-level characterisation (imports render; see CLAUDE.md, Code-Konventionen) ---

#: Pixel digests of :func:`_live` rendered under different conditions, at 01ac108.
_RENDER_DIGESTS = {
    "moist": "4364d8bf4f429e7a6889584f8b748561ccbb7f5be94322d5555b5a369150c7f9",
    "dry_roots_wind": "ed69823ad9f655c68ed48ada053842a6d1bbe1de2f2535dd4b778214cb74b072",
    "rings": "1ebe49d19a95edcd87d20702f03240dbf63ccf55aa3aa91331dd2eb902b71e4d",
}


def test_rendered_pixels_are_pinned() -> None:
    """Nord archive and annual ring pixels are pinned at the original revision."""
    seed = 0x5A5A_1234
    plant = _live(seed)
    genome = structure.genome_from_seed(seed)
    rings = (structure.Ring(2025, 0.7, False), structure.Ring(2026, 0.2, True))
    rendered = {
        "moist": render.render_legacy(plant, 0.8, genome),
        "dry_roots_wind": render.render_legacy(plant, 0.1, genome, 1.0, True),
        "rings": render.render_rings_legacy(rings, seed),
    }
    assert {name: _pixel_digest(png) for name, png in rendered.items()} == _RENDER_DIGESTS


# --- unreadable bodies -------------------------------------------------------------------


def test_one_unreadable_body_no_longer_aborts_loading_for_every_guild(tmp_path) -> None:
    """At 01ac108 a single corrupt row made ``load_all`` raise for everyone.

    Since the per-guild quarantine (see ``tests/test_quarantine.py``) the
    tolerant loader returns every readable guild and names the others, while
    the strict ``load_all`` still refuses to pretend an unreadable guild has no
    plant.
    """
    store = storage.Storage(_restore("corrupt_guilds.sql", tmp_path))
    try:
        states, unreadable = store.load_all_states()
        with pytest.raises(storage.UnreadableBodyError):
            store.load_all()
    finally:
        store.close()
    assert set(states) == {2001}
    assert set(unreadable) == {2002, 2003, 2004, 2005}


def commission(path: str) -> str:
    """Upgrade an already captured, disposable fixture."""
    import identity

    store = storage.Storage(path)
    try:
        store.commission(identity.read_key())
    finally:
        store.close()
    return path


def _commissioned(name: str, tmp_path: Path) -> str:
    return commission(_captured(name, tmp_path))


def prime(client, guild, now):
    """Stage an observed hour just before its last second, using real checkpoint writes."""
    from dataclasses import replace

    import bot
    import observation

    state = client.state(guild)
    clock = state.clock
    target = (clock.ticks + 1) * 3600 - 1
    store = client._guild_storage(guild)
    while clock.elapsed < target:
        seconds = min(180, target - clock.elapsed)
        clock = clock.progress(now - 1 - (target - clock.elapsed - seconds), seconds)
        store.checkpoint_time(guild, clock)
    client._states[guild] = replace(state, clock=clock)
    client._boundaries[guild] = observation.Boundary(now - 1, bot.time.monotonic() - 1)


async def beat(client, guild, now):
    prime(client, guild, now)
    await client.advance_life(guild, now)
