# Aureveil 1.4 · Lumenflow

[Visual review](#visual-review) · [Firstlight](#firstlight-refinement) · [Cost](#measured-cost) · [Latest timings](#handoff-measurements) · [Reproduction](#reproduction) · [Status](STATUS.md)

**Historical edition.** These are the 1.4 results from `67d4e7e`.
Use that revision for the original measurements. In 1.5 the review
script still replays the 1.4 camera. [Aureole](AUREOLE.md#one-exposure)
uses the same visible sources for the current body and its reflection.

<p align="center">
  <img src="../assets/reviews/lumenflow/hero-first.png" width="30%" alt="A single vein rises into the first fan of leaves">
  <img src="../assets/reviews/lumenflow/hero-scars.png" width="30%" alt="One living tip over a network of silver scars">
  <img src="../assets/reviews/lumenflow/hero-bloom.png" width="30%" alt="Amber centres in a flowering crown">
</p>

Follow the light back from a leaf. It runs under a fold, fades behind the
neighbouring blade and joins a brighter vessel at a fork. A dead lateral
keeps its width and reflects a narrow line of silver. A living stem can
lose its last tip and still have a faint light of its own.

This is a live portrait change from the
[Jadeweave merge](https://github.com/timur-manjosov/epiphyte/commit/c87b8cb6fa48c45d0a54cf82208c45dd19946e0b).
The only lasting record of that fork is still the original plant.
[Firstlight](FIRSTLIGHT.md) supplies the optical response,
[Jadeweave](JADEWEAVE.md) the anatomy, and [Clearwater](CLEARWATER.md)
the observation and delivery boundaries. All pictures here come from
the offline painter and synthetic plants.

## Artistic direction

I examined the private square emblem and wide banner. In the emblem,
pairs of leaves overlap around a small cream flower. The darkest lines
touch the brightest rims. A cool membrane carries branching trails of
mint light. The gold of the centre returns in much thinner, almost
transparent threads below the base. In the banner a single plant reads
across a wide dark interval, even with other forms receding into the
mist. The negative space and the small apparent size of those distant
plants are good tests for a portrait in a conversation.

Keep the dark seams, put the brightest living lines inside the surface,
let the guest tend towards blue and reserve orange for the inside of a
flower. In drought, let more of the ochre material show. The existing
blue background stays. The gold circle, water, reflection and airborne
particles in the references remain outside the grown portrait. The
closed seed keeps its own scene. No reference pixels, source artwork or
external assets enter these renderers.

I rendered three treatments on each of twelve states with the
[same geometry](../scripts/lumenflow_study.py). The names identify
offline controls. The bot has one treatment.

| Treatment | Source, surface and diffusion | What determined the choice |
| --- | --- | --- |
| Filaments | Raise support to the power 1.4, scale vessel and leaf light by 0.60 and living surfaces by 0.85, increase membrane opacity by 6%. One short 1.6 px penumbra. | Excellent dark separations in the wet canopy. At low water the isolated stem almost loses its identity. The old guest is hard to find. |
| Opal | Exponent 0.6, light ×1.38, surfaces ×1.11, membrane opacity ×0.84. Soft lobes at about 2.6 and 14.8 px. | Attractive on the first fan. In the 218-node crown too many blades share a single pale edge. Resting wood competes with the surviving tip. |
| Lumenflow | Use the support below and independent depth grades. Keep a narrow bright core with two limited fields of scattered light. | The fork, veins and overlapping folds remain distinct. The blue guest is still small. The warm accent stays in the cup. |

Compare [first growth through bloom](../assets/reviews/lumenflow/studies-1.jpg),
[resting, dead, dry and hosted tissue](../assets/reviews/lumenflow/studies-2.jpg)
and [four water levels on one body](../assets/reviews/lumenflow/studies-3.jpg).
The dead control has no source in any of the three. Timing these variants
also checks the price of wider scattering. The reasons for preferring
one remain judgements for the human review.

## Optical graph model

For a validated, immutable `Structure`, use its seed-derived genome,
effective moisture `m`, the existing voice scalar and wind flag. Both
scalars are finite readings in [0, 1]. The optional guest has its own
structure and genome. The parent of each
non-root node has a smaller index. A `TIP` cannot be a parent. See
[validation and growth](../structure.py). A separate annual view and
the single living germ are handled [before this model](#dispatch-and-delivery).

Two reductions answer different questions.

* [Structural support](../jadeweave/anatomy.py) counts **all terminal
  descendants**. The drawable radius uses their share of all ends to
  the power 0.45, a pitch-dependent range and the original distal taper.
  A dead end stays in the camera envelope and the thickness calculation.
* [Living support](../jadeweave/light.py) measures the share of a
  bounded local source that can be supplied by connected tips. It
  reads every node, including subpixel centres. No tips or length
  estimates come from the raster.

For a node `i` let `R_i` be the unused fraction passed towards its
parent, and `Q_i` its own optical support. An empty product equals one.
The value 0.26 leaves a small light in a leafless stem. Each connected
tip takes 46% of the remaining headroom. The first tip more than doubles
the resting level. A fork remains distinguishable from either child
without pushing the first few branches all the way to white.

| State | `R_i` | `Q_i` |
| --- | ---: | ---: |
| Dead | 1 | 0 |
| Living tip | 1 − 0.46 | 1 − 0.74 R_i |
| Living wood | product of its children's R | 1 − 0.74 R_i |

One array starts at one. Walk the node tuple backwards. A living node
multiplies its parent's accumulator by its remaining fraction, then
replaces its own cell with `Q_i`. A dead node writes zero and passes
nothing. This cuts even a living subtree beyond a historical dead
junction. The guest starts a fresh array. There is no transfer over
its attachment to the host.

By induction over this order, for a live node with `k` reachable living
tips along wholly living paths,

```text
Q(k) = 1 − 0.74 × 0.54^k
Q(0) = 0.26     Q(1) = 0.6004     Q(2) = 0.784216
Q(k+1) − Q(k) = 0.74 × 0.46 × 0.54^k
```

An extra tip changes support only along its living ancestry. Inserting one
living node on an unbranched path leaves all earlier values unchanged.
Summing a resting term at every node would make a long, finely
sampled limb brighter than a short one with the same living ends. Dividing by the tree's largest value would change
unrelated limbs. The product keeps the resting term local and bounds
the result in [0, 1], even if a large product rounds to zero. A tipless
living body still has light at positive moisture. It acquires no
buds, flowers or new means of recovery.

Both renderers use `E(m) = 1.6m / (0.6 + m)` after clamping finite
input to the unit interval. The endpoints are 0 and 1. The derivative
`0.96 / (0.6 + m)²` is positive and decreasing. The basal and wood
potential is `E Q_i`. Each organ uses a bounded local response to these
same inputs. For a fixed body and pose its source strength is finite,
nonnegative and nondecreasing in water. Dead sources and all sources
at zero water vanish exactly. Quantisation, drought sag, leaf count,
existing thresholds, changing coverage and occlusion rule out that
claim for individual final pixels. This is an artistic graph model.
It simulates neither xylem nor phloem and spends no water.

**Rounding at adjacent inputs.** The equation is the same in both
editions. The evaluation order matters in binary64. For example, the
three floating operations on `0.062` and the next representable input
towards one give 0.14984894259818735 and 0.14984894259818732.
This small reversal reached the wood potential of a single tip.
For the new grown sources, take the exact ratio `m = p/q` of the
input float. Compute `8p / (3q + 5p)` with integer numerator and
denominator. Only the final division rounds. CPython's rounding
preserves the ordering of the exact curve, though adjacent results can
tie. The other fixed-pose factors are nonnegative. This runs once per
organism and uses no binning of the input or its cache key.

I checked 1,000 thousandths, 1,074 binary powers down to the smallest
subnormal and 100,000 seeded samples, each with its upper neighbour.
The first calculation gave 76, zero and 6,697 reversals in those
groups. The new one gave none. All 204,148 outputs agreed with a
separate `Fraction` evaluation. The maximum absolute change in these
checks was 2⁻⁵². The seed retains its historical floating operations
for exact v1 scene compatibility, including their rounding limits.
The grown projection makes no change to moisture in the simulation.

The host's `bloom_hue` sets warmth `0.24 + 0.70 × bloom_hue` between
mint and pale gold. Branch angle, jitter, gravitropism, leaf size and
branch probability already shape the fans and thus their veins. Stable
streams retain the `jadeweave:1` namespace, role, plant seed, decision
and node or slot. The optical version is independent of that identity.
No global random stream, wall time or new allele participates.

## Vascular and leaf emission

[Arm sections](../jadeweave/anatomy.py) now carry a distal owner. A
run's first centre takes the first child's index. Each successive span
takes its distal retained node. The extra basal cap belongs to index 0.
A change of material, fork, end or guest attachment is protected. A
centre discarded by the existing 0.45 px rule inside a living unary
span has precisely its successor's support. The reduction still visits
it. This matters when an illuminated fork also carries a dead stub.

[Wood](../jadeweave/wood.py) computes the centre, normal, radius and
pleat once. It uses those samples for bark and for a local scalar mask.
The vessel follows `centre + 0.78 p radius normal` with pleat `|p| ≤ 0.46`.
Its width is 35% of the sampled radius, capped at 4.05 working pixels
before extra local sampling. Fine twigs get a one-sample minimum and
reduced strength. The mask uses `E Q_i^0.83` times bounded relief,
apparent width and illumination factors. Bundle consecutive samples of
the same style into a single stroke. A dead run never creates a source.
Where live wood starts on dead wood, clear the source at the junction
over at least the attachment radius, including collapsed spans. The
reverse transition ends the living run and starts a silver one.

[Blades](../jadeweave/leaves.py) still exist only on active tips. Keep
the original count `round(7 × leaf_density × m^1.2)` and that prefix of
the local fan. [Each blade](../jadeweave/foliage.py) shares a single
nonuniform set of sections between its two panels, outline and displaced
midrib. The intrinsic offset at transverse position `u` is proportional
to `centre + width × (u + fold × (1 − |u|))`. The same mapping bends the
veins. Neither the bright edge nor a fleck in the satin texture is a
biological source.

For depth `z` and local grain `g`, let `d = clamp(0.48 + 0.86 z, 0, 1)`.
The rib strength is

```text
E × min(1, Q_i / 0.6004) × (0.56 + 0.30 d + 0.14 cos(2.4 g)).
```

The last factor lies in [0.42, 1]. A broad sheath, a bright
base and a thinner distal vein carry the eye along a blade. Reveal up
to eight alternating side veins in fixed order, one per 29 working
pixels of length. Use five intervals per vein below 132 pixels and
eight above, with finer branches from 168. Clip them through the same
alpha as the membrane. Its six depth grades keep refracted light
distinct from a bright occluding rim.

There are about `1.26 √n` strips for `n` working pixels of length, at
least seven before duplicate rows are discarded. Concentrate rows near
the cusps. Point-sample only the intrinsic satin on blades shorter than
160 working pixels. Rotate with bilinear filtering on a tight box of
the projected edges. Crop its empty margins before allocating RGBA.
The light pass projects the already computed ribs and secondary curves
into that same box. Coarser, point-sampled rotation gave visible
stair steps and detached glints. A box reduction of the entire final
picture left fine twigs rough. Neither is used.

## Aerial roots

[Root spread](../structure.py) remains the sole voice input, based on
the existing breadth of weighted presence.

```text
v = clamp(voice_activity, 0, 1)
r = 0                              if v ≤ 0.5
r = ((v − 0.5) / 0.5)²             otherwise
```

At zero spread there are no fibres or cap changes. Also omit a fan
whose strongest alpha would round to zero. This handles the first
floating-point value above the threshold, where samples can coincide.
Small positive spreads can be invisible below the cap. No extra
presence records, activity rewards, audio or user attributes exist
in this path. The germ, guest and rings have no such fan.

[Seven primaries](../jadeweave/roots.py) leave **the projected host
node 0** at `(x, y)`. Their individual streams use `lumenflow:root`
and the index of the fibre. The sign order, lean, reach fraction,
bend, phase, frequency, fork and thickness multipliers stay fixed as
the spread changes. In final pixels, with descent positive,

```text
W = min(64, (min(x, 480 − x) − 14) / 1.6) × r^0.79
D = min(132, 600 − y − 17) × r^0.86
x(t) = x + W [lean (1 − (1 − t)^2.85) (0.44 + 0.56t)
              + bend t^0.77 sin(phase + 2π arc t)]
y(t) = y + reach t           0 ≤ t ≤ 1, 0 < reach ≤ D
```

Each lateral starts at one of samples 8 through 19 of 32 intervals.
Its cubic Bézier takes the local secant as its first tangent, scaled
to the ellipse of radii `W/4` and `length/3`. The next control is at
two thirds of its descent. The last lies within the remaining depth.
Strictly increasing control heights give monotone descent. All controls
are within 0.31 widths of the fork. Lean, curl and the lateral displace
a centreline by less than `1.6 W`. The inherited camera bounds the base
to `30 ≤ x ≤ 450` and `y ≤ 500`. It reserves side and lower margins
without moving the skeleton to fit the fan.

Width starts at up to `0.49 × basal radius × √r` and tapers as
`(1 − t)^1.59`. A lateral takes one quarter of its primary's thickness.
Opacity scales as `r^0.42 (1 − t)^0.52`. A jade edge and warmer inner
lane fade with `E Q_0 (1 − t)^1.2` and a bounded entrance ramp.
The existing widening cap covers the attachment, with some transmission
at its living end. Fibres are deposited individually behind the body.
This prevents a fading tip from erasing a crossing strand. A dead
base can still have silver fibres at positive spread. They emit zero,
even if another part of the picture is alive.

![Eight basal details at six voice levels](../assets/reviews/lumenflow/roots.png)

## Mineral and reproductive materials

The dead palette runs from blue graphite through silver to a cold
white ridge. It takes the existing cross-sectional relief, longitudinal
scratches and depth. Its denser coverage interrupts a vessel behind it.
The existing age shading uses the mean **birth** step of the endpoint
pair of the drawn run. There is no death date. A fully dead tree retains
material at every water level. Its lack of direct light does not
prohibit a nearby living source from scattering onto its image.

[Flowers](../jadeweave/organs.py) keep their five folded petals,
stamens, size law and [genetic dye](../render.py). Only a host tip
already selected by `is_blooming` and the existing per-tip intensity
draw can carry an eye. Centre its light just above the joint, within
0.76 of the local flower size. Ten nested bands approximate an amber
profile proportional to `E √intensity × (1 − 0.89 f²)²` at fractional
radius `f`. The petal alpha bounds it. White and pink surfaces remain
visible outside the cup. A separately selected seed head retains three
pale nutlets, no source and its own coverage. Both selections can hold
at the same tip. The guest has its own leaves, wood, scars and cool
pigments, shares water, and borrows neither the host's living support
nor its flowers.

## Optical composition

[Arrange](../jadeweave/portrait.py) once. A mark sorts by rounded
depth × 4096, body role, original node index and organ slot. The guest
starts at its anchor's depth plus 0.26. The whole plant uses one
camera. This is a deterministic painter's order on marks. Intersections
within a bent mark do not have a per-pixel depth solution.

[Canvas](../jadeweave/composition.py) starts with a disposable copy
of the neutral 960 × 1200 RGB background and a black RGB light plane.
For each local unassociated RGBA patch, surface colour `C`, alpha `a`
and explicit unassociated source `L`, apply the same mask twice.
In normalized display channels, before byte rounding,

```text
material' = (1 − a) material + a C
visible'  = (1 − a) visible  + a L
screen(x, y) = 1 − (1 − x)(1 − y)
```

An opaque scar with `L = 0` extinguishes direct light behind it. A thin
leaf transmits a fraction. Overlap is bounded by the two convex blends.
Bright reflected ridges never enter the source by thresholding colour.
Only **visible** light feeds diffusion.

1. Screen direct light into material at 2× and reduce to 480 × 600 with
   Lanczos. If the light plane is empty, reduce the material alone and skip diffusion.
2. Average 4 × 4 working pixels into each cell of a 240 × 300 light
   plane. Use Gaussian radii 1.16 and 6.25 on this grid. For each
   byte value `x` apply `g x / (1 + g x / h)` with `(g,h)` of
   `(2.7,108)` and `(4.25,68)` respectively. Each response starts at
   zero, has positive derivative and stays below its ceiling.
3. Screen the two lobes, ease scattered light away across the last
   eight grid cells near the reserved margin, enlarge bilinearly and
   screen into the direct picture. Save a rewound RGB PNG at compression
   level 1 with distance-one matching (`zlib.Z_RLE`). Pillow bounds the
   resampled bytes, including any Lanczos overshoot. This setting is
   local to the grown painter.

These are stylised display-referred operations, with neither linear
radiometry nor an energy-conservation claim. A neighbouring object can
receive a soft wash after visibility is resolved. Light from a fully
hidden object cannot make that wash.

`portrait.expose` already works with a supplied canvas. Both the
production drawing and [diagnostic trace](../scripts/lumenflow_diagnostics.py)
use it. A future environment can supply another opaque background or
accumulate coverage from the same deposits. A black-backed material
plane alone cannot recover alpha. Keep coverage explicitly if a
separate cutout is ever needed. Direct light and the diffuse field
remain available independently before `finish`. No new environment,
animation or scene storage is part of 1.4.

## Firstlight refinement

![A wet seed before and after the local correction and its amplified difference](../assets/reviews/lumenflow/firstlight-scene.jpg)

In [Firstlight](../firstlight.py) a pearl ramp, a 66 × 100 field at
`1.16 E` and a 32 × 55 peak at `1.44 E` coincide under the gold fibre
wash, haze and glints. Two broad screen passes follow the folds. At high
water several channels approach the byte ceiling in the **gaps** between
fibres. The last warm passes then have little headroom left to distinguish
a fibre from its bed. Changing the whole scene dimmed the outer shell.
Trials on a wider mask also made very wet cores look dull. Stronger
gold on every strand made the seams look drawn on top.

Preserve `firstlight.emission` exactly as in v1. Limit only the direct
view through the narrow peak. For `p = E(m)` and `z = p − 0.8` use

```text
H(p) = p                           if p ≤ 0.8  (m ≤ 0.60)
H(p) = 0.8 + z / (1 + 24 z)        otherwise
```

The join is continuous with derivative one on both sides. Above it
the derivative is `(1 + 24 z)^−2`. On the allowed interval the maximum
is `H(1) ≈ 0.83448`. This keeps the lower four review columns untouched
and gently limits the two columns in which the core lost definition.

Reuse the actual 32 × 55 peak mask `P`, two front membrane opacities
`a, b` and inner gold mask `G`, normalized to [0, 1]. Define

```text
w = P (1 − a)(1 − b) max(0, 1 − 1.7 G) × (0.11, 0.45, 1)
T = 1 − w (1 − H(p)/p)             only where p > 0.8
```

At fixed masks `p T = (1 − w) p + w H(p)` is a convex combination
of increasing responses per channel. Elsewhere transmission is one,
with no division at zero. Retaining more red and green returns warm
ivory to the gaps and preserves the gold glints. The ratio is applied
to the composed core in byte space. A formerly clipped pixel can darken
while the underlying optical response increases.

The lake samples v1's complete radiance **before** direct transmission.
Settling dust follows as before. Seed identity, fold geometry, base
palette, random streams, halo, particles and water remain intact.
Cropping washes to nonzero masks and retaining only the bottom 180 rows
for the reflected image avoid extra work. The first reflected row has
36 empty rows above it, beyond the blur support. All 86 outputs of
the seed review matched the uncropped v2 implementation byte for byte.

The second timing series exposed further cost at the 95th percentile.
The three existing dust layers draw only 24, 73 and 32 marks. Filtering
the whole 480 × 600 plane for each layer touched mostly empty pixels.
Keep the identical ellipses, their draw order and the full L mask. Merge
overlapping filter footprints to disjoint rectangles **before** blending.
The three Gaussian box passes extend the first two layers by at most
9 and 3 pixels. The reduced haze and bilinear enlargement need at most
another 7. Round out to even margins of 16, 10 and 8 pixels, aligning
the sample pairs to the original image, including at a clamped edge.
The fixed palettes have the same 256 rounded entries per channel.
Every foreground pixel gets its direct dust and then its haze once.

Likewise, skip empty multiples of the supersampling factor outside the
fold, vein, rim and heart masks. Keeping complete BOX cells preserves
both Pillow passes and their intermediate rounding. This leaves all 86
v2 outputs unchanged again. [Regression tests](../tests/test_lumenflow_firstlight.py)
compare the sparse path with full-frame convolution over a nonuniform
background and exercise aligned and unaligned marks at the tile edges.

An independent replay also compared 512 extreme seed genomes in three
separate interpreters. Each seven-bit field was either 0 or 127. Index
`i` used water slot `(i xor (i >> 3) xor (i >> 6)) & 7` in
`[0, .08, .15, .40, .60, nextafter(.60, 1), .75, 1]`, 64 seeds per
slot. All 512 PNGs matched the earlier v2, including the first float
above the threshold. Against v1, 384 matched and 128 changed. All
361,156 differing positions were within [195, 282) × [205, 293).
This supplements the original 72-pair contract below.

### What changed

The [72 pairs](../assets/reviews/lumenflow/firstlight.csv) use the
same twelve seeds in the same order as [v1](FIRSTLIGHT.md#review).
Count a pixel once if **any** channel differs. Rectangles are half-open.

| Moisture | Byte-identical pairs | Changed pixels per changed frame | Union box, left top right bottom |
| --- | ---: | ---: | --- |
| 0, 0.08, 0.15, 0.40 | 48 / 48 | 0 | empty |
| 0.75 | 0 / 12 | 2,435–2,884 | 198 207 278 289 |
| 1 | 0 / 12 | 2,944–3,336 | 197 205 280 293 |

That is 70,842 changed pixel positions across 24 frames, at most
1.16% of a portrait. There is no difference elsewhere, including
the reflection. See the 2× crops with absolute RGB differences ×5
for [seeds 1–6](../assets/reviews/lumenflow/firstlight-1.jpg)
and [7–12](../assets/reviews/lumenflow/firstlight-2.jpg).

The following are means over twelve crops `[210,270) × [192,258)`,
3,960 pixels each. `Y` is Pillow's L conversion. Detail is the mean
absolute residual after Gaussian blur of Y at radius 1.35. Neither
counts nor residuals measure aesthetic quality.

| Water | Mean Y, v1 → v2 | Y ≥ 248, pixels | Y ≥ 254, pixels | Detail | Mean PNG bytes |
| --- | --- | --- | --- | --- | --- |
| 0.75 | 223.72 → 222.53 | 740.92 → 351.00 | 147.42 → 0.08 | 3.599 → 3.615 | 275,357 → 275,367 |
| 1 | 227.02 → 224.13 | 970.58 → 140.50 | 232.25 → 0.83 | 3.329 → 3.626 | 275,680 → 275,963 |

Mean core brightness still rises between the last two columns on
**all twelve** seeds, by at least 1.15 units. Fewer high-end pixels at
full water coexist with more legible fine lines. The change is subtle
in a small thumbnail. [Regression tests](../tests/test_lumenflow_firstlight.py)
preserve separate SHA-256 witnesses for the common group, high v1 and
high v2, over decoded pixels and compatible encoded bytes. The old
[Firstlight plates](../assets/reviews/firstlight) stay in place.

## Dispatch and delivery

[Dispatch](../render.py) and [fingerprinting](../flow.py) call
`render.projection`. A confirmed receipt for another edition cannot
stand in for a current rendering.

| Priority | Domain in 1.4 | Inputs to the image key beyond the shared envelope and domain |
| --- | --- | --- |
| Annual view selected by the caller | `rings/1` unchanged | Seed and ordered complete records. Same 480 × 480 renderer. |
| Exactly one living root tip | `firstlight/2` replaces `firstlight/1` | Seed and exact effective moisture. Age, wind and voice are irrelevant. |
| Every other valid live portrait request | `lumenflow/1` replaces `jadeweave/1` | Runtime identity, complete body digest, exact effective moisture, existing root spread and wind flag. Includes tipless and dead bodies. |

The `clearwater/1` envelope, Pillow version and nominal dimensions
remain stable. The grown runtime includes Python implementation and
version and Pillow's zlib version. The body stream includes lineage,
age, statistics, every node field, attachment and the passenger's
recursive digest. For float records, packing the existing `F` byte
together with the big-endian record and reusing ASCII state tags
preserves the byte stream. Exact integers retain the `J` path. Yield
the worker's GIL every 512 nodes during hashing. For overlapping
reads of the **same frozen body**, the first
worker computes that stream once. A short lock protects a mapping
from object id to an in-progress future. The owner retains the object
until removal, precluding id reuse. It traverses both trees without
the lock and without submitting work or waiting for another permit.
Workers already holding their ordinary read slots can wait on that
future outside the lock. A different body can proceed immediately.
Every viewer still uses its own exact exposure in the semantic image
key. Success and failure both remove the mapping. There is no cached
result keyed by object identity. These reads belong on the workers.

[Portrait readings](../jadeweave/portrait.py) check finiteness before
clamping. Otherwise Python's `min(1.0, NaN)` can produce maximum water
or root spread. The previous direct grown drawing could therefore
show a saturated body even though the JSON key rejected the moisture.
Now both key and painter reject nonfinite readings for grown portraits.
The seed reads only water. The cross-section reads neither signal.
This only enforces the existing input contract at the projection boundary.

A prior seed receipt causes a fresh comparison even at 0.40. With
identical content and description a confirmed attachment need not be
uploaded again. A changed description can require a replacement even
if the PNG bytes match. A changed panel alone can use an embed edit.
[Restart tests](../tests/test_lumenflow_delivery.py) exercise genuine
1.3 image keys and content. They also cover the next unchanged request.
A failed render goes through the existing retry path. There is no
fallback to a historical painter.

`/plant` defers before expensive work. Read the body, water, cross-section,
voice and wind once for the image, both faces and the description.
Computing the instruments and alt text could scan a large body on the
event loop even when the picture was cached. Build them alongside the
fingerprint off the loop. A cancelled viewer waiting for a private read
starts no work. A dispatched read retains its permit until its task
finishes, with exception handling even after the viewer has left.
The instrument still counts every lost node. The presence check for
a scar can stop at the first one. [Alt text](../presentation.py) now
describes the silver wood, veins and glowing centres. It keeps roots and
weather unannounced. `/epiphyte-channel` and `/help` remain the other
two commands.

Keep the eight private reading permits, eight pending render keys,
two concurrent ordinary renders, three delivery workers and a queue
of 64 guild IDs. Duplicate reads can share one in-flight render.
The process cache holds at most 32 entries, 8 MiB total, 1 MiB per
file and a 900-second lifetime. The independent biology transaction,
observation clock, half-life, HMAC pseudonyms, deduplication, gateway
intents, guild locks and recovery rules are unchanged. Looking at a
plant cannot advance it. The bot never reads voice audio.

### Historical boundary

[Baseline and final captures](../history.py) still use
`nord/85070cc` through `render_legacy` in still air. The older live
delivery label `nord/1` has no bearing on that provenance. Preserve
the stored body and PNG bytes, capture times, metadata, digests and
annual records. Old lives are never repainted by this update. Nothing
changes the ring calendar, cross-section palette or hashing. No schema,
storage migration, dependency or new secret is needed for 1.4. The
[cumulative upgrade and restore](../DEPLOY.md#firstlight-upgrade) still
applies to installations predating Firstlight. Deployment remains on hold.

A local succession check also compared every column of two portraits,
three life events and one successor for an 11,926-node synthetic host.
Capture time matters. Two independent wall clocks gave equal PNGs and
bodies, but different capture times, decayed moisture and baseline
digests. The baseline event also recorded its own time. Repeating with
both clocks set to 180 days and then 30 minutes after the sample gave
identical rows in both revisions. The fresh baseline took 49,509 bytes,
the dry one 41,444 and the final picture 48,194 in both cases. Both
matched controls also agreed across the change to the live PNG encoder.

## Visual review

![Eight synthetic portraits from first growth to a two-year host](../assets/reviews/lumenflow/selection.jpg)

Open the PNGs at native size as well as the [small views](../assets/reviews/lumenflow/previews.png).
The sequence above uses [first extension](../assets/reviews/lumenflow/hero-first.png),
[open habit](../assets/reviews/lumenflow/hero-vital.png),
[one living tip](../assets/reviews/lumenflow/hero-scars.png),
[aerial roots](../assets/reviews/lumenflow/hero-roots.png),
[bloom](../assets/reviews/lumenflow/hero-bloom.png),
[drought](../assets/reviews/lumenflow/hero-drought.png),
[dead wood](../assets/reviews/lumenflow/hero-silver.png) and
[the oldest host](../assets/reviews/lumenflow/large-71472.png).

| Evidence | What to inspect |
| --- | --- |
| [Water 1–6](../assets/reviews/lumenflow/matrix-1.jpg) · [7–12](../assets/reviews/lumenflow/matrix-2.jpg) | Twelve fixed simulated plants at 0, 0.08, 0.15, 0.40, 0.75 and 1, still air and no roots. Read along a row for sag, leaf loss, veins and retained silver. |
| [Pairs 1–6](../assets/reviews/lumenflow/paired-1.jpg) · [7–12](../assets/reviews/lumenflow/paired-2.jpg) | Original Jadeweave at left. The same validated inputs at right, including the dense corner, a tipless stem, blossom, seed heads, guests and death. |
| [Support and overlap](../assets/reviews/lumenflow/light-crown.jpg) · [scars](../assets/reviews/lumenflow/light-scars.jpg) · [isolated guest](../assets/reviews/lumenflow/light-guest.jpg) · [details](../assets/reviews/lumenflow/light-detail.jpg) | Follow the centreline through the brightest fork and see the front membranes suppress the rear ribs. The last case is a constructed, validated dead host with a real guest still attached. |
| [Basal matrix](../assets/reviews/lumenflow/roots.png) | Eight exposures at voice 0, 0.5, 0.51, 2/3, 5/6 and 1. First two columns byte-identical in every row. The third is barely discernible. Check the dead and dry controls separately. |
| [Silver](../assets/reviews/lumenflow/silver.jpg) · [nectar](../assets/reviews/lumenflow/nectar.jpg) | Eight scar pairs, including the marked constructed host. Twelve reproductive states, including flowers with seed heads and then the same nine heads alone. Check the gold centre against the changing genetic dye. |
| [Life 1](../assets/reviews/lumenflow/life-1.jpg) · [2](../assets/reviews/lumenflow/life-2.jpg) · [3](../assets/reviews/lumenflow/life-3.jpg) · [4](../assets/reviews/lumenflow/life-4.jpg) | Four actual trajectories, eight paired checkpoints each. First extension at steps 2, 2, 3 and 6 respectively. Each wet seed immediately precedes the first extension. |
| [11,926](../assets/reviews/lumenflow/large-11926.png) · [37,762](../assets/reviews/lumenflow/large-37762.png) · [71,472](../assets/reviews/lumenflow/large-71472.png) | The same lineage with 266, 3,563 and 8,260 guest nodes. [Threefold details](../assets/reviews/lumenflow/large-details.jpg) of crowns and junctions. [Dieback](../assets/reviews/lumenflow/large-scars.jpg) after 0, 24 and 144 dry steps, displayed at 0.79 to isolate tissue loss. |
| [Genetic extremes](../assets/reviews/lumenflow/corners.png) | All 512 low/high combinations of nine 7-bit alleles at step 45. Full water, full spread, wind on. Each 48 × 60 sample comes from a 480 × 600 production PNG. Read the index as row label plus column. |

### How to read the light plates

The guide maps support onto deliberately legible strokes. Material shows
the unlit surface including the backdrop. Silver isolates visible mineral
wood. Raw is the channelwise maximum of incoming sources weighted by
their own coverage. Blocked shows the largest amount removed from
earlier light by a later patch. Visible is the actual result of ordered
deposition. Diffuse is the final scatter. Raw minus blocked cannot
reconstruct visible. The trace checks its finished RGB image against
the public result. Its [measurements](../assets/reviews/lumenflow/diagnostics.csv)
show zero mineral sources across 48 mineral marks in the scar scene and
166 in the guest scene. Compare mode, geometry and every decoded byte.
Pillow also checks the Python class in an image equality test. A PNG
opened directly can have the correct samples and a different class
from the in-memory composite.

### Limits for human review

At 240 and 120 px the small warm eyes and silhouette survive better
than individual veins. At 96 and especially 48 px, silver tips, the
last root filaments and the guest can merge with a stem. Bright roots
sometimes draw the eye away from the crown on an old host. Long parallel
stems reflect real geometry. The camera cannot separate every overlap
in a dense fan. The continuity between the wet seed and first leaf is
in the folds and the light. The loss of the seed's circle and lake on
the first growth step is still abrupt.

In the 512 corners there were 26–349 nodes, 2–22 tips and 10–220
leaves. The smallest clear margin against a blank backdrop was 18 px.
No crop touched an outer edge. These are observations on this set.
They cannot certify arbitrary bodies. Human review should judge the
wet canopy, the difference between dry, resting and dead wood, the
root-to-stem balance and the seed transition at both sizes.

## Cost model

Let `N` include host and guest nodes, `K` count the drawn marks, `S`
count generated geometric samples, `P` be the working image area and
`A` sum the local raster areas actually processed, including overlapping
patches, temporary meshes and extra twig sampling. Let `Amax` denote
the largest simultaneous local patch footprint.

* The new graph pass is O(N) time and space. It uses no recursion or
  repeated walks of descendant sets. The streamed identity also reads
  the two trees once. The seed cost is independent of biological age.
* Analysis, projection and run assembly scan the node arrays a fixed
  number of times. In addition to O(N + S) geometry, the stable sort
  costs O(K log K). The depth key has no dependence on temporary
  raster order. No second anatomical pass is needed for emission.
* The practical raster cost model is O(A + P) for fixed sampling and
  filters, in addition to geometry and sorting. Local polygon scan
  conversion also depends on the number and arrangement of edges on
  each scanline. Pathological crossings can cost more. The fixed number
  of frame-wide operations is independent of K. Many overlapping blades
  can make A large even for a small N.
* Working memory scales as O(N + K + S + Amax + P) plus encoded bytes.
  Only the current organ's local raster layers are needed. Two workers
  share immutable bodies but need separate working sets. The sky and
  the pair of intrinsic satin tiles are constant tables. There are no
  per-plant geometry caches.

For scale, 79,732 Python float values plus tuple slots at 24 + 8
bytes each would occupy about 2.43 MiB on this interpreter, with a
temporary list of references during conversion. This estimates the
array alone. CPython can share equal values. One 960 × 1200 Pillow
RGB image at four bytes of internal storage per pixel is about
4.39 MiB. The ambient copy, visible light, transient direct composite
and constant sky are separate. A 240 × 300 diffusion field is about
0.27 MiB on the same assumption. The output buffer and cache store
compressed PNGs. These allocations have different lifetimes.

## Measured cost

Tests used one Linux x86-64 cloud host, AMD EPYC 9V74, five visible
CPUs with a four-CPU quota and 16 GiB memory limit. CPython 3.11.18,
Pillow 12.3.0 and zlib 1.3.1 were common to both revisions. Only
synthetic inputs and local endpoints were used. The original
[Jadeweave report](JADEWEAVE.md#cost-on-the-test-host) remains historical
evidence. In particular its dense p95 of 254.3 ms and mixed median of
about 1.92 s are separate from the new comparison.

The three [development series](#development-measurements) document the work leading to the
[handoff measurements](#handoff-measurements). They all used the
same level 2 PNG for each grown input. The handoff build uses
`Z_RLE` and preserves those RGB samples. The later series also
include the overlapping-reader and seed refinements described
alongside the measurements. Read each pair on its own. The host can
vary considerably even between consecutive measurements.

[Cold series](../bench/lumenflow_cost.py) use two isolated interpreters.
Match the full body digest and all display inputs. Perform one untimed
draw per side. Alternate A/B and B/A, waiting for each operation to
finish. Clear both constant tables for each timed grown draw. No
RenderCache, body construction, interpreter startup, IPC or fingerprint
is included in the drawing time. PNG encoding is included. Each result
must match its own untimed bytes. Record wall time, process CPU time
and separately timed keys. Read the progress lines as the pair of
medians. The full JSON contains the individual samples and percentiles.

The nearest-rank p95 is the 23rd sorted observation out of 24, the
46th out of 48 or the 114th out of 120. It takes two, three or seven
calls above the target respectively for that estimate to exceed it.
Even for independent samples from a fixed continuous distribution,
the probability of missing the slowest 5% entirely is `0.95^n`.
That would be 29.2%, 8.5% and 0.21% respectively. Here shared host
load can affect several consecutive observations. Preserve individual
maxima and compare repeats instead of pooling the different builds.

## Handoff measurements

### Paired drawings on the handoff code

The fourth series used `b51ff09`, with the single rounding of the
grown source curve, the revised lossless PNG encoder, cropped seed
filters and concurrent body reads. Each row has **48 pairs**. Times
are minimum / median / p95 / maximum in milliseconds. PNG sizes
compare 1.3 → 1.4. The right column refers to **p95**, in ms. A
dash means there is no separate target at that size. The first
two cases use full water and the next six use 0.70. These eight
have zero spread and still air. The 2,970-node comparisons use
moisture 0.75. The tipless and dead cases have maximum spread at
moisture 0.80. All four seed cases use `5c3bd2e568ec61ee`.

| Subject | 1.3 ms | 1.4 ms | PNG KiB | p95 goal / review |
| --- | ---: | ---: | ---: | ---: |
| 2 first | 78.2 / 90.2 / 113.5 / 120.2 | 93.0 / 105.5 / 146.7 / 288.5 | 165.4 → 139.4 | 300 / 400 |
| 218 dense | 187.7 / 220.7 / 305.2 / 391.5 | 178.3 / 223.9 / 330.4 / 375.8 | 247.4 → 232.2 | 300 / 400 |
| 236 | 112.0 / 134.3 / 156.7 / 166.0 | 117.4 / 146.2 / 190.8 / 261.3 | 205.7 → 191.1 | 300 / 400 |
| 1,449 | 140.2 / 176.1 / 227.0 / 280.6 | 162.2 / 200.5 / 327.1 / 394.2 | 180.5 → 166.0 | 400 / 550 |
| 4,112 | 178.2 / 228.3 / 336.8 / 371.6 | 201.4 / 247.5 / 339.0 / 411.3 | 171.3 → 153.6 | 500 / 700 |
| 11,926 + 266 | 249.7 / 305.5 / 458.0 / 493.2 | 291.0 / 347.0 / 568.0 / 614.3 | 182.7 → 166.2 | 700 / 1,000 |
| 37,762 + 3,563 | 371.2 / 426.4 / 651.3 / 741.8 | 425.6 / 514.0 / 733.4 / 755.7 | 177.6 → 164.0 | 1,000 / 1,500 |
| 71,472 + 8,260 | 523.6 / 639.0 / 852.9 / 934.4 | 621.2 / 754.1 / 942.0 / 1,081.8 | 165.3 → 147.2 | 1,500 / 2,000 |
| 1,449 dry | 116.5 / 140.0 / 241.3 / 319.4 | 108.7 / 141.2 / 235.4 / 287.5 | 149.4 → 119.3 | 400 / 550 |
| 1,449 at 0.40 | 145.8 / 170.3 / 317.2 / 347.8 | 178.3 / 202.5 / 301.3 / 389.4 | 168.2 → 149.9 | 400 / 550 |
| 1,449 at 1 | 182.8 / 217.3 / 332.3 / 392.9 | 190.0 / 248.2 / 330.6 / 370.8 | 191.3 → 177.2 | 400 / 550 |
| 2,970 spread 0 | 154.7 / 191.4 / 309.7 / 319.6 | 184.8 / 228.1 / 288.4 / 373.7 | 180.7 → 167.1 | — |
| 2,970 spread 4/9 | 160.8 / 188.2 / 266.0 / 357.8 | 191.5 / 221.0 / 309.3 / 404.8 | 181.2 → 171.0 | — |
| 2,970 spread 1 | 159.6 / 201.2 / 321.0 / 357.0 | 193.7 / 233.8 / 329.2 / 366.2 | 183.3 → 180.1 | — |
| 524 scar | 93.4 / 115.4 / 211.0 / 246.3 | 112.4 / 138.5 / 215.5 / 265.9 | 155.8 → 132.6 | — |
| 1,449 bloom | 190.3 / 217.2 / 329.9 / 372.0 | 216.1 / 248.9 / 347.2 / 508.8 | 186.4 → 172.2 | 400 / 550 |
| 2,092 seed heads | 157.5 / 195.4 / 300.2 / 345.8 | 186.3 / 225.5 / 310.2 / 316.5 | 180.0 → 164.0 | — |
| 265 tipless | 74.2 / 99.8 / 145.2 / 189.1 | 95.7 / 125.6 / 243.3 / 287.3 | 159.5 → 146.0 | — |
| 265 dead | 76.9 / 96.8 / 123.0 / 204.9 | 75.8 / 97.6 / 144.4 / 221.2 | 158.9 → 142.9 | — |
| Seed 0 | 154.8 / 202.1 / 246.8 / 312.8 | 120.6 / 151.4 / 207.1 / 266.9 | 263.4 → 263.4 | 250 |
| Seed 0.40 | 165.2 / 194.8 / 268.5 / 282.6 | 123.9 / 143.7 / 163.5 / 260.0 | 268.9 → 268.9 | 250 |
| Seed 0.75 | 169.3 / 193.3 / 235.6 / 318.0 | 120.8 / 141.9 / 167.5 / 190.7 | 269.9 → 270.0 | 250 |
| Seed 1 | 172.0 / 203.4 / 245.5 / 311.6 | 126.5 / 147.5 / 207.6 / 272.4 | 270.1 → 270.4 | 250 |

**Seven of eight** standard and small-case p95 goals were met.
All eight stayed inside the review thresholds. On the largest pair
the median increased by 115.1 ms. The median of differences within
pairs was +102.8 ms. The new p95 was 942.0 ms against 1,500.

**The 218-node crown exceeded its 300 ms goal by 30.4 ms.** The
p95 in the control also exceeded 300 ms. Four control calls and
three new calls were over that mark. None reached 400 ms. Pairs
8, 15 and 47 took 330.4, 358.7 and 375.8 ms for the new painter
with 326.7, 358.7 and 361.5 ms of process CPU. The three
corresponding 1.3 draws finished under 264 ms each. The long
draws cannot be explained solely by time spent waiting. The
median paired cost increase on this input was 5.0 ms.

The scar case has 165 dead nodes and one remaining living tip at
water 0.81. The flowering host has 14 flowers at 0.86. Two of its
1.4 draws exceeded 400 ms, one reaching 508.8 ms, with a p95 of
347.2 ms. The 2,092-node case at 0.72 includes nine blossoms **and**
nine seed heads. There is no separate target at this size. The
four seed p95s were between 163.5 and 207.6 ms. Four individual
calls across those 192 new draws were over 250 ms.

### Longer check on overlapping leaves

The two cases most affected by long draws during development also
have **120 new pairs each**, separate from the 48 above. Columns
give minimum / median / p95 / p99 / maximum in milliseconds.

| Subject | 1.3 ms | 1.4 ms |
| --- | ---: | ---: |
| 218 dense | 187.98 / 232.42 / 313.89 / 343.69 / 466.83 | 188.87 / 238.63 / 303.21 / 335.24 / 535.04 |
| 2,092 seed heads | 148.73 / 195.80 / 270.48 / 289.82 / 342.95 | 171.85 / 222.58 / 297.59 / 333.38 / 374.84 |

The dense p95 again exceeded its goal, by **3.21 ms**. There
were seven calls over 300 ms and one over 400 ms in each edition.
The new p95 was below the control this time, while the median
paired difference was +6.18 ms. The new painter was faster in
47 pairs. The slowest 1.4 call took 535.04 ms of wall time and
535.00 ms of process CPU in pair 39. The old maximum occurred in
pair 102 with 466.83 and 451.35 ms respectively. Both individual
maxima exceeded the 400 ms review figure. Both p95s stayed below
it. The flowering host with seed heads took an extra 25.07 ms at
the median of differences, with no draws over 400 ms.

Please review the dense-case miss explicitly. The evidence supports
keeping the leaf count, bilinear turns and final Lanczos filter.
The repeated draws do not establish a reliable 300 ms p95 on
this host.

### Exclusive stages on the handoff code

Seven instrumented draws per column, in ms. Each cell gives a
separate median after subtracting nested calls. A dash means no
call. A zero can be a short operation rounded to two decimals.
Only the fingerprint is measured outside the render. The columns
use the same cases as above, including the full-spread root
example. The profiler checks each encoded result against a draw
without instrumentation. Elapsed times include scheduler pauses.
Summing the medians does not give the median of a normal draw.

| Work | First | 218 | Roots | Scars | Bloom | 11,926 | 71,472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Body and widths | 0.02 | 0.15 | 2.65 | 0.47 | 1.14 | 12.35 | 135.98 |
| Projection | 0.04 | 0.21 | 2.89 | 0.47 | 1.47 | 17.60 | 169.15 |
| Edge runs | 0.01 | 0.29 | 2.11 | 0.75 | 1.29 | 11.67 | 145.43 |
| Marks and sorting | 0.04 | 0.35 | 0.36 | 0.16 | 0.38 | 0.94 | 1.98 |
| Blade geometry | 0.15 | 2.80 | 0.99 | 0.16 | 1.39 | 1.21 | 2.44 |
| Optical graph | 0.05 | 0.16 | 1.85 | 0.34 | 0.98 | 8.19 | 104.91 |
| Cross-sections | 0.17 | 4.32 | 24.06 | 7.76 | 20.65 | 56.90 | 96.00 |
| Wood and scars | 1.83 | 25.53 | 47.59 | 23.69 | 47.17 | 73.21 | 118.41 |
| Vessels | 0.16 | 3.21 | 9.95 | 3.39 | 8.88 | 19.27 | 35.75 |
| Fibre geometry | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 |
| Fibre deposition | 0.00 | 0.00 | 2.42 | 0.00 | 0.00 | 0.00 | 0.01 |
| Membranes | 8.61 | 35.09 | 15.15 | 6.83 | 16.26 | 16.32 | 24.56 |
| Shared ribs and veins | 1.02 | 8.46 | 1.97 | 0.26 | 2.67 | 2.35 | 3.61 |
| Emission in veins | 1.01 | 9.07 | 2.41 | 0.32 | 3.46 | 3.53 | 4.61 |
| Blade mesh and rotation | 6.39 | 36.18 | 7.39 | 1.23 | 10.48 | 9.37 | 13.02 |
| Visibility | 3.01 | 21.09 | 13.13 | 5.70 | 12.35 | 13.75 | 16.38 |
| Backdrop | 17.07 | 15.01 | 18.13 | 15.47 | 15.45 | 15.99 | 33.59 |
| Diffusion | 10.26 | 10.88 | 10.96 | 10.27 | 10.13 | 11.54 | 13.98 |
| Final composite | 27.86 | 27.75 | 26.86 | 27.63 | 25.94 | 29.59 | 45.21 |
| PNG | 12.50 | 14.17 | 13.81 | 11.85 | 13.40 | 13.39 | 16.91 |
| Fingerprint | 0.19 | 0.33 | 2.54 | 0.71 | 1.34 | 10.76 | 110.18 |
| Other | 4.30 | 5.34 | 5.25 | 4.49 | 4.93 | 8.05 | 21.86 |
| Nectar | — | — | — | — | 0.42 | — | — |
| Petals | — | — | — | — | 4.66 | — | — |
| Seed heads | — | — | 1.05 | — | — | 1.80 | 1.84 |

On 218 nodes the blade mesh and rotation, membranes, shared veins
and vein light dominate the 0.16 ms spent on optical support. Each
of 160 blades still needs its own pose and two surfaces. The 320
mesh calls and 160 affine calls cover 2,991,676 and 1,373,502
working pixels of bounding rectangles respectively. At 71,472 nodes
plus 8,260 guest nodes the support pass itself costs 104.91 ms,
less than either projection or run assembly. The drawing needs one
field per body and shares the original geometry. See the [earlier
profile](#where-time-goes) and [lossless alternatives](#dense-crown-follow-up-and-encoding-decision)
for the trade-offs behind the remaining dense-case miss.

### Inspecting slow crown draws

A separate instrumented probe ran **120 more alternating pairs**
at 218 nodes. It records exclusive wall intervals for each draw and
observes automatic cyclic collection without changing GC settings.
Keep this diagnostic separate from the uninstrumented comparisons.
Each edition used one process. Every PNG matched that edition's
unmodified draw. All recorded call counts stayed constant.

Split each side by elapsed time, then compare the **mean** over its
slowest 12 draws with the mean over the other 108. The draws in
the slow groups can differ between revisions. The following wall
times are in ms. The leaf row includes both panels, vein work,
rotation, colour and placement. Wood includes its vessels. Finish
includes the final reduction and any light composition. The CPU
row is a separate measurement.

| Interval | 1.3 other 108 | 1.3 slowest 12 | 1.4 other 108 | 1.4 slowest 12 |
| --- | ---: | ---: | ---: | ---: |
| Leaves | 108.72 | 158.79 | 106.16 | 151.77 |
| Wood | 39.00 | 53.14 | 43.89 | 81.91 |
| Optical support | — | — | 0.18 | 0.22 |
| Finish | 19.50 | 24.17 | 43.28 | 51.94 |
| PNG | 18.18 | 20.30 | 16.10 | 21.94 |
| Entire draw | 216.70 | 305.41 | 237.45 | 343.74 |
| Process CPU | 216.53 | 300.45 | 237.01 | 338.40 |

Leaves accounted for 43% of the 106.30 ms increase in 1.4. Wood
accounted for 38.01 ms. The mean is sensitive to one draw in
particular. In pair 72 wood took 259.49 ms out of 521.63 ms, with
just 0.16 ms spent on optical support. The median for wood rose
from 43.01 to 62.18 ms between groups. Neither process incurred
a major page fault in a timed section. The longest observed
cyclic collection was under a millisecond.

The instrumented median / p95 / max were 219.52 / 289.67 / 404.50
and 238.92 / 315.27 / 521.63 ms respectively. The long tail affects
several operations. Instrumentation has its own cost. It cannot
retrospectively identify the cause of the earlier 535 ms draw.

### Three treatments on the same poses

The [study](../scripts/lumenflow_study.py) repeated the twelve
states in three separate processes per state, 24 draws per treatment.
The order of the three blocks rotates between subjects. Times are
median / p95 / maximum in milliseconds. These are supplementary
measurements, less closely paired than the alternating 1.3 comparison.

| Subject | Filaments | Opal | Lumenflow |
| --- | ---: | ---: | ---: |
| First extension | 115.09 / 170.19 / 202.01 | 121.47 / 195.71 / 208.05 | 99.01 / 143.24 / 184.88 |
| 218 dense | 235.47 / 349.94 / 350.72 | 234.79 / 319.89 / 333.59 | 222.28 / 250.23 / 287.17 |
| Full bloom | 236.88 / 301.01 / 302.79 | 237.04 / 315.73 / 316.00 | 243.83 / 341.88 / 405.54 |
| Dead control | 85.31 / 109.57 / 147.17 | 88.39 / 100.93 / 182.48 | 85.71 / 102.28 / 127.73 |
| 11,926 + 266 | 408.38 / 524.36 / 546.47 | 429.74 / 564.71 / 571.59 | 422.97 / 563.39 / 598.68 |

The dead control has identical pixels across treatments. Its maxima
vary by more than 50 ms. The low dense p95 here does not replace
the result of either paired series. The [artistic comparison](#artistic-direction)
was decisive in choosing the treatment.

### Concurrent workers

A fresh process for each load draws from an already loaded,
immutable body for 12 rounds. Two concurrent keys differ in wind.
Keys are prepared before the barrier. A 1 ms asyncio ticker records
oversleep. Each duration column gives p50 / p95 / p99 / maximum
in ms across the listed number of wakes. The observations cluster
by round. The extra memory column compares the sampled peak above
the loaded process in MiB, 1.3 → 1.4. The parent samples at about
2 ms intervals and can miss brief peaks.

| Host × jobs | Wakes | 1.3 ms | 1.4 ms | Extra MiB |
| --- | ---: | ---: | ---: | ---: |
| 218 × 1 | 2,266 → 2,427 | 0.19 / 1.76 / 5.01 / 15.32 | 0.20 / 2.17 / 5.80 / 31.97 | 15.26 → 24.92 |
| 218 × 2 | 3,218 → 3,240 | 0.25 / 1.88 / 4.83 / 43.99 | 0.25 / 1.71 / 7.49 / 79.88 | 24.46 → 44.68 |
| 37,762 × 1 | 2,847 → 3,771 | 0.43 / 4.06 / 7.12 / 22.29 | 0.44 / 4.18 / 8.10 / 26.77 | 24.18 → 35.04 |
| 37,762 × 2 | 4,261 → 5,260 | 0.92 / 5.25 / 10.53 / 24.06 | 0.80 / 4.97 / 9.47 / 44.36 | 42.36 → 64.17 |
| 71,472 × 1 | 3,896 → 5,000 | 0.44 / 4.50 / 7.66 / 30.75 | 0.50 / 5.28 / 9.00 / 38.94 | 32.17 → 44.86 |
| 71,472 × 2 | 5,665 → 7,075 | 1.19 / 6.40 / 11.88 / 52.30 | 1.13 / 5.94 / 11.71 / 96.04 | 58.01 → 83.41 |

All six controlled 1.4 p95s were below 15 ms and at most
1.24 times the matched 1.3 p95. Each individual round also stayed
below 8 ms at p95. Single wakes do tell a different story. Seven
of 12 rounds with two very large jobs had an oversleep above
30 ms. The range of those twelve maxima was 18.31–96.04 ms.
Two dense jobs reached 79.88 ms once. At 71,472 nodes the median
wall time to finish both jobs was 1,362.84 → 1,594.14 ms.

Both the 64 MiB single and 160 MiB double incremental RSS targets
were met. With the largest host already loaded the 1.4 process
started at 49.12 MiB. Its peaks were 93.98 and 132.53 MiB. The
corresponding changes in the separate high-water reading were
44.34 and 82.90 MiB. This test shares one input body. A second
already resident organism would change the starting point. See
the [memory model](#cost-model) for the transient allocations.

### Private commands under contention

The separate command test adds eight scheduled `/plant` calls
12.5 ms apart to two ongoing renders. Six trials give 48 local
calls per row. All 48 joined existing jobs on each side. Both
intervals starting from the scheduled time are minimum / median /
p95 / maximum in milliseconds. Entry p95 starts when the callback
actually begins and ends at the local defer. The last two columns
show the worst trial p95 and worst single oversleep in ms.

| Host | Due to defer | Entry p95 | Due to reply | Worst loop p95 | Peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| 218 · 1.3 | 0.04 / 0.79 / 5.28 / 12.61 | 0.039 | 294.0 / 387.8 / 531.4 / 554.4 | 3.21 | 46.87 |
| 218 · 1.4 | 0.14 / 0.74 / 3.11 / 7.80 | 0.097 | 322.6 / 423.0 / 604.7 / 629.7 | 2.48 | 82.35 |
| 71,472 · 1.3 | 1.21 / 44.86 / 218.74 / 388.72 | 0.268 | 1,899.2 / 2,300.8 / 2,799.8 / 2,857.8 | 11.06 | 371.51 |
| 71,472 · 1.4 | 0.04 / 1.69 / 6.82 / 8.71 | 0.061 | 1,936.6 / 2,051.7 / 2,299.9 / 2,325.1 | 7.86 | 201.94 |

The largest input reached the local defer much earlier than in
1.3. The reply p95 fell by about 500 ms in this series, **after
increasing** in the third series. At 218 nodes the new p95 took
73 ms longer to reply. In all six 1.4 trials on the large plant,
the ticker recorded at least one pause above 110 ms. No HTTP or
gateway time is included. See the [pause investigation](#inspecting-long-wakes)
before interpreting the short deferral time.

### Cache and repeated reads

Eight callers use one computed key on an empty cache. On both
sides all subjects produced exactly one miss, one draw, seven
joins and then 24 hits. Each warm call includes rebuilding the full
key on a worker. Durations are in ms, except for the last column,
which is the 1.4 median lookup time in **microseconds**. Each cold
group gives one observation.

| Subject | Cold group | Warm p50 | 1.4 p95 | 1.4 key p50 | Lookup µs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seed 0.75 | 231.3 → 154.9 | 0.06 → 0.08 | 0.17 | 0.08 | 1.4 |
| 2 first | 106.6 → 113.5 | 0.21 → 0.17 | 0.51 | 0.17 | 1.4 |
| 218 dense | 365.4 → 313.9 | 0.93 → 0.24 | 0.70 | 0.23 | 2.1 |
| 236 | 188.7 → 206.0 | 0.36 → 0.33 | 1.37 | 0.33 | 2.9 |
| 1,449 | 236.3 → 227.1 | 1.12 → 1.10 | 1.59 | 1.09 | 3.6 |
| 4,112 | 214.6 → 255.7 | 2.83 → 2.99 | 3.61 | 2.99 | 5.1 |
| 11,926 + 266 | 289.1 → 335.3 | 8.38 → 9.86 | 12.56 | 9.84 | 8.2 |
| 37,762 + 3,563 | 583.3 → 583.3 | 37.77 → 33.62 | 40.50 | 33.60 | 9.0 |
| 71,472 + 8,260 | 986.8 → 974.1 | 90.47 → 77.28 | 97.05 | 77.26 | 9.9 |

Sequential requests on the largest input still pay for an exact
body key. The 77.26 ms median key time includes the worker hop
and scheduled yields. Once the key exists, the median time for
the lookup is 9.9 µs. A newly sampled moisture value can change
the key between requests. The [in-flight sharing](#dispatch-and-delivery)
helps simultaneous readers of the same frozen object. It leaves no
persistent body cache.

### Sixteen guilds on a common observation clock

Seven matched process pairs give 21 measured ticks, with four
seeds and twelve grown plants. Values are minimum / median /
p95 / maximum in ms. The two interval rows count simultaneous
activity once. The endpoint only simulates the Discord call.
The [method and first series](#sixteen-guilds) describe the
database, worker limits and ordering of the two phases.

| Metric | 1.3 ms | 1.4 ms |
| --- | ---: | ---: |
| Biological update | 172.68 / 199.15 / 287.06 / 386.98 | 162.58 / 194.86 / 237.72 / 238.28 |
| Through delivery | 1,618.50 / 1,837.06 / 2,227.26 / 2,245.46 | 1,894.44 / 2,270.53 / 2,632.25 / 3,246.34 |
| Unchanged pass | 19.31 / 24.52 / 43.61 / 59.15 | 20.21 / 24.73 / 47.79 / 54.33 |
| Painting intervals | 1,416.90 / 1,612.52 / 1,929.76 / 1,976.95 | 1,707.02 / 2,055.97 / 2,384.26 / 2,994.30 |
| Mock endpoints | 0.13 / 0.18 / 0.45 / 0.68 | 0.13 / 0.19 / 0.32 / 0.77 |

The median of the seven run medians went from 1,806.41 to
**2,360.38 ms**, a margin of only 39.62 ms below the 2.4 s goal.
Six of the seven new run medians met it. Five of 21 individual
ticks exceeded 2.4 s. The second tick of run five was the only
one over 3 s. Of its 3,246.34 ms, 237.32 ms went to the biological
update. The 14 paintings covered 2,994.30 ms and the 14 simulated
endpoints 0.77 ms. The same 1.3 tick took 1,768.31 ms. Across
the seven runs the biology median of medians was 199.15 → 197.19
ms. There is no consistent regression in that phase in this sample.

For each revision, each run's 42 changed uploads followed 16 initial
uploads. Together the 42 attachments fell from 8,058,855 to 7,301,344
bytes and the retained image bytes from 6,029,692 to 5,437,210.
All 48 unchanged checks per run, 36 of them grown portraits,
avoided rendering and uploading despite an emptied byte cache.
This covers receipt reuse. It makes no prediction about actual
network or Discord latency.

### Existing tools

The original tools also ran unchanged in both checkouts where
possible. The standard synthetic 16-guild tick used 80 SQL statements,
16 commits and zero Discord calls on each side. The continuity harness
retained the 11,926-node body and 41,444-byte Nord picture. In the
separate Clearwater workload, 48 dry ticks per revision led to zero
renders and uploads. The changing wet workload required 48 of each.
Both database checks passed in each tree.

The existing seed harness measured 72 draws after a full warm-up in
each of two separate processes. Median / p95 / max went from
210.94 / 278.39 / 343.05 to 140.80 / 241.30 / 321.64 ms. This
supports the tighter [alternating seed comparison](#third-paired-series).
The 1.4 p95 met 250 ms. The maximum exceeded it.

The original mixed delivery harness gave 306.25 → 182.89 ms for
biology, 2,189.11 → 2,018.32 ms through delivery and 27.58 →
26.05 ms for an unchanged pass, each a median of five run medians.
The input and final bodies matched. This harness samples its own
clock in each run. Use the paired observation clock above to judge
the delivery target. Growth rules are unchanged. Neither of these
timing differences demonstrates a change in biological complexity.

Seven pairs of the earlier one-year, single-worker ticker probe gave
a median p95 of 4.76 → 4.33 ms. The worst individual wakes reached
55.86 → 27.11 ms. This separate tool takes the rounded zero-based
rank `0.95 × (n − 1)` and draws three times per measurement.

## Development measurements

### Cold rendering by size

All durations below are min / median / p95 / max in ms. Sizes are
KiB and include the encoded attachment. The last column gives the
p95 target and review threshold in ms. The two small special cases
use full water. The standard sizes use 0.70. Wind and spread are zero.

| Host + guest | 1.3 (ms) | 1.4 (ms) | KiB 1.3 → 1.4 | Target / review |
| --- | ---: | ---: | ---: | ---: |
| 2 first | 70.4 / 84.4 / 125.8 / 176.8 | 84.0 / 95.9 / 128.4 / 171.7 | 165.4 → 164.8 | 300 / 400 |
| 218 dense | 166.3 / 218.2 / 315.3 / 377.6 | 176.9 / 219.1 / 293.3 / 323.3 | 247.4 → 253.8 | 300 / 400 |
| 236 | 129.7 / 156.3 / 202.7 / 216.2 | 137.3 / 175.0 / 214.3 / 297.8 | 205.7 → 211.4 | 300 / 400 |
| 1,449 | 152.9 / 196.6 / 242.3 / 259.4 | 183.8 / 211.3 / 300.8 / 301.2 | 180.5 → 189.7 | 400 / 550 |
| 4,112 | 185.6 / 220.2 / 264.7 / 282.1 | 225.8 / 261.9 / 309.6 / 309.7 | 171.3 → 177.0 | 500 / 700 |
| 11,926 + 266 | 258.3 / 295.6 / 356.5 / 418.3 | 305.9 / 347.7 / 410.9 / 420.5 | 182.7 → 187.9 | 700 / 1,000 |
| 37,762 + 3,563 | 368.0 / 425.7 / 484.6 / 608.7 | 420.8 / 491.3 / 602.5 / 630.2 | 177.6 → 187.4 | 1,000 / 1,500 |
| 71,472 + 8,260 | 536.5 / 674.3 / 813.8 / 934.2 | 647.8 / 795.2 / 1,001.9 / 1,015.5 | 165.3 → 171.9 | 1,500 / 2,000 |

All eight p95 estimates meet their respective targets in this run.
The dense body leaves only about 7 ms of margin. Each of its 16 tips
has ten blades. In a separate 72-pair run during development with the
same image digests, its p95 was 288.6 → 277.1 ms, with a 387.4 ms
maximum on the new side. A shorter paired pilot reached 306.6 ms
and an unpaired development run reached 323.6 ms. These are real
excursions above the target. Neither the target nor a frame time
is guaranteed on a shared host.

### State and seed sensitivity

The same 24-pair method, units and order apply. The water sweep uses
a single 1,449-node body. The root sweep uses a 2,970-node body at
0.75. Its middle input is voice 5/6, giving spread 4/9. The 265-node
controls use full spread at 0.8. The closed seed is `5c3bd2e568ec61ee`.

| Subject | 1.3 (ms) | 1.4 (ms) | KiB 1.3 → 1.4 |
| --- | ---: | ---: | ---: |
| Dry, 0 | 109.5 / 142.4 / 205.3 / 206.0 | 118.6 / 156.4 / 222.1 / 255.2 | 149.4 → 140.6 |
| Water 0.40 | 149.8 / 181.7 / 221.2 / 239.0 | 173.1 / 215.3 / 273.3 / 328.2 | 168.2 → 173.9 |
| Water 1 | 154.3 / 177.7 / 227.3 / 255.6 | 176.1 / 215.6 / 263.0 / 318.2 | 191.3 → 201.7 |
| Spread 0 | 147.2 / 177.7 / 236.8 / 267.4 | 168.4 / 208.7 / 244.7 / 328.9 | 180.7 → 190.6 |
| Spread 4/9 | 156.5 / 184.5 / 225.7 / 240.6 | 187.8 / 232.3 / 302.2 / 340.3 | 181.2 → 194.6 |
| Spread 1 | 159.4 / 186.2 / 220.2 / 245.5 | 183.8 / 232.9 / 297.9 / 367.7 | 183.3 → 203.8 |
| 524, 165 dead | 89.8 / 114.1 / 132.1 / 170.9 | 108.2 / 130.1 / 171.4 / 198.8 | 155.8 → 155.1 |
| 1,449, bloom | 176.4 / 210.7 / 235.8 / 258.2 | 213.9 / 237.8 / 298.5 / 311.4 | 186.4 → 196.8 |
| 2,092, heads | 171.8 / 197.1 / 222.3 / 225.9 | 192.2 / 230.2 / 260.7 / 271.6 | 180.0 → 188.2 |
| 265, tipless | 76.9 / 98.2 / 119.5 / 151.0 | 106.0 / 125.0 / 188.7 / 208.8 | 159.5 → 167.2 |
| 265, dead | 73.2 / 84.5 / 97.3 / 125.8 | 71.6 / 86.6 / 119.9 / 134.1 | 158.9 → 159.5 |
| Seed 0 | 157.9 / 177.9 / 216.7 / 226.9 | 137.4 / 156.5 / 180.7 / 197.2 | 263.4 → 263.4 |
| Seed 0.40 | 174.2 / 199.3 / 226.9 / 291.1 | 145.2 / 169.5 / 204.6 / 222.9 | 268.9 → 268.9 |
| Seed 0.75 | 186.3 / 215.0 / 275.7 / 286.4 | 152.9 / 182.5 / 249.0 / 254.9 | 269.9 → 270.0 |
| Seed 1 | 164.0 / 188.9 / 224.8 / 262.5 | 137.8 / 162.9 / 205.3 / 229.9 | 270.1 → 270.4 |

All four v2 seed p95s were at or below 250 ms here. Earlier 24-pair
tests did exceed it at 0.75, with p95 265.7 → 283.8 ms and maxima
336.2 → 403.9 ms. A 72-pair repeat on that input gave 254.1 → 213.4 ms
p95 and 199.5 → 169.2 ms median. The savings from narrower mask
operations are consistent in the medians. Leave room for tail variation.

The independent [seed harness](../bench/seed_cost.py) exercises six seeds
and six water levels twice after a warm-up round. With separate runs the
72 draws gave 197.8 / 296.0 / 318.4 → 186.4 / 251.7 / 287.4 ms
(median / p95 / max). This v2 p95 **exceeded the target by 1.7 ms**.
Repeating the same sequence in two processes with alternating pair order
gave 179.3 / 240.3 / 307.8 → 156.6 / 191.4 / 315.0 ms. The occasional
long draw persists. Further trials with narrower dust, ripple and
downsampling passes gave no consistent improvement in p95. The retained
crops keep a wider margin around the light sources.

With the original level 2 encoder, the median / p95 / maximum
PNG sizes across the 72 grown matrix frames were 165.5 / 213.9 / 224.2 KiB. Across all 716 Lumenflow
exposures including the corners they were 220.0 / 253.9 / 284.6 KiB.
The 72 Firstlight v2 matrix exposures measured 267.6 / 275.8 / 278.8
KiB. All are below the 350 KiB p95 goal, 512 KiB usual size and
768 KiB review threshold. The larger sheets are offline evidence.

### Where time goes

Exclusive median wall milliseconds for seven instrumented draws per
case. Instrumentation subtracts nested calls and checks the final bytes
against an uninstrumented draw. Each cell has its own median, so a
column sum need not equal a normal call. A dash means no calls.
The root column uses full spread. Fingerprinting is separate.

| Stage | First | 218 | Roots | Scars | Bloom | 11,926 | 71,472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Structural support and world map | 0.02 | 0.21 | 3.18 | 0.50 | 1.47 | 14.18 | 107.78 |
| Projection and distal lengths | 0.04 | 0.22 | 4.12 | 0.53 | 1.78 | 18.08 | 153.46 |
| Run extraction | 0.01 | 0.37 | 2.78 | 0.75 | 1.32 | 12.48 | 115.87 |
| Mark assembly and sort | 0.04 | 0.43 | 0.42 | 0.16 | 0.39 | 0.82 | 1.55 |
| Blade geometry | 0.14 | 2.58 | 1.02 | 0.14 | 1.50 | 1.32 | 1.20 |
| Living graph | 0.04 | 0.15 | 1.73 | 0.34 | 1.02 | 9.73 | 78.73 |
| Cross sections | 0.17 | 4.81 | 25.27 | 8.75 | 21.28 | 61.64 | 76.85 |
| Wood and silver surfaces | 1.83 | 27.45 | 50.48 | 25.33 | 49.51 | 78.49 | 92.12 |
| Vessel masks | 0.23 | 3.09 | 11.31 | 3.53 | 9.27 | 19.41 | 28.16 |
| Other membrane work | 8.53 | 33.44 | 16.05 | 7.84 | 18.17 | 16.49 | 17.95 |
| Mesh and rotation | 5.97 | 39.20 | 7.94 | 1.28 | 11.75 | 9.65 | 10.84 |
| Shared veins and flecks | 1.34 | 8.65 | 1.98 | 0.32 | 2.88 | 2.43 | 2.45 |
| Leaf source masks | 1.28 | 9.51 | 2.82 | 0.50 | 3.22 | 3.36 | 4.34 |
| Root geometry | <0.01 | <0.01 | 0.33 | <0.01 | <0.01 | <0.01 | <0.01 |
| Root surface and light | <0.01 | <0.01 | 2.26 | <0.01 | <0.01 | <0.01 | 0.01 |
| Petals and stamens | – | – | – | – | 5.20 | – | – |
| Warm eye | – | – | – | – | 0.49 | – | – |
| Seed heads | – | – | 1.07 | – | – | 2.39 | 1.22 |
| Surface and light deposition | 3.03 | 21.73 | 13.28 | 5.77 | 13.16 | 13.70 | 12.43 |
| Background | 15.65 | 16.81 | 15.74 | 16.37 | 15.69 | 15.69 | 27.82 |
| Scattering | 10.86 | 11.18 | 10.28 | 10.91 | 10.97 | 11.11 | 12.17 |
| Direct and final composition | 27.90 | 31.93 | 29.19 | 28.34 | 28.32 | 30.87 | 30.03 |
| PNG | 15.17 | 19.35 | 16.81 | 15.15 | 16.08 | 18.51 | 18.61 |
| Palettes and other overhead | 4.14 | 5.63 | 4.88 | 4.95 | 4.91 | 8.17 | 14.20 |
| Identity, separate | 0.14 | 0.34 | 2.68 | 0.84 | 1.64 | 10.83 | 82.06 |

The dense case made 480 leaf transforms, two meshes and one rotation
per blade. They addressed 2,991,676 mesh-box and 1,373,502 affine-box
pixels. The 188 deposits covered 1,881,870 local pixels before
overlap. There was one anatomical analysis and one optical reduction.
Tight rotation bounds cut the earlier affine footprint from about
2.79 million pixels to 1.37 million. Shared vein curves and cropped
alpha tiles keep the second pass local. The graph is cheap here. The
large host instead spends much of its time projecting, grouping and
reading the two bodies. A constant number of full-frame passes still
matters for the first stem.

### Alternative treatments

Each treatment ran in a separate process with 24 draws per input.
The order rotates between subjects. Times are median / p95 ms.
These are independent blocks, less closely paired than the cold series.
The controls change several artistic choices at once.

| State | Filaments | Opal | Lumenflow | Peak extra MiB in that order |
| --- | ---: | ---: | ---: | ---: |
| First | 111.9 / 129.7 | 113.5 / 148.4 | 116.9 / 155.9 | 25.0 / 26.1 / 24.5 |
| 218 | 226.7 / 251.6 | 244.8 / 316.6 | 238.3 / 291.0 | 25.3 / 26.5 / 24.6 |
| Scars | 170.1 / 236.3 | 170.4 / 194.3 | 130.0 / 154.3 | 25.1 / 26.3 / 24.6 |
| Bloom | 235.7 / 283.8 | 238.4 / 278.7 | 215.5 / 295.1 | 25.4 / 26.8 / 25.3 |
| Tipless | 120.3 / 158.5 | 126.7 / 167.2 | 117.9 / 143.0 | 24.9 / 26.2 / 24.5 |
| Dead | 87.5 / 105.2 | 88.9 / 117.8 | 93.4 / 131.6 | 19.8 / 19.8 / 19.8 |
| Dry | 168.5 / 213.8 | 174.8 / 220.2 | 162.1 / 194.7 | 20.2 / 20.2 / 20.2 |
| 11,926 | 348.4 / 409.6 | 375.3 / 465.5 | 363.0 / 409.1 | 28.4 / 29.8 / 27.8 |
| Full roots, 0.08 | 188.8 / 231.1 | 171.3 / 204.2 | 173.5 / 197.4 | 25.5 / 26.5 / 24.9 |
| Full roots, 0.15 | 190.3 / 249.9 | 203.1 / 256.2 | 194.3 / 228.8 | 25.4 / 26.6 / 25.0 |
| Full roots, 0.40 | 214.2 / 274.3 | 217.4 / 244.1 | 208.4 / 274.6 | 25.6 / 26.7 / 25.1 |
| Full roots, 0.86 | 269.9 / 339.5 | 254.9 / 302.8 | 246.8 / 292.8 | 25.6 / 26.6 / 25.0 |

In the dense crown Filaments bought time at the cost of much of
the light. Opal cost more in this comparison. The differences reverse
on some other bodies. A dead host without a guest yields identical
pixels in all three treatments. The spread in those timings illustrates
the noise in a ranking by speed alone.

### Render workers and resident memory

One already loaded body, a fresh interpreter per condition and
twelve rounds of one or two distinct winds. A barrier starts the
ordinary workers together. Each round opens an empty RenderCache
with precomputed distinct keys. Constant sky and satin can be warm
after round one. A 1 ms asyncio ticker records excess wake time,
clamped at zero. The first table pools wakes within each condition.
Wakes within a round are correlated. The two job times end when both jobs finish.

| Host × jobs | Wakes, old → new | 1.3 p50 / p95 / p99 / max ms | 1.4 p50 / p95 / p99 / max ms | Median wall ms, old → new |
| --- | ---: | ---: | ---: | ---: |
| 218 × 1 | 1,921 → 1,990 | 0.16 / 1.39 / 3.91 / 72.98 | 0.15 / 1.20 / 4.09 / 45.43 | 217.7 → 222.3 |
| 218 × 2 | 3,355 → 3,232 | 0.32 / 2.74 / 7.41 / 54.04 | 0.25 / 1.90 / 7.33 / 47.13 | 511.3 → 418.0 |
| 37,762 × 1 | 2,777 → 3,669 | 0.44 / 4.25 / 7.88 / 50.40 | 0.44 / 4.34 / 8.16 / 18.50 | 462.0 → 597.8 |
| 37,762 × 2 | 4,399 → 5,361 | 1.05 / 6.07 / 12.60 / 59.37 | 0.93 / 5.30 / 10.48 / 21.78 | 962.5 → 1,108.0 |
| 71,472 × 1 | 4,019 → 4,956 | 0.53 / 5.35 / 8.93 / 22.19 | 0.48 / 4.65 / 8.45 / 29.05 | 685.9 → 822.5 |
| 71,472 × 2 | 5,502 → 6,884 | 1.15 / 6.17 / 12.83 / 51.82 | 1.19 / 6.18 / 13.09 / 81.81 | 1,296.3 → 1,670.1 |

All controlled render p95s stayed within 15 ms and below 1.5 times
their paired baseline. There were still long wakes. With two jobs on
the largest body, round maxima ranged from 14.8 to 81.8 ms, with
five rounds above 30 ms. The two dense jobs had one round at 47.1
ms. A prior 12-round pair on the largest input returned 6.01 ms p95
and 70.32 ms maximum for 1.4. These bursts warrant attention when
adding any future work.

The parent samples resident pages in `/proc/<pid>/statm` about every
2 ms. Extra RSS is the sampled maximum less the baseline after imports,
body creation and garbage collection. The last column independently
subtracts the previous `ru_maxrss` from the final high-water mark.
It may understate the draw if setup peaked above the loaded baseline.
Short spikes may fall between samples. These values include allocator
retention, thread start, temporary layers, PNGs and harness overhead.
They cannot isolate an individual allocation or forecast total bot RSS.

| Host × jobs | 1.4 loaded MiB | 1.4 peak MiB | Extra MiB, 1.3 → 1.4 | 1.4 high-water Δ MiB |
| --- | ---: | ---: | ---: | ---: |
| 218 × 1 | 25.6 | 50.5 | 15.24 → 24.91 | 24.7 |
| 218 × 2 | 25.6 | 70.4 | 24.41 → 44.78 | 44.5 |
| 37,762 × 1 | 37.8 | 73.0 | 24.18 → 35.21 | 34.9 |
| 37,762 × 2 | 37.8 | 102.7 | 42.11 → 64.91 | 64.5 |
| 71,472 × 1 | 49.0 | 93.4 | 32.11 → 44.40 | 43.9 |
| 71,472 × 2 | 49.0 | 131.9 | 58.41 → 82.85 | 82.4 |

The biggest cases stay below the extra 64 MiB single and 160 MiB
double targets. Both jobs use the same immutable resident body. Two
different resident bodies would change the baseline.

### Cache and private requests

For each state, time one cold group of eight callers with a common key
computed once. Then repeat 24 times, computing the complete key on a
worker before each lookup. Each revision has one miss, seven waiters,
one retained file and 24 hits per case. The first group is a single
observation. Warm intervals are min / median / p95 / max in ms.

| Host | Cold group ms, 1.3 → 1.4 | 1.3 warm ms | 1.4 warm ms | 1.4 key p50 ms | 1.4 lookup p50 µs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seed 0.75 | 258.1 → 197.1 | 0.07 / 0.08 / 0.23 / 0.31 | 0.05 / 0.08 / 1.62 / 2.44 | 0.075 | 1.2 |
| 2 | 111.7 → 120.6 | 0.06 / 0.12 / 0.45 / 0.70 | 0.06 / 0.07 / 0.30 / 0.42 | 0.070 | 1.1 |
| 218 | 272.3 → 280.9 | 0.22 / 0.32 / 0.61 / 1.33 | 0.22 / 0.26 / 1.26 / 1.90 | 0.260 | 2.3 |
| 236 | 229.3 → 204.6 | 0.20 / 0.30 / 0.74 / 0.84 | 0.18 / 0.32 / 0.67 / 1.18 | 0.306 | 2.5 |
| 1449 | 305.8 → 320.1 | 1.08 / 1.71 / 2.98 / 3.39 | 0.85 / 1.07 / 3.04 / 5.59 | 1.059 | 3.6 |
| 4112 | 250.5 → 280.5 | 2.78 / 3.57 / 5.42 / 6.73 | 3.06 / 3.70 / 6.41 / 7.66 | 3.659 | 7.2 |
| 11926 | 376.0 → 413.5 | 8.53 / 9.15 / 12.26 / 12.57 | 8.51 / 9.89 / 12.40 / 15.55 | 9.860 | 7.2 |
| 37762 | 492.9 → 671.3 | 29.09 / 34.72 / 44.73 / 48.65 | 32.93 / 39.70 / 46.35 / 56.93 | 39.651 | 8.0 |
| 71472 | 774.9 → 776.9 | 68.43 / 77.74 / 92.56 / 97.02 | 60.10 / 67.69 / 78.07 / 106.98 | 67.676 | 8.3 |

Hashing dominates a warm read for old plants. A separate burst test
starts two renders and schedules eight real `/plant` callbacks 12.5 ms
apart, with mocked endpoints. Six paired trials give 48 deferrals per
body per revision, all sharing in-flight renders. Delays from the
scheduled time include loop contention before callback entry. Completion
includes the two panels, description, wait and local follow-up.

| Host | Scheduled to defer 1.3 (ms) | Scheduled to defer 1.4 (ms) | Completion p95 ms, 1.3 → 1.4 |
| --- | ---: | ---: | ---: |
| dense | 0.07 / 0.69 / 7.39 / 9.58 | 0.11 / 0.79 / 3.45 / 6.97 | 381.1 → 426.3 |
| 71472 | 0.75 / 56.70 / 304.46 / 324.31 | 0.17 / 3.31 / 22.72 / 26.34 | 2,503.8 → 2,828.1 |

These are again min / median / p95 / max for deferrals. From **entry**
to local defer the largest 1.4 p95 was below 0.04 ms. With eight
contending readers on the largest body, per-trial ticker p95s ranged
from 8.19 to 12.32 ms. The worst wake was 162.52 ms, down from
308.12 ms. This is a different load from isolated rendering. Moving
the panel scans off the loop and yielding during hashing helps early
responses. Completing all the replies still takes longer than on 1.3.
These are offline timings without network, gateway or Discord limits.

### Sixteen guilds

[Matched delivery](../bench/lumenflow_delivery.py) uses the
[Jadeweave workload](../bench/jadeweave_delivery.py) in a fresh process
per side for seven alternating pairs. Four germs and twelve grown
plants use temporary databases, normal workers and mocked message
methods. Stage the same observation instants for both versions,
60 seconds short of each hourly checkpoint and then 60 seconds of
observed time. Keep real elapsed-time, event loop and cache clocks.
Check the loaded and final bodies and all four batches of painter
inputs, independent of completion order. There are 16 initial
uploads and three ticks of 14 changes each per run.

Each tick first completes biology with requests captured, then drains
ordinary delivery. This measures a staged sum, excluding preparation of
the test database. For overlapping workers count the union of painter
intervals. Endpoint time counts only the local mock calls. Remaining
time includes keys, panels, scheduling, persistence and routing. The
three intervals are not an additive profile of a concurrent deployment.

| Interval | 1.3 (ms) | 1.4 (ms) |
| --- | ---: | ---: |
| Initial send, 7 runs | 1,911.6 / 1,955.7 / 2,168.9 | 2,029.3 / 2,203.8 / 2,468.3 |
| Biology only | 157.85 / 182.89 / 237.27 / 239.11 | 152.37 / 178.60 / 234.05 / 242.38 |
| Through delivery | 1,535.29 / 1,708.79 / 1,915.39 / 1,956.80 | 1,738.18 / 1,969.79 / 2,123.28 / 2,226.76 |
| Painting coverage | 1,370.44 / 1,493.79 / 1,700.01 / 1,763.93 | 1,561.76 / 1,784.30 / 1,905.21 / 2,023.32 |
| Mock endpoints | 0.12 / 0.17 / 0.28 / 0.32 | 0.13 / 0.18 / 0.32 / 0.56 |
| Unchanged pass | 18.68 / 21.69 / 29.41 / 31.99 | 18.17 / 25.29 / 34.26 / 49.52 |

The initial send shows min / median / max. Others show min / median /
p95 / max over 21 observations, clustered by run. The median of the
seven per-run medians was 1,691 → 1,937 ms through delivery, below the
2.4 s goal. Biology alone was 189 → 176 ms on that basis. Across the
three ticks, uploads grew from 8,058,855 to 8,213,803 bytes and retained
PNG bytes from 6,029,692 to 6,159,951. The three unchanged passes after
clearing the cache avoided all 48 renderings and uploads in each run,
36 of them grown. Receipts alone were sufficient.

An earlier development series without matched display times had a
2.26 s median of medians for the new painter with one run at 3.18 s.
That variation is a reason to keep testing on the target host. These
benchmarks establish neither a production latency guarantee nor a
capacity allowance for another rendering pass.

### Second paired series

The tables above describe the first complete trial, after the root
and worker changes and before the finite-input guard. The original
Jadeweave side is always the same verified export. A second full
measurement at `99a1c73` included the guard and the decoded diagnostic
check. It doubled the cold sample to **48 alternating pairs** per
case. The p95 is now observation 46. The inputs, domain, bytes and
SHA-256 of every one of the 23 cases matched the earlier series on
each side. Other modes used the same sample counts as before.

| Host + guest | 1.3 median / p95 / max ms | 1.4 median / p95 / max ms | 1.4 p95 goal ms |
| --- | ---: | ---: | ---: |
| 2 first | 83.5 / 102.9 / 114.1 | 95.9 / 124.6 / 129.4 | 300 |
| 218 dense | 223.4 / 314.9 / 319.6 | 228.5 / 277.4 / 302.4 | 300 |
| 236 | 153.4 / 204.1 / 323.9 | 173.2 / 245.0 / 349.9 | 300 |
| 1,449 | 184.4 / 261.9 / 283.9 | 214.6 / 258.5 / 353.7 | 400 |
| 4,112 | 216.2 / 303.4 / 306.5 | 254.7 / 419.9 / 503.0 | 500 |
| 11,926 + 266 | 338.8 / 451.6 / 543.5 | 379.1 / 525.2 / 555.2 | 700 |
| 37,762 + 3,563 | 417.5 / 522.0 / 566.6 | 510.3 / 693.9 / 972.3 | 1,000 |
| 71,472 + 8,260 | 608.9 / 784.0 / 897.7 | 726.6 / 859.0 / 931.4 | 1,500 |
| Seed 0 | 181.6 / 243.7 / 352.4 | 155.7 / 187.9 / 234.0 | 250 |
| Seed 0.40 | 220.6 / 292.8 / 396.5 | 188.6 / **255.9** / 314.7 | 250 |
| Seed 0.75 | 230.2 / 286.1 / 296.1 | 197.0 / **259.9** / 293.8 | 250 |
| Seed 1 | 235.8 / 355.3 / 443.9 | 200.0 / **263.5** / 318.3 | 250 |

The eight grown sizes met their p95 goals. All four seed cases
improved over the paired control. Three v2 cases still exceeded
250 ms. The dense profile again showed 43.9 ms of mesh and rotation,
38.9 of membrane work, 11.6 of vein sources, 26.5 of deposition,
13.1 of scatter and 20.7 of encoding against 0.21 for the graph.

For the largest single and double jobs, sampled extra RSS was 44.40
and 83.78 MiB. Two cold misses on that host gave 6.04 → 5.10 ms loop
p95, 10.63 ms new p99 and 37.65 ms new maximum. All six controlled
conditions stayed within 15 ms and 1.5× their respective 1.3 p95.
The longest new wake was 71.45 ms on the 37,762-node single job.
The mixed biology median was 236.60 → 190.38 ms and the total
1.84 → 2.08 s. The median of the seven total medians was 1.87 →
2.06 s. All 48 unchanged updates per run were skipped again.

The separate eight-reader stress test gave 217.25 → 33.75 ms p95
to defer on the largest input. The private replies took 2.31 →
4.05 s at p95. Each reader was still hashing the same frozen body
before the cache could share a paint. One of the six new trials
also reached 15.25 ms ticker p95 with all the readers competing.

### Third paired series

With `2a432f2` the first overlapping reader computes the body stream
for its peers. Firstlight groups dust into disjoint local patches
and crops its oversized detail masks on whole filter blocks.
The third run covered the same 23 cases with 48 pairs each and all
the other modes. All 23 inputs and PNG digests still match the first and
second measurements on each side.

**The dense crown missed its 300 ms goal.** It stayed within the
400 ms review threshold. The other seven main sizes and all four
individual seed cases met their p95 targets. Times below include the
PNG encoder. Columns give min / median / p95 / max in milliseconds.

| Host + guest | Jadeweave or seed v1 | Lumenflow or seed v2 | New PNG KiB |
| --- | ---: | ---: | ---: |
| 2 first | 72.6 / 85.6 / 108.9 / 148.6 | 82.9 / 96.6 / 133.5 / 137.4 | 164.8 |
| 218 dense | 194.8 / 232.9 / 272.7 / 314.3 | 194.0 / 253.7 / 335.2 / 395.1 | 253.8 |
| 236 | 115.6 / 137.4 / 188.4 / 198.9 | 132.2 / 151.5 / 193.0 / 267.4 | 211.4 |
| 1,449 | 161.4 / 207.3 / 266.7 / 335.9 | 190.2 / 239.5 / 301.4 / 415.5 | 189.7 |
| 4,112 | 171.8 / 223.8 / 328.5 / 345.2 | 204.7 / 270.5 / 397.9 / 433.3 | 177.0 |
| 11,926 + 266 | 258.7 / 319.9 / 427.2 / 482.6 | 286.9 / 363.7 / 542.1 / 587.9 | 187.9 |
| 37,762 + 3,563 | 343.4 / 415.7 / 509.0 / 536.8 | 407.6 / 476.6 / 623.6 / 686.3 | 187.4 |
| 71,472 + 8,260 | 512.9 / 610.9 / 738.4 / 842.5 | 554.2 / 717.4 / 855.6 / 907.8 | 171.9 |
| Seed 0 | 162.7 / 214.9 / 290.6 / 319.9 | 126.1 / 157.3 / 203.1 / 250.9 | 263.4 |
| Seed 0.40 | 156.0 / 188.7 / 223.8 / 266.9 | 115.5 / 140.7 / 180.3 / 188.0 | 268.9 |
| Seed 0.75 | 172.9 / 211.2 / 270.8 / 295.7 | 122.3 / 157.7 / 198.3 / 227.3 | 270.0 |
| Seed 1 | 172.1 / 197.4 / 238.0 / 249.1 | 127.6 / 144.9 / 202.2 / 257.2 | 270.4 |

Of 48 dense draws, nine exceeded 300 ms on the new side, one on the
old. The p95s of the three complete 1.4 series were 293.3, 277.4 and
335.2 ms. The same painter also reached 327.0 ms in the last study
block. At 1,449 nodes and full moisture p95 reached 390.0 ms. On the
separate 2,092-node fruit case, p95 was 292.1 → 466.0 ms. Three new
draws took more than 400 ms and the slowest took 609.9 ms, including
606.4 ms of CPU time. There is no separate target at 2,092. This
exceeds the neighbouring 1,449-node goal and is below its 550 ms
p95 review threshold. The long tail includes real CPU time. Waiting
to be scheduled would not by itself explain those samples.

The dense profile attributed medians of 51.1 ms to meshes and blade
rotation, 45.4 to membranes, 12.9 to shared veins, 14.0 to their
separate source, 25.9 to occlusion across materials, 13.1 to scatter
and 27.2 to PNG encoding. The optical graph took 0.15 ms. At 71,472
the graph took 71.8 ms, analysis 109.1, projection 154.8 and edge runs
108.8. Fingerprinting separately took 89.0 ms in that profile.

On 72 interleaved calls over the original six seeds at six moisture
levels, median / p95 / max fell from 205.9 / 283.6 / 384.6 in v1
to 150.6 / 229.5 / 298.1 ms. Comparing v2 just before and after the
last optimization on the same fixtures, with **identical PNG bytes**,
gave 173.8 / 227.4 / 285.1 → 141.8 / 194.4 / 273.6 ms. On 24 fully
hydrated v2 portraits, the dust Gaussian filters processed about
80,000 pixels per portrait instead of 576,000. The separate mean
for that filter work fell from 7.82 to 1.42 ms. The changes do not
depend on the 12 subjects of the visual review. A separate run of
`bench/seed_cost.py render` recorded 262.0 ms p95 and 534.6 ms maximum
after the optimization. The target is not guaranteed in every run.

One or two 71,472-node misses added 44.41 and 83.45 MiB of sampled
RSS. With two jobs the loop p95 was 5.91 → 6.98 ms, p99 was 12.35 →
13.59 ms and the longest new delay was 43.57 ms. Four of twelve
rounds had delays over 30 ms. The highest new p95 across six load
conditions was 7.04 ms with two 37,762-node jobs. The largest ratio
to the matched old p95 was 1.18×. All six met both objectives.
On the largest 1.4 input the eight-caller cache group took 825.4 ms.
All 24 warm requests hit. Key construction still took a median of
71.5 ms compared with 72.2 ms for the full warm path.

Eight private commands on top of two renders are a different load.
At 218 nodes the scheduled-to-defer p95 was 11.93 → 9.59 ms and
reply p95 was 881 → 526 ms. At 71,472 the corresponding numbers were
179.07 → 26.69 ms and 2,620 → 3,098 ms. From callback entry the
same new deferral p95 was 0.15 ms. None of the six new loops exceeded
15 ms p95, but each recorded a peak between 117 and 244 ms. These
are local wake delays, independent of Discord transport.

Across 21 ticks the biology median was 231.79 → 227.18 ms. Combined
time rose from 2.05 to 2.27 s. The median of seven run medians was
2.00 → 2.35 s, inside the 2.4 s goal. Four ticks and one run median
exceeded 3 s. The longest tick took 3.57 s. In the slowest painting
interval the two workers covered 3.30 s of wall time, while the
slowest combined mock endpoints on any tick took 0.45 ms. Again
there were 42 changes and 48 unchanged updates without a new PNG
or upload per run. These outliers matter for capacity planning even
though the 3 s threshold was not exceeded systematically.

### Dense crown follow-up and encoding decision

A further **120 alternating pairs** per subject, fixed in advance,
repeated the two conspicuous cases on `2a432f2`. These use the same
body, display inputs and bytes as the previous three series.
Minimum / median / p95 / p99 / maximum are in ms. The two upper
percentiles are the 114th and 119th ordered samples.

| Host | 1.3 | 1.4 before the encoding change |
| --- | ---: | ---: |
| 218 dense | 180.21 / 233.50 / 303.24 / 326.90 / 344.24 | 198.11 / 247.97 / 306.21 / 315.95 / 328.50 |
| 2,092 fruit | 157.81 / 208.07 / 278.84 / 296.47 / 346.98 | 192.06 / 238.96 / 303.80 / 345.88 / 383.49 |

The dense crown exceeded 300 ms on seven old draws and ten new
draws. The median paired difference was +6.78 ms. Neither fruit
series contained a draw over 400 ms. Inspect the variation alongside
the earlier 609.9 ms sample.

On the same 160-blade crown, splitting the final Lanczos reduction
into three single-channel passes increased median time from 17.10 to
at least 25.17 ms over 25 trials. Extracting a separate alpha band
cost 19.15 ms against 17.41 for the two original deposits per mark.
Cropping the last screen saved 0.30 ms median but raised p95. Another
72 trials of three equivalent constructions of the blade mesh saved
at most 1.5 ms in their medians. Keep the simpler public Pillow path.

One change helped **every** grown review file. Re-encode each of
the 716 RGB samples with both the earlier level 2 encoder and level 1
with `zlib.Z_RLE`, alternating the order. The latter uses deflate
matches only at distance one. It works well on the filtered scanlines
in this edition. The median of the paired differences was −22,898.5
bytes and −2.68 ms. All 716 got smaller, totalling 16,311,535 fewer
bytes. On 75 calls encoding took longer. Median / p95 / max encoding
time was 17.37 / 24.92 / 182.26 → 14.37 / 20.44 / 60.74 ms. These
are single comparisons per picture, independent of the drawing time.

Adopt this setting for the new grown painter. The dense witness now
takes 237,812 bytes. Re-encoding its decoded RGB at level 2 recovers
the previous 259,942 bytes and SHA-256. The 72 grown matrix PNGs now
measure 142.5 / 194.6 / 205.2 KiB median / p95 / max. All 716 give
197.5 / 232.2 / 264.3 KiB. Preserve Firstlight, rings, Nord and the
original Jadeweave replay in their existing encodings.

### Inspecting long wakes

A separate instrumented replay at `2a432f2` logged late wakes,
worker spans and CPython collection intervals. With two large paints
and eight private commands the longest delay in **each of six runs**
overlapped a generation-two collection during mark arrangement.
The collector used 83–182 ms of thread CPU time. This does not
attribute every object visited to the painter. The synthetic population
and offline client were already loaded.

The median of the six peak delays was 122.63 ms. Two further controls
alternated six times per condition in isolated processes. After a
collection at the end of fixture construction the median peak was
64.32 ms. Precomputing the one fixture's alt text and lost-wood field
as well brought that figure to 22.38 ms. With only six repeats these
are diagnostic comparisons. The first block ran separately. Text and
instrument scans, fingerprinting and projection can still overlap.
Production retains per-snapshot descriptions and ordinary interpreter
settings. There is no global scheduler or collector adjustment.

## Reproduction

Use an existing project environment and a **trusted** local export of
`c87b8cb`. Run from this revision's repository root. Start in an empty
scratch directory outside the checkout. The commands require no live
credentials or network. A synthetic key and temporary SQLite databases
are confined to the delivery harness.

```sh
source .venv/bin/activate
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE
base=c87b8cb6fa48c45d0a54cf82208c45dd19946e0b
work=$(mktemp -d)
mkdir "$work/base"
git archive "$base" | tar -xf - -C "$work/base"
python "$work/base/scripts/firstlight_review.py" "$work/v1"
python scripts/firstlight_review.py "$work/v2"
python "$work/base/scripts/jadeweave_review.py" "$work/jade" --full "$work/jade-full"
diff -qr assets/reviews/jadeweave "$work/jade"
PYTHONHASHSEED=37577 python scripts/lumenflow_review.py "$work/plates" --base "$work/base" --full "$work/full"
diff -qr assets/reviews/lumenflow "$work/plates"
PYTHONHASHSEED=85206 python scripts/lumenflow_review.py "$work/again" --base "$work/base" --full "$work/full-again"
diff -qr "$work/plates" "$work/again"
diff -qr "$work/full" "$work/full-again"
```

The [replay helper](../scripts/lumenflow_baseline.py) checks a digest of
28 source paths and their contents. An isolated child loads the old
painter, deserializes each supplied body and checks its streamed digest
and both version labels before drawing. The
[lossless archive strip](../assets/reviews/lumenflow/jadeweave-archive.png)
contains the three original 1.3 RGB witnesses, each 480 × 600. Tests
compare those slices with their original digests and pin separate
1.4 outputs. The historical commands must run in the old tree. In the
current tree `jadeweave_review.py` uses the current renderer on that
earlier anatomical study.

The [review generator](../scripts/lumenflow_review.py) writes individual
PNGs only when `--full` is supplied, apart from the retained images.
The [manifest](../assets/reviews/lumenflow/manifest.csv) records 950
exposures. Several rows share the same plant or repeat a control.
There are 716 grown 1.4 drawings, 50 grown 1.3 drawings, 80 seeds from
each edition and 24 alternative studies. The full folder also has 21
diagnostic planes. Each growth recipe lists the step count, moisture,
breadth, rhythm, warmth and depth after `grow`. Display moisture is
separate. Constructed inputs are marked. The manifest includes both
decoded and encoded hashes. The [plate index](../assets/reviews/lumenflow/plates.csv)
covers the 37 retained images. Ten are complete unannotated production
portraits. JPEG contact sheets use quality 92 and no chroma subsampling.
Use the lossless sources for pixel comparison. Replaying under both
hash seeds reproduced all 971 PNGs and all 41 gallery files exactly
on the test host. Byte comparisons assume compatible Python, Pillow,
codec and, for captions, font builds.

Run the cost probes sequentially. JSON goes to stdout and progress to
stderr. Retain the raw samples with the tested revisions.

```sh
python bench/lumenflow_delivery.py ack --base "$work/base" --repeat 6 > "$work/ack.json"
python bench/lumenflow_delivery.py mixed --base "$work/base" --repeat 7 > "$work/mixed.json"
python bench/lumenflow_cost.py series --base "$work/base" > "$work/series.json"
python bench/lumenflow_cost.py series --base "$work/base" --repeat 48 > "$work/series-48.json"
python bench/lumenflow_cost.py series dense fruit --repeat 120 --base "$work/base" > "$work/canopy.json"
python bench/lumenflow_cost.py profile --base "$work/base" --repeat 7 > "$work/profile.json"
python bench/lumenflow_cost.py parallel --base "$work/base" --repeat 12 > "$work/parallel.json"
python bench/lumenflow_cost.py cache --base "$work/base" > "$work/cache.json"
python bench/lumenflow_cost.py study --base "$work/base" > "$work/study.json"
```

See [verification and outstanding decisions](STATUS.md) for additional
harnesses, test commands and human review. The next planned visual
step is **1.5 Aureole**. It needs approval and a verified 1.4 merge.
