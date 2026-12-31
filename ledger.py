"""SQLite-only Clearwater format, verification and bounded activity transactions."""

from __future__ import annotations

import hmac
import sqlite3
from dataclasses import dataclass

import identity
import moisture
import observation
import structure

Person = int | bytes

PRESENCE = {
    "water": ("author_presence", "author_id"),
    "reaction": ("reactor_presence", "reactor_id"),
    "voice": ("voice_presence", "user_id"),
}
PEOPLE = {**PRESENCE, "thread": ("thread_activity", "author_id")}
MAX_REPLAY = 8192
RETENTION = 56 * 86400
SCHEMA = {
    "observation": """guild_id INTEGER PRIMARY KEY, wall REAL NOT NULL, elapsed REAL NOT NULL,
                      sample REAL NOT NULL, ticks INTEGER NOT NULL""",
    "contribution": """guild_id INTEGER NOT NULL, domain TEXT NOT NULL, person BLOB NOT NULL,
                       start REAL NOT NULL, count INTEGER NOT NULL, PRIMARY KEY(guild_id,domain,person)""",
    "replay": """guild_id INTEGER NOT NULL, token BLOB NOT NULL, seen REAL NOT NULL,
                 PRIMARY KEY(guild_id,token)""",
    "delivery": """guild_id INTEGER PRIMARY KEY, status TEXT NOT NULL,
                   image BLOB, content BLOB, panel BLOB, alt BLOB, confirmed REAL""",
    "coverage": """guild_id INTEGER NOT NULL, day INTEGER NOT NULL, seconds REAL NOT NULL,
                   PRIMARY KEY(guild_id,day)""",
}
PROTECTED = (
    *SCHEMA,
    "plant_state",
    "life_event",
    "plant_portrait",
    "daily_activity",
    "yearly_ring",
    *(name for name, _ in PEOPLE.values()),
)
BLOBS = {name: col for name, col in PEOPLE.values()} | {"contribution": "person", "replay": "token"}


def exists(db: sqlite3.Connection) -> bool:
    return db.execute("SELECT 1 FROM sqlite_master WHERE name='clearwater'").fetchone() is not None


def guards() -> dict[str, str]:
    result = {}
    for table in PROTECTED:
        for verb in ("INSERT", "UPDATE", "DELETE"):
            row = "OLD" if verb == "DELETE" else "NEW"
            condition = f"cw_writer({row}.guild_id) <> 1"
            if verb == "UPDATE":
                condition += " OR NEW.guild_id <> OLD.guild_id"
            if table in BLOBS and verb != "DELETE":
                field = "NEW." + BLOBS[table]
                condition += f" OR typeof({field}) <> 'blob' OR length({field}) <> 32"
            name = f"cw_{table}_{verb}"
            result[name] = (
                f"CREATE TRIGGER {name} BEFORE {verb} ON {table} WHEN {condition} "
                "BEGIN SELECT RAISE(ABORT,'Clearwater write refused'); END"
            )
    return result


def authenticate(db: sqlite3.Connection, key: bytes) -> None:
    if not exists(db):
        raise identity.KeyErrorConfig("Commission Clearwater offline first")
    rows = db.execute("SELECT version, verifier FROM clearwater").fetchall()
    if (
        len(rows) != 1
        or rows[0][0] != 1
        or not isinstance(rows[0][1], bytes)
        or not hmac.compare_digest(rows[0][1], identity.verifier(key))
    ):
        raise identity.KeyErrorConfig("Clearwater format or key mismatch")


