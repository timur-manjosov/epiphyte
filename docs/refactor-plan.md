# Refactor plan — performance, code quality & UX pass (Phase 0)

Status: **implemented** on `refactor/quality-pass` (Phases 1–4, 2026-10-20).
Results, measurements, deploy and rollback steps are in
[`refactor-report.md`](refactor-report.md), and the decisions taken
unattended in [`open-questions.md`](open-questions.md). §5 below is the plan as
approved; §3.4 adds the real production sizes collected during the run.

Two governing documents apply and they disagree in places: the task prompt and
`CLAUDE.md`. `CLAUDE.md` states that it wins in a conflict. Every place where
that matters is called out explicitly in §6 rather than silently resolved.

---

## 1. Stack and structure

| Item | Value |
|---|---|
| Language / runtime | Python. **Docker image: `python:3.11-slim`**; local `.venv`: **3.14.8** (mismatch, see F-Q6) |
| Discord library | `discord.py==2.7.1` (`discord.Client` + own `app_commands.CommandTree`, no `commands.Bot`) |
| Other runtime deps | `Pillow==12.3.0`, `APScheduler==3.11.3` (top-level pins only, no lock of transitive deps) |
| Dev deps | `pytest==9.1.1`; `ruff` 0.17.1 available globally, no config; no `mypy`, no `hypothesis` |
| Entry point | `bot.py:main()` → `client.run(token)`; module-level singleton `client = EpiphyteClient()` (`bot.py:2133`) |
| Commands | `/plant`, `/epiphyte-channel <channel>`, `/help` — registered via `@client.tree.command` at module level, synced globally in `setup_hook` (`bot.py:761-766`) |
| Events | `on_message`, `on_thread_create`, `on_voice_state_update`, `on_raw_reaction_add`, `on_typing`, `on_ready` |
| Views | `HelpView`, `PlantSnapshotView`, `ConfirmGerminationView` (all ephemeral, nothing persisted) |
| Scheduling | `AsyncIOScheduler` interval job `metabolic_tick` every 3600 s (`bot.py:768-777`); `tasks.loop` presence rotation every 10 min |
| Intents | `discord.Intents.default()` — no privileged intents |
| Module layout | Pure logic: `moisture.py` (140 lines), `structure.py` (1782), `voice.py` (681), `presentation.py` (763). I/O: `render.py` (783, Pillow), `storage.py` (777, SQLite), `bot.py` (2451, Discord adapter) |
| Tests | 13 files, 305 tests, all green in 6.1 s |
| Container | Single-stage `Dockerfile`, exec-form `CMD ["python", "/app/bot.py"]` → **Python is PID 1, no init**; `WORKDIR /app/data`, so the DB is `./data/epiphyte.db` on a bind mount. Compose: `restart: unless-stopped`, `env_file: .env`, json-file log rotation, **no `init`, no `stop_grace_period`** |
| Env vars (names only) | `EPIPHYTE_TOKEN` (required), `EPIPHYTE_GUILD_ID` (optional) |

## 2. State inventory

### 2.1 On disk — one SQLite file, WAL mode

Path: `storage.DEFAULT_DB_PATH = "epiphyte.db"`, relative to CWD (`/app/data`
in the container) plus `-wal`/`-shm` sidecars. Opened with
`journal_mode=WAL`, default `synchronous` (FULL) and default `busy_timeout`
(5 s). One shared connection plus one lazily opened connection per guild
(`bot.py:832-872`), each guarded by a per-guild `asyncio.Lock` and used via
`asyncio.to_thread`.

| Table | Key | Columns | Written when | Lifetime |
|---|---|---|---|---|
| `plant_state` | `guild_id` | `seed`, `structure` (JSON TEXT, authoritative), `step_count`, `generation` (mirrors), `moisture`, `last_update` (Unix s), `channel_id`, `message_id`, `dead_ticks`, `channel_unreachable_since` | full row every tick per guild (`save`), moisture-only on every message (`save_moisture`), on channel bind / message repost / reachability flips | forever |
| `author_presence` | `(guild_id, author_id)` | `weight`, `last_seen` | every message | pruned when decayed < 0.01; wiped on rebirth |
| `reactor_presence` | `(guild_id, reactor_id)` | `weight`, `last_seen` | every non-self reaction | same as above |
| `voice_presence` | `(guild_id, user_id)` | `weight`, `last_seen` | once per 15 min of shared audible voice | same as above |
| `thread_activity` | `(guild_id, thread_id, author_id)` | `message_count`, `first_seen`, `last_seen` | every message in a thread, thread creation | pruned after 7 days idle; capped at 300 threads/guild |
| `daily_activity` | `(guild_id, day_bucket)` | `count` | every message | pruned to 56 days |
| `yearly_ring` | `(guild_id, year)` | `ticks`, `moisture_sum`, `wood_lost` | every tick (accumulating upsert) | forever; wiped on rebirth |
| `guild_command_cleanup` | `id = 0` | `cleanup_done` | once ever | forever |

