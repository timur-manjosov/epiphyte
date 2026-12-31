"""SQLite persistence for Epiphyte (I/O).

One row per guild holds the plant's whole persistent state: its seed, its
serialised body, its age and generation, its moisture with the timestamp that
moisture was sampled at, how many ticks it has lain dead, the channel its
living message is displayed in, and the id of that message. The companion
:mod:`history` handles portrait and event rows inside this module's transactions. SQLite ships
with the Python standard library, so this adds no dependency.

The body is stored as JSON produced by :func:`structure.serialize` (carrying the
lineage — generation and parent seed — inside it). The ``seed``, ``step_count``
and ``generation`` columns mirror values inside that blob for easy inspection;
the mirrors must agree with the body on load. See docs/CLEARWATER.md for
commissioning. Activity identifiers are domain-scoped HMACs. The clock row
supplies the observed elapsed time since the last moisture sample.

A second table, ``author_presence``, holds one row per ``(guild_id, author_id)``
seen recently: a presence weight and the time it was last touched, on the same
lazy-decay pattern as the guild's own moisture. It feeds :func:`structure.
author_breadth` and is wiped for a guild when its plant dies and a successor
germinates, mirroring how :class:`structure.LifeStats` resets on rebirth — a new
generation earns its own crowd from scratch rather than inheriting its
predecessor's voices.

A third table, ``daily_activity``, holds one row per ``(guild_id, day_bucket)``
with the raw message count that calendar day. It feeds :func:`structure.
temporal_rhythm` and, unlike ``author_presence``, is *not* wiped when a
successor germinates: rhythm reads a community's own day-to-day cadence, not an
individual plant's biography, so it is never reset by a death it has nothing to
do with. It is only ever pruned back to the rolling window
:func:`structure.temporal_rhythm` reads (see ``prune_daily_activity``).

A fourth table, ``reactor_presence``, mirrors ``author_presence`` exactly —
weight and last-touched time per ``(guild_id, reactor_id)`` — but for people who
have reacted rather than posted. It feeds the reaction-warmth reading that only
ever surfaces once, sampled at the moment a bloom already earned by Phase 9's
own gate begins (see :func:`structure._bloom_intensity`), and is wiped on the
same rebirth as ``author_presence``: like breadth, a new generation's social
warmth is this life's own to earn, not its predecessor's.

A fifth table, ``thread_activity``, holds one row per ``(guild_id, thread_id,
author_id)`` with that author's message count in that thread and the Unix
timestamps of their first and most recent message there. Unlike
``author_presence``/``reactor_presence`` it carries no decayed weight — a
thread's whole short life is a handful of rows, not a value that needs to fade
continuously over weeks — and the caller (``bot.py``) aggregates a thread's
rows into the counts and span :func:`structure.thread_qualifies` reads. Like
``daily_activity`` and unlike the two presence tables, it is *not* wiped when a
successor germinates: which of a channel's conversations spin off into
sustained threads is a trait of the community's habits, not any one plant's
biography, so a successor's crown may nest as deeply from its very first tick
as its predecessor's did. It is only ever pruned back to threads still within
:data:`structure.THREAD_RECENCY_SECONDS` of now (see ``prune_thread_activity``).

A sixth table, ``voice_presence``, again mirrors ``author_presence`` exactly —
weight and last-touched time per ``(guild_id, user_id)`` — but for people who
have spent genuine shared time in a voice channel rather than posting or
reacting. It feeds the root system ``render.py`` draws (see
:func:`structure.root_spread`). It is wiped on the same rebirth as the other two
presence tables, and deliberately *not* treated like ``daily_activity`` or
``thread_activity``: those two are counters describing events a community
produces, while all three presence tables describe *people currently around a
particular plant*, which is this life's own to earn. Roots make that the most
literal of the three — a successor cannot inherit its predecessor's root system,
and having germinated as a single sprout it has no trunk to flare in any case.

A seventh table, ``yearly_ring``, keeps the current generation's annual record.
Its rows join the archived body at succession. Every table above is
a *recent* reading — the presence tables decay within weeks, ``daily_activity``
is pruned to :data:`structure.RHYTHM_WINDOW_DAYS`, ``thread_activity`` to
:data:`structure.THREAD_RECENCY_SECONDS`, and ``plant_state`` holds a current
moisture with a timestamp to decay it from, not a history of it. A tree ring
needs a whole finished year, so a whole finished year has to be accumulated as
it happens; it cannot be reconstructed afterwards from data nobody kept. One row
per ``(guild_id, year)`` holds the coarsest thing that suffices: how many ticks
of that year were observed, the sum of the vitality those ticks ran at, and how
much wood that year's dieback killed. It is never pruned — fifty years of life
is fifty rows — and it *is* wiped on rebirth, alongside the three presence
tables and unlike the two counter tables: rings are wood this particular trunk
laid down, and no cross-section can contain a year in which this body did not
exist. See :func:`structure.rings`.

A single-row table, ``guild_command_cleanup``, holds nothing about any
plant at all: one flag recording whether the guilds this process was already
connected to on some past startup have had their permanent, guild-specific
slash-command copy stripped. It exists because an earlier deploy gave every
guild it saw a permanent copy of every command via ``copy_global_to`` +
``sync(guild=...)`` (through a since-removed ``on_guild_join`` handler and a
since-removed startup backfill), which never expires on its own and shows
every command twice once the ordinary global sync (see ``bot.EpiphyteClient.
setup_hook``) also reaches that guild. Sweeping every connected guild clean of
that copy is worth doing once, right after the fix ships, and worth never
doing again afterwards — repeating it on every container restart would mean
one Discord API call per connected guild every time the process restarts, for
a one-time migration that stays finished forever once it has run. This
supersedes an earlier table of the same shape (also named ``command_sync``)
that gated the now-removed backfill itself; it is dropped rather than reused
so that guilds it had already marked "done" still get swept by this one. See
``bot.EpiphyteClient.on_ready``.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import backup
import body_json
import history
import ledger
import moisture as hydration
import observation
import structure
from ledger import Person

#: Default on-disk database file (git-ignored). Overridable for tests.
DEFAULT_DB_PATH = "epiphyte.db"


@dataclass
class GuildState:
    """Persistent per-guild plant state.

    ``structure`` is the accumulated body (which itself carries the seed, step
    count and lineage). ``moisture`` is the value sampled at ``last_update`` (a
    Unix time, so it stays comparable across restarts). ``dead_ticks`` counts how
    many ticks the plant has been fully dead, driving the brief dead phase before
    a successor germinates. ``channel_id`` is the display channel, or ``None``
    until one is chosen; ``message_id`` is the living plant message the bot edits
    in place on change, or ``None`` until it has been posted.
    ``channel_unreachable_since`` is the Unix time the living message first
    became undeliverable, or ``None`` while delivery is working. It covers two
    distinct causes as one shared signal: the bound channel no longer resolves
    at all (deleted, or the bot lost access to it), and the channel resolves
    fine but the bot lacks permission to post there. Set and cleared by the
    living-message I/O in ``bot.py``, never by the pure logic; which of the two
    causes currently applies is not stored here but re-derived live for
    ``/plant``'s wording (see ``EpiphyteClient._channel_trouble_message``).
    """

    guild_id: int
    structure: structure.Structure
    moisture: float
    last_update: float
    channel_id: int | None
    message_id: int | None
    dead_ticks: int = 0
    channel_unreachable_since: float | None = None
    clock: observation.Clock | None = None


def validate_route(state: GuildState) -> None:
    ledger.integer(state.guild_id, 1)
    for identifier in (state.channel_id, state.message_id):
        if identifier is not None:
            ledger.integer(identifier, 1)
    if state.channel_unreachable_since is not None:
        observation.timestamp(state.channel_unreachable_since)


def validate_state(state: GuildState) -> None:
    validate_route(state)
    observation.timestamp(state.last_update)
    ledger.weight(state.moisture)
    ledger.integer(state.dead_ticks)
    if state.dead_ticks > 2 or (state.dead_ticks and not structure.is_dead(state.structure)):
        raise ValueError("Invalid dead phase")
    if state.clock and state.clock.wall < state.last_update:
        raise ValueError("Future sample")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Repeated JSON key")
    return result


@dataclass(frozen=True)
class CheckpointResult:
    """The row ``PRAGMA wal_checkpoint`` returns: ``(busy, log, checkpointed)``."""

    #: True if another connection kept the checkpoint from finishing.
    busy: bool
    #: Frames in the WAL when the checkpoint ran (0 once it was truncated).
    log_frames: int
    #: Of those, how many were copied back into the main file.
    checkpointed_frames: int


class UnreadableBodyError(ValueError):
    """A stored body could not be turned back into a valid :class:`structure.Structure`.

    The message names only the kind of failure, never any stored content.
    """


def decode_structure(text: str) -> structure.Structure:
    """Decode one stored ``structure`` column into a validated body.

    Parameters
    ----------
    text
        The column's JSON text, exactly as stored.

    Returns
    -------
    structure.Structure
        The body, checked with :func:`structure.validate`.

    Raises
    ------
    UnreadableBodyError
        If the text is not JSON, lacks a required key, carries a value of the
        wrong type or an unknown node state, or describes a body whose tree
        invariants do not hold.
    """
    try:
        body = structure.deserialize(json.loads(text, object_pairs_hook=_unique))
        structure.validate(body)
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError) as error:
        raise UnreadableBodyError(type(error).__name__) from error
    return body


def check_activation(path: str, key: bytes, *, require_existing: bool = False) -> None:
    """Refuse an old live file, or a missing installation on an automatic restart."""
    if not Path(path).is_file():
        if require_existing:
            raise history.HistoryError("Expected the existing Clearwater database")
        return
    with closing(sqlite3.connect(backup.read_only_uri(path), uri=True)) as db:
        if require_existing or ledger.exists(db):
            ledger.authenticate(db, key)
        elif db.execute("SELECT 1 FROM sqlite_master WHERE type='table' LIMIT 1").fetchone():
            raise history.HistoryError("Offline baseline and Clearwater migration required")


class Storage:
    """Thin wrapper around a SQLite connection holding the guild states."""

    def __init__(
        self, path: str = DEFAULT_DB_PATH, *, readonly: bool = False, existing_key: bytes | None = None
    ) -> None:
        # The bot serializes each connection with its own lock, dispatching
        # writes off the event loop to a worker that may vary between calls.
        self._blocked: set[int] = set()
        self._verified: dict[int, body_json.Record] = {}
        self.key: bytes | None = None
        # A previous read-only check cannot protect a later open on a
        # displaced mount. Open without CREATE and authenticate on this
        # handle before enabling WAL or preparing any schema.
        target = path
        if readonly:
            target = backup.read_only_uri(path)
        elif existing_key is not None:
            target = Path(path).resolve().as_uri() + "?mode=rw"
        self._connection = sqlite3.connect(
            target, uri=readonly or existing_key is not None, check_same_thread=False
        )
        try:
            self._connection.row_factory = sqlite3.Row
            if existing_key is not None:
                ledger.authenticate(self._connection, existing_key)
            if not readonly:
                self._prepare()
        except BaseException:
            # The caller does not have a Storage to close yet.
            self._connection.close()
            raise

    def _prepare(self) -> None:
        # WAL: readers and a writer no longer block each other, and an ordinary
        # commit appends to the log instead of always syncing the whole file —
        # the standard choice for a long-running process with frequent writes.
        self._connection.execute("PRAGMA journal_mode=WAL")
        if ledger.exists(self._connection):
            return
        with self._connection:
            self._connection.execute("BEGIN")
            self._create_schema()
            history.create_schema(self._connection)

    def _create_schema(self) -> None:
        """Create the plant_state table, and add any columns older files lack."""
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS plant_state (
                guild_id      INTEGER PRIMARY KEY,
                seed          INTEGER NOT NULL,
                structure     TEXT    NOT NULL,
                step_count    INTEGER NOT NULL,
                generation    INTEGER NOT NULL DEFAULT 1,
                moisture      REAL    NOT NULL,
                last_update   REAL    NOT NULL,
                channel_id    INTEGER,
                message_id    INTEGER,
                dead_ticks    INTEGER NOT NULL DEFAULT 0,
                channel_unreachable_since REAL
            )
            """
        )
        # Migrate databases that predate the Phase 8 lineage/lifecycle columns.
        present = {row["name"] for row in self._connection.execute("PRAGMA table_info(plant_state)")}
        if "generation" not in present:
            self._connection.execute(
                "ALTER TABLE plant_state ADD COLUMN generation INTEGER NOT NULL DEFAULT 1"
            )
        if "dead_ticks" not in present:
            self._connection.execute(
                "ALTER TABLE plant_state ADD COLUMN dead_ticks INTEGER NOT NULL DEFAULT 0"
            )
        # Migrate databases that predate the unreachable-channel timestamp.
        if "channel_unreachable_since" not in present:
            self._connection.execute("ALTER TABLE plant_state ADD COLUMN channel_unreachable_since REAL")
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS author_presence (
                guild_id   INTEGER NOT NULL,
                author_id  INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, author_id)
            )
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_activity (
                guild_id   INTEGER NOT NULL,
                day_bucket INTEGER NOT NULL,
                count      INTEGER NOT NULL,
                PRIMARY KEY (guild_id, day_bucket)
            )
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reactor_presence (
                guild_id   INTEGER NOT NULL,
                reactor_id INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, reactor_id)
            )
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS thread_activity (
                guild_id      INTEGER NOT NULL,
                thread_id     INTEGER NOT NULL,
                author_id     INTEGER NOT NULL,
                message_count INTEGER NOT NULL,
                first_seen    REAL    NOT NULL,
                last_seen     REAL    NOT NULL,
                PRIMARY KEY (guild_id, thread_id, author_id)
            )
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS voice_presence (
                guild_id   INTEGER NOT NULL,
                user_id    INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, user_id)
            )
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS yearly_ring (
                guild_id     INTEGER NOT NULL,
                year         INTEGER NOT NULL,
                ticks        INTEGER NOT NULL,
                moisture_sum REAL    NOT NULL,
                wood_lost    INTEGER NOT NULL,
                PRIMARY KEY (guild_id, year)
            )
            """
        )
        # The old backfill flag this superseded (see the module docstring's note
        # on ``guild_command_cleanup``) is dropped rather than migrated in place,
        # so a guild it had already marked "done" is not mistaken for one this
        # newer, differently-scoped cleanup has actually swept.
        self._connection.execute("DROP TABLE IF EXISTS command_sync")
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS guild_command_cleanup (
                id            INTEGER NOT NULL PRIMARY KEY CHECK (id = 0),
                cleanup_done  INTEGER NOT NULL DEFAULT 0
            )
            """
        )

    def _authorize(self, key: bytes, bad: set[int]) -> None:
        ledger.authenticate(self._connection, key)
        self._blocked = bad
        self.key = key
        self._connection.create_function("cw_writer", 1, lambda guild: int(guild not in self._blocked))

    def fork(self, path: str) -> Storage:
        """Share the startup verdict with a new, independently owned connection."""
        child = Storage(path, existing_key=self.key)
        try:
            if self.key:
                child._authorize(self.key, self._blocked)
                child._verified = self._verified
        except BaseException:
            child.close()
            raise
        return child

    def commission(self, key: bytes, *, fresh_only: bool = False) -> None:
        """Only for the stopped, backed up upgrade or an empty new installation."""
        db = self._connection
        db.execute("PRAGMA secure_delete=ON")
        with db:
            db.execute("BEGIN EXCLUSIVE")
            if not ledger.exists(db):
                if fresh_only and any(
                    db.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone()
                    for table in ledger.PROTECTED
                    if table not in ledger.SCHEMA
                ):
                    raise history.HistoryError("Offline baseline and Clearwater migration required")
                states, bad = self.load_all_states()
                self.require_history(states)
                ledger.migrate(db, key, set(bad))
            else:
                ledger.verify(db, key)

    def start(self, key: bytes) -> tuple[dict[int, GuildState], dict[int, str]]:
        if not ledger.exists(self._connection):
            self.commission(key, fresh_only=True)
        ledger.verify(self._connection, key)
        states, bad = self.load_all_states()
        self._authorize(key, set(bad))
        return states, bad

    def _guard(self, guild: int) -> None:
        ledger.integer(guild, 1)
        if guild in self._blocked:
            raise history.HistoryError("Quarantined plant")
        if self.key is not None:
            return
        if ledger.exists(self._connection):
            raise history.HistoryError("Clearwater writer not activated")
        # Offline, pre-commissioning operations do not inherit a startup verdict.
        if guild not in self._blocked:
            row = self._connection.execute("SELECT * FROM plant_state WHERE guild_id=?", (guild,)).fetchone()
            if row:
                try:
                    self._decode(row, False)
                except (ValueError, TypeError, OverflowError) as error:
                    self._blocked.add(guild)
                    raise history.HistoryError("Quarantined plant") from error

    def _decode(self, row: sqlite3.Row, active: bool) -> GuildState:
        db = self._connection
        guild = row["guild_id"]
        body = decode_structure(row["structure"])
        if (row["seed"], row["generation"], row["step_count"]) != (
            body.seed,
            body.generation,
            body.step_count,
        ):
            raise ValueError("Body identity mismatch")
        state = GuildState(
            guild,
            body,
            row["moisture"],
            row["last_update"],
            row["channel_id"],
            row["message_id"],
            row["dead_ticks"],
            row["channel_unreachable_since"],
            ledger.clock(db, guild) if active else None,
        )
        validate_state(state)
        ledger.validate_activity(db, guild, active)
        if active and not history.check_origin(db, guild, body):
            raise history.HistoryError("Missing origin")
        if active:
            self._verified[guild] = body_json.Record.loaded(body, row["structure"])
        return state

    def load_all_states(self) -> tuple[dict[int, GuildState], dict[int, str]]:
        """Verify one guild at a time. Quarantine persists for this writer lifetime."""
        db = self._connection
        active = ledger.exists(db)
        states: dict[int, GuildState] = {}
        bad: dict[int, str] = {}
        for row in db.execute("SELECT * FROM plant_state"):
            guild = row["guild_id"]
            try:
                states[guild] = self._decode(row, active)
            except UnreadableBodyError as error:
                bad[guild] = str(error)
            except (
                ValueError,
                KeyError,
                TypeError,
                OverflowError,
                AttributeError,
                RecursionError,
                history.HistoryError,
            ) as error:
                bad[guild] = type(error).__name__
        self._blocked.update(bad)
        return states, bad

    def checkpoint_time(self, guild: int, target: observation.Clock) -> None:
        self._guard(guild)
        with self._connection as db:
            db.execute("BEGIN IMMEDIATE")
            ledger.move(db, guild, target)

    def observed_days(self, guild: int) -> set[int]:
        return {
            day
            for (day,) in self._connection.execute(
                "SELECT day FROM coverage WHERE guild_id=? AND seconds>=86399", (guild,)
            )
        }

    def contributions(self) -> list[tuple[int, str, bytes, float, int]]:
        return [
            tuple(row)
            for row in self._connection.execute("SELECT * FROM contribution")
            if row[0] not in self._blocked
        ]

    def expire(self, guild: int, now: float) -> list[tuple[str, bytes]]:
        """Return the removed window keys only after successful UTC maintenance."""
        self._guard(guild)
        with self._connection as db:
            db.execute("BEGIN IMMEDIATE")
            return ledger.prune(db, guild, now)

    def contribute(
        self,
        state: GuildState,
        items: list[ledger.Credit],
        now: float,
        token: bytes | None,
        thread: tuple[int, Person, bool] | None,
        water: bool,
    ) -> bool:
        """All effects of a gateway input commit together, including its replay fence."""
        guild = state.guild_id
        self._guard(guild)
        observation.timestamp(now)
        if state.clock is None or self.key is None:
            raise ValueError("Uncommissioned input")
        if (
            state.clock.wall != now
            or (water and state.last_update != now)
            or sum(item.domain == "water" for item in items) != int(water)
        ):
            raise ValueError("Inconsistent contribution")
        with self._connection as db:
            db.execute("BEGIN IMMEDIATE")
            if token is not None and not ledger.admit(db, guild, token, now):
                return False
            before = ledger.move(db, guild, state.clock, watering=water)
            amount = 0.0
            for item in items:
                if item.seen != now or item.start > now or now - item.start >= 86400:
                    raise ValueError("Invalid contribution interval")
                credited = ledger.credit(db, guild, item)
                if item.domain == "water":
                    amount = credited
            if water:
                ledger.weight(state.moisture)
                previous = db.execute(
                    "SELECT moisture FROM plant_state WHERE guild_id=?", (guild,)
                ).fetchone()
                if (
                    not previous
                    or hydration.water(
                        hydration.decay(previous[0], state.clock.elapsed - before.sample), amount
                    )
                    != state.moisture
                ):
                    raise ValueError("Stale moisture")
                if not db.execute(
                    "UPDATE plant_state SET moisture=?,last_update=? WHERE guild_id=? "
                    "AND last_update<=? AND generation=? AND step_count=?",
                    (state.moisture, now, guild, now, state.structure.generation, state.structure.step_count),
                ).rowcount:
                    raise history.HistoryError("Stale watering")
                db.execute(
                    "INSERT INTO daily_activity VALUES(?,?,1) ON CONFLICT(guild_id,day_bucket) "
                    "DO UPDATE SET count=count+1",
                    (guild, structure.day_bucket(now)),
                )
            if thread:
                tid, author, inc = thread
                ledger.integer(tid, 1)
                db.execute(
                    "INSERT INTO thread_activity VALUES(?,?,?,?,?,?) "
                    "ON CONFLICT(guild_id,thread_id,author_id) DO UPDATE SET "
                    "message_count=message_count+excluded.message_count,last_seen=excluded.last_seen",
                    (guild, tid, author, int(inc), now, now),
                )
        return True

    def receipts(self) -> dict[int, ledger.Receipt]:
        return {
            row[0]: ledger.Receipt(*row[1:])
            for row in self._connection.execute("SELECT * FROM delivery")
            if row[0] not in self._blocked
        }

    def route(self, state: GuildState, receipt: ledger.Receipt) -> None:
        """Only routing columns. Never write back the snapshot used to render."""
        guild = state.guild_id
        self._guard(guild)
        receipt.validate()
        validate_route(state)
        with self._connection as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute(
                "UPDATE plant_state SET channel_id=?,message_id=?,channel_unreachable_since=? "
                "WHERE guild_id=?",
                (state.channel_id, state.message_id, state.channel_unreachable_since, guild),
            ).rowcount:
                raise history.HistoryError("Missing destination")
            if self.key:
                db.execute(
                    "INSERT OR REPLACE INTO delivery VALUES(?,?,?,?,?,?,?)",
                    (
                        guild,
                        receipt.status,
                        receipt.image,
                        receipt.content,
                        receipt.panel,
                        receipt.alt,
                        receipt.confirmed,
                    ),
                )

    def load_all(self) -> dict[int, GuildState]:
        """Load every guild's state into a dict keyed by guild id, all or nothing.

        The strict form of :meth:`load_all_states` for callers with no notion of
        quarantine: it raises :class:`UnreadableBodyError` rather than return a
        dict in which an unreadable guild would silently look plant-less.
        """
        states, unreadable = self.load_all_states()
        if unreadable:
            raise UnreadableBodyError(f"{len(unreadable)} stored plant(s) could not be read")
        return states

    def require_history(self, states: dict[int, GuildState]) -> None:
        """Refuse activation until every readable plant has a verified origin."""
        for guild, state in states.items():
            if not history.check_origin(self._connection, guild, state.structure):
                raise history.HistoryError("Firstlight needs offline baseline capture. See DEPLOY.md.")

    def capture_baseline(self, at: float) -> tuple[int, int]:
        """Capture all missing origins in a single transaction on the stopped database.

        The deferred read transaction fixes one WAL snapshot for the population.
        Rendering finishes before the first write. SQLite refuses the upgrade if
        a concurrent writer has made the snapshot stale. No partial success.
        """
        db = self._connection
        if ledger.exists(db):
            raise history.HistoryError("Firstlight capture is closed after commissioning")
        with db:
            db.execute("BEGIN")
            states, unreadable = self.load_all_states()
            for guild in unreadable:
                raw = db.execute("SELECT structure FROM plant_state WHERE guild_id=?", (guild,)).fetchone()
                try:
                    decode_structure(raw[0])
                except UnreadableBodyError:
                    continue
                raise history.HistoryError("Invalid metadata on readable body")
            batch = []
            for guild, state in states.items():
                if not history.check_origin(db, guild, state.structure):
                    snapshot = history.source(db, guild, at)
                    batch.append(history.prepare(snapshot, state.structure, at, "baseline"))
            for portrait in batch:
                portrait.insert(db)
                history.record(db, portrait.guild, states[portrait.guild].structure, at, "baseline")
            self.require_history(states)
        return len(batch), len(unreadable)

    def _consume_step(self, state: GuildState, sample: float) -> None:
        """One observed hour on the guild timeline, also for the unchanged dead body."""
        if state.clock is None:
            raise history.HistoryError("Missing timeline")
        previous = ledger.move(self._connection, state.guild_id, state.clock, steps=1)
        if (
            state.moisture != hydration.decay(sample, state.clock.elapsed - previous.sample)
            or state.last_update != state.clock.wall
        ):
            raise history.HistoryError("Inconsistent observed sample")

    def save(self, state: GuildState) -> None:
        """Insert a state or update non-biological fields. Never replace a life here.

        An imported non-founder is uncommissioned until offline capture. A true
        founder and its germination event appear in the same commit.
        """
        self._guard(state.guild_id)
        validate_state(state)
        structure.validate(state.structure)
        db = self._connection
        body = state.structure
        row = db.execute(
            "SELECT structure,last_update,dead_ticks,moisture FROM plant_state WHERE guild_id=?",
            (state.guild_id,),
        ).fetchone()
        if row is not None:
            verified = self._verified.get(state.guild_id)
            if (not verified or verified.read(body, row[0]) is None) and decode_structure(row[0]) != body:
                raise history.HistoryError("A changed body requires a tick or succession")
        with db:
            db.execute("BEGIN IMMEDIATE")
            if row is not None:
                if not db.execute(
                    "SELECT 1 FROM plant_state WHERE guild_id=? AND structure=?", (state.guild_id, row[0])
                ).fetchone():
                    raise history.HistoryError("Body changed before the metadata update")
                if state.last_update < row[1]:
                    raise history.HistoryError("Stale sample")
                if self.key:
                    if state.clock is None or state.dead_ticks != row[2] + 1:
                        raise history.HistoryError("Expected dead wait")
                    self._consume_step(state, row[3])
                self._write_state(state, row[0])
                return
            if db.execute("SELECT 1 FROM plant_state WHERE guild_id=?", (state.guild_id,)).fetchone():
                raise history.HistoryError("Plant created concurrently")
            if self.key:
                if body != structure.germinate(body.seed) or state.clock != observation.Clock(
                    state.last_update
                ):
                    raise history.HistoryError("Expected fresh founder")
                db.execute("INSERT INTO observation VALUES(?,?,0,0,0)", (state.guild_id, state.last_update))
            if body == structure.germinate(body.seed):
                history.record(db, state.guild_id, body, state.last_update, "germination")
            self._write_state(state)

    def save_tick(
        self,
        state: GuildState,
        year: int,
        moisture: float,
        wood_lost: int,
        previous: structure.Structure | None = None,
        observed_at: float | None = None,
    ) -> str | None:
        """Store exactly one new step, its biological edges and year record atomically.

        Compare with the actual predecessor before taking the writer lock.
        Only a new commit can report a first journalled opening. Imported
        counters before the baseline cannot supply missing event steps.
        """
        db = self._connection
        guild, after = state.guild_id, state.structure
        self._guard(guild)
        validate_state(state)
        structure.validate(after)
        at = state.last_update if observed_at is None else observed_at
        observation.timestamp(at)
        ledger.integer(year, 1)
        ledger.integer(wood_lost)
        ledger.weight(moisture)
        row = db.execute(
            "SELECT structure,last_update,moisture FROM plant_state WHERE guild_id=?", (guild,)
        ).fetchone()
        if row is None:
            raise history.HistoryError("Missing plant")
        verified = self._verified.get(guild)
        source = verified.read(previous, row[0]) if verified else None
        prior = source.record.body if source else decode_structure(row[0])
        if after == prior:
            return None
        if (
            (previous is not None and previous != prior)
            or after.step_count != prior.step_count + 1
            or state.last_update < row[1]
            or structure.is_dead(prior)
            or year > 9999
            or structure.dead_node_count(after) - structure.dead_node_count(prior) != wood_lost
        ):
            raise history.HistoryError("Stale or nonconsecutive tick")
        structure.validate_step(prior, after)
        previous = prior
        encoded, proposed = body_json.encode(after, source)
        events = history.transitions(previous, after, wood_lost)
        with db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute(
                "SELECT 1 FROM plant_state WHERE guild_id=? AND structure=? AND last_update=? AND moisture=?",
                (guild, *row),
            ).fetchone():
                raise history.HistoryError("Concurrent change")
            if self.key:
                if state.clock is None or year != structure.calendar_year(at) or moisture != state.moisture:
                    raise history.HistoryError("Inconsistent tick")
                self._consume_step(state, row[2])
            self._add_year_tick(guild, year, moisture, wood_lost)
            self._write_state(state, encoded)
            for kind in events:
                history.record(db, guild, after, at, kind, wood_lost if kind == "tissue_loss" else None)

        if self.key:
            # Never publish an offset into a rolled-back document.
            self._verified[guild] = proposed
        for kind in events:
            if kind in ("first_growth", "flowering"):
                # Optional evidence, after COMMIT. Failure must not prevent
                # publication of the body and its year in the bot.
                try:
                    first = db.execute(
                        "SELECT step,seed,version FROM life_event WHERE guild_id=? "
                        "AND generation=? AND kind=? ORDER BY step LIMIT 1",
                        (guild, after.generation, kind),
                    ).fetchone()
                except sqlite3.Error:
                    return None
                if first and tuple(first) == (after.step_count, after.seed, 1):
                    return kind
        return None

    def rebirth(self, state: GuildState, observed_at: float | None = None) -> None:
        """Commit a final portrait, succession, child and all four resets as a unit."""
        db = self._connection
        guild, child = state.guild_id, state.structure
        at = state.last_update if observed_at is None else observed_at
        self._guard(guild)
        structure.validate(child)
        observation.timestamp(at)
        snapshot = history.source(db, guild, at)
        if state.last_update < snapshot.updated:
            raise history.HistoryError("Stale succession")
        parent = decode_structure(snapshot.raw)
        if not structure.is_dead(parent) or child != structure.germinate_successor(parent):
            raise history.HistoryError("Expected the dead plant's own successor")
        if not history.check_origin(db, guild, parent):
            raise history.HistoryError("Capture the predecessor before succession")
        portrait = (
            history.prepare(snapshot, parent, at, "final", state.moisture)
            if self.key
            else (history.prepare(snapshot, parent, at, "final"))
        )
        with db:
            db.execute("BEGIN IMMEDIATE")
            if history.source(db, guild, at) != snapshot:
                raise history.HistoryError("Predecessor changed during rendering")
            if self.key:
                validate_state(state)
                if state.clock is None or snapshot.dead_ticks != 2 or state.dead_ticks:
                    raise history.HistoryError("Expected end of dead wait")
                self._consume_step(state, snapshot.sample)
                db.execute("DELETE FROM contribution WHERE guild_id=? AND domain='voice'", (guild,))
            portrait.insert(db)
            history.record(db, guild, parent, at, "succession")
            self._write_state(state)
            history.record(db, guild, child, at, "germination")
            for table in ("author_presence", "reactor_presence", "voice_presence", "yearly_ring"):
                db.execute(f"DELETE FROM {table} WHERE guild_id = ?", (guild,))

        self._verified.pop(guild, None)

    def _write_state(self, state: GuildState, encoded: str | None = None) -> None:
        """Upsert one guild's row inside the current transaction, without committing."""
        self._guard(state.guild_id)
        self._connection.execute(
            """
            INSERT INTO plant_state (
                guild_id, seed, structure, step_count, generation,
                moisture, last_update, channel_id, message_id, dead_ticks,
                channel_unreachable_since
            )
            VALUES (
                :guild_id, :seed, :structure, :step_count, :generation,
                :moisture, :last_update, :channel_id, :message_id, :dead_ticks,
                :channel_unreachable_since
            )
            ON CONFLICT(guild_id) DO UPDATE SET
                seed        = excluded.seed,
                structure   = excluded.structure,
                step_count  = excluded.step_count,
                generation  = excluded.generation,
                moisture    = excluded.moisture,
                last_update = excluded.last_update,
                channel_id  = excluded.channel_id,
                message_id  = excluded.message_id,
                dead_ticks  = excluded.dead_ticks,
                channel_unreachable_since = excluded.channel_unreachable_since
            """,
            {
                "guild_id": state.guild_id,
                "seed": state.structure.seed,
                "structure": encoded or json.dumps(structure.serialize(state.structure), allow_nan=False),
                "step_count": state.structure.step_count,
                "generation": state.structure.generation,
                "moisture": state.moisture,
                "last_update": state.last_update,
                "channel_id": state.channel_id,
                "message_id": state.message_id,
                "dead_ticks": state.dead_ticks,
                "channel_unreachable_since": state.channel_unreachable_since,
            },
        )

    def save_moisture(self, state: GuildState) -> None:
        """Update only the moisture and its timestamp, leaving the body untouched.

        Watering happens on every message, and a mature plant's serialised body runs
        to megabytes, so writing the whole row here would make the bot's hottest path
        its most expensive one. Growth goes through :meth:`save_tick`.
        """
        self._guard(state.guild_id)
        if self.key:
            raise history.HistoryError("Use an atomic input or tick")
        validate_state(state)
        if self._connection.execute(
            "SELECT 1 FROM plant_state WHERE guild_id=? AND last_update>?",
            (state.guild_id, state.last_update),
        ).fetchone():
            raise history.HistoryError("Stale watering")
        self._connection.execute(
            "UPDATE plant_state SET moisture = :moisture, last_update = :last_update "
            "WHERE guild_id = :guild_id",
            {
                "guild_id": state.guild_id,
                "moisture": state.moisture,
                "last_update": state.last_update,
            },
        )
        self._connection.commit()

    def load_all_author_presence(self) -> dict[int, dict[Person, tuple[float, float]]]:
        """Load every guild's recorded author-presence weights, keyed by guild then author.

        Values are raw, undecayed ``(weight, last_seen)`` pairs — the caller
        (``bot.py``) decays each to the current moment on read, exactly like
        :attr:`GuildState.moisture` is decayed lazily rather than on write.
        """
        rows = self._connection.execute(
            "SELECT guild_id, author_id, weight, last_seen FROM author_presence"
        ).fetchall()
        result: dict[int, dict[Person, tuple[float, float]]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            result.setdefault(row["guild_id"], {})[row["author_id"]] = (
                row["weight"],
                row["last_seen"],
            )
        return result

    def delete_author_presence(self, guild_id: int, author_ids: list[Person]) -> None:
        """Delete specific authors' presence rows — their weight has decayed to nothing.

        Run once per metabolic tick to keep the table bounded to genuinely
        still-relevant recent voices, rather than growing with every person who
        has ever posted once.
        """
        self._guard(guild_id)
        if not author_ids:
            return
        self._connection.executemany(
            "DELETE FROM author_presence WHERE guild_id = ? AND author_id = ?",
            [(guild_id, author_id) for author_id in author_ids],
        )
        self._connection.commit()

    def load_all_reactor_presence(self) -> dict[int, dict[Person, tuple[float, float]]]:
        """Load every guild's recorded reactor-presence weights, keyed by guild then reactor.

        Mirrors :meth:`load_all_author_presence` exactly, over reactors instead of
        message authors — see the module docstring.
        """
        rows = self._connection.execute(
            "SELECT guild_id, reactor_id, weight, last_seen FROM reactor_presence"
        ).fetchall()
        result: dict[int, dict[Person, tuple[float, float]]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            result.setdefault(row["guild_id"], {})[row["reactor_id"]] = (
                row["weight"],
                row["last_seen"],
            )
        return result

    def delete_reactor_presence(self, guild_id: int, reactor_ids: list[Person]) -> None:
        """Delete specific reactors' presence rows — their weight has decayed to nothing.

        Mirrors :meth:`delete_author_presence`, run once per metabolic tick.
        """
        self._guard(guild_id)
        if not reactor_ids:
            return
        self._connection.executemany(
            "DELETE FROM reactor_presence WHERE guild_id = ? AND reactor_id = ?",
            [(guild_id, reactor_id) for reactor_id in reactor_ids],
        )
        self._connection.commit()

    def load_all_voice_presence(self) -> dict[int, dict[Person, tuple[float, float]]]:
        """Load every guild's recorded voice-presence weights, keyed by guild then user.

        Mirrors :meth:`load_all_author_presence` exactly, over people who have
        held genuine shared voice time instead of message authors — see the
        module docstring.
        """
        rows = self._connection.execute(
            "SELECT guild_id, user_id, weight, last_seen FROM voice_presence"
        ).fetchall()
        result: dict[int, dict[Person, tuple[float, float]]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            result.setdefault(row["guild_id"], {})[row["user_id"]] = (
                row["weight"],
                row["last_seen"],
            )
        return result

    def delete_voice_presence(self, guild_id: int, user_ids: list[Person]) -> None:
        """Delete specific people's voice-presence rows — their weight has decayed away.

        Mirrors :meth:`delete_author_presence`, run once per metabolic tick.
        """
        self._guard(guild_id)
        if not user_ids:
            return
        self._connection.executemany(
            "DELETE FROM voice_presence WHERE guild_id = ? AND user_id = ?",
            [(guild_id, user_id) for user_id in user_ids],
        )
        self._connection.commit()

    def load_all_daily_activity(self) -> dict[int, dict[int, int]]:
        """Load every guild's recorded daily message counts, keyed by guild then day bucket.

        Feeds :func:`structure.temporal_rhythm`. Deliberately not cleared on a
        successor's germination (unlike the tables :meth:`rebirth` wipes) — see the
        module docstring.
        """
        rows = self._connection.execute("SELECT guild_id, day_bucket, count FROM daily_activity").fetchall()
        result: dict[int, dict[int, int]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            result.setdefault(row["guild_id"], {})[row["day_bucket"]] = row["count"]
        return result

    def increment_daily_activity(self, guild_id: int, day_bucket: int) -> None:
        """Count one more message toward a guild's calendar-day total and commit.

        Used when constructing legacy fixtures. This
        touches exactly one row rather than the guild's whole state.
        """
        self._guard(guild_id)
        if self.key:
            raise history.HistoryError("Use an atomic input or tick")
        self._connection.execute(
            """
            INSERT INTO daily_activity (guild_id, day_bucket, count)
            VALUES (:guild_id, :day_bucket, 1)
            ON CONFLICT(guild_id, day_bucket) DO UPDATE SET
                count = count + 1
            """,
            {"guild_id": guild_id, "day_bucket": day_bucket},
        )
        self._connection.commit()

    def prune_daily_activity(self, guild_id: int, oldest_kept_bucket: int) -> None:
        """Delete a guild's day buckets older than :func:`structure.temporal_rhythm`'s window.

        Run once per metabolic tick (mirroring :meth:`delete_author_presence`) so
        the table stays bounded to the rolling window rather than growing for as
        long as the guild has had a plant.
        """
        self._guard(guild_id)
        self._connection.execute(
            "DELETE FROM daily_activity WHERE guild_id = ? AND day_bucket < ?",
            (guild_id, oldest_kept_bucket),
        )
        self._connection.commit()

    def load_all_thread_activity(self) -> dict[int, dict[int, dict[Person, tuple[int, float, float]]]]:
        """Load every guild's recorded thread activity, keyed by guild, then thread, then author.

        Values are ``(message_count, first_seen, last_seen)`` triples — see the
        module docstring. The caller (``bot.py``) aggregates a thread's rows
        into what :func:`structure.thread_qualifies` needs.
        """
        rows = self._connection.execute(
            "SELECT guild_id, thread_id, author_id, message_count, first_seen, last_seen FROM thread_activity"
        ).fetchall()
        result: dict[int, dict[int, dict[Person, tuple[int, float, float]]]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            guild_threads = result.setdefault(row["guild_id"], {})
            guild_threads.setdefault(row["thread_id"], {})[row["author_id"]] = (
                row["message_count"],
                row["first_seen"],
                row["last_seen"],
            )
        return result

    def prune_thread_activity(self, guild_id: int, oldest_kept: float) -> None:
        """Delete a guild's thread rows whose thread has had no message since ``oldest_kept``.

        A whole thread is dropped only once every one of its rows is stale —
        deleting one lagging participant's row while the thread is still live
        elsewhere would silently disqualify it. Run once per metabolic tick
        (mirroring :meth:`prune_daily_activity`) so the table stays bounded to
        genuinely still-relevant recent threads.
        """
        self._guard(guild_id)
        self._connection.execute(
            """
            DELETE FROM thread_activity
            WHERE guild_id = ? AND thread_id IN (
                SELECT thread_id FROM thread_activity
                WHERE guild_id = ?
                GROUP BY thread_id
                HAVING MAX(last_seen) < ?
            )
            """,
            (guild_id, guild_id, oldest_kept),
        )
        self._connection.commit()

    def load_all_yearly_rings(self) -> dict[int, dict[int, structure.YearRecord]]:
        """Load every guild's accumulated calendar years, keyed by guild then year.

        Feeds :func:`structure.rings`. Unlike every other loader here the values
        are already the pure module's own dataclass rather than raw tuples: a
        year record needs no decaying, no zero-filling and no per-thread
        aggregation before it is usable, so there is nothing for the caller to
        assemble.
        """
        rows = self._connection.execute(
            "SELECT guild_id, year, ticks, moisture_sum, wood_lost FROM yearly_ring"
        ).fetchall()
        result: dict[int, dict[int, structure.YearRecord]] = {}
        for row in rows:
            if row["guild_id"] in self._blocked:
                continue
            result.setdefault(row["guild_id"], {})[row["year"]] = structure.YearRecord(
                year=row["year"],
                ticks=row["ticks"],
                moisture_sum=row["moisture_sum"],
                wood_lost=row["wood_lost"],
            )
        return result

    def record_year_tick(self, guild_id: int, year: int, moisture: float, wood_lost: int) -> None:
        """Fold one metabolic tick into its calendar year's running record.

        Written as an accumulating upsert rather than a read-modify-write, so
        the year's totals are advanced by exactly one tick's worth per call
        whatever else is happening: there is no window in which a restart, a
        crash between two statements or a year boundary arriving mid-tick could
        double-count a tick or skip one. A year that has never been ticked
        simply has no row, and :func:`structure.rings` reads that as "not
        observed" rather than as a bad year.
        """
        self._guard(guild_id)
        if self.key:
            raise history.HistoryError("Use an atomic input or tick")
        self._add_year_tick(guild_id, year, moisture, wood_lost)
        self._connection.commit()

    def _add_year_tick(self, guild_id: int, year: int, moisture: float, wood_lost: int) -> None:
        """Run :meth:`record_year_tick`'s upsert inside the current transaction, without committing."""
        self._guard(guild_id)
        self._connection.execute(
            """
            INSERT INTO yearly_ring (guild_id, year, ticks, moisture_sum, wood_lost)
            VALUES (:guild_id, :year, 1, :moisture, :wood_lost)
            ON CONFLICT(guild_id, year) DO UPDATE SET
                ticks        = ticks + 1,
                moisture_sum = moisture_sum + :moisture,
                wood_lost    = wood_lost + :wood_lost
            """,
            {
                "guild_id": guild_id,
                "year": year,
                "moisture": moisture,
                "wood_lost": wood_lost,
            },
        )

    def guild_command_cleanup_done(self) -> bool:
        """Whether the once-only, already-connected-guilds command cleanup has run.

        See the module docstring's note on ``guild_command_cleanup``: this is
        ``True`` forever once :meth:`mark_guild_command_cleanup_done` has been
        called on any past startup of this database, on this or an earlier
        deploy.
        """
        row = self._connection.execute(
            "SELECT cleanup_done FROM guild_command_cleanup WHERE id = 0"
        ).fetchone()
        return row is not None and bool(row["cleanup_done"])

    def mark_guild_command_cleanup_done(self) -> None:
        """Record that the once-only guild command cleanup has run."""
        self._connection.execute(
            "INSERT INTO guild_command_cleanup (id, cleanup_done) VALUES (0, 1) "
            "ON CONFLICT (id) DO UPDATE SET cleanup_done = 1"
        )
        self._connection.commit()

    def vacuum(self) -> None:
        """Rebuild the database file, reclaiming space a dead generation freed.

        ``VACUUM`` rewrites the whole file, so the caller must only run this at a
        naturally infrequent point — a generational reseed, not a timer or every
        save — which is exactly when a large structure blob's freed pages become
        worth returning to the OS.
        """
        self._connection.execute("VACUUM")

    def checkpoint(self, busy_timeout: float) -> CheckpointResult:
        """Fold the whole WAL back into the main file and truncate it to zero bytes.

        Run once at a clean shutdown, so a stopped bot leaves one self-contained
        file behind. Committed data is durable without it; SQLite replays the
        WAL on the next open either way.

        A TRUNCATE checkpoint has to wait until no other connection is reading
        the WAL, for example a backup or a pre-deploy check in another process.
        It waits at most ``busy_timeout`` seconds for that, instead of the
        connection's default five, and then gives up: SQLite does not raise
        then but reports ``busy`` in the returned row. The timeout stays set on
        this connection, which is about to be closed anyway.
        """
        self._connection.execute(f"PRAGMA busy_timeout = {round(busy_timeout * 1000)}")
        busy, log_frames, checkpointed_frames = self._connection.execute(
            "PRAGMA wal_checkpoint(TRUNCATE)"
        ).fetchone()
        return CheckpointResult(bool(busy), log_frames, checkpointed_frames)

    def close(self) -> None:
        """Close the underlying database connection."""
        self._connection.close()
