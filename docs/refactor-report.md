# Refactor report — performance, code quality & UX pass

Branch `refactor/quality-pass`, based on `01ac108` (the production version),
2026-10-20 to 2026-10-21. The branch is pushed (not merged, no pull request);
nothing is deployed. The plan and its approvals are in
[`refactor-plan.md`](refactor-plan.md).

## Open questions (read first)

Full list with alternatives in [`open-questions.md`](open-questions.md). In short:

1. **Kernel finding, no change made:** two production plants have living wood
   but no growing tips left, and under the current rules they can never grow
   again. Resprouting would be a mechanics change and needs its own phase.
2. **HMAC pseudonymisation** is designed (plan §9) and awaits approval.
3. **`CLAUDE.md` and README** were not edited. Both are now behind the code
   (new ops files, quarantine, alt text).
4. **The restic job itself** must be switched to `data/backup/` on the server
   (see "Deploy").
5. Conservative defaults that were taken: backup copies are written `0600`,
   Compose is unchanged, and the base image tag is still floating.
6. **Follow-ups from the independent reviews** (not done, deliberately): type
   and finite-number checks in `structure.validate` (Q-T1), and a quarantine
   guard inside `Storage` itself. Everything else from the three review rounds
   is fixed, documented (R5, N3), analysed and deliberately left as is (R6), or
   was checked and turned out not to exist (the round-3 side finding).

## What changed, and why

Commits, in the approved risk order:

| Area | Change | Why |
|---|---|---|
| Safety net | SQL fixtures generated with the `01ac108` code (Phase-7 table, full current schema, corrupt rows), schema/body-key snapshot, byte-identical round-trip test, digests of whole lives and their pixels, Hypothesis properties for the invariants I1–I10 | Pins the persisted format and the kernel before anything moves |
| Tooling | `pyproject.toml` (ruff + mypy against Python 3.11), dev-only `mypy`/`hypothesis`, `requirements.lock` = `pip freeze` of the running production image, `scripts/test-py311.sh` | Tests and lint now run against the production interpreter and dependency set |
| Backup | `backup.py`: online backup API → temp file → `integrity_check` → fsync → atomic rename; `DEPLOY.md` points restic at the copy only and documents restore and a pre-deploy backup | A file-level copy of a live WAL database can be inconsistent (F-D4) |
| Quarantine | `storage.decode_structure` validates each body (JSON, keys, enums, and the tree invariants via the new `structure.validate`); `load_all_states` sets unreadable guilds aside; the bot logs them once, never writes them, and both commands refuse with a plain message; `scripts/check_states.py` | One corrupt row used to crash-loop the whole bot (F-D5), and naively skipping it would have let `/epiphyte-channel` germinate over it |
| Atomic writes | **At storage level:** `Storage.rebirth` (successor + 4 table wipes) and `Storage.save_tick` (body + year record) each run as **one** transaction. **At bot level** the first version still applied memory before the write; the independent review found that a *failing* write then left memory a generation ahead and the successor ended up with its predecessor's rings (D1). Fixed: a rebirth is written to disk first and applied in memory only after it committed, and a failed tick write rolls the year record back (see "Review fixes") | A crash or a failed write mid-rebirth could leave a successor carrying its predecessor's rings (F-D2, F-D3, D1) |
| Shutdown | `main()` runs its own event loop (no unbounded executor wait) with SIGTERM/SIGINT handlers. `close()` marks shutdown, stops the scheduler, waits for an in-flight tick (which stops after its current guild), closes each guild connection under its lock and checkpoints the WAL, and only then closes the gateway. Every phase is a deadline from the moment the signal is received: tick 2.0 s, close 4.5 s, the final checkpoint's bounded wait for other readers 0.5 s, HTTP session 5.5 s, process exit 6.0 s. The exit status says how it went: 0 only if the database was closed, its checkpoint did not fail and nothing unexpected was raised after the signal (see "Review fixes", rounds 2 and 3) | Python is PID 1 in the container and discord.py installs no signal handler, so every `docker stop` ended in SIGKILL after 10 s (F-D1, F-D6) |
| Errors | A tree-wide `on_command_error` logs (command, guild id, traceback) and answers in plain words. `/plant`'s own handler keeps only the cooldown reply | Failures used to leave a bare "This interaction failed" (F-U1) |
| `/plant` | `defer(ephemeral, thinking)` before rendering; the snapshot arrives as a follow-up. The render stays in a thread because measured loop lag is below the 50 ms threshold | Render time grows with the body; acknowledging first can never miss Discord's 3 s window (F-P1) |
| Quiet failures | An undeliverable living message logs once per outage, plus one line on recovery | No per-tick log spam (Q6) |
| Pure logic | `structure.credit_presence`, `decay_presence` and `thread_census` replace three copies of the inline arithmetic in `bot.py`; Hypothesis checks each against the code it replaced | Computation belongs in the pure modules (`CLAUDE.md` anti-pattern), and it removed duplication (F-Q1, F-Q2) |
| Hygiene | `TypedDict`s for the stored body; one named `VIEW_TIMEOUT_SECONDS`; stale lock comments fixed; `contextlib.suppress`; `zip(strict=True)` where lengths are equal by construction (not in the hot colour lerp, see below); `Image.Resampling.LANCZOS`; Dockerfile installs `requirements.lock`; every surface renders moisture decayed to *now* | F-Q3–F-Q7, F-D7, F-D8 |
| UX | `/epiphyte-channel` binds anyway but names exactly the missing channel permission(s); `/plant`'s trouble hint is derived the same way; alt text on every picture (`presentation.alt_text`); `AllowedMentions.none()` | F-U2–F-U5 (Q6: bind and warn) |
| Verification | Two real process lifetimes on old fixtures with an idle third between them, SIGTERM each time; the `01ac108` `storage.py` (checked out from git) reads what this version writes; a SIGKILL mid-commit test; `scripts/verify-sigterm-pid1.sh` | Phase 4 |