Schema evolution today is `CREATE TABLE IF NOT EXISTS` plus three ad-hoc
`ALTER TABLE ADD COLUMN` migrations (`storage.py:177-191`) and one
`DROP TABLE IF EXISTS command_sync`. There is no schema version number.

**`structure` JSON blob** (`structure.serialize`, `structure.py:1685-1726`):
`{seed, step_count, generation, parent_seed, lineage_blooms, stats{healthy_steps,
bloom_steps, bloom_count, in_bloom, bloom_intensity}, epiphyte{host_node_id,
structure<recursive>}|null, nodes[{id, parent_id, x, y, angle, birth_step,
order, state:"tip"|"woody"|"dead", axis_angle}]}`. `deserialize` tolerates
missing `generation`, `parent_seed`, `lineage_blooms`, `stats.*`, `epiphyte`
and per-node `axis_angle` — i.e. every blob since Phase 5 still loads.

> **Privacy finding (P-1, important).** The prompt states "the bot
> permanently stores only the guild ID". That is **not** the current state:
> Discord **user IDs** are persisted in `author_presence`, `reactor_presence`,
> `voice_presence` and `thread_activity` (`storage.py:192-247`), plus
> `channel_id`/`message_id`/`thread_id`. They are short-lived (pruned within
> weeks) and are the backbone of the anti-farming guarantees of Phases
> 11/15/16/17, but they are personal data. Logs contain guild IDs only. See Q2.
>
> Retention of user-keyed data as implemented today:
>
> | Table | Personal key | Retention rule | Worst-case age of a row |
> |---|---|---|---|
> | `author_presence` | `author_id` | deleted once the weight, decayed with a 7-day half-life, falls below 0.01 (checked every tick); wiped on rebirth | weight ≤ 1.0 ⇒ ≤ log₂(100) ≈ 6.6 half-lives ≈ **47 days** after the last message |
> | `reactor_presence` | `reactor_id` | same as above | ≈ **47 days** after the last reaction |
> | `voice_presence` | `user_id` | same as above | ≈ **47 days** after the last voice credit |
> | `thread_activity` | `author_id` (+ `thread_id`) | a whole thread is deleted 7 days after its last message | **7 days** after the thread goes quiet (longer while the thread is active) |
> | in memory only | user IDs in watering windows, voice sessions | ≤ 24 h, and lost on restart | — |
>
> Pruning runs only while the bot is up, so downtime extends these figures by
> its own length. A guild whose plant is never ticked (no channel bound) never
> records any of this in the first place. Pseudonymisation is designed in
> §9 for later approval and is not part of this pass.

### 2.2 In memory only (lost on any restart, by design)

Watering windows (message, reaction, voice), open voice sessions and
sub-credit voice seconds, typing timestamps (wind), all locks, the scheduler
phase. Losing the windows resets per-person diminishing returns for at most
24 h; losing voice sessions drops at most one call fragment. Both are
documented as acceptable in the code.

### 2.3 Load, write, crash, SIGTERM

* **Load**: `setup_hook` reads every table fully into dicts (`bot.py:751-759`).
  One malformed `structure` blob raises in `load_all` and **aborts startup for
  every guild** → container crash-loops (F-D5).
* **Write**: write-through. The in-memory dict is updated synchronously, then
  the row is committed in a worker thread. Every statement commits on its own.
* **Crash / SIGKILL**: committed transactions survive (WAL + FULL sync). Not
  atomic across statements: the rebirth sequence (F-D2) and
  "year record, then structure" in a tick (F-D3).
* **SIGTERM: effectively never handled.** `discord.Client.run` installs no
  signal handler (only catches `KeyboardInterrupt`,
  `discord/client.py:933-934`), and Python is PID 1 in the container, where the
  kernel ignores signals that have no handler. `docker compose up -d` after a
  rebuild therefore waits the full 10 s and SIGKILLs. `EpiphyteClient.close()`
  (`bot.py:780-791`) is dead code in production (F-D1).

## 3. The kernel

### 3.1 State and transitions

Per guild the kernel state is `(Structure, moisture m, last_update t₀,
dead_ticks)` plus the side readings (breadth, rhythm, reaction warmth, thread
depth, voice activity, year records).

