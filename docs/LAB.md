# Botanical laboratory

Use this offline tool to answer a specific question. Did a proposed change
affect the organism, its stored memory, the current exposure, its words or
only the cost of making a reading? The same small case has independent
entries for those contracts. A new picture can coexist with an identical
body, an identical historical PNG and a single corrected word.

There is no production entry point. The laboratory can create a synthetic
fixture and observe the application's own writer. It cannot attach to a
running installation. No service imports `lab`. There is no second growth
model, new database schema, background task or network service.

## Quick check

Use a local Git checkout, CPython 3.11 and the locked project environment.
Start in the repository root in an offline development shell with no
`EPIPHYTE_*` settings. Use a new destination outside all source trees.
Choose a parent with space for temporary work. The tool has no overwrite
mode. It does not need a Discord account, credentials or application data.

```bash
python -I -B scripts/lucent_lab.py smoke ../quick
python -I -B scripts/lucent_lab.py check ../quick
```

Read `summary.md` first. Inspect the four lossless pictures in `candidate/`.
Open `matrix.csv` to locate each contract. For a single edition, `observed`
means the local checks ran. It says nothing about a historical comparison.

Keep the printed reference independently, for instance in a dated review
note. Repeat with the same code, dependencies and machine class. Compare
the second package against the first reference, even if its timings differ.

```bash
ref=$(python -I -c 'import json; print(json.load(open("../quick/manifest.json"))["reference"])')
python -I -B scripts/lucent_lab.py smoke ../replay --perturb
python -I -B scripts/lucent_lab.py check ../replay --expect "$ref"
```

`--perturb` reverses independent arms and cases, changes UTC to GMT+11
(the POSIX zone eleven hours west of UTC), changes the global random seed
from 41 to 9,283 and the Python hash seed from 7,801 to 378,119. It keeps
the order of dependent events within one life. The worker records the
actual timezone offset in seconds. `-I` ignores the hash seed environment
variable, so the public isolated launcher uses `-P -s -B` with an exact
environment in the child. No inherited Python path, app settings or user
site. Both install an audit hook rejecting Internet sockets, resolution and
connections. The asyncio self-pipe uses an unnamed local socket pair.

## Paired experiments

Use only reviewed, **trusted** local trees. The source checks detect
a stale or mixed export. An audit hook cannot sandbox untrusted Python.
Have both objects in the clone already. These examples disable Git network
protocols and lazy fetching. Each export is disposable and receives no
output. Reuse these exports with subsequent jobs.

```bash
set -euo pipefail
export GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=
mkdir ../lab-vesper ../lab-nord
git archive d0a5eb0c495932c2fd0f464338ab13b962d8e6d5 | tar -xf - -C ../lab-vesper
git archive 85070ccca585152af330c7c134cd4a876a70c016 | tar -xf - -C ../lab-nord
python -I -B scripts/lucent_lab.py standard ../paired --vesper ../lab-vesper
python -I -B scripts/lucent_lab.py check ../paired
```

A worker selects a single source root before importing the application,
checks module paths, and rechecks the edition before exiting. The older
arm also uses its own scripts. A SHA-256 over ordered relative Python
paths, a zero separator after each path, and the complete file bytes pins
131 Vesper and 37 Nord sources. The candidate records Git HEAD, the
working Python source digest and whether those sources have local changes.
The digest covers the top-level modules, render packages, scripts,
benchmarks, laboratory and tests. Freeze changes during a run. Reproducing
a dirty candidate also requires the exact edits. Use a clean commit for
review. A different HEAD changes the reference even if only prose changed.

Run costly jobs explicitly. A missing `--vesper` on the first four profiles
selects a single candidate. Stress uses the candidate alone. Migration
requires both controls and runs their real historical paths at the points
where they are applicable.

```bash
python -I -B scripts/lucent_lab.py exhaustive ../genomes --vesper ../lab-vesper
python -I -B scripts/lucent_lab.py lifecycle ../lives --vesper ../lab-vesper
python -I -B scripts/lucent_lab.py stress ../pressure
python -I -B scripts/lucent_lab.py migration ../passage --vesper ../lab-vesper --nord ../lab-nord
```

### What is measured

| Profile | Fixed scope | Child timeout |
|---|---|---:|
| `smoke` | Wet closed seed, first real extension, one day, constructed annual reading. Repeat all media and both panels after a body round-trip | 120 s per arm |
| `standard` | 25 named stills plus three complete GIFs. Includes the 12 Jadeweave paths, dense 218, living tipless wood, death and successor, the same hosting tree with and without its real annual ledger | 600 s per arm |
| `exhaustive` | 512 corners, 128 stratified founders, 1,152 one-axis coordinates, 12 actual successions and nine single-field controls | 1,200 s per arm |
| `lifecycle` | Four commissioned writers, one per line. Real minute boundaries, explicit pauses and selected post-commit views | 7,200 s per arm |
| `stress` | Ten fixed workloads, each with a fresh process, no media archive | 3,600 s per job |
| `migration` | Real Nord writer, cumulative commissioning, interruption cohort, hold cases, rollback and separate Vesper media recovery | 1,800 s |