**My own regression, caught and fixed.** The lint cleanup's
`zip(..., strict=True)` in `render._lerp_color`, which runs once per drawn
segment, made every render about 4 % slower: roughly 3 ms on the largest
production body, measured interleaved against `01ac108`. It is a plain `zip`
again, with the reason written next to it (commit `cbb4df5`).

## Review fixes, round 1 (12 commits)

The first independent read-only review of this branch (reported in the
working session, not checked in) found two medium issues and several small
ones. It was handled in **12** fix commits (`70522c6` … `8580203`; an earlier
summary said 13, which miscounted by including the preceding docs commit).
Each fix below had its test written first and seen failing. The S1 numbers in
this table were superseded in round 2:

| Finding | Fix |
|---|---|
| **D1** — a failing `storage.rebirth` left memory a generation ahead of disk; the next save persisted a successor with its predecessor's crowd and rings | The rebirth is written to disk first and applied in memory only after it committed. The step holds the message lock (no re-anchor/refresh/rebind can write the dead plant back) and the rebirth lock (presence events wait and join the successor's crowd). A watering landing during the write is folded into the successor. On failure nothing changes anywhere and the next tick retries. *Chosen over "restore a memory snapshot on failure":* writes from other paths, queued behind the guild's DB lock on top of the successor, could not be undone by a restore. |
| D1, tick | A failed `save_tick` used to leave the tick counted in the in-memory year record; that record is now put back. The grown state stays in memory, as with any failed save, because the next whole-row write catches the disk up. |
| **S1** — the gateway close could hold shutdown up to 30 s, past Docker's SIGKILL, before the database was closed | New order: mark shutdown, stop the scheduler, wait for the tick, close the database and checkpoint, then close the gateway, under a deadline. `_serve` no longer uses `async with client`, whose exit waited on discord.py's own closing task. *(Round 1 used an 8 s close deadline plus a 1 s gateway wait on top: 9.05 s end to end. Replaced in round 2 by one budget ending at 6 s.)* |
| S2 — SIGTERM during startup ended in a traceback, and could start the scheduler on a closed database | The startup failure is caught deliberately and logged; `setup_hook` does not start the scheduler once shutdown has begun. |
| S3 — writes arriving after the database was detached were dropped silently | One warning per guild (`_note_dropped_write`). |
| B1 — `backup.py` / `check_states.py` | The source connection is closed if the target cannot be opened; stale `.epiphyte.db.*.tmp` files older than an hour are removed; read-only URIs come from `Path.resolve().as_uri()`; restic excludes `*.tmp`. |
| Test quality | `test_presence.py` compares against outputs recorded from `01ac108`'s own bot methods (`tests/fixtures/record_presence_reference.py`, checked-in JSON) instead of self-written references; the restart test runs a real idle process between its two reads; the quarantine log test uses a sentinel inside the corrupt bodies (mutation-checked); the digest tests document that they pin current behaviour and break on Pillow/zlib upgrades; the shutdown tests drive the real `metabolic_tick` and a 30 s gateway. |

