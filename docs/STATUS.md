# Epiphyte engineering status

## Current development stage

**Genesis · MERGED**. Local Git history verifies PR #12 in merge commit
`85070ccca585152af330c7c134cd4a876a70c016`. Its parents are
`352385b7248b008c336819234e3f471f3f68ee60` and
`eb1085108ec34551cfadd87b2f54e2f879f5818e`. The supplied clean checkout
and `origin/main` both pointed to that merge.

**Aureveil 1.1 Firstlight · READY FOR REVIEW**.
[PR #13](https://github.com/timur-manjosov/epiphyte/pull/13) is open from
`feat/aureveil-1-1-firstlight` to `main`, based on that exact commit.
Technical and artistic approval, merge, commissioning and deployment remain
with the maintainer. See [design](FIRSTLIGHT.md), [upgrade and recovery](../DEPLOY.md#firstlight-upgrade)
and [the roadmap](ROADMAP.md). No production data was used.

## Firstlight changes

* Historical continuity came first. Two additive SQLite tables hold
  versioned Nord portraits and sparse life events. Existing readable lives
  need a backup, offline capture and verification. Startup checks the lineage
  and portrait digests before activating the population. A new database
  starts empty. Unreadable bodies remain quarantined. No recovered wind,
  retroactive deaths or earlier Discord images are claimed.
* `plant_state` stays authoritative. A live step, annual entry and events
  commit together. The final body, PNG, succession, new germination, state
  swap and four resets also commit together. The predecessor is rendered
  before the write transaction and checked again inside it. A failure
  preserves the previous life. A cancelled transition waits for its worker.
  A delayed sample keeps its own time. Counters publish after commit.
  Personal activity ledgers and delivery IDs stay out of both new tables.
* A lone live tip receives the closed seed portrait, even after 10,000 dry
  steps. Nine visual traits map directly to the unchanged genome. Two
  tapered folds share a closed envelope. Four gold paths have a positive
  minimum radial gap. Emission increases continuously as `1.6m/(.6+m)`,
  where m is effective moisture in [0,1]. Geometry is fixed for that seed.
  No growth, moisture, mutation or serialization rule changed.
* The living message and private snapshot use the same attachment path.
  Short descriptions, first words and the setup disclosure reflect the new
  picture and retention. Three commands, default intents, early defer,
  snapshot readings, cadence, rings and all grown-body renders remain.
* The specific Firstlight mandate supersedes the older Nord-only guidance
  for the closed germ. The offline mandate limits Discord checks to the
  installed adapter and mocks. The older testing notes now reflect actual
  suite coverage. No additional runtime dependency or public endpoint.

## Firstlight visual review

The maintainer's profile and banner were inspected in the brief. Their
centred gold outlines, translucent jade, warm core, blue mist, negative space
and water reflections informed the code. No reference file was embedded
or redistributed. Public redistribution permission and original file
copies were unavailable. See [the seed](../assets/reviews/firstlight/seed.png),
[comparison](../assets/reviews/firstlight/comparison.png),
[transition](../assets/reviews/firstlight/growth.png) and
[thumbnails](../assets/reviews/firstlight/small.png).

A one-shell study revealed more core. Overlapping translucent folds kept
the dry portrait legible and added depth. A radial cutoff corrected visible
rectangular light edges. Stronger taper and a larger halo kept two extreme
profiles clear of the inner ring. Inspected the full contact sheet, six
heroes, six successor pairs, threshold and extreme cases, small previews,
two earlier studies and the simulated transition. Seed 1 has one node at
steps 0 and 1 and two at step 2 under constant moisture 1.00. The style
cut is abrupt. At 48 by 60 px the silhouette and core survive while fine
threads and some orbit lines merge. Pigment-only mutations and 0.75 vs
1.00 are subtle. Human review remains essential.

The gallery generator supplies 72 full-size PNGs with a labeled contact
sheet, CSV and supplemental comparisons. Two runs produced identical
matrix manifests, including all 72 hashes. Files range from 256,207 to
285,041 bytes with median 274,051. At most 0.44% of any matrix image has
Pillow luminance at least 250. All six full-size heroes are verbatim cells.
The fixed pixel test and independent process tests cover this Linux,
CPython and Pillow combination only. Recheck after upgrades.

## Firstlight verification

**Measured on the Cloud host, 2026-12-27 UTC.** AMD EPYC 9V74, four CPU
equivalents and 16 GiB cgroup memory. Prepared virtual environment, CPython
3.11.18, SQLite 3.53.1, discord.py 2.7.1, APScheduler 3.11.3, Pillow 12.3.0,
aiohttp 3.14.3, pytest 9.1.1, Hypothesis 6.170.5, mypy 2.4.0, Ruff 0.17.8.
The runtime matches [requirements.lock](../requirements.lock). Commands ran
from the repository root with the token unset.

```sh
source .venv/bin/activate
unset EPIPHYTE_TOKEN
python -m pytest -q -ra
python -m pytest -q -ra tests/test_firstlight.py tests/test_history.py tests/test_bot.py::test_firstlight_on_the_existing_message_and_private_snapshot
python -m mypy
python -m mypy bench/seed_cost.py scripts/firstlight_review.py bench/continuity.py
ruff check .
env -u EPIPHYTE_TOKEN python -c "import bot"
python scripts/firstlight_review.py /workspace/review/visual
cmp ../review/visual/matrix.csv ../review/gallery/matrix.csv
git diff 85070cc --check
```

**1,369 passed, 0 failed, 0 skipped in 73.88 s**. All 34 additions also
passed separately in 11.33 s. One `audioop` deprecation warning comes from
discord.py. Mypy passed for all 11 configured files and the three extra
scripts. The extra check originally exposed an untyped mock count in the
existing harness. Its result now explicitly converts to int. Ruff and
token-free import passed. No rules were removed.

The only re-recorded fixture is the schema snapshot, extended by two tables.
Body keys, life and old pixel digests remain intact. Seed pixels have their
own new reference. Startup, shutdown, restart, quarantine, ring and adapter
fixtures now commission old rows. Atomicity tests use real extension, loss,
death and related heirs. Failure tests also check publication after a failed
or cancelled write. The serializer is checked independently of metadata saves.

Repeated CLI capture, backup, read-only verification and restore on temporary
copies of Phase 7, current and corrupt fixtures preserved the original body
strings. Counts of readable / excluded lives were 2 / 0, 4 / 0 and 1 / 4.
A repeat added zero portraits in all three cases. Tests include simulated
render and SQL failures, a stale WAL snapshot, damaged history, process
restart, concurrent watering, cancelled commits and Discord edit failures.
No live Discord, production capture, external API documentation check,
container launch or PID 1 deployment drill was performed.

The local review scripts `python ../check_capture.py`, `python ../audit_gallery.py`
and `python ../check_docs.py` accompany the evidence. Pandoc parsed seven
Markdown files with warnings treated as errors. All 83 local links and images
resolved, all 21 roadmap names matched and the deployment examples passed
`bash -n`. The roadmap itself is unchanged.

## Firstlight measurements

Current comparisons used the same prepared host, separate processes and
synthetic inputs. No parallel suite ran during the timed comparisons.
The [new probe](../bench/seed_cost.py) reproduces the initial local probe.
Both use six seeds and six moisture levels, one discarded pass and 72 timed
calls. p95 is the 69th sorted time. Peak RSS changes are Linux process
high-water differences from immediately before the loop.

| 480 by 600 RGB | Median ms | p95 ms | Max ms | PNG bytes min / median / max | Peak delta KiB |
| --- | ---: | ---: | ---: | --- | ---: |
| 85070cc germ | 21.27 | 27.98 | 36.07 | 2,518 / 2,830 / 3,579 | 9,752 |
| Retained Nord germ | 21.84 | 27.83 | 50.50 | 2,518 / 2,830 / 3,579 | 9,104 |
| Firstlight | 179.75 | 218.11 | 248.64 | 252,089 / 267,083.5 / 287,680 | 10,352 |

The detail masks and full sky cost CPU and a much larger attachment.
The measured p95 is below the 250 ms target. It excludes network time.
The 15-call one-node mock on the new adapter gave Nord vs Firstlight
ack p50/p95 of 0.21/0.40 vs 0.22/0.42 ms. Completion was 25.16/34.97
vs 181.89/203.89 ms. The callback bypasses cooldown.

| [Harness](../bench/bench.py) | 85070cc | Firstlight |
| --- | ---: | ---: |
| Mean render ms at 236 / 1,449 nodes | 38.51 / 43.88 | 39.69 / 37.21 |
| Mean render ms at 4,112 / 11,926 nodes | 62.24 / 163.50 | 63.12 / 149.96 |
| Mean render ms at 37,762 / 71,472 nodes | 533.20 / 920.93 | 525.67 / 892.72 |
| 16-guild tick ms | 672.1 | 2,064.2 |
| Tick statement counter / commits / mocked calls | 32 / 16 / 16 | 48 / 16 / 16 |
| One watering statements / commits | 3 / 3 | 3 / 3 |
| Grown /plant ack p50 / p95 ms | 0.19 / 0.40 | 0.23 / 0.59 |
| Grown /plant completion p50 / p95 ms | 176.26 / 228.55 | 169.11 / 202.64 |
| Harness peak RSS MiB | 171.1 | 171.1 |

The counter includes 16 explicit transaction starts. A supplementary
three-pair run held the new persistence path fixed and exchanged only
renderers. Nine germs stayed closed. Tick medians were 735.7 ms with Nord
and 2,344.4 ms with Firstlight. Sequential renders explain most of the
increase. The alternating lag comparison at 37,762 nodes gave 7.17 ms
median p95 for both over seven pairs. Five renders per size, two for the
largest two, cannot establish a grown-body speedup. Disk and load vary.

[Continuity measurements](../bench/continuity.py) are medians of three
fresh processes per size. Capture includes verified backup, schema, one
plant, still-air PNG and independent verification. Delta is compact file
growth. RSS is the increase in the process high-water mark. Succession uses
a synthetic all-dead version of that body, including a new final portrait.
Its last column is net growth *after* replacement and vacuum, when the
large current body has moved to history.

| Nodes | Capture ms | File delta bytes | RSS delta KiB | Succession ms | Net extra bytes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 45.37 | 24,576 | 8,064 | — | — |
| 236 | 48.32 | 110,592 | 8,064 | 34.10 | 45,056 |
| 4,112 | 128.03 | 819,200 | 7,744 | 72.04 | 40,960 |
| 11,926 | 288.44 | 2,363,392 | 12,784 | 175.22 | 36,864 |
| 37,762 | 1,028.63 | 7,864,320 | 35,868 | 601.49 | 8,192 |

Per run, 1,000 isolated event inserts inside a rolled-back transaction
gave median-of-medians 1.572 µs and median p95 2.824 µs excluding commit.
Budget space for the **whole** prior body, annual data, PNG, WAL and backup.
A small net change at succession is no limit on long-term archival growth.

```sh
env -u EPIPHYTE_TOKEN python bench/bench.py /workspace/review/before
PYTHONPATH=. python ../seed_cost.py render > ../review/seed-before.json
# After the renderer change
PYTHONPATH=. python ../seed_cost.py render > ../review/seed-after.json
python bench/seed_cost.py render_legacy > ../review/seed-legacy.json
env -u EPIPHYTE_TOKEN python bench/bench.py /workspace/review/final
git show 85070cc:render.py > ../render_old.py
python bench/compare_loop_lag.py /workspace/render_old.py 7
for round in 1 2 3; do
    for target in 1 137 4014 11888 37762; do python bench/continuity.py "$target"; done
done
```

The two local probes above use the same loop now available as
`python bench/seed_cost.py render`. The supplied review bundle includes
the local probes, supplementary callback and tick comparisons, CLI
rehearsal and raw measurements. Use a fresh external output directory.

## Next authorized task

The next planned step is **1.2 Clearwater** after maintainer review and
verified merge of Firstlight. Rehearse capture, restoration, quarantine
and capacity before enabling any real installation. Inspect attachments
and readings on Discord in a prepared test environment. Delivery still
shares the serial tick. Observation gaps and restart behavior remain
Clearwater concerns. Later grown artwork belongs to Jadeweave.
Clearwater has not started.

## Roadmap progress

| Update | Name | State |
| --- | --- | --- |
| 1.1 | Firstlight | READY FOR REVIEW |
| 1.2 | Clearwater | PLANNED |
| 1.3 | Jadeweave | PLANNED |
| 1.4 | Lumenflow | PLANNED |
| 1.5 | Aureole | PLANNED |
| 1.6 | Vesper | PLANNED |
| 1.7 | Lucent | PLANNED |
| 2.1 | Chronoseed | PLANNED |
| 2.2 | Reawakening | PLANNED |
| 2.3 | Phyllosphere | PLANNED |
| 2.4 | Sylvan | PLANNED |
| 2.5 | Argentum | PLANNED |
| 2.6 | Palimpsest | PLANNED |
| 2.7 | Anamnesis | PLANNED |
| 3.1 | Threshold | PLANNED |
| 3.2 | Etherglass | PLANNED |
| 3.3 | Aeon | PLANNED |
| 3.4 | Confluence | PLANNED |
| 3.5 | Harmonia | PLANNED |
| 3.6 | Afterglow | PLANNED |
| 3.7 | Perennial | PLANNED |

## Historical Genesis evidence

The following record describes the pre-Firstlight repository. All references
to the run, outstanding work and planned fixes below refer to Genesis.
Current changes, the supplied references and Ruff results are documented above.

### Repository baseline

**MEASURED IN THIS RUN** · 2026-12-27 UTC (Cloud host clock).
Clean supplied branch `work` at `352385b7248b008c336819234e3f471f3f68ee60`
(2026-10-21). Remote main matched at handoff preparation. No prior repository
AGENTS or override found. Recent local history includes the shutdown fixes and
review notes through `1bb506b`.

Linux Cloud workspace, Intel Xeon Platinum 8573C, cgroup quota of four CPU equivalents
and 16 GiB memory. Prepared `.venv` with CPython 3.11.18, SQLite 3.53.1, discord.py
2.7.1, Pillow 12.3.0, APScheduler 3.11.3, pytest 9.1.1, Hypothesis 6.170.5 and mypy
2.4.0. Installed runtime versions matched all pins in [requirements.lock](../requirements.lock).
The [Dockerfile](../Dockerfile) targets python:3.11-slim. This was a local interpreter
run using synthetic bodies, temporary SQLite files, fixtures and Discord mocks.

### Existing architecture

**VERIFIED IN SOURCE** · Line references refer to the baseline commit.

| Boundary | Contract and evidence |
| --- | --- |
| Water and time | [moisture.py](../moisture.py) 26–35, 60–136. Lazy decay multiplies by `0.5 ** (max(0, elapsed_seconds) / 86400)`. Water clamps to [0, 1]. Within a 24-hour individual window the next increment is `0.05 * 0.5 ** prior_count`, with geometric sum bounded by 0.1. |
| Body and inheritance | [structure.py](../structure.py) 547–851, 1488–1793. Seed-derived genome, indexed parent tree, stable per-tip decisions keyed by seed, node and step. Growth extends tips. Below 0.08 moisture the frontier dies back. Life statistics govern blooms, seed and epiphyte settlement. The successor mutates one gene and carries generation, parent seed and lineage bloom information. |
| Expression | [structure.py](../structure.py) 936–1202, 1329–1400 and [bot.py](../bot.py) 2064–2115. Author breadth affects branching, daily rhythm affects angle noise, qualified threads affect branching depth, reactor breadth fixes intensity at bloom onset. Shared audible voice time drives root appearance. Annual records and temporary typing wind do not drive growth. |
| Adapter | [bot.py](../bot.py) 135–147, 792–806, 1176–1191, 2064–2115, 2296–2317. Default intents, guild-wide events, scheduled hourly steps, three dead ticks before succession. Serialize tick, message, rebirth and guild writes in that order where required. Rebirth commits before memory replacement. |
| Durable state | [storage.py](../storage.py) 113–187, 190–364, 381–459. SQLite WAL, one plant_state row per guild. Load the body from JSON alongside sampled moisture, Unix timestamp, dead ticks and delivery metadata. Add missing legacy columns. Store presence, daily counts, threads and annual records separately. Watering avoids rewriting the body. A tick commits body and year together. |
| Serialization | [structure.py](../structure.py) 1796–1962. Nested epiphyte, nodes, stats and lineage round-trip. Rebuild the ordered active tip cache from node states. Validate root, indices, parent ordering and host recursively. The tolerant loader separates unreadable bodies. The strict loader raises. See [quarantine tests](../tests/test_quarantine.py). |
| Projection | [render.py](../render.py) 264–313, 553, 748. Pillow draws the current sprout or scaled body over earth, plus a separate ring view. [voice.py](../voice.py) 121, 586–624 selects stable prose via BLAKE2b on coarse state and category. [presentation.py](../presentation.py) 572, 727, 799 builds panels, readings and alt text. The bot edits a living message and offers a private snapshot with a readings toggle. |
| Recovery | [backup.py](../backup.py) 99–198 uses SQLite online backup, integrity checking and atomic replacement. See [restore procedure](../DEPLOY.md) and [fixture coverage](../tests/test_backup.py). Actual backup scheduling and live recovery are unverified. |

### Verified baseline

**MEASURED IN THIS RUN** · Repository root after `source .venv/bin/activate`.

| Command | Result |
| --- | --- |
| `python -m pytest -q -ra` | 1,335 passed, 0 failed, 0 skipped in 104.97 s. One discord/player.py warning about audioop deprecation and removal in Python 3.13. |
| `env -u EPIPHYTE_TOKEN python -c "import bot"` | Exit 0 without login. |
| `python -m mypy` | No issues in all eight configured modules. |
| `ruff check .` | **BLOCKED** · command missing (127). No local Ruff installation or cached distribution found. Provision Ruff offline against [pyproject.toml](../pyproject.toml) and rerun. No package or lock edits. |

[Property tests](../tests/test_properties.py) exercise moisture bounds, parent ordering,
irreversibility, fixed-input chunk invariance and tip cache equivalence.
[Persistence tests](../tests/test_persistence.py) pin schema, life digests and decoded
pixels (line 306). [Fixtures](../tests/fixtures/) include legacy, current and corrupt
SQL plus schema and presence references. See also [restart](../tests/test_restart.py),
[atomicity](../tests/test_atomicity.py), [rebirth failure](../tests/test_rebirth_failure.py),
[wind](../tests/test_wind.py) and [shutdown subprocess tests](../tests/test_shutdown_e2e.py).

**Documentation checks** · `python /tmp/check_genesis.py` (temporary local check)
parsed each file with `pandoc --fail-if-warnings -f gfm -t json`, resolved 47 local
links including the section anchor, and verified the 15 sections, ordered names and
numbers against the mandate, 21 PLANNED rows, three release gates and five palette
references. `git diff --cached --check` passed. Only the three approved documents were staged.

**NOT RUN** · Docker scripts for tests, benchmarks and PID 1 (image and package
setup outside the prepared offline environment). No live Discord, production database,
platform review, deployment or new visual comparison. Test and benchmark renders were in memory.

### Performance baseline

**MEASURED IN THIS RUN** · [Harness](../bench/bench.py) 53–106, 145–325.
Three successful runs, with temporary absolute output labels. A overlapped suite work.
Shared resources and very small sample counts limit conclusions. Each cell below gives
A / B / C in milliseconds, rounded. Synthetic plants grow in 24-step chunks at moisture
0.7, so actual node counts can exceed targets. Each run averages five calls per size
(two for the two largest). JSON timings include string encoding or parsing.

```sh
env -u EPIPHYTE_TOKEN python bench/bench.py /tmp/genesis-a
env -u EPIPHYTE_TOKEN python bench/bench.py /tmp/genesis-b
git show 01ac108:render.py > /tmp/render_old.py
python bench/compare_loop_lag.py /tmp/render_old.py 7
env -u EPIPHYTE_TOKEN python bench/bench.py /tmp/genesis-c
```

| Nodes | JSON MB | Grow one step | Serialize | Deserialize | Render |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 236 | 0.04 | 0.19 / 0.18 / 0.19 | 1.6 / 1.48 / 4.16 | 1.92 / 1.77 / 4.25 | 73 / 62 / 86 |
| 1449 | 0.27 | 0.89 / 0.45 / 0.2 | 11 / 13 / 8.63 | 11 / 13 / 9.19 | 87 / 80 / 60 |
| 4112 | 0.76 | 1.18 / 0.26 / 1.29 | 36 / 36 / 27 | 46 / 44 / 37 | 152 / 186 / 117 |
| 11926 | 2.3 | 0.4 / 0.37 / 0.38 | 90 / 118 / 92 | 101 / 142 / 104 | 239 / 371 / 303 |
| 37762 | 7.8 | 3.23 / 2.02 / 1.02 | 337 / 388 / 300 | 505 / 848 / 417 | 1055 / 1322 / 910 |
| 71472 | 15.11 | 7.18 / 2.73 / 4.65 | 768 / 545 / 604 | 1823 / 848 / 878 | 2724 / 1362 / 1761 |

| Scenario | A | B | C |
| --- | ---: | ---: | ---: |
| 16-guild tick, ms | 2001 | 1279 | 1334 |
| Mocked /plant ack p50 / p95, ms | 0.27 / 1.13 | 0.27 / 0.66 | 0.29 / 0.62 |
| Mocked /plant completion p50 / p95, ms | 545 / 779 | 294 / 343 | 296 / 404 |
| Loop lag p50 / p95 / max, ms | 5.3 / 9.4 / 142 | 5.3 / 7.3 / 143 | 5.3 / 9.1 / 221 |
| Fresh process load, ms | 244 | 263 | 222 |
| Loaded RSS / increase, MiB | 26.0 / 12.2 | 26.0 / 12.2 | 25.9 / 12.1 |
| Harness peak RSS, MiB | 142 | 171 | 142 |

Each tick counted 32 write statements, 16 commits and 16 mocked Discord calls.
One watering counted three statements and three commits. The command scenario uses
15 direct callbacks at target 11,888 nodes, bypassing cooldown and network latency.

The [alternating comparison](../bench/compare_loop_lag.py) repeated each renderer
seven times with three threaded renders per run, 37,762 nodes and a 1 ms ticker.
Medians of per-run p50 / p95 / maximum lag were 5.29 / 8.39 / 94.85 ms for current
and 5.29 / 8.10 / 96.77 ms for the locally extracted 01ac108 renderer. Current
maxima ranged from 91 to 160 ms. These measurements do not establish a speedup.

**HISTORICAL REPOSITORY EVIDENCE** · [after-py311.json](../bench/results/after-py311.json)
and [refactor report](refactor-report.md) used Python 3.11.15 on Ryzen 7 PRO 8840U.
They record a 508 ms tick over 16 guilds and a 579 ms render at 71,472 nodes.
Different machines and workloads preclude attributing differences to code changes.

### Open engineering questions

**VERIFIED IN SOURCE** unless marked otherwise. These are follow-ups within future
tasks, with no fixes authorized by Genesis.

- **1.1 → 2.1 → 2.6.** Storage.rebirth (storage.py 393–409) replaces the row and
  clears annual records and three presence tables atomically. Lineage survives,
  but no full predecessor portrait or body archive follows from it. Establish the
  journal first, then revisions and transactional Herbarium capture. Never backfill
  unknown events. Keep daily and thread data distinct from historical portraits.
- **1.2.** Elapsed moisture decay spans downtime. Discrete growth has no offline
  replay or explicit observation-gap ledger. A missing binding skips a guild.
  A bound but unreachable channel still permits advancement. Delivery is awaited
  before the next guild under the tick lock (bot.py 2296–2317, 2506–2540).
  Separate observation, biology and delivery. Review restart continuity and data
  contracts under the Clearwater mandate.
- **1.3 and 1.7.** Whole-body serialization and projection grow costly even when
  tip work is small. At 71,472 nodes renders ranged from 1.36 to 2.72 s. Recheck
  before changing representation or detail. Include event-loop tails and peak memory.
- **2.2.** An empty tip list cannot create a shoot in _growth_step (structure.py
  1488–1536). **MEASURED IN THIS RUN** with the following synthetic replay.
  After six dry steps, 68 of 263 nodes were dead. After round-trip and 1,000 wet
  steps the node tuple remained identical with zero tips. Other life counters can advance.

```sh
python -c 'import structure as s; g=s.genome_from_seed(42); p=s.grow(s.grow(s.germinate(42),g,0.7,100),g,0,6); q=s.grow(s.deserialize(s.serialize(p)),g,1,1000); print(len(p.nodes),s.dead_node_count(p),len(p.active_tips),len(q.active_tips),p.nodes==q.nodes)'
```

#### Documentation decisions and limits

[CLAUDE.md](../CLAUDE.md) records the existing Nord aesthetic and earlier phase layout.
The approved visual direction applies progressively from Firstlight. Preserve the old
renderer as evidence until its commissioned replacement. Its Python-only architecture
remains the bot baseline. Resolve any Activity stack conflict with the maintainer
before choosing technology. The older layout omits backup, benchmark and shutdown
work. [CONTRIBUTING](../CONTRIBUTING.md) understates test coverage as pure logic only.
The Genesis mandate excludes the older per-finding issue workflow and README edits.
Existing documents remain unchanged. See [earlier questions](open-questions.md)
and [design history](refactor-plan.md) for historical context.

**UNVERIFIED** · The six [assets](../assets/) are README examples (growth.gif,
individuals.png, biography.png, bloom.png, epiphyte.png and lineage.png). No new
profile or banner originals were supplied. No visual match has been assessed.
Obtain maintainer-approved references for direct comparison. Real state capture
belongs to the maintainer. External platform requirements remain unchecked.

## Handoff protocol

Update this file after every update. Use PLANNED, IN PROGRESS, BLOCKED, READY FOR REVIEW
or MERGED according to evidence. Record scope, decisions, contracts and invariants,
migration and recovery needs, exact commands, results, comparable measurements, visual
review, remaining limits, PR state and next approved step. Separate source evidence,
new measurements, history and unverified assumptions. Keep sensitive details private.
Confirm actual merge from Git history or repository metadata at the next task.
