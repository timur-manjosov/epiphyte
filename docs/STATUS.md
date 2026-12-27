# Epiphyte engineering status

## Current development stage

**Genesis · READY FOR REVIEW** on `docs/ascension-genesis` against `main`.
Step 0 prepares the [constitution](../AGENTS.md), [roadmap](ROADMAP.md) and this
evidence record. Maintainer review and merge are pending. No runtime, test, fixture,
asset, dependency, schema, deployment or biological change. No migration required.
Existing capabilities below are the starting point. No Ascension update has begun.

## Repository baseline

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

## Roadmap progress

| Update | Name | State |
| --- | --- | --- |
| 1.1 | Firstlight | PLANNED |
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

## Existing architecture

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

## Verified baseline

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

## Performance baseline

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

## Open engineering questions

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

### Documentation decisions and limits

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

## Next authorized task

**1.1 Firstlight — The new seed and the beginning of the visual transformation.**

**BLOCKED until Genesis has been reviewed and merged by the maintainer.** Verify that
merge and the implementation mandate first. Begin with historical continuity on
synthetic states before touching the seed renderer. Keep growth rules fixed.

## Handoff protocol

Update this file after every update. Use PLANNED, IN PROGRESS, BLOCKED, READY FOR REVIEW
or MERGED according to evidence. Record scope, decisions, contracts and invariants,
migration and recovery needs, exact commands, results, comparable measurements, visual
review, remaining limits, PR state and next approved step. Separate source evidence,
new measurements, history and unverified assumptions. Keep sensitive details private.
Confirm actual merge from Git history or repository metadata at the next task.
