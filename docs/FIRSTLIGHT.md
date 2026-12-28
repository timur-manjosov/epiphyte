# Firstlight design and operating contract

This records the 1.1 design. For a live writer use the [Clearwater contract](CLEARWATER.md)
and [cumulative upgrade](../DEPLOY.md#firstlight-upgrade). The 1.1 capture alone
is insufficient for 1.2.

**1.4 update.** [Lumenflow](LUMENFLOW.md#firstlight-refinement) changes
only the high-water core of the live seed. This page and its plates
record v1. A checkout of the [Jadeweave merge](https://github.com/timur-manjosov/epiphyte/commit/c87b8cb6fa48c45d0a54cf82208c45dd19946e0b)
reproduces v1. The same seed review command in the 1.4 tree renders v2.
The [paired records](../assets/reviews/lumenflow/firstlight.csv) give
both sets of PNG digests. The archival capture contract below still applies.

**1.5 update.** [Aureole](AUREOLE.md#the-first-extension) keeps the
v2 seed and its key. The four growth sequences there show the first
real extension under each of the new skies.

## Continuity model

The current authority remains one `plant_state` row per guild plus that
individual's `yearly_ring` rows. The serialized tree includes seed, lineage,
stats and nested epiphyte. Its ordered tip cache and genomes are derivable.
Delivery metadata, personal ledgers, prose and transient wind stay outside
history. No simulated time, coordinates, stats or moisture samples change
during capture.

Two additive SQLite tables use format 1.

* `plant_portrait` holds one **baseline** per existing readable plant and
  one **final** snapshot per departing generation. Key by guild, generation
  and kind. Preserve original body JSON, sorted annual records, dead-phase
  count, moisture sample and its timestamp, explicit capture time, effective
  moisture, aggregate root input, still-air convention, renderer and runtime
  provenance, PNG bytes and an integrity digest. A capture is a newly
  rendered portrait. Prior Discord attachments, wind, exact times of old
  deaths and unobserved intervals remain unknown.
* `life_event` keys a fact by guild, generation, biological step and kind.
  Include seed and observation time. The only extra payload is a count of
  lost main-body nodes on a step. Record real germination or a baseline,
  first extension, bloom onset, seed formation, settlement, loss, death and
  succession. A pre-existing bloom or scar at baseline has no inferred onset.

The bot must see a durable origin for each readable life before activation.
A legacy origin requires a completed portrait and corresponding event.
Quarantined rows remain untouched. A new empty file has nothing to capture.
Use a verified backup and a stopped writer. Stage portraits on a single WAL
read snapshot before publishing them together. Retry the whole batch after
interruption. No partially captured population may go live.

Commit each growth step with its year and derived facts. At succession
render the actual stored predecessor before taking SQLite's writer lock.
Check the snapshot again, then commit portrait, events, replacement and the
existing four resets together. An image or transaction failure keeps the
predecessor. This trades one rare wait for a complete image with no pending
jobs, renderer retention queue or external file consistency problem.

## Commissioning and verification

Follow [the stopped-writer procedure](../DEPLOY.md#firstlight-upgrade). The
operator owns the source database. `baseline.py DB --backup NEW` first takes
a verified, self-contained SQLite backup including committed WAL pages. It
refuses occupied backup names and database sidecar paths. Schema creation and
legacy column additions are one transaction. Portraits and their matching
baseline events are a second, all-population transaction. A crash between
them leaves a restartable schema. The CLI then checks SQLite integrity and
reopens read-only to check coverage. `baseline.py DB --verify` repeats that
check. An empty installation creates no fictitious baseline. A founder has
a real germination at step zero.

The first recorded generation can already be older than one. For each
readable live row, check the ordered origin and succession chain, matching
portrait keys, event times and seeds, recorded format, parent and current
identity. A baseline can be the first event on the same step as a succession.
SHA-256 covers identity, kind, raw body, parameters and PNG. This detects
accidental changes. It provides no authentication or proof of past delivery.
The writer decodes the rendered PNG and checks its dimensions before insertion.
A broken pair, invalid lineage or damaged digest stops activation. The check
does not reconstruct unobserved events or audit every ordinary journal entry.
Unparseable lives remain protected by the existing quarantine. A readable life
with non-finite rendering inputs stops the batch for investigation.

Raw JSON avoids any rewriting of pre-existing coordinates, order, legacy
defaults or nested anatomy. Keeping the PNG in SQLite makes one backup and
one commit sufficient. A lost external file could otherwise invalidate a
perfectly readable archive. Extra disk is linear in archived body, annual
and image bytes plus one small row per observed edge. Plain JSON keeps old
bodies inspectable at the cost of space. The stopped batch holds all decoded
lives plus staged raw bodies and PNGs. Verification streams the portrait
blobs one at a time and keeps a per-generation index. Startup and a rare
succession recheck archive digests, so their cost can grow with the total
archived bytes for the affected guilds. Measure again before a large import.

### Life transitions

The existing tick owner advances one step. The transaction verifies the
stored generation, seed and step against the immutable input, checks the
change in dead-node count, folds the annual record and writes the new body
with its events. A retry of an identical body adds no second tick. A stale
generation or discontinuity fails. Only a sole live tip becoming multiple
nodes records first growth. Bloom onset uses the persisted latch, seed
formation and settlement their first positive transitions. Loss is aggregated
once per step on the main body. The last loss can also record death. The
epiphyte remains part of its host snapshot. This is a sparse journal, with
no complete replay contract.

Event times are Unix observation times supplied by the adapter. A watering
can have a later sample time than the tick. The two remain distinct. The
effective moisture at capture uses the ordinary clamped decay with negative
elapsed time treated as zero. The only root signal stored is the aggregate
breadth after the same decay as the live view. A final portrait is labeled
`succession_capture`, the initial one `offline_capture`. Both use
`nord/85070cc` in still air. The portrait does not assert a death timestamp.
Only an observed death transition has such a journal time.

The scheduler serializes ticks. Where applicable the adapter acquires the
message lock, then the rebirth lock, then the guild database lock. Worker
threads handle disk and image work. Even a cancelled waiter holds its locks
until a transition worker finishes, publishes a successful commit to memory
and propagates cancellation. A failed transition leaves the previous body
and annual record. The dead countdown follows the same publication rule.
Watering still takes its independent sample. A racing sample is carried
forward by identity and its own column update follows the transaction.

Succession checks an actually dead body and its exact simulated successor,
renders the immutable stored source, then compares it again inside
`BEGIN IMMEDIATE`. A changed input aborts. The transaction stores the final
body and PNG, succession and new germination, swaps the live row, and clears
the predecessor's annual, author, reactor and voice records. Daily and thread
counts keep the existing policy. A failure at any of these writes rolls the
unit back. Rendering holds this guild's locks, without holding SQLite's
file-wide writer lock. No renderer or deferred job is needed to
read a completed archive.

## Portrait contract

The [dispatch](../render.py) uses [the actual live tip](../structure.py).
For a valid closed germ, the full v1 picture inputs reduce to the 63-bit
plant seed and effective moisture. Age, wind, voice, delivery metadata and
viewer have no effect. Firstlight originally switched to Nord on the
first extension. [Jadeweave](JADEWEAVE.md) introduced grown anatomy
and [Lumenflow](LUMENFLOW.md) lights it.
The cross-section retains precedence on ring days. Viewing a portrait
never advances biology. The historical capture format above stays fixed.

The two maintainer-provided images were viewed directly. The profile's
centred gold contours, dark seams under translucent green planes and
ivory focal light guide the seed. The banner contributes the misty
horizon, reflected light, flattened water circles and quiet negative
space. One subject fills a portrait instead of repeating distant plants.
Root-like specks end above the reflection. No roots, shoots, flowers or
open leaves are added. The original files were unavailable as redistributable
assets with confirmed public permission. No original, fragment or texture
is part of this repository or renderer.

### Inheritance and geometry

[Firstlight](../firstlight.py) reads the nine existing fields via
`genome_from_seed`. Each field controls one primary visual parameter.
A single mutation therefore preserves eight of nine. Fine details change
via separate local Python RNGs seeded with `firstlight:1:<decimal seed>:<domain>`.
Domains include mist, orbit, gilt, dust by depth, veins by fold, inclusions
and silt. Their draw order within a domain belongs to version 1.

| Gene | Projection | Range |
| --- | --- | --- |
| Internode length | Height H | 228–283 px |
| Leaf size | Width scale R | 63–94.8 px |
| Branch angle | Lean L | −84 to 84 px |
| Angle jitter | Bend B | −130 to 130 px before taper |
| Gravitropism | Fullness F | 0.55–0.806 |
| Branch probability | Seam displacement factor | −0.584 to 0.584 |
| Vigor | Orbit phase | 0 to 2π radians |
| Leaf density | Nominal orbit gap | 4–10.4 px |
| Bloom hue | Jade pigment mix | 0–1 |

For tip-to-base fraction t in [0,1] and side u in [−1,1], the section is

```text
w = sin(πt), exactly 0 at either endpoint
c = L(t − .53) + B(.6 − t)w + .08 L sin(2πt)
r = R w^(F + .32 − .48t) (.39 + .97t + .13w)
(x,y) = (240 + c + u r, 252 + H(t − .5))
```

The exponent stays at least 0.39. Width is positive inside and zero at
both ends. Strictly increasing y precludes a self-crossing outer contour.
At the middle r is at least 63.315 px. Each membrane interpolates two
ordered boundaries in these coordinates. A one-pixel denominator floor
bounds inverse sampling at the poles. The tests exercise all 512 extreme
gene combinations at 161 contour sections, including opposing bends.
At each sampled t, centre is affine in L and B, width increases with R
and decreases with F. Testing corner values therefore bounds the sampled
envelope. The same holds for the seam offsets affine in the spiral factor.
This is a raster check, with no claim of an analytic bound between samples.

Four concentric paths start at radius 176 px. The common second and fourth
harmonics are bounded by 4.2 px together. The extra third and fifth
harmonics perturb each gap by at most 2.1 px, leaving at least 1.9 px
between centre lines. Outer radius stays below 218 px. Gap, glints and
foil grain encode identity and stay fixed with moisture. After two extreme
studies touched the inner orbit, the base taper was strengthened and the
orbit moved outward by five pixels.

### Material, light and cost

These are authored sRGB byte ramps derived by eye. The sky starts at
`#06101F`. The membrane runs from petrol `#094C50` through jade to
`#A9EAD9`. Foil uses `#FFDE9D` and the kernel
leans toward `#FFF1BC`. Piecewise linear interpolation in display values
keeps hand-selected stops recognizable with Pillow's byte masks. The
image approximates translucency without physical radiometry. Its order is
sky and mist, gold, dust, shell, core, overlapping folds, highlights,
water reflection and settling particles.

The back shell is 94% opaque. Two foreground membranes each mix at 81%.
Their ramps, curled fibres, rim lights and translucent overlap suggest
depth even with no emission. Ambient highlights and reflected gold remain
at zero moisture. For finite m clamped to [0,1] the emission driver is

```text
E(m) = 1.6 m / (.6 + m)
E'(m) = .96 / (.6 + m)^2
```

It rises continuously from zero to one with no jump at a stage threshold.
The shoulder separates very low readings and leaves nearby high readings
subtle. Masked screen blending uses 1 − (1 − base)(1 − light) per normalized
channel with byte clamping. Nested fields fade as the positive part of
1 − squared normalized radius, cubed. They go dark inside each tile
boundary, avoiding rectangular halos. Diffuse masks soften the seams.
The reflection samples the already painted scene, flipped, compressed,
displaced in narrow rows and blurred. Individual pixels may saturate or
darken as layers change.

A single-shell study made the winding kernel easy to see but flattened the
dry seed. Interleaving two folds restored depth and a readable gold seam.
Four early matched cases per design took roughly 145 vs 178 ms median,
including PNG encoding. These exploratory samples are separate from the
final benchmark. The chosen design keeps the existing 480 by 600 RGB
attachment, uses 3x detail masks, a 300 by 306 material tile, half-size
mist and PNG compression level 2. This avoids repeated full-frame
supersampled colour passes. Cost scales with raster area and mask sample
density, independent of biological age for the closed seed.

### Review

Run `python scripts/firstlight_review.py /tmp/firstlight-review` with a
new directory. Twelve consecutive 63-bit draws from
`random.Random("firstlight:review:1")` give the rows. Six columns change
only moisture. The CSV lists exact inputs, traits, sizes and PNG digests.
Six heroes are unmodified matrix cells. The gallery also includes
[before and after](../assets/reviews/firstlight/comparison.png),
[small views](../assets/reviews/firstlight/small.png), six real successor
pairs, threshold and extreme cases, and [the original transition to Nord](../assets/reviews/firstlight/growth.png).
The replay explicitly retains the 1.1 comparison. Compare the
[1.3 extension](../assets/reviews/jadeweave/growth-1.jpg) with the
[paired transition in 1.4](../assets/reviews/lumenflow/life-1.jpg).
See [status](STATUS.md) for measurements and review limits. Only four
synthetic examples ship in the repository. The production portrait contains
no labels. Versioned renders and golden pixels supplement human review.