Timeouts bound the offline harness. They have no effect on biology,
Discord deadlines or production resource settings. Keep the system free
of unrelated load when interpreting wall times. The three standard GIFs
exercise the full optical path on model edges, without a publication
deadline or a claim that the writer sent anything. Only a fresh committed
edge can authorize a live attempt. The stress profile tests delivery.

### Reading a recipe

- `fixed` gives a real germination and ordered growth phases. The six
  arguments after `grow` are step count, moisture, breadth, rhythm,
  reaction warmth and thread depth. `germinate_successor` requires death.
  The two annual-ledger controls use the recorded Nord seasons and final
  UTC sample time. `inputs.water` always describes the exposure.
- `optical` keeps a genuine fixed body and chooses presentation water,
  voice, wind and room phase independently. It makes no claim that
  changing a reading would immediately grow that body.
- `constructed-annual` supplies explicit synthetic year records to
  `structure.rings`. The 24-hour specimen did not live for those years.
  No such history enters any writer. A constructed boundary in a renderer
  test likewise makes no claim about natural frequency.
- `writer` specifies the line, inputs, named landmark, observed hour and
  absolute synthetic time. `trials.life-*` contains the record for every
  hour. Two landmarks can be observations of the same instant.
- Stress workloads are explicit technical settings. Inspect the declared
  recipe in `lab/stress.py` and the clock and observations for that job.
  Queue pressure and spectator counts are independent of genetic inputs.

### What changes during a life

Every founder starts dry. The ordinary input path accepts an initial
number of separate water credits, then one per remaining wet hour and
one reaction each wet hour. Each ongoing input cycles across 24 synthetic
sources. A nonzero room shares one hour per 24 wet hours. The driver
checks the settled credits, observed clock, actual hourly decay and
growth, reads the committed views back from SQLite, and verifies the
event sequence, yearly totals and predecessor captures. It counts
ordinary dispatch requests and renders only the selected readings.

| Line | Initial credits | Wet hours | Room | Gap after hour | Stop at or before |
|---|---:|---:|---:|---|---:|
| tide | 20 | 2,304 | 6 | 912, five days | 2,304 |
| haze | 13 | 540 | 4 | none | 840 |
| fern | 17 | 74 | 0 | 35, one day | 288 |
| reed | 2 | 1 | 0 | none | 80 |

Paused lines resume with the first post-gap hour ending at the UTC
New Year. No pulse is inserted across the gap. A message during it
must have no effect. A line ends at an actual succession or its cap.
A seed can remain closed throughout drought. No threshold forces it
to wake, die, flower or acquire a passenger for a plate.

### Genotype design

Pack nine seven-bit alleles in genome field order. Every endpoint
combination appears once. The additional design uses nine independent
permutations from `Random("lucent:alleles:1")`, so each column sees every
integer level once. This covers marginal levels and selected interactions.
It cannot exhaust the 63-bit space. The separate axis sweep holds eight
fields fixed and checks monotonic halo coordinates and the allowed voice
axes. `vesper_voices` supplies genuine parents and distinct founder edits.

For each of 640 seeds, grow 45 wet steps, 6 dry and 17 at 0.89. Compare
each bulk phase with a seed-dependent internal split and serialization.
Check irreversible states, node identity and parent geometry, stats,
tip indices, potential on living and dead tissue and the full body
digests. On the first wet crown, measure protected branch anchors, section
radii and normals, folded surfaces, fan membership, every adaptive tile
edge, roots and the wet and dry camera. Also check the Firstlight hull,
closed, ordered halo rays and a real genetic mutation. The full pixel
and animation path runs on the representative standard selection.
Geometry coverage increases without 640 redundant media sequences.

For the same 640 seeds, check the 240 ordered vertices of the historical
annual contour. Compare that evidence in its own unchanged domain.
On the current path also check every included inverse cell, the angular
seam and the sign of the radial derivative over the whole interpolant.
The [section audit](../lab/radial.py) exports a digest and slope bounds.
Its inputs are the seeds, with no synthetic years added to those lives.
Only an annual version can explain a change to the annual mesh.

### Workload and recovery boundaries

`owners` alternates the actual dense and large bodies for 48 blocks.
`large` extends the existing line to three and four years for four more
blocks. Each block reconstructs a fresh graph, cancels the initiating
waiter, keeps a shared read, adds wind and schedules eight private
readings. Object witnesses and counts are sampled away from timed work.
`succession` exercises six handovers with the hourly writer and a dry
germ control, capped at 1,536 hours. `population-16`, `population-64` and
`population-256` each run four starts per animation setting. They exercise
the bounded FIFO, incomplete and lost answers, and compare the final
histories. A fresh client can reuse a durable receipt with no byte cache.

