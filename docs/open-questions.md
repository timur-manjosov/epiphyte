# Open questions — quality pass (`refactor/quality-pass`)

Written during the unattended run on 2026-10-20. Wherever a decision would
have needed the owner, the conservative option that keeps data compatible was
taken and is listed here with the alternatives. Nothing here blocks deploying
the branch.

## Needs a decision

1. **Plants that can never grow again (kernel; mechanics, out of scope).**
   Two production plants (guild indices #2 and #12 in the aggregate) still
   have living wood but **zero growing tips**. #12 is 4,014 nodes, 230 of them
   dead, at moisture 0.53. `grow()` only ever extends existing tips, and dieback
   kills the outer frontier first, so a drought that takes every tip but spares
   the wood leaves a plant that cannot put out a new shoot however well it is
   watered. It stays a living monument until a later drought kills it outright
   and a successor germinates. *Taken:* nothing changed (this pass leaves the
   mechanics alone). *Alternatives:* (a) a resprouting rule, e.g. when no active
   tip exists and vitality is healthy, a deterministic bud on a living woody
   frontier node becomes a tip again; this needs its own phase and an update to
   `CLAUDE.md`. (b) Keep it and document it as intended ("a tree that has lost
   every bud waits for the end").
2. **HMAC pseudonymisation** — designed in `refactor-plan.md` §9 and **not
   implemented**, awaiting separate approval.
3. **`CLAUDE.md` is now behind the code.** Its "Zielstruktur" and phase notes
   do not mention `backup.py`, `scripts/`, `bench/`, `pyproject.toml`,
   `requirements.lock`, the quarantine, the shutdown sequence or the alt text.
   It is the owner's contract file, so it was not edited. *Suggested:* one
   short "Betrieb & Qualität" section.
4. **README / `/help`.** Neither mentions the alt text or the permission
   warning. `CLAUDE.md` asks the README to grow with each phase, but this pass
   is not a phase and adds no command or mechanic. *Taken:* unchanged.
   *Alternative:* one README line on accessibility.
5. **GitHub issues.** `CLAUDE.md`'s GitHub workflow asks for one issue per
   finding. This run was told never to push or touch the remote, so none were
   created. The findings are F-* in `refactor-plan.md` §4 and kernel item 1
   above. None has public exploit potential.

## Taken conservatively, reversible

6. **Backup file permissions.** `backup.py` writes its copy with mode `0600`
   (owner = the container's uid 1000), because the database holds Discord user
   IDs. The restic job must therefore run as root or as uid 1000. *Alternative:*
   `0640` with a shared group.
7. **Restic configuration lives outside the repo.** `DEPLOY.md` shows the
   pre-hook and the include/exclude, but the job definition itself has to be
   changed on the server by the owner. Until then the old file-level backup of
   the live WAL files keeps running, with the inconsistency risk described in
   F-D4.
8. **First deploy of this branch.** The running image does not contain
   `backup.py` yet. The pre-deploy backup therefore pipes the script in over
   stdin (`refactor-report.md`, "Deploy"); this was verified against a bare
   `python:3.11-slim`.
9. **Log output changes.** `epiphyte`'s own INFO lines were silently dropped
   before (`discord.Client.run` only configures the `discord` logger) and its
   warnings came out in Python's bare last-resort format. They now share
   discord.py's handler and format. New lines appear at startup, on every
   shutdown, and once per unreachable/reachable transition. All of them carry
   guild IDs only.
10. **No Compose change.** A clean shutdown measured 0.41–0.47 s inside the 10 s
    default grace period, and the worst case (gateway that never answers, tick
    and render in flight) ends at 6.0 s, so `stop_grace_period` and
    `init: true` are not needed and `docker-compose.yml` is untouched.
11. **Base image tag.** The Dockerfile still uses the floating
    `python:3.11-slim` (production is 3.11.16, the local test image 3.11.15).
    Pinning a digest would make rebuilds fully reproducible but needs manual
    bumps for security patches. *Taken:* unchanged.
12. **Alt text omits the roots and the wind.** This mirrors `voice.py`: Phase 17
    is meant to stay unannounced, and the wind is weather. *Alternative:* a
    clause like "roots spread through the soil" whenever `root_spread > 0`.
13. **Strict `Storage.load_all()`** now raises `storage.UnreadableBodyError`
    instead of the raw `json.JSONDecodeError`/`KeyError`/`ValueError`. Only
    tests and the bench call it; the bot uses `load_all_states()`.

## Skipped, with reason

14. **Wall-clock-aligned tick (Q5).** It needs a persisted last-tick timestamp,
    i.e. a new column, which is a format change and therefore excluded. The
    interval scheduler is unchanged.
15. **Incremental node storage / render caching.** These are the only O(body)
    costs, but harmless at production sizes. The largest plant (11,888 nodes,
    2.2 MB) renders in ~83–92 ms on Python 3.11 locally. Revisit when the bench
    shows a render above about 1 s.

## Decisions from the second review (no follow-up needed)

* **R5 — accepted wait chain, documented.** During one guild's rebirth, which
  holds that guild's message lock, its presence writers can wait for the
  length of one message edit (a refresh or re-anchor rendering and talking to
  Discord). Nothing is lost, other guilds are unaffected, and the lock order
  (comment at the lock helpers in `bot.py`) admits no cycle. Taking the
  message lock was what made the rebirth safe against a re-anchor writing the
  dead plant back, so it stays.
* **R6 — no rollback on cancellation, analysed.** If the task awaiting a
  tick's `save_tick` is cancelled, the worker thread still runs and normally
  commits; memory has already counted the tick, so the two agree. Rolling back
  on cancellation would put memory one tick *behind* the disk; a test with an
  injected cancellation shows exactly that. If the thread fails after a
  cancellation, memory is one tick ahead, but cancellation only happens while
  the process is ending: memory is discarded and the disk is authoritative at
  the next start. A success flag set by the thread is no alternative, because
  it is known only once the thread has finished, when the event loop may be
  closed.

## Follow-ups from the independent reviews

The only two left after three review rounds, both deliberately for a later,
separately approved change:

16. **Q-T1 — type and finite-number checks in `structure.validate`.** Today
    `validate` checks the tree (ids, parents, epiphyte host) but not that
    `x`, `y`, `angle` are finite floats, or that `birth_step`, `order` and
    `step_count` are integers. A body with, say, `"x": "abc"` or `NaN`
    therefore loads without being quarantined, and then `grow()`/`render()`
    raise on every tick: logged hourly, nothing written, since `grow` raises
    before any save. *Deferred because* stricter validation adds a new path
    to a *false* quarantine of a plant that runs fine today (e.g. an integer
    where a float is expected, which Python handles). It needs its own
    pre-deploy check run against production first.
17. **A quarantine guard inside `Storage` itself.** The guard against writing
    a quarantined guild's row lives in `bot.py` (`_ensure_writable` on the
    four state writers, plus every event handler bailing out for a guild
    with no loaded state). `Storage` has no notion of quarantine, so a future
    caller of `Storage.save` or of the presence/activity writers outside
    those paths would not be stopped. *Suggested:* `Storage` takes the
    quarantined id set from `load_all_states` and refuses writes for it.

## Known and not changed (third review)

18. **N3 — a SIGTERM before the signal handler exists is lost.** Between
    process start and the moment `_serve` registers its handlers (imports,
    logging setup, the executor), Python as PID 1 has no handler for
    SIGTERM, and the kernel drops signals to PID 1 that have none. A
    `docker stop` in that window waits out the 10 s grace period and ends in
    SIGKILL. The window is narrow, the bug predates this pass, and nothing is
    at risk in it: the database is not open yet. *Mitigation, out of scope:*
    `init: true` in `docker-compose.yml`, so that Docker's init process is
    PID 1 and forwards the signal. Compose is deliberately unchanged
    (item 10).

## Observed in production (informational, no action taken)

* 16 guilds. 8 hold a single dormant germ at moisture 0, some for 80+ days (the
  plant was planted, then the server went quiet or removed the bot). 5 have
  their living message marked undeliverable. Data is kept, per the documented
  "Persistence & Permanence" promise.
* Every stored body passed the quarantine's structural checks (I4: ids equal
  indices, parents precede children) on a consistent copy taken on 2026-10-20,
  so no guild is expected to be quarantined by the deploy. Re-check with
  `scripts/check_states.py` right before deploying anyway.