## Review fixes, round 2 (R1–R9)

A second independent review of the round-1 fixes found one pre-deploy issue
(R1) and eight smaller points. Every fix has its own commit, and its test was
written first and seen failing, except where the table says otherwise.

| # | Severity | Decision | What was done |
|---|---|---|---|
| **R1** | Medium | **Fixed** | One shutdown budget from the start of `close()` instead of an 8 s close deadline *plus* a 1 s gateway wait (9.05 s measured). Phases nest: tick 2.0 s, close 4.5 s, HTTP session 5.0 s, gateway task 5.0 s, exit 6.0 s. `main()` runs its own loop because `asyncio.run` waits for the default executor without a timeout on 3.11; blocking calls run on a named executor that is shut down with `wait=False, cancel_futures=True`, and busy worker threads are joined only until 6 s, then the process leaves with `os._exit(0)`, after the database is closed. *(Round 3: the budget now starts when the signal is received, a blocked checkpoint is bounded (M1), and `os._exit` carries the real exit status (N1).)* |
| **R9** | Info | **Fixed** (test) | `tests/test_shutdown_e2e.py`: real `bot.main()` in a subprocess, a websocket whose `close()` hangs, a slow `advance_life` in the real `metabolic_tick`, and (in one of two cases) a 20 s render in flight. Asserts exit 0, ≤ 7 s from SIGTERM, database closed before the gateway close, no WAL left, no unclosed session. Failed before R1 (killed at 15 s). |
| **R2** | Low | **Fixed** | When the deadline cuts off discord.py's close, `close()` closes the HTTP session itself (0.5 s, reserved in the budget). The end-to-end case *without* a busy render is the one that shows the leak: with a busy worker the process leaves via `os._exit`, and no finalizer runs to report it. |
| **R3** | Low | **Fixed** | After the signal, only `discord.HTTPException`, `aiohttp.ClientError` and aiohttp's `RuntimeError("Session is closed")` (verified in aiohttp 3.14.1 and 3.14.3) are swallowed, logged with `exc_info`. Anything else re-raises. Subprocess tests: those three exit 0; `ValueError`, `KeyError` and an unrelated `RuntimeError` exit non-zero (failed before); an invalid token and an unopenable database exit non-zero with a traceback. *(Round 3, N2: narrowed to the two shapes actually measured; `discord.HTTPException` and other `aiohttp.ClientError`s after the signal now exit 1.)* |
| **R4** | Low | **Fixed** | A watering during the rebirth write is adopted when the in-memory state object changed (identity), not when its timestamp is later; a clock step backwards no longer drops it from memory while the disk keeps it. |
| **R8** | Info | **Fixed** (test) | New test: a watering during a rebirth write that *fails*; memory and disk must agree, and the retry carries the watering into the successor. Run in a temporary worktree at `53cfd0c` (the commit before D1) it fails, so it proves D1. The older success-case test also passed there; it is now labelled a guard. A second new test covers the clock stepping back. |
| **R7** | Low | **Fixed** | Temp cleanup matches this script's own names for any destination (`.<name>.<8 mkstemp chars>.tmp`, plus `-journal`/`-wal`/`-shm`) with a regular expression on the listing; names never enter a glob, so `glob.escape` is unnecessary and look-alikes are never touched (the old glob over-matched). Files that cannot be removed are reported and skipped; an `OSError` from the final rename is a `BackupError`, exit 1. `DEPLOY.md` excludes `*.tmp*`. |
| **R5** | Low | **Documented** | Lock-order map as a comment at the lock helpers; the accepted wait (one guild's presence writers may wait for one message edit during that guild's rebirth) is in `_store_rebirth`'s docstring. No cycle; no code change. |
| **R6** | Low | **Analysed, not changed** | Rolling the year record back on `CancelledError` too would be wrong: the worker thread is not stopped and commits, so memory and disk already agree. A test with an injected cancellation pins that; widened to `BaseException`, the rollback made it fail (memory one tick behind). The remaining case (thread fails after cancellation) only arises while the process ends; the disk is authoritative at the next start. Reasoning is in a comment at the `except`. |

