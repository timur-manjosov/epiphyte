"""Build the persisted-format fixtures the persistence tests load.

Run from the repository root (``python tests/fixtures/build_fixtures.py``). Every
fixture is a plain-text SQL dump, so a diff shows exactly what a format change
would touch. Every guild, user, channel, message and thread id in them is
synthetic.

The fixtures were generated once, at commit ``01ac108`` — the code running in
production when this suite was written — and are checked in as they came out.
They are characterisation data: regenerating them with later code is only
correct if that code is meant to write the same format, which is exactly what
``tests/test_persistence.py``'s schema snapshot asserts. Do not regenerate them
to make a failing test pass.

* ``legacy_phase7.sql`` — the ``plant_state`` table as Phases 6-7 created it
  (no ``generation``, ``dead_ticks`` or ``channel_unreachable_since``) holding
  bodies serialised before limbs carried an ``axis_angle`` and before lineage,
  stats and epiphytes existed. Hand-written schema, copied from ``a6d80fc``.
* ``current_01ac108.sql`` — every table of the current schema, populated
  through the real :class:`storage.Storage` write methods: a growing plant, a
  plant mid-bloom carrying an epiphyte, a dead plant in its dead phase and a
  plant whose channel is unreachable, plus presence, activity, thread, voice
  and year rows.
* ``corrupt_guilds.sql`` — the current schema with one healthy guild next to
  guilds whose stored body cannot be loaded, each for a different reason.
* ``schema_snapshot.json`` — the column list of every table and the key set of
  the serialised body, as the current code writes them.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import storage  # noqa: E402
import structure  # noqa: E402

HERE = Path(__file__).resolve().parent

#: Fixed "now" every fixture is stamped relative to (2026-07-01T00:00:00Z).
NOW = 1_782_864_000.0


def _dump(connection: sqlite3.Connection, path: Path) -> None:
    """Write a deterministic SQL dump of ``connection`` to ``path``."""
    lines = [line for line in connection.iterdump() if not line.startswith("PRAGMA")]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _legacy_body(seed: int, with_dead: bool) -> str:
    """A Phase-6/7 body: seed, step_count and nodes without ``axis_angle``."""
    nodes = [
        {
            "id": 0,
            "parent_id": None,
            "x": 0.0,
            "y": 0.0,
            "angle": 90.0,
            "birth_step": 0,
            "order": 0,
            "state": "woody",
        },
        {
            "id": 1,
            "parent_id": 0,
            "x": 0.5,
            "y": 10.0,
            "angle": 88.0,
            "birth_step": 1,
            "order": 0,
            "state": "woody",
        },
        {
            "id": 2,
            "parent_id": 1,
            "x": 6.0,
            "y": 17.0,
            "angle": 50.0,
            "birth_step": 2,
            "order": 1,
            "state": "dead" if with_dead else "tip",
        },
        {
            "id": 3,
            "parent_id": 1,
            "x": 0.8,
            "y": 20.0,
            "angle": 91.0,
            "birth_step": 2,
            "order": 0,
            "state": "tip",
        },
    ]
    return json.dumps({"seed": seed, "step_count": 3, "nodes": nodes})


def build_legacy(path: Path) -> None:
    """Write ``legacy_phase7.sql``."""
    connection = sqlite3.connect(":memory:")
    connection.execute(
        """
        CREATE TABLE plant_state (
            guild_id      INTEGER PRIMARY KEY,
            seed          INTEGER NOT NULL,
            structure     TEXT    NOT NULL,
            step_count    INTEGER NOT NULL,
            moisture      REAL    NOT NULL,
            last_update   REAL    NOT NULL,
            channel_id    INTEGER,
            message_id    INTEGER
        )
        """
    )
    rows = [
        (1001, 11, _legacy_body(11, with_dead=False), 3, 0.42, NOW - 3600.0, 5001, 6001),
        (1002, 12, _legacy_body(12, with_dead=True), 3, 0.05, NOW - 7200.0, 5002, None),
    ]
    connection.executemany("INSERT INTO plant_state VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    connection.commit()
    _dump(connection, path)


def _blooming_host_with_epiphyte() -> structure.Structure:
    """A small body in bloom carrying an epiphyte, built directly.

    Reaching bloom and an epiphyte through :func:`structure.grow` takes
    thousands of steps and a body of megabytes; the format is what this fixture
    pins, so the milestones are set on a small grown body instead.
    """
    seed = 0x1234_5678_9ABC
    genome = structure.genome_from_seed(seed)
    host = structure.grow(
        structure.germinate(seed, generation=3, parent_seed=77, lineage_blooms=1), genome, 0.8, 40
    )
    limb = next(node for node in host.nodes if node.order >= 1 and node.state is structure.NodeState.WOODY)
    passenger_seed = structure._epiphyte_seed(seed)
    passenger = structure.grow(structure.germinate(passenger_seed), structure.epiphyte_genome(seed), 0.8, 12)
    return replace(
        host,
        stats=structure.LifeStats(
            healthy_steps=40, bloom_steps=9, bloom_count=3, in_bloom=True, bloom_intensity=0.64
        ),
        epiphyte=structure.Epiphyte(host_node_id=limb.id, structure=passenger),
    )


def _dead_body() -> structure.Structure:
    """A grown body in which every node has died."""
    seed = 0x0BAD_5EED
    grown = structure.grow(structure.germinate(seed), structure.genome_from_seed(seed), 0.7, 25)
    dead = tuple(replace(node, state=structure.NodeState.DEAD) for node in grown.nodes)
    return replace(grown, nodes=dead, active_tips=())


def build_current(path: Path) -> None:
    """Write ``current_01ac108.sql`` through the real storage write methods."""
    db = path.with_suffix(".tmp.db")
    db.unlink(missing_ok=True)
    store = storage.Storage(str(db))
    seed = 0x00C0_FFEE
    growing = structure.grow(
        structure.germinate(seed), structure.genome_from_seed(seed), 0.75, 60, 0.8, 0.6, 0.3, 0.7
    )
    states = [
        storage.GuildState(1001, growing, 0.61, NOW - 600.0, 5001, 6001),
        storage.GuildState(1002, _blooming_host_with_epiphyte(), 0.83, NOW - 60.0, 5002, 6002),
        storage.GuildState(1003, _dead_body(), 0.01, NOW - 3600.0, 5003, 6003, dead_ticks=2),
        storage.GuildState(
            1004,
            structure.germinate(0x5EED_0004),
            0.0,
            NOW - 86400.0,
            5004,
            6004,
            channel_unreachable_since=NOW - 43200.0,
        ),
    ]
    for state in states:
        store.save(state)
    with store._connection as db:
        db.execute("INSERT INTO author_presence VALUES(?,?,?,?)", (1001, 9_000_001, 0.35, NOW - 1000.0))
    with store._connection as db:
        db.execute("INSERT INTO author_presence VALUES(?,?,?,?)", (1001, 9_000_002, 0.07, NOW - 90000.0))
    with store._connection as db:
        db.execute("INSERT INTO author_presence VALUES(?,?,?,?)", (1002, 9_000_003, 0.9, NOW - 10.0))
    with store._connection as db:
        db.execute("INSERT INTO reactor_presence VALUES(?,?,?,?)", (1001, 9_000_002, 0.12, NOW - 500.0))
    with store._connection as db:
        db.execute("INSERT INTO voice_presence VALUES(?,?,?,?)", (1002, 9_000_003, 0.2, NOW - 2000.0))
    for day_offset, count in ((0, 3), (1, 1), (5, 7)):
        for _ in range(count):
            store.increment_daily_activity(1001, structure.day_bucket(NOW) - day_offset)
    with store._connection as connection:
        connection.executemany(
            "INSERT INTO thread_activity VALUES(?,?,?,?,?,?)",
            [
                (1001, 7_000_001, 9_000_001, 1, NOW - 4000.0, NOW - 3000.0),
                (1001, 7_000_001, 9_000_002, 1, NOW - 2000.0, NOW - 2000.0),
            ],
        )
    store.record_year_tick(1001, 2025, 0.5, 0)
    store.record_year_tick(1001, 2026, 0.61, 2)
    store.record_year_tick(1002, 2026, 0.83, 0)
    store.mark_guild_command_cleanup_done()
    store.close()
    connection = sqlite3.connect(str(db))
    _dump(connection, path)
    connection.close()
    for suffix in ("", "-wal", "-shm"):
        Path(str(db) + suffix).unlink(missing_ok=True)


def build_corrupt(path: Path) -> None:
    """Write ``corrupt_guilds.sql``: one healthy guild, four unreadable ones."""
    db = path.with_suffix(".tmp.db")
    db.unlink(missing_ok=True)
    store = storage.Storage(str(db))
    store.save(storage.GuildState(2001, structure.germinate(21), 0.5, NOW, 5021, 6021))
    store.close()
    body = structure.serialize(
        structure.grow(structure.germinate(22), structure.genome_from_seed(22), 0.8, 10)
    )
    bad_parent = json.loads(json.dumps(body))
    bad_parent["nodes"][2]["parent_id"] = 2  # a node may not be its own parent
    bad_state = json.loads(json.dumps(body))
    bad_state["nodes"][1]["state"] = "leafy"
    no_nodes = {key: value for key, value in body.items() if key != "nodes"}
    connection = sqlite3.connect(str(db))
    corrupt = [
        (2002, '{"seed": 22, "step_count": 10, "nodes": [{"id": 0,'),  # truncated JSON
        (2003, json.dumps(bad_parent)),
        (2004, json.dumps(bad_state)),
        (2005, json.dumps(no_nodes)),
    ]
    for guild_id, text in corrupt:
        connection.execute(
            "INSERT INTO plant_state (guild_id, seed, structure, step_count, generation, moisture, "
            "last_update, channel_id, message_id, dead_ticks) VALUES (?, 22, ?, 10, 1, 0.5, ?, ?, NULL, 0)",
            (guild_id, text, NOW, 5000 + guild_id),
        )
    connection.execute("INSERT INTO author_presence VALUES (2003, 9000009, 0.5, ?)", (NOW,))
    connection.commit()
    _dump(connection, path)
    connection.close()
    for suffix in ("", "-wal", "-shm"):
        Path(str(db) + suffix).unlink(missing_ok=True)


def schema_snapshot(connection: sqlite3.Connection) -> dict[str, list[list[object]]]:
    """Return every table's ``PRAGMA table_info`` rows, keyed by table name."""
    tables = [
        row[0]
        for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
    ]
    return {
        table: [list(row) for row in connection.execute(f"PRAGMA table_info({table})")] for table in tables
    }


def build_snapshot(path: Path) -> None:
    """Write ``schema_snapshot.json`` from a freshly created database."""
    store = storage.Storage(":memory:")
    tables = schema_snapshot(store._connection)
    store.close()
    body = structure.serialize(_blooming_host_with_epiphyte())
    snapshot = {
        "tables": tables,
        "body_keys": sorted(body),
        "stats_keys": sorted(body["stats"]),
        "epiphyte_keys": sorted(body["epiphyte"]),
        "node_keys": sorted(body["nodes"][0]),
    }
    path.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    """Regenerate every fixture in this directory."""
    build_legacy(HERE / "legacy_phase7.sql")
    build_current(HERE / "current_01ac108.sql")
    build_corrupt(HERE / "corrupt_guilds.sql")
    build_snapshot(HERE / "schema_snapshot.json")


if __name__ == "__main__":
    main()