* **Watering event** at time `t` from person `p`
  (`bot.water_plant`, `moisture.next_watering`):
  `m ← clamp(m · 2^{-(t-t₀)/H} + a·½^k, 0, 1)`, `t₀ ← t`, with
  `H = 86 400 s`, `a = 0.05`, `k` = earlier waterings by `p` in its 24 h window.
* **Tick** at time `t` (`bot.advance_life`, hourly, only while running):
  `m' = decay(m, t−t₀)`. If every node is dead: `dead_ticks += 1`, and at 3 a
  successor germinates (`mutate(seed)`, generation + 1, presence tables and
  rings wiped). Otherwise `structure ← grow(structure, genome(seed), m', 1,
  breadth, rhythm, warmth, depth)`: growth regime if `m' ≥ 0.08`, dieback
  regime below it. Each step advances `LifeStats` (bloom reserve) and the
  epiphyte. Every random draw is `random.Random(f"{seed}:{node}:{step}")`.
* **Time**: two clocks, as documented in `CLAUDE.md`. Moisture is continuous
  and lazy (exact under downtime). Growth is discrete, one step per tick, and
  **only while the process runs**: downtime costs growth steps, and every
  restart pushes the next tick a full interval out (F-P4). Year records use
  UTC calendar years.

### 3.2 Invariants