## Review fixes, round 3 (M1, N1–N6)

A third independent review of the round-2 shutdown, exit and rebirth code found
one medium issue (M1), six low ones and a side finding. Every fix has its own
commit, except N1 and N2, which share one, and its test was written first and
seen failing, except where the table says otherwise. R4 (identity adoption)
was reviewed again without findings.

| # | Severity | Decision | What was done |
|---|---|---|---|
| **M1** | Medium | **Fixed** | The final `PRAGMA wal_checkpoint(TRUNCATE)` ran on the event loop with sqlite3's default 5 s busy timeout, which no asyncio deadline can interrupt. A backup or pre-deploy check reading the database at that moment held the shutdown for 5 s, or 9.3 s after a long guild-lock wait (Docker kills at 10 s), and the checkpoint's result was never looked at, so a WAL it left in place went unreported. Now: `busy_timeout` = `SHUTDOWN_CHECKPOINT_BUSY_SECONDS` (0.5 s) before the checkpoint; its `(busy, log, checkpointed)` row is evaluated; busy logs a WARNING with the frame counts (data durable in the WAL), an exception logs the error, and neither logs "cleanly". The budget is anchored where the signal handler runs. Sum of every wait: 4.5 s close deadline + 0.5 s checkpoint that may start just before it + 0.5 s HTTP close = 5.5 s ≤ 6.0 s. Closing a guild connection never checkpoints (the shared one is still open); closing the shared one last checkpoints without any lock wait. Kept synchronous rather than moved to a thread, because the connection is closed on the loop thread right after. Test: real `bot.main()` with an external process holding a read transaction, once at once and once after a 4.2 s guild-lock wait. |
| **N1** | Low | **Fixed** | Exit 0 only if every connection was closed, the final checkpoint did not fail and nothing unexpected was raised after the signal. A *busy* checkpoint still exits 0, with M1's warning. A connection that cannot be closed, a deadline that hits before the database is closed, or a failed checkpoint exits 1, with the reason logged. The shutdown always runs to completion; one connection refusing to close no longer stops the others. The rule is in `main()`'s docstring. |
| **N2** | Low | **Fixed** | Measured with the real discord.py 2.7.1 HTTP client against a local server that never answers, closing it under a request in flight, a request after the close, the command sync and the login, on 3.14.8/aiohttp 3.14.1 and 3.11.15/aiohttp 3.14.3: only `aiohttp.ClientConnectionError("Connector is closed.")` and `RuntimeError("Session is closed")` occur. Those two exact shapes are the expected fallout (exit 0). Anything else after the signal (HTTP 403, 429, 5xx, a DNS failure, a reset connection, a plain bug) completes the shutdown, is logged with its traceback, and exits 1. The measurement is now a test, so a dependency update that changes the shapes fails there. An invalid token still exits non-zero before any shutdown (`LoginFailure` is not an `HTTPException`). |
| **N4** | Low | **Fixed** | `loop.close()` restored the default signal handlers, so a second Ctrl-C while `main()` joined a busy render raised `KeyboardInterrupt` past the bounded exit, and the interpreter then joined the render for as long as it ran (19.9 s in the test). Once a shutdown has begun, SIGTERM and SIGINT are set to `SIG_IGN` before the loop closes; a signal in the instant of the hand-over is caught in `main()`. |
| **N5** | Low | **Fixed** | Tasks that raise something other than `CancelledError` while being cancelled at teardown are logged (WARNING, with traceback and task name) instead of discarded. They do not change the exit status: they are leftovers cancelled after `close()` finished. |
| **N6** | Low | **Fixed** | `setup_hook` now checks for a shutdown right after opening the database and again after the command sync, closes what it opened and does not start the tick. `_close_storage` is idempotent so that close can overlap `close()`'s own: each connection is taken out under its lock and closed exactly once. The sync-returns-after-close test is a guard; it already passed. |
| **N3** | Low | **Documented** | A SIGTERM that arrives before the handler is registered is dropped while Python is PID 1. See `open-questions.md`; no code change. |
| Side finding | — | **Checked: not a defect** | Suspected: a write taking its guild connection before the lock could queue behind `_close_storage` and hit the closed connection. It cannot: at all ten writers the connection and the lock are taken with no `await` in between, and `asyncio.Lock` serves waiters in order. The written test passed before any change, so instead the invariant is documented at `_guild_db_lock` and pinned from both sides; an `await` inserted between capture and lock makes one of the tests fail with exactly the suspected `ProgrammingError`. |