def verify(db: sqlite3.Connection, key: bytes) -> None:
    authenticate(db, key)
    triggers = dict(db.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'"))
    if any(triggers.get(name) != sql for name, sql in guards().items()):
        raise ValueError("Missing or altered writer guard")
    for table in PROTECTED:
        if db.execute(
            f"SELECT 1 FROM {table} WHERE guild_id NOT IN (SELECT guild_id FROM plant_state) LIMIT 1"
        ).fetchone():
            raise ValueError("Orphan guild data")
    for table, field in BLOBS.items():
        if db.execute(
            f"SELECT 1 FROM {table} WHERE typeof({field})!='blob' OR length({field})!=32 LIMIT 1"
        ).fetchone():
            raise ValueError("Mixed identity formats")


def migrate(db: sqlite3.Connection, key: bytes, bad: set[int]) -> None:
    """Caller owns the exclusive transaction. The marker is never a best-effort flag."""
    if exists(db):
        verify(db, key)
        return
    db.execute(
        "CREATE TABLE clearwater(version INTEGER PRIMARY KEY CHECK(version=1), verifier BLOB NOT NULL)"
    )
    for name, columns in SCHEMA.items():
        db.execute(f"CREATE TABLE {name} ({columns})")
    db.execute("CREATE INDEX replay_expiry ON replay(guild_id,seen)")
    for domain, (name, column) in PEOPLE.items():
        # Materialise batches by immutable rowid. Never revisit a changed PK through its index.
        last = 0
        if db.execute(f"SELECT 1 FROM {name} WHERE rowid <= 0").fetchone():
            raise ValueError("Unexpected legacy rowid")
        while rows := db.execute(
            f"SELECT rowid, guild_id, {column} FROM {name} WHERE rowid>? ORDER BY rowid LIMIT 512", (last,)
        ).fetchall():
            for last, guild, raw in rows:
                # Explicit offline privacy conversion also covers isolated ledgers.
                # No quarantined body, measurement, clock or archive is touched.
                person = identity.pseudonym(key, domain, guild, raw)
                db.execute(f"UPDATE {name} SET {column}=? WHERE rowid=?", (person, last))
    for guild, updated in db.execute("SELECT guild_id,last_update FROM plant_state"):
        if guild not in bad:
            db.execute("INSERT INTO observation VALUES(?,?,0,0,0)", (guild, updated))
    for sql in guards().values():
        db.execute(sql)
    db.execute("INSERT INTO clearwater VALUES(1,?)", (identity.verifier(key),))
    verify(db, key)


def integer(value: int, minimum: int = 0) -> None:
    if type(value) is not int or not minimum <= value < 2**63:
        raise ValueError("Invalid integer")


def weight(value: float, limit: float = 1.0) -> None:
    if type(value) not in (int, float) or not 0 <= value <= limit:
        raise ValueError("Invalid weight")


def validate_activity(db: sqlite3.Connection, guild: int, active: bool) -> None:
    def rows(table: str, fields: str) -> sqlite3.Cursor:
        return db.execute(f"SELECT {fields} FROM {table} WHERE guild_id=?", (guild,))

    for table, col in PEOPLE.values():
        for row in rows(table, "*"):
            if not active:
                integer(row[col], 1)
            observation.timestamp(row["last_seen"])
            if table == "thread_activity":
                integer(row["message_count"])
                integer(row["thread_id"], 1)
                observation.timestamp(row["first_seen"])
                if row["first_seen"] > row["last_seen"]:
                    raise ValueError("Invalid thread interval")
            else:
                weight(row["weight"])
    for day, count in rows("daily_activity", "day_bucket,count"):
        integer(day)
        integer(count)
    for year, ticks, total, lost in rows("yearly_ring", "year,ticks,moisture_sum,wood_lost"):
        integer(year, 1)
        if year > 9999:
            raise ValueError("Invalid calendar year")
        integer(ticks, 1)
        weight(total, ticks)
        integer(lost)
    if not active:
        return
    for domain, start, count in rows("contribution", "domain,start,count"):
        if domain not in PRESENCE:
            raise ValueError("Invalid window")
        observation.timestamp(start)
        integer(count, 1)
    for (seen,) in rows("replay", "seen"):
        observation.timestamp(seen)
    for day, seconds in rows("coverage", "day,seconds"):
        integer(day)
        weight(seconds, 86400)
    for result in rows("delivery", "status,image,content,panel,alt,confirmed"):
        Receipt(*result).validate()


@dataclass(frozen=True)
class Receipt:
    status: str
    image: bytes | None = None
    content: bytes | None = None
    panel: bytes | None = None
    alt: bytes | None = None
    confirmed: float | None = None

    def validate(self) -> None:
        if self.status not in {"sent", "creating", "editing", "failed", "missing"}:
            raise ValueError("Invalid delivery status")
        for field in (self.image, self.content, self.panel, self.alt):
            if (self.status == "sent" or field is not None) and (
                not isinstance(field, bytes) or len(field) != 32
            ):
                raise ValueError("Invalid fingerprint")
        if self.confirmed is not None:
            observation.timestamp(self.confirmed)
        elif self.status == "sent":
            raise ValueError("Undated receipt")


def clock(db: sqlite3.Connection, guild: int) -> observation.Clock:
    row = db.execute(
        "SELECT wall,elapsed,sample,ticks FROM observation WHERE guild_id=?", (guild,)
    ).fetchone()
    if row is None:
        raise ValueError("Missing observation checkpoint")
    return observation.Clock(*row)


def move(
    db: sqlite3.Connection, guild: int, target: observation.Clock, *, steps: int = 0, watering: bool = False
) -> observation.Clock:
    previous = clock(db, guild)
    delta = target.elapsed - previous.elapsed
    if target.ticks != previous.ticks + steps or target != previous.progress(
        target.wall, delta, watering=watering
    ):
        raise ValueError("Stale observation checkpoint")
    db.execute(
        "UPDATE observation SET wall=?,elapsed=?,sample=?,ticks=? WHERE guild_id=?",
        (target.wall, target.elapsed, target.sample, target.ticks, guild),
    )
    # Only observed seconds can establish a silent day. Never fill gaps.
    # Never label the same seconds twice after a backwards UTC correction.
    delta = min(delta, target.wall - previous.wall)
    if delta > 0:
        day = structure.day_bucket(target.wall)
        tail = min(delta, target.wall - day * 86400)
        for bucket, seconds in ((day, tail), (day - 1, delta - tail)):
            if seconds and bucket >= 0:
                db.execute(
                    "INSERT INTO coverage VALUES(?,?,?) ON CONFLICT(guild_id,day) "
                    "DO UPDATE SET seconds=min(86400,seconds+excluded.seconds)",
                    (guild, bucket, seconds),
                )
    return previous


@dataclass(frozen=True)
class Credit:
    domain: str
    person: Person
    start: float
    count: int
    value: float
    seen: float
    units: int = 1


def credit(db: sqlite3.Connection, guild: int, item: Credit) -> float:
    """Check a quote against durable balances, including concurrent equal-time inputs."""
    name, column = PRESENCE[item.domain]
    observation.timestamp(item.start)
    observation.timestamp(item.seen)
    integer(item.count, 1)
    weight(item.value)
    integer(item.units, 1)
    if item.units > 1 and (item.domain != "voice" or item.units > 96):
        raise ValueError("Invalid credit batch")
    prior = db.execute(
        "SELECT start,count FROM contribution WHERE guild_id=? AND domain=? AND person=?",
        (guild, item.domain, item.person),
    ).fetchone()
    start, count = prior if prior else (None, 0)
    row = db.execute(
        f"SELECT weight,last_seen FROM {name} WHERE guild_id=? AND {column}=?", (guild, item.person)
    ).fetchone()
    value = (row[0], row[1]) if row else None
    if (value and value[1] > item.seen) or (start is not None and start > item.seen):
        raise ValueError("Stale presence")
    amount = 0.0
    for _ in range(item.units):
        amount, start, count = moisture.next_watering(start, count, item.seen)
        value = structure.credit_presence(value, amount, item.seen)
    if (start, count, value) != (item.start, item.count, (item.value, item.seen)):
        raise ValueError("Stale contribution")
    db.execute(
        "INSERT INTO contribution VALUES(?,?,?,?,?) ON CONFLICT(guild_id,domain,person) "
        "DO UPDATE SET start=excluded.start,count=excluded.count",
        (guild, item.domain, item.person, item.start, item.count),
    )
    db.execute(
        f"INSERT INTO {name} VALUES(?,?,?,?) ON CONFLICT(guild_id,{column}) "
        "DO UPDATE SET weight=excluded.weight,last_seen=excluded.last_seen",
        (guild, item.person, item.value, item.seen),
    )
    return amount


def admit(db: sqlite3.Connection, guild: int, token: bytes, now: float) -> bool:
    db.execute(
        "DELETE FROM replay WHERE guild_id=? AND seen<=?", (guild, now - moisture.WATERING_WINDOW_SECONDS)
    )
    if not db.execute(
        "INSERT INTO replay VALUES(?,?,?) ON CONFLICT DO NOTHING", (guild, token, now)
    ).rowcount:
        return False
    db.execute(
        "DELETE FROM replay WHERE rowid=(SELECT rowid FROM replay WHERE guild_id=? "
        "ORDER BY seen DESC,rowid DESC LIMIT 1 OFFSET ?)",
        (guild, MAX_REPLAY),
    )
    return True


def prune(db: sqlite3.Connection, guild: int, now: float) -> list[tuple[str, bytes]]:
    """Expire the guild's rows and identify the windows removed in this transaction."""
    observation.timestamp(now)
    cutoff = now - moisture.WATERING_WINDOW_SECONDS
    # The caller already holds BEGIN IMMEDIATE. Use the same cutoff in
    # both statements, including on SQLite versions without RETURNING.
    removed = [
        (domain, person)
        for domain, person in db.execute(
            "SELECT domain,person FROM contribution WHERE guild_id=? AND start<=?", (guild, cutoff)
        )
    ]
    for table, field in (("contribution", "start"), ("replay", "seen")):
        db.execute(f"DELETE FROM {table} WHERE guild_id=? AND {field}<=?", (guild, cutoff))
    for name, _ in PEOPLE.values():
        db.execute(f"DELETE FROM {name} WHERE guild_id=? AND last_seen<?", (guild, now - RETENTION))
    oldest = structure.day_bucket(now) - structure.RHYTHM_WINDOW_DAYS + 1
    db.execute("DELETE FROM coverage WHERE guild_id=? AND day<?", (guild, oldest))
    db.execute("DELETE FROM daily_activity WHERE guild_id=? AND day_bucket<?", (guild, oldest))
    return removed
