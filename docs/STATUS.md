# Epiphyte engineering status

## Current development stage

**Genesis · MERGED**. Local Git history verifies PR #12 in merge commit
`85070ccca585152af330c7c134cd4a876a70c016`. Its parents are
`352385b7248b008c336819234e3f471f3f68ee60` and
`eb1085108ec34551cfadd87b2f54e2f879f5818e`. The supplied clean checkout
and `origin/main` both pointed to that merge.

**Aureveil 1.1 Firstlight · MERGED**.
[PR #13](https://github.com/timur-manjosov/epiphyte/pull/13) is in
`3259b4e2ccb1bcd5fbf76015b3a9296bb65b6bb5`. Parents are the Genesis
merge above and `cb6019f30948f9c2c7ec88d5bb16036752fa46fa`. The clean
checkout and fetched `origin/main` agreed on this Firstlight merge before work.

**Aureveil 1.2 Clearwater · MERGED**.
[PR #14](https://github.com/timur-manjosov/epiphyte/pull/14) merged as
`ebdac42e593addf1ac55bfa3626c12a167cf2a42`. Git verified both parents,
the Firstlight merge above and `bffd4714a17b97712cd6c032c571fdfa6462f2b7`.
The fetched `origin/main` named that merge at the start of 1.3. Its tree
was `8e98dbda6afecda9a117e5f520ec99541f4ecd2c`.

**Aureveil 1.3 Jadeweave · MERGED**.
[PR #15](https://github.com/timur-manjosov/epiphyte/pull/15) merged as
`c87b8cb6fa48c45d0a54cf82208c45dd19946e0b`. Its parents are the
Clearwater merge above and `36e288f55faa01c77f8a2f9f79c5ff9b078ecf0c`,
the clean supplied 1.3 head. Both the merge and that head have tree
`7dca0235269ccd27ab32d64936b34578caafc6d8`. The fetched `origin/main`,
Git ancestry through all four merges and the GitHub merge record agree.

**Aureveil 1.4 Lumenflow · MERGED**.
[PR #16](https://github.com/timur-manjosov/epiphyte/pull/16) merged as
`67d4e7eceb01ef2ad87b01fcdf558f7028679e6f`. Git verifies its parents
as the Jadeweave merge above and the supplied clean Lumenflow head
`b2c204e36c0cb2e018de0eb7d3e0558d1d418039`. The latter and the merge
share tree `9256f6dd3cc03ff787f049bd1e1f5a75aed7ecfb`. The fetched
`origin/main` and the remote main ref pointed to that merge before
1.5. Git ancestry includes all four preceding Aureveil merges.

**Aureveil 1.5 Aureole · MERGED**.
[PR #17](https://github.com/timur-manjosov/epiphyte/pull/17) merged as
`93d62540a2b79cbedd05a560f7669a6f6be5d757`. Its first parent is
the 1.4 merge above. Its second is the supplied clean Aureole head,
`c3477e9a92a4952d55fe7c39921d6fe31e704598`. Both the merge and
that head have tree `133c2c28efd8dc1b0c8e8e9d249947cf15c9cb35`.
Before 1.6 the remote `main` ref and fetched `origin/main` agreed on
the merge. Its ancestry includes Firstlight through Lumenflow.

**Aureveil 1.6 Vesper · MERGED**.
[PR #18](https://github.com/timur-manjosov/epiphyte/pull/18) is in
`d0a5eb0c495932c2fd0f464338ab13b962d8e6d5`. The first parent is the
Aureole merge above. The second parent is the reviewed Vesper head
`032c3f22c184018a33100170bcf6553e25537c82`. Both it and the merge have
tree `976c94b706e4ca610d9f6660cea6ff21ca52d83a`. The fetched main ref,
remote main and local base agreed before this step. The earlier label
described the time of handoff. The six merges and this commission
resolve the earlier hold on starting Lucent.

**Aureveil 1.7 Lucent · MERGED**.
[PR #19](https://github.com/timur-manjosov/epiphyte/pull/19) merged as
`c9a8c8ccd773604abbdadf7d284844830866b565`. The first parent is the
Vesper merge above. The second parent is the reviewed Lucent head
`4106a587da26b3c5645ff01847a0a02ad2c4a455`. Both the merge and that
head have tree `f3831626d1fe987e08e6aab3853f8d9b6f05e9a9`.

[Engineering record](LUCENT.md) · [Study files](../assets/reviews/lucent) ·
[Botanical laboratory](LAB.md) · [Stopped upgrade](../DEPLOY.md#firstlight-upgrade) ·
[Host sizing](../DEPLOY.md#host-budget) · [Static acceptance](../DEPLOY.md#static-acceptance) ·
[Motion review](../DEPLOY.md#motion-review)

## Lucent delivery reconciliation

`fix/lucent-delivery-reconciliation` starts at that exact Lucent merge
on `main`. The hotfix awaits independent review and
[controlled live acceptance](../DEPLOY.md#static-acceptance).
No migration, release, host change or follow-on roadmap work.

The original attachment count check rejected a portrait represented
only by the embed. A pending edit also bypassed the read of the known
message. Reconcile that ID first. Preserve a matching file on a panel
repair. Only one plausible bot post among the latest 50 messages can
resolve an uncertain create. A candidate still needs verification.

Keep the ordinary multipart acknowledgement and receipt fast path.
For an embedded original, check the bot, channel, ID, panel, exact image
description and SHA-256 of the entire channel-bound PNG. The CDN read
also checks MIME and supplies it when absent. An interrupted edit has
no trusted content receipt, so compare the bytes even for a visible
attachment. Only an absent embedded description on a write can prompt
one extra message read. If both observations lack it, identical bytes
remain unconfirmed. Verify the actual response shapes, alt text and
file retention on Discord before release. Public motion remains off.

Offline checks with Python 3.11.18, discord.py 2.7.1, aiohttp 3.14.3
and Pillow 12.3.0 on Linux x86-64 passed. The two
`python -m pytest -q` inventories have all 2,402 prior cases and
47 new cases on the branch. All 2,449 passed with no skips and one
inherited audioop warning. Also passed `python -m mypy`, `ruff check .`,
`ruff format --check .`, token-free `import bot` and `git diff --check`.
Regenerated all 1,452 Lucent gallery files byte for byte, including
the 86 original Firstlight files. Three separate offline processes
reproduced pending edits, confirmed them without uploads after the
upgrade and verified them again after restart. Clearwater and all
protected rows outside delivery agreed throughout.

| Workload | Main (ms) | Fix (ms) | Target (ms) | Fix verdict |
| --- | ---: | ---: | ---: | --- |
| Dense cold p95, 48 draws | 533.32 | 524.33 | ≤ 300 | Missed |
| 16 guilds, 12 advances, median | 2779.83 | 2867.16 | < 2400 | Missed |
| Scheduled ACK p95, 128 requests | 8.74 | 4.50 | < 10 | Met |
| Event loop p95, 1 ms probe | 6.76 | 8.03 | ≤ 15 | Met |
| 16 guilds, six full hours, due pulse median | 2423.91 | 3170.55 | < 2400 | Missed |

The leading revision alternated across four pairs of 12 dense
draws, four pairs of three static mixed advances and four pairs of
four Lucent `double` bursts with eight readers. Two further pairs
used three hours of 60 simulated pulses each. The unchanged passes saved
48/48 uploads in every service block. Loop samples numbered 8,388
and 8,538, with maxima of 124.78 and 74.89 ms. Shared Cloud timings
with local transport cannot settle host capacity or CDN latency.
The full-hour run was slower on the branch. Even the unchanged
biological phase took longer. A separate cache-primed control forced
16 regular file replacements per batch by changing synthetic alt text.
Medians were 111.86 and 114.92 ms over 72 batches per revision.
This does not explain the whole service gap. Keep missed budgets open.

The remaining Lucent sections record the original release review.

## Lucent changes

* **Same living model.** The founder, inherited fields, loss, clock
  equation, annual journal, HMAC domains, active writer and archive
  schema keep their contracts. Local waits cannot move the observation
  into a later session or extend a recorded room visit. The installed
  balance mirrors follow actual committed expiry. Read the
  previous text from the current row. Copy only verified
  identical full blocks. Check the predecessor again before writing.
* **Bounded work.** A cancelled owner releases active capacity only
  once the submitted work finishes. Derive a complete image identity
  and scar count together. Reuse readings only on the same living
  immutable object. Overlapping very large analyses can borrow a
  frozen skeleton. Projection, lighting and paint are independent.
  Recheck freshness before local handoff and preserve uncertain receipts.
* **Measured optics.** Keep every organ. Represent a folded membrane
  and its vessels on one projected grid. Preserve scar edges, joints
  and leaf seats when sampling fine wood. A single fixed camera gives
  the body more space in the picture and places the roots close to
  the water. `aureole/2` and `rings/2` name the deliberate changes.
  Read an annual section from recorded years alone. A full portrait
  still does not imply a known pre-baseline childhood.
* **Quiet delivery.** The same three commands, one public message
  and a passive two-sided private snapshot. No new public setting.
  Public GIFs default to off. Even when enabled they have a bounded
  admission window and no backlog. A missing, late or cancelled
  opening returns to the current still. An optional local summary of
  service maxima, disabled by default, carries no per-person data.
* **Offline evidence.** Six profiles separate repeated scientific
  records from measurements. The stopped-transfer exercise uses an
  authentic synthetic Nord population, Firstlight evidence and the
  Clearwater writer. Review [recovery](../DEPLOY.md#interrupted-jobs-and-release-holds)
  before any maintenance. The operator owns the original backup,
  credentials, volume choice, manual exceptions and every real start.
* **Scope.** No new service, external dependency, Activity, growth
  model or observation source. No Chronoseed schema or private chronicle.
  The [roadmap](ROADMAP.md) remains the approved sequence.

## Lucent verification

The untouched Vesper checkout passed 1,840 tests. All 1,452 pinned
media files were reproduced byte for byte before the change and
again at the exact geometry and lighting checkpoint. The later
intentional changes have separate projection versions. See
[the continuity checks](LUCENT.md#domain-boundaries-and-a-first-delivery)
and [the reproducible studies](LUCENT.md#reproducing-a-decision).

The program at `9094660` passed all 2,396 tests with no skips.
There was one warning for the inherited `audioop` import. The
configured type, lint, formatting and no-secret import checks passed.
All six laboratory profiles agreed on stable records under different
execution settings. There are 1,563 equal contracts, 1,359 expected
changes and 11 current workloads with their own checks. Several
contracts can refer to the same plant. See [the verification record](LUCENT.md#verification-record)
and the [five separate decisions](LUCENT.md#five-separate-decisions).

Recreating the full gallery then exposed an [incorrect edge
assumption in the historical check](LUCENT.md#an-error-beyond-the-passing-suite).
`3e94cbd` corrects that diagnostic and adds its regression.
All production sources match `9094660`. With several other jobs
running, [two time-sensitive tests failed](LUCENT.md#two-failures-with-other-local-work-running).
The 23 focused cases passed. Under lighter contention all 2,397
passed with the same time limits, no skips and the single import
warning. Every Vesper test case has a mapped successor. See the
[assertion changes](LUCENT.md#regression-ledger) and the PR for
the repeat against an independently reconstructed tree.

The [legacy timing harness](LUCENT.md#an-incomplete-measurement-in-the-older-harness)
failed to open commissioned connections. `eb63a8f` corrected the
meter, verified private replies and added five regressions.
Together the two diagnostic changes affect four Python files.
All application and laboratory sources still match `9094660`.
The [full repeat](LUCENT.md#test-inventory-after-both-corrections)
passed 2,402 cases in 843.93 seconds with no failures or skips,
one warning and a one-to-one mapping of all 1,840 Vesper cases.

The [operator rehearsal](LUCENT.md#running-the-instructions) used
a substitute offline image. The requested container limits were
visible in configuration, but the rootless engine could not
enforce them here. The exact build, service capacity, transfer
and recovery under real limits remain open.

| Decision | Current status |
| --- | --- |
| Engineering | Ready for maintainer review. No merge or tag. |
| Artwork and language | Awaiting human acceptance of this edition. |
| Deployment | Blocked on budget decisions and actual operating conditions. |
| Live verification | Requires separate authorisation, installation and real clients. |
| Public motion | Blocked and disabled. Requires its own later approval. |

### Six inherited conditions

The confirmation on `9094660` is the comparison used for the
release decision. The [complete results](LUCENT.md#reading-the-release-budgets)
also include the earlier campaign. Timing values run from the Vesper
merge to Lucent under matching local work. No operator exception is
assumed. **Unchanged, open** means the release condition still
stands. This classification also covers a measured gain in one
load that did not persist across trials or left a worse tail.

| Condition | Engineering status | Maintainer decision |
| --- | --- | --- |
| Dense 218-node crown | Improved, open. Cold PNG p95 692.65 → 562.94 ms in 288 draws per side. The first 288 gave 467.59 → 380.16 ms. | 300 ms missed both times. Verify CPU headroom on the host. |
| Mixed 16-guild service | Unchanged, open. Median through the last mock edit 4.587 → 4.491 s over 48 advances. The first series improved from 3.434 to 2.651 s. Across 96 fully observed hours in the repeat, 3.298 → 2.841 s at the due tick. | All four series miss 2.40 s. Check the wait for the last guild, including real uploads. |
| Scheduled private acknowledgement | Unchanged, open. Peak p95 71.82 → 68.96 ms, 48 bursts of eight per arm. The earlier 60.43 → 9.83 ms comparison did not hold. | The target remains below 10 ms. Recheck with two paints and an observed write. Distinguish the first response from the full reading. |
| Rare loop stalls | Unchanged, open. In that peak comparison p95 fell from 17.70 to 11.67 ms, but the longest wake rose from 269 to 470 ms. | Examine per-load tails, collections, writer spans, cold starts and target CPU availability. A pooled p95 inside 15 ms cannot close this. |
| Anatomy at 48 pixels | Improved, open. A moderate contrast count grew in 85/85 comparisons. At a stricter threshold three dry cases lost contrast pixels. | Review the driest forks, passenger and surviving leaf at actual size. |
| Body and water | Improved, open. Median occupied area grew by a factor of 1.25 in paired controls. At a 48/255 coverage cut median clear rows fell from 89 to 63. | Judge the gold, space below the foot and reflection in the full progression. |

On a shared host, the [CPU allocation check](LUCENT.md#two-or-four-allowed-cpus)
still missed the mixed service budget at both widths. With two
logical processors allowed the scheduled p95 was 8.80 ms, but its
95% interval includes misses. With four it was 67.19 ms. These
supplementary data give no assurance on the actual VPS.

### Vesper follow-up

The accepted inherited voice and shared milestone paragraph remain.
The earlier 588 changed annual views were not reverted. The annual
portrait now has a separately versioned image and passage. The
new words, camera, media and full sequence need human review.
Reconciliation on sixteen previous messages fetched sixteen, edited
thirteen, replaced twelve files and then needed no new file on restart.
The unchanged 48/48 results include expiry, eviction and an empty cache.

Public motion is **blocked and off**. The first three subjects
met the solo limits 72/72. A fresh repeat gave 93/96, with
91/96 inside three seconds when paired with a large PNG. Among
216 in-range paired openings in the size sweep, 30 took more
than three seconds. These are [untruncated costs](LUCENT.md#the-price-of-a-complete-opening).
The real deadline can withdraw eligibility while work is still
finishing. Keep the physical permit until it ends.

Even a film within budget competes with new demand. In the
[first trial of later arrivals](LUCENT.md#what-later-arrivals-wait-for)
the median time until two other communities both received their
new stills rose from 1.489 to 2.464 s with motion. Evaluate the
public wait and private responses together. Require real
client tests of the first frame, motion disabled, alt text and
return after interruption before any activation decision.

The cumulative offline path, verification, restart and restore have
synthetic evidence. The actual host, production image, limits and
rollback copy are **unverified**. Keep the installation on hold.
Actual Discord and VPS checks require separate authorisation.
Only the maintainer can approve merge, installation and eventual
motion. The historical records below apply to their own editions.

## Earlier Vesper record

[Design and evidence](VESPER.md) · [Study files](../assets/reviews/vesper)
· [Client checks](VESPER.md#client-review). The 1.6 merge is verified
above. The following sections preserve the commissioning conditions.

## Vesper changes

* The first newly committed `first_growth` or `flowering` row of its
  kind in this generation can be offered once. Verify the journal after
  the atomic body, observation and year update. A missing insert rolls
  back the step. An unavailable optional read suppresses motion. Existing
  counts cannot reconstruct unrecorded openings before Firstlight.
  A living selected tip and visible light are necessary for the flower.
  Neither a later phase of the season nor a reader creates a second chance.
* `vesper/animation/1` has its own recipe key, separate event identity
  and byte digest. On one post-transition anatomy isolate the visible
  vessel and blade sources or nectar. Compute rest and three bounded
  scatter responses with their own reflections. For phase `u` in `[0,1]`
  mix their non-negative increments over rest with cubic smooth steps.
  The weights sum to `S(u/0.29) S((1-u)/0.415)` for clamped smoothstep
  `S`. Both RGB endpoints are the current still. The [equations](VESPER.md#time-and-endpoints)
  apply before quantisation. One room and optical graph, no graph per frame.
* The 480 × 600 GIF uses one palette, fixed spatial dithering where the
  sequence changes and a stable diffused background. Seventeen samples
  cover 3.60 seconds. An equal neighbour can extend the previous hold.
  No loop instruction. At most 1 MiB. APNG exceeded it in the controls,
  lossless animated WebP took too long to save, lossy WebP moved quiet
  pixels. The first frame stands alone. Motion defaults to **off**.
  Only `EPIPHYTE_VESPER_GIF=1` read at client construction allows it.
* A fresh opportunity expires 90 s from the observed boundary or earlier
  on supersession. At most three weak windows share one timer. Admit a
  single optional job only with both ordinary render slots idle. Include
  the guest in the limits of 16,000 nodes and 32 tips. Beyond 2,048
  voice-presence rows, skip the repeated root checks and use the full
  ordinary still. Recheck time and withdrawal when the thread actually
  starts. Cancellation releases capacity only after real work stops.
  Keep three delivery workers, 64 queued IDs, two renderers, eight distinct jobs and eight
  private readers. The 32-entry, 8 MiB, 900 s LRU still holds only
  stills of at most 1 MiB each.
* One known message, one GIF attempt. Recheck body, route, time and
  permissions up to the pinned library's actual file dispatch. Keep
  `editing` across uncertainty. Check the returned panel, attachment
  and bot identity. Request a current PNG 20 s after confirmation or
  earlier if invalidated. Ordinary reconciliation repairs interrupted
  edits even with animation disabled. No restart replay. No new table,
  message type, command, intent, background service or dependency.
* `vesper-voice/1` maps the existing flower hue, internode length and
  branch angle separately to motif, cadence and register. Twelve
  profiles. One mutation can cross at most one trait boundary. The
  biological state gates complete English sentences. A category-local
  seed choice supplies individual wording. Stable inputs repeat across
  calls and restarts. A new panel can keep the existing PNG.
* Keep `firstlight/2`, `aureole/1`, `rings/1` and the historical
  `nord/85070cc` renderer. No change to graph, coordinates, physiology,
  moisture, voice activity, observation gaps, HMAC or privacy boundaries.
  `/plant` remains ephemeral, passive and static. Defer before taking
  the ordinary snapshot. Readings keep their factual wording. The
  special annual title, retrospective, instruments and renderer stay
  intact. Review the [shared present-tense milestones](VESPER.md#historical-boundary)
  below the retrospective separately.

## Vesper verification

Temporary SQLite stores, synthetic inputs and offline Discord responses.
CPython 3.11.18, Pillow 12.3.0, zlib 1.3.1, libwebp 1.6.0,
discord.py 2.7.1, pytest 9.1.1, mypy 2.4.0, Ruff 0.17.8.
The 1.5 merge passed 1,610 tests in 241.87 s before development.

Before the documentation commit, tested the code and compact studies at
[`78d45bca540e981ec0204a7af6c34ba892b1f680`](https://github.com/timur-manjosov/epiphyte/commit/78d45bca540e981ec0204a7af6c34ba892b1f680).
The independent legacy run passed 1,610 tests in 266.86 s.
The Vesper run passed 230 in 278.14 s. The combined suite
passed 1,840 tests in 499.41 s with one `audioop` deprecation
warning in discord.py. Mypy passed on 62 source files, Ruff lint
passed across the repository, and the extended format selection passed
on 76 files. The import needs no Discord or identity credentials.
The two focused runs are subsets of the total.

```sh
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE EPIPHYTE_HMAC_KEY EPIPHYTE_HMAC_SECRET EPIPHYTE_VESPER_GIF
export PYTHONHASHSEED=37577 TZ=UTC GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=
python -m mypy
ruff check .
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
ruff format --check aureole/ firstlight.py flow.py jadeweave/ scripts/aureole_*.py scripts/lumenflow_*.py scripts/jadeweave_*.py bench/jadeweave_cost.py bench/aureole*.py bench/lumenflow_*.py tests/test_aureole*.py tests/test_lumenflow*.py tests/test_jadeweave_contract.py tests/test_jadeweave_scene.py vesper/ voice.py scripts/vesper*.py bench/vesper*.py tests/test_vesper*.py
python -m pytest -q -ra tests/test_vesper*.py --tb=short
python -m pytest -q -ra '--ignore-glob=tests/test_vesper*.py' --tb=short
python -m pytest -q -ra
git diff --check 93d62540a2b79cbedd05a560f7669a6f6be5d757
```

A separate whole-tree `ruff format --no-cache --check .` reports 29
files on the reference and the same 29 paths here (exit 1 for both).
Nine contain changes in this branch. Comparing the complete proposed
edits, Ruff would add or remove the same 745 source lines on both
sides, counting duplicates per file and ignoring hunk positions.
The scoped formatting check
keeps the previous selection and includes the new modules, scripts,
benchmarks, tests and `voice.py`. No lint rules were disabled.

Use `python -m mypy` to read the repository's configured module list.
As a separate check, `python -m mypy --cache-dir=/dev/null .` replaces
that list with a directory walk. It stops before checking the sources
on both trees. It discovers `scripts/jadeweave_study.py` twice, as
`jadeweave_study` and `scripts.jadeweave_study`. This check is outside
the configured gate. The type check includes that script under its
existing import name.

* Both the [optical studies](../assets/reviews/vesper/manifest.json)
  and [literary matrix](../assets/reviews/vesper/voices.json) replay
  across processes. Test the GIF's optical planes, RGB samples, decoded
  frames, timing and file bytes. Reorder the English readings across
  different process salts and timezones. Cross all 512 genetic corners,
  every value of each allele, twelve real mutations and nine controlled
  replacements. The 12 × 19 matrix covers growth, loss, dormancy, bloom,
  guest and complete death.
* In [640 synthetic lives](VESPER.md#check-the-edges-of-the-design)
  the offline renderer produced 640 growth and 633 bloom files, all
  below 768 KiB. Seven blooms remained still, including one fully
  occluded cup and another with only nine indexed holds. A separate
  check with the writer and a local channel confirmed a single PNG
  per omission, with motion enabled or disabled. A shared palette
  keeps static pixels fixed but can exaggerate
  [steps within the light](VESPER.md#short-brightness-steps).
* All 72 Firstlight v2 PNGs and the 48 original equalities with v1
  remain. Regenerated the 52 Aureole review files and 988 source images.
  Rechecked 950 static keys, 108 Nord cases, 40 ring cases, 512 extra
  seed corners and 3,072 annual title and passage pairs. All 790 grown
  controls also match through diffuse light, reflected material and
  light, final RGB and PNG, including 210 water overlaps. The shared
  milestone paragraph changed in 588 of 1,134 annual panel controls.
  The 1,288 factual embed and alt comparisons match the merge.
  In a separate test a guest grew beyond its host. The text now avoids
  the unsupported comparison. Correcting a large guest's attachment
  description can require one replacement of the same PNG.
* Test cancellation before and after the writer, uncertain edit,
  response validation, reader and renderer pressure, expiry, full FIFO,
  rebind, reanchor, disconnect, process restart, earlier database
  upgrade, backup and recovery. No additional biological event or
  migration. The existing runtime must keep the same activity key.
  Current client behaviour, remote edit order and actual network time
  remain unverified.

### Vesper visual and literary review

Compare [two treatments](../assets/reviews/vesper/treatments.jpg),
[six first extensions](../assets/reviews/vesper/growth.jpg),
[six openings](../assets/reviews/vesper/flowers.jpg),
[two limits](../assets/reviews/vesper/limits.jpg) and
[twelve controls](../assets/reviews/vesper/stillness.jpg).
I find the moving veins clearer than the single cup. The shared GIF
palette still shows steps in dark gradients. Small previews can lose
the distinction between neighbouring cups. Read the
[twelve family comparisons](../assets/reviews/vesper/voices.md#twelve-actual-successions)
aloud. Some short openings recur and register can be hard to hear
in the quietest pairs. Final judgement belongs to the maintainer.

### Vesper measurements

Compare the [paired measurements](VESPER.md#measurement-protocol) on
the same cloud machine. Keep older results separate. All times exclude
Discord network traffic.

* **Ordinary work.** All 48 unchanged draws and uploads saved with
  the byte cache empty. All 42 changed files match in the endpoint replay.
  In 48 pairs the 16-guild median moves from 2.841 to 2.854 s (+0.44%).
  The interval still includes more than 5%. Both twelve-hour medians
  slightly exceed 3 s. Full panel median 18.92 → 32.80 µs.
* **Stills.** In 2,592 additional cold pairs the new call took longer
  1,273 times. Dense crown p95 462.3 → 477.2 ms. Both exceed 400 ms.
  With two 71,472-node hosts the median rises in four series, most recently by 0.9%. A small overhead remains possible.
* **Motion.** All 72 solo drawings inside the size limit reach their
  aims in the final repeat. With a concurrent large PNG, 40 miss
  their individual aims, one exceeds 3 s. A separate size sweep
  has 22 of 216 eligible clips over 3 s. Sampled extra RSS in the
  repeat peaks at 37.1 MiB alone, 80.7 MiB with the large PNG.
* **Delay.** With two large PNGs and eight additional readers, the
  scheduled p95 for a private defer rises in all three direct series.
  The last gives 43.80 → 64.24 ms and 20.08–28.88 ms with a movie.
  A separate two-still control gives 24.81 → 27.06 ms, with a much smaller gap and an interval spanning zero.
  Pooled loop p95 in the same comparison reaches 12.71 ms for two
  PNGs on B and 10.62 ms with a movie. Individual rounds can cross
  15 ms. One wake reaches 486.68 ms on the base.
* **Contention.** In twelve groups of 16 simultaneous extensions the
  bot omitted 180 of 192 movies. All 192 stills arrived. With 16 other
  posts the return edit for a single opening took up to 3.49 s beyond
  the local due time at the mock endpoint. The 40 failure and restart
  trials all finished on a confirmed current PNG.

### Lucent obligations

Vesper carried forward these six Aureole conditions. Their
[current status](#six-inherited-conditions) is tracked separately.

1. Bring the dense 218-node crown back towards 300 ms p95.
2. Aim below 2.40 s for the mixed 16-guild run.
3. Aim below 10 ms p95 from scheduled request to private `/plant`
   defer under comparable peak load.
4. Isolate and reproduce the rare loop stalls up to about 290 ms
   observed in Aureole. Include the new outliers reported in Vesper.
5. Improve anatomical legibility at 48 pixels.
6. Refine the apparent body size and distance to the water.

Add actual Discord GIF, autoplay-off, Reduced Motion and screen-reader
checks, reliable return to a current PNG, animation load on the intended
installation, the cumulative Firstlight and Clearwater upgrade and
full visual, biological and literary integration. A successful review
of one medium cannot release the whole installation.

## Earlier Aureole record

The following changes, timing observations and requests for decisions
describe the 1.5 review. Its merge is verified above. Keep the six
remaining conditions with Lucent.

## Aureole changes

* The [approved 1.5 step](ROADMAP.md) continues the current portrait.
  The preceding hold ended with the 1.4 review, verified Git merge
  and this commission. Follow [AGENTS.md](../AGENTS.md), the actual
  tests and Clearwater observation clock where earlier notes in
  [CLAUDE.md](../CLAUDE.md)
  describe Nord as the main image, wall time as growth time or a
  narrower test scope. Nord remains the historical painter. This
  review goes through one feature PR. No public issues.
* `aureole/1` uses the existing camera reserve across host and
  passenger. One exposure deposits premultiplied material, visible
  biological light and coverage. Factor out the room per channel.
  Keep both scatter fields. Hamming sampling avoids ringing on
  separated silver edges. Every 40 working pixels map to 17 in
  the new camera and three in the vertical mirror. The displaced,
  attenuated mirror can carry material with no biological light.
  The eight rims at y=508 follow the foot of the same exposure.
* Each of the nine existing fields supplies one normalized trait
  of the four nested gold strokes. Individual glints use independent
  local streams. The reserve sets framing. The late sky takes one
  of four small colour shifts at calendar quarters in UTC. Only
  the background responds. No invented branches, organisms or dates.
  No additional image input, service or runtime dependency.
* Public reconciliation and private defer precede the corresponding
  snapshot. The descriptor and painter share the same frozen inputs.
  The phase affects only grown keys. Confirmed `lumenflow/1` images
  refresh on ordinary delivery. `firstlight/2` and `rings/1` retain
  their keys. An unchanged receipt can bypass the byte cache, a text
  edit can retain its attachment and equal PNG content can survive
  a new semantic key. Keep all queue, cache and permit limits.
* Keep coordinates, growth, physiological light, moisture, voice,
  observation time, HMAC scope, commands, intents, storage, lifecycle
  transactions and history. Viewing stays biologically passive.
  Re-anchoring still has a separate route write. Neither the calendar
  nor water needs a key file, column, migration or scheduler of its own.
  The existing lock and cancellation rules still apply.

## Aureole verification

Local, offline tests in the existing environment with temporary
databases, fixtures and Discord mocks. CPython 3.11.18, Pillow 12.3.0,
zlib 1.3.1, discord.py 2.7.1, mypy 2.4.0, Ruff 0.17.8. The 1.4
checkout passed 1,549 tests in 183.40 s before this work.

```sh
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE
export PYTHONHASHSEED=37577 TZ=UTC
python -m mypy
ruff check .
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
ruff format --check aureole/ firstlight.py flow.py jadeweave/ scripts/aureole_*.py scripts/lumenflow_*.py scripts/jadeweave_*.py bench/jadeweave_cost.py bench/aureole*.py bench/lumenflow_*.py tests/test_aureole*.py tests/test_lumenflow*.py tests/test_jadeweave_contract.py tests/test_jadeweave_scene.py
python -m pytest -q -ra tests/test_aureole*.py --tb=short
python -m pytest -q -ra tests/test_firstlight.py tests/test_jadeweave*.py tests/test_lumenflow*.py tests/test_history.py tests/test_persistence.py tests/test_rings.py tests/test_restart.py tests/test_clearwater*.py tests/test_alt_text.py tests/test_bot.py tests/test_shutdown_e2e.py tests/test_wind.py tests/test_backup.py tests/test_quarantine.py --tb=short
python -m pytest -q -ra
git diff --check 67d4e7eceb01ef2ad87b01fcdf558f7028679e6f
```

* 1,610 tests passed in 244.58 s. No failures or skips.
  The two focused runs passed 60 and 498 respectively
  and overlap the full suite. One discord.py `audioop` deprecation
  warning per run. Mypy passed on 52 configured files. Lint,
  token-free import and the targeted format check (52 files)
  passed. The [reproduction commands](AUREOLE.md#reproduction) cover
  the paired renders and benchmarks.
* All 72 Firstlight v2 files, decoded rasters and semantic keys
  reproduced. All 48 original v1 equalities remain. The 24 differences
  are exactly the earlier high-water seed changes. Additional agreement
  at 512 extreme genomes, 108 Nord renders and 40 ring projections.
  Of 950 prior keys, only the 790 grown projections changed. Replayed
  588 recipes through split growth and serialization. Earlier body and
  image bytes, stable-clock archive metadata, digests and life events
  agreed. The stopped upgrade tests used disposable copies only.
* 512 joint corners, all 128 values of each allele, real successor
  mutations and fixed-detail controls exercise the inherited signature.
  The contour, bounds, light and coverage tests include a living
  passenger on dead tissue and a fully dead exposure. Compare
  [36 neutral reconstructions](../assets/reviews/aureole/neutral.csv)
  with the earlier room. They retain the ordered patches and direct
  sources. The small differences on recomposition are measured
  [here](AUREOLE.md#checks-on-the-separation).
* Two independent processes with different time zones and hash seeds
  agreed on all 988 single images and [52 review files](../assets/reviews/aureole).
  Replayed the past Lumenflow gallery, including the 971 raw files,
  and checked it against the earlier release. The native control in
  the older cost harness exposed a stale sample grid. Both the crop
  and allocation now use the actual study grid. The older timer also
  clears the new sky and includes room composition. The corrected
  control and cold-path checks pass.

### Aureole visual review

* Compare [three treatments](AUREOLE.md#three-rooms), the
  [72-cell matrix](../assets/reviews/aureole/matrix-1.jpg),
  [direct pairs](../assets/reviews/aureole/paired-1.jpg),
  [families](../assets/reviews/aureole/family-1.jpg),
  [four growth sequences](AUREOLE.md#the-first-extension),
  [water source](../assets/reviews/aureole/optics-1.jpg),
  [root series](../assets/reviews/aureole/roots.png) and
  [nine portraits](../assets/reviews/aureole/selection.jpg).
  The full [visual index](AUREOLE.md#visual-review) includes the old
  hosts, dry and silver bodies, scars, actual flowers and guests.
* My reading is that gold, mist and pool now belong to the same
  world on both sides of the first extension. The seed opens into
  a visibly different anatomy. The greatest trade is the smaller
  apparent crown. Examine the gap under high branches, the reflected
  fine roots, 48-pixel previews, dense leaves against the gold and
  subtle family resemblances. No live client checks. The final
  judgement belongs to the maintainer.

### Aureole measurements

New same-machine comparisons with the 1.4 merge. Values in
milliseconds except where stated. These are local Linux tests with
mock delivery. [Methods, full tables and limits](AUREOLE.md#measured-cost)
include the older comparison tools, separate cold and warm runs,
profiling, the two repetition blocks and peak sampling.

* Two series of 48 alternating cold pairs per size. Seven out of
  eight sizes meet their p95 target. First extension 162.8 → 157.1.
  Largest host and guest 1,049.4 → 1,029.5. The 1.5 medians are
  97.7 and 801.1 respectively.
* Including the extra dense runs gives 624 pairs at 218 nodes with
  160 blades. Cold p95 372.8 → **397.2**. Both miss 350. One block
  exceeded 400 in both editions and a second in Aureole. Leaving out
  any one block gives 375.8–403.3 for 1.5. Warm p95 for the two size
  series together was 411.1, for all ten blocks 363.9. The original
  dense target of 300 stays open for Lucent.
* Seven instrumented cases with 24 draws each give medians from
  26.1 to 30.0 for the room and water, 40.0 to 50.3 including
  separation. The dense membrane and mesh together cost about 82.
  Reuse four skies. Limit the raster areas and sample highlights
  over adjacent chords. Keep the existing PNG encoder.
* The grown 72-image matrix reached 246.4 KiB p95 and 251.1 maximum.
  Across all 762 Aureole files the largest was 287.7 KiB. The
  twelve direct pairs rose from 163.3 to 220.0 median. Keep all
  existing byte limits.
* At 71,472 + 8,260 nodes additional sampled RSS stayed within
  42.2 MiB for one and 81.0 MiB for two drawings in two blocks.
  Maximum workload p95 of loop delay in the first block was
  8.21 → 7.65 and in the second 7.71 → 6.35. All six loads met
  15 and the 1.5× criterion in both. The longest single pause of
  290.46 occurred in the first Aureole block. The repeated peak
  on the same pair was 65.53. The cause remains open.
* With two painters and eight further private readers, the largest
  input reached 23.728 → **16.153** scheduled-to-defer p95 across
  384 deadlines per edition. Both miss 10. From handler entry the
  p95 was 0.0462 → 0.0664. Traced acknowledgements in 1.5 all
  preceded the first sky. The shorter trace and one dense block
  exceeded 1.5× their controls. The combined regular runs for each
  body were below that ratio.
* 48 independent paired runs for 16 guilds. Median of run medians
  2.344 → **2.434 s**, +3.85%. Within 10% and 3.0 s, over the
  2.40 s aim. Biological time 230.0 → 222.1. All 48 unchanged
  renders and uploads were skipped in every run even with empty
  bytes and after expiry. In a separate quarter crossing only
  11 grown attachments changed. Four seeds and a ring kept their
  projections. 48/48 skips on each side.

Please decide on the dense, mixed and private timing exceptions and
the isolated stalls. Neither measured timing nor visual review here
establishes readiness for production.

## Earlier Lumenflow record

The following changes and measurements describe the 1.4 review.
Use the merge evidence above for its present status.

## Lumenflow changes

* [The 1.4 commission](ROADMAP.md) covers the living portrait, the
  high-water seed, their delivery and offline evidence. This supersedes
  the earlier pause at 1.3 and the original Nord live view in
  [CLAUDE.md](../CLAUDE.md). The historical renderer stays as evidence.
  Follow [AGENTS.md](../AGENTS.md) and actual offline tests beyond
  the early pure-logic description in [CONTRIBUTING](../CONTRIBUTING.md).
  The handoff is one feature PR. No per-finding issues.
* `lumenflow/1` lights the Jadeweave body. Keep structural width based
  on all ends. Count optical support only through living connections
  with a reverse pass. For `k` connected tips a living node receives
  `1 − 0.74 × 0.54^k`. Dead segments contribute zero. A resting stem can
  glow. Zero moisture turns off all biological light. The passenger
  has its own field and light can transmit through a foreground leaf.
  For grown sources, round `E = 8p / (3q + 5p)` only once for input
  `m = p/q`. This prevents a small decrease at adjacent binary64
  readings. All 102,074 pairs checked preserved order. The seed uses
  the same curve with v1's exact evaluation order for compatibility.
* Use the existing sections, folded blades and flower decisions.
  The central vessel, secondary veins, seven pairs of hanging fibres
  and small warm cups share occlusion and two bounded scatter fields.
  The voice threshold is unchanged. The fan starts at the host base,
  tapers to transparency and disappears at zero spread. Dead wood
  reflects silver. No tissue gains a date of death or a new signal.
* `firstlight/2` compresses the lamp between the fibres of an already
  bright core, after the water has sampled v1. The original 72 exposures
  retain 48 identical PNGs through moisture 0.40. All 24 at 0.75
  and 1 change only inside `[197, 280) × [205, 293)`. Across those 24
  there are 70,842 changed pixel positions. At full water the mean count
  of core pixels with luma ≥254 fell from 232.25 to 0.83.
* Keep ring precedence, `rings/1`, the Nord `nord/85070cc` capture
  path, existing archive bytes and the streamed body digest. Only
  the live seed and grown keys change domain. [Clearwater](CLEARWATER.md)
  still compares the confirmed attachment, text and panel separately.
  Both grown code paths reject nonfinite readings before clamping.
  Otherwise a NaN could look like full water or full root spread.
  Pass the same private snapshot to the worker for both faces, image
  key and alt text. Retain the permit until the worker completes,
  including on cancellation. Yield during long hashes. Overlapping
  workers on one frozen body share its active traversal. They still
  build separate keys for distinct exposures and retain no digest
  after the traversal. Different bodies proceed independently. The existing
  pool, queue, cache and retry limits remain in place.
* No change to growth, coordinates, moisture, treatment of time,
  HMAC scope, gateway intents, biological transactions, locks, storage,
  commands or dependencies. Viewing stays passive. No additional key,
  schema change or upgrade procedure for 1.4.

## Lumenflow verification

The tests use the same local Python, Pillow, SQLite and tool versions
as [the 1.3 record](#jadeweave-verification) below. All data are
synthetic. No Discord connection or production files. The GitHub
preflight and handoff are separate. From the project root, after
activating `.venv` and unsetting the token and key file, run

```sh
python -m mypy
ruff check .
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
ruff format --check firstlight.py flow.py jadeweave/ scripts/lumenflow_*.py scripts/jadeweave_*.py bench/lumenflow_*.py bench/jadeweave_cost.py tests/test_lumenflow*.py tests/test_jadeweave_contract.py tests/test_jadeweave_scene.py
python -m pytest -q -ra tests/test_lumenflow*.py --tb=short
python -m pytest -q -ra tests/test_firstlight.py tests/test_jadeweave*.py tests/test_history.py tests/test_persistence.py tests/test_rings.py tests/test_restart.py tests/test_clearwater*.py tests/test_alt_text.py tests/test_bot.py tests/test_shutdown_e2e.py --tb=short
python -m pytest -q -ra
git diff --check c87b8cb6fa48c45d0a54cf82208c45dd19946e0b
```

Baseline 1.3 had 1,504 passes in 124.01 s. On `b51ff09` the five new
files had 45 passes in 40.96 s. The targeted preservation run had
399 in 75.75 s. The complete run had 1,549 in 185.03 s, with no
failures or skips.
Each run reported discord.py's existing Python 3.13 deprecation warning
for `audioop`. Mypy passed on 37 source files. Ruff passed, with 29
files also checked for formatting. Import and diff checks passed.

The [reproduction commands](LUMENFLOW.md#reproduction) cover the historical
renderers, two salted gallery runs and all seven new benchmark modes.
The original Firstlight and Jadeweave reviews are unchanged. The old
export reproduces all three 1.3 golden portraits. Current tests check
their decoded RGB witnesses separately from the new ones. Nord history,
succession, annual rings, restarts and offline delivery retain their tests.

A separate reverse replay broke each growth interval into smaller
steps and round-tripped each body through JSON. Two local interpreters
reproduced the 950 manifest entries byte for byte and the 21 diagnostic
planes in decoded RGB. The diagnostic now accepts a PNG opened directly
as well as the working RGB class. It rejects a one-channel change, wrong
dimensions or wrong mode. Across both trees, 108 calls to Nord agreed
in bytes, and 40 annual cross-sections agreed in bytes and keys.
Every live comparison used a new key, including unchanged seed pixels.
In two synthetic succession controls with matched capture times,
both portraits, all three events and the successor were identical
across revisions, field for field.

### Lumenflow visual review

Two fresh processes with different hash seeds produced identical
[41-file galleries](../assets/reviews/lumenflow) and 971 lossless
images each, including 21 diagnostic planes. I inspected the private
square emblem and banner. No private art is in the tree. Three optical
designs on twelve common states gave Lumenflow better separation of
the bright ribs in a dense fan than Opal and a more legible resting
stem than Filaments. The [review](LUMENFLOW.md#visual-review) includes
72 grown portraits, 12 direct pairs, six voice levels, silver, nectar,
the seed matrix, four growth sequences and all 512 genetic corners.
Review the loss of the seed scene at first growth. At 48 px the old
guest and fine scar ends can disappear. On the oldest hosts the
longest roots can draw attention away from the crown.

### Lumenflow measurements

The [paired trials](LUMENFLOW.md#measured-cost) use the local 1.3
export as the control. The first 24 pairs and the next 48 met the
eight main size targets. Three of the four seed cases in the second
series exceeded 250 ms p95. Filtering disjoint dust regions and skipping
empty margins left every tested v2 PNG identical, including a further
512 genetic extremes. In the [third series](LUMENFLOW.md#third-paired-series)
all four seed p95s were under 228 ms. Across 72 interleaved calls the
seed p95 fell from 283.6 ms on v1 to 229.5 ms on v2.

In the third 48-pair series **the 218-node crown missed its target**.
It took 335.2 ms p95 against 300 ms, within the 400 ms review limit.
The two earlier 1.4 p95s were 293.3 and 277.4 ms. Sixteen fans of
ten leaves each cost much more to sample than the optical graph.
The 2,092-node fruit case reached 466.0 ms p95. At 71,472 nodes plus
8,260 guest nodes the p95 was 855.6 ms. At this scale body analysis,
projection and edge runs dominate. PNG p95 was 253.9 KiB across 716
grown Lumenflow exposures.

In that series two large paints added 83.45 MiB sampled peak RSS. Loop p95
was 5.91 → 6.98 ms, with a new maximum of 43.57 ms. With eight competing
private reads, scheduled-to-defer p95 fell from 179.07 to 26.69 ms.
Reply p95 rose from 2.62 to 3.10 s. Long individual pauses remain.
Across 21 ticks on 16 guilds, median biology took 231.79 → 227.18 ms
and the median through ordinary delivery rose from 2.05 to 2.27 s.
Four individual 1.4 ticks exceeded 3 s. The median of seven run
medians stayed below 2.4 s. In each run the three unchanged passes
saved all 48 paints and uploads even after clearing cached bytes.
These are local mock timings.

An additional 120 pairs on each of the dense and fruit cases gave
306.2 and 303.8 ms p95 on 1.4. Equivalent variations of the blade
operations gave little benefit. A change to the grown PNG encoder
saved 16,311,535 bytes across 716 exposures. All 971 RGB images still
match. The new median / p95 / max sizes are 197.5 / 232.2 / 264.3 KiB
for all 716 grown exposures and 142.5 / 194.6 / 205.2 KiB for the
72 grown matrix frames. The 72 seed v2 frames retain their previous
267.6 / 275.8 / 278.8 KiB. No changes to the archive encoders.

Also run the established probes separately in each tree with a fresh
external output path for the first command. The last line represents
five runs per tree in alternating pair order.

```sh
python bench/bench.py "$out"
python bench/seed_cost.py render
python bench/continuity.py 11888
python bench/clearwater_cost.py 16
python bench/jadeweave_cost.py art --repeat 2
python bench/jadeweave_cost.py series first dense 71472 --repeat 6
python bench/jadeweave_delivery.py
```

In the first round, the existing mixed probe gave 1.87 → 2.16 s as the median of five
per-run medians with its own observation times. The 16-guild synthetic
tick used 80 statements, 16 commits and no Discord calls on both
sides. Continuity replayed the same 11,926-node body with the same
41,444-byte Nord picture. The private evidence includes raw samples,
an extra matched seed probe and seven paired repeats of the one-year
ticker in `bench/compare_loop_lag.py` (median p95 3.46 → 3.45 ms).
Generated pictures and performance results still require human review
and later validation under deployment conditions.

### Measurements of the handoff code

The [fourth series](LUMENFLOW.md#handoff-measurements) on `b51ff09`
used 48 fresh alternating pairs for each of the 23 subjects. Only
the dense 218-node crown missed a size target. The measured p95
was **305.2 → 330.4 ms** against 300 ms. The two sides had four
and three individual calls above 300 ms respectively. None
reached 400 ms in this series. In 120 further pairs, each edition
had seven calls above 300 ms, including one above 400 ms. The p95
went from 313.89 to 303.21 ms, below the 400 ms review limit.
The maximum went from 466.83 to 535.04 ms. The median paired
increase was 6.18 ms. The missed 300 ms goal needs a decision.
The 71,472-node host with its guest took 639.0 → 754.1 ms median,
852.9 → 942.0 ms p95.
All four seed p95s were under 208 ms in 1.4.

With the largest body, one or two parallel paints added 44.86 or
83.41 MiB of sampled peak RSS. The double load gave 6.40 → 5.94 ms
loop p95, 11.88 → 11.71 ms p99 and 52.30 → 96.04 ms maximum.
Seven of 12 rounds had pauses over 30 ms. With another eight private
commands the scheduled-to-defer p95 was 218.74 → 6.82 ms and reply
p95 was 2.80 → 2.30 s. Individual wakes reached 201.94 ms under
that extra load. At 218 nodes the reply p95 rose by about 73 ms.

In the 16-guild trial the median across 21 ticks went from 199.15
to 194.86 ms for biology and 1,837.06 to 2,270.53 ms through
delivery. The median of seven run medians went from 1,806.41 to
2,360.38 ms. One tick reached 3,246.34 ms with 2,994.30 ms covered
by paint calls. The unchanged passes saved all 48 renders and uploads
per run. This leaves little margin for more work at the 2.4 s goal.

The latest repetition of the original seed test gave 278.39 →
241.30 ms p95 on 72 timed draws. The original 16-guild and continuity
tools retained their SQL counts, stored body size in nodes and Nord
file size. The original mixed trial gave 2.19 → 2.02 s through
delivery, again using five run medians and each run's own clock.
The separate one-year ticker probe gave a median p95 of
4.76 → 4.33 ms in seven pairs. Use the common observation clock
above for the delivery budget.

## Earlier Jadeweave record

The 1.3 changes and results below describe the previous live portrait.
See [Lumenflow](LUMENFLOW.md) for the current domains, materials,
measurements and reproduction commands.

## Jadeweave changes

* `render.projection` chooses rings first, then an actual Firstlight germ,
  otherwise Jadeweave. This replaces the earlier grown Nord rule in
  [CLAUDE.md](../CLAUDE.md) for current portraits only. It follows the
  [approved 1.3 scope](ROADMAP.md). No fallback to Nord on failure.
* Derive a common camera, ordered runs and tapered sections from every
  parent edge. Dead and woody ends count toward branch support. Keep the
  host index, forks and material transitions. Fold a translucent two-sided
  membrane at each selected leaf slot. Resolve occlusion by stable depth.
* The same organ rules inform the description. A bare living axis stays
  bare. Preserve the existing bloom, seed-head, wind and root decisions,
  the passenger's own tissue and the annual view. New grown keys include
  `jadeweave/1` and runtime identity. Seed and ring keys are unchanged.
* The [Clearwater delivery contract](CLEARWATER.md#fingerprints-and-cache)
  still applies. No change to signal eligibility, the biological clock,
  growth, persistence, transactions, locks, commands, intents, dependencies
  or resource limits. A 1.2 installation needs no new schema or key.
* The Firstlight review generator now calls the legacy painter explicitly
  for its historical final comparison. All existing Nord pixel witnesses
  still test the old picture. New witnesses cover real first growth,
  drought and bloom. Archived bodies and images stay in their original
  format, including future final captures.

## Jadeweave verification

Offline, on the host in [the cost report](JADEWEAVE.md#cost-on-the-test-host).
CPython 3.11.18, SQLite 3.53.1, discord.py 2.7.1, aiohttp 3.14.3,
APScheduler 3.11.3, Pillow 12.3.0, pytest 9.1.1, Hypothesis 6.170.5,
mypy 2.4.0 and Ruff 0.17.8. The implementation and checks used local
software and synthetic data. The GitHub handoff is separate.

```sh
source .venv/bin/activate
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE
python -m pytest -q -ra
python -m pytest -q -ra tests/test_jadeweave*.py --tb=short
python -m pytest -q -ra tests/test_firstlight.py tests/test_history.py tests/test_persistence.py tests/test_clearwater*.py tests/test_alt_text.py tests/test_bot.py --tb=short
python -m mypy
python -m mypy bench/clearwater_cost.py bench/bench.py bench/continuity.py scripts/firstlight_review.py bench/seed_cost.py
ruff check .
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
python scripts/firstlight_review.py ../jadeweave/final-seeds
diff -qr ../jadeweave/before-seeds ../jadeweave/final-seeds
python scripts/jadeweave_review.py assets/reviews/jadeweave --full ../jadeweave/frames
python scripts/jadeweave_review.py ../jadeweave/replay
diff -qr assets/reviews/jadeweave ../jadeweave/replay
python bench/bench.py /workspace/jadeweave/tested
python bench/seed_cost.py render
python bench/continuity.py 11888
git diff ebdac42e593addf1ac55bfa3626c12a167cf2a42 --check
git status --short --untracked-files=all
```

These are the original run paths. Use [fresh paths and the full cost
commands](JADEWEAVE.md#reproduction) when reproducing. Gallery generation
refuses to overwrite a directory. The private checks also replayed the
frame manifest by calling the existing simulation functions independently.

* Fetched 1.2 base **1,458 passed in 94.45 s**. Jadeweave **1,504 passed
  in 125.69 s**. The 46 new cases passed separately in 15.07 s.
  The focused legacy and integration selection passed all 314 cases
  in 22.59 s. No failures or skips. The existing discord.py
  `audioop` deprecation was the only warning.
* Mypy passed on 28 configured files and the five older scripts above.
  Ruff and the secret-free import passed. A separate `python -I -S`
  import of geometry and presentation needed neither Pillow, SQLite
  nor Discord. No existing checks were disabled.
* Repeated hash salts, restarts, genealogy, edge coverage, terminal
  support, scar taper, degenerate coordinates, a 24,000-node chain and
  the two-year synthetic body are covered. An additional offline
  sweep grew all 512 low/high combinations of nine alleles under
  controlled inputs. All rendered at full voice with wind, from 3 to
  3,382 host nodes, with at least 15 px between changed pixels and the
  frame edge. This samples extreme genes, not all possible structures.
* All 86 Firstlight replay files, including 72 matrix entries and the
  four versioned images, matched the 1.2 replay byte for byte. Additional
  direct runs of the actual base code matched all 12 Nord pairs, 30
  closed seeds and 40 square cross-sections. All 12 grown keys changed,
  while closed seed and ring keys matched. The archival drawing and
  annual code from `render_legacy` to end of file are unchanged.
* Real disposable migrations, restart, receipt replacement and reuse,
  cache errors and cancellation, historical digests and passive
  interactions passed offline. The 11,926-node continuity probe retained
  the 41,444-byte historical portrait size and the same storage deltas.
  No live Discord or production migration. The existing application
  interfaces require no new platform permission or client feature.

### Jadeweave visual review

Both supplied originals were inspected privately. The [plates and
observations](JADEWEAVE.md#visual-review) cover 72 moisture cells,
12 paired comparisons, four eight-frame growth sequences, nine successor
pairs, 16 life states, a graph-to-portrait comparison, posture, large
crops and six unaltered portraits. Both gallery runs matched exactly.
The [manifest](../assets/reviews/jadeweave/manifest.csv) identifies 223
full frames. The [index](../assets/reviews/jadeweave/plates.csv) covers
27 versioned images. No original reference is included.

Folded relief gave better separation than broad washes in crowded crowns.
The first extension now keeps the seed's curved, translucent planes and
warm seams. It still loses the surrounding gold and water. A sparse dry
axis can be very bare. At 48 px the silhouettes survive while many small
scars and veins disappear. On the oldest tree the long prongs and crowded
base are real. Final artistic acceptance and a real Discord client check
remain with the maintainer.

### Jadeweave measurements

The [paired series and full breakdown](JADEWEAVE.md#cost-on-the-test-host)
use 24 cold calls per route and case. On this host the p95 was 91.8 ms
at the first two nodes and 254.3 ms for a dense 218-node crown. At
1,449 / 4,112 / 11,926 / 37,762 / 71,472 nodes the standard Jadeweave
p95 was 257.2 / 257.1 / 349.5 / 456.1 / 729.1 ms. The main series met
the targets. The matrix p95 was 207.3 KiB. No observed PNG exceeded
the 1 MiB cache entry limit.

With one and two simultaneous jobs on the largest input the measured
additional RSS was 32.02 and 58.33 MiB. Pooled loop p95 was 4.25 and
6.19 ms respectively. The two-worker p99 was 12.40 ms and maximum
43.79 ms. The independent single-worker alternating harness recorded
one 63.64 ms delay. A warm lookup still needs an exact body digest.

In three fresh process pairs the 16-guild mixed biological median rose
from 193.48 to 240.57 ms. The median including real images and mock
delivery rose from 834.27 to 1,919.71 ms. Each trial skipped all 48
frozen refreshes, including 36 grown portraits, after clearing the PNG
cache. The existing dry test still avoided all 48 uploads. Host
variability and the small synthetic population limit extrapolation.

## Earlier Clearwater record

The following changes and measurements describe the 1.2 review.
The merge state at the top supersedes its review-time status.

## Clearwater changes

* Keyed guild and signal pseudonyms, offline conversion of all four activity
  keys, persistent contribution windows, finite replay protection and a
  single transaction per admitted input. Only eligible metadata counts.
* A minute pulse checkpoints observed seconds. Cross an observed hour before
  admitting a newer event. Pause over unknown periods. Preserve actual
  calendar years, cold-start sample and biological history.
* Validate body, clock, ledger, predecessor and archive. Guard every guild
  connection and reject former writers. Separate biological, input and
  routing writes. Publish durable state before propagating cancellation.
* Bound ordinary delivery and rendering independently. Keep a receipt,
  skip unchanged output, retain files on embed-only edits, reconcile on
  restart and handle uncertain POSTs without blind retries.

## Clearwater verification

Offline on AMD EPYC 9V74, four CPU equivalents, 16 GiB cgroup memory,
Linux, CPython 3.11.18, SQLite 3.53.1, discord.py 2.7.1, Pillow 12.3.0,
aiohttp 3.14.3 and APScheduler 3.11.3. No new runtime or test packages.
pytest 9.1.1, Hypothesis 6.170.5, mypy 2.4.0, Ruff 0.17.8.

```sh
source .venv/bin/activate
unset EPIPHYTE_TOKEN
python -m pytest -q -ra
python -m pytest -q -ra tests/test_clearwater*.py --tb=short
python -m mypy
python -m mypy bench/clearwater_cost.py bench/bench.py bench/continuity.py scripts/firstlight_review.py bench/seed_cost.py
ruff check .
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
python scripts/firstlight_review.py /workspace/clearwater/visual
diff -qr ../review/visual ../clearwater/visual
git diff 3259b4e --check
```

Baseline **1,369 passed in 75.54 s**. Clearwater **1,458 passed in 80.09 s**,
zero failures or skips. The 89 new cases passed separately in 5.04 s. The sole
warning was the existing discord.py `audioop` deprecation. Mypy passed for
16 configured files and the five scripts above. Ruff and secret-free
import passed. No rules were removed. Compose configuration validated on
a disposable copy with an empty environment file. No image build or live
Discord call. All 72 Firstlight matrix entries and the entire local review
directory matched the previous run byte for byte. The small-scale and
transition sheets still show the same closed silhouette and the existing
first growth boundary. All 102 local links and images resolved, including
16 anchors. All 13 operating shell blocks passed Bash syntax checks.
The documented local command sequence ran on three isolated files, with
restoration and erasure checks on additional disposable copies.

Tests cover cumulative and already captured migrations, verified copies
and restores, a new installation, refusal of old writes, rollback, invalid
provisioning and malformed local state. Clock tests include lost visibility,
voice, tentative tails, late input, restart across calendar years, failures
and dead waits. Blocked painting, delayed REST, cancellation, bounded queues,
retry, a rebind during POST, shutdown during succession and SIGTERM/SIGKILL exercise
the ordering rules. Adapters now use commissioned fixtures, real observed
boundaries, pseudonymous keys and narrow writes. Historical body, life,
schema and pixel references did not change. Legacy schema checks still
apply before commissioning.

## Clearwater measurements

These are new local measurements. The Firstlight section below reports
earlier runs. The following commands use synthetic plants only. Specify a
new output label for the general harness and use an external directory for
the comparison module.

```sh
python bench/bench.py /workspace/clearwater/repeat
python bench/seed_cost.py render
python bench/continuity.py 11888
git show 3259b4e:render.py > /workspace/clearwater/render_old.py
python bench/compare_loop_lag.py /workspace/clearwater/render_old.py 7
python bench/clearwater_cost.py 16
python bench/clearwater_cost.py 100
python bench/clearwater_cost.py 1000
```

The general harness on the merge and the final repeat use the same synthetic
16-body distribution. Firstlight took 2,007.3 ms including 16 mock edits.
Clearwater took 144.6 ms for life alone with 16 confirmed step requests
and zero inline Discord calls. These two scopes differ. The additional
paired trial below separates them by timing three rounds in each checkout
with warmed SQLite connections, once with delivery suppressed and once
through the last mock response. Time was staged just before a due step.
The dry comparison excludes each first delivery. All table times are ms.

| Local comparison | Firstlight merge | Clearwater |
| --- | ---: | ---: |
| Mixed biological round only, median | 167.16 | 133.47 |
| Mixed round through mock delivery, median | 2,178.24 | 1,496.07 |
| Dry follow-up round through mock delivery, median | 2,752.49 | 28.25 |
| Dry follow-ups, uploads / edits / PNG bytes over 48 steps | 48 / 48 / 12,101,253 | 0 / 0 / 0 |
| General harness step pass, counted SQL / commits | 48 / 16 | 80 / 16 |
| One message, counted SQL / commits | 3 / 3 | 10 / 1 |
| Fresh process load, ms / resident MiB | 90.7 / 26.8 | 276.9 / 31.6 |
| 11,888-node private ack p50 / p95 | 0.21 / 0.38 | 0.18 / 0.36 |
| Same snapshot completion p50 / p95 over 15 calls | 164.38 / 191.80 | 11.09 / 13.68 |
| 72 cold seed paints p50 / p95 / max | 171.44 / 214.52 / 245.77 | 169.08 / 230.74 / 255.06 |
| 37,762-node loop delay, median p50 / p95 / max of 7 pairs | 5.27 / 6.99 / 71.56 | 5.28 / 7.12 / 80.11 |

SQL counts include explicit BEGIN and exclude reads, PRAGMAs and trigger
internals. The new proxy also observes statements inside connection context
managers. Warm private reuse needs identical inputs. The test pauses the
Clearwater snapshot. A wet, actively evaporating plant can miss on every
view. Cold seed size stayed at median 267,083.5 bytes. Another run gave
175.16 / 252.53 / 360.16 ms. No claim of faster cold painting or better
tail latency. Unchanged drawing code still competes for the GIL.

| Nodes | Validate | Image key | JSON write | JSON read | Paint |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 11,926 | 13.12 | 7.37 | 47.66 | 50.57 | 169.25 |
| 37,762 | 51.39 | 57.67 | 166.12 | 217.97 | 512.52 |
| 71,472 | 94.11 | 59.11 | 328.43 | 489.56 | 938.14 |

Means of five runs below 20,000 target nodes and two above. Full-model
operations do not run on each message. At 11,926 nodes the separate
Firstlight continuity harness measured 482.94 ms for backup, capture and
verification, 436.77 ms for succession and 2,363,392 added bytes at capture.
This isolates the historical phase. It excludes keyed commissioning.

### Population and delivery

The final [population harness](../bench/clearwater_cost.py) repeat used
three due rounds after cold delivery. Real SQLite, ten synthetic old authors
per guild, mocked Discord. At 16 guilds all pictures were real. The larger
populations used four-byte mock paintings to isolate scheduling and database
work. One initial POST waited while another plant advanced, then waited one
more second. In the 16-dry trial that step took 15.51 ms and nine other
channels finished before release. The ordinary queue peaked at 64 for the
larger trials. The 50-caller saturation test reached eight admitted and two
running paints. No backlog remained at shutdown.

| Population | Life median | Through delivery median | Loop p50 / p95 / p99 | Peak KiB | Clean close |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 dry | 32.43 | 35.73 | 0.26 / 2.59 / 4.78 | 84,468 | 6.50 |
| 16 wet | 37.75 | 865.05 | 0.21 / 2.31 / 4.56 | 107,928 | 4.64 |
| 100 dry | 220.04 | 244.21 | 0.12 / 0.82 / 1.42 | 80,048 | 16.17 |
| 1,000 dry | 1,381.81 | 1,586.58 | 0.17 / 0.83 / 1.11 | 348,416 | 140.75 |

Cold dry delivery made 16 paintings and uploaded 4,033,751 bytes. The next
48 steps needed zero paints, cache lookups, edits and uploads. The 48 wet
steps required 48 paints, edits and uploads, 5,128,781 bytes. Thirteen bodies
extended. Repeated private seed views took 179.01 ms cold and 1.37 ms warm
median, with 14 hits, one miss, 251,849 cache bytes and a 0.03 ms median
defer. SQL row changes for the three dry passes were 214 / 64 / 64 in
31 / 16 / 16 commits. The first includes expiry of stale fixture activity.

| Guilds | Upgrade incl. backup | Startup | Open guild handles | Database bytes before → after |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 21.97 | 3.53 | 8.30 | 94,208 → 167,936 |
| 100 | 51.94 | 12.07 | 73.72 | 163,840 → 286,720 |
| 1,000 | 291.03 | 74.29 | 1,283.99 | 946,176 → 1,703,936 |

These founders already had germination events. The upgrade measures
conversion, zero-clock initialization and verification without an expensive
missing-portrait batch. Each population runs in a separate process, wet
after dry for 16. The 1 ms probe includes cold delivery. At 1,000 guilds
peak delay reached 61.47 ms and 3,000 dry steps needed no new pictures.
Another 1,000-guild run gave 1,458.86 ms median biological time and a
137.32 ms close. Connection count, WAL synchronization, large archives and
paint cost matter. These are local trials, not production capacity promises.

## Earlier Firstlight record

The following Firstlight sections retain the measurements and decisions
from the 1.1 review. Use the Clearwater contract above for current behavior.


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

The maintainer can now review Lucent, including the unresolved
performance decisions, art, language and deployment evidence.
Merge, a stopped installation, live checks and any public motion
require their own decisions. Keep motion off. There is no
authorisation to begin Everroot.

## Roadmap progress

| Update | Name | State |
| --- | --- | --- |
| 1.1 | Firstlight | MERGED |
| 1.2 | Clearwater | MERGED |
| 1.3 | Jadeweave | MERGED |
| 1.4 | Lumenflow | MERGED |
| 1.5 | Aureole | MERGED |
| 1.6 | Vesper | MERGED |
| 1.7 | Lucent | READY FOR REVIEW |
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