## Persistence: format unchanged, compatible both ways

* No table, column, type or default changed. `tests/fixtures/schema_snapshot.json`
  enforces this.
* Stored bodies are rewritten **byte for byte** identical
  (`test_current_bodies_are_rewritten_byte_for_byte`).
* Phase-7 and `01ac108` databases load and keep working through two real
  restarts (`tests/test_restart.py`).
* **Rollback:** `01ac108`'s own `storage.py` reads the file this version leaves
  behind and sees exactly the same state
  (`test_the_previous_version_reads_what_this_version_writes`).
* Every production body passed the new structural validation on a consistent
  copy taken on 2026-10-20.

## Measured effect

Python 3.11.15 (`python:3.11-slim` with `requirements.lock`, the production
interpreter and dependency set) on the dev machine (AMD Ryzen 7 PRO 8840U).
Production runs on an AMD EPYC-Genoa VPS (8 vCPU, 15 GiB); its absolute speed
was not measured, because nothing beyond the approved read-only commands was
run there. Synthetic bodies are sized after the real production distribution
(16 guilds, largest 11,888 nodes). Raw numbers: `bench/results/*.json`.

| Measurement | Before (`01ac108`) | After | Verdict |
|---|---|---|---|
| `docker stop`, bot as PID 1 (`scripts/verify-sigterm-pid1.sh`) | 10,391–10,469 ms, exit 137 (SIGKILL), WAL left behind | 447 / 460 / 470 ms after round 3, exit 0, no WAL left | **~20× faster, now clean** |
| Worst case end to end: hung gateway, tick in flight, 20 s render in flight (`tests/test_shutdown_e2e.py`) | not bounded (discord.py allows 30 s; the render holds exit for 20 s) | 6.00–6.01 s on 3.11.15 and 3.14.8, exit 0, database closed before the gateway, no WAL, no unclosed session | **4 s of margin to SIGKILL** |
| Same, without a render in flight | — | 4.53–4.55 s on 3.11.15 and 3.14.8 | |
| Another process holds a read transaction during shutdown (`tests/test_shutdown_e2e.py`) | 5 s blocked on the checkpoint at once; 9.3 s after a 4.2 s guild-lock wait (round-2 code) | 0.54–0.56 s at once, 4.75–4.76 s after the lock wait, on 3.11.15 and 3.14.8; warning logged, no "cleanly", nothing lost on reopening | **bounded, and reported** |
| `/plant` time to acknowledge, largest plant (p50 / p95) | 91.6 / 94.0 ms | 0.11 / 0.15 ms | **acknowledged before rendering** |
| `/plant` time to deliver the snapshot (p50 / p95) | 92.1 / 94.5 ms | 91.7 / 94.9 ms | no measurable difference (same render) |
| Metabolic tick, 16 guilds, wall time | 516 ms | 508 ms | no measurable difference |
| Tick: DB write statements / commits | 32 / 32 | 32 / 16 | **half the commits (WAL syncs)** |
| Per message: statements / commits | 3 / 3 | 3 / 3 | unchanged |
| Event-loop lag while a 1-year body renders, 7 alternating runs each, median (range) of each run's p50 / p95 / max | 0.56 (0.19–0.75) / 11.38 (10.39–12.83) / 36.5 (35.1–37.8) ms | 0.56 (0.20–1.21) / 10.83 (10.36–11.21) / 37.1 (34.4–40.7) ms | no measurable difference (see below) |
| Startup `load_all*`, 16 plants | 56 ms | 59 ms | no measurable difference |
| Resident memory after load | 25.2 MB | 25.4 MB | no measurable difference |
| Render at 11,926 / 37,762 / 71,472 nodes | 86 / 295 / 591 ms | 83 / 293 / 579 ms | no measurable difference |
| Serialise at 11,926 / 37,762 nodes | 33 / 109 ms | 33 / 111 ms | no measurable difference |
| Tests (3.14 / 3.11) | 305 / not run | 1,335 / 1,333 + 2 skipped (git-only); 805 of them are the parametrised 01ac108 reference cases | +1,030 |
| ruff (selected rules) / mypy (strict-leaning) | 19 / 3 findings | 0 / 0 | clean |