`eviction` explicitly exercises valid, expired, displaced and empty
cache conditions. `day` follows the same 16-guild mix for 12 changed
hours with all 720 observation boundaries. `events` exercises the nine
Vesper cases including encoder failure, cancellation, lost response,
shutdown and restart. `private` combines real rendering and one, two or
no new public jobs with reader bursts, a warm result, a changing writer
or an opening. Eligible motion can be withdrawn under deadline pressure.
Keep those timing-dependent outcomes in the operational observations.

Stress records memory, cache occupancy, handle and worker ownership
where applicable. Linux `/proc` values can be unavailable. A missing
measurement is unknown. A single terminal diagnostic collection after
drain distinguishes unreachable cycles from live owners. Production GC
settings remain intact. Timed sections are described in [Lucent](LUCENT.md).

Migration starts with 16 fresh synthetic Nord plants, commissions a
stopped copy, verifies all protected columns and historical images,
repeats the command, restores the old state under the old code and
reopens commissioned snapshots. A separately built three-plant cohort
uses the same source records to reduce the interruption study's cost.
A Vesper process also leaves a confirmed opening for cold recovery
with motion off. These are replay checks. Use [the operations runbook](../DEPLOY.md)
for the separately approved maintenance window.

## Reading and retaining the result

- `evidence.json` contains the fixed inputs, edition per arm, biological
  and canonical serialization digests, controls, media and full panel
  readings. Media records use filenames relative to their arm.
  Pixels are SHA-256 over decoded RGB bytes in row order. For GIFs,
  inspect all composited frames, their delays and the standalone file.
- `matrix.csv` compares contracts independently. Its two SHA-256 columns
  identify the **complete canonical contract records**, including the
  media keys, rather than only the file bytes. `detail` names differing
  fields. Use `reference` and `current` to locate the source or picture.
  A fragment starting with `#/` is a path through `evidence.json`.
- `measurements.csv` contains worker and per-exposure costs in
  milliseconds. The difference is candidate minus reference. These
  are individual observations in sequence with possible cache reuse.
  The paired performance runners in `bench/` are the sources for cold
  distributions and uncertainty. `observations.json` records process
  conditions and detailed variable measurements separately.
- `manifest.json` binds both inventories, the edition metadata, check
  counts and hold status. Its `reference` is the SHA-256 of the stable
  inventory encoded as sorted, compact, finite UTF-8 JSON with a final
  newline. This includes the evidence, summary, comparison and every
  picture. It excludes the variable files and the manifest itself.
- `check` rebuilds the summary, comparisons, inventories and media keys.
  It decodes the files again. It rejects missing or extra cases, files,
  symlinks, role swaps and inconsistent pixels. Keep the independent
  reference to detect a substituted, internally consistent package.
  A self-contained digest does not authenticate its own origin.

An exact paired contract reads `same`. A scoped version change with
matching inputs and a changed media key, the singular day correction,
the guest reading, the amended flower description or the revised
annual words can read `expected`. For a dead guest the comparator
requires the original age field and derives the recorded time since
settlement from the guest's own hourly steps. Those steps can advance
after death. They cannot establish a lifetime.
A flower requires the historical selection of one or more
tips. The new sentence names the organ even when the centre is hidden.
The comparator checks singular or plural and requires the same precise
correction in the clip. Its introductory sentence cannot change. For
`ring-voice/1` to `ring-voice/2` the comparison rebuilds the heading,
first paragraph and alt text from the historical inputs. Death,
germination and rebirth keep priority over annual speech. The remainder
of the paragraph, including every milestone, must still match. An
unexplained change reads `unexpected`.
An unknown evolution or a confounded image comparison reads `review`.
Both require investigation. Compare the input row first, then the
complete biology, the individual historical controls and each current
projection. A changed historical Nord file with identical inputs is a
regression regardless of the current renderer. Preserve the old package
and reproduce from the recorded tree. Never turn a mismatch into a new
reference without diagnosing and reviewing it.

Exit 0 means the selected checks passed, 2 means invalid inputs,
incomplete work or failed readback, and 3 means the comparison produced a
package with a hold. Any abnormal worker termination is a failed run.
After normal exception handling temporary work is removed. A hard machine
stop can leave a private staging directory. A destination without its last
file, `manifest.json`, is incomplete. Keep the directory out of version
control. Staging and final results contain only synthetic inputs. Keys
for disposable databases are created privately and never included in
the published inventory.

The image profiles permit at most 128 specimens per arm and one PNG and
one GIF per specimen. Each media file is at most 1 MiB. The inventory
permits 517 entries, 32 MiB per metadata file and 256 MiB in total before
the manifest. These are package limits. Leave separate room for synthetic
SQLite databases, WAL, restores, native imaging allocations and concurrent
processes during execution. There is no claim of cross-platform byte
identity or a real Discord throughput guarantee.
