"""Independent, read-only comparisons of the synthetic Nord, Firstlight and Clearwater records."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

import PIL

import backup
import baseline
import clearwater
import flow
import identity
import ledger
import render
import storage
from lab import nord
from lab.control import Report


@contextmanager
def read(path: Path) -> Iterator[sqlite3.Connection]:
    """Take a single read-only view, including committed WAL pages."""
    with closing(sqlite3.connect(backup.read_only_uri(path), uri=True)) as db:
        db.execute("BEGIN")
        yield db


def file_digest(path: Path) -> str:
    """Identify a stopped, self-contained file. Never use on a secret."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def original(path: Path, source: Report) -> str:
    """A valid SQLite file alone does not establish a Nord rollback point."""
    backup.verify(path)
    with read(path) as db:
        schema = dict(db.execute("SELECT name,sql FROM sqlite_master WHERE type='table'"))
        if schema != source["schema"] or nord.tables(db) != source["logical"]:
            raise ValueError("Unexpected original schema or content")
        if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
            raise ValueError("Rollback copy must be self-contained")
    return file_digest(path)


def identities(before: sqlite3.Connection, after: sqlite3.Connection, key: bytes) -> dict[str, int]:
    """Check all four conversions and the unchanged non-identity fields in memory."""
    counts = {}
    for domain, (name, field) in ledger.PEOPLE.items():
        sql = f"SELECT * FROM {name} ORDER BY rowid"
        old = before.execute(sql)
        new = after.execute(sql)
        names = [entry[0] for entry in old.description]
        if names != [entry[0] for entry in new.description]:
            raise ValueError("Unexpected activity columns")
        person, guild = names.index(field), names.index("guild_id")
        counts[domain] = 0
        for row, migrated in zip(old, new, strict=True):
            expected = list(row)
            expected[person] = identity.pseudonym(key, domain, row[guild], row[person])
            if tuple(expected) != migrated:
                raise ValueError("Unexpected contribution after conversion")
            counts[domain] += 1
    return counts


def _origin(
    db: sqlite3.Connection, state: tuple[int, str, float, float, int], witness: Report, at: float
) -> Report:
    guild, raw, sample, updated, dead_ticks = state
    p = storage.decode_structure(raw)
    (event,) = db.execute(
        "SELECT generation,step,kind,seed,observed_at,lost,version FROM life_event WHERE guild_id=?", (guild,)
    )
    if event != (p.generation, p.step_count, "baseline", p.seed, at, None, 1):
        raise ValueError("Unexpected event before resumption")
    (portrait,) = db.execute(
        "SELECT generation,kind,version,structure,parameters,png,digest FROM plant_portrait WHERE guild_id=?",
        (guild,),
    )
    generation, kind, version, copy, params, png, digest = portrait
    body = hashlib.sha256(raw.encode()).hexdigest()
    media = hashlib.sha256(png).hexdigest()
    if (
        (generation, kind, version, copy) != (p.generation, "baseline", 1, raw)
        or body != witness["raw"]
        or media != witness["png"]
    ):
        raise ValueError("Nord text or picture changed")
    # Compare every parameter, including deliberately unknown historical
    # wind and death times. Root activity and PNG come from the old process.
    years = db.execute(
        "SELECT year,ticks,moisture_sum,wood_lost FROM yearly_ring WHERE guild_id=? ORDER BY year", (guild,)
    )
    expected = dict(
        origin="offline_capture",
        renderer="nord/85070cc",
        pillow=PIL.__version__,
        genome="structure.genome_from_seed/85070cc",
        size=[render.WIDTH, render.HEIGHT],
        step=p.step_count,
        seed=p.seed,
        captured_at=at,
        sample=sample,
        last_update=updated,
        moisture=witness["moisture"],
        dead_ticks=dead_ticks,
        years=years.fetchall(),
        voice_activity=witness["voice"],
        wind=False,
        observed_wind=None,
        death_time=None,
    )
    if json.dumps(expected, sort_keys=True, allow_nan=False) != params:
        raise ValueError("Unexpected archive inputs")
    checksum = hashlib.sha256(f"v1/{guild}/{generation}/baseline/".encode())
    checksum.update(raw.encode())
    checksum.update(b"\0")
    checksum.update(params.encode())
    checksum.update(png)
    if checksum.hexdigest() != digest:
        raise ValueError("Wrong archive digest")
    return dict(
        label=witness["recipe"]["label"],
        body=flow._body(p).hex(),
        raw=body,
        png=media,
        bytes=len(png),
        generation=p.generation,
        step=p.step_count,
        parameters=hashlib.sha256(params.encode()).hexdigest(),
        digest=digest,
    )


def migrated(before: Path, after: Path, key: bytes, source: Report) -> Report:
    """Require exact state, identity conversion, clock initialization and historical coverage."""
    count = len(source["plants"])
    if not count or baseline.verify(after) != (count, 0) or clearwater.verify(after, key) != (count, 0):
        raise ValueError("Unexpected coverage or quarantine")
    with read(before) as old, read(after) as db:
        for table in set(nord.TABLES).difference(ledger.BLOBS):
            sql = f"SELECT * FROM {table} ORDER BY rowid"
            if any(a != b for a, b in zip(old.execute(sql), db.execute(sql), strict=True)):
                raise ValueError("A legacy value changed")
        counts = identities(old, db, key)
        ledger.verify(db, key)
        if any(
            db.execute(f"SELECT 1 FROM {t} LIMIT 1").fetchone() for t in ledger.SCHEMA if t != "observation"
        ):
            raise ValueError("Invented activity at commissioning")
        origins = []
        for row, witness in zip(
            db.execute(
                "SELECT guild_id,structure,moisture,last_update,dead_ticks FROM plant_state ORDER BY guild_id"
            ),
            source["plants"],
            strict=True,
        ):
            clock = ledger.clock(db, row[0])
            if (clock.elapsed, clock.sample, clock.ticks, clock.wall) != (0, 0, 0, row[3]):
                raise ValueError("Unexpected credit before observation")
            origins.append(_origin(db, row, witness, source["captured_at"]))
    return dict(origins=origins, identities=counts, clocks=len(origins), guards=len(ledger.guards()))