The `01ac108` commit count was measured by running the new bench harness
against an export of `01ac108`. The PID-1 numbers come from
`scripts/verify-sigterm-pid1.sh 01ac108` and `scripts/verify-sigterm-pid1.sh`.

**Event-loop lag, measured properly.** The first report compared one run of
each version (p50 0.5 → 5.1 ms) and called the difference noise without
showing it. `bench/compare_loop_lag.py` now alternates `01ac108`'s
`render.py` with the current one, 7 runs each, under Python 3.11 (the table
above) and 3.14. On 3.14 the per-run p50 is visibly bimodal for *both*
versions: it sits either near zero or near CPython's 5 ms GIL switch interval
(`01ac108`: median 3.24, range 0.92–5.22 ms; branch: median 5.20, range
0.28–5.21 ms; p95 9.25 vs 10.35, max 35.8 vs 36.8 ms). The earlier
0.5 → 5.1 ms was two draws from that distribution. On 3.11 the medians are
identical. Rendering still happens in a worker thread; there is no reason
to move it to a process.

**What this pass did *not* speed up, deliberately.** The tick, the render and
the serialisation cost the same as before. They are O(body size) and nothing
in production is close to slow: the largest plant renders in ~85 ms. Making
them faster would need an incremental storage format, which is out of scope
without approval.

## Visible changes (before → after)

* **Binding a channel the bot cannot post in.** Before: "🌱 The plant now
  lives in #garden. …", and then nothing ever appeared. After: the same line,
  plus
  > ⚠️ The bot is currently missing **Send Messages** and **Attach Files** in
  > #garden, so the plant won't be visible there until that's fixed. Nothing
  > else needs to be done: it appears on its own once the bot can post there.

  The same warning appears on the first-use prompt and after confirming. The
  binding still happens, as decided under Q6.
* **`/plant` when the living message can't be posted.** Before: "… most likely
  a missing **Send Messages** permission there. Fix that permission, or …".
  After: "… right now because the bot is missing **Embed Links** there. Fix
  that, or run `/epiphyte-channel` again …". The permission named is the exact
  one that is missing; if none visibly is, all four required permissions are
  listed.
* **Any unexpected command failure.** Before: Discord's bare "This interaction
  failed". After:
  > Something went wrong on Epiphyte's side and this command couldn't finish.
  > The plant isn't affected by it and keeps growing on its own. Try again in a
  > minute; if it keeps failing, the details are in the bot's logs for its
  > maintainer.
* **`/plant`.** Discord shows "Epiphyte is thinking…" for the duration of the
  render, then the same snapshot and button as before.
* **A quarantined guild** (should not happen; there was none in production
  data). Both commands reply:
  > This server's plant couldn't be loaded when the bot last started, so it has
  > been set aside exactly as it was instead of risking it. Nothing has been
  > changed or deleted, and no new plant will be started in its place. …
* **Alt text** on the picture (screen readers, and the "ALT" badge on
  desktop). Examples: "An old tree with a broad, dense crown, in healthy green
  leaf. A few blossoms are open." / "A tiny sprout just breaking the soil, pale
  and dry, waiting for water." No numbers, and it changes only when the plant's
  words do.
