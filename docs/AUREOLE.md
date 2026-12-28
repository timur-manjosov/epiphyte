# Aureveil 1.5 · Aureole

[The room](#three-rooms) · [Light](#one-exposure) · [Inheritance](#inherited-aureole) · [Water](#stillwater) · [Calendar](#quiet-seasons) · [Gallery](#visual-review) · [Measurements](#measured-cost) · [Reproduction](#reproduction) · [Status](STATUS.md)

<p align="center">
  <img src="../assets/reviews/aureole/hero-first.png" width="31%" alt="The first leaves rise inside four fine gold contours">
  <img src="../assets/reviews/aureole/hero-bloom.png" width="31%" alt="Warm flowers lift above a cool pool">
  <img src="../assets/reviews/aureole/hero-silver.png" width="31%" alt="A silver skeleton and its faint reflection">
</p>

The first time a stem appears, the seed opens out into a very different
silhouette. The gold, the line of mist and the water below it now stay
in view. Follow a fork into the pool and its two branches are still
there, upside down and shortened. Follow the empty space beside them
and there is only water.

This is the grown projection on top of the
[Lumenflow merge](https://github.com/timur-manjosov/epiphyte/commit/67d4e7eceb01ef2ad87b01fcdf558f7028679e6f).
[Firstlight](FIRSTLIGHT.md) keeps the live germ,
[Jadeweave](JADEWEAVE.md) the anatomy, [Lumenflow](LUMENFLOW.md)
the light and [Clearwater](CLEARWATER.md) the observation and delivery
rules. The scene adds no persistent state to that organism.
All plates here use synthetic inputs and the offline painters.

## Three rooms

I examined the private square emblem and wide banner. In the emblem
the little ivory flower is the brightest point. Edges of broad green
leaves almost touch the inner gold line. The narrow dark gaps between
leaves and the descent of the roots across the circle matter just as
much as its light. In the wide image the whole figure hangs to the
right. A pale horizontal veil runs behind it. The ellipses flatten,
cross the frame and disappear before their light becomes a second
centre. Most of the left side is open air.

I read one broad inner line and three thinner, irregularly spaced
lines around it. The outer marks approach the colour of the mist.
In the small square view they almost disappear. In the large view
the tips span roughly four fifths of the outer circle, with enough
dark field for the glints to stay separate. In the banner the
glowing pool is far wider than the foliage. The root ends are much
sharper than the few traces below them. These are visual estimates
from the supplied views, without sampling the original files.

In a narrow portrait I kept that interval above and beside the crown,
gave the water more room under the actual foot and let branches cross
the gold. Depth comes from the veil, soft points and the foreshortened
pool. There are no distant plants or implied ancestors. A flower
needs an actual selected flower, a root its actual voice reading and
a second body an actual passenger. The references were viewed
privately. The production portrait uses no source images, sampled
textures or fonts.

I rendered the [three studies](../scripts/aureole_study.py) on nine
identical sets of inputs each. Compare the [first growth and dense
leaves](../assets/reviews/aureole/study-1.jpg), [other living and bare
forms](../assets/reviews/aureole/study-2.jpg) and [scars and old
hosts](../assets/reviews/aureole/study-3.jpg).

| Treatment | Camera and pool | What I saw |
| --- | --- | --- |
| Vellum | 75%, centre (240,244), radius 164, water y=490, seven shallow rims, 52% mirror gain | The seed sky and thin gold give the little crown a quiet setting. The pool sometimes sits beside the foot and the reflection of bare silver almost disappears. |
| Undertow | 80%, lower radius, high off-centre gold, water y=476, steeper rims, 150% gain | Long roots make excellent contact. The horizon cuts the lower gold, the tighter ornament crowds tips and the bright pool competes with the main figure. |
| Aureole | 85%, broad reserve, water y=508, eight rims, softer veil | Longer silver branches read against a darker field. Air remains below the foot, the pool follows an asymmetric base, and the reflection still belongs to the crown. |

The two controls change the same contour equations, water optics and
camera. Vellum suppresses lean, reduces the oval and threefold terms
to 22% and 35%, and sets the stroke weight to 1.16. It uses Firstlight's
petrol mist at the fixed atmosphere setting 0.45, the centred pool and
vertical mirror ratio 3/15. Its 0.082 wave slope and low contrast leave
dark air at the expense of the roots of the driest cases. Undertow uses
a midnight blue shaft and a brighter horizontal bank. It triples the
oval, multiplies lean by 2.5 and pitch by 1.08 and raises the stroke
weight to 2.55. The radius is 138 + 0.018 times the summed crown spans.
Its pool takes 80% of the foot's lateral offset. The mirror ratio 4/16
and slopes 0.185 to 0.234 bring even a dead branch forward. That visual
weight can pull attention from small bodies and off-centre crowns.
All three use only the real fibres selected by the voice reading.

The controls run in a single-threaded review process. Only the last
treatment is available to the bot. Later trials varied the height and
brightness of the water, the air behind the stem, the glints and the
sampling of fine edges. A fixed depth gives a quiet horizon across
readings. A darker central field keeps the host distinct, while a
narrow second wash picks up the tips of the roots. I retained a
subdued reflection under the thin dry stem even though some of its
finest branches disappear at thumbnail size.

## One exposure

A validated, immutable `structure.Structure`, its matching derived
genome, effective moisture, voice, wind and a supplied phase are
sufficient. The public [dispatcher](../render.py) supplies the same
bloom colour as before. [Aureole](../aureole/portrait.py) orchestrates
a single disposable [scene](../aureole/scene.py).

1. `jadeweave.anatomy.analyse` reads the ordered host and, if present,
   the passenger about its actual attachment. `project` fits both in
   one camera. `portrait.arrange` orders the same arms, leaf fans,
   flowers and heads by depth, role, birth and slot.
2. `jadeweave.portrait.expose` calculates one optical field per body,
   deposits the real root fan behind the cap, then deposits those
   marks once. Occlusion of both surfaces and sources follows that
   order, including across bodies. No nodes, tips or marks are kept
   by the resulting `Subject`.
3. `scene.focus` reads coverage, keeps a padded crop of the material
   and direct light at working resolution, and scatters visible light
   once. The result holds the frame, destination box, transfer and
   diffuse field. Both the direct view and the water use this exposure.
4. The painter takes its own copy of the sky, adds dust, gold, the pool
   and the reflection, then admits the room through the subject and
   screens in the diffuse light. The final file is an unlabelled,
   opaque 480 × 600 RGB PNG, lossless level 1 with `Z_RLE`, rewound for
   the existing attachment path.

The optical graph still uses `Q(k) = 1 − 0.74 · 0.54^k` for living
wood with k reachable tips and `E(m) = 1.6m / (0.6 + m)`. The latter
uses Lumenflow's integer ratio and single rounding. A dead node
contributes zero and cuts transmission. Living wood without a tip
retains a local 0.26 at full moisture. At m=0 every field is dark,
even on a flowering graph. The guest has its own support and cooler
pigments. Reflected material, lit air and spill from neighbouring
tissue can all be visible where a direct source is zero.

### Coverage and transmitted light

[Plate](../jadeweave/composition.py) extends the existing canvas. It starts
with black RGB material M, black RGB visible source V and zero scalar
coverage A in a separate L image at 960 × 1200. For a surface of colour
C, source S (zero if absent) and opacity a, the three masked writes
implement the following recurrences in display-referred byte space.
Here the algebra uses normalized channels.

```text
M' = a C + (1 − a) M
V' = a S + (1 − a) V
A' = a   + (1 − a) A
```

The coverage write uses white under the patch mask. Copying an RGBA
patch onto transparency with its own alpha as a mask would contribute
a² to the alpha channel. An opaque scar really erases the source
behind it here. A translucent fold admits the same fraction of both
underlying planes.

For `screen(x,y) = 1 − (1−x)(1−y)`, the old direct exposure on
background B factors channel by channel.

```text
screen(M + (1 − A) B, V) = L + (1 − X) B
L = screen(M,V)
X = V + (1 − V) A
```

`Transfer` carries M, L and X. X is the extinction of room light in
each channel. Simply adding B through scalar alpha would leave excess
room light under bright translucent veins. Multiplying L by A again
would darken them. The direct camera samples L and X with the same
non-negative Hamming kernel before the final blend. Distant light
is added once, as `screen(direct, diffuse)`. This is the established
artistic byte model, with finite precision, saturation and no claim
of radiometric calibration.

The near and far fields retain the two Gaussian radii 1.16 and
6.25 on the 240 × 300 source grid, the shoulder curves and the edge
window. Each of Pillow's three extended box passes for the wider
filter reaches at most seven samples on the pinned build. A 21-sample
margin around the nonzero field preserves the entire result. Only the
original outer edge may truncate the window. An empty source returns
black. The final diffuse field uses the full registration of the body.

### Checks on the separation

**Rounding at one working sample.** Write `d = 255`, use byte units
and take the stored M, V and A as given. The three deposits are
monotone with a common opacity, so `0 ≤ M,V ≤ A ≤ d` in each channel.
On the tested Pillow build the result before any spatial filtering is

```text
l = d − floor((d−M)(d−V)/d)
t = round((d−A)(d−V)/d)
u = min(d, l + floor(t B / d))
```

The screen rounds up by at most 254/255. The transmission rounds by
at most 127/255, multiplied by `B/d ≤ 1`. The last multiply rounds
down by at most 254/255. Clamping can only reduce the absolute error
because the exact expression lies in [0,d]. Thus the error at this
step is less than 1.5 levels. The extreme signed errors over all
1,440,055,296 admissible channel tuples are −97028/65025 and
+97155/65025, attained at `(M,A,V,B) = (0,253,64,254)` and
`(98,206,13,255)`. Both witnesses were checked through the real
transfer. To reproduce the extrema, fix A, V and B. Among unclipped
M the only varying error term is `((d−M)(d−V) mod d)/d`. Its minimum
is zero at M=0. Take the prefix maximum through the last M satisfying
`(d−M)(d−V) ≥ d floor(t B / d)`. After that, the clipped result stays
white and the ideal value can only rise. The last unclipped M already
gives white if clipping occurs. An independent integer loop over all
tuples with `l = M + V − floor(M V / d)` gave both extrema exactly.
17,691 tuples reached 256 before the final clamp. This is a count
over the arithmetic domain, not an incidence rate in portraits.
This bound excludes earlier rounding of individual patches and the
two different image filters.

[The neutral plate](../assets/reviews/aureole/neutral.png) puts the new
transfer back on the original full-resolution 1.4 background, then
uses the old Lanczos camera and scatter. This isolates byte rounding
from all intentional changes in framing, sampling and atmosphere.
The right column magnifies absolute differences 64 times. Across the
[36 full controls](../assets/reviews/aureole/neutral.csv), the peak
channel error was 2 or 3 out of 255 and the largest whole-portrait
mean absolute error was 0.0611 levels. Equality of the underlying
sources is a separate, stronger check.

The [witness](../scripts/aureole_witness.py) records each actual patch
in order, including signed position, dimensions, presence of a source,
RGBA bytes and source RGB bytes. Its second digest covers V after the
last occluder. In all 36 pairs, both digests and patch counts matched
the isolated 1.4 painter. These checks cover 12 direct pairs and the
24 grown stages of four lives. They do not compare a new portrait to
itself. The normal renderer and its timed measurements do no such
hashing. [Analytic raster tests](../tests/test_aureole_scene.py)
exercise overlap, extinction, restored background, filter bounds and
transparent edges.

A signed Lanczos lobe on separated planes made flat silver exceed its
own colour on black, reaching (195,214,247) for a (172,190,218)
patch in one trial. Single-pass Hamming holds the flat extrema. On
a background of exactly that same silver, the flat patch changes
the channel value by at most two levels. A prior 2× box
reduction was faster but softened small ribs and silver twigs. I kept
the single direct pass. The water has its own much coarser kernel.

## A common frame

The original stored node coordinates, dates, states and parent links
never change. [Anatomy](../jadeweave/anatomy.py) still subtracts the
local origin at one eighth scale, attaches the guest at the host node,
inverts y and fits both sets of points together. The maximum internode
pitch is 148 pixels. The fit reserves wet blades at every terminal,
even when dry or dead, then applies the existing bare-stem settling,
drought sag and wind. The new `Envelope` simply records the width W,
height H and basal origin (bₓ,bᵧ) of that reserve **before** those
last three posture changes. Every layer shares it.

With x rightwards and y downwards, measure Jadeweave pixels from
the upper left corner. Working pixels have twice that resolution.
The final coordinate of (x,y) is `(36 + 0.85x, 2 + 0.85y)`. A full
480 × 600 exposure occupies 408 × 510 pixels. Define
`dx = bₓ − 240` and `dy = bᵧ − 276`. All remaining lengths below are
display pixels.

| Element | Geometry | Reason |
| --- | --- | --- |
| Gold centre | (240 + 0.045 dx, 238 + 0.038 dy) | Keep the orbit near the centre of the crown, with a small pull towards the stem. |
| Nominal radius R | 151 + 0.061 (W + H) / 2 | Let a broader reserve open the room slightly without measuring today's leaf fan. |
| Pool | (240 + 0.76 dx, 508) | Follow the actual foot closely while keeping water under the crown on an extreme lean. |
| Camera crop | Integral 40 × 40 cells at working resolution | The same cell maps to 17 × 17 in the direct view and 17 × 3 in the mirror. |

The anatomical reserve includes the origin. W ≤ 420 and H ≤ 448,
so |dx| ≤ 210, |dy| ≤ 224 and 151 ≤ R ≤ 177.474. The foot maps to
x = 240 + 0.85 dx. Even at an extreme lean the pool and projected
foot differ horizontally by at most 18.9 pixels. The halo can pass
behind a branch. It never forces a branch to bend. Extensions of the
actual skeleton or guest can adjust the reserve. Moisture, a change
of tip state on the same skeleton, roots, wind and calendar colour
cannot change the fit.

Only the working rectangle follows the actual coverage. Its origin
stays on the same cell grid. Pad by 4 and 20 working pixels before
snapping outwards and clipping. These are two empty cells of the
initial 2 × 10 mirror integration. With just one cell I found a
one-level change near the bottom of a reflected canopy when the
root fan entered the crop. The padded crop agrees with the full
direct, material and reflected light planes. The review reconstructs
each observed exposure on the uncropped grid.

## Inherited Aureole

[Firstlight's four orbits](../firstlight.py) have a 176 px inner
gauge, a genetic phase, spacing of 4 to 10.4 px, slow second through
fifth harmonics and worn gold. The grown [signature](../aureole/halo.py)
takes the same `firstlight.identity(seed)` coordinates. The new
normalized form assigns one primary parameter to each existing field.
The table gives equivalent ranges over the 128 values of each allele.
The implementation evaluates the identity first to keep its units
and calibration. Phases are radians.

| Seven-bit field in order | Firstlight input | Primary trait | Range |
| --- | --- | --- | --- |
| branch_angle | lean | l, first harmonic | −0.009 to 0.009 |
| angle_jitter | hook | f, fourth-harmonic phase | −2.8 to 2.8 |
| branch_probability | spiral | s, fifth-harmonic phase shift | −0.584 to 0.584 |
| internode_length | height | e, oval amplitude | 0.011 to 0.023 |
| gravitropism | fullness | t, third harmonic in pitch | 0.003 to 0.009 |
| vigor | angle | a, shared phase | 0 to 2π |
| leaf_size | radius | inner nominal width | 1.60 to 2.06 px |
| leaf_density | gap | g, mean pitch | 4/176 to 10.4/176 |
| bloom_hue | tint | pigment blend | 0 to 1 |

For θ = 2π j / 384, j = 0…383, compute one radial profile and
one interval. Here i = 0…3 counts the four strokes from the inside.

```text
h       = min(1, g / 0.036)
r       = 1 + l cos θ + e sin(2θ+a) + (1.4/176) cos(4θ+f)
d       = g + h [ t sin(3θ+a) + (0.8/176) cos(5θ−a+s) ]
p(i,j)  = (r + i d) (cos θ, sin θ)
pixel   = centre + R p(i,j)
```

Repeat the first point exactly to close each polyline. The inner
radius is at least 1 − 0.009 − 0.023 − 1.4/176. The relief h limits
tightly spaced modulation, giving
`d ≥ (4/176) (1 − (0.009 + 0.8/176)/0.036) > 0.014`.
The maximum d is below 0.074, and all radii lie between 0.959
and 1.26. At this scale the least radial interval exceeds 2.11 px.
The outer centreline stays at least 6.9 px inside the lateral edge.
These are bounds on centrelines. Light and subpixel edges can meet.

Each pair of adjacent rays spans a wedge of less than π. A chord
within it joins positive radii. Its radial intersection at an
intermediate angle increases strictly with either endpoint radius
(the reciprocal is a positive linear combination of the two reciprocal
radii). Thus the ordering also holds **between** corresponding rays.
Disjoint wedge interiors keep non-neighbouring chords apart. Both
the 512 endpoint genotypes and sampled interior alleles exercise
these invariants in [the tests](../tests/test_aureole_halo.py).

### Gold and lineage

A threefold mask preserves all 1,536 chords. One highlight covers
three adjacent chords, with a threefold grazing term, smaller ripples
and two fine harmonics. The outer nominal widths are 0.75, 0.57 and
0.40 px. The pigment runs from (250,221,163) to (246,232,191). A
local stream keyed to the seed chooses the small glint offset,
patina phases and cut from a fixed, fine-grained sheet. These decisions
cannot move a centreline. A narrow edge and a dim broad shoulder
lift the gold away from the sky. All four strokes lie behind the
body. There is no activity, health, age or progress parameter.

[Family plates 1](../assets/reviews/aureole/family-1.jpg),
[2](../assets/reviews/aureole/family-2.jpg) and
[3](../assets/reviews/aureole/family-3.jpg) show nine actual
successions. Each parent grows for 104 steps (360 for the pigment
example), advances for another 550 at zero water and dies. Its
successor grows to the corresponding age with the same drivers.
The normal mutation changes one seven-bit field by nonzero XOR.
The other eight primary coordinates are identical. In the separate
[constructed controls](../assets/reviews/aureole/controls.jpg) the
chosen seven bits are complemented and the foil seed is held fixed.

For comparison only, centre each outline at (240,240), set R = 176,
and measure pixel distances at 4 × 384 corresponding vertices.
[The ledger](../assets/reviews/aureole/lineage.csv) records the
alleles, retained parameters, maximum distance and root mean square
over the vertices. In the real branch-angle example (28 → 49)
the RMS is 0.37 px. In the density pair (77 → 4) it is 6.91 px.
Pigment and line weight both have zero displacement. A phase can
wrap and tiny changes can quantize to the same visible stroke.
This measures what passed to the child. It cannot rank relatedness
to arbitrary plants.

## Stillwater

The [water painter](../aureole/water.py) has two different sources.
The pool carries ambient light even on a night with no biological
emission. The organism contributes only through the sampled exposure.
In [the root study](../assets/reviews/aureole/optics-1.jpg), look
between the descending fibres. The dark spaces persist through the
geometric transformation. The bright orbit and horizon are absent
from every reflection strip until the final environmental blend.

### Foreshortening and gain

Let P integrate 2 × 10 working pixels, resample bilinearly to 17 × 3
per full cell, turn the strip upside down and place it in a 480 × 92
band. For a direct-view point (x,y) the continuous guide is

```text
κ = 3/17
y' = 508 + κ (508 − y)
x' = x + d(j),   j = y' − 508
d(j) = round(1.7 sin(0.25 j + a) + 2.4 sin(0.61 j + b) + 1.2 cos(1.65 j + c))
```

The origin of each compressed rectangle rounds once. The top of
the full direct frame maps to approximately y=597.3. We write only
rows 508…599 and clip in both directions. Each row moves as a unit,
using the three angles from the separate `drift` stream. The absolute
displacement before rounding is at most 5.3 px. A single packed RGB
buffer per displacement replaces a crop and paste per row. The
[diagnostic implementation](../scripts/aureole_diagnostics.py)
independently checks the result with individual row crops.

The material input is P(M). For diffuse field D, take the area
above the water, compress to 90 rows with bilinear sampling, flip
and retain 40% of its amplitude as F. Reflect only the increment
`screen(P(L), F) − P(M)` as light, clamped to byte range. This
retains the headroom of the material, including where a bright
vein is partly hidden. The reflected source never reads the sky,
foil, motes, old backdrop or final PNG. If V is black, L = M and
D = 0, so the two projected material values cancel **exactly**.

Displace both components equally. Soften each with an anisotropic
box of radii (2.25, 0.66) px. Let u = j/91. The blue-channel
gain before byte rounding is the product of four terms.

| Factor | Function |
| --- | --- |
| Hold back the nearest roots | 0.19 + 0.20 min(1, 5u) |
| Attenuate the distant crown | 1 − 0.39u² |
| Fade out at the lower edge | min(1, 3.45(1 − u)) |
| Small facets | 0.89 + 0.11 cos(1.8j + 2.2 sin(0.37j)) |

Red receives 82% and green 96% of the gain. Each component stays
below 40% of white and the far edge is black. The final water pass
screens their sum onto the pool. The organism is laid over this
plane. This is a shallow stylized mirror. Tiny branches can merge
on the three-row grid and reflected colours also depend on the
water beneath them.

Compare [silver wood](../assets/reviews/aureole/optics-2.jpg),
[host and passenger](../assets/reviews/aureole/optics-3.jpg) and
[the nine tissue cases](../assets/reviews/aureole/tissue.jpg).
At zero water a living structure retains material. Wet dead wood
also retains material. Neither can supply a reflected source.
Removing a live passenger from the constructed dead host extinguishes
the last reflected light. The passenger retains its own cool field
on the intact control. A luminous neighbour can still illuminate a
patch of water below a scar.

### Water and the real foot

Two low-frequency washes, 520 × 134 and 300 × 76, illuminate a
144 px band around the pool. Eight gently distorted ellipses cross
it. Their nominal radii are 31, 56, 87, 98, 143, 192, 258 and 345
px, scaled by `0.85 + 0.15 R/176`. For rim i starting at zero, multiply
the radial distance by `1 + 0.012 sin(3θ+p) + 0.006 cos(5θ−p)`
and the vertical coordinate relative to the centre by
`0.127 + 0.005 i`. A shared, seed-derived p advances by 0.41 radians
per rim. This keeps the closely paired crests separate. Large arcs
run off the sides by design.

The 128 chords of each rim carry independent grazing light sampled
every other chord, with the brighter side towards the viewer. A dim
aqua wash sits under the sharper gold. The pool and the eight rims
are independent of voice, moisture and age for a given fit.

[Roots](../jadeweave/roots.py) still come exclusively from the
Lumenflow fan on a host with at least two nodes. Spread is zero
through 0.5 and `((v−0.5)/0.5)²` above it, with v clamped to [0,1].
The thinnest contributions can round away. Seven tapers and their
laterals use the original width, descent and basal source. They
share the same 85% scale as the branches. At full spread a depth
of at most 132 Jadeweave pixels and the 17 px basal reserve keep
the tips above water. Rootless subjects can hang appreciably higher.
There is no second fan in the pool and no guarantee of mirror
contact. The [six readings](../assets/reviews/aureole/roots.png)
include 0, 0.5, 0.51, 2/3, 5/6 and 1.

## Quiet Seasons

The [room](../aureole/atmosphere.py) starts at one third scale,
160 × 200. A vertical ramp runs from (5,15,28) at the top through
a petrol haze to (9,25,42) below the pool. The horizon is near
y=405, well behind the y=508 mirror. Four elliptical fields place
a broad light behind the crown, lift the distance, sharpen the
horizontal veil and illuminate the pool. Their radial response
cuts off inside the unit disc with a cubic in squared distance.
Three fields of low-frequency noise at 7 × 9, 24 × 28 and 45 × 59
add at most three source levels each before screening. They keep
the same spatial phase for every room.

| UTC months | q | Upper field RGB | Thin veil RGB |
| --- | ---: | --- | --- |
| January – March | 0 | 19,53,50 | 12,20,19 |
| April – June | 1 | 20,57,47 | 16,25,22 |
| July – September | 2 | 26,55,43 | 22,23,15 |
| October – December | 3 | 23,48,48 | 15,16,21 |

These are mask colours before blending. In the [four views of the
same subjects](../assets/reviews/aureole/phases.jpg), look beyond
the stem and across the horizon. Under translucent edges even a
change in the background can change a final RGB byte. The material,
coverage, visible source, scatter, mirror planes, geometry and gold
are unchanged. There are no local seasons, geolocation, public names
or calendar marks on the image.

Each host has 16 diffuse, 24 middle-distance and 8 near points, using
three separate local streams and three pre-integrated masks of at most
13 × 13 pixels. The centres stay inside x=8…471 and y=22…473.
Occlusion can hide some of them. They sit behind the subject and have
no biological output. Their count and placement never depend on age,
messages, elapsed time, moisture, a viewer or a guild identifier.
The pool has separate local streams for rims and displacement.
A stream for one operation cannot consume randomness for another.

### One reading for both workers

[The bot](../bot.py) assembles an immutable `_Drawing` on the event
loop from the current structure, effective display moisture, voice
reading, exposed rings, wind and q. The public path re-reads the
state and wall time after message reconciliation. Private `/plant`
defers first, re-reads the state and takes its own current snapshot.
Only a grown portrait resolves q. `_quarter` validates the wall value,
floors it to a whole second **before** UTC conversion, then uses
`(month − 1) // 3`. This avoids rounding the last representable
fraction before April into April or beyond year 9999.

`_describe` hashes the snapshot and prepares the embed and alt text
off the loop. The private worker builds the readings panel too.
`_render_bytes` sends the same values through `flow.paint` to
`render.render` even if the worker starts in a new quarter. Neither
the key nor the painter consults a clock for the image. Existing
cooperative worker yields are scheduling points only. Two readings
taken on opposite sides of midnight may legitimately differ.

The next ordinary delivery can pick up a new phase. No scheduler,
new task per guild, synchronized refresh or stored seasonal clock
was introduced. A restart can skip intervening quarters even while
biological observation time was paused. After a whole year the same
inputs can again be identical. There is no catch-up painting, change
to chronology or life event. The default q=0 keeps offline calls
explicitly reproducible. Grown keys and portraits reject booleans,
floats and integers outside 0…3.

### Keys, bytes and acknowledgements

[Flow](../flow.py) retains `VERSION = ("clearwater/1", Pillow version,
480, 600)`. The following rows are the remaining ordered fields before
the existing canonical JSON digest. The first matching projection wins.

| Projection | Condition | Fields following VERSION |
| --- | --- | --- |
| `rings/1` | Exposed completed rings | domain, host seed, ordered ring tuples |
| `firstlight/2` | One live original tip | domain, host seed, exact water |
| `aureole/1` | Remaining current bodies | domain, GROWN_RUNTIME, body digest in hex, exact water, derived spread, wind, q |

GROWN_RUNTIME retains Python implementation, the complete version tuple
and zlib version. The body digest includes the seed, lineage, step,
statistics, node count, all ordered original node records, attachment
and recursive guest identity. Validated tips follow from node states.
Simultaneous reads of the same frozen object can share a traversal
in progress. That entry disappears on completion or error. No raw
time, year, viewer or activity log enters the new key. The step was
already part of the complete body and does not drive decoration.
Moisture is never rounded into display buckets. Equivalent subthreshold
voice readings share the same spread. A key change can still result
in identical encoded bytes.

The grown projection replaces `lumenflow/1` only at current dispatch.
`jadeweave.VERSION` still names the direct 1.4 optical replay. Its
[diagnostic entry point](../scripts/lumenflow_diagnostics.py)
reproduces that camera for historical comparisons. Old grown
receipts cannot mask the new image. The grown alt text now describes
the gold and reflected shape without revealing voice, weather or the
calendar. Seed and ring attachment descriptions stay as before.

* **Public delivery skip.** With a confirmed sent receipt and known
  message, an unchanged semantic key and alt digest avoid requesting
  bytes at all. The panel has a separate digest and can change on
  its own. A new key requires a byte lookup, but equal content and
  alt can still spare the upload. A missing, removed, reanchored or
  uncertain message follows the original reconciliation and retry
  paths. A daily verification or a probe for missing history
  permission can require a network operation.
* **Render cache.** A request that actually needs bytes can reuse
  an unexpired entry or join the in-flight task. The LRU retains at
  most 32 entries, 8 MiB total, 1 MiB per entry, with a 900 s lifetime
  from insertion on a monotonic clock. Misses after expiry, eviction
  and restart are expected. The cache has no say in biology or
  receipt validity.
* **Bounded work.** The limits remain two rendering slots, eight
  pending render keys, eight private description slots, three public
  deliveries and a 64-guild queue. A cancelled reader cannot cancel
  shared work. A private description permit stays held until its
  worker completes. Shutdown closes the cache. No new lock, retry
  authority, transaction or writable plant record belongs to Aureole.

The public path still checks the current body identity, last update,
moisture and shutdown before publication. A stale body triggers a new
request. The existing route writer records editing or creating before
the corresponding side effect and confirms success afterwards.
A private reading can be older than a concurrent update without
writing back. After its ephemeral response, `/plant` can still
request a separate public re-anchor for a missing or displaced
message. That request obtains a fresh snapshot and can change the
message and its route receipt. Neither operation advances the plant.
Network ambiguity remains possible. There is no
exactly-once transport guarantee. The [boundary and recovery
tests](../tests/test_aureole_delivery.py) use disposable files,
controlled clocks and mock endpoints.

## The first extension

[Firstlight](../firstlight.py) paints the original living tip alone,
even if it spends many steps closed. The actual predicate is one
node in state `TIP`. The next node changes this forever on that
individual. A single dead cap goes down the grown path too. Loss
of foliage never turns a body back into a seed. Exposed annual
rings take priority over both portraits.

[Four simulations](../scripts/aureole_lineage.py) start with a dry
display at step zero. All subsequent advances and readings are at
full water. Each plate pairs 1.4 and 1.5 at the same steps, left to
right in reading order. Here are the actual host node counts.

| Life and seed | Wet steps sampled | Nodes at those steps |
| --- | --- | --- |
| [1](../assets/reviews/aureole/life-1.jpg) `0000000000000001` | 1, **2**, 8, 47, 190, 402, 517 | 1, **2**, 4, 84, 773, 1,862, 2,438 |
| [2](../assets/reviews/aureole/life-2.jpg) `788cd76878a401a6` | 1, **2**, 5, 42, 128, 358, 510 | 1, **2**, 4, 81, 735, 2,455, 3,576 |
| [3](../assets/reviews/aureole/life-3.jpg) `3d1ba3a2e87dc8aa` | 2, **3**, 4, 25, 178, 370, 504 | 1, **3**, 5, 85, 1,257, 2,649, 3,626 |
| [4](../assets/reviews/aureole/life-4.jpg) `184bd91ff6782684` | 5, **6**, 8, 32, 175, 356, 512 | 1, **2**, 4, 83, 870, 1,861, 2,669 |

The [transition plate](../assets/reviews/aureole/transition.jpg)
shows the last closed step and the first extension (bold) in all
four rooms. The third plant forks on that first step. Its breadth
changes abruptly. The seed light gives way to separated veins and
the fold becomes a fan. What used to vanish at this point was
the whole setting. The new pairs keep a gold enclosure, suspended
light and the low reflection. The inner circle moves from a fixed
176 px to a fitted radius, its centre rises, ten water rims give
way to eight and the mirror moves from y=490 to 508. The open
crown admits more dark space. This is continuity of composition
across a real biological boundary. There is no interpolated body.

### Closed portraits

The [72 seed pairs](../assets/reviews/aureole/firstlight.csv) use
the original twelve seeds and water 0, 0.08, 0.15, 0.40, 0.75
and 1.0. All 72 match the 1.4 PNG bytes, decoded RGB and keys.
The first four readings in each row also match Firstlight v1
(48/72). The other 24 retain Lumenflow's v2 compression. For
power p ≤ 0.8 the exposure is p. Above it the response is
`0.8 + (p − 0.8) / (1 + 24 (p − 0.8))`. The narrow mask between
the gold fibres affects the direct core, leaving the original
reflected radiance available. The [existing measurements](LUMENFLOW.md)
still describe that change. There is no 1.5 exception, re-encoding
or change to `firstlight/2`.

### Truth of the archive

`structure` owns the only body. All coordinate fits, living support,
poses, stamps, views and optical fields are derived and disposable.
The growth law, seed mutation, guild-local HMAC identities, moisture
decay, dormancy, observation clock, death and succession rules are
unchanged. The display consumes the same observed readings. It does
not introduce new observation time, vitality, author data or life
events. The public route can change its own delivery records.
Opening `/plant` writes nothing to the plant or archive. The three
commands, intents and permissions remain the same.

[History](../history.py) still prepares each baseline and final
capture in still air with `render_legacy` (`nord/85070cc`), storing
the actual raw body, parameters, PNG and v1 digest. The digest covers
guild, generation, kind and the exact payloads. The archive knows
a capture time and may have no observation of a death time. The
existing storage transaction still couples predecessor, events,
successor and final portrait. An error rolls the transition back.
A current interpretation of a past seed cannot replace that record.
The 480 × 480 ring renderer, ordering and recorded observations are
also unchanged.

As a separate cross-version check, I rebuilt 588 synthetic growth
programs from the [1.4 manifest](../assets/reviews/lumenflow/manifest.csv)
in two processes, splitting the advances and round-tripping their
bodies through JSON. The body digests and serialized payload hashes
matched. Of 950 image keys, precisely 160 closed views stayed equal
and 790 grown keys changed. The 108 Nord trials (54 inputs, two
voice and wind settings), 40 ring trials (five seeds, four year
counts, two body forms) and 512 extra closed portraits at extreme
genotypes matched in PNG bytes and RGB. The latter two families
also matched in key. These are counts of checks, including controls
whose inputs have the same appearance. The archive itself is never
rewritten to establish equality.

[Upgrade and continuity tests](../tests/test_aureole_continuity.py)
also exercise pre-Firstlight SQL in a temporary directory, alongside
the existing interrupted, malformed and stale-state tests. Aureole
adds no column, persistence format, startup job, key rotation or
migration. The [stopped cumulative upgrade](../DEPLOY.md#firstlight-upgrade)
and verified restore remain necessary for an installation that still
predates them. Deployment remains on hold through Lucent review.

## Visual review

Start with [the nine portraits](../assets/reviews/aureole/selection.jpg),
then look at the lossless files. The [first extension](../assets/reviews/aureole/hero-first.png)
has just five blades. The fold on the right and its neighbour are
still legible as separate surfaces. The [early fork](../assets/reviews/aureole/hero-fork.png)
already has three tips and fifteen blades. Neither needs a flower
to fill the space. The [bloom](../assets/reviews/aureole/hero-bloom.png)
puts fourteen small flowers above an open middle. The [asymmetric
crown](../assets/reviews/aureole/hero-asymmetry.png) keeps its
imbalance. In both, follow the line from the base to the centre of
the ellipses.

The [slender axis](../assets/reviews/aureole/hero-roots.png) shows
the root fan at full spread. In the [scarred crown](../assets/reviews/aureole/hero-scars.png)
the one surviving tip hangs apart from 165 dead nodes. Compare
the olive, bare [dry canopy](../assets/reviews/aureole/hero-dry.png)
with the cool, reflective [silver branches](../assets/reviews/aureole/hero-silver.png).
The former retains thirteen living tips. The latter retains none.
In the [oldest host](../assets/reviews/aureole/hero-host.png)
look for the blue blades close to the junction, well below the
green upper fans and the warm seed heads.

### Where to look next

| Evidence | What to check |
| --- | --- |
| [Earlier habits](../assets/reviews/aureole/matrix-1.jpg) and [older forms](../assets/reviews/aureole/matrix-2.jpg) | Twelve fixed bodies, six readings each. The four gold lines hold their shape through the entire row, including when a dry crown folds away. The first bare stem occupies very little of its reserve. |
| [Pairs 1–6](../assets/reviews/aureole/paired-1.jpg) and [7–12](../assets/reviews/aureole/paired-2.jpg) | Left 1.4, right 1.5. Pair 3 has 160 blades on just 218 nodes. The lower fan still stands clear of the main mass. In pair 8 the tips overlap the gold. In pair 9 ten seed heads survive at low display water. |
| [Orbits 1–6](../assets/reviews/aureole/orbits-1.jpg) and [7–12](../assets/reviews/aureole/orbits-2.jpg) | Compare a gold line in isolation with its position behind the tissue. Pitch and lean read more readily than the finer variations. For inheritance, use the [family comparisons](#gold-and-lineage) where the *same* camera frames the two isolated outlines. |
| [512 endpoint bodies](../assets/reviews/aureole/corners.png) | All nine fields at 0 or 127. Each grows 45 steps in full water and is drawn at 480 × 600 with full spread and wind. Different silhouettes survive at 48 px, but several crowded fans look alike. The row label plus the column gives the index. |
| [Opening](../assets/reviews/aureole/life-1-2-aureole.png), [first stem](../assets/reviews/aureole/hero-first.png), [flowering](../assets/reviews/aureole/life-1-7-aureole.png) | One seed at steps 1, 2 and 402. Use the [simulations](#the-first-extension) to follow intervening stages. The camera changes once at the real extension. |
| [Root optics](../assets/reviews/aureole/optics-1.jpg), [dead wood](../assets/reviews/aureole/optics-2.jpg) and [two bodies](../assets/reviews/aureole/optics-3.jpg) | Start with the visible source. Follow strips 01–08 to see the shortened shape, displacement, attenuated material and reflected light. Multipliers are for inspection. Strip 08 includes the room. |
| [Eight root rows](../assets/reviews/aureole/roots.png) | Every 260 × 316 native crop contains the entire RGB change from the rootless case. Full spread can cross the rim of the halo. A high foot can leave a visible gap to the water. In these rows the very first nonzero spread is usually imperceptible. |
| [Difficult states](../assets/reviews/aureole/tissue.jpg) and [four quarters](../assets/reviews/aureole/phases.jpg) | The living tipless branches in tissue 03 retain a weak source. In 04 and 06 the light strips are black despite the lit pool. In 09 only the guest has living light. Quarter colour is easiest to see across the horizon. |
| [11,926 + 266](../assets/reviews/aureole/large-11926.png), [37,762 + 3,563](../assets/reviews/aureole/large-37762.png), [71,472 + 8,260](../assets/reviews/aureole/large-71472.png) | The [detail sheet](../assets/reviews/aureole/large-details.jpg) pairs native portraits with 3× crops of the crown and attachment, plus a 1.5× crop of the water. The captions give exact crop origins. The middle fan and the guest can overlap in projection. |
| [Dieback at the edge](../assets/reviews/aureole/large-scars.jpg) | At the same display reading of 0.79, 0, 24 and 144 simulated dry steps leave 0, 1,369 and 5,119 dead host nodes. The expanding silver region loses its source. A higher display reading cannot regrow those branches. |
| [Small pairs](../assets/reviews/aureole/paired-small.png) and [selected previews](../assets/reviews/aureole/previews.png) | Compare the left and right member at each native width of 120, 96 and 48 px. The second plate adds 240 px. These are local reductions. Discord clients, resampling, display scaling and ambient light vary. |

### Limits of the image

At 480 px the quietest part of the room is immediately above the
water. The gap helps separate a hanging crown from its reflection.
With sparse, rootless bodies that gap can look too deep. With the
widest crowns a bright edge can nearly coincide with the inner gold
stroke. The veil below the stem makes the thin roots easier to lose.
I kept the dark tissue, depth order and real gaps in the crown
even when this costs some separation. At 96–120 px the dominant
shape, warm clusters and lower pool survive more readily than the
fine glints. At 48 px the orbits read as one line, silver tips can
merge, the guest can vanish and individual veins, reflected roots
and small seed heads are unreliable. No preview is a diagnostic of
health or ancestry.

As a separate small-view control, reduce the picture, its room
without direct tissue, and the projected coverage to the target
size with Lanczos. Keep the reflection in the 1.5 room. Take the
absolute difference in Pillow L between picture and room, weighted
by the reduced coverage. At 48 px the median of this quantity
across the twelve pairs rises from 51.36 to 62.30 levels. All twelve
increase. The framing, room and filter all contribute. To isolate
the foil, omit only `halo.paint`. Adding it back decreases this
quantity in 74 of the 93 views from the matrix, pairs and heroes.
The median change is −0.012 levels. The largest loss at this width
is 3.40 in [row nine](../assets/reviews/aureole/matrix-2.jpg) at
full moisture. A bright line near one leaf can still matter more
to the eye than this whole-body mean suggests.

The human review should include the bare first step, the hardest
overlaps and the oldest guest alongside the full bloom. In particular,
judge the prominence of the gold on bare wood, how much separation
the highest rootless forms can support, and whether the 85% camera
leaves enough room for both the passenger and the reflection. The
portrait has no text or data overlay. English captions, gain controls
and enlarged crops are confined to the review plates.

### Evidence files

[The manifest](../assets/reviews/aureole/manifest.csv) has one row
per exposure. It records the body identity, recipe, effective inputs,
main and guest counts, phase, projection, key, dimensions, byte count,
PNG and decoded RGB digests. `file` names a file in the optional full
export. `retained_png` identifies the selected originals kept here.
Some controls share an input or a PNG. The totals count observations,
not unique plants. Simulated lives and direct constructions are marked
in `origin`. A blank phase is outside the grown seasonal projection.

* [Signatures](../assets/reviews/aureole/signatures.csv) join by
  hexadecimal seed. [Lineage](../assets/reviews/aureole/lineage.csv)
  distinguishes successor pairs and constructed single-field changes.
* [Diagnostics](../assets/reviews/aureole/diagnostics.csv) join by
  file. They include actual mask extents, camera, sources and mirror
  checks. The [neutral controls](../assets/reviews/aureole/neutral.csv)
  and [seed ledger](../assets/reviews/aureole/firstlight.csv) preserve
  the two earlier optical contracts.
* [Plate checksums](../assets/reviews/aureole/plates.csv) index only
  the review images stored alongside the tables. The contact sheets
  use a built-in review font. JPEG sheets illustrate composition.
  For equality use the full production PNGs or their hashes.

## Cost model

Let N count all host and guest nodes, K the actual marks, S the
geometric samples, P the working raster area and A the sum of local
raster areas processed, including overlaps and intermediate work.
Amax is the largest simultaneous local footprint. Treat sampling,
the number of filters and the sizes of their kernels as fixed.

* Analysis, fitting, branch assembly and the reverse optical pass
  each do linear graph work. The envelope uses extrema already known
  at projection. Mark geometry adds O(K + S), depth order O(K log K).
  The separate streamed body hash takes O(N) with bounded records.
  The closed view and its key need no grown analysis.
* Raster work follows the local organs. The new coverage write costs
  O(A) across the same patches, including areas where the alpha
  eventually hides everything behind a leaf. Cost also depends on
  the edges crossing each scanline in Pillow's polygon rasterizer.
  A small N alone gives a poor limit on either quantity.
* Gold, particles, sky, scatter, eight rims, both reflection
  components, the camera and PNG processing use a constant number
  of passes on bounded rectangles. They add O(P) work at this
  detail budget. No such pass is nested inside a loop over nodes.
  Once `capture` returns, no scene effect needs access to a node.
* The practical total is O(N + K log K + S + A + P), subject to the
  scan-conversion qualification above. Peak working space scales
  as O(N + K + S + Amax + P) plus the output bytes. During a public
  skip the identity and panel may still require O(N) work.

### Storage and reuse

On this Pillow build an RGB pixel normally occupies four internal
bytes, an L pixel one. The following are **pixel storage estimates**
before allocator, Python and row overhead. Their lifetimes differ.

| Private to a draw | Approximate size |
| --- | ---: |
| M, V and A at 960 × 1200 | 4.39 + 4.39 + 1.10 MiB |
| Full transfer, worst case before cropping | 3 × 4.39 MiB |
| Each 240 × 300 diffusion field | 0.27 MiB |
| One full 480 × 600 room or diffuse field | 1.10 MiB |
| Gold mask at 1440 × 1464 | 2.01 MiB |
| Ripple mask at 1440 × 432 | 0.59 MiB |
| Each 480 × 92 RGB strip | 0.17 MiB |
| Each packed displacement buffer | 129.4 KiB |

The input and output buffers of a filter can coexist, as can the
source plate, a temporary white plate and the cropped transfer.
The painter releases anatomical arrays and patch temporaries before
decorating the room. Gold and water do not retain each other's
supersampled masks. The two workers can share a frozen plant, but
each needs its own rasters. The [review](../scripts/aureole_review.py)
intentionally retains extra planes to inspect them and runs separately.

`atmosphere._sky` lazily admits only the four validated phases used
by `room`. It retains at most four 480 × 600 RGB masters, about
4.39 MiB in total. `room` gives the worker a writable copy.
Two simultaneous cold calls can briefly build the same phase twice.
The cache key has no seed, camera or guild. A new process rebuilds
the masters, with no expiry or persistent data to migrate. Changing
the visual function requires revisiting the projection domain.

The grain sheet, single radial field, three small dust masks, two
fixed water washes and RGB attenuation table are private read-only
inputs. The foil takes a crop and the water reads the washes as masks.
The only other reusable geometry is a fixed table of angular samples
for each curve family. Per-seed geometry, colour washes, rays, patches
and living sources die with the draw. No extra storage of complete
portraits sits beside Clearwater's bounded byte cache.

## Measured cost

**Review required.** The dense crown exceeds the 350 ms aim. Its cold
p95 is 397.2 ms across ten blocks and is sensitive to the sampling
window. Mixed delivery is slightly over 2.40 s. A private request
can wait over 10 ms to start under load. Review the tails as well
as the medians. These findings need a maintainer decision before
acceptance.

All arrows compare **new measurements** of the
[1.4 merge](https://github.com/timur-manjosov/epiphyte/commit/67d4e7eceb01ef2ad87b01fcdf558f7028679e6f)
with 1.5, in that order. Times are milliseconds unless marked
otherwise. The earlier [Lumenflow measurements](LUMENFLOW.md) on
another session included a 303.21 dense p95 in a longer series,
232.2 KiB grown p95, 5.94 maximum workload p95 for loop delay, 6.82
private defer p95 and 2.36 seconds across seven mixed run medians.
The dense 300 ms goal and individual stalls were already open.
The 350 ms target here leaves the earlier goal in place.

### Method

Linux 6.18.64 x86-64 on KVM, AMD EPYC 9V74, five visible CPUs and
a quota equivalent to four cores. CPython 3.11.18, Pillow 12.3.0,
zlib 1.3.1, discord.py 2.7.1. The VM has no dedicated cores.
Workload and scheduler variation matter, particularly at high ranks.
Use the sample at rank ceil(0.95 n) for p95 and similarly for p99
in the main tables. At n=48 that p95 is the third largest sample.
At n=24 it is the second largest. The bands are development targets,
without any statistical or production guarantee.

[Separate interpreters](../bench/aureole_cost.py) import each tree's
own painter, inputs and graph code. A common harness checks input
identity. A cold draw includes the normal 480 × 600 lossless PNG,
starting with an empty sky and material tables. Loading the process,
constructing the synthetic body, a reference draw to initialize the
codecs, comparison with that draw and key construction are outside
that timer. The order alternates AB, BA for cold draws. Then each
worker does a block of direct draws with warm component tables.
These bypass the byte cache. A separate timer covers the semantic
key. Each result must match its own reference bytes and key.

The main block uses `67e54f8`. The second series uses `8ebf2f5`,
which also corrects the separate native-resolution study described
below. The production grid stays at 2× and the same sky is cleared
by the cold driver. Matching bodies, keys and PNG digests within
an edition are required before pooling. A short focused test overlapped
part of the first 1,449-node series. Both the original data and a
full independent repeat are included. Historical controls, diagnostic
runs and discarded design experiments stay separate.

### Serial portraits

First block, 48 cold pairs per row. The dense row (¹) is the
160-blade crown. Guest counts are in addition to the host counts.

| Host + guest | 1.4 min / median / p95 / max | 1.5 min / median / p95 / max | Δ p95 | Aim / review | KiB 1.4 → 1.5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 91.6 / 109.6 / 166.6 / 192.1 | 75.5 / 100.1 / 180.2 / 217.0 | +13.6 | 220 / 350 | 139.4 → 202.1 |
| 218¹ | 215.6 / 265.8 / 360.8 / 411.4 | 215.8 / 280.3 / 352.4 / 391.7 | −8.4 | 350 / 400 | 232.2 → 276.7 |
| 236 | 149.2 / 188.8 / 273.2 / 331.3 | 157.5 / 199.8 / 257.8 / 384.1 | −15.3 | 300 / 400 | 191.1 → 240.4 |
| 1,449 | 190.2 / 251.8 / 372.7 / 480.5 | 202.3 / 269.3 / 350.3 / 538.4 | −22.4 | 400 / 550 | 166.0 → 223.0 |
| 4,112 | 239.4 / 313.4 / 467.0 / 500.5 | 259.6 / 323.6 / 432.8 / 518.3 | −34.2 | 500 / 700 | 153.6 → 213.8 |
| 11,926 + 266 | 338.1 / 421.7 / 544.6 / 729.1 | 338.9 / 419.9 / 560.9 / 577.5 | +16.3 | 700 / 1000 | 166.2 → 221.6 |
| 37,762 + 3,563 | 482.8 / 663.7 / 880.3 / 1092.2 | 515.4 / 663.6 / 902.7 / 950.6 | +22.4 | 1000 / 1500 | 164.0 → 222.8 |
| 71,472 + 8,260 | 712.6 / 903.1 / 1060.2 / 1161.0 | 705.7 / 882.2 / 1057.8 / 1116.3 | −2.4 | 1500 / 2000 | 147.2 → 211.2 |

A second block repeated all eight sizes. The first p95 pair below
is that block alone. The following distributions pool both.

| Case | Pairs | Last p95 | All 1.4 min / median / p95 / max | All 1.5 min / median / p95 / max | Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| first | 96 | 145.5 → 139.0 | 85.9 / 108.0 / 162.8 / 192.1 | 75.4 / 97.7 / 157.1 / 217.0 | −5.6 |
| dense | 96 | 309.4 → 368.0 | 182.1 / 263.6 / 326.6 / 411.4 | 192.0 / 278.1 / 360.6 / 406.0 | +34.0 |
| 236 | 96 | 240.4 → 225.2 | 135.0 / 180.5 / 255.0 / 331.3 | 143.8 / 194.2 / 252.9 / 384.1 | −2.0 |
| 1449 | 96 | 270.9 → 286.1 | 182.2 / 238.5 / 367.0 / 480.5 | 167.7 / 242.9 / 325.3 / 538.4 | −41.7 |
| 4112 | 96 | 292.6 → 334.9 | 202.5 / 273.2 / 420.1 / 500.5 | 201.2 / 273.2 / 403.5 / 518.3 | −16.6 |
| 11926 | 96 | 538.1 → 576.9 | 304.2 / 421.7 / 544.6 / 729.1 | 299.9 / 415.5 / 575.5 / 627.8 | +30.9 |
| 37762 | 96 | 617.8 → 696.7 | 453.5 / 580.7 / 838.7 / 1092.2 | 473.9 / 598.1 / 823.8 / 950.6 | −14.9 |
| 71472 | 96 | 874.3 → 875.1 | 677.5 / 804.4 / 1049.4 / 1161.0 | 643.8 / 801.1 / 1029.5 / 1116.3 | −19.9 |

Seven of eight cold p95s meet their aims in both blocks and pooled.
Only the dense case misses, at 360.6 combined against 350. All eight
combined cold p95s are below review limits. On a 71,472-node host
with 8,260 guest nodes the current median / p95 are 801.1 / 1,029.5.
The separate key there costs 78.0 / 114.3 even if a confirmed
attachment later avoids the render.

Warm blocks follow one another. Machine speed can move enough to
outweigh component reuse. For dense in these two blocks warm p95
was 359.3 → **411.1**, above 400. See the longer series below.

<details>
<summary>Warm draws and cold CPU and fingerprint times, both blocks</summary>

| Case | Warm 1.4 min / median / p95 / max | Warm 1.5 min / median / p95 / max | Cold CPU median | Key median | Key p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| first | 67.9 / 79.3 / 98.7 / 115.1 | 61.0 / 78.5 / 133.8 / 174.2 | 108.0 → 97.6 | 0.192 → 0.176 | 0.443 → 0.388 |
| dense | 192.7 / 269.9 / 359.3 / 705.1 | 193.0 / 268.6 / 411.1 / 594.7 | 263.4 → 278.1 | 0.351 → 0.337 | 1.409 → 0.956 |
| 236 | 116.3 / 151.7 / 205.2 / 359.2 | 138.2 / 187.2 / 266.1 / 424.0 | 179.4 → 194.2 | 0.325 → 0.344 | 0.712 → 0.944 |
| 1449 | 160.2 / 199.4 / 337.2 / 574.8 | 163.9 / 209.0 / 291.7 / 338.1 | 237.9 → 242.6 | 1.351 → 1.460 | 2.732 → 2.726 |
| 4112 | 189.9 / 241.8 / 373.3 / 486.5 | 193.4 / 249.8 / 351.5 / 520.0 | 271.5 → 271.2 | 3.651 → 3.599 | 7.782 → 7.696 |
| 11926 | 319.1 / 397.0 / 520.9 / 623.5 | 310.1 / 388.5 / 534.4 / 576.0 | 412.5 → 407.8 | 12.009 → 11.713 | 21.751 → 20.984 |
| 37762 | 412.9 / 555.2 / 713.7 / 806.1 | 439.7 / 616.6 / 847.0 / 958.8 | 556.3 → 577.0 | 38.440 → 41.062 | 69.124 → 62.130 |
| 71472 | 579.6 / 790.7 / 1015.4 / 1178.4 | 564.8 / 776.1 / 959.3 / 1038.7 | 775.0 → 765.0 | 78.198 → 77.959 | 114.927 → 114.329 |

</details>

### Dense 218-node crown

The larger experiment keeps all blocks, including the noisy first
192 pairs. The size blocks in the preceding tables also contribute
once each. The two threshold columns count individual cold draws.
The median of the within-pair differences can differ from a difference
of medians. Warm p95 comes from separate blocks with retained tables.

| Block | Pairs | 1.4 median / p95 / max | 1.5 median / p95 / max | Paired Δ median | >350 | >400 | Warm p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense | 192 | 273.9 / 410.3 / 661.2 | 291.8 / 466.4 / 930.0 | +11.4 | 28 → 33 | 14 → 17 | 324.7 → 340.3 |
| size | 48 | 265.8 / 360.8 / 411.4 | 280.3 / 352.4 / 391.7 | +4.4 | 3 → 4 | 1 → 0 | 389.0 → 428.8 |
| dense1 | 48 | 250.4 / 339.2 / 544.5 | 262.9 / 326.2 / 437.9 | +6.2 | 2 → 1 | 1 → 1 | 308.3 → 325.9 |
| dense2 | 48 | 270.5 / 346.2 / 380.2 | 269.4 / 384.7 / 409.6 | +12.7 | 1 → 6 | 0 → 1 | 295.1 → 336.4 |
| dense3 | 48 | 267.7 / 344.4 / 411.4 | 276.9 / 385.8 / 420.1 | +14.3 | 2 → 4 | 1 → 1 | 373.3 → 434.7 |
| dense4 | 48 | 271.3 / 382.8 / 394.1 | 282.2 / 352.8 / 365.7 | +12.7 | 5 → 3 | 0 → 0 | 283.0 → 370.6 |
| dense5 | 48 | 289.3 / 377.4 / 497.6 | 297.2 / 429.2 / 446.8 | +17.4 | 6 → 10 | 2 → 4 | 343.8 → 318.5 |
| dense6 | 48 | 257.6 / 354.4 / 381.4 | 268.3 / 388.8 / 592.8 | +13.3 | 3 → 5 | 0 → 2 | 296.2 → 328.7 |
| dense7 | 48 | 252.9 / 324.4 / 506.7 | 274.8 / 382.4 / 496.5 | +20.2 | 1 → 6 | 1 → 2 | 313.8 → 314.3 |
| 8ebf2f5-size | 48 | 253.5 / 309.4 / 326.6 | 274.8 / 368.0 / 406.0 | +27.8 | 0 → 5 | 0 → 1 | 318.1 → 301.8 |
| Pooled | 624 | 268.2 / 372.8 / 661.2 | 282.9 / 397.2 / 930.0 | +13.6 | 51 → 77 | 20 → 29 | 333.6 → 363.9 |
| Later only | 432 | 266.0 / 352.8 / 544.5 | 278.9 / 375.8 / 592.8 | +14.4 | 23 → 44 | 6 → 12 | 335.7 → 374.1 |

Across 624 pairs, p95 rose by 24.4 ms or 6.54%, reaching **397.2**.
Both editions miss 350. The margin below 400 is small. The first
block exceeds 400 for both editions, `dense5` for Aureole alone.
20 → 29 individual draws exceeded 400. 163 → 213 exceeded the earlier
300 ms aim, still open for Lucent. Even the later 432 pairs alone
give 352.8 → 375.8.

395 of the 624 pairs took longer on 1.5. The median paired increase
was 13.6 ms, 18.5 when 1.4 went first and 7.2 when 1.5 went first.
The warm p95 across all blocks was 333.6 → 363.9. Cold p99 reached
490.1 → 537.0, and cold process CPU p95 went from 370.2 to 393.2.
The 930.0 ms maximum used about 868.1 ms of CPU. Scheduling delay
alone cannot explain it. There is substantial work on the leaf
surfaces in the separate profiles. The exact division of time
during that one outlier is unknown.

### State, voice and light

First 48 cold pairs per input. The table gives host nodes, moisture m,
voice v and where applicable quarter q. `voice5` is 5/6, giving
4/9 spread. `phase0` to `phase3` use the same flowering plant
as `bloom`. The earlier renderer receives the same non-calendar
inputs four times.

| Case | Host · m · v | 1.4 min / median / p95 / max | 1.5 min / median / p95 / max | Δ p95 | KiB 1.4 → 1.5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| dry | 1449 · 0.00 · 0 | 112.1 / 169.5 / 249.6 / 274.9 | 132.1 / 178.7 / 251.9 / 333.4 | +2.2 | 119.3 → 190.4 |
| middle | 1449 · 0.40 · 0 | 178.0 / 260.7 / 396.2 / 619.4 | 180.8 / 256.3 / 402.6 / 557.4 | +6.4 | 149.9 → 212.3 |
| wet | 1449 · 1.00 · 0 | 203.6 / 262.9 / 360.0 / 416.0 | 229.4 / 271.4 / 348.5 / 372.0 | −11.5 | 177.2 → 229.6 |
| voice0 | 2970 · 0.75 · 0 | 208.9 / 249.0 / 331.1 / 418.5 | 206.4 / 255.5 / 328.1 / 340.3 | −3.0 | 167.1 → 224.6 |
| voice5 | 2970 · 0.75 · 0.833 | 198.9 / 279.5 / 386.3 / 542.7 | 239.2 / 300.3 / 398.2 / 459.9 | +11.8 | 171.0 → 227.0 |
| voice6 | 2970 · 0.75 · 1 | 207.2 / 275.4 / 389.1 / 490.6 | 200.4 / 287.9 / 391.7 / 700.8 | +2.6 | 180.1 → 232.0 |
| scar | 524 · 0.81 · 0 | 113.5 / 131.4 / 161.5 / 227.1 | 96.8 / 125.2 / 158.0 / 176.8 | −3.5 | 132.6 → 205.4 |
| bloom | 1449 · 0.86 · 0 | 178.2 / 242.2 / 324.9 / 374.0 | 194.6 / 249.8 / 322.0 / 349.4 | −2.9 | 172.2 → 226.7 |
| fruit | 2092 · 0.72 · 0 | 164.8 / 241.3 / 294.7 / 327.0 | 172.7 / 242.4 / 316.6 / 437.0 | +21.9 | 164.0 → 222.2 |
| tipless | 265 · 0.80 · 1 | 100.2 / 121.5 / 176.4 / 211.7 | 94.3 / 123.1 / 145.2 / 153.1 | −31.3 | 146.0 → 201.4 |
| dead | 265 · 0.80 · 1 | 79.8 / 99.4 / 118.0 / 156.2 | 95.9 / 118.1 / 150.4 / 172.3 | +32.5 | 142.9 → 198.8 |
| seed00 | 1 · 0.00 · 0 | 120.1 / 152.3 / 204.3 / 230.5 | 116.0 / 150.9 / 185.8 / 213.2 | −18.5 | 263.4 → 263.4 |
| seed40 | 1 · 0.40 · 0 | 120.9 / 147.7 / 215.9 / 239.1 | 118.3 / 149.2 / 179.0 / 202.9 | −36.9 | 268.9 → 268.9 |
| seed75 | 1 · 0.75 · 0 | 117.5 / 153.9 / 191.8 / 279.4 | 120.4 / 146.2 / 203.7 / 238.1 | +11.9 | 270.0 → 270.0 |
| seed100 | 1 · 1.00 · 0 | 117.7 / 148.1 / 211.1 / 228.9 | 114.8 / 140.9 / 206.3 / 218.8 | −4.8 | 270.4 → 270.4 |
| phase0 | 1449 · 0.86 · 0 · q0 | 208.4 / 248.7 / 326.8 / 367.9 | 191.2 / 241.2 / 328.4 / 362.2 | +1.7 | 172.2 → 226.7 |
| phase1 | 1449 · 0.86 · 0 · q1 | 201.3 / 251.3 / 444.1 / 836.9 | 207.2 / 267.6 / 398.8 / 478.9 | −45.3 | 172.2 → 226.0 |
| phase2 | 1449 · 0.86 · 0 · q2 | 213.4 / 256.1 / 381.2 / 549.7 | 193.3 / 264.3 / 377.7 / 608.2 | −3.5 | 172.2 → 226.8 |
| phase3 | 1449 · 0.86 · 0 · q3 | 191.8 / 234.7 / 312.1 / 359.2 | 199.5 / 246.9 / 289.4 / 320.3 | −22.7 | 172.2 → 225.0 |

The 1,449-node `middle` case went above 400 in the first block
and the flowering case in the repeat (436.2). Their pooled p95s
are 377.3 and 394.4. The dead body increases from 122.8 to 150.4.
1.4 could finish an unlit body by resizing the surface alone.
Gold and the material reflection still need work in 1.5. At the
three voice levels on another body, medians reached 244.5, 259.4
and 270.2. The maximum voice example had one 700.8 ms cold draw,
with a pooled p95 of 371.6.

The quarter repeats require four distinct 1.5 portraits and one
identical 1.4 portrait, stable within each group. Pooled new p95s
range from 303.9 to 371.7. The slowest 1.5 quarter sample was 608.2.
Run-to-run drift also moves timings for identical 1.4 bytes.

The four closed cases span 143.1–161.7 → 141.3–157.8 in pooled
medians. Median key times lie between 0.069 and 0.075 across both
editions. The upper tail of such a short measurement is sensitive
to interruptions. No grown exposure runs for a seed.

<details>
<summary>Second block and pooled values, including four unchanged seed paths</summary>

| Case | Pairs | Last p95 | All 1.4 min / median / p95 / max | All 1.5 min / median / p95 / max | Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| dry | 96 | 201.6 → 201.0 | 107.5 / 150.9 / 231.1 / 274.9 | 113.7 / 156.4 / 230.8 / 333.4 | −0.3 |
| middle | 96 | 323.8 → 319.6 | 174.9 / 248.2 / 379.2 / 619.4 | 177.3 / 246.8 / 377.3 / 557.4 | −2.0 |
| wet | 96 | 355.0 → 346.9 | 203.6 / 260.9 / 360.0 / 416.0 | 213.5 / 265.2 / 348.5 / 481.8 | −11.5 |
| voice0 | 96 | 323.8 → 306.6 | 180.2 / 242.8 / 331.1 / 418.5 | 170.0 / 244.5 / 328.1 / 361.9 | −3.0 |
| voice5 | 96 | 294.3 → 282.6 | 196.8 / 260.5 / 373.4 / 542.7 | 184.9 / 259.4 / 393.9 / 459.9 | +20.5 |
| voice6 | 96 | 326.7 → 318.2 | 202.9 / 264.1 / 389.1 / 490.6 | 200.4 / 270.2 / 371.6 / 700.8 | −17.5 |
| scar | 96 | 196.8 → 217.1 | 113.5 / 144.9 / 195.7 / 235.5 | 96.8 / 137.4 / 192.3 / 226.9 | −3.4 |
| bloom | 96 | 361.9 → 436.2 | 178.2 / 250.0 / 361.4 / 374.3 | 178.3 / 262.1 / 394.4 / 476.8 | +33.0 |
| fruit | 96 | 367.3 → 367.5 | 164.8 / 244.2 / 328.5 / 515.0 | 172.7 / 242.6 / 362.6 / 453.0 | +34.1 |
| tipless | 96 | 163.0 → 166.9 | 99.1 / 120.7 / 170.2 / 211.7 | 94.3 / 123.7 / 154.9 / 185.7 | −15.3 |
| dead | 96 | 124.8 → 144.0 | 76.1 / 101.2 / 122.8 / 168.7 | 95.9 / 118.6 / 150.4 / 183.0 | +27.6 |
| seed00 | 96 | 218.4 → 205.3 | 120.1 / 156.1 / 218.4 / 230.5 | 116.0 / 156.0 / 202.3 / 240.0 | −16.1 |
| seed40 | 96 | 209.9 → 219.3 | 120.9 / 157.5 / 214.0 / 251.8 | 118.3 / 157.8 / 212.3 / 310.7 | −1.8 |
| seed75 | 96 | 242.3 → 222.9 | 117.5 / 161.7 / 227.8 / 279.4 | 120.4 / 157.3 / 217.7 / 238.1 | −10.1 |
| seed100 | 96 | 168.2 → 165.3 | 117.7 / 143.1 / 195.5 / 228.9 | 114.8 / 141.3 / 185.4 / 218.8 | −10.2 |
| phase0 | 96 | 299.3 → 300.8 | 175.7 / 240.4 / 319.5 / 367.9 | 191.2 / 240.9 / 303.9 / 368.5 | −15.6 |
| phase1 | 96 | 290.9 → 274.4 | 201.3 / 242.6 / 344.7 / 836.9 | 207.2 / 252.0 / 371.7 / 478.9 | +27.0 |
| phase2 | 96 | 289.0 → 318.6 | 178.7 / 237.3 / 346.8 / 549.7 | 182.9 / 247.0 / 363.1 / 608.2 | +16.3 |
| phase3 | 96 | 345.5 → 348.2 | 191.8 / 249.9 / 345.5 / 411.5 | 199.5 / 258.4 / 320.3 / 369.9 | −25.2 |

| Case | Warm 1.4 min / median / p95 / max | Warm 1.5 min / median / p95 / max | Cold CPU median | Key median | Key p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| dry | 97.4 / 135.9 / 205.4 / 253.8 | 124.0 / 155.6 / 214.6 / 343.3 | 150.6 → 155.4 | 1.310 → 1.354 | 4.660 → 3.265 |
| middle | 147.2 / 195.2 / 288.7 / 351.5 | 152.3 / 224.9 / 359.2 / 448.3 | 247.7 → 245.8 | 1.516 → 1.531 | 4.185 → 3.584 |
| wet | 191.6 / 214.1 / 265.6 / 371.1 | 190.0 / 251.4 / 332.4 / 439.1 | 260.7 → 263.9 | 1.389 → 1.496 | 3.066 → 3.236 |
| voice0 | 170.6 / 218.8 / 295.9 / 413.9 | 175.4 / 222.9 / 305.1 / 315.5 | 242.2 → 243.4 | 2.634 → 2.690 | 4.536 → 5.516 |
| voice5 | 181.4 / 228.7 / 376.4 / 498.2 | 182.2 / 248.4 / 325.1 / 363.5 | 259.0 → 258.8 | 2.621 → 2.604 | 4.434 → 5.444 |
| voice6 | 177.6 / 217.2 / 276.5 / 316.0 | 178.9 / 248.2 / 322.0 / 424.7 | 262.3 → 269.6 | 2.719 → 2.777 | 5.218 → 7.409 |
| scar | 94.0 / 126.1 / 168.0 / 184.4 | 86.9 / 129.4 / 177.2 / 231.8 | 144.9 → 137.4 | 0.656 → 0.658 | 1.787 → 1.714 |
| bloom | 169.0 / 241.6 / 330.3 / 457.8 | 198.8 / 251.4 / 380.8 / 564.5 | 249.2 → 261.8 | 1.275 → 1.384 | 2.314 → 2.803 |
| fruit | 156.7 / 228.7 / 296.9 / 431.3 | 168.3 / 227.1 / 316.9 / 348.1 | 243.5 → 241.4 | 1.839 → 1.900 | 4.737 → 3.713 |
| tipless | 86.9 / 109.9 / 150.7 / 266.0 | 98.7 / 126.6 / 188.6 / 258.8 | 120.8 → 123.7 | 0.358 → 0.354 | 0.999 → 1.129 |
| dead | 61.2 / 84.1 / 111.1 / 167.8 | 95.1 / 114.7 / 148.0 / 266.8 | 101.2 → 118.4 | 0.387 → 0.377 | 0.921 → 0.950 |
| seed00 | 123.3 / 160.7 / 199.4 / 265.2 | 120.6 / 156.1 / 200.7 / 236.9 | 156.1 → 156.0 | 0.072 → 0.071 | 0.329 → 0.474 |
| seed40 | 129.4 / 161.4 / 203.4 / 281.6 | 114.4 / 144.2 / 229.4 / 264.3 | 157.5 → 157.8 | 0.072 → 0.072 | 0.194 → 0.169 |
| seed75 | 122.5 / 151.9 / 245.9 / 318.7 | 123.2 / 152.7 / 213.8 / 277.6 | 161.7 → 157.3 | 0.074 → 0.074 | 0.265 → 0.194 |
| seed100 | 125.1 / 150.8 / 224.0 / 276.8 | 119.0 / 149.8 / 188.0 / 223.9 | 143.1 → 141.3 | 0.071 → 0.069 | 0.155 → 0.162 |
| phase0 | 184.9 / 230.1 / 285.5 / 370.4 | 187.5 / 223.9 / 288.5 / 332.7 | 239.2 → 240.5 | 1.364 → 1.275 | 3.120 → 2.136 |
| phase1 | 173.5 / 228.7 / 312.3 / 417.7 | 172.3 / 226.3 / 320.9 / 383.4 | 241.6 → 251.6 | 1.329 → 1.319 | 3.000 → 3.659 |
| phase2 | 187.6 / 234.8 / 319.0 / 335.8 | 193.5 / 245.3 / 324.4 / 360.0 | 236.8 → 246.6 | 1.288 → 1.267 | 3.246 → 2.975 |
| phase3 | 166.5 / 223.5 / 287.6 / 367.3 | 181.0 / 242.3 / 281.3 / 319.6 | 248.1 → 256.9 | 1.424 → 1.341 | 3.138 → 2.813 |

</details>

### Scene cost

These are separate instrumented runs of 24 cold portraits per case
and edition. Inner timed regions are deducted from the outer one.
The wrappers still have their own cost. For a group, sum the times
within each draw before taking statistics. Adding medians across a
row would give a different quantity.

* The first group covers the sky, dust, halo geometry and raster,
  ripples, mirror projection and water blend.
* The second adds working surfaces, coverage, crop and transfer.
  Both columns give median / p95 / max.
* The full scene comparison adds scatter and final assembly to the
  above. For 1.4 this includes the old backdrop and finish. Anatomy,
  tissue, PNG encoding and key generation remain separate.
* Deposits and local pixels count the real material patches and
  their summed area including overlaps.

| Case | Room and water | Plus separation | Whole scene median | Δ median | Patches | Patch pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| first | 30.0 / 51.5 / 52.9 | 41.1 / 65.9 / 82.9 | 75.7 → 57.2 | −18.6 | 6 | 332967 |
| dense | 28.4 / 35.7 / 36.6 | 47.3 / 62.4 / 72.7 | 62.0 → 70.3 | +8.3 | 188 | 1881870 |
| voice6 | 26.1 / 43.8 / 51.7 | 45.6 / 68.0 / 69.0 | 63.4 → 69.9 | +6.5 | 175 | 1006109 |
| scar | 29.2 / 36.7 / 68.3 | 40.0 / 50.6 / 80.3 | 63.7 → 56.2 | −7.5 | 117 | 422953 |
| bloom | 26.8 / 30.5 / 32.9 | 45.3 / 52.4 / 52.9 | 67.5 → 66.0 | −1.5 | 177 | 1125279 |
| 11926 | 29.4 / 50.7 / 55.2 | 50.3 / 70.4 / 73.0 | 60.5 → 73.4 | +12.9 | 263 | 930537 |
| 71472 | 27.0 / 35.2 / 37.0 | 42.9 / 57.7 / 75.0 | 84.7 → 61.8 | −22.9 | 318 | 765484 |

The room alone costs 26.1–30.0 at the median. Including isolation
brings this to 40.0–50.3, reaching the upper end of the approximate
30–50 ms allowance at 11,926 host nodes. Comparing the
complete scene gives median differences from −22.9 to +12.9. The
new operations take the place of some old ones. A faster individual
result includes timing variance. Each draw registered one anatomical
analysis, one projection and the same branch and organ work on both
sides. There was one source graph per actual body and one reflection
for the whole 1.5 exposure. No second anatomical pass feeds the pool.

<details>
<summary>Median exclusive time by stage, both editions</summary>

| Stage | first | dense | voice6 | scar | bloom | 11926 | 71472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Graph analysis | 0.02 → 0.02 | 0.16 → 0.17 | 2.84 → 2.71 | 0.45 → 0.48 | 1.74 → 1.51 | 14.28 → 15.67 | 127.32 → 102.14 |
| Projection | 0.03 → 0.04 | 0.23 → 0.27 | 4.14 → 3.98 | 0.55 → 0.65 | 2.11 → 1.94 | 19.39 → 21.32 | 186.96 → 146.35 |
| Branch runs | 0.01 → 0.01 | 0.31 → 0.29 | 2.92 → 2.79 | 0.81 → 0.85 | 1.72 → 1.52 | 14.11 → 15.03 | 130.72 → 104.56 |
| Marks and depth order | 0.04 → 0.04 | 0.39 → 0.44 | 0.44 → 0.41 | 0.17 → 0.17 | 0.48 → 0.48 | 0.97 → 1.01 | 1.70 → 1.39 |
| Blade geometry | 0.11 → 0.14 | 3.09 → 3.22 | 1.06 → 1.12 | 0.13 → 0.14 | 2.13 → 1.70 | 1.42 → 1.44 | 1.55 → 1.38 |
| Optical graph | 0.04 → 0.03 | 0.16 → 0.15 | 2.25 → 1.99 | 0.36 → 0.29 | 1.04 → 0.95 | 9.54 → 10.85 | 84.71 → 81.99 |
| Root geometry | 0.00 → 0.00 | 0.00 → 0.00 | 0.33 → 0.34 | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 |
| Root material and source | 0.00 → 0.00 | 0.00 → 0.00 | 2.72 → 2.49 | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 | 0.01 → 0.01 |
| Bark and silver | 2.38 → 2.18 | 29.04 → 32.37 | 56.40 → 51.84 | 28.89 → 29.52 | 67.37 → 55.96 | 83.09 → 93.73 | 107.43 → 83.14 |
| Sections | 0.18 → 0.22 | 4.95 → 4.98 | 24.69 → 25.54 | 9.17 → 9.21 | 27.49 → 24.84 | 62.70 → 70.56 | 84.20 → 67.13 |
| Vessels | 0.11 → 0.11 | 2.28 → 2.36 | 10.34 → 10.06 | 3.18 → 2.91 | 10.41 → 9.79 | 18.45 → 21.68 | 26.84 → 21.73 |
| Wood palette | 0.08 → 0.09 | 1.21 → 1.48 | 1.75 → 1.67 | 0.90 → 0.83 | 2.14 → 1.81 | 2.88 → 3.63 | 4.17 → 4.15 |
| Membrane | 10.77 → 11.03 | 36.82 → 40.38 | 17.16 → 16.70 | 8.20 → 8.17 | 25.32 → 21.01 | 18.25 → 21.97 | 22.42 → 18.40 |
| Mesh and affine | 7.35 → 6.76 | 40.10 → 42.17 | 9.15 → 8.75 | 1.35 → 1.34 | 14.19 → 12.92 | 10.29 → 11.68 | 12.41 → 9.69 |
| Shared veins | 1.52 → 1.35 | 10.02 → 10.44 | 2.42 → 2.15 | 0.33 → 0.34 | 3.58 → 3.63 | 2.82 → 3.34 | 3.31 → 2.52 |
| Vein sources | 0.84 → 0.97 | 7.39 → 7.94 | 2.08 → 1.93 | 0.26 → 0.26 | 3.34 → 3.16 | 2.44 → 3.02 | 2.76 → 2.19 |
| Leaf palette | 0.36 → 0.45 | 2.87 → 2.98 | 0.68 → 0.74 | 0.10 → 0.09 | 1.10 → 1.12 | 0.91 → 0.97 | 0.98 → 0.80 |
| Petals | – → – | – → – | – → – | – → – | 6.27 → 5.85 | – → – | – → – |
| Nectar | – → – | – → – | – → – | – → – | 0.52 → 0.50 | – → – | – → – |
| Seed heads | – → – | – → – | 1.03 → 1.02 | – → – | – → – | 1.99 → 2.34 | 1.51 → 1.20 |
| Surface paste | 1.80 → 1.77 | 12.06 → 13.62 | 7.14 → 6.91 | 3.80 → 3.55 | 9.73 → 8.79 | 7.85 → 9.15 | 8.71 → 7.06 |
| Visible source paste | 1.82 → 1.97 | 10.99 → 12.27 | 6.61 → 6.35 | 3.63 → 3.50 | 8.33 → 7.54 | 7.48 → 8.10 | 7.21 → 5.51 |
| Work planes | – → 3.45 | – → 3.07 | – → 3.01 | – → 2.93 | – → 3.48 | – → 3.39 | – → 3.19 |
| Coverage | – → 0.81 | – → 6.15 | – → 3.46 | – → 2.02 | – → 4.47 | – → 5.18 | – → 3.86 |
| Transfer | – → 4.94 | – → 9.40 | – → 10.21 | – → 4.69 | – → 8.33 | – → 7.47 | – → 6.80 |
| Isolation | – → 1.31 | – → 1.07 | – → 1.11 | – → 1.06 | – → 1.28 | – → 1.23 | – → 0.89 |
| Scattering | 13.83 → 8.33 | 11.45 → 9.68 | 12.20 → 9.68 | 13.12 → 7.69 | 12.79 → 9.64 | 11.25 → 9.34 | 13.56 → 8.47 |
| Old sky | 19.88 → – | 16.38 → – | 17.85 → – | 19.28 → – | 18.12 → – | 16.77 → – | 34.46 → – |
| Atmosphere | – → 7.38 | – → 6.54 | – → 7.31 | – → 6.56 | – → 6.55 | – → 6.94 | – → 6.90 |
| Motes | – → 0.28 | – → 0.29 | – → 0.26 | – → 0.29 | – → 0.25 | – → 0.28 | – → 0.27 |
| Halo geometry | – → 0.54 | – → 0.62 | – → 0.54 | – → 0.53 | – → 0.56 | – → 0.55 | – → 0.51 |
| Halo raster | – → 10.10 | – → 8.19 | – → 8.23 | – → 8.72 | – → 7.92 | – → 9.18 | – → 8.26 |
| Rims and washes | – → 3.77 | – → 3.27 | – → 3.05 | – → 3.93 | – → 3.35 | – → 3.81 | – → 3.81 |
| Reflection | – → 5.85 | – → 6.38 | – → 6.03 | – → 5.56 | – → 6.49 | – → 6.80 | – → 6.20 |
| Mirror blend | – → 0.35 | – → 0.34 | – → 0.34 | – → 0.34 | – → 0.34 | – → 0.37 | – → 0.36 |
| Old finish | 37.76 → – | 32.41 → – | 30.20 → – | 30.54 → – | 33.02 → – | 29.94 → – | 37.27 → – |
| Final blend | – → 8.04 | – → 11.66 | – → 12.13 | – → 6.83 | – → 10.14 | – → 10.45 | – → 8.83 |
| PNG | 16.60 → 19.07 | 15.50 → 17.89 | 15.32 → 15.86 | 14.42 → 16.30 | 16.80 → 17.42 | 13.75 → 19.05 | 17.20 → 16.39 |
| Fingerprint | 0.18 → 0.25 | 0.33 → 0.27 | 2.49 → 2.38 | 0.67 → 0.69 | 1.55 → 1.39 | 10.14 → 11.49 | 95.08 → 73.32 |
| Other | 5.07 → 3.16 | 5.17 → 4.00 | 6.04 → 4.23 | 4.92 → 3.41 | 6.09 → 4.56 | 9.25 → 9.07 | 20.71 → 14.70 |

</details>

Membrane and leaf mesh work alone take about 40 and 42 in the
dense case. At the largest size the 1.5 medians for analysis,
projection, branch runs and optical graph work are roughly 102,
146, 105 and 82. The halo stays in single-digit milliseconds in
most cases. Work on the body remains the dominant expense.

### Changes during measurement

* Limit gold to the upper 488 rows and waves to their band. Build
  the broadest fields at one third of each axis. A 3× gold mask
  avoids the jagged close strokes at 2×. Moving to 4× cost more
  for little visible gain.
* Use a cropped screen and the actual support of both scatter
  filters. Compare against full diffusion at the original edges too.
  Use masked images for the white plate and washes. In 48 paired
  trials of focus and composition on prepared plates with warm sky,
  medians moved from 57.23 to 48.53 for first growth, 66.31 to
  62.62 for dense, 60.89 to 54.15 for 11,926 and 42.82 to 41.32
  for dry. Eighteen reference views and 84 generated fields at
  two scatter sizes preserved their pixels.
* Group highlights on three gold chords and two water chords,
  retaining every vertex. Sample stationary grain from a larger
  private sheet. Shift packed water rows and reuse fixed gain values.
  The highlights change, unlike the exact scatter and displacement
  optimizations. Inspect at full size and in thumbnails. Retain the
  single-pass Hamming transfer despite the cost of the second resize.
* Keep Pillow’s existing PNG encoding. A fixed Up predictor with
  distance-one matches gave the same 800 decoded RGB frames in a
  separate alternating trial, 16 pairs of the mixed workload below.
  It reduced the median sum of encoder CPU per changed round from
  248.19 to 123.01 ms for grown images. Only eight pairs improved
  overall. The median paired change of the render window was −1.52 ms.
  It added 609.18 KiB per median round and increased final byte cache
  occupancy from 6.88 to 7.99 MiB. A separate encoder with that cost
  is hard to justify.

### Alternatives on the same nine bodies

Each treatment ran separately with 24 cold draws, rotating the order
across cases. Values are median / p95 / max. The last columns give
actual file sizes and sampled extra RSS in Vellum / Undertow / Aureole
order. First, dense, scar and 11,926 have full voice. The others
have none. Compare the three [study sheets](#three-rooms). Their
PNG digests match the corresponding gallery records.

| Case | Vellum | Undertow | Aureole | PNG KiB V / U / A | Extra RSS MiB V / U / A |
| --- | ---: | ---: | ---: | ---: | ---: |
| first | 113.1 / 153.1 / 159.4 | 110.8 / 149.9 / 174.6 | 103.3 / 147.7 / 158.0 | 191.8 / 173.5 / 209.2 | 20.5 / 20.7 / 20.8 |
| dense | 312.2 / 432.6 / 566.6 | 290.9 / 379.9 / 389.3 | 320.8 / 411.2 / 414.2 | 248.7 / 241.9 / 281.9 | 25.9 / 25.8 / 26.1 |
| scar | 150.0 / 186.3 / 198.5 | 162.4 / 220.7 / 221.5 | 149.6 / 178.0 / 183.7 | 194.5 / 175.3 / 212.3 | 20.7 / 21.1 / 21.4 |
| bloom | 338.1 / 437.3 / 471.1 | 340.7 / 389.8 / 441.6 | 303.9 / 403.9 / 421.5 | 207.3 / 191.0 / 226.7 | 23.4 / 23.3 / 23.9 |
| tipless | 132.9 / 159.6 / 160.4 | 123.1 / 159.4 / 181.6 | 125.2 / 151.1 / 152.0 | 181.2 / 159.6 / 195.0 | 20.7 / 21.3 / 21.6 |
| dead | 111.5 / 154.3 / 170.7 | 99.8 / 137.2 / 145.3 | 125.5 / 175.4 / 232.1 | 180.4 / 158.8 / 193.2 | 21.2 / 21.2 / 21.4 |
| dry | 164.0 / 214.4 / 224.4 | 221.6 / 304.7 / 317.5 | 217.3 / 366.3 / 641.7 | 179.1 / 153.9 / 190.4 | 18.8 / 18.9 / 19.4 |
| 11926 | 426.2 / 578.7 / 601.6 | 453.1 / 695.0 / 723.9 | 401.5 / 508.5 / 614.5 | 208.3 / 190.8 / 228.6 | 27.1 / 27.2 / 27.4 |
| 71472 | 912.4 / 1105.1 / 1529.0 | 877.2 / 1052.3 / 1115.6 | 845.2 / 1180.6 / 1347.4 | 194.4 / 174.1 / 211.2 | 39.7 / 40.1 / 39.8 |

The largest body reaches about 40 MiB extra for all three rooms.
The dry and dense timings vary markedly. The separate dense study
with roots also crosses the p95 review level. The choice was based
on the visual balance and the cost of the individual operations.
These short blocks cannot establish a stable speed ranking.

### Output bytes

Unmodified PNGs from the actual [manifest](../assets/reviews/aureole/manifest.csv),
in KiB. Groups overlap. Repeated inputs are retained as individual
frames. JPEG contact sheets and diagnostic planes are excluded.

| Group | n | Min | Median | p95 | Max | Largest file |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Grown matrix | 72 | 162.5 | 209.5 | 246.4 | 251.1 | matrix-08-6.png |
| All Aureole | 762 | 162.5 | 241.1 | 269.1 | 287.7 | corner-500.png |
| Extreme alleles | 512 | 195.9 | 247.9 | 270.0 | 287.7 | corner-500.png |
| Seed matrix | 72 | 250.2 | 267.6 | 275.8 | 278.8 | seed-11-6-current.png |
| Selected portraits | 9 | 194.6 | 212.8 | 232.4 | 232.4 | hero-roots.png |
| Twelve 1.4 | 12 | 133.9 | 163.3 | 232.2 | 232.2 | pair-03-before.png |
| Same twelve 1.5 | 12 | 195.6 | 220.0 | 276.7 | 276.7 | pair-03-aureole.png |
| Life views incl. quarters | 56 | 193.7 | 228.5 | 272.0 | 272.0 | life-4-2-aureole.png |

The 72 grown matrix images reach **246.4 KiB p95** with a maximum
of 251.1. The largest of all 762 Aureole projections is 287.7 KiB.
Both fall within the 350 / 512 targets and the 500 / 768 review
limits. The direct twelve pairs rise from 163.3 to 220.0 median.
The 218-node crown rises from 232.2 to 276.7, the maximum on both
sides of those pairs. With twelve samples p95 is that maximum. Fine
gold, mist, waves and reflection replace quieter areas of the old
sky. Keep the 1 MiB cache item limit.

### Parallel work and memory

24 rounds per row. Two jobs use two wind states, the same resident
plant, precomputed distinct keys and a barrier in the actual render
cache. Each round starts with a fresh byte cache. Wall time includes
the trip through both workers and ends at the last result. These are
contention tests, separate from the single cold draws above.

The parent samples resident pages in `/proc/<pid>/statm` with a
2 ms polling timeout. Loaded includes interpreter, modules and plant.
Extra is the largest observed increase over that starting value.
The independent high-water change uses `ru_maxrss` before and after.
An earlier peak during body construction can hide later allocations.
Sampling can miss short spikes. The measurements include transient
rasters, the allocator, result bytes and other resident work.

| Host × jobs | 1.4 batch median / p95 / max | 1.5 batch median / p95 / max | Loaded MiB | Extra MiB | Δ HWM MiB | Lag p95 ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 370.5 / 462.8 / 492.0 | 371.5 / 644.3 / 755.3 | 25.5 → 26.8 | 25.1 → 26.1 | 23.3 → 24.5 | 1.23 |
| dense × 2 | 408.6 / 621.4 / 624.8 | 480.3 / 755.8 / 1254.5 | 25.5 → 26.8 | 45.5 → 50.1 | 42.7 → 48.5 | 1.42 |
| 37762 × 1 | 705.4 / 938.7 / 1051.3 | 661.2 / 953.8 / 1016.8 | 37.9 → 39.0 | 35.2 → 33.5 | 35.0 → 33.5 | 0.98 |
| 37762 × 2 | 1386.3 / 2277.6 / 2404.7 | 1437.2 / 1796.1 / 2535.1 | 37.9 → 39.0 | 64.7 → 65.6 | 64.5 → 65.3 | 0.83 |
| 71472 × 1 | 1069.4 / 1607.2 / 1611.1 | 1116.5 / 1439.4 / 1482.7 | 49.5 → 50.1 | 44.8 → 42.2 | 44.1 → 41.5 | 0.95 |
| 71472 × 2 | 2166.0 / 2498.3 / 2750.5 | 1966.5 / 2711.4 / 3266.7 | 49.5 → 50.1 | 83.4 → 80.6 | 82.9 → 80.0 | 0.93 |

<details>
<summary>Second independent 24-round series, same bodies, keys and PNGs</summary>

| Host × jobs | 1.4 batch median / p95 / max | 1.5 batch median / p95 / max | Loaded MiB | Extra MiB | Δ HWM MiB | Lag p95 ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 303.3 / 505.4 / 514.4 | 244.8 / 279.0 / 343.9 | 25.5 → 26.8 | 42.8 → 26.1 | 41.2 → 24.8 | 0.76 |
| dense × 2 | 476.3 / 633.9 / 762.9 | 400.6 / 435.7 / 437.9 | 25.5 → 26.8 | 45.8 → 50.0 | 43.2 → 48.8 | 0.67 |
| 37762 × 1 | 468.0 / 563.2 / 591.3 | 535.9 / 583.8 / 649.5 | 37.7 → 39.0 | 35.1 → 33.5 | 34.8 → 33.5 | 1.11 |
| 37762 × 2 | 1076.4 / 1340.2 / 1421.8 | 1115.7 / 1367.0 / 1487.6 | 37.7 → 39.0 | 64.6 → 65.6 | 64.2 → 65.6 | 0.98 |
| 71472 × 1 | 881.6 / 1196.7 / 1391.4 | 934.0 / 1370.7 / 1604.4 | 49.0 → 50.5 | 44.6 → 42.2 | 44.1 → 42.1 | 1.01 |
| 71472 × 2 | 1933.0 / 2476.9 / 3170.0 | 1892.4 / 2156.8 / 2766.3 | 49.0 → 50.5 | 84.4 → 81.0 | 83.9 → 80.8 | 0.82 |

</details>

In the first block the largest 1.5 case adds 42.2 MiB for one
and 80.6 MiB for two draws, below 64 and 160 MiB. The repeat
adds 42.2 and 81.0 MiB respectively. Dense concurrent work rises from
45.5 to 50.1 MiB. The old published largest figures were 44.86
and 83.41 MiB. The measured cache population is below.

In a separate 48-pair process experiment, importing `render` took
68.78 → 80.16 median, adding 6.66 → 8.00 MiB over the measurement
immediately before import. Fixed environmental masks account for
671,451 bytes of pixel storage by the estimate above. The lazy
skies were still empty. Here are 48 first and subsequent writable
copies per phase. Each returned image was overwritten. Fresh copies
retained the original digest.

| q | First copy min / p50 / p95 / max | Later copy min / p50 / p95 / max | Median saving |
| --- | ---: | ---: | ---: |
| 0 | 5.853 / 6.822 / 11.056 / 13.745 | 0.066 / 0.090 / 0.274 / 0.444 | 6.732 |
| 1 | 5.475 / 6.949 / 9.645 / 11.836 | 0.063 / 0.094 / 0.340 / 1.251 | 6.855 |
| 2 | 5.450 / 6.813 / 10.256 / 12.431 | 0.065 / 0.086 / 0.263 / 0.295 | 6.727 |
| 3 | 5.470 / 6.838 / 11.492 / 15.965 | 0.063 / 0.088 / 0.269 / 0.810 | 6.749 |

Caching entire fitted backgrounds gave zero hits at eight slots
and 14 at 16 or 32 on the mixed workload's 50 grown views. There
were 36 different fitted rooms. A 16-slot table would keep about
17.6 MiB of pixels alone. The fitted foil had the same recurrence.
Repeated seeds overstate actual reuse. I kept only the four skies
and fixed inputs.

### Event loop

Delay beyond a scheduled 1 ms sleep in the parallel runs. Pool actual
wakes, counting one long pause once. The last columns count individual
delays above five thresholds and rounds with at least one above 30.

| Host × jobs · edition | Wakes | p50 | p95 | p99 | Max | >15 / 30 / 50 / 100 / 200 | Rounds >30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 · 1.4 | 5222 | 0.26 | 2.74 | 6.86 | 27.51 | 8 / 0 / 0 / 0 / 0 | 0 |
| dense × 1 · 1.5 | 5467 | 0.25 | 3.37 | 7.99 | 75.99 | 13 / 2 / 2 / 0 / 0 | 2 |
| dense × 2 · 1.4 | 6588 | 0.28 | 2.20 | 7.19 | 24.08 | 4 / 0 / 0 / 0 / 0 | 0 |
| dense × 2 · 1.5 | 7226 | 0.33 | 3.11 | 7.37 | 52.69 | 10 / 3 / 1 / 0 / 0 | 3 |
| 37762 × 1 · 1.4 | 7893 | 0.56 | 4.88 | 8.70 | 27.47 | 9 / 0 / 0 / 0 / 0 | 0 |
| 37762 × 1 · 1.5 | 7766 | 0.51 | 4.77 | 8.46 | 40.95 | 10 / 2 / 0 / 0 / 0 | 2 |
| 37762 × 2 · 1.4 | 11250 | 1.18 | 7.59 | 16.39 | 62.09 | 140 / 20 / 4 / 0 / 0 | 10 |
| 37762 × 2 · 1.5 | 11927 | 1.16 | 6.29 | 13.14 | 139.14 | 88 / 16 / 6 / 1 / 0 | 10 |
| 71472 × 1 · 1.4 | 11116 | 0.70 | 5.92 | 11.22 | 36.90 | 47 / 6 / 0 / 0 / 0 | 6 |
| 71472 × 1 · 1.5 | 11572 | 0.68 | 5.61 | 10.08 | 130.35 | 44 / 6 / 2 / 1 / 0 | 5 |
| 71472 × 2 · 1.4 | 14586 | 1.47 | 8.21 | 16.33 | 82.49 | 187 / 41 / 7 / 0 / 0 | 21 |
| 71472 × 2 · 1.5 | 14725 | 1.36 | 7.65 | 16.24 | 290.46 | 176 / 38 / 3 / 1 / 1 | 16 |

All six p95s stay below 15 ms and within 1.5 times the new 1.4
comparison. The largest ratio is 1.42 for two dense jobs. At the
largest pair, 187 → 176 wakes exceeded 15 and 7 → 3 exceeded 50.
One of 14,725 new wakes reached **290.46**. There were also individual
stalls above 100 with two 37,762-node jobs and one 71,472-node job.
None occurred in the corresponding uninstrumented 1.4 block. Treat
these as open risks even where p95 improved.

<details>
<summary>Second series without tracing, 24 further rounds per load</summary>

| Host × jobs · edition | Wakes | p50 | p95 | p99 | Max | >15 / 30 / 50 / 100 / 200 | Rounds >30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 · 1.4 | 4717 | 0.21 | 2.09 | 6.61 | 73.20 | 12 / 4 / 1 / 0 / 0 | 4 |
| dense × 1 · 1.5 | 4189 | 0.16 | 1.59 | 3.96 | 14.72 | 0 / 0 / 0 / 0 / 0 | 0 |
| dense × 2 · 1.4 | 6793 | 0.31 | 2.50 | 8.62 | 27.62 | 14 / 0 / 0 / 0 / 0 | 0 |
| dense × 2 · 1.5 | 6495 | 0.22 | 1.67 | 4.67 | 18.37 | 1 / 0 / 0 / 0 / 0 | 0 |
| 37762 × 1 · 1.4 | 6415 | 0.37 | 2.92 | 6.52 | 19.35 | 2 / 0 / 0 / 0 / 0 | 0 |
| 37762 × 1 · 1.5 | 6921 | 0.40 | 3.26 | 6.70 | 32.64 | 3 / 1 / 0 / 0 / 0 | 1 |
| 37762 × 2 · 1.4 | 10357 | 0.88 | 5.39 | 10.74 | 26.42 | 34 / 0 / 0 / 0 / 0 | 0 |
| 37762 × 2 · 1.5 | 11152 | 0.91 | 5.30 | 9.33 | 50.46 | 32 / 3 / 1 / 0 / 0 | 3 |
| 71472 × 1 · 1.4 | 10535 | 0.53 | 5.23 | 9.08 | 32.69 | 24 / 2 / 0 / 0 / 0 | 2 |
| 71472 × 1 · 1.5 | 11278 | 0.57 | 5.28 | 9.13 | 35.68 | 34 / 5 / 0 / 0 / 0 | 5 |
| 71472 × 2 · 1.4 | 14188 | 1.42 | 7.71 | 16.09 | 102.84 | 170 / 30 / 7 / 1 / 0 | 19 |
| 71472 × 2 · 1.5 | 14853 | 1.32 | 6.35 | 13.77 | 65.53 | 124 / 23 / 2 / 0 / 0 | 16 |

</details>

The second block also meets both p95 goals in all six loads.
The highest 1.5 p95 was 6.35, down from 7.71 in the paired
control. The largest ratio in this block was 1.11. At the largest
pair 170 → 124 wakes exceeded 15 and 7 → 2 exceeded 50. Maximum
delay reached 102.84 → 65.53. Only 1.4 had a delay above 100 in
this second block. The earlier extreme delay remains a review
concern.

<details>
<summary>Additional timing and collection trace, independent 24-round repeat</summary>

| Host · edition | Wakes | p50 | p95 | p99 | Max | >15 / 30 / 50 / 100 / 200 | GC >½ | CPU <¼ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 · 1.4 | 4495 | 0.19 | 1.80 | 6.86 | 66.35 | 9 / 5 / 1 / 0 / 0 | 0 | 0 |
| dense × 1 · 1.5 | 4711 | 0.20 | 1.72 | 4.51 | 40.14 | 6 / 2 / 0 / 0 / 0 | 0 | 0 |
| dense × 2 · 1.4 | 6482 | 0.26 | 2.16 | 7.46 | 52.41 | 9 / 2 / 1 / 0 / 0 | 0 | 0 |
| dense × 2 · 1.5 | 7054 | 0.30 | 2.75 | 6.03 | 43.31 | 5 / 3 / 0 / 0 / 0 | 0 | 0 |
| 37762 × 1 · 1.4 | 7579 | 0.50 | 4.62 | 8.59 | 63.63 | 6 / 1 / 1 / 0 / 0 | 0 | 0 |
| 37762 × 1 · 1.5 | 7783 | 0.49 | 3.99 | 7.85 | 170.29 | 6 / 3 / 2 / 1 / 0 | 0 | 0 |
| 37762 × 2 · 1.4 | 10842 | 1.00 | 5.87 | 11.16 | 35.20 | 37 / 2 / 0 / 0 / 0 | 10 | 0 |
| 37762 × 2 · 1.5 | 11461 | 1.00 | 5.46 | 11.23 | 38.99 | 64 / 9 / 0 / 0 / 0 | 15 | 0 |
| 71472 × 1 · 1.4 | 10626 | 0.50 | 4.88 | 8.99 | 81.78 | 20 / 2 / 1 / 0 / 0 | 7 | 0 |
| 71472 × 1 · 1.5 | 10045 | 0.48 | 4.50 | 8.16 | 35.00 | 19 / 4 / 0 / 0 / 0 | 8 | 0 |
| 71472 × 2 · 1.4 | 14074 | 1.23 | 6.28 | 13.72 | 57.43 | 112 / 22 / 2 / 0 / 0 | 32 | 0 |
| 71472 × 2 · 1.5 | 14445 | 1.22 | 6.58 | 13.73 | 76.91 | 117 / 24 / 8 / 0 / 0 | 29 | 1 |

| Host · edition | >15 | Graph | Tissue | Scene | PNG | Other | Between | With GC | Loop ≥¼ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 · 1.4 | 9 | 0 | 5 | 3 | 1 | 0 | 0 | 0 | 4 |
| dense × 1 · 1.5 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 6 |
| dense × 2 · 1.4 | 9 | 1 | 5 | 3 | 0 | 0 | 0 | 1 | 3 |
| dense × 2 · 1.5 | 5 | 1 | 2 | 2 | 0 | 0 | 0 | 1 | 2 |
| 37762 × 1 · 1.4 | 6 | 0 | 3 | 2 | 0 | 1 | 0 | 1 | 0 |
| 37762 × 1 · 1.5 | 6 | 2 | 4 | 0 | 0 | 0 | 0 | 0 | 4 |
| 37762 × 2 · 1.4 | 37 | 20 | 15 | 2 | 0 | 0 | 0 | 10 | 6 |
| 37762 × 2 · 1.5 | 64 | 37 | 26 | 1 | 0 | 0 | 0 | 16 | 14 |
| 71472 × 1 · 1.4 | 20 | 11 | 3 | 2 | 0 | 4 | 0 | 7 | 3 |
| 71472 × 1 · 1.5 | 19 | 15 | 2 | 0 | 0 | 2 | 0 | 8 | 3 |
| 71472 × 2 · 1.4 | 112 | 68 | 30 | 5 | 4 | 5 | 0 | 34 | 3 |
| 71472 × 2 · 1.5 | 117 | 81 | 27 | 7 | 0 | 2 | 0 | 33 | 7 |

The order within each comparison was reversed. For each wake over 15,
the second table groups the individual stage with the largest wall
overlap summed across workers. Allocation, isolation, transfer, scatter
and final composition count as scene along with the actual environmental
passes. Graph includes projection and arrangement. Other is time in
the renderer outside a narrower span. GC columns count collection
over more than half of the interval and any overlap respectively.
CPU below one quarter uses process time. Loop at least one quarter
uses the event thread's own CPU time.

At the largest pair, graph work dominated 81 of 117 long intervals,
tissue 27 and scene work seven. The longest in this repeat was 76.91
during arrangement. A 170.29 pause with one 37,762-node job coincided
with tissue rasterization. These intersections cannot identify the cause
of the original 290.46 pause. Extra instrumentation affects the schedule.

</details>

### Private acknowledgement

The two image slots start different winds on the same body. Eight
local `/plant` callbacks are due 12.5 ms apart. They share a matching
request. The wait from the scheduled time to entering the defer
mock includes scheduling delay. Entry to defer starts just before
the callback. Completion is through the local reply. None measures
Discord or network latency.

First 24 independent pairs per case. The delay columns pool 192
personal requests per row. Shared and hit are total counts.

| Host · edition | Due to defer min / p50 / p95 / max | >10 | Entry to defer p50 / p95 / max | Due to reply p50 / p95 / max | Joined | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense · 1.4 | 0.044 / 0.982 / 8.820 / 64.535 | 7 | 0.0126 / 0.0538 / 4.5257 | 496.9 / 655.3 / 741.3 | 192 | 0 |
| dense · 1.5 | 0.046 / 1.105 / 14.170 / 44.839 | 11 | 0.0117 / 0.0397 / 0.4140 | 529.1 / 1080.8 / 1183.4 | 192 | 0 |
| 71472 · 1.4 | 0.065 / 2.639 / 20.101 / 59.447 | 26 | 0.0144 / 0.0644 / 1.5008 | 2652.1 / 3261.2 / 3417.0 | 192 | 0 |
| 71472 · 1.5 | 0.120 / 2.970 / 16.153 / 32.668 | 29 | 0.0148 / 0.0997 / 0.6470 | 2694.2 / 3543.9 / 3682.2 | 192 | 0 |

| Host · edition | Wakes | p50¹ | p95¹ | p99¹ | Max | >15 / 30 / 50 / 100 / 200 | Runs >30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense · 1.4 | 7313 | 0.34 | 2.65 | 8.20 | 67.21 | 19 / 3 / 2 / 0 / 0 | 3 |
| dense · 1.5 | 7976 | 0.32 | 2.95 | 7.92 | 69.06 | 23 / 5 / 1 / 0 / 0 | 4 |
| 71472 · 1.4 | 15150 | 1.49 | 9.38 | 25.39 | 248.42 | 362 / 123 / 68 / 35 / 4 | 24 |
| 71472 · 1.5 | 15538 | 1.62 | 9.60 | 23.83 | 225.76 | 351 / 116 / 67 / 32 / 2 | 24 |

¹ For loop timing under private load take the median across runs
of each run's p50, p95 and p99. The maximum is the worst individual
delay. Counts are totals.

| Host · group | Runs | 1.4 min / median / p95 / max | 1.5 min / median / p95 / max | p95 ratio | >10 | From entry p95 | Reply p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense · 67e54f8 | 24 | 0.044 / 0.982 / 8.820 / 64.535 | 0.046 / 1.105 / 14.170 / 44.839 | 1.61 | 7 → 11 | 0.0538 → 0.0397 | 655.3 → 1080.8 |
| dense · 8ebf2f5 | 24 | 0.052 / 0.984 / 8.735 / 32.576 | 0.059 / 0.770 / 5.494 / 17.261 | 0.63 | 9 → 3 | 0.0627 → 0.0177 | 594.0 → 548.5 |
| dense · all | 48 | 0.044 / 0.983 / 8.735 / 64.535 | 0.046 / 0.920 / 7.592 / 44.839 | 0.87 | 16 → 14 | 0.0560 → 0.0336 | 654.1 → 859.5 |
| 71472 · 67e54f8 | 24 | 0.065 / 2.639 / 20.101 / 59.447 | 0.120 / 2.970 / 16.153 / 32.668 | 0.80 | 26 → 29 | 0.0644 → 0.0997 | 3261.2 → 3543.9 |
| 71472 · 8ebf2f5 | 24 | 0.092 / 2.221 / 30.242 / 110.142 | 0.050 / 2.221 / 16.555 / 43.364 | 0.55 | 23 → 15 | 0.0412 → 0.0491 | 2672.6 → 2369.3 |
| 71472 · all | 48 | 0.065 / 2.459 / 23.728 / 110.142 | 0.050 / 2.478 / 16.153 / 43.364 | 0.68 | 49 → 44 | 0.0462 → 0.0664 | 3198.2 → 3222.9 |

| Host · edition | Wakes | p50¹ | p95¹ | p99¹ | Max | >15 / 30 / 50 / 100 / 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense · 1.4 | 14329 | 0.27 | 2.42 | 8.03 | 67.21 | 33 / 8 / 3 / 0 / 0 |
| dense · 1.5 | 15230 | 0.29 | 2.58 | 6.13 | 69.06 | 28 / 5 / 1 / 0 / 0 |
| 71472 · 1.4 | 29834 | 1.41 | 8.23 | 20.15 | 248.42 | 589 / 207 / 118 / 62 / 4 |
| 71472 · 1.5 | 30346 | 1.38 | 7.41 | 20.24 | 225.76 | 546 / 210 / 119 / 58 / 3 |

The combined rows use 384 deadlines per body and edition. Two
cache misses per run. All eight readers joined in-flight work every
time. For the large host with 8,260 guest nodes the pooled p95 of
**23.728 → 16.153** misses the 10 ms goal on both sides. 22 → 18
runs had at least one deadline over 10. From actual entry to defer
the p95 was 0.0462 → 0.0664. The waiting is primarily before entry.
Full reply p95 was 3,198.2 → 3,222.9. The highest individual run
p95 for loop delay was 13.00 → 14.77, with stalls as long as
248.42 → 225.76.

Dense acknowledgement went from 1.61 times the control in the first
series to 0.63 times in the second. Pooled p95 was 8.735 → 7.592.
Eleven runs per edition had at least one delay over 10. Full reply
p95 rose from 654.1 to 859.5, driven by the slower first block.
In the second comparison full reply p95 fell. Treat the block
variation and both missed absolute goals as open review items.

<details>
<summary>When does the new painting occur relative to acknowledgement?</summary>

| Case | n | Due to defer p50 / p95 / max | Last defer | First sky | Before plate | Before sky | >10 | >10 after sky starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dense · 1.4 | 96 | 0.790 / 10.187 / 23.271 | 87.9 / 99.9 / 99.9 | -0.9 / 13.0 / 13.0 | – | 3 | 6 | 6 |
| dense · 1.5 | 96 | 0.886 / 5.658 / 18.014 | 88.3 / 91.8 / 91.8 | 400.0 / 628.6 / 628.6 | 6 | 96 | 1 | 0 |
| 71472 · 1.4 | 96 | 2.214 / 6.780 / 165.143 | 89.9 / 252.6 / 252.6 | 1163.7 / 1596.1 / 1596.1 | – | 96 | 3 | 0 |
| 71472 · 1.5 | 96 | 3.082 / 12.726 / 28.622 | 96.1 / 116.1 / 116.1 | 1850.5 / 2411.5 / 2411.5 | 96 | 96 | 8 | 0 |

In 12 separate instrumented pairs per case, last defer and first sky
give median / p95 / max relative to the first deadline. A negative
time is possible for the old backdrop. All 96 new defers per case
occurred before the first sky and hence before the foil and pool.
At the largest size all 96 also preceded the first working plate.
Dense tissue work overlapped some callbacks. In this smaller trace
the largest defer p95 rose from 6.780 to 12.726, a factor of 1.88.
This split by itself is outside both targets and goes in the
opposite direction to both ordinary blocks. The callback samples
its own quarter after deferring. Other workers and Python execution
can still delay the event loop.

</details>

### Sixteen guilds

[Mixed comparison](../bench/lumenflow_delivery.py) with disposable
SQLite databases, the existing endpoint mock and the same staged
observation clock on both sides. Take four closed seeds and twelve
grown bodies through their first publication. Start with an empty
byte cache for the repeated views. The three stable rounds save
**48/48 renders and uploads**, including 36 grown. Then stage three
consecutive biological steps, draining each delivery before the
next step. Each round draws 14 changed pictures, 12, 13 and 13 of
them grown respectively. Both sides match on initial and final
body digests and on the sorted actual exposure inputs at each step.

Each pair alternates which fresh interpreter goes first. Take the
median of three rounds per run and the median of those run medians
across the block. The paired percentage column instead takes each
pair's percentage first. The last column counts individual ticks.

| Block | Runs | Through delivery | Change | Paired % median | Biology | Ticks >3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | 16 | 2220.84 → 2371.64 | +6.79% | +4.82% | 225.0 → 208.4 | 3 → 2 |
| mixed2 | 16 | 2566.03 → 2610.12 | +1.72% | +3.99% | 253.7 → 252.4 | 12 → 12 |
| mixed3 | 16 | 2325.17 → 2359.77 | +1.49% | +1.73% | 214.8 → 219.8 | 1 → 2 |
| Pooled | 48 | 2343.56 → 2433.84 | +3.85% | +3.18% | 230.0 → 222.1 | 16 → 16 |

**2,343.56 → 2,433.84 ms**. The increase of 3.85% fits the relative
aim of less than 10%. The new median exceeds 2.40 s by 33.84 ms.
It stays below the 3 s review level. The middle block also misses
2.40 on the old build. All three show an increase. Biology before
delivery takes 230.03 → 222.12. I found no systematic slowdown in
that part. This controlled separation cannot predict interference
from undrained work on a live client.

| Span | n | 1.4 min / median / p95 / max | 1.5 min / median / p95 / max | Δ median |
| --- | ---: | ---: | ---: | ---: |
| Initial 16 | 48 | 2196.36 / 2628.77 / 4186.93 / 4363.22 | 2281.20 / 2638.69 / 3426.62 / 4148.30 | +9.91 |
| Biology | 48 | 164.07 / 230.03 / 306.74 / 531.25 | 172.38 / 222.12 / 307.83 / 412.50 | −7.91 |
| Through delivery | 48 | 1938.50 / 2343.56 / 3119.97 / 3625.28 | 2015.19 / 2433.84 / 3047.94 / 3214.13 | +90.28 |
| Paint union | 48 | 1737.33 / 2092.52 / 2885.60 / 3058.10 | 1802.27 / 2186.52 / 2701.89 / 3001.33 | +94.00 |
| Paint sum | 48 | 3398.00 / 4002.79 / 5243.23 / 5629.70 | 3505.05 / 4191.62 / 5222.88 / 5490.33 | +188.83 |
| Mock union | 48 | 0.143 / 0.188 / 0.373 / 0.538 | 0.143 / 0.194 / 0.318 / 0.396 | +0.007 |
| Mock sum | 48 | 0.143 / 0.188 / 0.373 / 0.538 | 0.143 / 0.194 / 0.318 / 0.396 | +0.007 |
| 16 unchanged | 48 | 21.27 / 28.73 / 47.03 / 64.85 | 20.25 / 27.12 / 43.28 / 74.57 | −1.60 |
| All ticks through delivery | 144 | 1889.17 / 2338.05 / 3231.19 / 4314.42 | 1910.29 / 2442.91 / 3134.97 / 4632.12 | +104.86 |
| All ticks biology | 144 | 162.81 / 228.23 / 442.25 / 575.09 | 167.42 / 218.94 / 381.62 / 803.35 | −9.28 |
| All ticks paint union | 144 | 1693.39 / 2095.62 / 2885.60 / 3712.80 | 1723.74 / 2196.36 / 2811.96 / 4171.97 | +100.74 |
| All ticks mock union | 144 | 0.132 / 0.190 / 0.539 / 1.078 | 0.132 / 0.193 / 0.465 / 1.402 | +0.003 |

Active paint time is the union of intervals inside actual paint
calls. Summed time counts simultaneous workers separately. The same
distinction applies to the endpoint mock. Neither includes all
fingerprinting, scheduling and storage work. Active paint rises by
about 94 ms across the run medians. Active mock time changes by less
than 0.01 ms. The longest individual new tick is **4,632.12**.
Each side had 16 steps above three seconds out of 144. The distribution
of single ticks matters even when the median meets a review limit.

<details>
<summary>Independent worker CPU attribution</summary>

| Stage | 1.4 median / p95 / max | 1.5 median / p95 / max | Δ median |
| --- | ---: | ---: | ---: |
| All work | 2905.7 / 4624.4 / 4624.4 | 3195.0 / 3762.1 / 3762.1 | +289.3 |
| Closed seeds | 212.6 / 564.1 / 564.1 | 194.3 / 483.5 / 483.5 | −18.3 |
| Grown bodies | 1679.8 / 2825.5 / 2825.5 | 1764.4 / 2236.5 / 2236.5 | +84.6 |
| Grown PNG | 240.2 / 341.8 / 341.8 | 266.1 / 318.2 / 318.2 | +26.0 |
| Gold | 0.0 / 0.0 / 0.0 | 133.8 / 173.0 / 173.0 | +133.8 |
| Room | 35.0 / 62.1 / 62.1 | 2.7 / 4.5 / 4.5 | −32.3 |
| Dust | 0.0 / 0.0 / 0.0 | 6.4 / 12.4 / 12.4 | +6.4 |
| Rims | 0.0 / 0.0 / 0.0 | 56.8 / 68.8 / 68.8 | +56.8 |
| Reflection | 0.0 / 0.0 / 0.0 | 95.6 / 122.1 / 122.1 | +95.6 |
| Mirror blend | 0.0 / 0.0 / 0.0 | 5.7 / 25.5 / 25.5 | +5.7 |
| Assembly | 0.0 / 0.0 / 0.0 | 145.1 / 197.1 / 197.1 | +145.1 |
| Isolation | 0.0 / 0.0 / 0.0 | 16.5 / 23.0 / 23.0 | +16.5 |
| Transfer | 0.0 / 0.0 / 0.0 | 130.4 / 189.0 / 189.0 | +130.4 |
| Coverage | 0.0 / 0.0 / 0.0 | 55.6 / 77.5 / 77.5 | +55.6 |
| Allocation | 0.0 / 0.0 / 0.0 | 56.7 / 103.2 / 103.2 | +56.7 |
| Scattering | 204.9 / 288.4 / 288.4 | 137.8 / 173.3 / 173.3 | −67.0 |
| Old finish | 488.7 / 761.0 / 761.0 | 0.0 / 0.0 / 0.0 | −488.7 |
| Other | 50.8 / 73.9 / 73.9 | 19.8 / 32.9 / 32.9 | −31.0 |
| Scene incl. other | 777.1 / 1172.3 / 1172.3 | 890.2 / 1056.1 / 1056.1 | +113.1 |

Six additional instrumented pairs, 18 changed batches per edition.
Sum exclusive thread CPU times within a batch. For 18 observations
the p95 is also the maximum. All, grown body and scene rows include
subtotals. The seed includes its PNG. The 1.5 gold, reflection and
wave work take about 134, 96 and 57 CPU ms per batch. The old finish
drops out. Scatter saves about 67 and warm sky 32. The scene
including other work adds about 113 and grown PNGs 26. The body
itself also varies. Concurrent CPU sums are different from elapsed
delivery times and cannot isolate interpreter lock contention.

</details>

### Byte reuse and public skips

Here a real key is built once to start eight simultaneous requests,
then built again in a thread for each of 48 warm repetitions. Each
case produced one draw, seven waiting readers and 48 hits. The final
column times the lookup alone.

| Host | First eight | 1.4 warm p50 / p95 / max | 1.5 warm p50 / p95 / max | Key median | Hit median |
| --- | ---: | ---: | ---: | ---: | ---: |
| seed75 | 276.1 → 208.7 | 0.299 / 3.888 / 5.998 | 0.112 / 0.966 / 4.143 | 0.294 → 0.108 | 0.0026 → 0.0016 |
| first | 116.5 → 230.4 | 0.131 / 0.789 / 1.279 | 0.173 / 1.279 / 2.079 | 0.126 → 0.168 | 0.0019 → 0.0020 |
| dense | 307.7 → 332.1 | 0.330 / 0.773 / 1.649 | 0.403 / 0.857 / 1.292 | 0.325 → 0.397 | 0.0024 → 0.0026 |
| 236 | 231.3 → 343.1 | 0.285 / 1.816 / 2.006 | 0.369 / 1.534 / 4.768 | 0.280 → 0.364 | 0.0023 → 0.0026 |
| 1449 | 382.9 → 433.9 | 1.924 / 3.794 / 5.473 | 3.782 / 9.177 / 15.876 | 1.913 → 3.732 | 0.0048 → 0.0084 |
| 4112 | 401.5 → 504.7 | 6.077 / 10.520 / 115.710 | 5.181 / 16.618 / 49.233 | 6.057 → 5.164 | 0.0092 → 0.0084 |
| 11926 | 607.8 → 510.7 | 14.194 / 22.716 / 26.638 | 11.153 / 16.540 / 23.578 | 14.074 → 11.137 | 0.0090 → 0.0075 |
| 37762 | 729.3 → 797.6 | 38.914 / 46.453 / 72.515 | 52.209 / 91.810 / 133.916 | 38.897 → 52.189 | 0.0084 → 0.0095 |
| 71472 | 906.8 → 1159.8 | 86.291 / 126.768 / 146.292 | 87.278 / 112.257 / 127.822 | 86.274 → 87.260 | 0.0089 → 0.0092 |

The largest 1.5 warm reading costs 87.278 median, of which 0.0092
is lookup. Body identity can dominate even a cache hit. The public
path can omit the PNG request entirely while still computing a
fresh key and text.

| Host | TTL redraw | Eviction redraw | Entries | LRU MiB | Extra RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| seed75 | 247.2 → 194.1 | 206.8 → 266.6 | 30 → 30 | 7.91 → 7.91 | 17.4 → 17.4 |
| first | 107.4 → 125.2 | 84.6 → 157.3 | 32 → 32 | 4.36 → 6.32 | 28.1 → 26.2 |
| dense | 322.9 → 342.5 | 277.2 → 376.3 | 32 → 29 | 7.26 → 7.84 | 31.2 → 34.3 |
| 236 | 190.0 → 179.3 | 205.4 → 166.0 | 32 → 32 | 5.97 → 7.51 | 31.2 → 34.0 |
| 1449 | 357.9 → 536.2 | 332.6 → 373.1 | 32 → 32 | 5.19 → 6.97 | 30.3 → 32.8 |
| 4112 | 377.0 → 480.2 | 419.3 → 400.8 | 32 → 32 | 4.80 → 6.68 | 46.0 → 30.6 |
| 11926 | 484.7 → 357.0 | 435.6 → 885.7 | 32 → 32 | 5.19 → 6.92 | 33.9 → 32.3 |
| 37762 | 561.9 → 743.6 | 573.0 → 926.2 | 32 → 32 | 5.13 → 6.96 | 39.8 → 50.3 |
| 71472 | 806.9 → 862.6 | 776.4 → 972.6 | 32 → 32 | 4.60 → 6.60 | 51.4 → 48.4 |

Expiry at 900 seconds and eviction each time one redraw under a
known key. Separate real byte objects of equal size under distinct
synthetic keys exercise the LRU cap. It holds 29 dense images
instead of 32. The 8 MiB limit still applies. These individual
redraws include normal timing variance.

| Stage | Views | Draws | Uploads | Edits | Skipped | Bytes | Each round in ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 16 | 16 | 16 | 0 | 0 | 3523933 | 3019.62 |
| Same quarter | 48 | 0 | 0 | 0 | 48 | 0 | 34.81 / 32.80 / 32.06 |
| April 1 | 16 | 11 | 11 | 11 | 5 | 2479888 | 1828.11 |
| Afterwards | 48 | 0 | 0 | 0 | 48 | 0 | 24.55 / 18.08 / 26.35 |

[Calendar boundary](../bench/aureole_quarter.py) with 16 initial
uploads, four seeds, eleven exposed grown bodies and one actual
year-ring projection. Each group starts with an empty byte cache.
On 1 April only the eleven grown keys and contents change, for
2,479,888 uploaded bytes. Panel and description hashes remain equal.
All biological states survive. On each side of the change, the
three repeated groups save 48/48 draws and uploads.

### Dependence on a single block

Remove one named block at a time and recompute the dense p95 and the
mixed median across the remaining runs. Both editions lose exactly
the same pairs. The last two columns give the median paired time
difference and how often the later edition took longer. This is a
sensitivity check on a shared VM. It does not estimate a confidence
interval. The full results above retain every sample.

<details>
<summary>All omissions and their remaining sample counts</summary>

| Metric | Omitted | Pairs left | 1.4 → 1.5 | Change | Paired Δ median | Slower pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dense p95 | dense | 432 | 352.8 → 375.8 | +6.5% | +14.4 | 273 |
| Dense p95 | size | 576 | 376.0 → 403.3 | +7.3% | +14.4 | 368 |
| Dense p95 | dense1 | 576 | 376.0 → 399.3 | +6.2% | +14.0 | 369 |
| Dense p95 | dense2 | 576 | 376.0 → 399.3 | +6.2% | +13.6 | 364 |
| Dense p95 | dense3 | 576 | 376.0 → 399.3 | +6.2% | +13.4 | 368 |
| Dense p95 | dense4 | 576 | 371.8 → 403.3 | +8.5% | +13.7 | 365 |
| Dense p95 | dense5 | 576 | 371.8 → 392.1 | +5.5% | +13.4 | 366 |
| Dense p95 | dense6 | 576 | 376.0 → 397.5 | +5.7% | +13.6 | 367 |
| Dense p95 | dense7 | 576 | 376.0 → 397.5 | +5.7% | +12.5 | 357 |
| Dense p95 | 8ebf2f5-size | 576 | 377.4 → 399.3 | +5.8% | +12.3 | 358 |
| Mixed median | mixed | 32 | 2428.5 → 2532.8 | +4.3% | +41.9 | 20 |
| Mixed median | mixed2 | 32 | 2245.6 → 2371.6 | +5.6% | +75.0 | 21 |
| Mixed median | mixed3 | 32 | 2343.6 → 2454.0 | +4.7% | +112.1 | 21 |

</details>

The dense p95 ranges from 375.8 to 403.3, exceeding 400 in two
of ten comparisons. The median within-pair increase stays between
12.3 and 14.4. The overall 2.8 ms margin is too thin for an assurance
of compliance. The mixed median ranges from 2.372 to 2.533 seconds.
The paired editions differ by 4.3–5.6% in those comparisons, below
10%. The 2.40 s aim remains sensitive to the time window.

### Other controls and known limits

The older tools provide independent checks. Their sampling and
clock policies differ. Keep them separate from the main comparison.

| Tool | Observation |
| --- | --- |
| `bench.py` | One 16-guild step took 222.50 → 194.10. Both had 80 statements and 16 commits. One message used ten statements and one commit. |
| `seed_cost.py render` | 72 samples per edition, median 145.28 → 139.93, p95 205.19 → 210.58, maximum 275.29 → 280.37. The same file range, 252,089–287,856 bytes. |
| `continuity.py 11888` | 11,926 actual nodes. Backup, capture and verification 748.79 → 529.96. Succession 568.01 → 578.20. Both baseline PNGs 41,444 bytes. |
| `clearwater_cost.py 16` | 48 dry repetitions with no redraw or upload and 48 wet changes with both. Another guild advanced while a send was blocked. |
| `compare_loop_lag.py` | 12 pairs of `one_run` in separate processes, three draws each at 37,762 + 3,563. Median run p95 3.30 → 3.23, individual maxima 39.18 → 35.97. |
| `jadeweave_cost.py` | Four bodies in each of three study modes with two repeats. Six serial repeats at first, dense and largest with identical Nord files. |
| `jadeweave_delivery.py` | Five pairs with process-local clocks. Median of run medians 2,266.98 → 2,362.31, biology 217.54 → 205.48. Each saved all 48 repetitions and drew and uploaded 42 new images. |

The old single-sampling control initially failed. The new scene
had captured the 2× step at import while the study switched to 1×.
Plate and crop now both read the active material step. The earlier
cold probe also clears the four new skies and the coarse stage
probe covers the new room and finish. The main 1.5 harness already
cleared the sky. [Regression tests](../tests/test_aureole_review.py)
exercise all three fixes. The earlier failed control was repeated
in full. No production quality setting was added.

For the archive trial with matched clocks, all fields of the stored
state, history and both portraits agreed in the fresh and late runs.
With independent capture times, baseline metadata and its digest
can differ. The raw body and image were still identical. The final
portrait agreed in full. An existing historical image stays original.

### Decision for review

Please assess these limits separately from the artwork.

* **Previously open.** The 300 ms dense goal, long scheduling
  pauses and the effect of contention on private reads predate
  the new room. The old renderer already exceeds 350 ms on this
  machine over the extended series. Reworking the canopy remains
  outside this step.
* **Additional cost.** The room, material separation and output
  bytes add real work. The difference on the dense body is positive
  in both execution orders. The 400 ms margin does not survive all
  blocks. A 2.434 s median for mixed guilds exceeds the 2.40 s aim
  while meeting the relative and review limits. Keep these cases
  open for a decision.
* **Latency.** The paired private p95 at the largest size is above
  10 ms in each release. The principal 1.5 runs improved on their
  controls for that host. The extra trace and the isolated stalls
  warrant further observation with real scheduling and transport.
  A mock can only time the local path.

The sky is shared, all rendering surfaces are private, and clean
receipts avoid rendering and upload entirely. Retain the operating
limits. There is no basis here for larger worker pools, a larger
byte cache or a guaranteed rate for repeated drawings.

## Reproduction

Use a clean checkout, a private scratch directory outside it and
the project environment. Git must have both source commits below.
The scripts import Python from those trees, so use trusted exports.
No Discord session, application key, production data or network is
needed. The test and delivery harnesses supply disposable synthetic
fixtures. Run Python with assertions enabled. Keep the two review
passes independent and run benchmarks separately on an idle machine.

```sh
set -eu
umask 077
. .venv/bin/activate
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE
review=$(mktemp -d)
baseline=67d4e7eceb01ef2ad87b01fcdf558f7028679e6f
jade=c87b8cb6fa48c45d0a54cf82208c45dd19946e0b
mkdir "$review/base" "$review/jade"
git archive "$baseline" | tar -xf - -C "$review/base"
git archive "$jade" | tar -xf - -C "$review/jade"
python -VV
python -m mypy
ruff check .
ruff format --check aureole/ firstlight.py flow.py jadeweave/ scripts/aureole_*.py scripts/lumenflow_*.py scripts/jadeweave_*.py bench/jadeweave_cost.py bench/aureole*.py bench/lumenflow_*.py tests/test_aureole*.py tests/test_lumenflow*.py tests/test_jadeweave_contract.py tests/test_jadeweave_scene.py
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
python -m pytest -q -ra tests/test_aureole*.py --tb=short
python -m pytest -q -ra
```

The [source check](../scripts/aureole_baseline.py) verifies the
paths and contents of 1.4 Python modules, painters, benchmarks
and scripts. The child interpreter receives the serialized structure,
expected body digest and exact readings. It validates the round trip
and projection, then returns its own key, PNG and witness. The frozen
1.3 export serves the separate 1.4 replay.

```sh
TZ=UTC PYTHONHASHSEED=37577 python scripts/aureole_review.py "$review/a" \
    --base "$review/base" --full "$review/full-a"
TZ=UTC+9 PYTHONHASHSEED=85206 python scripts/aureole_review.py "$review/b" \
    --base "$review/base" --full "$review/full-b"
diff -qr assets/reviews/aureole "$review/a"
diff -qr "$review/a" "$review/b"
diff -qr "$review/full-a" "$review/full-b"
python scripts/lumenflow_review.py "$review/light" --base "$review/jade" --full "$review/light-full"
diff -qr assets/reviews/lumenflow "$review/light"
(cd "$review/base" && python scripts/firstlight_review.py "$review/v2")
(cd "$review/jade" && python scripts/firstlight_review.py "$review/v1")
python scripts/firstlight_review.py "$review/current-seeds"
diff -qr "$review/current-seeds" "$review/v2"
```

Compare the `matrix` subdirectories of `v1` and `v2` using the
[seed ledger](../assets/reviews/aureole/firstlight.csv). A difference
at 0.75 or 1 is the expected 1.4 change. The new
[review driver](../scripts/aureole_review.py) creates its destination
directories and refuses to replace earlier results. `--full` is
optional. Without it only the selected originals, sheets and tables
are retained. The whole export includes the two rejected treatments.
No inspection channel or variant enters production.

```sh
export TZ=UTC PYTHONHASHSEED=37577
python bench/aureole_cost.py series first dense 236 1449 4112 11926 37762 71472 \
    --repeat 48 --base "$review/base" > "$review/size.json"
python bench/aureole_cost.py series dry middle wet voice0 voice5 voice6 scar bloom fruit tipless dead \
    --repeat 48 --base "$review/base" > "$review/state.json"
python bench/aureole_cost.py series seed00 seed40 seed75 seed100 phase0 phase1 phase2 phase3 \
    --repeat 48 --base "$review/base" > "$review/season.json"
python bench/aureole_cost.py series dense --repeat 192 --base "$review/base" > "$review/dense.json"
python bench/aureole_cost.py profile --repeat 24 --base "$review/base" > "$review/profile.json"
python bench/aureole_cost.py parallel --repeat 24 --base "$review/base" > "$review/parallel.json"
python bench/aureole_cost.py cache --repeat 48 --base "$review/base" > "$review/cache.json"
python bench/aureole_cost.py study --repeat 24 > "$review/study.json"
python bench/lumenflow_delivery.py mixed --repeat 16 --base "$review/base" > "$review/mixed.json"
python bench/lumenflow_delivery.py ack --repeat 24 --base "$review/base" > "$review/ack.json"
python bench/aureole_quarter.py > "$review/quarter.json"
```

These commands give one block of each experiment. Repeat into fresh
paths for the additional cohorts in the tables. The ordinary and
instrumented runs answer different questions. [Aureole cost](../bench/aureole_cost.py)
shares the earlier isolated worker and watches Linux `/proc`.
[Delivery](../bench/lumenflow_delivery.py) reuses the 1.3 population
and 1.4 scheduling controls. [The quarter experiment](../bench/aureole_quarter.py)
has its own mixed set with a real ring projection. Its clock changes
independently of the performance clock.

### Scope of the evidence

Seed inheritance, model transitions and serialized graph identity
have different contracts from rasterization. Compare geometry at
fixed identity and camera, and appearance at fixed full inputs.
The [concurrency and replay tests](../tests/test_aureole_determinism.py)
cover foreign requests, local randomness, cache ownership, clocks
and separate hash domains. Pixel, JPEG and compressed-byte equality
claims apply only to the tested Python, math library, Pillow, codecs
and platform. A newer environment needs its own review. Timestamps
of benchmark runs and scheduler timing are never image inputs.

No animation, literary change, ring redesign or new growth mechanism
ships here. The static layers and the explicit reading are available
for a future review of Vesper after acceptance and merge. In particular
a new composition of the same subject must start from a private sky,
retain the same source and sampling relationship to its reflection,
and respect the existing queue, keys and permits. A sequence would
need its own measured resource budget. Small-size separation and
the remaining latency tails need further work in Lucent. Production
is on hold through that review.
