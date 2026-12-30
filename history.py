"""SQLite history records. The live row is always the authority.

Storage owns the transaction. Only portraits need Pillow, so the read-only
preflight and ordinary state loader can still run with the standard library.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import sqlite3
from dataclasses import dataclass

import moisture
import observation
import structure


class HistoryError(RuntimeError):
    """History is missing, inconsistent, or based on a stale snapshot."""


def create_schema(db: sqlite3.Connection) -> None:
    """Add the two v1 tables without rewriting any stored bodies."""
    db.execute("""
        CREATE TABLE IF NOT EXISTS life_event (
            guild_id INTEGER NOT NULL,
            generation INTEGER NOT NULL,
            step INTEGER NOT NULL,
            kind TEXT NOT NULL,
            seed INTEGER NOT NULL,
            observed_at REAL NOT NULL,
            lost INTEGER,
            version INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY (guild_id, generation, step, kind),
            CHECK ((kind = 'tissue_loss' AND lost IS NOT NULL AND lost > 0)
                   OR (kind <> 'tissue_loss' AND lost IS NULL))
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS plant_portrait (
            guild_id INTEGER NOT NULL,
            generation INTEGER NOT NULL,
            kind TEXT NOT NULL CHECK (kind IN ('baseline', 'final')),
            version INTEGER NOT NULL DEFAULT 1,
            structure TEXT NOT NULL,
            parameters TEXT NOT NULL,
            png BLOB NOT NULL CHECK (length(png) > 0),
            digest TEXT NOT NULL,
            PRIMARY KEY (guild_id, generation, kind)
        )
    """)


def record(
    db: sqlite3.Connection,
    guild: int,
    plant: structure.Structure,
    at: float,
    kind: str,
    lost: int | None = None,
) -> None:
    """Record a committed observation, never an inferred past date."""
    if not math.isfinite(at):
        raise HistoryError("Invalid observation time")
    inserted = db.execute(
        "INSERT INTO life_event (guild_id, generation, step, kind, seed, observed_at, lost) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (guild, plant.generation, plant.step_count, kind, plant.seed, at, lost),
    )
    if inserted.rowcount != 1:
        raise HistoryError("Missing life event")


def transitions(before: structure.Structure, after: structure.Structure, lost: int) -> list[str]:
    """Read edges of one main-organism tick. Bloom is the stored latch, not today's weather."""
    kinds = []
    if structure.is_germ(before) and len(after.nodes) > 1:
        kinds.append("first_growth")
    if after.stats.in_bloom and not before.stats.in_bloom:
        kinds.append("flowering")
    if structure.has_seeded(after) and not structure.has_seeded(before):
        kinds.append("seed_formation")
    if after.epiphyte is not None and before.epiphyte is None:
        kinds.append("settlement")
    if lost:
        kinds.append("tissue_loss")
        if structure.is_dead(after) and not structure.is_dead(before):
            kinds.append("death")
    return kinds


@dataclass(frozen=True)
class Source:
    """Lossless body and the only surrounding data used by a historical portrait."""

    guild: int
    raw: str
    sample: float
    updated: float
    dead_ticks: int
    years: tuple[tuple[int, int, float, int], ...]
    voice: float


def source(db: sqlite3.Connection, guild: int, at: float) -> Source:
    """Read raw JSON, all calendar years and a single non-identifying root input."""
    row = db.execute(
        "SELECT structure, moisture, last_update, dead_ticks FROM plant_state WHERE guild_id=?",
        (guild,),
    ).fetchone()
    if row is None:
        raise HistoryError("Missing predecessor")
    raw, sample, updated, dead_ticks = row
    if not (
        math.isfinite(at)
        and math.isfinite(updated)
        and 0 <= sample <= 1
        and type(dead_ticks) is int
        and dead_ticks >= 0
    ):
        raise HistoryError("Invalid sample")
    years = tuple(
        (year, ticks, total, lost)
        for year, ticks, total, lost in db.execute(
            "SELECT year, ticks, moisture_sum, wood_lost FROM yearly_ring WHERE guild_id=? ORDER BY year",
            (guild,),
        )
    )
    for year, ticks, total, lost in years:
        if not (
            type(year) is int
            and type(ticks) is int
            and ticks > 0
            and 0 <= total <= ticks
            and type(lost) is int
            and lost >= 0
        ):
            raise HistoryError("Invalid annual record")
    weights = db.execute("SELECT weight, last_seen FROM voice_presence WHERE guild_id=?", (guild,))
    decayed = []
    for weight, seen in weights:
        if not (0 <= weight <= 1 and math.isfinite(seen)):
            raise HistoryError("Invalid root input")
        decayed.append(moisture.decay(weight, at - seen, structure.AUTHOR_PRESENCE_HALF_LIFE_SECONDS))
    voice = structure.author_breadth(decayed)
    return Source(guild, raw, sample, updated, dead_ticks, years, voice)


def _digest(guild: int, generation: int, kind: str, raw: str, params: str, png: bytes) -> str:
    checksum = hashlib.sha256(f"v1/{guild}/{generation}/{kind}/".encode())
    checksum.update(raw.encode())
    checksum.update(b"\0")
    checksum.update(params.encode())
    checksum.update(png)
    return checksum.hexdigest()


@dataclass(frozen=True)
class Portrait:
    """Prepared outside the writer lock. No pending image jobs survive a commit."""

    guild: int
    generation: int
    kind: str
    raw: str
    parameters: str
    png: bytes
    digest: str

    def insert(self, db: sqlite3.Connection) -> None:
        """Insert once. Any conflict must roll back the enclosing transition."""
        db.execute(
            "INSERT INTO plant_portrait (guild_id,generation,kind,structure,parameters,png,digest) "
            "VALUES (?,?,?,?,?,?,?)",
            (self.guild, self.generation, self.kind, self.raw, self.parameters, self.png, self.digest),
        )


def _check_inputs(plant: structure.Structure) -> None:
    # Validate what an archival portrait will use, without changing the general
    # legacy loader or calling an unrenderable but readable life "captured".
    if (
        type(plant.seed) is not int
        or not 0 <= plant.seed < 2**63
        or type(plant.step_count) is not int
        or plant.step_count < 0
        or type(plant.generation) is not int
        or plant.generation < 1
        or not 0 <= plant.stats.bloom_intensity <= 1
    ):
        raise HistoryError("Invalid portrait identity or life statistics")
    for node in plant.nodes:
        if not all(math.isfinite(x) for x in (node.x, node.y, node.angle, node.axis_angle)):
            raise HistoryError("Non-finite portrait geometry")
    if plant.epiphyte:
        _check_inputs(plant.epiphyte.structure)


def prepare(
    snapshot: Source, plant: structure.Structure, at: float, kind: str, observed_moisture: float | None = None
) -> Portrait:
    """Generate an offline still-air Nord portrait, preserving the original sample separately."""
    import PIL
    from PIL import Image

    import render

    _check_inputs(plant)
    effective = (
        moisture.decay(snapshot.sample, at - snapshot.updated)
        if observed_moisture is None
        else observed_moisture
    )
    genome = structure.genome_from_seed(plant.seed)
    png = render.render_legacy(plant, effective, genome, snapshot.voice, False).getvalue()
    with Image.open(io.BytesIO(png)) as image:
        if image.format != "PNG" or image.size != (render.WIDTH, render.HEIGHT):
            raise HistoryError("Invalid portrait")
        image.load()
    params = json.dumps(
        {
            "origin": "offline_capture" if kind == "baseline" else "succession_capture",
            "renderer": "nord/85070cc",
            "pillow": PIL.__version__,
            "genome": "structure.genome_from_seed/85070cc",
            "size": [render.WIDTH, render.HEIGHT],
            "step": plant.step_count,
            "seed": plant.seed,
            "captured_at": at,
            "sample": snapshot.sample,
            "last_update": snapshot.updated,
            "moisture": effective,
            "dead_ticks": snapshot.dead_ticks,
            "years": snapshot.years,
            "voice_activity": snapshot.voice,
            "wind": False,
            "observed_wind": None,
            "death_time": None,
            **({"clock": "observed/v1"} if observed_moisture is not None else {}),
        },
        sort_keys=True,
        allow_nan=False,
    )
    key = snapshot.guild, plant.generation, kind
    return Portrait(*key, snapshot.raw, params, png, _digest(*key, snapshot.raw, params, png))


@dataclass(frozen=True, slots=True)
class _Life:
    """All an event can read once its generation's continuity has been checked."""

    seed: int
    step_count: int
    dead: bool


def check_origin(db: sqlite3.Connection, guild: int, plant: structure.Structure) -> bool:
    """Check capture/event pairs back to this guild's first recorded life.

    Return False only for a completely uncommissioned row. Never repair a
    damaged archive by quietly calling the current body its new baseline.
    """
    generation, seed = plant.generation, plant.seed
    origins = db.execute(
        "SELECT generation, step, kind, seed, observed_at, version FROM life_event "
        "WHERE guild_id=? AND kind IN ('baseline','germination','succession') ORDER BY generation,step,kind",
        (guild,),
    ).fetchall()
    portraits = db.execute(
        "SELECT generation, kind, version, structure, parameters, png, digest "
        "FROM plant_portrait WHERE guild_id=? ORDER BY generation,kind",
        (guild,),
    )
    # A baseline precedes the final portrait of the same generation. Check
    # that full pair, then carry only the successor seedling across the
    # boundary. Opening a long history must not keep every skeleton alive.
    bodies = {generation: _Life(seed, plant.step_count, structure.is_dead(plant))}
    baseline: structure.Structure | None = None
    successor: structure.Structure | None = None
    archived: dict[tuple[int, str], tuple[int, int, float]] = {}
    for gen, kind, version, raw, params, png, digest in portraits:
        if version != 1 or digest != _digest(guild, gen, kind, raw, params, png):
            raise HistoryError("Damaged historical portrait")
        data = json.loads(params)
        saved = structure.deserialize(json.loads(raw))
        structure.validate(saved)
        if (
            (saved.generation, saved.seed, saved.step_count) != (gen, data["seed"], data["step"])
            or data["renderer"] != "nord/85070cc"
            or not data["pillow"]
            or not png.startswith(b"\x89PNG\r\n\x1a\n")
        ):
            raise HistoryError("Portrait identity mismatch")
        if kind == "final":
            if gen in bodies or not structure.is_dead(saved):
                raise HistoryError("Invalid predecessor")
            if baseline is not None:
                structure.validate_continuation(baseline, saved)
                baseline = None
            if successor is not None:
                structure.validate_continuation(successor, saved)
            successor = structure.germinate_successor(saved)
            bodies[gen] = _Life(saved.seed, saved.step_count, True)
        elif kind != "baseline" or baseline is not None or successor is not None:
            raise HistoryError("Invalid or repeated baseline")
        else:
            baseline = saved
        archived[gen, kind] = data["seed"], data["step"], data["captured_at"]
        del saved, raw, png, params, data
    if not origins and not archived:
        if db.execute("SELECT 1 FROM life_event WHERE guild_id=? LIMIT 1", (guild,)).fetchone():
            raise HistoryError("Biological events without an origin")
        return False
    if baseline is not None:
        structure.validate_continuation(baseline, plant)
    if successor is not None:
        structure.validate_continuation(successor, plant)
    for gen, step, kind, event_seed, observed, lost, version in db.execute(
        "SELECT generation,step,kind,seed,observed_at,lost,version FROM life_event WHERE guild_id=?",
        (guild,),
    ):
        observation.timestamp(observed)
        if (
            version != 1
            or gen not in bodies
            or event_seed != bodies[gen].seed
            or type(step) is not int
            or not 0 <= step <= bodies[gen].step_count
            or kind
            not in {
                "baseline",
                "germination",
                "succession",
                "flowering",
                "seed_formation",
                "settlement",
                "first_growth",
                "tissue_loss",
                "death",
            }
            or (kind == "tissue_loss" and (type(lost) is not int or lost < 1))
            or (kind == "death" and not bodies[gen].dead)
        ):
            raise HistoryError("Invalid life event")
    expected = origins[0][0] if origins else 0
    current: int | None = None
    predecessor: int | None = None
    origin_step = 0
    if not origins or (origins[0][2] == "germination" and expected != 1):
        raise HistoryError("Missing origin of lineage")
    for gen, step, event, event_seed, at, version in origins:
        if version != 1 or gen != expected:
            raise HistoryError("Inconsistent history sequence")
        if event == "succession":
            if current != event_seed or archived.pop((gen, "final"), None) != (event_seed, step, at):
                raise HistoryError("Missing predecessor")
            if gen + 1 not in bodies:
                raise HistoryError("Missing descendant")
            predecessor = current
            current = None
            expected += 1
        else:
            if current is not None or (event == "germination" and step != 0):
                raise HistoryError("Invalid life origin")
            if event == "baseline" and archived.pop((gen, event), None) != (event_seed, step, at):
                raise HistoryError("Missing historical baseline")
            if predecessor is not None and (
                event != "germination" or structure.mutate(predecessor) != event_seed
            ):
                raise HistoryError("Unexpected successor")
            origin_step = step
            current = event_seed
    if origin_step > plant.step_count or (predecessor is not None and plant.parent_seed != predecessor):
        raise HistoryError("Inconsistent live body")
    if archived or current != seed or expected != generation:
        raise HistoryError("Current generation has no matching history")
    return True