* **Living message.** It is now drawn from the moisture at the moment of
  drawing rather than the last stored sample. That only shows on a re-anchor
  long after the last message.

## Deploy

Run on the server in `~/projects/epiphyte`, after merging the branch into
`main` and pushing it:

```bash
cd ~/projects/epiphyte
git pull                                   # code only; the running container is untouched

# 1. Consistent pre-deploy backup, taken by the still-running old container.
#    Its image does not contain backup.py yet, so the script goes in over stdin.
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
docker compose exec -T epiphyte python - epiphyte.db "backup/pre-deploy-$STAMP.db" < backup.py

# 2. Pre-deploy quarantine check against that copy (read-only, stdlib only).
docker run --rm -v "$PWD":/app:ro -v "$PWD/data/backup":/check:ro -w /app \
    python:3.11-slim python scripts/check_states.py "/check/pre-deploy-$STAMP.db"
#    Expect: "N plant(s) checked, 0 would be quarantined." and exit status 0.
#    Any QUARANTINE line: stop here and look at that guild before deploying.

# 3. Build and start.
docker compose build
docker compose up -d
docker compose logs --tail=50 epiphyte
#    Expect "Metabolic tick scheduled every 3600 seconds." and no "quarantined".
```

Then switch the restic job as `DEPLOY.md` "Backups" describes: a pre-hook
`docker compose exec -T epiphyte python /app/backup.py`, back up
`data/backup/` only, and exclude the live `epiphyte.db`, `-wal` and `-shm`.

### `scripts/check_states.py`

```text
usage: python scripts/check_states.py [--anonymous] DATABASE_COPY
```

It opens the copy read-only and runs exactly the decoding the bot uses at
startup (`storage.decode_structure`: JSON, required keys, node states, and the
tree invariants of `structure.validate`). It prints one line per stored plant
(`<guild id>: ok (N nodes, generation G)` or `<guild id>: QUARANTINE (<kind>)`)
and exits `1` if any plant would be quarantined, `0` otherwise. `--anonymous`
prints `#1`, `#2`, … instead of guild ids. Point it at a backup copy, never at
the live file.

## Rollback

No data migration in either direction (see "Persistence").

```bash
cd ~/projects/epiphyte
git checkout 01ac108          # or reset main to it and pull
docker compose build
docker compose up -d
```

* The old code reads the current database as-is.
* Restoring data is only needed if something wrote wrong data, which nothing
  in this pass is designed to do. In that case use the pre-deploy copy with
  the restore procedure in `DEPLOY.md` ("Restoring"): stop the container, copy
  the backup over `data/epiphyte.db`, delete the stale `-wal`/`-shm`, start.
* After a rollback, `docker stop` goes back to the old 10 s SIGKILL behaviour.
  That is harmless, because committed data survives it.

## Intentionally left alone

* Growth rules, rendering of the plant itself, the voice pools and the command
  surface (names, options, semantics).
* The persisted format (no new column, table or key), and therefore also the
  wall-clock tick (Q5) and incremental node storage.
* Per-guild display settings (6.1, conflicts with `CLAUDE.md`), progress bars
  and emoji stages.
* A process pool for rendering. Measured loop lag (p95 ≈ 10–15 ms) is below
  the 50 ms threshold.
* Mass docstring conversion; Compose; the base image tag.
* Deleting data of guilds that removed the bot. The documented promise is
  permanence.
* An i18n module. Plant speech is centralised in `voice.py` and frame text in
  `presentation.py`; about a dozen operational strings remain in `bot.py`,
  grouped as module constants where they were touched (`QUARANTINE_MESSAGE`,
  `COMMAND_FAILED_MESSAGE`, `LIVING_MESSAGE_PERMISSIONS`).

## Suggestions for later

* Decide the tipless-plant question (open question 1). It affects 2 of 16
  production plants today.
* HMAC pseudonymisation (plan §9).
* Once the oldest plant's render passes about 1 s (watch
  `bench/bench.py`), consider storing nodes incrementally (append-only
  rows) and caching the immutable dead-wood layer of the render. Both are
  format or architecture changes that need their own plan.
* A small `CLAUDE.md` section for the operational files added here.
* Optionally pin `python:3.11-slim` by digest and bump it deliberately.
