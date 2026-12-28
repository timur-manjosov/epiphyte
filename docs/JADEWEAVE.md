# Aureveil 1.3 · Jadeweave

[Review plates](#visual-review) · [Measurements](#cost-on-the-test-host) · [Reproduction](#reproduction) · [Release status](STATUS.md)

**Historical edition.** These contracts, portraits and costs describe
1.3 at `c87b8cb`. Run the commands below from that revision for the original
results. The 1.4 scripts use the current painter on the same anatomical
studies. [Lumenflow](LUMENFLOW.md) retains the scaffold and the organ
decisions, changes the live seed and grown image domains, and
[compares both editions](LUMENFLOW.md#visual-review).
[Aureole](AUREOLE.md#a-common-frame) uses the wet terminal reserve
to place the grown body, the gold contours and the pool together.

One committed plant supplies the entire portrait. On the first real
extension its seed gives way to folded leaves, ribbed stems and the scars
that belong to that particular body. The camera, apparent depth and surface
relief last for one rendering. Nothing in that scene can grow a new node.

![Six synthetic lives from first extension through a host with a guest](../assets/reviews/jadeweave/selection.jpg)

## The drawing boundary

[Public dispatch](../render.py) and [Clearwater](../flow.py) share
`render.projection`. Annual records are passed in only when the caller
has selected the cross-section. The caller still owns that calendar rule.

| Priority | Domain | Input and painter |
| --- | --- | --- |
| 1 | `rings/1` | Non-empty ring tuple. Seed and ordered full records go to the original 480 × 480 `render_rings`. |
| 2 | `firstlight/1` | `structure.is_germ`, exactly one live tip at the root. `firstlight.portrait` sees only the seed and effective moisture, even after a long wait. |
| 3 | `jadeweave/1` | Every remaining valid body, including a bare live stem or a single dead cell. `jadeweave.portrait` produces a rewound RGB PNG at 480 × 600. |

The historical `nord/85070cc` capture contract stays separate. Baseline
and final archive portraits still go through `render_legacy` in still air.
The `nord/1` identifier used in **delivery receipts** in 1.2 was a different
contract. No route recovers from a Jadeweave error by drawing Nord. A failed
job leaves the cache and the existing retry policy applies. No schema,
serialized field, trigger, migration, key, asset installation or new
dependency is required. Keep the [cumulative upgrade](../DEPLOY.md#firstlight-upgrade)
for older installations.

Use a validated [Structure](../structure.py), its seed-derived genome and
finite scalar readings in the unit interval. The legacy public signature
still accepts the explicit genome. The bot derives it from that exact
seed. A custom off-contract genome is never a cached input. The code
assumes the existing validation boundary, including the sorted, exact
`active_tips` index. Neither the ordinal age of a seed nor a moisture
threshold decides whether a plant has grown.

## Direction

The two original references were inspected directly. The profile suggested
paired, tapering planes with dark petrol seams, pale veins, a small ivory
flower and open space below the plant. The wide view showed how much space
can surround a single floating organism. Their symmetry, luminous roots,
gold arcs, distant plants and reflected horizon belong to those compositions.
No part of either reference is shipped, sampled at runtime or used as a texture.

The [Firstlight seed](../assets/reviews/firstlight/seed.png) carries the
family resemblance in miniature. Here it comes from the curled tips, two
faces of each fold, cyan shadows and a warm narrow edge. The background
mixes deep blue (`#05101E` to `#132F40`) with broad, fixed petrol gradients
and a low-contrast seeded grain. Leaf shadows start near `#051D2F`. Mint
faces approach `#C7F4D3` with ivory or pale gold rims (`#FFEAA2`).
Only the flower dye follows the full historical blossom ramp. There is a
deliberate change of setting at extension. Biological light transport,
luminous suspended roots and mineral scars belong to Lumenflow. The
surrounding rings, water and moving atmosphere belong to Aureole. The
closed seed retains its original glow and setting.

## Anatomy and camera

[Anatomy](../jadeweave/anatomy.py) reads ordered nodes with earlier
parents. A reverse pass starts each terminal at one, adds every child's
terminal count to its parent, and retains the earliest same-order child
in the same live or dead material as the continuation. A dead end and
a woody end still count. Counting only live tips would let a historical fork
lose its supporting width as soon as its last tip died. Terminal support
describes visible structure, without modelling fluid transport.

The host and the optional guest occupy separate arrays. Subtract the
root of each in its own coordinates and translate the guest to the host
node. The usual local origin is zero. This also anchors a translated
legacy root without changing any stored coordinate or relative vector.
Calculate differences at one eighth scale to accommodate opposite finite
binary64 limits and the sum of two spans. Two integer coordinates are
subtracted exactly before the division. Subnormal separations or a very
small detail beside a huge offset can still coalesce at display precision.

### Framing and posture

All lengths below are final pixels. A preliminary uniform magnification
fits the union of both skeletons and limits a single host internode to
148 px. With `u` the host internode in scaled coordinates and `W,H` the
combined extents, the magnification is

```text
s = 1 / hypot(u / 148, max(W / 420, H / 448))
p = s · internode_length / 8
L = (78 + 1.09 p) · leaf_size / (1 + 0.40 max(0, leaf_size − 0.8))
```

Each body gets its own nominal pitch `p` and wet blade length `L`. Reserve
`1.10 L` laterally and above **all** terminals, and 65% of that below.
One more common factor, at most one, fits these envelopes into 420 × 448.
It scales both `p` and `L` as well. This keeps empty room when a terminal
dies and prevents a jump in zoom when a discrete leaf appears. The optical
centre is (240, 276). A bare or very dry axis can settle towards that
centre. The margins allow for ordinary bending and the basal skirt.

For moisture `m`, normalized positive height `h` above the host origin
and total upward reach `Hup`, add `min(58, 0.21 Hup) (1 − m) h^1.25`
downwards. The maximum local slope change is 0.2625. A gust adds
`±4 h²` horizontally, with the original parity convention. Below the
origin both effects vanish. Degenerate heights use zero. One map moves
both organisms, so the guest origin coincides with the warped host in
calm air, drought and wind. Stored XY positions remain untouched.

### Limbs and forks

Runs partition the original parent edges. Protect roots, forks, ends,
both sides of a change between dead and living tissue, and the host node.
An unresolved centre may be omitted only within 0.45 px of the last retained
centre on its own run. The first edge and the last point survive. The
tolerance describes **centre samples**. The final outline can deviate further. A second reverse pass in screen space measures the longest
descending path to any terminal. It keeps short continuations beside long
laterals from pinching a fork.

For a total of `T0` ends and local support `T`, let `c = p / 148`.
The untapered half-width uses

```text
low  = 1 + 1.8 c
high = 11 + 9 c
r    = low + (high − low) (T / T0)^0.45
```

The guest uses 0.38 times that width in addition to its own biological
scale. The 0.45 exponent gives small branches slightly more space than
a square-root rule. A linear fraction would give one of 192 ends only
0.5% of the width range, against about 9.4% here. For distance `d` to
the distal support, the final half-width is at least 0.45 px and otherwise
`r [0.11 + 0.89 (1 − exp(−d / (4.6 r + 5)))^0.72]`. It applies across
a material split, including when a whole short fork dies together.

Cubic spans interpolate retained anchors. Directions use sums of adjacent
unit chords divided by at least one, losing their handle on reversal.
Handles reach at most 30% of the chord or 21 px. A signed opposite lateral
offset on the two controls adds a slight S above 42 px, capped at 17 px
and set by inherited angle jitter. Projecting the controls onto the chord
keeps them ordered between its endpoints. This bounds longitudinal
overshoot. There is no global spline or guarantee of tangent continuity
at a sharp corner. Intervals below 1.5 px use the endpoint directly.
Coincident centres get a finite default normal. A tapered estimate over
at most seven neighbours each way steadies the normal of wide tissue.

[Wood](../jadeweave/wood.py) offsets both banks along that normal and
moves internal folds by a factor proportional to `1 − u²`. A central
lane supports the cross-section where a tight turn can fold a polygon
back onto itself. Narrow ribs use a simpler profile. Thin, long twigs get
an additional local 2× scalar mask before colouring. Living laterals
narrow and blend into the parent over a short sleeve. A material transition
never fades the dead run into its living parent. Birth steps influence
surface tone, without assigning a date of death to a scar. A short
asymmetric cap closes the base. Even a lone dead node has a visible body.

## Leaf morphology

The inherited cluster rule at each **active** tip is
`round(leaf_density · 7 · m^1.2)`, including Python's ties to even.
At the highest density, `round(10.5)` gives ten. [Leaves](../jadeweave/leaves.py)
open a prefix of ten alternating slots. If a tip remains a tip, crossing
a count boundary preserves the local variation of the surviving slots.
All surfaces start at that tip, including those on the guest. The
existing model does not track persistent individual leaves. When growth
moves a tip to a new node, the new node gets its own fan.

Let `t` run from attachment to apex and `u` from −1 to 1 across a leaf.
In the local frame before rotation and translation, write `S = sin(πt)`.
The two faces share a rib. The signs in the formula are fixed per slot.

```text
C = S [bow + hook (t − 0.5) + 0.046 face sin(2πt + grain)]
B = breadth · S^(fullness + 0.11t) · (0.71 + 0.53t + 0.03S)
F = twist sin(2π(t − 0.17)) + 0.11 face
x = length · [C + B (u + F (1 − |u|))]
y = length · t
```

Pin both ends to zero lateral offset. The positive half-width inside
the interval and `|F| ≤ 0.534` keep both transverse slopes positive.
Strictly monotone longitudinal position separates successive sections.
This statement concerns the continuous local sheet. A thin section can
still cover less than a raster sample. The length is the camera's `L`
times the slot reach, two fixed local factors in [0.86, 1] and [0.87, 1],
and `0.55 + 0.45 m`. Tip inclination affects the whole fan. The final
blade angle is limited to ±1.96 radians relative to up.

| Inherited input | How the portrait uses it |
| --- | --- |
| Branch angle | Opens the fan around the tip's inherited attitude. |
| Angle jitter | Adjusts hook and the bend of long internodes. |
| Branch probability | Contributes to the transverse twist of each blade. |
| Internode length | Sets camera pitch and the soft limit on early enlargement. |
| Gravitropism | Sets fullness from 0.68 to 0.936 before longitudinal modulation. |
| Vigor | Acts through the recorded body that already grew. No second growth multiplier. |
| Leaf size | Scales nominal reach and breadth. The largest alleles compress gently to leave open space. |
| Leaf density | Controls the actual number of slots. |
| Bloom hue | Selects the original blossom ramp and a small inherited warmth in the host leaf. |

Local streams use `jadeweave:1:{role}:{seed}:{domain}:{node}` for blade
slot, fan pose, branch depth, grain and reproductive pose. Sign, order
and bounds keep the family resemblance. A mutation changes the local
stream as well as one allele. The [nine pairs](#visual-review) separate
early surfaces from actual later growth. They illustrate inheritance,
without claiming that growth randomness stayed fixed across seeds.

### Light on a surface

[Foliage](../jadeweave/foliage.py) builds a small scalar relief in
normalized coordinates, two 64 × 112 panels. Crosswise knots, longitudinal
tone, two smooth glints and fine striations supply incident light. A
cosine grid concentrates rows at the cusps. With `n` the working-pixel
length, start with `8 + round(sqrt(n))` strips and discard identical
row indices. An inverse bilinear patch on each side maps a row back to
the relief. A half-sample denominator floor handles coincident ends.
The rib, alternating secondary veins and short offshoots are drawn in
the same material coordinates. Reveal one more secondary vein per 29
working pixels up to eight, with offshoots from 168. Tiny panels retain
the seam and a restrained rim. Local inclusions remain on the surface.

After rotation into a tight rectangle, a packed RGBA lookup colours
the relief. Six depth grades range in gain from 0.64 to 1.00. Wet and
dry palettes mix with fraction `0.23 + 0.77 m`, reserving high values
for veins and highlights. Opacity ranges from about 189 to 234 out of
255 across the body and fades to zero at the mask boundary. Pillow
composites into opaque display RGB back to front. This is a stylized
approximation to translucency using channel interpolation. It does not
solve scattering or transport light through the organism. The final
2× working image is reduced once with Lanczos. PNG compression level
2 trades bytes for encoding time and preserves RGB exactly.

## Depth and life history

[The scene](../jadeweave/portrait.py) is an ordered list of draw calls.
The root starts at depth zero. A continuation inherits its depth, even
across a material break. An order-changing lateral takes 0.48 times
its parent's value plus a stable offset in [−0.52, 0.52]. A guest starts
0.26 above its supporting run. Each blade has a slot offset and a small
local variation. Its drawing depth adds 0.18 so the attachment sits
over its own wood. Reproductive organs sit 0.46 above the support.
Sort by `(round(4096 z), guest, node_id, slot)`. Near ties therefore
have a fixed role and creation order. The result gives coherent overlaps
without an expensive per-pixel depth buffer. One long limb cannot weave
back and forth through several others within its run.

| Case | Visible consequence |
| --- | --- |
| First growth | A single thickened, tapered axis and exactly the available leaves. No minimum crown. A first fork can produce three nodes in one step. |
| Drought | Droop, reduced size, fewer leaves, dry stem colour. Existing irreversible losses are independent of current moisture. |
| Death and recovery | Fixed warm ash on dead edges. Living tissue can remain without active tips. Rewetting that state adds no shoots. No green fan is placed on a dead node. |
| Bloom | `is_blooming` and the original first draw of `Random("bloom:{node}")` below the stored intensity select host tips. [Five petals](../jadeweave/organs.py) use the existing moisture-tinted dye. Size retains the multiplier `0.6 + 0.4 intensity`. |
| Seed heads | `has_seeded` and the original `Random("seed:{node}")` draw at most 0.55 select host tips. Three pale nutlets can coexist with a flower or remain after it closes. |
| Epiphyte | Its own plant and seed, `epiphyte_genome(host.seed)`, cool blue material and its own tips. It has no host blossom or seed-head lottery. A dead host does not override the recorded guest state. |
| Complete host death | Only pale dead host tissue remains. The ordinary succession transaction still archives the previous life and starts a distinct Firstlight seed. |
| Shared voice activity | Existing `root_spread` is zero through 0.5, then `(2v − 1)²`. At nonzero spread, six short seeded shadow contours reach at most 46 nominal pixels beneath the grown host and the lower section widens. No new measured quantity. |
| Wind | A transient bend of the whole projection. No change to a stored point, a local lottery, a seed or a ring. |

The [alt text](../presentation.py) uses the same discrete leaf, blossom
and seed-head choices. It describes actual dead wood, a bare living
plant and the guest, while omitting voice, wind and private readings.
The public message and the deferred ephemeral `/plant` reply use the same
current painter. Neither the momentary snapshot nor its second face
advances the clock or changes water. The three commands and intents,
message layout and literary pools are unchanged.

## Receipts and resource bounds

`flow.VERSION` still identifies Clearwater, Pillow and the physical
dimensions. Only the grown image key adds `jadeweave/1` and
`GROWN_RUNTIME` (implementation, full Python version tuple, Pillow's zlib
codec). It retains the streamed complete body digest, exact effective
moisture, effective root spread and wind bit. The body includes lineage,
age, statistics, every node field, host index and the nested occupant.
The validated tip index is derivable. Legacy integer-valued coordinates
keep their exact representation. Equivalent inputs can be conservative
misses. In particular, even if a small change rounds away during painting,
the input key still changes. No approximate moisture buckets are used.

A stored Nord receipt cannot prove a grown Jadeweave upload. The first
required delivery computes the new portrait. Later identical descriptions
and inputs can keep the attachment after restart, even with no cached PNG.
A changed panel alone needs an embed edit. A changed description uses
the existing attachment replacement path. See [Clearwater delivery](CLEARWATER.md#fingerprints-and-cache)
for the byte digest, reconciliation and cancellation policy.

All painting still runs in the existing worker threads. Three public
deliveries share a 64-guild FIFO. Up to eight distinct jobs can be pending,
two painting at once. Identical concurrent requests share one task.
Completed bytes use the existing 32-entry, 8 MiB LRU with a 1 MiB entry
limit and 900-second TTL. No new service, permanent body cache, clock
reader or render queue participates. The two fixed material fields
keep one private room and one pair of relief panels per interpreter.
They contain no per-guild data. Painting copies the room and reads the
panels. Simultaneous first calls may construct the same constants twice.

### Work per portrait

Let `N` include host and guest, `M` count retained run samples, `K` count
draw calls, `S` count interpolated cross sections, and `P` be the working
frame area. The reverse counts, projection, longest paths, branch
partition and streamed identity are linear in `N`. Every edge is owned
once, even if its centre is subsampled. The working arrays cost `O(N)`.
The number of marks is linear in runs plus real tips with at most ten
blades per tip and one reproductive mark. The stable sort costs
`O(K log K)`. Cubic subdivision costs `O(S)` with a fixed maximum
number of samples per retained interval at this resolution. The normal
stencil and the number of relief contours have constant bounds.

Raster time also depends on the sum of local patch areas, scan conversion
and overlap. Pillow processes one local mask or leaf tile at a time,
then the final reduction and PNG. No frame-sized image per node is retained.
Peak storage is `O(N + M + K + P + largest run and patch)` plus the
output bytes and bounded caches. Constant projected resolution limits
detail per edge, not the cost of arbitrarily many overlapping limbs.
A constructed graph with huge numbers of independent full-frame reversals
could be far slower than these measured lives.

The synchronous painter supplies a zero-duration worker handoff at
1,024-node checkpoints in the long Python passes. Pure geometry also
runs without that callback. The handoff releases the GIL without changing
the interpreter's global switch interval, the sampled inputs or drawing
order. It does not impose a scheduling or fairness guarantee.

## Visual review

The plates are generated by [jadeweave_review.py](../scripts/jadeweave_review.py)
and the [offline study](../scripts/jadeweave_study.py). Each row or pair
uses the stated plant and inputs. All production frames are text-free.

| Evidence | What to inspect |
| --- | --- |
| [Water 1–4](../assets/reviews/jadeweave/water-1.jpg) · [5–8](../assets/reviews/jadeweave/water-2.jpg) · [9–12](../assets/reviews/jadeweave/water-3.jpg) | Twelve genomes, six water inputs each. Only moisture changes within a row. At 0.08 an individual can already have a single leaf per tip. The columns sample the existing rule. |
| [Pairs 1–6](../assets/reviews/jadeweave/comparison-1.jpg) · [7–12](../assets/reviews/jadeweave/comparison-2.jpg) | Historical Nord on the left. The first axis no longer fills the frame. Follow the lone tip in 6 and the long off-centre reach in 9. |
| [Growth 1–2](../assets/reviews/jadeweave/growth-1.jpg) · [3–4](../assets/reviews/jadeweave/growth-2.jpg) | Four simulated lives with eight checkpoints each. Seed 1 extends at step 2. Life 3 goes straight from one to three nodes at step 3. |
| [Anatomical continuity](../assets/reviews/jadeweave/anatomy.jpg) | Read the same warped graph across a row. Compare every surviving tip against its fan. Only the diagnostic view has guide marks. |
| [Leaf traits and branching](../assets/reviews/jadeweave/family-1.jpg) · [attitude](../assets/reviews/jadeweave/family-2.jpg) · [scale and hue](../assets/reviews/jadeweave/family-3.jpg) | Nine actual successor pairs. First extension on the left, matched growth durations on the right. One changed allele per row. Different growth histories can dominate a small inherited change. |
| [Life states](../assets/reviews/jadeweave/states.jpg) · [posture](../assets/reviews/jadeweave/posture.jpg) | The rewet stem without tips stays bare. Two vs fourteen selected flowers on matching wood. Nine persistent heads in drought. Compare the base at zero and full spread. |
| [11,926](../assets/reviews/jadeweave/large-11926.png) · [37,762](../assets/reviews/jadeweave/large-37762.png) · [71,472](../assets/reviews/jadeweave/large-71472.png) · [3× details](../assets/reviews/jadeweave/details.jpg) | Full production PNGs, then crops of the crown and attachment. The guest has 266, 3,563 and 8,260 nodes respectively. |
| [Two materials](../assets/reviews/jadeweave/materials.jpg) · [sampling](../assets/reviews/jadeweave/sampling.png) | Six matched material pairs and nearest-neighbour details of native versus supersampled edges. |
| [Local thumbnails](../assets/reviews/jadeweave/small.png) | Actual reductions at widths 240, 120, 96 and 48 px. View at 100%. Discord client rendering can differ. |

Original PNGs for [first growth](../assets/reviews/jadeweave/hero-first.png),
[open canopy](../assets/reviews/jadeweave/hero-canopy.png),
[asymmetry](../assets/reviews/jadeweave/hero-asymmetry.png),
[scars](../assets/reviews/jadeweave/hero-scars.png),
[blossom](../assets/reviews/jadeweave/hero-blossom.png)
and [a host](../assets/reviews/jadeweave/hero-guest.png) have no labels,
resizing or JPEG pass.

### Selection and limits

A used 1.38 times the usual breadth, no oscillating twist, two translucent
flat washes and sparse veins. It reads clearly on a lone stem. On an open
canopy adjacent panels create a network of intersecting outlines that
competes with the silhouette. B uses the two inverse-mapped faces and a
stronger near/far tonal difference. It preserves a readable folded edge
and lets the older guest keep a separate colour. In dense fans the outer
leaves still hide some attachments. B is the public treatment. The offline
comparison fixes the wood, depth order, posture and tip selection so the
difference can be attributed to the leaf material and shape.

At 240 px the scar colour remains visible. At 96 px silhouette and
blossom groups carry the picture. At 48 px the smallest veins and most
individual scars disappear. Extremely old bodies can have long parallel
axes and many nearly coincident forks at the base. The 71,472-node
example exposes both limits. A sparse dry two-node body can show only
a single ribbed shaft. No extra branches or ornamental leaves fill that
space. Final artistic acceptance, including the change of setting on
extension, remains with the maintainer.

## Cost on the test host

The following are new, offline observations. The [Clearwater record](STATUS.md#clearwater-measurements)
preserves historical values, including Nord means of 169.25, 512.52 and
938.14 ms at 11,926, 37,762 and 71,472 nodes. Those small samples have
different warm-up and averaging rules. The comparison below runs both
painters on the **same loaded body** on one Linux x86-64 host, AMD EPYC
9V74, four CPU equivalents, 16 GiB memory limit, CPython 3.11.18,
Pillow 12.3.0 and Pillow zlib 1.3.1. No other heavy test ran alongside
a timed experiment. Scheduling and frequency on this shared host vary.

### Complete calls

The [cost driver](../bench/jadeweave_cost.py) warms each route once, then
alternates which goes first. Each cell reports **median / nearest-rank
p95 in ms** from 24 fresh renderings, with the maximum in its own column
for Jadeweave. These include the camera, geometry, surfaces, resampling,
PNG and reading the output bytes. Both constant material tables are cold
every trial. Body construction, genome derivation, image identity, disk,
delivery and the separate instrumentation are outside the timer. The
ratio divides the Jadeweave median by Nord's. Sizes are bytes per PNG.
Counts are for the host, with guest nodes listed separately. Every call
must reproduce its route's exact PNG bytes.

| Host · nodes | Water | Tips | Guest | Nord ms | Jadeweave ms | Jade max | Ratio | Nord B | Jade B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First · 2 | 1.00 | 1 | 0 | 25.7 / 56.6 | 84.4 / 91.8 | 106.4 | 3.28× | 4,281 | 169,385 |
| Early · 5 | 1.00 | 1 | 0 | 26.7 / 34.7 | 79.3 / 106.9 | 129.3 | 2.97× | 5,232 | 156,692 |
| Young · 52 | 0.95 | 8 | 0 | 28.5 / 45.0 | 131.8 / 167.7 | 214.5 | 4.63× | 21,272 | 197,778 |
| 236 | 0.70 | 15 | 0 | 32.9 / 46.1 | 126.7 / 175.8 | 227.3 | 3.85× | 50,937 | 210,685 |
| 1,449 | 0.70 | 14 | 0 | 48.2 / 66.0 | 178.7 / 257.2 | 341.9 | 3.70× | 47,454 | 184,840 |
| 4,112 | 0.70 | 13 | 0 | 72.1 / 88.4 | 214.0 / 257.1 | 271.5 | 2.97× | 41,146 | 175,411 |
| 11,926 | 0.70 | 13 | 266 | 174.2 / 249.9 | 273.7 / 349.5 | 371.1 | 1.57× | 50,690 | 187,092 |
| 37,762 | 0.70 | 11 | 3,563 | 560.8 / 623.9 | 403.9 / 456.1 | 546.9 | 0.72× | 43,006 | 181,836 |
| 71,472 | 0.70 | 11 | 8,260 | 1,103.2 / 1,284.6 | 565.9 / 729.1 | 787.9 | 0.51× | 32,741 | 169,225 |
| Dense · 218 | 1.00 | 16 | 0 | 32.0 / 38.1 | 196.8 / 254.3 | 266.1 | 6.15× | 59,622 | 253,352 |
| Scar · 524 | 0.81 | 1 | 0 | 31.6 / 42.6 | 103.8 / 119.5 | 132.3 | 3.28× | 44,476 | 159,499 |
| Drought · 265 | 0.00 | 0 | 0 | 31.9 / 41.7 | 80.8 / 129.1 | 133.6 | 2.53× | 35,354 | 155,627 |
| Bloom · 1,449 | 0.86 | 14 | 0 | 42.7 / 62.4 | 194.7 / 229.4 | 292.9 | 4.56× | 49,889 | 190,830 |
| Fruit · 2,092 | 0.72 | 13 | 0 | 49.4 / 56.3 | 165.6 / 212.4 | 245.1 | 3.35× | 43,744 | 184,360 |
| Dry · 1,449 | 0.00 | 14 | 0 | 40.8 / 50.3 | 121.6 / 131.7 | 170.5 | 2.98× | 38,948 | 152,943 |
| Middle · 1,449 | 0.40 | 14 | 0 | 45.5 / 67.6 | 167.6 / 212.1 | 214.3 | 3.68× | 44,031 | 172,277 |
| Wet · 1,449 | 1.00 | 14 | 0 | 49.0 / 70.3 | 215.4 / 265.4 | 268.7 | 4.39× | 50,438 | 195,864 |

The standard series grows the same founder with fixed drivers. Dense is
a real 16-tip individual with 160 selected leaves. Scar has 165 dead nodes
and a surviving tip. Drought has 199 dead nodes and no tips. Bloom has
14 selected flowers. Fruit has nine flowers and nine heads. Dry, Middle
and Wet reuse one structure. The first timing budget covers 2–250 nodes.
In ascending size order the p95 goals are 300, 400, 600, 900, 1,500 and
2,500 ms. The corresponding review ceilings are 500, 700, 1,000, 1,500,
2,500 and 4,000 ms.

Every targeted class in this series met its goal and all observed
maxima stayed below the corresponding review ceilings. The dense
young crown costs 6.15 times the Nord median. The two oldest bodies
took 72% and 51% of the respective Nord medians. Adaptive paths save
work on their many subpixel edges. Dense, overlapping tissue with
many living tips can cost more than an older, sparser tree.

The [72-image moisture matrix](../assets/reviews/jadeweave/manifest.csv)
has a median of 174,006.5 bytes, p95 of 212,322 bytes (207.3 KiB)
and maximum of 221,575 bytes. The 193 current grown frames including
repeated witnesses have a maximum of 239,660 bytes. The largest timed
PNG is 253,352 bytes. All fit under the 750 KiB matrix target and
1 MiB single-entry limit. These measurements do not impose a new cap.

### Where time goes

Each stage cell is **Nord / Jadeweave**, median ms in five *additional*
instrumented calls. A dash means there is no separate span on that route.
Nested timed calls are subtracted. Projection includes setup. Runs extract
the simplified paths. Assembly includes the stable sort and creation of
marks. Crown covers the leaf raster, with geometry included on Nord.
Scene includes reproductive marks. Resize includes room construction's
resizes, local reductions and the output pass. Probe overhead, untimed
glue and independent medians prevent adding these values to recover
the complete call. Values near zero have little precision.

| Stage | 2 | 218 | 1,449 | 11,926 | 37,762 | 71,472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Graph | 0.01 / 0.01 | 0.11 / 0.24 | 0.84 / 1.46 | 17.66 / 14.65 | 114.66 / 44.26 | 247.16 / 112.54 |
| Projection | 0.03 / 0.03 | 0.40 / 0.29 | 2.65 / 1.73 | 28.97 / 18.02 | 91.00 / 62.13 | 219.77 / 129.05 |
| Runs | – / 0.01 | – / 0.27 | – / 1.44 | – / 13.39 | – / 49.59 | – / 104.27 |
| Assembly + sort | – / 0.04 | – / 0.35 | – / 0.35 | – / 0.89 | – / 1.07 | – / 1.20 |
| Limb geometry | 0.02 / 0.17 | 0.66 / 6.23 | 5.83 / 21.85 | 83.71 / 52.74 | 281.18 / 58.96 | 520.45 / 60.93 |
| Leaf geometry | – / 0.12 | – / 2.89 | – / 0.94 | – / 3.17 | – / 1.14 | – / 1.32 |
| Wood | 0.08 / 2.14 | 1.31 / 38.89 | 4.32 / 51.30 | 27.89 / 70.15 | 77.60 / 69.51 | 143.63 / 65.14 |
| Crown | 0.04 / 18.76 | 0.67 / 125.40 | 0.61 / 34.09 | 3.13 / 34.59 | 12.16 / 32.59 | 18.78 / 34.67 |
| Room | – / 5.25 | – / 4.24 | – / 5.91 | – / 6.02 | – / 5.74 | – / 4.23 |
| Scene | – / 1.26 | – / 2.27 | – / 4.89 | – / 6.46 | – / 5.81 | – / 5.72 |
| Resize | 14.97 / 32.59 | 22.23 / 34.02 | 17.94 / 43.52 | 17.57 / 43.51 | 17.66 / 39.80 | 17.91 / 40.82 |
| PNG | 4.39 / 13.69 | 14.45 / 19.22 | 11.84 / 14.33 | 9.66 / 15.11 | 8.73 / 14.76 | 8.49 / 14.55 |

A separate replay takes the same marks in insertion order, copies the
list outside the timer, then sorts by the actual depth key. A stable sort
with equal keys recovers insertion order. The result must equal normal
assembly. The following cost is already part of assembly above.

| Ordering | 2 | 218 | 1,449 | 11,926 | 37,762 | 71,472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Marks | 7 | 189 | 140 | 263 | 305 | 318 |
| Median ms | 0.001 | 0.035 | 0.025 | 0.050 | 0.066 | 0.063 |
| p95 ms | 0.002 | 0.058 | 0.030 | 0.081 | 0.174 | 0.288 |

On young crowns, mapping the two faces, turning them and blending covers
much of the budget. An early per-row mesh took roughly 450 ms on a
111-node stress case with 150 blades. The concentrated strips reduced
about 38,400 transform calls to about 5,900 in that profile. During
tuning a separate 60-call trial on Dense reached 330.6 ms at p95. Factoring
the fixed Gaussian highlights and excluding transparent borders before
RGBA conversion kept the complete bytes on all 17 witnesses. A repeat
on Dense gave 252.7 ms at p95, 217.1 ms median, 292.9 ms maximum.
These two runs were sequential and include host variation. In an
interleaved 24-trial comparison the median moved from 247.6 to 238.0 ms.
The main series above is the final balanced comparison with Nord.

### Art and sampling trade-off

Isolated fresh interpreters, 20 cold calls per cell. The first three
columns give median / p95 ms. The last three give sampled additional
MiB over the loaded process. A is the flat study. B is the folded
material at native or double resolution. All finish at 480 × 600.

| Nodes | Flat 2× | Folded 1× | Folded 2× | RSS A | RSS B 1× | RSS B 2× |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 65.4 / 72.8 | 42.3 / 54.1 | 86.3 / 98.8 | 15.86 | 5.78 | 15.13 |
| 218 | 219.9 / 261.3 | 124.3 / 145.1 | 206.0 / 246.9 | 15.30 | 6.76 | 15.85 |
| 1,449 | 182.8 / 233.7 | 116.9 / 158.7 | 194.8 / 222.8 | 15.86 | 6.86 | 16.05 |
| 11,926 | 276.2 / 328.6 | 194.4 / 230.0 | 258.5 / 288.4 | 18.55 | 9.53 | 18.48 |

The [sampling study](../assets/reviews/jadeweave/sampling.png) shows
the trade on real pixels. The native pass makes narrower veins disappear
or break into dots and gives the pale heads and branching stalks a
staircase edge. Doubled sampling keeps the tilted ribs continuous and
the side of each petal readable. It also reveals more veins because
their number depends on local resolution. This compares two complete
sampling policies. On Dense the extra cost was 81.7 ms at the median
and about 9 MiB. The compromise is local fine relief for thin wood
and one common 2× frame. There is no lower-quality delivery mode.

### Worker pressure and memory

One process per combination, seven rounds, a fresh Clearwater cache per
round. The same loaded body feeds the two simultaneous jobs in different
winds, with distinct precomputed keys and a barrier at painter entry.
The two constant material tables may persist between rounds. Batch time
is **median / maximum** ms for the complete batch. The delay columns
in ms pool the overshoot of scheduled 1 ms asyncio sleeps. Adjacent
ticks are correlated. A percentile describes the observed intervals between wakes.
Seven batches cannot bound production latency.

| Nodes | Jobs | Path | Batch ms | Ticks | p95 | p99 | Max | Loaded | Extra | HWM Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 37,762 | 1 | N | 490.5 / 571.4 | 599 | 7.24 | 45.43 | 57.91 | 37.64 | 31.11 | 30.77 |
| 37,762 | 1 | J | 488.3 / 634.7 | 1,807 | 4.00 | 7.12 | 29.11 | 37.64 | 24.09 | 23.71 |
| 37,762 | 2 | N | 1,158.9 / 1,459.2 | 815 | 26.43 | 71.98 | 130.59 | 37.64 | 60.02 | 59.55 |
| 37,762 | 2 | J | 838.9 / 1,017.1 | 2,480 | 5.06 | 9.13 | 21.76 | 37.64 | 42.42 | 41.85 |
| 71,472 | 1 | N | 1,098.6 / 1,197.3 | 1,036 | 9.53 | 79.09 | 99.69 | 49.03 | 54.47 | 53.90 |
| 71,472 | 1 | J | 642.2 / 777.8 | 2,276 | 4.25 | 7.60 | 31.18 | 49.03 | 32.02 | 31.43 |
| 71,472 | 2 | N | 2,300.6 / 2,703.2 | 1,291 | 32.27 | 118.09 | 160.89 | 49.03 | 105.28 | 104.68 |
| 71,472 | 2 | J | 1,359.7 / 1,871.9 | 3,339 | 6.19 | 12.40 | 43.79 | 49.03 | 58.33 | 57.77 |

N denotes Nord, J denotes Jadeweave. Loaded is resident memory after
construction and collection. Extra is the maximum increase observed
by a parent reading Linux `/proc/<pid>/statm` at roughly 2 ms intervals.
HWM Δ is the increase in the process high-water mark (`ru_maxrss`).
All three are MiB. The two readings have different precision. Peak
history can include an earlier allocation. Sampling can miss a short
spike. Additional RSS includes arrays, retained runs, local masks,
frame buffers, code, interpreter and allocator effects, threads and
cached output. It does not isolate a particular mask or include a
second copy of the input body. An RGB working frame has 3.30 MiB
of colour samples before internal padding. The maximum completed PNG
cache elsewhere in the service is 8 MiB.

All Jadeweave rounds were below the 15 ms p95 goal. The worst round
p95 was 7.23 ms. Extra RSS remained below 64 MiB with one job and
160 MiB with two. The 43.79 ms maximum wake-up delay remains visible.
In the first two-worker test on the largest input the pooled p95 was
13.97 ms and two rounds exceeded 15 ms. The graph checkpoints reduced
contention in the long loops while keeping the images byte-identical.

The original alternating loop harness separately measured a median of
seven run p95 values of 10.43 ms for Nord and 4.22 ms for Jadeweave at
37,762 nodes. That probe includes three renders per run and saw an
isolated Jadeweave delay of 63.64 ms. Neither harness establishes an
upper bound on event-loop latency.

As an additional integration check, seven fresh clients per case called
`EpiphyteClient._render_bytes` on the same 71,472-node host. This includes
computing each key, without a barrier or Discord connection. One and two
Jadeweave jobs had pooled wake p95 of 5.32 and 5.62 ms. The p99 values
were 8.46 and 12.85 ms, the maxima 88.09 and 49.10 ms. Clearwater's
corresponding p95 values were 10.75 and 41.26 ms. PNG digests matched
the controlled worker run on both revisions. The supplementary probe
and raw results accompany the maintainer handoff.

### Identity and reuse

Direct keys are medians / p95 in ms from the paired series. The Nord
preimage is the Clearwater grown tuple. The Jadeweave column uses the
actual current fingerprint. Cold batch is one timed group of eight
identical requests with one off-thread key. Warm requests separately
recompute and offload the full key and look up the image, 24 samples.
Lookup excludes that key. Every size produced **one paint, seven
in-flight joins, then 24 hits**, with one retained PNG. Reading every
node remains important even when painting can be skipped.

| Nodes | Nord key | Jade key | Cold batch | Warm incl. key | Lookup only | Retained B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0.12 / 0.25 | 0.13 / 0.15 | 104.0 | 0.06 / 0.16 | 0.001 / 0.006 | 169,385 |
| 236 | 0.31 / 0.54 | 0.38 / 0.58 | 93.0 | 0.19 / 0.29 | 0.001 / 0.003 | 210,685 |
| 1,449 | 1.39 / 1.81 | 1.31 / 2.15 | 153.3 | 0.86 / 0.94 | 0.002 / 0.005 | 184,840 |
| 11,926 | 10.78 / 14.61 | 10.20 / 12.81 | 250.4 | 8.79 / 11.22 | 0.007 / 0.011 | 187,092 |
| 37,762 | 35.76 / 63.19 | 35.44 / 46.46 | 421.7 | 34.72 / 41.22 | 0.009 / 0.013 | 181,836 |
| 71,472 | 76.33 / 95.24 | 74.04 / 89.29 | 644.0 | 65.54 / 95.69 | 0.009 / 0.010 | 169,225 |

### Offline delivery

The [mixed workload](../bench/jadeweave_delivery.py) uses four closed
seeds and twelve grown bodies from 2 through 11,926 nodes. Run the same
driver on the Clearwater base and this branch in three alternating
pairs of fresh processes. All input and final body digests matched.
Initial is the median first publication of 16 attachments in ms.
Unchanged is the median time per frozen 16-guild refresh after clearing
the PNG cache. Each process avoided 48 renderings and uploads, 36 for
grown portraits. There were no hits, misses or edits in this phase.

Biology measures the staged observed-hour pass with ordinary requests
collected. Through delivery starts at the same time and ends after real
rendering and local mock delivery. Times are medians in ms over the
nine passes per build, including three per process. Upload totals and
final retained bytes are medians per three-pass process, excluding the
initial publication. There is no network delay.

| Build | Initial | Unchanged | Biology | Through delivery | Uploads | Upload B | LRU B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 | 1,047.45 | 19.24 | 193.48 | 834.27 | 42 | 2,414,129 | 1,620,092 |
| 1.3 | 2,208.45 | 24.50 | 240.57 | 1,919.71 | 42 | 8,058,880 | 6,029,725 |

The unchanged [Clearwater probe](../bench/clearwater_cost.py) starts
from closed seeds. It holds a send while another guild crosses an
observed hour. Under the same three-pair schedule, dry and wet times
below are median ms across nine passes, uploads per three-pass process.

| Build | Dry bio | Dry total | Wet bio | Wet total | Wet uploads | Dry uploads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 | 34.77 | 38.81 | 47.09 | 1,026.02 | 48 | 0 |
| 1.3 | 29.82 | 35.03 | 48.59 | 1,178.25 | 48 | 0 |

The mixed end-to-end median increased by a factor of 2.30, with 3.34 times
the upload bytes for changed portraits and the same number of uploads. Young and
middle-sized crowns dominate that population. Budget for the first
replacement of a grown Nord attachment too. Biology in the mixed probe
ranged from 175.94 to 232.38 ms on the base and 170.60 to 282.17 ms on
the branch. The measured median increased even though the timed tick
excludes painting and its code is unchanged. The smaller seed-only
probe moved in both directions. These observations cannot attribute a
biology change to the painter. The synthetic timing and mock endpoint
cannot predict Discord latency or deployment capacity.

## Reproduction

Use an isolated Python 3.11 environment with the repository's existing
pins and development tools. Run from the repository root. Supply fresh
paths outside the checkout. The gallery accepts an optional `--full`
folder for every production PNG and study, leaving the compact review
directory unchanged. No token, key, server or original art is required.

```sh
source .venv/bin/activate
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE
out=$(mktemp -d)
base=ebdac42e593addf1ac55bfa3626c12a167cf2a42
python scripts/jadeweave_review.py "$out/review" --full "$out/frames"
diff -qr assets/reviews/jadeweave "$out/review"
python scripts/firstlight_review.py "$out/seeds"
python -m pytest -q -ra tests/test_jadeweave*.py
for mode in parallel series art cache; do
    python bench/jadeweave_cost.py "$mode" > "$out/$mode.json"
done
python bench/jadeweave_cost.py series dense --repeat 60 > "$out/dense.json"
git show "$base:render.py" > "$out/render_old.py"
python bench/compare_loop_lag.py "$out/render_old.py" 7
mkdir "$out/base"
git archive "$base" -- '*.py' | tar -xf - -C "$out/base"
cp bench/jadeweave_delivery.py "$out/base/bench/"
for run in 1 2 3; do
    for version in base current; do
        root="$out/base"
        if [ "$version" = current ]; then root=$PWD; fi
        python "$root/bench/clearwater_cost.py" 16 > "$out/flow-$version-$run.json"
        python "$root/bench/jadeweave_delivery.py" > "$out/mixed-$version-$run.json"
    done
done
```

The [frame manifest](../assets/reviews/jadeweave/manifest.csv) gives
the 16-digit hexadecimal founder, successive `grow` arguments (steps,
moisture, breadth, rhythm, warmth, depth) and any real succession.
Read display inputs independently of those growth inputs. The body
digest uses Clearwater's canonical stream. The other digests cover the
PNG file and the unpacked RGB samples separately. The [plate index](../assets/reviews/jadeweave/plates.csv)
covers the compact, labelled studies and full-size witnesses. JPEGs
are for review only. The output of the public painter is always lossless.

The simulations, geometry, decoded pixels and encoded bytes are distinct
contracts. Tests vary process hash salt, random state, scheduling and
serialization on the recorded stack. Reproduction on a different Python,
Pillow, math library, CPU or codec can require a fresh pixel and byte
comparison. Review sheets also depend on Pillow's bundled font and JPEG
support. See [verification](STATUS.md#jadeweave-verification) for the
other checks and outstanding human work.