| # | Invariant | Enforced? |
|---|---|---|
| I1 | `0 ≤ m ≤ 1` | Yes, `_clamp` in `decay`/`water` |
| I2 | decay is non-increasing in elapsed time; negative elapsed counts as 0 (clock skew can't water) | Yes |
| I3 | one person adds `< 2a = 0.1` per window (geometric bound) | Yes, by construction; window lives in memory only |
| I4 | `nodes[i].id == i`, `parent_id < id` | Documented; **not validated on load** |
| I5 | DEAD nodes never revive; #dead and #lignified are monotone non-decreasing | By construction; partly tested |
| I6 | `grow` is deterministic and chunk-invariant (`grow(s,a+b) == grow(grow(s,a),b)` at fixed inputs) | By construction (string seeds hash via SHA-512, unsalted); tested by examples, not properties |
| I7 | `step_count` increases by exactly 1 per tick in both regimes | Yes |
| I8 | `active_tips == {i : nodes[i].state is TIP}` in ascending order | Kept incrementally; recomputed on load; **not asserted** |
| I9 | rebirth: generation +1, `mutate(seed) ≠ seed`, presence and rings empty | Pure part yes; storage part **not atomic** (F-D2) |
| I10 | `bloom_count`, `bloom_steps` monotone; `healthy_steps ≥ 0` | Yes |

I4, I6 and I8 are good candidates for Hypothesis properties (Phase 1).

### 3.3 Measured cost by plant age (synthetic, constant moisture 0.7 = optimistic upper bound)

| Age (ticks) | Nodes | JSON blob | `grow` 1 step | `serialize+dumps` | `loads+deserialize` | `render` | Heap (tracemalloc) |
|---|---|---|---|---|---|---|---|
| 7 d | 570 | 0.11 MB | 0.1 ms | 1.2 ms | 1.6 ms | 31 ms | 0.2 MB |
| 30 d | 3 063 | 0.57 MB | 0.1 ms | 5.6 ms | 8.5 ms | 32 ms | 1.0 MB |
| 90 d | 9 520 | 1.79 MB | 0.1 ms | 17 ms | 27 ms | 55 ms | 3.2 MB |
| 182 d | 19 728 | 3.93 MB | 0.2 ms | 45 ms | 62 ms | 116 ms | 7.1 MB |
| 1 y | 37 762 | 7.80 MB | 0.2 ms | 84 ms | 132 ms | 226 ms | 14 MB |
| 2 y | 71 472 | 15.1 MB | 0.4 ms | 184 ms | 260 ms | 461 ms | 27 MB |

Reading: `grow` itself is negligible (the active-tips cache works). **The only
costs that grow with age are the full-body rewrite and the full-body render,
both O(N) per tick per guild, with N unbounded over a plant's life.** At about
a dozen guilds that is not a problem today: about 3.7 s of CPU per hour at
age 1 year. It is a problem for `/plant` once the render approaches Discord's
3 s acknowledgement window on a slower VPS (F-P1). Compact JSON separators
save 9.5 % of the bytes and no time, which is not worth a change.

### 3.4 Production sizes (2026-10-20, aggregate only)

Collected read-only from a consistent online-backup copy in the container's
RAM (`/dev/shm`). The copy was deleted afterwards; no identifiers left the
server. Production: Python 3.11.16, AMD EPYC-Genoa, 8 vCPU, 15 GiB RAM.

| Guild # | Ticks (age) | Generation | Nodes | Blob | Notes |
|---|---|---|---|---|---|
| 5 | 1713 (71 d) | 1 | 11,888 | 2.20 MB | largest |
| 12 | 1912 (80 d) | 1 | 4,014 | 0.76 MB | 230 dead, **0 tips** |
| 4 | 469 (20 d) | 1 | 2,351 | 0.44 MB | |
| 9 | 368 (15 d) | 1 | 1,385 | 0.26 MB | |
| 15 / 16 | 99 / 66 | 1 | 231 / 137 | 42 / 26 KB | |
| 2 | 315 (13 d) | 1 | 5 | 1 KB | 3 dead, **0 tips** |
| 1, 3, 6, 7, 8, 10, 11, 13, 14 | 30–1979 | 1–6 | 1 | < 0.4 KB | dormant germ, moisture ≤ 0.11; #1, 3, 8, 10, 13 unreachable |

Every body passed the I4 structural check, and none carries an epiphyte yet.
The bench therefore sizes its synthetic plants after this distribution.

## 4. Findings

Severity: **H** high, **M** medium, **L** low. Impact estimates are for the
current ~12 guilds.

### 4.1 Correctness / data safety

| ID | Sev | Where | Finding |
|---|---|---|---|
| F-D1 | **M** | `bot.py:2435-2447`, `Dockerfile` CMD, `docker-compose.yml` | SIGTERM is ignored (PID 1, no handler), so every deploy ends in a SIGKILL after 10 s. `close()` never runs, the scheduler is never stopped, connections are never closed. Committed data is safe; the graceful path is untested dead code. |
| F-D2 | **M** | `bot.py:1603-1613`, `storage.py` clear_* | Rebirth is 5 separate commits (store successor, then clear 3 presence tables and the rings). A kill between them leaves a successor carrying its predecessor's presence and **rings**, which breaks the Phase 19 invariant ("no trunk contains a year it did not exist in"). The window is milliseconds, once per death. |
| F-D3 | L | `bot.py:1637-1657` | Year tick committed before the grown structure; a kill between them counts a tick whose growth step is lost. Negligible effect on ring statistics. |
| F-D4 | **M** (ops) | `DEPLOY.md:43-45` | The "restic backup of `./data`" copies a live WAL database file by file. The snapshot of `epiphyte.db` and `-wal` can come from different instants, and a restore can be inconsistent or lose the last WAL frames. Needs `sqlite3 .backup` / `VACUUM INTO` before the snapshot. |
| F-D5 | **M** | `storage.py:275-293` | One undeserializable `structure` blob aborts `load_all` for **all** guilds → crash loop. Naively skipping the row would be worse: the guild then looks plant-less, and `/epiphyte-channel` would germinate over (upsert) the unreadable row. A safe fix needs a quarantine set (see plan item 5). |
| F-D6 | L | `bot.py:780-791` | Once SIGTERM is handled, `close()` closes connections while a tick or a write may still be running in a worker thread (`scheduler.shutdown(wait=False)`, no lock taken). SQLite won't corrupt, but the in-flight write fails noisily. Must be fixed together with F-D1. |
| F-D7 | L | `bot.py:2026-2034`, `2086-2094` | Living message and re-anchor render `state.moisture` **undecayed** (up to ~1 h stale), while `/plant` decays it to now. The two surfaces can show slightly different plants. |
| F-D8 | L | transitive deps | Only top-level pins. A rebuild months later can pull different `aiohttp`/`yarl`/etc. This is the most likely way for "rebuild & restart" to break without any code change. |

### 4.2 Performance

| ID | Sev | Where | Finding |
|---|---|---|---|
| F-P1 | **M** (grows with age) | `bot.py:2211-2244` | `/plant` renders (31–460 ms locally, more on the VPS, linear in age) and may `fetch_channel` **before** acknowledging the interaction. No `defer()`. Past roughly 3 s, users get "This interaction failed". Fix: defer (ephemeral, "thinking") first. |
| F-P2 | L | per tick | Full JSON rewrite per guild per hour (≈ 8 MB at 1 y ⇒ ≈ 2.2 GB/day of WAL writes for 12 one-year-old plants), plus `serialize` holding the GIL in the worker thread (≈ 84 ms). Real fix = incremental node storage = **format change**; not proposed now (see §7). |
| F-P3 | L | render | O(N) render per tick and per `/plant`. A future option is caching the immutable dead-wood layer; not justified at today's sizes. |
| F-P4 | L | `bot.py:768-777` | Interval scheduler starts its first run one full interval after startup. Every deploy delays the next growth step by up to 1 h, and the tick phase drifts with every restart. Aligning ticks to the wall-clock hour makes restarts lose at most the downtime itself. |
| F-P5 | — | startup | Loading is ≈ 130 ms per one-year plant; one global `tree.sync()` per start. Nothing worth optimising. |

### 4.3 Code quality

| ID | Sev | Where | Finding |
|---|---|---|---|
| F-Q1 | M | `bot.py:1007-1147`, `1246-1366` | Author, reactor and voice presence repeat the same decay → water → persist and decay → prune → breadth loops three times (≈ 200 lines). The decay/prune computation lives in the adapter, which `CLAUDE.md` lists as an anti-pattern ("Berechnung in bot.py verstecken"). |
| F-Q2 | L | `bot.py:1207-1242` | Thread aggregation (group by thread, min/max spans, qualify) is pure computation sitting in `bot.py`. |
| F-Q3 | L | `bot.py:203-210`, `storage.py:147-149` | Comments still describe the "one shared, process-wide database lock" that #11 removed. |
| F-Q4 | L | `bot.py:507`, `2288` | View timeouts are the literal `180` next to the named `PLANT_VIEW_TIMEOUT_SECONDS`. |
| F-Q5 | L | `structure.py:1685`, `1729` | `serialize -> dict` / `deserialize(data: dict)` are untyped at the most important boundary. No type checker runs at all. |
| F-Q6 | M | `.venv` 3.14 vs image 3.11 | Tests run on a newer interpreter than production, so 3.12+ syntax or stdlib use would pass locally and fail in the container. Ruff/mypy need `target-version = py311`. |
| F-Q7 | L | ruff | Baseline: 3 × `UP017` (`datetime.timezone.utc` → `datetime.UTC`), nothing else with default rules. No config file. |
| F-Q8 | — | docstrings | House style is long reST-flavoured prose with `:func:` roles and rationale. It is thorough and consistent, just not NumPy-style. See Q3. |

### 4.4 UX

| ID | Sev | Where | Finding |
|---|---|---|---|
| F-U1 | M | `bot.py:2253-2275`, no `tree.on_error` | Any non-cooldown error in `/plant`, and any error in the other two commands, leaves the interaction unanswered → bare "This interaction failed". |
| F-U2 | M | `bot.py:2395-2414` | `/epiphyte-channel` confirms "The plant now lives in #x" before knowing whether the bot can post there. Without Send Messages / Embed Links / Attach Files, nothing ever appears. |
| F-U3 | L | `bot.py:1997-2001` | The unreachable-channel hint always blames **Send Messages**, while a missing Embed Links or Attach Files permission causes the same `Forbidden`. It can be derived precisely from `channel.permissions_for(guild.me)`. |
| F-U4 | L | living message, `/plant` | The image has no alt text (`discord.File(description=…)`). The plant's words carry the state, but the picture itself is invisible to screen readers. |
| F-U5 | L | client | No explicit `allowed_mentions`. No user text is ever echoed today, so there is no current risk; `AllowedMentions.none()` as a default is cheap defence in depth (channel mentions still render). |

What is already good and should **not** be redesigned: the voice/presentation
split, the deterministic and tick-stable text, the ephemeral/public split
(living message public, everything else ephemeral), and the plain register of
operational messages.

## 5. Plan (approved order)

Legend: **[FMT]** touches the persistence format, **[IF]** visible change to
an existing command, **[OPS]** Docker/Compose/deploy. Nothing below is [FMT]
except §9, which is held back for separate approval. Every commit keeps the
full suite green, including the round-trip and schema-snapshot tests, under
**both** the local 3.14 venv and the production interpreter (`python:3.11-slim`
container, see 1.6). Rollback for everything in §5 is a plain checkout of
`01ac108` plus rebuild, because the on-disk format does not change.

### Phase 1 — safety net (no behaviour change)

1.1 **Fixtures**, built by a checked-in script with fake IDs:
    (a) a pre-Phase-8 `plant_state` without `generation`/`dead_ticks`/
    `channel_unreachable_since`, (b) the current schema with every table
    populated, (c) legacy blobs without `axis_angle`/`stats`/`bloom_intensity`/
    `epiphyte`, (d) a mid-bloom plant carrying an epiphyte, (e) one guild with an
    undeserialisable blob next to healthy guilds (used by 2.2).
1.2 **Characterisation and round-trip tests**: fixture → `load_all*` → expected
    observable state → `save` → reload → equal. A **schema snapshot test**
    (`PRAGMA table_info` of every table plus the blob's key set, compared with
    a committed snapshot) fails on any accidental format change. That the
    previous version can read the result follows from the unchanged snapshot,
    and I check it once explicitly by loading the new fixtures with `01ac108`
    in a temporary worktree.
1.3 **Property tests** (Hypothesis, dev-only): I1–I3, I5–I8, I10.
1.4 **Tooling** (dev-only, never in the image): `pyproject.toml` with ruff
    (`target-version = "py311"`) and mypy (`python_version = "3.11"`,
    strict-leaning); `mypy` and `hypothesis` go into `requirements-dev.txt`.
    The baseline is reported as-is and not fixed in the same commit.
1.5 **Bench harness** (`bench/`, not collected by pytest):
    - cost by plant age;
    - `/plant` latency p50/p95 with a mocked `Interaction`;
    - **event-loop lag while a render runs in `to_thread`** (feeds 2.6);
    - writes and API calls per message, per tick and per `/plant`;
    - RSS for 12 plants of mixed ages.
    Baseline numbers are recorded in this file.
1.6 **Lock file and Python 3.11**:
    - `requirements.lock` comes from `pip freeze` **inside the running
      production image**, not from a fresh resolution. The owner supplies that
      output.
    - The Dockerfile installs from the lock once it exists; that change is
      [OPS] and lands in Phase 2 next to the DEPLOY.md changes.
    - Tests run in a throwaway `python:3.11-slim` container with the repo
      mounted read-only and `requirements.lock` + dev deps installed.

### Phase 2 — data safety first, then refactor

In the owner's risk order:

2.1 **Consistent backup + restore test** (F-D4) [OPS]:
    - A small `backup.py` (stdlib only) copies the live database with
      `sqlite3.Connection.backup()` into `data/backup/epiphyte.db`. It writes
      to a temp file in the same directory, `fsync`s, `os.replace`s, and runs
      `PRAGMA integrity_check` on the result.
    - It runs inside the container (`docker compose exec epiphyte python
      /app/backup.py`), so host and container never write the same WAL.
    - `DEPLOY.md`: the restic job runs this as a pre-hook and backs up **only
      `data/backup/`**, excluding `epiphyte.db`, `-wal` and `-shm`. A
      pre-deploy step takes the same backup. Restore procedure: stop the
      container, copy the backup over `epiphyte.db`, delete the stale
      `-wal`/`-shm`, start.
    - Tests:
      - backup taken while a second connection is mid-write (uncheckpointed
        WAL frames present) → copy passes `integrity_check`, and `load_all*`
        on the copy equals the source;
      - a full restore round trip: restore → `Storage` opens → identical
        state.
2.2 **Per-guild quarantine of unreadable state** (F-D5):
    - `Storage.load_all` returns the loadable states plus the set of guild IDs
      whose row failed to deserialize. Failures are JSON errors, missing keys,
      bad enum values, and violated structural invariants I4 (`id == index`,
      `parent_id < id`, recursively for the epiphyte).
    - Each quarantined guild is logged once, with the guild ID and the
      exception type, never the blob.
    - A quarantined guild is not loaded and gets no ticks or waterings. Its row
      stays byte-identical, because no code path writes it:
      `germinate_plant`/`_store` refuse quarantined IDs as defence in depth.
    - `/epiphyte-channel` refuses with a plain message ("This server's plant
      could not be loaded… nothing has been changed or deleted; the
      maintainer has been notified in the logs"). `/plant` shows the same
      text instead of the misleading "No channel set yet".
    - All other guilds start normally.
    - Tests: fixture 1.1(e) → healthy guilds loaded, corrupt guild quarantined;
      bytes of the corrupt row unchanged after a simulated tick, a watering and
      an `/epiphyte-channel` attempt; both refusals are asserted.
    - Because I4 validation is stricter than today's load, before deploying I
      hand the owner a read-only script that runs the exact validation against
      a **backup copy** of production, so no live guild can be quarantined by
      surprise.
2.3 **Atomic rebirth and tick writes** (F-D2, F-D3): `Storage.rebirth(state)`
    writes the successor and clears the four tables in **one** transaction, and
    the year tick and the structure save of a tick share one transaction. Same
    rows and columns. Tests use a connection wrapper that raises between the
    statements, proving nothing is half-applied.
2.4 **Graceful SIGTERM** (F-D1, F-D6):
    - `main()` runs the client under `asyncio.run` with
      `loop.add_signal_handler(SIGTERM/SIGINT)` → `client.close()`.
    - `close()` pauses the scheduler, awaits the in-flight tick, takes each
      per-guild DB lock before closing that connection, and finishes with
      `PRAGMA wal_checkpoint(TRUNCATE)`.
    - Verified by a subprocess test that SIGTERMs a bot with a mocked Discord
      layer (clean exit < 10 s, state identical after restart), plus a SIGKILL
      mid-write test (state is the last committed one).
    - Compose `stop_grace_period` only if measurement says it is needed.
2.5 **Command error handling** (F-U1): one `tree.on_error` that logs details
    (guild ID only) and answers with a plain, actionable ephemeral message
    while the interaction is still open. The cooldown wording is unchanged.
2.6 **`/plant` defers first** (F-P1) [IF, minor: a brief "thinking…"]:
    - `defer(ephemeral=True, thinking=True)`, then render and `followup.send`.
    - Then measure with 1.5 how much the in-thread render (GIL-bound Python
      drawing loop) delays other events. If the p95 loop lag during a render of
      a 1-year plant exceeds ~50 ms, the render moves to a single-worker
      `ProcessPoolExecutor` (stdlib, no new dependency). The input passed to
      the worker is the serialized blob, already produced per tick, so the
      cost of pickling is measured too.
    - Otherwise the render stays in `to_thread`, and the report says so with
      the numbers.
2.7 **Quiet `Forbidden` handling** (Q6 follow-up): the living-message I/O logs
    **one** warning per guild on the transition reachable → unreachable
    (already derivable from `channel_unreachable_since` becoming set) and one
    info line on recovery. Nothing per tick. Test: 24 failing ticks → exactly
    one log record.
2.8 **Pure presence ledger** (F-Q1, F-Q2): decay/prune and thread aggregation
    move into pure functions in `structure.py`; `bot.py` keeps thin calls.
    Pinned by the Phase-1 characterisation tests.
2.9 **Hygiene**: stale lock comments (F-Q3), named view timeouts (F-Q4), a
    `TypedDict` for the blob (F-Q5), the 3 ruff fixes (F-Q7), the living
    message rendered from decayed moisture (F-D7), and Dockerfile installs
    from `requirements.lock` (1.6).
2.10 **Wall-clock-aligned tick (Q5) — skipped.** The owner's condition is a
    tick index derived from a persisted timestamp, with no double or skipped
    tick and no format change. No such timestamp exists:
    - `plant_state.last_update` is also rewritten by every watering;
    - `yearly_ring.ticks` counts observed ticks, not elapsed hours;
    - `step_count` carries no time at all.
    Persisting a last-tick timestamp would be a new column, i.e. [FMT], which
    the condition excludes. The interval scheduler stays as it is.

### Phase 3 — UX (no command semantics change)

3.1 **Permission-aware binding** (Q6: bind and warn):
    - `/epiphyte-channel` checks `channel.permissions_for(guild.me)` for View
      Channel, Send Messages, Embed Links and Attach Files.
    - It binds regardless, and names exactly the missing permission(s) in its
      reply.
    - The `/plant` trouble hint is derived the same way (fixes F-U3).
    - Logging follows 2.7.
3.2 **Alt text** (F-U4): `presentation.alt_text(plant, moisture, rings)`, a
    pure function giving one plain sentence (stage words, size class,
    milestones, no numbers, so it stays tick-stable), passed as
    `discord.File(description=…)` on every surface.
3.3 **`allowed_mentions=AllowedMentions.none()`** on the client (F-U5).

Before/after examples are shown for every changed user-visible string.

### Phase 4 — verification and handover

As specified: full re-run on 3.11 and 3.14, linters, mypy, benches with an
honest before/after table, a simulated restart from an old-format fixture, a
SIGKILL-mid-write test, and `docs/refactor-report.md` with deploy and rollback
steps.

## 6. Section 6.1 — dropped

Decided (Q1): `CLAUDE.md` wins. No per-guild settings, no new command, no
progress bars or emoji stages. The accessibility intent is served by 3.2 for
every guild.

## 7. Deliberately not touched (with reason)

* **Incremental node storage / render caching** (F-P2, F-P3): the only real
  O(N) costs, but harmless at today's ages and a format change. Revisit when
  the VPS render of the oldest plant exceeds about 1 s.
* **Compact JSON**: −9.5 % bytes, ±0 ms.
* **`slots=True` on `Node`**: ≈ 14 MB per one-year plant is fine.
* **Skipping unchanged message edits**: moisture changes the palette
  continuously, so the bytes almost never repeat.
* **Deleting state when a guild removes the bot**: contradicts the documented
  "Persistence & Permanence" promise.
* **i18n module**: speech is centralised in `voice.py`, fields in
  `presentation.py`. The remaining dozen operational strings in `bot.py` are
  noted in the report, not moved (razor).
* **Splitting `bot.py`**; **mass docstring conversion** (Q3: house style kept,
  NumPy sections only for new or substantially changed code).
* **Wall-clock tick** (2.10).

## 8. Decisions (round 1)

| Q | Decision |
|---|---|
| Q1 | 6.1 dropped; alt text kept; no progress bars or emoji stages |
| Q2 | Document storage and retention (§2.1); HMAC designed in §9, **not implemented** |
| Q3 | mypy + hypothesis dev-only; house docstring style, NumPy sections only for new or substantially changed code |
| Q4 | Owner sends the production query result and the CPU model; synthetic data meanwhile |
| Q5 | Only if idempotent without a format change → not possible, skipped (2.10) |
| Q6 | Bind and warn with the exact permission; `Forbidden` logged once per guild (2.7, 3.1) |
| Q7 | DEPLOY.md changes OK; lock from the production image's `pip freeze`; tests under 3.11 |
| Q8 | Owner commits `CLAUDE.md` first; `bot-listing-final.md` never touched; branch created only on the owner's signal |

**Still needed from the owner:** the production query result and the CPU
model (Q4), the `pip freeze` output from the running production container
(1.6), and the go-ahead that `CLAUDE.md` is committed.

## 9. Pseudonymised user keys — design only, last step, separate approval [FMT]

**Goal.** No raw Discord user ID at rest. The anti-farming logic only ever
compares IDs for equality within one guild, so a keyed pseudonym preserves
every behaviour.

**Construction.**
`pid = int.from_bytes(HMAC-SHA256(K, b"epiphyte-uid-v1" ‖ be64(guild_id) ‖ be64(user_id))[:8], "big") >> 1`

* 63 bits, so it fits the existing `INTEGER` columns. The schema is unchanged.
* The guild in the input means the same person gets unrelated pseudonyms in
  different guilds, so pseudonyms cannot be joined across guilds.
* A collision merges two people's presence. The probability is about
  n²/2⁶⁴, which is negligible for any realistic guild.
* Without K, a dictionary attack is infeasible even though Discord IDs are
  enumerable snowflakes. That is the reason for a keyed MAC instead of a plain
  hash.
* In-memory windows and voice sessions keep raw IDs. They never reach the
  disk.

**Key handling.**

* K is 32 random bytes from `secrets.token_bytes`.
* It is stored **neither in the DB nor anywhere restic backs up**: a root-only
  host file outside the project directory, e.g.
  `/etc/epiphyte/uid_key` (mode 0400), mounted read-only into the container as
  a Compose `secret` and read at startup from `/run/secrets/uid_key`.
* The path is explicitly excluded from restic. One offline copy goes into the
  owner's password manager.
* If the key file is missing, the bot refuses to start (fail closed) rather
  than silently writing raw IDs.
* **Losing K is benign by design.** Old pseudonyms just stop matching, so
  presence for current members starts afresh and old rows age out within
  ≈ 47 days (§2.1). It costs some breadth and root readings for a few weeks,
  and no data.
* Rotation works the same way: a new K is an intentional "lose K".

**Transition — options compared.**

| Option | Mechanism | Effect on plants | Verdict |
|---|---|---|---|
| A. Rehash in place | One transaction: `UPDATE` every user-keyed row to `pid(guild, id)`, then set a marker row `id_scheme = 1` (new single-row table, idempotent: it runs only when the marker is absent). Automatic `backup.py` copy before migrating. | None. Readings are identical before and after. | **Recommended** |
| B. Age-out | New writes pseudonymised, old raw rows left to decay | A person counts twice (raw + pid) for up to ≈ 47 days, which inflates breadth, warmth and roots and temporarily breaks the anti-farming guarantee | Rejected |
| C. Wipe at switch | Clear the three presence tables and `thread_activity` | Every plant loses its breadth, warmth, roots and thread depth for weeks: a visible, unearned drought of signal | Rejected |

**Rollback behaviour.**

* The previous version runs unmodified on a migrated DB: the columns are
  still integers, and it treats IDs as opaque.
* It would, however, write **raw** IDs for new events next to the pseudonyms,
  which brings back option B's double counting until the rows decay.
* Therefore:
  - a rollback within hours restores the pre-migration backup (losing only
    presence earned since);
  - a rollback after that accepts the temporary double counting, or re-runs
    the migration after rolling forward again. The old code never matches,
    and so never updates, a pseudonymised row. That makes the rows whose
    `last_seen` is later than the rollback time (recorded by the operator in
    the deploy log) exactly the raw ones. The repair migration re-applies A to
    those rows only. Where the pseudonym already exists, it merges the two by
    keeping the larger decayed weight, which never exceeds what a single
    person could have earned.
* The migration is one-way by design: raw IDs cannot be recovered from
  pseudonyms, which is the point.

**Tests (when approved):**

* pseudonym determinism and per-guild separation;
* the migration is idempotent;
* readings are identical before and after migration on fixture 1.1(b);
* the bot fails closed when the key is missing;
* the old version (`01ac108`) loads a migrated DB.
