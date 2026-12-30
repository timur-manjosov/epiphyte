# Vesper · Even silence has a voice

**Aureveil 1.6 · Technical and artistic review**

A plant usually holds still. When a closed seed puts out its first living
extension, light can follow the new tissue once. When a generation opens
its first recorded flowers, a second short movement can pass through the
visible cups. The English voice has a longer memory. The same inherited
qualities guide what a seed, a thirsty stem and a dead tree say.

[Growth strip](../assets/reviews/vesper/growth.jpg) ·
[Flower strip](../assets/reviews/vesper/flowers.jpg) ·
[Voice and descent](../assets/reviews/vesper/voices.md) ·
[Review files](../assets/reviews/vesper/)

| Transition | First example (GIF) | Second example (GIF) | Still comparison |
| --- | --- | --- | --- |
| First growth | [First vessel](../assets/reviews/vesper/stem-resonance.gif) | [Folded leaves](../assets/reviews/vesper/fold-resonance.gif) | [Two treatments](../assets/reviews/vesper/treatments.jpg) |
| Flowering | [Single cup](../assets/reviews/vesper/single-resonance.gif) | [A group of cups](../assets/reviews/vesper/cups-resonance.gif) | [Small previews](../assets/reviews/vesper/scale.png) |

**Operational boundary.** Motion is off by default. A process started with
exactly `EPIPHYTE_VESPER_GIF=1` can attempt it. This is a release control for
the whole client, read once at construction. It has no per-guild state or
Discord setting. Changing it needs a restart. Leaving it off preserves
static delivery, the inherited voice and recovery of a previously posted
GIF. No later activation can recover a missed opening. The offline checks
below include both settings. Keep production on hold through review and
approval of 1.7 Lucent, including real client tests and the
[stopped cumulative upgrade](../DEPLOY.md#firstlight-upgrade).

### Reading guide

* **Life and publication** · [Eligibility](#what-can-open) · [Clock, owner and recovery](#a-single-opportunity) · [History and the annual paragraph](#historical-boundary)
* **Art and language** · [Light and reflection](#a-light-that-travels-once) · [Colour and file format](#a-still-sky-and-a-moving-vein) · [Inherited voice](#a-voice-passed-through-the-seed)
* **Inspection** · [Study files and commands](#read-the-evidence) · [Regression tests](#checking-the-contracts) · [Accessibility and client tests](#client-review)
* **Cost** · [Complexity](#work-and-storage) · [Method](#measurement-protocol) · [Still](#the-ordinary-still) · [Motion](#measuring-a-single-play) · [Concurrency and readers](#concurrent-work) · [Real transitions](#delivery-failure-and-recovery)
* **Handoff** · [Review decision and Lucent obligations](#review-decision)

## What can open

The [one-step classifier](../history.py) still defines the edges. The
[biological model](../structure.py) supplies every node, leaf tip, bloom
season and successor. The ordinary [panel priority](../presentation.py)
describes the current state. Only the single writer can offer a transition.

| Change or observation | Evidence and consequence |
| --- | --- |
| First extension | `first_growth` requires the original sole living tip before the step and more than one node afterwards. Node 1 must have been born on that step. |
| First recorded bloom | `flowering` is the stored `in_bloom` latch changing from false to true. Require the current season, a living main tip selected for flowering and surviving optical signal in this exact view. |
| A later bloom, ongoing bloom or moisture alone | No new first witness. Even a season that gains visible flowers later cannot try again. |
| Dormancy, watering, germination, later growth, tissue loss, seed formation, settlement, death or succession | Static. A successor has its own generation key and first openings. |
| Change of quarter, rings, command, reading, reanchor, repair, reconnect, cache miss or restart | No new biological edge. Show the appropriate current still. An ordinary refresh may leave a valid, already displayed clip in place until its deadline. |

`structure.is_blooming` applies the existing entry and retention thresholds.
Size must reach 1,200 main nodes. Entry normally takes 336 banked healthy
steps and vitality at least 0.55. A latched bloom requires at least two
remaining reserve units and vitality at least 0.25. For the actual
portrait, [the organ selector](../jadeweave/leaves.py) also checks the
existing first draw for each main tip against the stored intensity. A
flower on the journal alone cannot light a cup. The host can have active
tips and no selected cup. Even a selected source may be completely
occluded. In either case keep the still. Presence of an active tip on a
validated body excludes total death.

### Commit before permission

1. [`Storage.save_tick`](../storage.py) checks the real predecessor,
   step, loss and stored sample. Repeating an already stored body returns
   no witness. On a consecutive step compute the unchanged classifications.
   Under `BEGIN IMMEDIATE` recheck the predecessor, consume the observed
   step, write the year, body and all `life_event` rows together. An event
   insert must affect one row. Even a trigger that silently ignores an
   insert now aborts the transaction.
2. **After commit**, only for a newly written opening, look up the first
   journal row for this guild, generation and kind in step order. Return
   the kind only on a match of step, seed and version 1. The existing
   primary key orders steps within the generation. The scan may cross
   other kinds, at worst all `E` events of the generation after the index
   seek. It returns one row. No ordinary tick issues this query. An
   unavailable optional read suppresses motion without losing the commit.
3. [`_store_tick`](../bot.py) finishes the writer under the existing
   cancellation contract, publishes the body and year and propagates
   cancellation before returning any witness. `_project` accepts the clock
   boundary and `_after_step` can offer this one opportunity. Lost handoff,
   unavailable optical evidence or an interrupted observation leaves a
   committed life and a static request. An optional failure cannot prevent
   the incoming water or voice transaction from finishing.
4. Only when the per-guild observation owner releases `_serial` may a
   candidate enter delivery. This includes any input whose arrival crossed
   the hour. The actual drawing is sampled afterwards. Media work does not
   own the scheduler, timeline, message, rebirth or database locks.

The technical identity is `(guild, generation, seed, step, kind, vesper/animation/1)`.
The guild is for routing alone. No viewer identity contributes to any
decision. The first documented event of a kind spends its one opportunity
even when delivery is disabled, the organ is hidden, the target is missing
or the workers are busy. There is no second journal and no completed flag
to maintain. Restoring an older backup must follow the existing stopped
restore procedure. A snapshot cannot prove what happened after it was
taken.

The observable history starts at germination or at the generation's
[Firstlight baseline](FIRSTLIGHT.md). An imported count may show that the
plant had already flowered. It gives no missing event step or portrait.
Such a generation can show the first **journalled** opening after that
baseline. No text claims it was the plant's first flower ever. No scan of
earlier records can schedule a clip.

## A single opportunity

[The transient state machine](../vesper/__init__.py) has one owner on the
event loop. A window is bound to the exact frozen poststate by weak identity.
It carries its event key, observation epoch, original confirmed receipt,
route, quarter, timing and a withdrawal signal. It cannot keep a whole
old tree alive. An admitted job has its own strong drawing reference.
The window never stores frames or encoded bytes.

```mermaid
stateDiagram-v2
    [*] --> Candidate : fresh commit on a confirmed route
    Candidate --> Rendering : claim once with idle capacity
    Rendering --> Publishing : current clip and durable edit intent
    Publishing --> Displayed : one acknowledged GIF edit
    Displayed --> Discarded : display expires or current state changes
    Candidate --> Discarded : missed opportunity
    Rendering --> Discarded : obsolete or failed
    Publishing --> Discarded : stale or uncertain outcome
    Discarded --> [*] : ordinary static delivery owns recovery
```

Absence means idle. A ready clip is the local result inside `RENDERING`.
Restoration and completion use [Clearwater](CLEARWATER.md) itself.
`DISCARDED` invalidates the same object a delayed worker might still hold.
There is no transition from a receipt, old clip or archived opening to
`CANDIDATE`.

| Boundary | Positive evidence | On loss |
| --- | --- | --- |
| Offer | Commissioned observed hour, same observation epoch and accepted boundary, online, known bound message, previously confirmed `sent` receipt less than one verification interval old, current visible opening, free resources | Ordinary still request |
| Claim | One fresh candidate, no queued public work or dirty backlog, reader capacity available, both render slots idle | Release the opportunity immediately |
| Exposure | Same body, route, epoch and quarter, compatible sampling and visible tips, no cross-section, surviving source, valid GIF | Latest PNG through the ordinary outbox |
| Edit | Claim still fresh after rendering and local checks, same confirmed route, known membership and permissions, durable `editing` marker, final dispatch guard | Never create a GIF message or retry this edit |
| Confirmation | Matching message, bot author, panel, image reference and one expected attachment with matching description and type when present, still current | Clear the opportunity and repair with a still even on lost acknowledgement |
| Display | Start the return timer at the positive response before saving `sent`. An ordinary refresh may skip only while still valid | Earlier supersession or timer expiry requests the next current PNG |

### Times, revisions and interference

The candidate starts at the monotonic reading of the observed boundary
**before** commit. The interval `[start, start + 90 s)` is conservative,
including write time. It covers the chance to start an upload. A delayed
response cannot authorise a second attempt. An acknowledgement on a still
owned request starts an independent `[ack, ack + 20 s)` display interval.
The latter gives a viewer several seconds beyond a 3.6 s play while
leaving ten seconds of margin against the 30 s request target.

One cancellable `call_later` handle tracks the earliest deadline for the
entire client. A slightly early callback rechecks and rearms. There is no
sleeping task per guild. At the deadline the client discards the window,
signals any obsolete waiter and offers the guild ID to the static outbox.
The PNG uses the **latest** reading, including decay since the motion
exposure. Queueing, lost connectivity, limits, missing permissions, loop
stalls and process death can all delay visible replacement. A request
already handed to the network cannot be unsent. This is a local scheduling
policy, never a promise of removal from remote clients at exactly 20 s.

As an additional local check, leave the real loop running at normal
speed after the synthetic setup hour. A fresh client for each trial
used the [delivery fixture](../tests/test_vesper_delivery.py) with
wall and monotonic readings advanced by elapsed monotonic time. The
first shoot and bloom requested the still 20.028 and 20.013 s
after confirmation. The local channel saw the PNG at 20.160 and
20.234 s. A third trial held channel lookup past the opportunity
deadline. At 90.092 s from the boundary the client requested a
still. The worker also reported its expected timeout. Only a PNG
arrived, at 90.179 s. Each PNG matched a fresh
draw at the lower, current moisture, including its receipt and alt.
I repeated all three after the dispatch and eligibility changes. Requests came at 20.019, 20.021 and 90.092 s,
with confirmed PNGs at 20.154, 20.549 and 90.242 s. Again the expired
opportunity sent only the current PNG. The second run shared CPU
with image checks and tests.

With withdrawal checked at thread start (`78d45bc`), I repeated the
same three trials without other tests running. Static requests came at
20.025, 20.003 and 90.100 s. The local channel saw the PNGs at 20.118,
20.220 and 90.222 s. Only the two confirmed openings delivered a GIF.
Every trial requested exactly one current PNG. These nine observations
without a network give no guarantee of a fixed return time.

The snapshot travels with one sample of moisture, root spread, wind and
quarter. Revalidate on the loop against the exact object, channel and
message, observation continuity, receipt age, cross-section and organ
selection. Keep the underlying water sample, last update and sample clock,
moisture stage, dieback band, spread and wind in the comparison. Compare
both leaf counts. A guest shares the water but has its own inherited
leaf density. In the [race fixture](../tests/test_vesper_races.py) the
host keeps four blades per fan while a guest drops from eight to seven
in ten seconds. An unchanged two-second reading admits the GIF. Crossing
that rounding boundary requires the latest PNG.
Natural decay within an otherwise unchanged band is allowed during the
operation. Requiring exact equality of every intermediate decayed float
would invalidate normal uploads. This tolerance is confined to the
short-lived validity check. The actual drawing and static fingerprint
continue to use the exact reading.

Water or voice settlement can supersede an exposure. A later step,
discontinuity, epoch change, deletion, rebind, forced reanchor or explicit
reconciliation removes the window. An obsolete CPU result can finish,
but cannot acquire new dispatch authority. A transfer in progress holds
the ordinary route lane. A newer delivery follows on that lane and reads
the latest state. An ordinary user action can end the display, never
request its replay.

### Priority and cancellation

* Before visiting a tip require at most **16,000 nodes and 32 active
  tips combined**, including any passenger. These four lengths are
  available in constant time. The ceiling excludes the slowest group
  of delayed first blooms in the [size sweep](#three-first-blooms-at-four-sizes).
  Some calls inside the limit still finish late. Thirty-two
  allows two crowns at the largest ordinary carrying capacity of 16 each.
  The biological model applies pressure above that capacity.
  This separate cap bounds the extra tip checks and limits the number
  of new organ patches even at high density. A larger plant still gets
  its complete journal, ordinary words and full-resolution static image.
* Limit the repeated synchronous root checks to a voice-presence map
  of **2,048 rows**. Check its length at offer and again before every
  optional read. Larger inputs take the static path with all weights.
  An influx while waiting or displaying also ends the opportunity.
  The limit affects neither growth nor the reading, and records no
  new counter. See [the synthetic cost sweep](#delivery-failure-and-recovery).
* Keep the three outbox workers, FIFO of 64 guild IDs, one dirty bit per
  guild, eight private description permits, eight pending image jobs and
  two render slots. There are at most three windows, including already
  displayed media. An opportunity can use **one** idle render slot when
  no other image work is pending. A second slot remains available for a
  still that arrives next. Check pressure at offer and again at claim.
  There is no second renderer pool or motion queue.
* The [single render cache](../flow.py) acquires the pending and worker
  permits synchronously on the idle event loop before submitting the job.
  The executor future returns both permits on physical completion. A
  cancelled delivery, invalidation, timeout or cache stop cannot return
  either early. If submission itself fails there is no job to wait for.
  `asyncio.wait` can release the delivery worker when the window becomes
  obsolete without cancelling the underlying work. An abandoned exception
  is still observed.
* A reserved render slot does not imply a free physical thread. A job
  behind unrelated work can outlive its own opportunity before it starts.
  Withdraw both the waiter and its permission to start. The loop signals
  a future and sets a thread-safe flag. Immediately before taking an
  exposure the executor tests the flag and the original half-open interval,
  even if the loop has not fired the timer yet. No worker reads client
  state. Already started work may still finish. With a deliberately
  blocked single thread, cancellation, shutdown, reconciliation and
  expiry all suppress the first draw. A current control draws once.
* The observation order stays scheduler (scheduled pulses only), timeline,
  message, rebirth, guild database, omitting unused locks. No guild lock
  spans the shared database lock. Delivery takes lane then slots. Only the
  short routing merge takes message then guild database. Both lane and
  delivery permits are free during optional CPU work. No biological writer
  waits for a media job or Discord call. The scheduled pulse may continue
  through other guilds concurrently.
* An ordinary failure after a missed opening uses the existing backoff and
  reconnect rules. If the last worker is cancelled before entry, another
  drains accepted IDs in FIFO order. Cancelling a running delivery or
  interrupting a reanchor that consumed the return timer hands the still
  back to the ordinary queue. A cancellation confined to a child operation
  follows normal backoff. The dirty bit coalesces repeated requests. Joining the
  outbox includes one loop turn for that last refill. Shutdown stops new
  work, drops queued IDs and discards windows. At startup only the current
  still is eligible.

### One message, two media identities

The [projection switch](../render.py) remains `firstlight/2` for a closed
living seed, `aureole/1` for growth and `rings/1` for annual sections.
`nord/85070cc` stays in the archive. Static keys are unchanged. The grown
key includes the Clearwater and renderer versions, Python, Pillow and
zlib identity, dimensions, body digest including the guest, exact water,
root spread, wind and UTC quarter. Seasons do not enter the seed or ring
keys.

| Value | Meaning |
| --- | --- |
| `Event` | Which single observed opening this writer may offer |
| `media.fingerprint` | Digest over `vesper/animation/1`, kind, static key, GIF, dimensions, requested hold vector, palette sample indices and shared palette version |
| `content` | SHA-256 of the bytes actually sent |
| `panel` | Digest of `panel/v1`, the embed dictionary and the referenced filename |
| `alt` | Digest of the actual attachment description |

Time remaining never changes these identities. The same image can keep
its existing attachment while new words require an embed-only edit. Keep
the static LRU at 32 entries, 8 MiB total, 1 MiB per entry, 900 s lifetime.
A matching confirmed receipt bypasses the byte cache altogether. No clip
enters it. Matching words alone never prove a matching image.

The existing message moves from `attachment://plant.png` to
`attachment://plant.gif` and back, one replacement attachment per edit.
Only PNG can create a message. Require View Channel, Send Messages,
Embed Links and Attach Files for a local positive permission check.
The replacement supplies the matching description and a single
`discord.File`. The pinned discord.py 2.7.1 serialises the file part as
`application/octet-stream` for both formats. There is no custom per-file
MIME parameter. Check actual GIF89a or PNG, extension, the Discord
attachment's `image/gif` or `image/png` when reported, and alt text.
Compare the returned attachment length with the number of bytes when
we have them. A cached receipt alone carries a digest, no byte count.
The metadata cannot prove what a remote client downloaded.
Require the edited message ID, the bot as author and one matching panel
before starting the display clock and before confirming edits back to PNG.
Check title, description, footer text, colour and ordered fields including
inline status. Only a cross-section has any fields. Check that the image
refers to the one file. Accept the submitted URI or
the HTTPS URL of the returned attachment or its proxy, ignoring changes
to the signed query. A filename match alone cannot identify the image.
Verify that transport contract again on library upgrades.

The [round trip](../tests/test_vesper_attachment.py) substitutes a local
session for the service. It parses the actual multipart bytes and
checks the payload, file part and receipt digest on both edits. A
synthetic 200 response passes through the library's `Message` parser.
Changing only the query is accepted. Returning an image from a
different attachment on the way back leaves the edit unconfirmed
until another PNG replaces it. Repeat the test after a gateway deletion.
Only the current static portrait may replace the missing post. Its
multipart body disables mentions, uses a nonce, and has no text or
buttons. All four trials send the GIF once.

On a static POST confirm the destination first. Without a valid message
ID and this bot's authorship the durable `creating` marker remains. The
existing bounded history search must identify a unique post before any
repair. If the destination is known but the attachment or panel is wrong,
keep its ID with `editing` and repair that post. Neither ambiguity permits
a second creation on retry. Both the positive and negative POST paths
preserve the rest of the plant row and the biological journal.

The existing `editing` receipt is committed before the optional PATCH.
The file wrapper permits a single initial `reset(seek=0)` after the
library's rate-limit waits. It checks the original marker, permissions,
target and deadline at that boundary. Take the monotonic reading last.
Time spent checking the picture belongs to the 90 seconds. A test clock
reaches exactly the cutoff during that read and only a PNG goes out.
Ending the read 1/2,048 s earlier allows one GIF. The pinned retry loop must fail
closed on a subsequent rewind. An offline HTTP test gives the real
library a synthetic 429, observes one dispatch and no second upload.
A lost response, cancellation or failure to store the acknowledgement
leaves ordinary recovery responsible for the attachment.

Startup and reconnect never read historical events as work. Even a
surviving `sent` record has a distinct media key. Reconciliation checks the
remote ID, author, name, attachment count, type when present, description
and panel against the static contract. A remaining GIF or uncertain edit
requires current PNG replacement. A correct PNG with a stale image
reference needs only an embed edit. If history is forbidden, an edit can
probe the old message. Check the returned file even then. An inconclusive
PATCH leaves `editing` in place and enters backoff. A failed fetch, failed
render or superseding step cannot make a forced check disappear behind a
recent local receipt. This adds no GET to an ordinary edit. The response
proves neither the remote bytes nor the image displayed by a client.
A missing message follows normal static repair.
Uncertain message creation still uses Clearwater's history check. No extra
life event, database table, user identifier, retained historical GIF,
delayed animation retry or migration was added.

## A light that travels once

**The camera sees one biological instant.** At the first extension, the point
of interest moves from the new vessel into the folds and out along the veins.
The body stays suspended in the same room. A leafless extension keeps the
response on the vessel. At flowering, the eye of each visible cup gathers a
small amber light. A wider, softer reflection is the last thing to fade.
Ordinary light, posture and inherited flower colour remain present throughout.
The pre-transition PNG beside a strip gives context. It is never a GIF frame.

[Compare the two studies](../assets/reviews/vesper/treatments.jpg).
*Unfolding* on the same body isolates already visible direct light. It begins
with a reduced contribution and eases back to full exposure. This makes a
fine control for vessel and cup selection. At small sizes I often see a
darker still followed by the normal one. It also asks a viewer with autoplay
off to accept the darker view for the entire hold. *Resonance*, the selected
study, keeps the full portrait at both ends and moves a small part of the
**optical scatter**. The travelling highlight is easier to follow along the
wide fan than on the almost bare stem. A fixed halo gives the eye a place
to rest. There is no orbit animation, camera zoom, petal inflation or
interpolation between body graphs.

### One scene, four optical responses

[The observer](../vesper/motion.py) uses the ordinary
[Aureole exposure and focus](../aureole/scene.py). The shared path still
analyses the actual host and any guest, projects the immutable anatomy,
sorts marks by depth and resolves their material once. A plain
[Canvas](../jadeweave/composition.py) passes each organ straight to its
existing deposit operation. The observing plate additionally traces which
photons can contribute to this opening. Work at twice the linear resolution
is reduced on the original grid.

For material alpha `α` and an already attenuated, local source sample `s`,
a tagged channel follows `D' = (1 − α)D + αs` in painter order. Untagged
material has `s = 0`. Nearer surfaces attenuate the trace even when they emit
nothing. Fire a response only if something survives the reduction. A seed
head, passenger, scar or root can occlude a flower, but never becomes one.
Dead tissue may catch light scattered by a neighbour. Its own source stays
zero. None of the signal planes is added to the biological light field.

* **Growth.** Take green from the vessel and leaf sources. Resolve each blade
  along its actual direction `(sin θ, −cos θ)` from the blade origin. The
  perpendicular bow cancels in that projection. A 512-sample lookup splits
  green `g` along normalised length `t` into a distal share `d` and `g − d`.
  The weight is approximately `S((256t − 25.6)/170)`. Start at about 10% of
  a blade, reach full weight near 76%. A fine and a broad blur keep the
  veins recognisable. Residual vessel and inner contributions of 30% and
  28% soften the two handovers. Without leaf signal the same vessel simply
  diffuses over 4.5, 6.8 and 10.1 pixel radii after the first softening.
* **Flower.** Trace red from the existing warm nectar source only. All three
  views share the same centres. Inner, intermediate and outer responses
  use a compressed core, then successively wider kernels. Keep some core
  in both wider responses so the cup stays anchored. This keeps a solitary
  bloom visible without merging a group into one broad white source.
* **Bound.** A spread is a Gaussian followed, where specified, by the
  saturating transfer `1 − exp(−kx)` on normalised samples. Radii are in
  Jadeweave pixels after reduction. Gains and RGB ceilings are grouped in
  `_scatter`. They are camera parameters calibrated on the filmstrips.
  Screen blend `a + (1 − a)b` has remaining headroom `(1 − a)(1 − b)`.
  Direct light, material extinction, global source power and anatomy remain
  the ordinary values. The effect deliberately redistributes apparent
  brightness. It makes no claim to a physically conserved photon count.

Build the quarter's [room](../aureole/portrait.py) once with its sky,
particles, inherited gold and ripples. Evaluate a rest exposure `R` and
three responses using [the normal pool reflection](../aureole/water.py).
The mirror projects material `M` and the directly lit body `L` once. It
holds the surface drift, depth gain and refracted material. For each
scatter view `D`, project and invert that view vertically with the same
compression. Scale it by 0.40 to get spill `S`. Refract the increment
`screen(L,S) − M` through the same water. Place that and the fixed
material on the underlying room in the ordinary order. An unlit surface
can still reflect as silver.

The pool writes only at and below row 508. If the direct crop ends at
or before 508 (exclusive), it and the reflection affect disjoint pixels.
Apply direct transmission once to the private room. Otherwise repeat that
placement **after** each of the four reflections. A one-row overlap is
enough to make the order matter. Apply the corresponding diffuse light
last, always. The [seam test](../tests/test_vesper_motion.py) covers
one pixel clear, contact and one or four pixels of overlap.

Keep only `R` and three non-negative RGB increments `H, B, E` over `R`.
No drawing commands, mutable plant state, mirror or body graph survive
in the resulting frame sampler.

### Time and endpoints

Let `C(x) = min(1, max(0, x))` and `S(x) = C(x)²(3 − 2C(x))`.
The normalised phase `u` is an explicit finite real in `[0, 1]`.
Use `L(x,y,t) = (1 − t)x + ty`, channel by channel.

```text
a = S(u / 0.29) · S((1 − u) / 0.415)
b = S((u − 0.10) / 0.34)
c = S((u − 0.39) / 0.33)
I(u) = R + a · L(L(H, B, b), E, c)
```

The first transfer starts during the rise. The second overlaps it near
`u = 0.4`. The longer fall starts at `u = 0.585` while the light is
still travelling. Each coefficient of an increment is non-negative.
Their sum is `a ≤ 1`. Each endpoint image `R + H`, `R + B` and `R + E`
fits the channel range, hence so does their weighted mixture with rest.
The continuous envelope has zero slope at the joins. The raster uses
Pillow blend, a rounded gain table and bounded byte addition. Both
endpoints return explicit copies of the untouched still. A single set of
weights also drives the water. It interpolates already composed reflected
responses, which can differ slightly from re-evaluating a nonlinear
reflector at every intermediate gain.

#### How much of the reflection survives

In a separate offline check I retained each of the 14 exposures and one
over-budget flowering (`boundary`, 24,601 nodes). Repeating the complete
reflection and placement at rest and for each of the three increments
gave the same four responses in all 15 cases. Then I mixed the scatter
fields first, applied the screen operation and projected the water anew
at each sample. Against that control the largest channel difference
before quantisation was three on a scale of 255. Just one pixel at one
of 255 sample times exceeded two. At both ends the pictures agreed
exactly.

To separate reflected light, repeat each path with the reflection
held at rest and subtract. This keeps changes in light on the body,
even over water, out of the comparison. The isolated contributions
differed by at most two levels. That matters for a very faint effect.
For `wait` the peak area of the reflection was 755 pixels with the
chosen mixture, 1,053 with the control. There was no support above
row 508, taking the top row as zero.

After quantisation I held the actual palette, spatial threshold, moving
mask and background fixed and compared the decoded GIF at each time
with the same picture mapped with the reflection held at rest. The
full-image mapping was separately verified against the decoded RGB.
Differences remained at 75,394 of the original 220,466 pixel-times and
nowhere else. Adjacent palette colours can differ by up to 14 channel
levels here. This test measures preservation of the signal, not how
many changes an observer can see.

<details>
<summary>Optical check at 17 times per subject</summary>

Max and mean absolute error compare the mix with the direct control,
in channel levels before encoding. The mean pools the three channels
only at pixel-times where either result differs from neutral (rest for
the whole picture, black for isolated reflection). Water pixels and
step are the independent peak count of affected pixels and the peak
channel contribution from the reflection. The last column is the peak
number of pixels still affected in the GIF. Even a single level counts.

| Case | Full max | Full MAE | Water pixels, mix / direct | Water step, mix / direct | Water max | Water MAE | GIF pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 3 | 0.358 | 4096 / 4055 | 7 / 7 | 2 | 0.375 | 1697 |
| fork | 2 | 0.366 | 4543 / 4567 | 5 / 5 | 2 | 0.376 | 1644 |
| fan | 2 | 0.363 | 3713 / 3600 | 5 / 6 | 2 | 0.387 | 1404 |
| wait | 2 | 0.315 | 755 / 1053 | 4 / 4 | 2 | 0.344 | 235 |
| lean | 2 | 0.350 | 2307 / 2296 | 6 / 7 | 2 | 0.376 | 816 |
| fold | 2 | 0.367 | 4592 / 4573 | 6 / 7 | 2 | 0.378 | 1728 |
| veiled | 2 | 0.285 | 465 / 403 | 4 / 5 | 2 | 0.271 | 124 |
| single | 2 | 0.301 | 450 / 406 | 4 / 5 | 2 | 0.312 | 157 |
| crown | 2 | 0.320 | 2678 / 2509 | 6 / 6 | 2 | 0.307 | 1009 |
| cups | 2 | 0.316 | 2148 / 2004 | 6 / 7 | 2 | 0.327 | 725 |
| cluster | 2 | 0.322 | 2678 / 2531 | 7 / 7 | 2 | 0.331 | 1033 |
| late | 2 | 0.313 | 2290 / 2089 | 5 / 6 | 2 | 0.286 | 724 |
| bare | 2 | 0.167 | 372 / 382 | 2 / 2 | 1 | 0.130 | 93 |
| long | 2 | 0.311 | 1639 / 1523 | 5 / 6 | 2 | 0.304 | 553 |
| boundary | 2 | 0.315 | 2459 / 2277 | 6 / 7 | 2 | 0.297 | 843 |

</details>

Sample `u = i/16` for `i = 0…16`. The first image holds 360 ms, the next
15 each hold 170 ms and the last holds 690 ms, totalling 3.60 s. These
are deliberate pauses around a regular phase grid. The encoded schedule
can merge adjacent identical pictures, preserving duration. The 20 s
restoration timer is independent of every one of these values.

## A still sky and a moving vein

[Stem](../assets/reviews/vesper/colour-stem.png) ·
[Cups](../assets/reviews/vesper/colour-cups.png) ·
[Decoded measurements](../assets/reviews/vesper/manifest.json)

The [encoder](../vesper/media.py) makes **one GIF attempt at 480 × 600**.
Keeping the static grid gave fine roots and narrow veins enough room, with
no size jump on return. Each output gets a single chronological pass.
No `NETSCAPE2.0` loop extension is written. In particular, `loop=0`
would request infinite repetition. The local decoder sees no loop key.
Playback policy and the frame shown when motion is disabled still need
real clients. Each endpoint shows the complete poststate.

### Palette and differences

1. Take every other pixel in each direction from phases 0, 6/16 and 9/16,
   with nearest-neighbour sampling. Centre each six-bit colour cell at
   `4 floor(x/4) + 2`. Give each occupied cell `1 + floor(√count)` votes.
   Ordinary population weights let the dark field crowd out a handful
   of pale veins and petals. Use Pillow's median cut with `kmeans=1`
   and 255 visible entries for the whole clip.
2. On pixels with **zero increment in all three bases**, use the result of
   Floyd–Steinberg diffusion on the resting portrait once. Everywhere else
   use a fixed two-by-two threshold `[[0,2],[3,1]]`, added with saturation
   before mapping without diffusion. This small positive offset also
   compensates for the lower-corner lookup on the six-bit grid. Identical
   RGB at a position maps to the same entry throughout. Ordered texture
   survives close inspection. The vignette and sky stay calmer than with
   this threshold across the whole picture.
   The [bounded implementation](../tests/test_vesper_media.py) takes the
   union of nonzero channels across all three responses. Its smallest box
   covers disconnected reflections and internal gaps too. Compute the
   palette samples and the one diffusion on the full grid. Crop all four
   registered fields and the fixed threshold at the **same coordinates**.
   Mixing, rounding and the remaining lookups are pointwise, so no
   neighbourhood is lost. Paste into copies of the diffused sky through
   the original support mask. Gaps retain their original indices. The
   first and final frames keep exactly the same shape and palette.
3. Save a full opaque first image. Compare successive indices by subtraction
   modulo 256. Zero means equal, regardless of subtraction order. In later
   frames make unchanged pixels transparent using index 255 and keep the
   previous composite (`disposal=1`). Explicitly pad the **target table**
   to 256 entries. During development a shorter table allowed Pillow to
   remap a transparent change to index zero. Check composited pixels against
   the intended indexed frames in the [decoder test](../tests/test_vesper_media.py).
4. Adjacent equal views share their hold. Reject fewer than 12 pictures,
   an inconsistent frame count, wrong geometry, a loop extension or a file
   over 1 MiB. The ordinary route recovers with a fresh PNG after rejection
   or exception. There is no format search on the bot.

### Short brightness steps

A common table protects the background. It also discards small changes
and can make a tiny change inside a vein look much larger. A separate
offline comparison uses the 14 Resonance sequences and the six extremes
selected below, including the oversized rendering control. Expand holds
to the 17 original phases. There were 3,663,339 pixel changes across
320 consecutive pairs in the sources, 1,563,222 in the GIFs and no
change at a position with unchanged RGB across that pair. At 216,236
positions and times a largest channel step of just 1 or 2 became at
least 8 in the GIF. In 41 it exceeded 32.

For each of 300 overlapping triples, measure Pillow `L` on the RGB bytes,
approximately `0.299 R + 0.587 G + 0.114 B`. Ignore triples where this
source grey already has a strict local peak or trough. Count a new one
if the middle GIF grey exceeds **both** neighbours or falls below both.
Use the smaller distance to the two neighbours. At each smaller size
resize both RGB sequences separately with Lanczos before taking grey.
The last two columns give the most simultaneous occurrences in one image
and in any 3 × 3 window in one image.

| Width | Pixel triples | ≥4 | ≥8 | Largest step | ≥8 in one phase, max | ≥8 in 3 × 3, max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 480 | 86400000 | 18552 | 1356 | 20 | 52 | 3 |
| 240 | 21600000 | 108 | 0 | 6 | 0 | 0 |
| 120 | 5400000 | 0 | 0 | 3 | 0 | 0 |
| 96 | 3456000 | 0 | 0 | 3 | 0 | 0 |
| 48 | 864000 | 0 | 0 | 2 | 0 | 0 |

At native size the 1,356 larger excursions occupy 1,099 distinct
positions across the clips. In [one cup](../assets/reviews/vesper/single-resonance.gif)
at zero-based (132, 188), phases 06–08 have greys 229, 228, 228 in the
source and 236, 216, 236 in the GIF. The last blue byte went from 207
to 208. The lookup switched back. The effect is local and attenuates
with reduction. No threshold here is a perceptual guarantee. Keep
the bright edge of a single cup in the native-size client review.

### Actual container comparison

Two matched 17-sample RGB inputs, one extension and one flowering, through
[the study encoders](../scripts/vesper_study.py). Each cell gives
**stem / cups**. Error is the mean absolute byte difference over RGB channels,
pixels and sample positions. Spill counts pixel transitions present in the
decoded sequence where the two ideal RGB values are equal. A pixel can
count at more than one boundary. Lower spatial error alone can hide a
large amount of false motion.

| Treatment | Encoded bytes | Mean error | Worst channel | Spill |
| --- | ---: | ---: | ---: | ---: |
| Shared, mixed mapping, selected | 320,686 / 248,001 | 1.73 / 1.71 | 24 / 33 | 0 / 0 |
| Shared, plain lookup | 263,266 / 186,418 | 1.66 / 1.64 | 20 / 30 | 0 / 0 |
| Median cut of rest alone | 204,499 / 160,423 | 1.55 / 1.49 | 62 / 64 | 0 / 0 |
| Ordered everywhere | 292,879 / 217,500 | 1.86 / 1.85 | 20 / 33 | 0 / 0 |
| Diffuse each frame | 1,119,034 / 1,164,441 | 1.76 / 1.72 | 30 / 36 | 701,096 / 794,887 |
| Independent palettes | 1,680,486 / 1,905,087 | 1.19 / 1.09 | 62 / 64 | 627,572 / 419,808 |
| APNG | 1,509,864 / 2,137,648 | 0 / 0 | 0 / 0 | 0 / 0 |
| Lossless animated WebP | 726,972 / 554,946 | 0 / 0 | 0 / 0 | 0 / 0 |
| Animated WebP at 88 | 144,354 / 134,854 | 1.33 / 1.33 | 44 / 38 | 426,134 / 358,268 |

Plain and single-view median cut use a one-level lookup offset. The plain
image saves bytes but exposes contour bands. The plain median palette loses
too much peak colour and suppresses many small changes. Full diffusion and
local palettes visibly disturb areas away from the light. The ordered
method alone leaves a regular pattern across a large, smooth field.

Both full-colour lossless controls decode exactly here. APNG exceeds the
cap twice. Lossless WebP is the strongest fidelity control and fits on
these two examples. Both WebP encodes use method 4 and quality 88. The
lossy one is economical but moves quiet pixels. These three containers
use `loop=1` for a single play. GIF is the provisional delivery choice
because its local files fit with headroom, put the movement in the
intended organs and offer a practical first client test. This is no
claim of universal Discord support. Do not select another encoder on the
fly when the client cannot display the intended result.

## A voice passed through the seed

[Read the twelve portraits](../assets/reviews/vesper/voices.md) ·
[Follow a mutation](../assets/reviews/vesper/voices.md#twelve-actual-successions) ·
[Exact states](../assets/reviews/vesper/voices.json)

> I feel at ease in the light. The grain runs deep in me.

> There is some water left in me, and a little thirst. My oldest wood has had some time to settle in.

> My thirst makes very little sound. My shape has taken time.

The first plant is in steady water. The second and third share the same dry
reading. Even across a change in condition the first tends to notice light,
the second water, the last quiet. Those images belong to the plant. Silence
says nothing about a channel, its visitors or the frequency of their visits.

### A biological state first

The unchanged [`read_state`](../voice.py) reads the seed, generation, mood,
chapter, biological bloom, setting of seed, presence of the epiphyte and
vividness. A dead body speaks of dead wood at any moisture. Below eight main
nodes a living plant speaks as a seedling or, after the first generation, as
a successor. A dormant seed and the first small extension can sound exactly
alike. An opening on screen has no literary input.

For larger living plants, the lower bounds of parched, withered, dry, steady
and lush are 0, 0.08, 0.15, 0.40 and 0.75. The seven chapters begin at 1, 8,
40, 150, 500, 1,200 and 2,800 nodes. A chapter measures accumulated size,
including old losses. A large body may be entirely without growing tips.
Neither a water reading nor a size class makes a promise about new growth.
The ordinary passage has one condition sentence, then one body sentence
except in the smallest chapter or at death.

* A flower line needs a living plant in a biological season. On the panel
  require at least one flower on the active tips, using the same selector
  as the alt text. Vivid means intensity at least 0.6 during a season.
  Describe colour, never an inferred number of blossoms. Tip turnover can
  silence this one line while the state and every other word stay fixed.
  Surviving light in the rendered image is an additional condition for motion.
* Setting seed is a past act, independent of how many heads remain today.
  Hosting describes a second body. Neither is evidence for current vitality
  or future reproduction. Keep their two lines in that order after the bloom.
* The original panel priority remains death, germination, rebirth, rings,
  dieback, bloom, drought, thirst, hosting, flourishing, steady. The annual
  heading and passage use the previous independent seed and year keys.
  The shared current milestones below them inherit the new words on both
  views. The annual image, accent, readings, footer and alt text retain
  their own contracts. Presence and operational language are unchanged.
  The shared footer and instruments still print `1 days` at exactly
  one whole day, visible in the bare stem control. Review the inherited
  singular separately to keep this comparison of instruments exact.

### Three independent traits

For a valid `0 ≤ seed < 2⁶³`, write `aᵢ = floor(seed / 2^(7i)) mod 128`. Use the existing `structure.genome_from_seed`.
These are editorial readings of physical attributes. They confer no
fitness, vigour or precedence.

| Allele | Decoded coordinate | Cut | Result in increasing order |
| --- | --- | --- | --- |
| 8 | Bloom hue `a₈/127` | ⅓, ⅔ | Light 0–42, water 43–84, quiet 85–127 |
| 3 | Internode length `8 + 5a₃/127` | 10.5 plant units | Brief 0–63, flowing 64–127 |
| 0 | Branch angle `26 + 24a₀/127` | 38° | Form 0–63, time 64–127 |

No threshold lies on a discrete value. There are twelve profiles. Each
holds `h × 64² × 128⁶` seeds, with `h` equal to 43, 42 or 43 respectively.
The short interval between nodes suggested a short breath. A plant's
accent colour suggested the recurring image. In the second sentence a
narrow angle draws attention to form, a wide one to the passage of time.
This division lets an actual single-gene mutation move at most one trait.
A change inside a band or on any of the other six coordinates preserves
the entire profile. A hash of the whole seed for the profile would lose
that property.

### Selection within the family

The edition is **`vesper-voice/1`**. Every heading and sentence is written
whole. For each permissible pool divide the entries into contiguous,
disjoint blocks. Reject an uneven partition or fewer than two variants
per block. The following indices start at zero.

| Domain | Block index | Variants in each block |
| --- | --- | ---: |
| Title for this mood | register | 4 |
| Condition for this mood | 2 × motif + cadence | 3 |
| Founder greeting | 2 × motif + cadence | 2 |
| Body for this chapter | 2 × register + cadence | 3 |
| Modest or vivid bloom, seed or guest | 2 × register + cadence | 2 |

The intention is a short sentence of 3–8 words or a longer one of 9–17.
The heading is outside the cadence rule. A primary trait chooses a family.
The rest of the plant's identity can change only the variation **inside**
that family for a fixed state. Join these fields with one ASCII `|`,
in order, in UTF-8. Use decimal numbers without padding and `0` or `1`
for flags.

```text
version | seed | category | mood.value | chapter.value | generation | blooming | seeded | hosting | vivid_bloom
version | seed | germination
```

The spaces above are for reading only. Categories are `title`, `mood`,
`chapter`, `bloom`, `seed` and `epiphyte`. The second key is the separate
founder greeting. Interpret eight bytes of BLAKE2b as an unsigned big-endian
integer and take its remainder by the block width. There is no rotating
counter, wall time, process hash, player, text sample, audio, salt, animation
phase or message ID. The full state can change the variation. It need not
do so. The signature is lazy and reused only inside that transient reading.
There is no global voice cache, stored idiolect or new field in the key.

### Hearing descent

The following actual successions compare the same chapter in steady water on both
sides of biological succession. [The record](../assets/reviews/vesper/voices.json)
also gives the last and first utterances at death and rebirth.

| Changed coordinate | Parent | Child |
| --- | --- | --- |
| Length 17 → 90 | I have enough under this light. My lower wood carries some weight. | There is an even light on me and enough water within. My shadow has a shape of its own by now. |
| Hue 19 → 62 | There is an even light on me and enough water within. My shadow has a shape of its own by now. | I have enough water to let it move at its own pace. I can follow the grain from my base through every turn. |
| Jitter 69 → 116 | I have the water I need. My shape has taken time. | The water sits well in me. I have been here a while. |

The first lengthens both sentences while keeping light and form. The next
changes the recurring image. Both sides of the last pair remain short,
concerned with water and time. Two of the twelve actual pairs even share
a whole passage at the comparison point. Generation also changes on true
succession. Nine separate controlled substitutions hold the state fixed
to isolate the genome.

[Language checks](../tests/test_vesper_voice.py) walk all 512 genetic
corners, each allele at all 128 values and the permitted sentence pairings.
Across 3,240 pairs the passage fits 160 UTF-16 units. The two sentences
share no three-word run. Counting and vocabulary checks can catch
mechanical defects. They cannot establish a convincing voice. Short lines
occasionally repeat the same opening pronoun. A register grounded in time
can be hard to hear from a single title. The longer sentences can give a
small dry plant more composure than a reader expects. Read across states
before judging a single line or deciding whether relatives sound alike.

### Reading the lines together

A separate editorial pass takes the product of the sentence families,
including alternatives which no single seed need choose together. For
12 profiles, enumerate one sentence with applicable notes (396),
two sentences with applicable notes (24,192), and the unchanged annual
retrospectives with possible current notes (1,440). This gives 26,028
combinations or 109,872 with the respective headings. These are counts
of selections in a conservative superset, not distinct utterances or
observed frequencies. Test the actual selector on grown plants too.

The check covers 110 families and 324 distinct lines. The longest
one-sentence, two-sentence and annual bodies including notes take
157, 281 and 273 UTF-16 units respectively. None of the tested
combinations repeats a three-word sequence across sentences or notes.
These bounds describe these families and this version only.

A real overlap matters more. Grow seed `0x230003a00adb004d` for 721
fully wet steps. Record one complete eligible year after step 720 and
show its first ring. The retrospective says “I keep no memory of any
of it. The wood does that for me, and it does not flatter anyone.”
An early Vesper note about remembering seed contradicted it. The new
line reads “🌰 The day I first set seed belongs to my story.” It also
appears on the ordinary portrait. No dedicated annual line changed.

## Client review

### Offline contract

The Discord assumptions here follow the official references for
[messages and attachments](https://docs.discord.com/developers/resources/message),
[file upload](https://docs.discord.com/developers/reference),
[interaction responses](https://docs.discord.com/developers/interactions/receiving-and-responding),
[images and GIFs](https://support.discord.com/hc/en-us/articles/211866427-How-do-I-upload-images-and-GIFs)
and [Reduced Motion](https://support.discord.com/hc/en-us/articles/360040613412-Reduced-Motion-Setting)
supplied for this offline work. Those pages were not refreshed over the
network. Verify current limits, permissions and transport behaviour again
before release.

There are still three commands, `/plant`, `/epiphyte-channel` and `/help`.
The public flower or extension changes the one living attachment and
image URL, within the existing full portrait embed. The regular heading,
passage, accent, footer and absence of public fields do not explain the
animation. The existing annual section is the only public instrument row.
The optional attachment description starts with one factual sentence,
“Light briefly traces the first shoot.” or “Light briefly highlights the
plant in flower.” The normal description of the poststate follows. No
announcement, new mention, extra author attribution or playback button
accompanies that change.

The private command defers ephemerally before collecting a drawing,
deriving the voice, describing the body or requesting pixels. Its two panels
share the same still and biological instant. The Readings button exchanges
the full image for the existing thumbnail and the literal instruments.
Expiry, author checks and channel repair retain their existing roles.
A repair can replace a public GIF with a current PNG. It cannot change
water, advance a step, create another opening or repeat the old one.
No message content, personal activity history or voice audio enters either
the voice or the animation.

### When the guest outgrows its host

A guest is a second organism. The host can lose all its tips while
the guest is still dormant. On the return of water the host can remain
alive without gaining a node. The guest can grow. The literary state
knows only that the host carries another plant. None of its eight
host lines depends on size or presumes a living guest.

For attachment descriptions retain “smaller” only below both the host's
node count and the 2,800-node class at which a plant can itself qualify
as a host. This uses the existing coarse size scale. It makes no
estimate of projected area. The description still distinguishes a dead
guest. Both counts are available in constant time.

One synthetic check used seed 0, 2,090 steps at 0.60 and hourly decay
through settlement at step 2,160 until the host lost its tips at 2,186.
Raise the reading by 0.05 after each hourly decay up to 0.95 and hold
it there for another 12,000 steps. At 14,213 the host still has 6,062
nodes. The guest has 8,963 and its projected span is greater in both
dimensions. The new note is “🌿 My branch holds a second plant.” The
attachment ends “A second plant clings to it.” Body, image key, PNG and
instruments match the merge. A prior attachment that says “smaller”
here needs one replacement to correct its description. A change to
the embed words alone can still retain the file.

### Independent decoding

All encoding, comparisons with the true-colour reference and checks
required by the project use the installed Pillow build. As a separate
offline viewing check, Chromium 156.0.8078.79 opened the 32 original
studies and six supplementary films through `ImageDecoder`. For each
image the viewer cleared the canvas, read back 480 × 600 opaque pixels
and compared a hash of their RGB bytes with Pillow's **decoded** image.
A match for a lossy file means the two readers agree on how to reproduce
it, including the loss.

| Format | Files | Matching images | Matching seeks |
| --- | ---: | ---: | ---: |
| GIF | 32 | 539 / 539 | 128 / 128 |
| APNG | 2 | 34 / 34 | 8 / 8 |
| WebP lossless | 2 | 34 / 34 | 8 / 8 |
| WebP lossy | 2 | 34 / 34 | 8 / 8 |

All 641 start times and holds matched. Each track reported zero
repetitions after the initial play and rejected a request one past
the end. Four non-sequential reads per file revisited the second, last,
middle and first images after a complete forward pass. None required
a live service. The browser is neither a project dependency nor an
encoder. This check covers decoding and the timeline in the files. A
client can still choose a different presentation.

### Measured text budgets

The paired check uses all 294 literary readings and the 28 before and
after portraits. Try each with zero, one, seven and 100 ring marks. It is
a presentation stress test, including combinations that do not occur at
that age. Each of the 1,288 factual embeds, underlying fields, static
descriptions, keys and help pages matched the merge. Application commands
and default intents also matched. These are independent maxima in UTF-16
code units. The final row tests both motion introductions across all
14 optical examples, including the offline size control.

| Surface | Count | Title | Description | Footer | Total | Alt | Fields |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Readings | 1,288 | 8 | 101 | 61 | 372 | 273 | 9 |
| Ordinary | 580 | 28 | 208 | 61 | 292 | 273 | 0 |
| Annual | 708 | 39 | 219 | 61 | 405 | 120 | 3 |
| Opening | 14 | 23 | 152 | 32 | 202 | 278 | 0 |
| Platform limits | | 256 | 4,096 | 2,048 | 6,000 | 1,024 | 25 |

Use the tighter project checks, including under 400 for the combined
literary paragraph, under 1,000 for the tested full embeds and an
attachment description that fits without cutting the original text.

### Before any public activation

Keep the GIF switch off pending explicit approval. The following needs
an authorised test guild and controlled synthetic lives. Do not replay a
real community's old event or point an uncommissioned tree at a live store.

1. Recheck the platform references, library rewind semantics and granted
   permissions. Use a disposable message and compare the ordinary still
   with the same poststate after the light has passed. Check author,
   attachment, MIME, embed resolution, filename and description together.
2. On desktop, browser, iOS and Android record version and settings.
   Inspect both kinds of opening at ordinary width and in a small preview.
   Check the first displayed image, dark gradients, fine colour, reflection,
   clipping, one-pass timing and the absence of an autonomous replay.
   Check the render after scrolling away and returning.
3. Disable image autoplay and enable Reduced Motion, separately and
   together. Verify that every client still shows a complete portrait.
   Read each attachment with a screen reader. Do not force client playback.
   Verify the private PNG and Readings before, during and after a public
   clip, including a viewer who has joined late.
4. Measure time to request and to see a fresh still. Exercise an edit
   during water change, reconnect, permission loss, a rate limit, a lost
   response and a stopped process. Reconcile through an empty cache on
   restart. Check the original message and updated alt text. Verify a
   subsequent ordinary tick can skip with the new confirmed receipt.
5. Reject activation on unreliable playback, missing descriptions, repeated
   playback, image proxy artefacts, stale attachments or unacceptable load.
   Keep the PNG route. The operational rollback is to stop the process,
   unset `EPIPHYTE_VESPER_GIF` and restart with the same commissioned
   database. In this project's Compose setup, remove the flag from `.env`
   and recreate the stopped writer with the same data volume. A simple
   `docker compose restart` retains the old environment. Ordinary
   reconciliation repairs an earlier GIF even when admission is disabled.

Neither the local GIF decoder nor the mocked HTTP request observes
Discord's CDN, resizing, moderation, remote edit order, screen reader or
client preferences. Local tests establish the inputs and recovery behaviour
we control. Human review of both the artwork and the words remains open.

## Historical boundary

The application still keeps one authoritative living host per configured
guild. The passenger belongs to its body. A portrait, a ring or a
sentence can never become a second source of life. No changes to
growth, genetic mutation, moisture decay, clock accounting, wind, voice
presence, per-person bounds, HMAC, calendar rules, succession or storage
format. No change to the body graph, authorisation of readings, retention
rules or schema. The same sparse event rows are required of the writer.
The new insertion check rolls a step back if the journal fails silently.
An optional lookup failure after a successful commit cannot roll it back.

The still renderer now exposes its existing water-adjusted flower dye to the
optical observer. Vessel, leaf and flower deposits have a named entry on
the canvas. In an ordinary drawing this forwards to exactly the previous
material operation. No extra source surface, render pass or motion
preparation runs on an ordinary view.

### Independent comparisons with the merge

| Evidence | Result in the measured build |
| --- | --- |
| [Firstlight references](../assets/reviews/lumenflow/firstlight.csv) | Regenerated both historical editions. All 72 current matrix PNGs have the original v2 bytes. The original 48 also equal v1. The other 24 retain the recorded difference. No change to seed rendering or compression. |
| [Aureole gallery](../assets/reviews/aureole/) | All 52 compact files and 988 original-size pictures match. These include 762 `aureole/1`, 172 `firstlight/2`, 36 `lumenflow/1` and 18 study views. 597 life recipes. Independent ordinary replay without diagnostic hooks covers 970. |
| [Earlier inputs](../assets/reviews/lumenflow/manifest.csv) | 588 life programs, 586 distinct serialised body digests, all 950 static keys match, 160 closed and 790 grown. Four quarter keys per grown portrait and a single closed key. |
| Closed extremes | All 512 corner seeds agree in static key, RGB and PNG. |
| Archive | 108 Nord cases at original transmission inputs and controls agree in dimensions, bytes and RGB. A re-render is a comparison. The stored portrait, body, parameters and digest remain the provenance record. |
| Annual | Five seeds, two ages, one, two, 17 and 100 ring marks. All 40 `rings/1` keys, decoded pictures and files agree across changes of water, root input and wind. All four quarters give the same result. |

A separate replay compares 790 grown views across the water refactor.
I rotated quarters across the inputs (198, 198, 197, 197). All 790
diffuse fields, projected materials, reflected light fields, final
RGB buffers and PNGs match the merge. The body rectangle overlapped
the water in 210 views. It was disjoint in the other 580. This is
one actual render per grown input in addition to the four key checks.

The two body inputs for each ring case are the newly germinated one-node
plant and that seed after thirty growth steps. The separate annual
heading and passage match across 512 corner seeds and six year counts
(3,072 pairs). A second paired comparison covers 1,512 readings across
seven seeds, eight growth points, nine water values and three year counts.
The frame, instrument panels, fields, footer, accent and descriptions
agree, with the original title and retrospective intact on all 1,134 actual
annual panels. Of these, 546 retain the entire body text. The other 588
change only the shared live milestone paragraph, now using exactly the
same current words below either heading. Keeping a second, older milestone
pool on the annual day could, for example, describe a seed head no longer
present. There is no new annual selection rule.

**Separate approval requested for the live paragraph on a ring day.**
In an additional comparison with seven identical test rings, seed 0 at
step 336, full water and default warmth is in its flowering season. It
has ten active tips but no selected flower. Both panels begin with
“🌳 The grain, laid bare” and the same retrospective. Only 1.5 continues
with “🌸 I opened because I could afford to, sparingly. When I no longer
can, I will close.” Vesper stops after the retrospective.

For seed 42, give 2,180 full-water steps at reaction warmth 0.82 followed
by 25 dry steps. Read at 0.9. The host set seed but no active tip remains.
Its guest has died and remains attached. Under the same annual heading and
retrospective, 1.5 says “🌿 A smaller thing grows on me. It does not trouble
me — I have the room.” Vesper says “🌿 I carry another plant.” This is why
the current paragraph should use the current evidence on either day.
These two examples are outside the 1,512-panel sample. Ring design and any
further integration belong to Lucent.

### Upgrade, backup and rollback

Use the [existing stopped procedure](../DEPLOY.md#firstlight-upgrade)
including backup, Firstlight and Clearwater in order. A commissioned
1.5 database needs no Vesper migration. Keep the existing identity key and
restore a consistent backup as a unit. The [upgrade regression](../tests/test_vesper_upgrade.py)
starts with the old fixture, commissions synthetic lives, commits a
flowering, backs up with a confirmed GIF, restores and advances the test
clock through downtime. Only current static repair is possible on restart.
A disabled Vesper process can do that repair before any binary rollback.
A newly restored old backup does not know about later writes or edits.
Do not infer missing history, overwrite an unreadable plant or label a
fresh rendering as a historical original.

## Read the evidence

[First extension](../assets/reviews/vesper/growth.jpg) ·
[First recorded opening](../assets/reviews/vesper/flowers.jpg) ·
[Two limits](../assets/reviews/vesper/limits.jpg) ·
[Still controls](../assets/reviews/vesper/stillness.jpg) ·
[Portraits and speech](../assets/reviews/vesper/voices.png)

### Fourteen real crossings

Every row starts at synthetic germination. The [driver](../scripts/vesper_study.py)
grows to the exact predecessor and advances the final hour separately.
It checks the unchanged transition classifier, living tips, absence of an
earlier flowering and the poststate organ predicate. It does not submit
these study files to an outbox. Six different seeds per group, two further
limits. The last row is a deliberate stress control outside live admission.

Read the strips from the original **before** PNG through decoded samples
0, 3, 6, 9, 12 and 16 to the current **after** PNG. The six middle cells
all belong to the same body. The JPEG sheets are guides to shape and
timing. For colour use the PNG details and the actual GIFs. The last
two columns show RGB error in byte levels against uncompressed frames.
The mean at the first **and** last image is against the static poststate
at the very same water, spread, wind and quarter.

| Life | Steps | Nodes | Tips / cups | Frames | Bytes | Mean / worst | Ends |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 0 → 1 | 2 | 1 / 0 | 17 | 320,686 | 1.73 / 24 | 1.73 |
| fork | 0 → 1 | 3 | 2 / 0 | 17 | 344,164 | 1.76 / 19 | 1.76 |
| fan | 4 → 5 | 2 | 1 / 0 | 17 | 287,517 | 1.70 / 25 | 1.70 |
| wait | 20 → 21 | 3 | 2 / 0 | 17 | 193,030 | 1.68 / 23 | 1.68 |
| lean | 1 → 2 | 2 | 1 / 0 | 17 | 234,390 | 1.61 / 24 | 1.61 |
| fold | 0 → 1 | 3 | 2 / 0 | 17 | 345,001 | 1.71 / 25 | 1.72 |
| veiled | 335 → 336 | 1,601 | 10 / 2 | 17 | 161,279 | 1.66 / 35 | 1.66 |
| single | 335 → 336 | 1,659 | 13 / 1 | 17 | 172,496 | 1.71 / 31 | 1.71 |
| crown | 335 → 336 | 1,950 | 16 / 15 | 17 | 263,573 | 1.74 / 22 | 1.74 |
| cups | 335 → 336 | 1,691 | 12 / 8 | 17 | 248,001 | 1.71 / 33 | 1.71 |
| cluster | 335 → 336 | 1,360 | 16 / 14 | 17 | 264,788 | 1.69 / 22 | 1.69 |
| late | 4,535 → 4,536 | 13,995 | 10 / 7 | 17 | 253,261 | 1.80 / 51 | 1.80 |
| bare | 44 → 45 | 2 | 1 / 0 | 16 | 157,127 | 1.65 / 30 | 1.65 |
| long | 23,835 → 23,836 | 84,520 | 13 / 13 | 17 | 227,027 | 1.69 / 32 | 1.69 |

All fourteen run for 3,600 ms. All have identical first and last decoded
RGB hashes. No pixel changed across an adjacent boundary with an unchanged
source RGB in this sample. That property says nothing about lost motion.
On the first stem, 131,822 decoded pixel transitions remain from 294,030
ideal changes. On the group of cups 65,244 remain from 155,622. Some small
increments stay in the same colour bin and the last two samples on the
bare extension merge into a single 860 ms hold. There is a small texture
change from GIF quantisation back to the full-colour still. In a live
return there can also be real water decay or another change of reading.

### What the eye can miss

* On the [growth strip](../assets/reviews/vesper/growth.jpg) the fan
  separates the vein light from its outline particularly well. In the
  dry, late emergence the strongest cue is the stem. On the bare vessel
  the change can be mistaken for a small change in exposure. There are
  no invented leaf surfaces to help it read.
* The [flower strip](../assets/reviews/vesper/flowers.jpg) puts a
  half-hidden pair, a single cup, crowded crowns and a much larger body
  side by side. Look above the reflected light first. The clear single
  cup can be followed at ordinary size. Veiled flowers nearly disappear.
  In the largest cluster it is easier to see the region of warm colour
  than to count individual centres.
* Inspect the [preview sheet](../assets/reviews/vesper/scale.png) at native
  scale. It pairs the images 00 and 06 at 240, 120, 96 and 48 px.
  At 96 px the gold and the silhouette often carry the whole figure.
  At 48 px even a visible change may be too small to identify an organ.
  The static text and alt description matter here. Enlarging the halo or
  inventing more light on an occluded cup would make the hierarchy worse.
* The [colour crops](../assets/reviews/vesper/colour-stem.png) enlarge
  actual pixels threefold. Compare the far sky, the arc of metal, jade
  veins, warm petals and [water](../assets/reviews/vesper/colour-cups.png).
  Smooth petrol still bands a little, the palest edges break into ordered
  points and the very faint reflected movement is easiest to see on the
  larger stem. The change maps in coral are diagnostic overlays only.
* Twelve [stills](../assets/reviews/vesper/stillness.jpg) cover a wet
  seed, dormancy, later growth, existing cups, restart, zero water, death,
  tipless survivors, rings, quarter change, private inspection and a busy
  renderer. Some share a perfectly drawable body with the positive examples.
  The caption explains why the occasion is missing. Test the actual
  permission decision with the storage and delivery tests.

### Check the edges of the design

The fourteen studies were chosen for their visual differences. Test a
separate fixed set of 640 synthetic lives. Use all 512 low/high allele
combinations and 128 further seeds, each coordinate an independent
permutation of its 128 possible values. Independently balance eight
starting water levels from 0.08 to 1, eight later levels from 0.55
to 1, eight warmth values, four values each of breadth, rhythm, depth,
root input and phase, and both wind settings within each group. This
is a coverage test. It cannot estimate frequencies in a community.

Advance the unmodified model one step at a time to the first real
extension. Use the second water level until the first flowering edge.
Check the material, active tips, real opening renderer, private PNG,
description, media keys, one-play metadata, timing and decode. Compare
all adjacent frames with their ideal RGB changes. No stored receipt or
authority to publish comes from this optical experiment.

| Set | Edge | Lives | Steps found | Movies | Frames | Bytes | MAE | Max error |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Corners | Growth | 512 | 512 | 512 | 8652 | 145187 / 194610 / 396588 | 1.57 / 1.66 / 1.87 | 15 / 23 / 39 |
| Corners | Bloom | 512 | 512 | 505 | 8584 | 157337 / 245227 / 383583 | 1.63 / 1.74 / 1.94 | 18 / 27 / 45 |
| Permuted | Growth | 128 | 128 | 128 | 2155 | 148761 / 206946 / 367638 | 1.56 / 1.65 / 1.85 | 15 / 21 / 39 |
| Permuted | Bloom | 128 | 128 | 128 | 2176 | 166518 / 243944 / 340771 | 1.65 / 1.74 / 1.88 | 19 / 30 / 57 |
| All | Growth | 640 | 640 | 640 | 10807 | 145187 / 194904 / 396588 | 1.56 / 1.66 / 1.87 | 15 / 23 / 39 |
| All | Bloom | 640 | 640 | 633 | 10760 | 157337 / 244919 / 383583 | 1.63 / 1.74 / 1.94 | 18 / 27 / 57 |

Each range is the minimum, median and maximum. Measure mean absolute
error (MAE) over the three bytes of all 480 × 600 pixels at all 17
phases, without duration weighting. Report the worst single channel
difference separately. There were **1,273 one-play files and 21,567
encoded pictures**. Seventy-three shoots and one flower used 16
pictures, all others used 17. Each lasted 3.60 seconds. None exceeded
768 KiB. No adjacent pair changed a pixel with unchanged source RGB.
First and last decoded views agreed in each file.

Five flowering steps had no selected cup. Two others had one cup each
and help explain why the organ test alone cannot promise animation.

* `00fffff8001fc07f`, step 339. Source peak 106 immediately after
  deposition. Foreground material covered the entire signal before
  reduction. No exposure survived.
* `00fffc00001fff80`, step 373. The corresponding peak went from 111
  to 8, then 5 after reduction. The largest RGB change from rest was
  two byte levels. The indexed sequence collapsed to nine holds,
  below the minimum of twelve. Both cases are
  [media regressions](../tests/test_vesper_media.py).

A separate offline check ran the last hour for each omission with
the real writer in a temporary database and synthetic aggregate inputs.
The first flowering row appeared exactly once. With GIF disabled or
enabled, the fake channel got only the current PNG. Ordinary refresh
and forced reconciliation added no file. Protected records agreed
within each pair. With motion enabled, five never entered the movie
worker, two returned without a clip. For three of seven cases including
the nine-hold example, normal evaporation gave 0.9715319411536059
instead of the optical trial's 1.0. Both sides of the comparison used
the actual available water.

| Set | Edge | Step | Nodes | RGB | GIF | Water | 48 px |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Corners | Growth | 1 / 3 / 74 | 2 / 2 / 3 | 188 / 3404 / 23148 | 570 / 4150.5 / 25392 | 2 / 57 / 408 | 0 / 36.5 / 252 |
| Corners | Bloom | 336 / 342 / 577 | 1200 / 1407.5 / 2750 | 27 / 8854 / 22811 | 177 / 9709 / 24308 | 1 / 151 / 670 | 0 / 89 / 225 |
| Permuted | Growth | 1 / 4 / 83 | 2 / 2 / 3 | 237 / 4359.5 / 21208 | 792 / 5182 / 23059 | 3 / 64.5 / 352 | 0 / 45 / 230 |
| Permuted | Bloom | 336 / 345 / 451 | 1200 / 1447.5 / 2244 | 1466 / 8656 / 18295 | 1593 / 9206 / 19669 | 13 / 157 / 497 | 13 / 85 / 185 |
| All | Growth | 1 / 3 / 83 | 2 / 2 / 3 | 188 / 3426 / 23148 | 570 / 4216 / 25392 | 2 / 57 / 408 | 0 / 37 / 252 |
| All | Bloom | 336 / 342 / 577 | 1200 / 1419 / 2750 | 27 / 8759 / 22811 | 177 / 9557 / 24308 | 1 / 152 / 670 | 0 / 88 / 225 |

Step and node ranges cover **all edges**. Other columns cover movies.
Compare each phase to rest in its own colour space. Take the largest
count of pixels whose strongest channel changes by at least 8 of 255
levels in each series. “Water” uses decoded rows from y = 508 down.
It includes any overlapping material. “48 px” uses decoded pictures
reduced to 48 × 60 with Lanczos. Each maximum can come from a different
phase. These are comparison thresholds only.

In 1,271 cases the decoded peak area above this threshold was larger
than the original, in two smaller. Quantisation can amplify a tiny
step across a cell boundary even as it suppresses other steps. Four
shoots and one flower fell below the threshold everywhere at 48 px.
The worst channel difference reached 57 in a stationary area of a
flowering portrait. The `< 55` check in the two decoder fixtures is
specific to those two inputs. The largest error in a picture is
different from a time-varying error. The twenty-film check above
found 25 positions with any error over 32. In 24 of those the source
was static for the entire film.

Two independent processes walked the 640 lives in opposite orders
with `TZ=UTC+12` and `TZ=UTC-4` and distinct initial Python random
states. Neither changed that state. Ordered by input index, the two
3,294,737-byte records matched exactly, including the seven omissions,
PNG, film and frame digests, measured errors and timing metadata.
The SHA-256 of either record is
`1fccd52d5785660d10b796d329d29e0e5202baee12cbb0e1d9b261eede12dabb`.

For each type of event take the smallest peak area in the GIF, the
largest absolute channel error and the largest file, breaking ties by
lowest index. Recreate those six cases once more and check the rebuilt
measurements against both the records and the review reader. The faint
opening at index 147 has only 27 pixels above or at the threshold before
encoding and 177 afterwards. For the flower at index 621 the worst error
is on a still hanging root. The stem with two broad crowns at 129 and the
sixteen cups at 112 are the largest files. These six films, companion
stills, detail sheets and the supplementary `range-check.py` are in
the offline handoff. The fourteen versioned examples below are a
separate, smaller reproduction target.

### Recreate in a fresh directory

Use the project environment and a new pair of output paths. The optional
second directory holds unmodified full-size PNGs, RGB frame references and
additional containers including the larger rejected controls.

```sh
python scripts/vesper_review.py /tmp/vesper-review --full /tmp/vesper-sources
diff -qr assets/reviews/vesper /tmp/vesper-review
```

Read the [media manifest](../assets/reviews/vesper/manifest.json) for the
ordered growth inputs, predecessor and successor state, drawing values,
projection and motion versions, fingerprints, hold schedule and file and
pixel digests. A media record with `retained=false` describes a generated
control outside the compact directory. The [voice record](../assets/reviews/vesper/voices.json)
names the actual coordinates, chosen traits and states as well as both
generations and changed alleles. [The text edition](../assets/reviews/vesper/voices.md)
is the accessible way to read long passages. The same inputs and life
programs can be regenerated with different hash salts, timezones and call
orders. Byte claims apply to the pinned runtime and libraries here.
Fonts and image libraries can affect sheets independently of media.

## Checking the contracts

The [status record](STATUS.md#vesper-verification) gives exact commands
and results. Use the existing test environment without a Discord token.
Full historical tests need the old reader objects in the project history.
The compact review files supplement the assertions with things a reader
and an artist have to judge.

| Boundary | Executable checks and evidence |
| --- | --- |
| The first eligible step | [Thresholds](../tests/test_vesper_thresholds.py) follow actual openings, the observation baseline, earlier journal rows, inaccessible organs, death and a new generation. A repeated commit has no new witness. |
| Transaction and observation | [Thresholds](../tests/test_vesper_thresholds.py) interrupt the handoff, abort or silently ignore event inserts and fail the optional read. [Recovery](../tests/test_vesper_recovery.py) also fails optical evidence while applying an input. |
| One-way window | [Delivery](../tests/test_vesper_delivery.py) drives the normal clock. [Races](../tests/test_vesper_races.py) hold work at a known step and change identity, input, quarter, timeline, annual priority or destination. |
| Process boundaries | [Recovery](../tests/test_vesper_recovery.py) opens the database before the edge, with the witness, during preparation and after the edit, through return and after completion. Include a later process with release disabled. |
| Optical identity | [Motion](../tests/test_vesper_motion.py) counts actual scene work on shoots and cups. It checks sampling in different orders, rest, finite time, drought, dead and obscured sources and scar boundaries. |
| File identity | [Media](../tests/test_vesper_media.py) checks preparation, exact RGB, decoded playback, merged holds, one bounded encoding attempt, output limits, absence of an implicit clock and independent interpreters. |
| Human view | [Review](../tests/test_vesper_review.py) compares both treatments, colour controls, metadata and source crops. Inspect the [strips and stills](#read-the-evidence) at output and thumbnail sizes. |
| Signature and state | [Voice](../tests/test_vesper_voice.py) covers all 512 genetic corners, the interior bands, one coordinate at a time, family-local selection and reachability of complete sentence pairs. Change water and growth without changing the inherited traits. |
| Descent and words | [Literature](../tests/test_vesper_literature.py) replays all nine coordinates and actual successions. [Voice](../tests/test_vesper_voice.py) compares exact UTF-8 output on different process salts, call orders, global random states and timezones. |
| Help and instruments | Retain [command](../tests/test_bot.py) and [panel](../tests/test_presentation.py) checks. Compare complete help pages, intent values, command set, metadata, literal Readings and alt on the [same inputs](#measured-text-budgets) as the merge. |
| Old pictures and lives | [Upgrade](../tests/test_vesper_upgrade.py) exercises the actual cumulative path, an archived original and restart from a backup. [Historical comparisons](#historical-boundary) keep old references and digests fixed. |
| Clearwater | [Passive views](../tests/test_vesper_passive.py) empty, expire and evict the cache, use a real previous panel digest, change the text alone, finish a public opening and reopen the database. Repeat the 48 unchanged checks. |
| One attachment | [Transport](../tests/test_vesper_attachment.py) exercises `PartialMessage.edit`, `Messageable.send`, the multipart writer and the library's message parser offline. It also checks a rate-limit retry. [Recovery](../tests/test_vesper_recovery.py) loses remote acknowledgements and tests incorrect and missing attachments and panels. |
| Capacity | [Worker limits](../tests/test_vesper_capacity.py) count the lifetime of the physical job through cancellation and shutdown. [Races](../tests/test_vesper_races.py) cover delayed thread starts, simultaneous edges, delayed edits, rebind, reanchor and the independent biological clock. |
| A reader is passive | [Private views](../tests/test_vesper_passive.py) compare the state before, during and after a public opening, including Readings and reanchor. [Load](../bench/vesper_delivery.py) checks actual defer order, shared PNG bytes and the unchanged body under eight concurrent readers. |

One [calendar test](../tests/test_vesper_races.py) brings 720 recorded
hours to the last hour of 2026. A real flowering edge crosses midnight
and the quarter. Follow all 24 ring ticks and the first regular tick.
One journal row, two PNGs and no call to the movie worker, even with
the flower still present as the cross-section leaves. A separate loss
on a living plant checks the exact count in the tissue-loss row.

The old presentation fixtures that implied a visible flower from a
season alone now test both sides of that distinction. The seed fixture
uses the actual identity for its expected words. The simulated editing
endpoints return the message metadata the real library supplies. These
fixtures retain the existing checks on counts, payloads and state.
No old gallery file has been regenerated in place.

## Work and storage

Use the [Aureole cost model](AUREOLE.md#cost-model). Count host and guest
in `N` nodes, `K` actual marks and `S` geometric samples. Let `A` sum
the local raster areas including repeated overlaps, `Amax` be the largest
simultaneous local footprint, `P` the working raster area and `F` the
bounded sample count. Sampling rate, filter count and radii are fixed.
One output plane is `480 × 600` pixels. A working plane at 2× linear
sampling covers four times that area.

* The technical size check takes constant time. The precheck for a
  flower can visit the active main tips. It does not traverse the body.
  Within an ordinary observation the event indices already exist.
  The optional first-witness lookup is bounded by the generation's journal
  after the indexed seek. Nothing searches old events on a reader path.
  An idiolect, the family partition and each selection use bounded work
  for the project's seed, input and vocabulary ranges. The existing
  factual reading, death and scar checks, alt text and streamed static key
  can still visit the entire body. An unchanged receipt saves a draw while
  retaining the description checks. With `V` entries in the existing
  voice-presence map, gathering a drawing includes `O(V)` time and
  temporary space for the decayed weights. This also applies to a
  synchronous check of an opening that reaches the drawing.
* The anatomical and light graph work is linear in `N`. Geometry takes
  `O(K + S)`, ordering `O(K log K)`. The extra source plane is deposited
  through the same local patches in `O(A)`, subject to the same polygon
  edge and scanline costs as the static image. Dense tiny crowns and
  sparse large trees need separate measurements. Build the room once
  and project the fixed mirror once. Refract four related light fields.
  This part takes a constant number of raster
  passes, `O(P)`. Model time to the prepared exposure as
  `O(N + K log K + S + A + P)` under those qualifications.
* Mix, threshold, map and difference at most 17 frames. This costs
  `O(FP)` for fixed tables, plus palette fitting and actual encoding.
  Median cut with refinement runs on at most 64³ occupied cells and
  their weighted samples. The iteration count and LZW output depend on
  image content. Let `R ≤ P` be the area of the bounding rectangle of
  the three responses, including the reflection. The three full samples
  and stationary diffusion take `O(P)`. Subsequent mixing and the ordered
  lookups take `O(FR)`. Restoring the canvas and differencing still cost
  `O(FP)`. No frame repeats the graph traversal,
  optical solve, mark sort, particle placement or material drawing.
* Working space is `O(N + K + S + Amax + P)` through exposure and
  `O(FP)` plus palette tables, encoded bytes and encoder internals during
  packing. Preparing the returning still is a **separate** ordinary draw
  on a cache miss. The current body may already be different. The outbox
  stores guild IDs. Window state and the single deadline use bounded space.

### Pixel accounting

Approximate internal pixel storage on this Pillow build, before row
tables, allocator overhead, scratch buffers and objects. These buffers
have different lifetimes. Do not add them up as a process measurement.

| Buffer | Approximate MiB |
| --- | ---: |
| 2× material, source and coverage together, as in Aureole | 9.89 |
| Extra tagged 2× plane, flower L or growth RGB | 1.10 or 4.39 |
| Rest plus three RGB increments at output size | 4.39 |
| Up to three palette sample frames | 3.30 |
| Four registered RGB crops, worst case before releasing samples | 4.39 |
| Each further blend, room, RGB mask or threshold at output size | 1.10 |
| Projected material, lit body and refracted material, three 480 × 92 buffers | 0.51 |
| Each single-channel mask, index plane or sparse picture | 0.275 |
| Up to 17 retained indexed pictures, before encoder copies | 4.67 |
| Up to another 17 full indexed images during a save, if uncropped | 4.67 |
| Final accepted GIF | ≤1 |

Pillow generally stores RGB at four bytes per pixel here. A full-size
17-image RGB list alone would use about 18.68 MiB. The production iterator
keeps the fixed sample subset, a static indexed image, reference and
current indices and transient working images, then the bounded list of
sparse frames. It does not stream the entire file. Palette generation,
intermediate surfaces for the blur and reflection, encoder copies,
compressed output and the local validation reader all count towards the
observed peak. The byte limit is checked **after** encoding. A rejected
attempt can exceed it in memory. Study controls can retain full RGB lists.

## Measurement protocol

The reference is the verified [Aureole merge](https://github.com/timur-manjosov/epiphyte/commit/93d62540a2b79cbedd05a560f7669a6f6be5d757).
Use [its earlier results](AUREOLE.md) as historical observations only.
The paired baseline below runs the reference again on this machine.
Synthetic bodies, actual PNG and GIF encoders, temporary SQLite files and
local responses throughout. No network time. Linux x86-64 on a cloud
AMD EPYC 9V74, CPU quota 400 ms per 100 ms period, 16 GiB memory limit.
CPython 3.11.18, Pillow 12.3.0, zlib 1.3.1, libwebp 1.6.0 and discord.py
2.7.1. No changes to the interpreter switch interval, render concurrency,
biological corpus, palette or quality settings to reach a timing goal.
The seeds and schedules of the workloads are explicit. This does
not fix hash salts in isolated `python -I` children. The interpreter
ignores `PYTHONHASHSEED` there. Check the actual body and media
identities separately. CPU frequency, competing host work and which
worker runs next are uncontrolled.

The [paired driver](../bench/vesper_baseline.py) calls each tree's
[Aureole worker](../bench/aureole_cost.py) under the original
[Lumenflow measurement code](../bench/lumenflow_cost.py). Those older
programs' top-level comparisons pin their own predecessors. Keep those
pins intact. Use a separate verifier for the exact 1.5 export and run
each driver in the tree it came from. This keeps the original Jadeweave fixtures,
the real phase-aware projection on both sides and the checked body
identities. The [delivery comparison](../bench/vesper_delivery.py)
likewise reuses Lumenflow's [mixed and private workloads](../bench/lumenflow_delivery.py).
The two rows without motion call the existing private workload. Its
probe retains individual wakes here for the pooled percentiles.

* **A** is the merge, **B** the Vesper candidate. The same driver runs
  isolated processes from separate, checked source trees. For static draws
  it matches body digest and recipe, water, voice and root spread, wind,
  phase, projection, key and PNG bytes. Each child computes its reference
  picture outside the clock. A cold draw clears the two sky tables and
  leaf relief, then measures through obtaining the encoded PNG. Alternate
  AB and BA per observation. A warm block redraws without clearing the
  tables. Both bypass the byte cache. Neither measures interpreter startup.
  A separate experiment measures actual byte reuse.
* **Time.** Units are milliseconds unless marked. Rows give minimum /
  median / empirical p95 / maximum for at least 20 measurements. Below 20
  give minimum / median / maximum. Use the ordinary median and nearest
  rank `ceil(p × n)` for upper quantiles. The p95 of 24 is just the
  second largest of 24 observations. Treat small-sample upper values as
  descriptive. The costlier motion runs deliberately use fewer observations
  and several independent kinds of body. Each measurement includes the
  complete varying work for that case.
* **Memory.** For isolated experiments a separate process samples resident
  pages from `/proc` at roughly 2 ms intervals. Subtract the current
  resident set after inputs are loaded and garbage is collected. Report
  the maximum sampled excess over the entire block. Short peaks can be
  missed. This includes allocator retention and all live workers and
  buffers, omitting the prior cost of creating the resident bodies. A
  change in the kernel high-water mark can be smaller if setup had already
  reached a higher peak. Distinguish both from the size of the file.
* **Responsiveness.** Time separate 1 ms sleeps while work runs. Count
  one lateness per wake, never backfill a pause with virtual ticks.
  Report p50 / p95 / p99 / maximum and counts strictly above
  15 / 30 / 50 / 100 / 200 ms. Each overrun contributes to every lower
  threshold it crossed. Wakes on a single loop are correlated. Separate
  experiments that report statistics per process from pooled individual
  wakes. Worker barriers force actual overlap in parallel raster tests.
* **Profiling.** Instrumented repeats are separate. Time nested spans
  exclusively where indicated and check output against the real encoder.
  Medians of the parts need not sum to the median of the total. The
  profiles include clock and wrapper overhead. Each test of a recovered
  still measures that image separately from the original animation.
  Body construction, import, scientific diagnostics and a human pause to
  look at the result are outside the raster timers.

### Repeating the measurements

Start at the repository root with its pinned Python environment active.
Use a clean checkout containing the Aureole merge in Git history. Select
a new sibling directory for the baseline export. All calls are offline.
The measurement helpers use Linux process accounting. They run long
enough that other heavy work can affect the results.

```sh
set -eu
base=93d62540a2b79cbedd05a560f7669a6f6be5d757
export GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL= TZ=UTC PYTHONHASHSEED=37577
unset EPIPHYTE_TOKEN EPIPHYTE_KEY_FILE EPIPHYTE_HMAC_KEY EPIPHYTE_HMAC_SECRET EPIPHYTE_VESPER_GIF
mkdir ../vesper-aureole ../vesper-observations
git archive "$base" | tar -xf - -C ../vesper-aureole
cd ../vesper-observations
out=$PWD
cd -
ref=../vesper-aureole
static_pair() {
    label=$1
    shift
    python bench/vesper_baseline.py "$@" --base "$ref" > "$out/$label.json"
}
static_pair size series first dense 236 1449 4112 11926 37762 71472 --repeat 96
for i in 1 2 3 4 5 6
do
    if [ "$((i % 2))" -eq 1 ]
    then
        static_pair "dense$i" series dense --repeat 88
    else
        static_pair "dense$i" series dense --repeat 88 --reverse
    fi
done
static_pair state series dry middle wet voice0 voice5 voice6 scar bloom fruit tipless dead --repeat 48
static_pair season series seed00 seed40 seed75 seed100 phase0 phase1 phase2 phase3 --repeat 48
# Two complete confirmation blocks, retained separately from the original sample.
static_pair repeat1 series first dense 236 1449 4112 11926 37762 71472 dry middle wet voice0 voice5 voice6 scar bloom fruit tipless dead seed00 seed40 seed75 seed100 phase0 phase1 phase2 phase3 --repeat 48
static_pair repeat2 series phase3 phase2 phase1 phase0 seed100 seed75 seed40 seed00 dead tipless fruit bloom scar voice6 voice5 voice0 wet middle dry 71472 37762 11926 4112 1449 236 dense first --repeat 48 --reverse
static_pair profile profile --repeat 24
static_pair parallel parallel --repeat 24
static_pair parallel2 parallel 71472 37762 dense --repeat 24 --reverse
static_pair parallel3 parallel 37762 71472 dense --repeat 24
static_pair parallel4 parallel 37762 71472 dense --repeat 24 --reverse
static_pair cache cache --repeat 48
python bench/aureole_quarter.py > "$out/quarter.json"
```

Keep the same shell for the [movie](../bench/vesper_cost.py),
[receipt](../bench/vesper_delivery.py) and [event](../bench/vesper_events.py)
drivers. The original delivery harness writes its own synthetic temporary
identity fixture. A real key, guild or Discord token is unnecessary.
The drivers exercise the enabled path locally with a simulated endpoint.

```sh
python bench/vesper_cost.py series --repeat 24 > "$out/media.json"
python bench/vesper_cost.py series boundary --repeat 24 > "$out/checkpoint.json"
python bench/vesper_cost.py codec --repeat 10 > "$out/codec.json"
python bench/vesper_cost.py profile stem fold bare single cups late long --repeat 12 > "$out/optical.json"
python bench/vesper_cost.py parallel --repeat 1 > "$out/fresh.json"
python bench/vesper_cost.py parallel --repeat 24 > "$out/together.json"
python bench/vesper_cost.py parallel boundary --repeat 36 > "$out/edge.json"
for i in 1 2 3
do
    python bench/vesper_delivery.py mixed --base "$ref" --repeat 16 > "$out/mixed$i.json"
done
python bench/vesper_delivery.py voice --base "$ref" --repeat 40 > "$out/voice.json"
python bench/vesper_delivery.py ack --base "$ref" --motion cups --queued --repeat 40 > "$out/ack.json"
python bench/vesper_delivery.py ack --base "$ref" --motion late --queued --repeat 24 > "$out/acklate.json"
python bench/vesper_events.py growth bloom --repeat 24 > "$out/events.json"
python bench/vesper_events.py mixed burst --repeat 12 > "$out/limits.json"
python bench/vesper_events.py lost encoder cancel shutdown restart --repeat 8 > "$out/faults.json"
```

The first round of reader measurements used a separate Git export
and included an earlier near-limit body. The second used the new
ceiling before the final thread-start checks. Recreate them in the
same shell.

```sh
mkdir ../vesper-camera
git archive 27dceb9da626d1ed4df08e252f965f150482967e | tar -xf - -C ../vesper-camera
(
    cd ../vesper-camera
    python bench/vesper_delivery.py ack --base "$ref" --motion cups --queued --repeat 40 > "$out/early-ack.json"
    python bench/vesper_delivery.py ack --base "$ref" --motion boundary --queued --repeat 24 > "$out/early-acklarge.json"
)
mkdir ../vesper-ceiling
git archive 48eac92d469f45f027e45ad913c7faec4af889ce | tar -xf - -C ../vesper-ceiling
(
    cd ../vesper-ceiling
    python bench/vesper_delivery.py ack --base "$ref" --motion cups --queued --repeat 40 > "$out/second-ack.json"
    python bench/vesper_delivery.py ack --base "$ref" --motion late --queued --repeat 24 > "$out/second-acklate.json"
)
```

Run each command with assertions enabled. Use a fresh output directory
for subsequent runs. Retain the individual observations, command line
and exact tested revision together. The drivers compare content, ordering,
capacity, replay or event counts before accepting samples. Do not select
just the fastest runs. The direct optical driver can deliberately compute
oversize *bodies* as controls. Only the ordinary adapter decides if a
public attempt may start.

<details>
<summary>Repeat the older instrument controls</summary>

Reuse the absolute output directory created in the first block for
these additional measurements. The `bench.py` argument **must** be an absolute
path outside the tree so that it does not write into the historical
results directory. The old programs run with default motion settings.
Use temporary test keys and databases created by those programs.

```sh
case "$out" in /*) true ;; *) exit 2 ;; esac
compat_runs() {
    program=$1
    tag=$2
    shift 2
    for arm in "$@"
    do
        case "$arm" in
            before*) tree=$ref ;;
            after*) tree=. ;;
            *) exit 2 ;;
        esac
        dest=$out/$tag-$arm
        test ! -e "$dest.json"
        (
            cd "$tree"
            case "$program" in
                bench) python bench/bench.py "$dest" ;;
                seed) python bench/seed_cost.py render > "$dest.json" ;;
                archive) python bench/continuity.py 11888 > "$dest.json" ;;
                queue) python bench/clearwater_cost.py 16 > "$dest.json" ;;
                art) python bench/jadeweave_cost.py art --repeat 2 > "$dest.json" ;;
                pair) python bench/jadeweave_cost.py series first dense 71472 --repeat 6 > "$dest.json" ;;
                delivery) python bench/jadeweave_delivery.py > "$dest.json" ;;
                *) exit 2 ;;
            esac
        )
    done
}
compat_runs bench standard before after
compat_runs seed seeds after before
compat_runs archive continuity before after
compat_runs queue clearwater after before
compat_runs art art before after
compat_runs pair jseries after before
compat_runs delivery ordinary before1 after1 after2 before2 before3 after3 after4 before4 before5 after5
```

The separate paired ticker uses [`one_run`](../bench/compare_loop_lag.py)
in each tree on `bench.plant_of_size(37762)`. Start one interpreter
per tree, check the body and projection match, then alternate AB and
BA with one call per side for 12 pairs. Keep the two interpreters
alive. Calling one renderer against the other version’s imports would
mix the projections.

</details>

### Measurement provenance

The comparison checkout is `93d62540a2b79cbedd05a560f7669a6f6be5d757`.
Each measurement used an offline Git export. Check the revision along
with the driver when comparing results. This is the order of the
experiments, separate from the historical numbers in the Aureole report.

| Source in the Vesper branch | Evidence used here |
| --- | --- |
| `df7923d` | First timing probe. Superseded, excluded from the final timing tables. |
| `1dabb89` | Diagnostic under pressure before changing the cost of the text path. |
| `173f29d` | Codec, optical stages and an earlier mixed paint probe, including bodies above the subsequent admission ceiling. |
| `1841e5a` | Cost of the voice and three preliminary mixed batches. No pooling with the later delivery measurements. |
| `3dea41d` | 2,208 paired PNGs, profiles, cache, process placement and the four concurrent static blocks. |
| `76f5567` | First full-grid measurements with the size guard. Isolated and concurrent movies, including the first 288 fresh starts. Encoder reference for the paired comparison. |
| `255b0ec` | Region-limited mapping after the revised sentences, guest threshold and POST confirmation. Separate GIF, optical, format and concurrency runs, plus the four-way comparison of fixed surfaces. |
| `216da44` | Repeat of the synchronous root checks after bounding optional work. |
| `27dceb9` | Shared projection. Paired whole GIFs, repeated optical profile and codec controls, isolated and concurrent clips, 288 fresh starts, 288 extra size comparisons, separate latency trace and the first 256 eight-reader runs with the earlier limit. |
| `48eac92` | Combined limit of 16,000. Second eight-reader comparison and separate two-by-two repeats of the unmodified reader test. |
| `78d45bc` | Recheck withdrawal at thread start. Repeat of concurrent render costs, third eight-reader series, separate collection trace and capture crossover, delivery and faults, three more mixed blocks, revised voice, historical programs and confirmation of ordinary still costs. |

The ordinary images and optical response values remain unchanged
from the first codec experiment. The later encoder bounds pointwise
work. The latest camera reuses more of the same scene.
The revised mocks supply the full reply that the adapter now
checks. The measurement programs and no-drawing controls do not
enable media on a live server.

## The ordinary still

### Cold, paired PNGs

The first timing column is [the earlier 1.5 p95](AUREOLE.md#measured-cost).
Compare the next **two** columns to estimate the change here. The node
count is the host. `first` has two nodes, `dense` has 218 and the largest
host also carries 8,260 guest nodes. KiB is the identical PNG on both
sides. All deltas are relative to the newly measured Aureole.

| Case | n | 1.5 prior p95 | Aureole | Vesper | Δ median | Δ p95 | KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| first | 96 | 157.1 | 81.2 / 118.1 / 292.0 / 530.9 | 77.7 / 123.1 / 191.8 / 398.4 | +4.2% | -34.3% | 202.1 |
| dense | 624 | 397.2 | 220.4 / 336.5 / 498.1 / 792.7 | 190.6 / 334.9 / 498.1 / 824.8 | -0.5% | 0.0% | 276.7 |
| 236 | 96 | 252.9 | 162.9 / 246.5 / 451.1 / 632.5 | 148.3 / 245.7 / 364.0 / 520.7 | -0.3% | -19.3% | 240.4 |
| 1449 | 96 | 325.3 | 189.1 / 311.9 / 466.3 / 548.9 | 197.5 / 321.7 / 487.2 / 875.4 | +3.1% | +4.5% | 223.0 |
| 4112 | 96 | 403.5 | 245.6 / 352.2 / 527.9 / 813.3 | 252.7 / 364.7 / 499.4 / 782.4 | +3.6% | -5.4% | 213.8 |
| 11926 | 96 | 575.5 | 311.3 / 481.7 / 694.3 / 828.5 | 304.5 / 500.8 / 666.8 / 834.5 | +4.0% | -4.0% | 221.6 |
| 37762 | 96 | 823.8 | 526.6 / 734.5 / 939.2 / 1143.9 | 541.9 / 743.3 / 957.2 / 1172.4 | +1.2% | +1.9% | 222.8 |
| 71472 | 96 | 1029.5 | 781.4 / 1003.0 / 1263.6 / 1391.3 | 761.9 / 976.1 / 1301.7 / 1462.0 | -2.7% | +3.0% | 211.2 |

**Review required on the dense crown.** The combined p95 crosses
400 ms for both versions. There were 248 → 258 individual calls above
350 ms, 135 → 124 above 400 ms and a worst call of 792.7 → 824.8 ms.
Five size medians rise by up to 4.2%, three fall. At 71,472 nodes the
median falls about 27 ms but the p95 rises about 38 ms. The two
middle cases at 236 and 1,449 miss their 300 and 400 ms p95 aims on B,
remaining inside their respective review limits of 400 and 550 ms.
All other B rows meet the corresponding size aims. Keep the 300 ms
original dense goal for Lucent.

Across the [pre-existing static matrix](AUREOLE.md), 72 standard grown
images still have a 246.4 KiB p95. Over all 762 Aureole projections in the
wider exercise it is 269.1 KiB with a 287.7 KiB maximum. The camera, PNG
compression, static keys and every compared byte are preserved.

<details>
<summary>Order, variability and the six extra dense blocks</summary>

AB is a pair starting with Aureole, BA starts with Vesper. For the dense
row each new block has 88 pairs with alternating first position both
within and between blocks. The first 96 pairs belong to the main series.
`before` and `after` denote the first process in each block.

| Block | n | First | Aureole | Vesper | Δ median | Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| size | 96 | after | 220.4 / 332.9 / 503.0 / 687.2 | 237.0 / 341.9 / 464.8 / 494.1 | +2.7% | -7.6% |
| dense1 | 88 | before | 224.2 / 302.0 / 380.5 / 459.5 | 190.6 / 294.8 / 425.9 / 537.9 | -2.4% | +11.9% |
| dense2 | 88 | after | 221.9 / 318.4 / 432.2 / 491.1 | 238.6 / 319.2 / 467.8 / 566.2 | +0.3% | +8.2% |
| dense3 | 88 | before | 239.5 / 330.3 / 520.4 / 792.7 | 246.5 / 341.9 / 458.5 / 698.6 | +3.5% | -11.9% |
| dense4 | 88 | after | 246.8 / 345.4 / 526.0 / 639.0 | 231.4 / 345.1 / 557.5 / 824.8 | -0.1% | +6.0% |
| dense5 | 88 | before | 259.7 / 366.8 / 540.8 / 695.5 | 264.7 / 376.7 / 616.5 / 810.9 | +2.7% | +14.0% |
| dense6 | 88 | after | 222.5 / 357.0 / 489.7 / 620.8 | 228.3 / 337.3 / 515.8 / 740.4 | -5.5% | +5.3% |

The first three numeric columns below are medians of B minus A in ms
over all pairs, then by order. A median of differences can diverge from
a difference of medians. Slower counts individual pairs where B took
longer. The interval is the 2.5th to 97.5th percentile of 2,500 fixed-seed
resamples of neighbouring two-pair blocks, for the change in the ratio of
medians in percent. It describes sensitivity to resampling the observed
blocks. Sustained changes in machine load are outside this model.

| Case | Median gap | AB | BA | Ratio interval % | Slower | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| first | +2.42 | +6.84 | -2.36 | -5.7 … +9.0 | 53 | 96 |
| dense | -2.13 | +8.95 | -10.43 | -2.9 … +2.6 | 301 | 624 |
| 236 | -15.32 | -8.21 | -20.16 | -9.1 … +5.8 | 40 | 96 |
| 1449 | +0.85 | +12.49 | -14.39 | -4.1 … +9.1 | 49 | 96 |
| 4112 | +0.07 | +24.77 | -13.62 | -2.4 … +8.2 | 48 | 96 |
| 11926 | -5.43 | +5.09 | -18.77 | -2.0 … +10.5 | 46 | 96 |
| 37762 | -31.24 | -35.45 | -28.72 | -4.7 … +5.8 | 39 | 96 |
| 71472 | -39.05 | -43.30 | -18.76 | -6.5 … +0.9 | 39 | 96 |
| dry | +12.13 | +9.91 | +12.40 | -10.9 … +10.7 | 28 | 48 |
| middle | +6.03 | +18.61 | -9.69 | -3.1 … +12.2 | 27 | 48 |
| wet | -5.55 | +7.87 | -11.67 | -10.7 … +7.8 | 23 | 48 |
| voice0 | +4.24 | +5.57 | -0.03 | -5.1 … +10.4 | 27 | 48 |
| voice5 | +2.52 | -1.29 | +22.02 | -9.4 … +7.6 | 24 | 48 |
| voice6 | -33.72 | -30.09 | -48.83 | -12.1 … +0.1 | 15 | 48 |
| scar | +6.05 | +18.27 | -4.91 | -12.6 … +10.8 | 27 | 48 |
| bloom | +16.72 | +25.95 | -9.51 | -4.6 … +11.3 | 26 | 48 |
| fruit | -5.63 | -7.34 | -4.99 | -9.5 … +2.2 | 18 | 48 |
| tipless | -8.10 | +13.52 | -9.82 | -10.5 … +10.5 | 22 | 48 |
| dead | +10.36 | +13.12 | -4.17 | -6.2 … +8.8 | 27 | 48 |
| seed00 | -2.98 | +1.98 | -11.08 | -9.9 … +6.4 | 20 | 48 |
| seed40 | -1.60 | -1.04 | -2.84 | -5.8 … +4.4 | 22 | 48 |
| seed75 | -6.99 | -1.36 | -10.58 | -9.6 … +7.0 | 20 | 48 |
| seed100 | -1.06 | +4.67 | -11.69 | -3.2 … +7.8 | 22 | 48 |
| phase0 | -22.07 | -22.07 | -22.02 | -16.2 … +0.7 | 16 | 48 |
| phase1 | -11.31 | -25.00 | +5.30 | -11.7 … +13.7 | 22 | 48 |
| phase2 | +16.92 | +34.86 | +15.00 | -2.5 … +14.6 | 31 | 48 |
| phase3 | +1.54 | +1.54 | +3.58 | -11.6 … +5.0 | 26 | 48 |

#### Checking allocation order

One subtle difference in the still path survives even with no motion
observer. In 1.5 the plate was allocated after geometry, and layers and
marks lived through focus. Here a caller can supply a plate before
exposure. Those temporaries go out of scope before focus. I isolated
the two effects within a **single Vesper process** without changing the
ordinary rendering code on the branch. All 750 cold runs reproduce the
ordinary key and PNG for their case. The five timed conditions in order
below are

1. Current function.
2. Early plate, keep the temporaries.
3. Late plate, release the temporaries.
4. Late plate, keep the temporaries, as in 1.5.
5. The first function under a second label.

Each block tries all five conditions. Across ten orders each label gets
each position twice and each ordered pair of neighbours occurs twice.
Repeat the ten orders three times per case. For **Late**, take differences
3 − 1 and 4 − 2 within blocks and report their joint median. For **Keep**
use 2 − 1 and 4 − 3. **Both** uses 4 − 1. **Same code** uses 5 − 1.
The second table gives the five median minor page fault counts, then
the four contrasts for fault counts and process CPU time. No major
fault occurred.

Late allocation costs +13.28 ms on the dense body but −6.04 on 236.
All the median paired fault differences are zero. On 11,926 the two
identical functions already differ by 32.73 ms in median paired time.
The closed seed, which bypasses capture altogether, gives +10.84 ms for
Both. The contrasts give no consistent reason to change placement.
This small diagnostic cannot establish zero overhead.

| Case | Medians in order | Late | Keep | Both | Same code |
| --- | ---: | ---: | ---: | ---: | ---: |
| first | 99.9 / 100.4 / 102.9 / 108.9 / 111.6 | +6.17 | +3.31 | +8.79 | +10.32 |
| dense | 273.7 / 272.7 / 305.2 / 287.2 / 274.0 | +13.28 | -16.84 | -3.25 | +0.68 |
| 236 | 218.8 / 210.5 / 221.6 / 211.5 / 212.3 | -6.04 | -5.30 | +5.35 | +1.68 |
| 11926 | 468.7 / 468.0 / 464.0 / 478.0 / 468.4 | -1.23 | +8.57 | +15.04 | +32.73 |
| seed75 | 165.9 / 160.0 / 164.7 / 176.0 / 171.7 | -0.40 | +3.19 | +10.84 | +2.54 |

| Case | Minor faults | Δ faults | Δ CPU ms |
| --- | ---: | ---: | ---: |
| first | 3774 / 3774 / 3774 / 3774 / 3774 | 0 / 0 / 0 / 0 | 6.16 / 3.31 / 8.82 / 10.32 |
| dense | 4943 / 4943 / 4943 / 4943 / 4943 | 0 / 0 / 0 / 0 | 11.85 / -16.92 / -3.26 / 0.65 |
| 236 | 5249 / 5249 / 5421 / 5335 / 5249 | 0 / 0 / 0 / 0 | -5.77 / -5.23 / 5.52 / 1.79 |
| 11926 | 4531 / 4531 / 4412 / 4531 / 4531 | 0 / 0 / 0 / 0 | 1.25 / 2.79 / 15.42 / 34.39 |
| seed75 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | -0.36 / 3.19 / 11.19 / 3.62 |

</details>

### State, cache and original programs

48 pairs per state. Cover moisture, actual voice input, scar tissue,
flowers, seed, loss of active tips, full death, four seed exposures and
four UTC quarters. These rows use the same cold measurement as above.

| Case | n | Aureole | Vesper | Δ median | Δ p95 | KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dry | 48 | 155.3 / 217.1 / 285.5 / 366.0 | 145.5 / 218.5 / 323.8 / 351.9 | +0.6% | +13.4% | 190.4 |
| middle | 48 | 193.1 / 272.5 / 385.3 / 441.0 | 202.6 / 280.7 / 469.7 / 502.2 | +3.0% | +21.9% | 212.3 |
| wet | 48 | 231.9 / 302.1 / 458.0 / 622.0 | 202.0 / 305.4 / 446.8 / 464.8 | +1.1% | -2.4% | 229.6 |
| voice0 | 48 | 224.2 / 285.4 / 425.4 / 557.4 | 223.2 / 293.5 / 367.3 / 392.2 | +2.8% | -13.6% | 224.6 |
| voice5 | 48 | 195.9 / 301.3 / 415.1 / 628.4 | 222.1 / 296.2 / 410.1 / 664.4 | -1.7% | -1.2% | 227.0 |
| voice6 | 48 | 256.8 / 330.0 / 475.8 / 557.8 | 211.8 / 310.9 / 395.1 / 464.7 | -5.8% | -17.0% | 232.0 |
| scar | 48 | 115.1 / 180.8 / 326.8 / 528.5 | 130.4 / 174.7 / 293.0 / 367.0 | -3.4% | -10.3% | 205.4 |
| bloom | 48 | 245.8 / 333.6 / 484.9 / 589.4 | 219.9 / 339.1 / 478.9 / 540.5 | +1.6% | -1.2% | 226.7 |
| fruit | 48 | 223.2 / 310.8 / 447.7 / 660.4 | 206.7 / 296.6 / 444.7 / 491.9 | -4.5% | -0.7% | 222.2 |
| tipless | 48 | 120.1 / 161.3 / 237.0 / 243.0 | 109.9 / 159.1 / 257.3 / 279.9 | -1.4% | +8.6% | 201.4 |
| dead | 48 | 104.5 / 144.0 / 195.3 / 242.0 | 110.4 / 146.2 / 199.2 / 240.3 | +1.5% | +2.0% | 198.8 |
| seed00 | 48 | 140.0 / 185.4 / 292.9 / 374.9 | 126.3 / 180.8 / 270.8 / 296.5 | -2.5% | -7.5% | 263.4 |
| seed40 | 48 | 141.9 / 174.4 / 232.9 / 301.5 | 131.2 / 170.5 / 245.2 / 289.5 | -2.3% | +5.3% | 268.9 |
| seed75 | 48 | 143.3 / 187.8 / 248.7 / 324.4 | 139.3 / 188.6 / 257.8 / 344.5 | +0.4% | +3.7% | 270.0 |
| seed100 | 48 | 122.3 / 179.2 / 263.1 / 342.2 | 126.1 / 183.7 / 234.2 / 296.4 | +2.5% | -11.0% | 270.4 |
| phase0 | 48 | 236.5 / 351.3 / 478.1 / 694.2 | 248.1 / 319.8 / 445.4 / 707.7 | -9.0% | -6.8% | 226.7 |
| phase1 | 48 | 253.7 / 341.9 / 488.4 / 528.0 | 232.7 / 342.0 / 464.7 / 648.3 | 0.0% | -4.8% | 226.0 |
| phase2 | 48 | 213.6 / 305.4 / 467.0 / 480.7 | 228.7 / 326.7 / 471.4 / 716.6 | +7.0% | +0.9% | 226.8 |
| phase3 | 48 | 208.9 / 309.2 / 451.3 / 643.4 | 236.9 / 295.6 / 460.2 / 679.1 | -4.4% | +2.0% | 225.0 |

At 1,449 nodes and water 0.40, `middle` rises from 385.3 to 469.7 ms
p95. The paired median difference is +6.0 ms. Taking B second gives
+18.6 ms and taking B first gives −9.7 ms. For `voice6` the p95
falls from 475.8 to 395.1 ms. The same 1,449-node flowering image,
drawn once as `bloom` and later as `phase0`, has identical bytes, yet
the B median is 339.1 and 319.8 ms respectively. The other three
quarters differ in pixels from that image and each other. Every quarter
misses the 400 ms size target on both sides, staying under the 550 ms
review line. The four closed cases keep the same renderer and file
as the reference for each water input. Their paired medians are within
5 ms of one another across versions. Repeat the entire set to inspect
the drift, keeping the initial results.

<details>
<summary>Two fresh blocks of all 27 cases in opposite order</summary>

After seeing the first state results, repeat all 27 cases twice, 48
fresh pairs each time. Reverse both the order of cases and the starting
revision. Keep the 96 new pairs per case separate from the original sample.
The first two changes in each row are from the earlier paired experiment.
The A and B ranges and remaining columns cover only this confirmation.

| Case | Early Δ med | Early Δ p95 | Aureole | Vesper | Δ median | Δ p95 | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| first | +4.2% | -34.3% | 89.8 / 116.3 / 202.3 / 299.7 | 85.8 / 119.9 / 211.1 / 253.6 | +3.1% | +4.3% | 44 |
| dense | -0.5% | 0.0% | 222.2 / 324.6 / 462.3 / 487.1 | 229.9 / 329.5 / 477.2 / 616.4 | +1.5% | +3.2% | 51 |
| 236 | -0.3% | -19.3% | 144.9 / 225.0 / 345.3 / 480.0 | 136.9 / 222.0 / 360.8 / 563.2 | -1.3% | +4.5% | 44 |
| 1449 | +3.1% | +4.5% | 205.5 / 271.1 / 381.6 / 429.0 | 185.2 / 277.6 / 379.6 / 461.4 | +2.4% | -0.5% | 49 |
| 4112 | +3.6% | -5.4% | 208.8 / 299.9 / 408.0 / 569.6 | 190.6 / 306.9 / 431.7 / 739.3 | +2.3% | +5.8% | 54 |
| 11926 | +4.0% | -4.0% | 317.7 / 405.7 / 546.6 / 689.7 | 317.4 / 402.4 / 508.8 / 645.3 | -0.8% | -6.9% | 35 |
| 37762 | +1.2% | +1.9% | 509.4 / 678.0 / 952.2 / 1338.1 | 480.5 / 677.3 / 1059.9 / 1199.6 | -0.1% | +11.3% | 53 |
| 71472 | -2.7% | +3.0% | 731.2 / 983.5 / 1525.0 / 2012.0 | 711.3 / 1020.0 / 1535.1 / 1825.0 | +3.7% | +0.7% | 52 |
| dry | +0.6% | +13.4% | 128.8 / 190.2 / 316.3 / 441.7 | 127.7 / 187.0 / 322.2 / 406.0 | -1.7% | +1.9% | 42 |
| middle | +3.0% | +21.9% | 199.5 / 259.2 / 363.5 / 398.0 | 188.8 / 260.7 / 380.1 / 454.4 | +0.6% | +4.6% | 35 |
| wet | +1.1% | -2.4% | 201.7 / 289.5 / 463.0 / 688.4 | 181.1 / 290.7 / 504.7 / 576.5 | +0.4% | +9.0% | 48 |
| voice0 | +2.8% | -13.6% | 206.0 / 277.9 / 402.3 / 678.1 | 204.0 / 273.3 / 374.0 / 789.5 | -1.7% | -7.0% | 44 |
| voice5 | -1.7% | -1.2% | 196.2 / 323.9 / 648.4 / 854.8 | 209.4 / 321.0 / 539.3 / 754.9 | -0.9% | -16.8% | 51 |
| voice6 | -5.8% | -17.0% | 207.7 / 308.2 / 581.0 / 842.3 | 221.9 / 303.6 / 507.5 / 805.3 | -1.5% | -12.7% | 47 |
| scar | -3.4% | -10.3% | 110.7 / 185.2 / 310.6 / 430.4 | 117.5 / 181.3 / 286.5 / 338.5 | -2.1% | -7.8% | 51 |
| bloom | +1.6% | -1.2% | 217.4 / 328.3 / 515.6 / 613.0 | 218.4 / 340.9 / 520.2 / 633.5 | +3.9% | +0.9% | 51 |
| fruit | -4.5% | -0.7% | 184.9 / 262.2 / 376.9 / 478.2 | 188.9 / 258.1 / 417.8 / 538.4 | -1.5% | +10.8% | 52 |
| tipless | -1.4% | +8.6% | 106.8 / 162.4 / 255.9 / 363.9 | 114.2 / 165.0 / 220.5 / 292.1 | +1.6% | -13.8% | 49 |
| dead | +1.5% | +2.0% | 93.1 / 142.1 / 203.1 / 417.6 | 90.3 / 143.7 / 224.0 / 299.4 | +1.1% | +10.3% | 50 |
| seed00 | -2.5% | -7.5% | 133.1 / 196.3 / 317.1 / 352.1 | 128.2 / 185.5 / 270.9 / 339.4 | -5.5% | -14.6% | 40 |
| seed40 | -2.3% | +5.3% | 126.8 / 195.8 / 250.0 / 383.3 | 123.3 / 197.5 / 256.8 / 320.4 | +0.9% | +2.7% | 50 |
| seed75 | +0.4% | +3.7% | 146.8 / 194.2 / 274.1 / 326.3 | 127.1 / 188.7 / 286.1 / 382.4 | -2.8% | +4.4% | 39 |
| seed100 | +2.5% | -11.0% | 142.0 / 193.6 / 342.1 / 423.1 | 123.1 / 180.1 / 335.1 / 393.1 | -6.9% | -2.0% | 37 |
| phase0 | -9.0% | -6.8% | 206.8 / 333.9 / 484.9 / 662.6 | 251.5 / 334.9 / 497.1 / 711.2 | +0.3% | +2.5% | 56 |
| phase1 | 0.0% | -4.8% | 242.2 / 321.9 / 454.7 / 635.6 | 222.9 / 320.7 / 424.3 / 467.6 | -0.4% | -6.7% | 44 |
| phase2 | +7.0% | +0.9% | 214.5 / 334.4 / 470.1 / 548.5 | 211.1 / 327.1 / 493.4 / 557.1 | -2.2% | +5.0% | 56 |
| phase3 | -4.4% | +2.0% | 225.2 / 287.9 / 430.3 / 661.0 | 240.9 / 299.5 / 404.8 / 451.8 | +4.0% | -5.9% | 49 |

| Case | AB ms | BA ms | Paired % | Ratio interval % | Block 1 Δ p95 | Block 2 Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| first | +0.12 | -2.46 | -1.90 | -4.5 … +8.6 | -0.2% | +7.5% |
| dense | +7.10 | -1.79 | +0.52 | -3.2 … +7.3 | +14.7% | +1.5% |
| 236 | +2.21 | -14.26 | -3.03 | -8.6 … +2.6 | -13.4% | +7.2% |
| 1449 | +7.20 | -2.03 | +2.14 | -2.9 … +8.8 | +4.9% | -10.0% |
| 4112 | +11.49 | +7.17 | +3.26 | -3.8 … +8.2 | +19.3% | +3.5% |
| 11926 | -5.40 | -17.80 | -2.43 | -4.5 … +2.6 | -13.0% | -4.8% |
| 37762 | +7.49 | +22.58 | +2.18 | -4.8 … +4.2 | -3.8% | +7.6% |
| 71472 | -3.86 | +30.30 | +1.57 | -1.4 … +8.9 | +10.5% | -4.4% |
| dry | +3.15 | -18.21 | -4.43 | -6.5 … +4.5 | -18.4% | -9.4% |
| middle | -12.16 | -12.12 | -3.97 | -4.7 … +4.8 | -4.3% | +5.1% |
| wet | +7.26 | -5.37 | +0.85 | -8.5 … +5.4 | +4.4% | +12.1% |
| voice0 | -4.41 | -7.47 | -1.96 | -5.8 … +5.8 | -5.1% | -3.9% |
| voice5 | +8.06 | -11.63 | +1.20 | -6.7 … +8.1 | -8.5% | -10.9% |
| voice6 | +0.93 | -8.04 | -0.03 | -6.4 … +6.0 | +1.9% | -11.4% |
| scar | +16.06 | -15.96 | +1.21 | -7.2 … +6.3 | -11.4% | -5.7% |
| bloom | +9.50 | +6.21 | +3.10 | -3.6 … +10.7 | +3.7% | -7.0% |
| fruit | +13.77 | +1.03 | +4.50 | -5.5 … +3.8 | +14.1% | +5.2% |
| tipless | +11.50 | -8.55 | +0.41 | -5.9 … +7.2 | +10.6% | -32.4% |
| dead | +5.22 | -2.50 | +1.69 | -4.5 … +7.3 | -9.8% | +0.5% |
| seed00 | -2.74 | -6.83 | -2.61 | -11.4 … +0.3 | -0.3% | -17.9% |
| seed40 | +13.67 | -6.38 | +2.47 | -3.2 … +6.4 | +6.1% | -18.6% |
| seed75 | -2.16 | -13.23 | -4.18 | -8.6 … +0.5 | +1.3% | +1.7% |
| seed100 | -5.18 | -13.19 | -3.78 | -11.4 … -0.8 | -2.1% | +3.5% |
| phase0 | +18.01 | +3.88 | +3.20 | -6.1 … +4.9 | -7.9% | -4.3% |
| phase1 | +0.84 | -11.61 | -1.58 | -4.6 … +3.9 | -1.5% | -9.5% |
| phase2 | +12.06 | +3.18 | +2.32 | -8.3 … +5.3 | +17.9% | +6.1% |
| phase3 | +11.89 | -11.37 | +0.40 | -2.3 … +7.9 | -5.0% | -6.3% |

Only changes of medians here. Check whether wall time, process CPU, warm
redraw and key generation point in the same direction.

| Case | Cold | CPU cold | Warm | Key |
| --- | ---: | ---: | ---: | ---: |
| first | +3.1% | +3.1% | -5.6% | -0.4% |
| dense | +1.5% | +1.7% | +9.9% | +8.4% |
| 236 | -1.3% | -1.2% | -7.5% | -11.2% |
| 1449 | +2.4% | +2.5% | +14.2% | +5.6% |
| 4112 | +2.3% | +2.2% | -5.2% | +1.1% |
| 11926 | -0.8% | -0.8% | +4.6% | -3.9% |
| 37762 | -0.1% | -0.6% | +6.5% | -1.9% |
| 71472 | +3.7% | +3.6% | -6.0% | -1.8% |
| dry | -1.7% | -2.0% | -3.6% | -8.8% |
| middle | +0.6% | +0.9% | -1.3% | -5.0% |
| wet | +0.4% | +0.4% | +5.7% | -3.5% |
| voice0 | -1.7% | -0.8% | -4.1% | -3.8% |
| voice5 | -0.9% | -1.7% | -3.8% | -4.5% |
| voice6 | -1.5% | -1.2% | +4.3% | -0.3% |
| scar | -2.1% | -2.3% | -11.2% | -3.9% |
| bloom | +3.9% | +3.7% | -5.3% | +16.7% |
| fruit | -1.5% | -1.5% | +3.7% | +4.5% |
| tipless | +1.6% | +1.3% | +3.3% | +12.5% |
| dead | +1.1% | +2.4% | +8.0% | +4.8% |
| seed00 | -5.5% | -5.5% | +5.0% | -5.3% |
| seed40 | +0.9% | +1.3% | +3.2% | +0.8% |
| seed75 | -2.8% | -2.8% | +3.1% | -10.8% |
| seed100 | -6.9% | -6.5% | +0.7% | -4.1% |
| phase0 | +0.3% | +0.4% | -8.7% | +11.6% |
| phase1 | -0.4% | -0.5% | -0.5% | +5.0% |
| phase2 | -2.2% | -1.9% | -6.6% | +9.1% |
| phase3 | +4.0% | +4.2% | -11.5% | -2.8% |

Across **2,592 additional pairs**, B is slower in 1,273.
For 13 of the 27 cases its cold median rises. The median of the
27 relative changes is −0.10%. None of the 27 resampled intervals
has a positive lower bound. No case rises by more than 5% at the
median or more than 15% at p95 in **both** experiments. These checks
cannot establish equivalence. CPU usually follows cold wall time.
Warm redraws can move quite differently, as at 1,449 nodes (+14.2%)
and on the first-quarter image of the same size (−8.7%).

The dense p95 now reads **462.3 → 477.2 ms**. Its change is +14.7% in
the first new block and +1.5% in the reversed one. Both combined p95s
remain above 400 ms. At 37,762 nodes B reaches 1,059.9 ms, above its
1,000 ms aim. At 71,472 nodes both cross 1,500 ms. Both sizes remain
inside their review limits. At water 0.40 the excess for `middle`
shrinks from 21.9% to 4.6%. Preserve the unfavourable observations
alongside the original and the repeat.

</details>

<details>
<summary>All warm re-renders, CPU, streamed keys and cold-stage profiles</summary>

Warm PNG calls with sky and relief retained.

| Case | n | Aureole | Vesper |
| --- | ---: | ---: | ---: |
| first | 96 | 65.9 / 95.3 / 161.6 / 208.9 | 66.4 / 103.9 / 182.1 / 397.9 |
| dense | 624 | 201.0 / 315.7 / 470.9 / 920.0 | 208.8 / 316.7 / 463.4 / 683.0 |
| 236 | 96 | 151.9 / 201.6 / 305.1 / 566.5 | 132.8 / 219.1 / 377.4 / 437.5 |
| 1449 | 96 | 188.6 / 283.0 / 417.9 / 512.8 | 199.9 / 297.7 / 434.4 / 504.8 |
| 4112 | 96 | 228.0 / 324.0 / 467.3 / 900.2 | 211.9 / 308.2 / 451.2 / 568.3 |
| 11926 | 96 | 329.0 / 479.7 / 796.2 / 988.9 | 354.6 / 443.2 / 633.2 / 777.9 |
| 37762 | 96 | 555.0 / 710.7 / 941.3 / 1106.0 | 533.4 / 719.0 / 961.0 / 1034.2 |
| 71472 | 96 | 738.9 / 1068.6 / 1401.0 / 1742.3 | 793.4 / 1051.0 / 1395.0 / 1616.7 |
| dry | 48 | 122.3 / 179.7 / 248.0 / 268.4 | 134.9 / 185.3 / 302.8 / 341.9 |
| middle | 48 | 174.4 / 240.7 / 382.2 / 410.6 | 157.2 / 234.4 / 331.3 / 388.0 |
| wet | 48 | 219.0 / 302.1 / 376.8 / 393.7 | 225.0 / 310.8 / 479.6 / 500.9 |
| voice0 | 48 | 179.3 / 264.3 / 354.9 / 429.6 | 210.2 / 270.6 / 378.4 / 411.2 |
| voice5 | 48 | 182.5 / 266.1 / 381.9 / 421.9 | 222.5 / 282.5 / 371.0 / 410.1 |
| voice6 | 48 | 232.6 / 342.9 / 478.6 / 531.8 | 223.5 / 336.7 / 525.1 / 532.6 |
| scar | 48 | 108.3 / 145.4 / 241.1 / 288.3 | 106.2 / 161.6 / 264.1 / 326.0 |
| bloom | 48 | 204.4 / 338.2 / 461.2 / 513.2 | 225.3 / 309.6 / 444.2 / 680.2 |
| fruit | 48 | 227.5 / 372.7 / 550.5 / 700.5 | 212.8 / 288.2 / 513.4 / 587.2 |
| tipless | 48 | 96.9 / 132.4 / 192.4 / 267.0 | 106.2 / 157.1 / 233.2 / 267.1 |
| dead | 48 | 89.9 / 132.5 / 225.9 / 274.8 | 99.7 / 132.0 / 212.5 / 230.3 |
| seed00 | 48 | 134.3 / 186.6 / 258.8 / 289.9 | 131.9 / 179.2 / 311.1 / 347.4 |
| seed40 | 48 | 140.0 / 189.9 / 269.5 / 310.9 | 135.6 / 166.0 / 227.8 / 320.9 |
| seed75 | 48 | 144.1 / 186.4 / 282.7 / 296.5 | 122.1 / 184.9 / 289.4 / 415.8 |
| seed100 | 48 | 144.7 / 188.9 / 308.2 / 335.0 | 142.8 / 185.8 / 273.1 / 320.0 |
| phase0 | 48 | 229.6 / 309.4 / 461.2 / 516.2 | 239.6 / 315.3 / 403.7 / 524.1 |
| phase1 | 48 | 229.7 / 286.8 / 511.2 / 623.5 | 189.4 / 291.9 / 402.2 / 618.6 |
| phase2 | 48 | 232.8 / 318.7 / 463.2 / 479.2 | 222.2 / 309.8 / 422.5 / 568.2 |
| phase3 | 48 | 207.8 / 276.4 / 401.7 / 767.1 | 227.4 / 295.4 / 434.1 / 551.2 |

Cold process CPU in ms. The trailing column here gives only the increase
in the kernel high-water mark, A / B in MiB. Dedicated sampled results
are [below](#concurrent-work).

| Case | n | Aureole | Vesper | High water Δ MiB |
| --- | ---: | ---: | ---: | ---: |
| first | 96 | 81.2 / 118.1 / 283.3 / 518.7 | 77.7 / 122.9 / 191.7 / 390.5 | 18.6 / 18.9 |
| dense | 624 | 220.4 / 335.8 / 491.8 / 791.6 | 190.6 / 333.0 / 496.0 / 815.8 | 25.8 / 26.0 |
| 236 | 96 | 162.9 / 246.5 / 451.1 / 617.1 | 148.3 / 245.1 / 363.9 / 520.7 | 25.4 / 25.5 |
| 1449 | 96 | 188.6 / 310.3 / 460.5 / 548.3 | 196.5 / 317.7 / 486.4 / 860.4 | 23.9 / 24.0 |
| 4112 | 96 | 243.9 / 350.7 / 523.1 / 806.0 | 251.4 / 355.8 / 497.4 / 779.4 | 23.6 / 23.5 |
| 11926 | 96 | 307.4 / 472.5 / 675.8 / 812.9 | 301.0 / 491.2 / 656.6 / 830.5 | 26.1 / 26.1 |
| 37762 | 96 | 508.0 / 702.6 / 906.7 / 1087.8 | 513.4 / 704.5 / 913.5 / 1148.5 | 34.2 / 32.3 |
| 71472 | 96 | 744.6 / 954.3 / 1183.3 / 1304.6 | 703.0 / 925.7 / 1203.8 / 1359.8 | 40.9 / 37.0 |
| dry | 48 | 153.0 / 215.1 / 283.6 / 364.5 | 145.2 / 217.0 / 313.5 / 350.3 | 20.6 / 20.1 |
| middle | 48 | 192.9 / 272.1 / 383.8 / 439.6 | 202.3 / 280.3 / 461.7 / 501.3 | 24.5 / 24.4 |
| wet | 48 | 231.6 / 298.8 / 449.0 / 612.9 | 201.7 / 305.1 / 444.7 / 464.0 | 25.4 / 25.5 |
| voice0 | 48 | 223.1 / 280.6 / 415.4 / 552.9 | 221.4 / 288.5 / 363.3 / 387.8 | 24.3 / 24.5 |
| voice5 | 48 | 195.4 / 300.7 / 407.3 / 605.2 | 221.5 / 294.1 / 407.7 / 650.3 | 26.0 / 25.8 |
| voice6 | 48 | 256.2 / 328.6 / 474.7 / 542.1 | 211.0 / 308.3 / 386.3 / 448.9 | 27.4 / 27.6 |
| scar | 48 | 114.9 / 180.5 / 326.9 / 528.5 | 129.9 / 174.0 / 291.7 / 367.0 | 20.2 / 20.1 |
| bloom | 48 | 243.9 / 327.6 / 484.4 / 587.7 | 219.6 / 338.0 / 477.7 / 532.0 | 25.3 / 24.9 |
| fruit | 48 | 221.8 / 310.0 / 443.4 / 631.6 | 205.8 / 294.5 / 434.3 / 488.0 | 24.4 / 24.2 |
| tipless | 48 | 120.2 / 161.3 / 233.1 / 242.9 | 110.0 / 159.1 / 257.3 / 277.1 | 24.1 / 24.9 |
| dead | 48 | 104.5 / 144.0 / 195.3 / 240.2 | 110.4 / 146.2 / 195.0 / 240.3 | 24.3 / 24.3 |
| seed00 | 48 | 140.0 / 185.5 / 292.6 / 373.2 | 126.3 / 180.3 / 270.8 / 296.0 | 9.0 / 8.9 |
| seed40 | 48 | 141.9 / 174.4 / 232.8 / 301.5 | 131.2 / 170.5 / 245.2 / 289.5 | 9.4 / 8.8 |
| seed75 | 48 | 142.7 / 187.8 / 248.7 / 324.4 | 139.2 / 188.6 / 257.9 / 344.5 | 9.5 / 9.0 |
| seed100 | 48 | 122.3 / 179.2 / 263.1 / 342.2 | 126.1 / 183.7 / 234.2 / 296.4 | 9.3 / 9.7 |
| phase0 | 48 | 235.8 / 350.2 / 475.9 / 688.8 | 247.1 / 315.8 / 441.1 / 702.4 | 25.1 / 25.1 |
| phase1 | 48 | 252.8 / 338.2 / 487.9 / 527.5 | 231.9 / 341.2 / 464.3 / 645.5 | 25.0 / 25.0 |
| phase2 | 48 | 213.3 / 304.7 / 466.7 / 479.4 | 228.0 / 322.0 / 471.0 / 707.7 | 25.0 / 25.0 |
| phase3 | 48 | 208.6 / 305.9 / 438.2 / 643.0 | 236.5 / 294.5 / 459.5 / 673.0 | 25.4 / 25.0 |

Original fingerprint, before the byte-cache lookup.

| Case | n | Aureole | Vesper |
| --- | ---: | ---: | ---: |
| first | 96 | 0.164 / 0.197 / 1.665 / 139.018 | 0.171 / 0.196 / 0.818 / 6.538 |
| dense | 624 | 0.269 / 0.349 / 1.594 / 9.176 | 0.270 / 0.360 / 1.555 / 7.443 |
| 236 | 96 | 0.286 / 0.435 / 1.789 / 5.642 | 0.279 / 0.399 / 2.855 / 10.479 |
| 1449 | 96 | 1.069 / 1.583 / 3.919 / 7.266 | 1.042 / 1.656 / 3.937 / 6.537 |
| 4112 | 96 | 3.124 / 4.466 / 10.098 / 14.036 | 3.023 / 4.423 / 9.897 / 110.983 |
| 11926 | 96 | 8.693 / 12.817 / 21.523 / 56.580 | 8.206 / 13.105 / 23.058 / 71.276 |
| 37762 | 96 | 31.899 / 46.639 / 81.400 / 109.928 | 31.486 / 48.666 / 97.676 / 124.479 |
| 71472 | 96 | 60.265 / 93.445 / 168.322 / 327.745 | 68.572 / 92.795 / 140.368 / 266.887 |
| dry | 48 | 1.072 / 2.020 / 5.589 / 17.785 | 1.054 / 1.707 / 4.118 / 10.668 |
| middle | 48 | 1.067 / 1.684 / 4.524 / 5.874 | 1.093 / 1.619 / 4.423 / 13.384 |
| wet | 48 | 1.081 / 1.413 / 6.175 / 11.553 | 1.082 / 1.482 / 5.575 / 6.655 |
| voice0 | 48 | 2.131 / 2.921 / 6.554 / 10.470 | 2.059 / 2.952 / 6.936 / 8.818 |
| voice5 | 48 | 2.147 / 2.957 / 7.425 / 9.676 | 2.055 / 3.170 / 8.364 / 24.303 |
| voice6 | 48 | 2.144 / 2.814 / 6.882 / 10.646 | 2.162 / 3.237 / 6.202 / 9.783 |
| scar | 48 | 0.534 / 0.753 / 2.308 / 4.315 | 0.558 / 0.742 / 1.802 / 3.834 |
| bloom | 48 | 1.062 / 1.527 / 2.675 / 6.544 | 1.090 / 1.562 / 3.436 / 26.944 |
| fruit | 48 | 1.588 / 2.352 / 6.079 / 7.945 | 1.615 / 2.292 / 4.881 / 5.717 |
| tipless | 48 | 0.318 / 0.368 / 1.766 / 2.264 | 0.312 / 0.435 / 1.456 / 9.894 |
| dead | 48 | 0.325 / 0.494 / 1.279 / 5.311 | 0.317 / 0.447 / 3.228 / 5.262 |
| seed00 | 48 | 0.069 / 0.077 / 0.353 / 2.172 | 0.068 / 0.075 / 0.253 / 1.453 |
| seed40 | 48 | 0.070 / 0.075 / 0.233 / 0.873 | 0.069 / 0.075 / 0.290 / 0.651 |
| seed75 | 48 | 0.071 / 0.079 / 0.259 / 0.397 | 0.071 / 0.079 / 0.407 / 1.005 |
| seed100 | 48 | 0.069 / 0.075 / 0.177 / 0.404 | 0.070 / 0.080 / 0.416 / 1.458 |
| phase0 | 48 | 1.068 / 1.589 / 3.360 / 25.063 | 1.079 / 1.501 / 6.262 / 7.244 |
| phase1 | 48 | 1.086 / 1.782 / 4.099 / 6.524 | 1.094 / 1.513 / 4.237 / 9.045 |
| phase2 | 48 | 1.087 / 1.499 / 3.774 / 4.532 | 1.044 / 1.701 / 4.781 / 12.560 |
| phase3 | 48 | 1.079 / 1.588 / 3.108 / 4.918 | 1.112 / 1.571 / 3.891 / 6.555 |

24 separately instrumented cold calls per case. Each cell below contains
two medians, A / B in ms. Combine simultaneous stages per observation
before taking the median. Count anatomical and raster work separately.

| Stage | first | dense | voice6 | scar | bloom | 11926 | 71472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anatomy, light | 0.10 / 0.11 | 1.19 / 1.14 | 22.12 / 17.82 | 3.43 / 2.91 | 9.04 / 7.98 | 82.25 / 80.62 | 665.76 / 661.50 |
| Geometry, order | 0.37 / 0.48 | 10.94 / 12.13 | 38.13 / 37.18 | 13.22 / 13.00 | 41.81 / 41.70 | 90.69 / 91.87 | 115.04 / 114.58 |
| Wood, silver | 2.23 / 2.60 | 46.19 / 49.60 | 96.86 / 94.96 | 45.82 / 44.73 | 103.24 / 102.59 | 158.10 / 160.73 | 176.26 / 167.93 |
| Leaf | 17.28 / 19.59 | 133.03 / 147.10 | 46.36 / 43.97 | 13.14 / 13.19 | 59.17 / 63.28 | 51.83 / 52.54 | 53.28 / 49.88 |
| Blossom, seed | — | — | 1.46 / 1.40 | — | 9.20 / 9.55 | 3.18 / 2.99 | 2.09 / 1.72 |
| Roots | 0.01 / 0.01 | 0.01 / 0.00 | 4.28 / 4.71 | 0.01 / 0.00 | 0.01 / 0.01 | 0.01 / 0.01 | 0.01 / 0.01 |
| Image buffers | 3.59 / 3.45 | 4.04 / 4.84 | 4.46 / 4.81 | 4.44 / 4.25 | 4.20 / 4.44 | 4.09 / 4.29 | 1.02 / 5.64 |
| Occlusion | 3.89 / 4.65 | 42.67 / 46.04 | 26.36 / 24.04 | 13.03 / 11.86 | 30.59 / 29.01 | 29.84 / 32.08 | 26.58 / 23.73 |
| Isolation, scatter | 12.97 / 15.62 | 25.06 / 29.60 | 29.98 / 30.17 | 17.12 / 17.86 | 29.06 / 25.63 | 23.14 / 23.35 | 22.81 / 19.25 |
| Room, halo | 15.57 / 20.57 | 19.34 / 20.28 | 22.52 / 19.76 | 20.08 / 21.13 | 23.46 / 23.27 | 23.09 / 19.42 | 24.03 / 23.56 |
| Water | 8.93 / 12.56 | 13.46 / 12.44 | 13.54 / 13.32 | 11.36 / 12.21 | 14.38 / 12.94 | 13.42 / 12.01 | 12.64 / 14.05 |
| Composite | 6.38 / 7.98 | 13.17 / 15.02 | 15.70 / 16.29 | 8.10 / 9.18 | 14.06 / 12.97 | 11.46 / 11.91 | 10.27 / 11.96 |
| PNG | 17.61 / 19.71 | 20.98 / 24.94 | 22.81 / 21.03 | 23.60 / 19.86 | 22.70 / 20.92 | 20.66 / 20.27 | 21.78 / 23.13 |
| Key | 0.18 / 0.25 | 0.52 / 0.38 | 3.42 / 3.17 | 1.04 / 0.69 | 1.66 / 1.72 | 15.45 / 13.71 | 107.67 / 117.15 |
| Remainder | 3.03 / 3.72 | 4.51 / 6.04 | 6.47 / 6.11 | 5.63 / 4.47 | 5.92 / 5.79 | 10.84 / 9.82 | 20.97 / 20.60 |
| Total | 96.47 / 116.35 | 353.72 / 384.16 | 367.42 / 347.44 | 196.89 / 184.14 | 385.33 / 363.13 | 540.07 / 553.22 | 1300.42 / 1299.98 |

| Case | Patches | Patch pixels | Leaves | Wood passes | Flowers | Root calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| first | 6 | 332967 | 5 | 2 | 0 | 1 |
| dense | 188 | 1881870 | 160 | 29 | 0 | 1 |
| voice6 | 175 | 1006109 | 60 | 96 | 0 | 1 |
| scar | 117 | 422953 | 7 | 110 | 0 | 1 |
| bloom | 177 | 1125279 | 84 | 79 | 14 | 1 |
| 11926 | 263 | 930537 | 72 | 182 | 0 | 1 |
| 71472 | 318 | 765484 | 64 | 248 | 0 | 1 |

Stage call counts match, including patch and mesh pixels, for all seven
comparisons. The dense case lays down 188 patches, 160 of them blades.
Within its leaf row, membrane work alone has a median of 52.2 → 55.6 ms
and the leaf mesh and affine work 52.2 → 57.2 ms. At 71,472 nodes the
largest separate spans are projection (215.5 → 220.8 ms), anatomy
(157.3 → 169.2 ms) and run assembly (167.4 → 168.2 ms). There is no
second analysis or movie pass on the still path.

</details>

<details>
<summary>What does a hit save?</summary>

Eight concurrent requests shared one cold draw, seven joins. Each tree
then had 48 warm hits per case. A separate expiry and eviction each
required another draw. Columns with two figures give individual A / B
observations. The bytes, entry count and retained MiB in a filled cache
are the same on both builds. A confirmed ordinary delivery with the same
inputs can skip this lookup and any cached image retrieval entirely.

| Case | First batch | Expired | Evicted | Bytes | Entries | MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seed75 | 225.5 / 190.5 | 366.5 / 182.4 | 273.6 / 226.4 | 276518 | 30 | 7.91 |
| first | 165.7 / 183.2 | 137.3 / 188.6 | 105.2 / 97.4 | 206951 | 32 | 6.32 |
| dense | 307.7 / 437.7 | 259.0 / 400.3 | 321.8 / 279.9 | 283387 | 29 | 7.84 |
| 236 | 229.6 / 204.0 | 154.4 / 164.3 | 175.8 / 168.9 | 246132 | 32 | 7.51 |
| 1449 | 272.7 / 370.7 | 318.1 / 215.8 | 274.4 / 267.1 | 228306 | 32 | 6.97 |
| 4112 | 434.1 / 343.4 | 402.1 / 314.6 | 443.4 / 359.3 | 218885 | 32 | 6.68 |
| 11926 | 562.6 / 513.0 | 585.8 / 419.3 | 623.2 / 433.9 | 226901 | 32 | 6.92 |
| 37762 | 1054.4 / 737.3 | 691.5 / 998.8 | 704.3 / 862.4 | 228096 | 32 | 6.96 |
| 71472 | 1037.8 / 1225.6 | 962.3 / 1096.6 | 807.6 / 1123.6 | 216278 | 32 | 6.60 |

The repeated hit includes the incoming key. The table after it separates
the handoff and key from lookup, where the unit becomes microseconds.

| Case | Hit A | Hit V | Δ median |
| --- | ---: | ---: | ---: |
| seed75 | 0.078 / 0.132 / 0.604 / 0.834 | 0.067 / 0.094 / 0.513 / 2.888 | -28.6% |
| first | 0.095 / 0.184 / 1.237 / 1.376 | 0.091 / 0.227 / 0.784 / 1.923 | +22.9% |
| dense | 0.189 / 0.263 / 1.235 / 1.393 | 0.184 / 0.254 / 0.564 / 0.847 | -3.3% |
| 236 | 0.168 / 0.260 / 1.158 / 2.165 | 0.193 / 0.331 / 0.724 / 1.224 | +27.2% |
| 1449 | 1.082 / 1.791 / 8.573 / 14.660 | 0.913 / 1.039 / 1.813 / 3.911 | -42.0% |
| 4112 | 3.577 / 5.332 / 8.750 / 9.956 | 3.159 / 4.009 / 5.408 / 45.421 | -24.8% |
| 11926 | 10.696 / 17.241 / 32.518 / 143.221 | 10.380 / 13.685 / 28.830 / 77.172 | -20.6% |
| 37762 | 36.780 / 49.411 / 71.438 / 79.014 | 36.477 / 46.084 / 80.947 / 110.401 | -6.7% |
| 71472 | 72.656 / 95.981 / 126.678 / 168.542 | 67.445 / 119.609 / 187.448 / 220.409 | +24.6% |

| Case | Tree | Key with handoff in ms | Lookup in µs |
| --- | --- | ---: | ---: |
| seed75 | A | 0.075 / 0.127 / 0.596 / 0.828 | 1.10 / 1.85 / 4.90 / 17.20 |
| seed75 | B | 0.064 / 0.091 / 0.504 / 2.878 | 1.00 / 1.60 / 5.00 / 41.40 |
| first | A | 0.092 / 0.181 / 1.221 / 1.369 | 1.20 / 2.30 / 6.80 / 24.60 |
| first | B | 0.088 / 0.221 / 0.594 / 1.913 | 1.30 / 2.40 / 4.60 / 292.30 |
| dense | A | 0.187 / 0.259 / 1.228 / 1.383 | 1.20 / 2.10 / 5.40 / 24.30 |
| dense | B | 0.181 / 0.250 / 0.558 / 0.836 | 1.00 / 1.85 / 3.20 / 7.20 |
| 236 | A | 0.166 / 0.256 / 1.147 / 2.154 | 1.10 / 2.30 / 5.30 / 6.90 |
| 236 | B | 0.190 / 0.326 / 0.718 / 1.218 | 1.30 / 2.20 / 2.80 / 6.30 |
| 1449 | A | 1.074 / 1.780 / 8.552 / 13.468 | 2.80 / 5.30 / 13.80 / 1173.50 |
| 1449 | B | 0.907 / 1.031 / 1.800 / 3.887 | 2.50 / 4.05 / 12.70 / 23.90 |
| 4112 | A | 3.559 / 5.198 / 8.728 / 9.938 | 7.80 / 9.40 / 12.30 / 118.40 |
| 4112 | B | 3.143 / 3.990 / 5.391 / 45.404 | 7.00 / 8.85 / 11.10 / 27.70 |
| 11926 | A | 10.677 / 17.222 / 32.498 / 142.297 | 7.40 / 9.00 / 14.30 / 184.20 |
| 11926 | B | 10.362 / 13.666 / 28.811 / 77.068 | 8.20 / 9.40 / 88.10 / 306.10 |
| 37762 | A | 36.761 / 49.391 / 71.420 / 78.996 | 7.50 / 8.70 / 11.70 / 173.00 |
| 37762 | B | 36.458 / 46.068 / 80.929 / 110.380 | 7.40 / 9.30 / 30.60 / 406.10 |
| 71472 | A | 72.623 / 95.958 / 126.656 / 168.520 | 8.00 / 9.55 / 42.10 / 133.00 |
| 71472 | B | 67.421 / 119.587 / 187.354 / 220.384 | 8.10 / 9.95 / 14.00 / 102.50 |

</details>

The [quarter replay](../bench/aureole_quarter.py) changes the sky in the
eleven ordinary grown portraits. It leaves four Firstlight views and one
cross-section in place. Times are individual rounds on B.

| State | Runs in ms | Draws | Edits | Uploads | Skips | Sent bytes | LRU bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 3467.4 | 16 | 0 | 16 | 0 | 3523933 | 3523933 |
| Before | 78.4 / 63.7 / 36.2 | 0 | 0 | 0 | 48 | 0 | 0 |
| New quarter | 2187.8 | 11 | 11 | 11 | 5 | 2479888 | 2479888 |
| After | 19.3 / 19.7 / 26.2 | 0 | 0 | 0 | 48 | 0 | 0 |

<details>
<summary>The earlier programs on both trees</summary>

Use these as separate compatibility runs. The rows follow the
original instruments. Each figure is in ms. The first six rows
use arithmetic means from one invocation. For the 15 sequential
private calls, start the clock before `asyncio.run`. Report median
and maximum only. The older fixture requests at least 11,888 nodes
with its own seed. Recreating `plant_of_size(11888, SEED + 11888)`
in `bench.py` gives 11,972 host and 248 guest nodes at step 2,664
on both sides. This workload does not impose the two busy render
slots used in the [private load test](#eight-additional-private-readers).

The Firstlight probe discards one complete warmup and reports two
passes over six seeds at six water levels. The two continuity rows
are single measurements. Each Clearwater case runs three
rounds. For the Nord and PNG rows, the original Jadeweave program
draws both within **each** tree. PNG is that tree's current painter.
For delivery, the unit is the median of three rounds in one process.
For the ticker, use each program version's `one_run` unchanged in
its own interpreter. Alternate 12 pairs, three single-worker paints
of the 37,762-node body per observation. Give the range and median
of the per-run p95s and maxima. This particular program chooses
its p95 at zero-based index `round(.95 × (n − 1))`.

| Instrument | Case | n | A | B |
| --- | --- | ---: | ---: | ---: |
| bench | PNG mean · 236 | 5 | 217.70 | 189.17 |
| bench | PNG mean · 1449 | 5 | 237.05 | 265.48 |
| bench | PNG mean · 4112 | 5 | 234.33 | 318.95 |
| bench | PNG mean · 11926 | 5 | 381.66 | 498.93 |
| bench | PNG mean · 37762 | 2 | 806.83 | 710.02 |
| bench | PNG mean · 71472 | 2 | 1081.97 | 819.72 |
| bench | Tick · 16 | 1 | 326.60 | 221.00 |
| bench | Defer, p50 / max | 15 | 0.29 / 0.76 | 0.38 / 2.93 |
| bench | Complete, p50 / max | 15 | 14.46 / 286.45 | 16.91 / 397.93 |
| seed_cost | Warm · 36 × 2 | 72 | 132.80 / 159.74 / 239.79 / 252.51 | 140.44 / 176.75 / 296.52 / 418.94 |
| continuity | Capture + check | 1 | 774.43 | 960.87 |
| continuity | Succession | 1 | 687.98 | 693.96 |
| clearwater_cost | Dry | 3 | 113.18 / 148.70 / 384.93 | 58.63 / 64.78 / 94.67 |
| clearwater_cost | Wet | 3 | 1591.66 / 1963.61 / 2288.88 | 1340.09 / 1624.17 / 2478.75 |
| jadeweave_cost | Nord · first | 6 | 28.21 / 34.54 / 45.17 | 30.37 / 33.90 / 42.93 |
| jadeweave_cost | PNG · first | 6 | 93.26 / 99.49 / 124.06 | 95.94 / 115.91 / 217.10 |
| jadeweave_cost | Nord · dense | 6 | 34.68 / 37.14 / 47.30 | 35.90 / 38.65 / 40.40 |
| jadeweave_cost | PNG · dense | 6 | 262.26 / 294.87 / 397.46 | 244.59 / 282.67 / 365.77 |
| jadeweave_cost | Nord · 71472 | 6 | 1193.32 / 1409.69 / 1719.06 | 1260.60 / 1434.18 / 1638.00 |
| jadeweave_cost | PNG · 71472 | 6 | 865.21 / 988.41 / 1072.60 | 847.99 / 892.55 / 1002.90 |
| jadeweave_delivery | Steps | 5 | 201.45 / 332.43 / 434.61 | 198.12 / 272.74 / 319.64 |
| jadeweave_delivery | With delivery | 5 | 2608.12 / 3361.67 / 3638.44 | 2453.11 / 2693.65 / 2977.84 |
| jadeweave_delivery | Unchanged | 5 | 31.43 / 40.80 / 52.07 | 24.51 / 30.16 / 43.94 |
| compare_loop_lag | p95 | 12 | 3.69 / 5.37 / 6.70 | 3.49 / 5.05 / 5.85 |
| compare_loop_lag | max | 12 | 15.24 / 36.29 / 160.43 | 14.58 / 30.28 / 55.76 |

Both standard ticks have 16 commits and 80 counted statements
without delivery. The water input uses one commit and ten counted
statements. The art control checks all 12 combinations of the first,
dense, bloom and 11,926 subjects with the three prior treatments, two
draws each. PNG digests agree there and in the paired Nord and current
views. The seed times differ despite the unchanged painter. The two
whole seed runs were consecutive, B first. Judge ordinary cost using
the larger alternating samples.

With the first Clearwater send held, guild two still advances. Initial
uploads are 16 dry and 17 wet, including one replacement in the wet
case. The three following rounds produce zero additional images dry
and 48 wet on each side. All five independent Jadeweave delivery runs
per version save 48 unchanged draws and uploads and perform 42 of each
when the population changes. Their changing medians range from 2.61
to 3.64 s on A and 2.45 to 2.98 s on B. The larger, instrumented
comparison below tests this separately.

In the continuity probe with matched capture times at 30 minutes and
180 days the two portrait rows, three event rows and one current
state match **in every field**. The baseline image has 49,509 and
41,444 bytes respectively. The final Nord image has 48,194 bytes in
both. Separate wall clocks also preserve each body and PNG. Baseline
metadata then differs at capture time and effective moisture, with
the corresponding differences in the recorded capture. Comparing
the entire baseline row requires matching those clocks.

</details>

### Sixteen guilds

Same established three-round workload, each side starting from the same
16 synthetic guilds. Start with 16 posts, **empty the image cache**, then
verify three stable rounds before the three changing rounds. Even with
motion enabled no clip ran. Each side skipped **48/48 renders and uploads**,
including 36 grown portraits. No byte hits or shared jobs were needed.
Each changing round produced 14 images. The 42 uploads total 9,541,053
bytes on each side. The rendering inputs and final bodies agree. The adapter
tests repeat the skip check with absent, expired and evicted images,
a new process, a stable quarter and after a finished public opening.

The sampling unit is the median of the three changing rounds in each
independent run. Three blocks of 16 such pairs. The relative change of
the two medians and the median of the 48 pairwise changes answer different
questions. The last column counts individual rounds over 3 s, A → B.
For those counts the pooled denominator is 144 per revision. Biology gives
the two medians before the outbox drains.

| Block | n | Aureole | Vesper | Δ median | Paired median | Biology | Rounds >3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed1 | 16 | 2387.97 / 2891.29 / 5051.17 | 2244.21 / 2985.04 / 3663.92 | +3.2% | -1.31% | 314.3 → 324.1 | 20 → 20 |
| mixed2 | 16 | 2542.77 / 3100.31 / 5056.94 | 2478.54 / 2853.65 / 3302.90 | -8.0% | -9.19% | 324.1 → 311.0 | 26 → 17 |
| mixed3 | 16 | 2135.26 / 2652.22 / 3132.75 | 2113.39 / 2778.53 / 4321.92 | +4.8% | +8.81% | 252.9 → 285.4 | 10 → 14 |
| All | 48 | 2135.26 / 2841.03 / 4063.23 / 5056.94 | 2113.39 / 2853.65 / 3850.18 / 4321.92 | +0.4% | -1.36% | 296.8 → 309.9 | 56 → 51 |

**The pooled median clears 3 s, with little margin.** The median
of run medians goes from 2,841.03 to 2,853.65 ms, up 12.62 ms
(**+0.44%**). B takes longer in 23 of the 48 pairs. The median of
the paired changes is −1.36%. There are 16 B runs whose median
exceeds 3 s and 51 of 144 individual B rounds exceed it. Both trees
miss the original 2.40 s aim. The observed change of medians is inside
5%, but the resampling interval reaches +8.0%. This comparison cannot
rule out a 5% increase. Omitting any one block puts the change between
−1.2% and +4.4%.

In a **separate, untimed replay**, I intercepted the files at the two
local endpoints and matched them by synthetic guild and round. All 16
first PNGs and all 42 subsequent PNGs agreed byte for byte and in decoded
RGB. All 58 embed digests changed. All 58 alt digests stayed the same
in this population. The time trials themselves compare counts, total
bytes, drawing inputs and final bodies. They do not hash every outgoing
file for this comparison.

<details>
<summary>First position, omitted blocks and the work inside the round</summary>

For each order, give the minimum / median / maximum change in percent.

| Block | Order | Pairs | Relative change % | Slower |
| --- | ---: | ---: | ---: | ---: |
| mixed1 | AB | 8 | -36.89 / 0.37 / 52.79 | 4 |
| mixed1 | BA | 8 | -40.69 / -3.79 / 17.34 | 4 |
| mixed2 | AB | 8 | -39.15 / -5.51 / 14.20 | 3 |
| mixed2 | BA | 8 | -22.63 / -13.61 / 17.44 | 2 |
| mixed3 | AB | 8 | -7.91 / 0.52 / 59.97 | 4 |
| mixed3 | BA | 8 | -7.78 / 12.27 / 75.12 | 6 |
| All | AB | 24 | -39.15 / -4.14 / 59.97 | 11 |
| All | BA | 24 | -40.69 / 0.08 / 75.12 | 12 |

Omit each complete block in turn, retaining both sides of each pair.
Use the same block resampling as for static sizes.

| Omit | n | Aureole | Vesper | Δ median | Ratio interval % |
| --- | ---: | ---: | ---: | ---: | ---: |
| — | 48 | 2841.03 | 2853.65 | +0.4% | -6.7 … +8.0 |
| mixed1 | 32 | 2775.45 | 2803.68 | +1.0% | -8.9 … +8.3 |
| mixed2 | 32 | 2728.20 | 2847.65 | +4.4% | -3.9 … +12.7 |
| mixed3 | 32 | 2971.15 | 2936.43 | -1.2% | -14.6 … +5.6 |

Intervals covered by one or both painters form the union. The sum includes
overlap. The residual is elapsed time less the measured step and painter
union. Neither subtraction nor the isolated language result is a pure
account of overhead. Preparation of future jobs can overlap the painters.
The rechecked B mock also returns the message and attachment metadata
needed to test receipt confirmation.

| Span | n | Aureole | Vesper | Δ ms | Δ median |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial 16 | 48 | 2335.93 / 3157.98 / 4679.74 / 9150.60 | 2232.24 / 3017.60 / 3734.95 / 4315.95 | -140.38 | -4.4% |
| Stable 16 | 48 | 22.55 / 34.59 / 57.06 / 77.22 | 21.42 / 31.23 / 57.46 / 78.89 | -3.35 | -9.7% |
| Biology | 48 | 188.67 / 296.82 / 513.25 / 714.69 | 180.36 / 309.93 / 471.62 / 564.87 | +13.11 | +4.4% |
| Through delivery | 48 | 2135.26 / 2841.03 / 4063.23 / 5056.94 | 2113.39 / 2853.65 / 3850.18 / 4321.92 | +12.62 | +0.4% |
| Painter union | 48 | 1935.05 / 2462.34 / 3496.65 / 4615.72 | 1813.86 / 2482.28 / 3369.28 / 4025.31 | +19.94 | +0.8% |
| Painter sum | 48 | 3695.11 / 4713.76 / 6613.25 / 8837.97 | 3504.15 / 4743.82 / 6456.44 / 7463.38 | +30.06 | +0.6% |
| Mock union | 48 | 0.140 / 0.194 / 0.338 / 0.368 | 0.285 / 0.447 / 1.034 / 1.811 | +0.253 | +130.7% |
| Mock sum | 48 | 0.140 / 0.194 / 0.338 / 0.368 | 0.285 / 0.447 / 1.034 / 1.811 | +0.253 | +130.7% |
| Outside painters after step | 48 | 11.27 / 18.53 / 50.05 / 153.53 | 10.80 / 21.02 / 39.05 / 44.20 | +2.49 | +13.4% |
| Individual rounds | 144 | 1917.06 / 2852.68 / 4323.60 / 7779.91 | 1968.23 / 2805.93 / 3850.18 / 5038.66 | -46.74 | -1.6% |
| Individual biology | 144 | 175.38 / 293.81 / 708.06 / 1053.36 | 167.36 / 316.55 / 579.49 / 958.31 | +22.74 | +7.7% |
| Individual stable | 144 | 20.15 / 34.98 / 66.40 / 152.39 | 20.42 / 32.30 / 62.43 / 118.60 | -2.67 | -7.6% |

The median union of paint intervals grows by 19.94 ms. The median
time left after the step and outside any painter grows by 2.49 ms.
The union of local sends takes 0.447 ms on B against 0.194 on A.
These medians need not add up. The biological part of the 16-guild
round goes from 296.82 to 309.93 ms. It is longer on B in 27 of 48 pairs,
with a median paired change of +19.45 ms (+6.39%). This comparison includes
the original body work and the database commits. Text selection happens
later, during delivery.

Before the revised attachment acknowledgement and final wording the
same workload gave **3,193.92 → 3,189.09 ms** (−0.15%). Both missed
3 s in that series. B was slower in 20 of 48 pairs with a median
pairwise change of −3.54%. The biological part alone rose from 283.8
to 312.5 ms. Keep both series. The absolute shift on the unchanged A
tree is larger than either observed difference between versions.

| Block | n | Aureole | Vesper | Δ median | Paired median | Biology | Rounds >3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed1 | 16 | 2687.42 / 3136.89 / 3896.70 | 2551.30 / 3230.03 / 3587.90 | +3.0% | +0.71% | 275.9 → 305.5 | 33 → 33 |
| mixed2 | 16 | 2882.75 / 3219.58 / 4296.63 | 2884.13 / 3277.10 / 3471.97 | +1.8% | -4.26% | 283.8 → 320.8 | 34 → 34 |
| mixed3 | 16 | 2840.74 / 3404.99 / 4322.00 | 2620.86 / 3083.67 / 5063.78 | -9.4% | -6.16% | 285.0 → 308.8 | 37 → 33 |
| All | 48 | 2687.42 / 3193.92 / 3913.99 / 4322.00 | 2551.30 / 3189.09 / 4013.73 / 5063.78 | -0.2% | -3.54% | 283.8 → 312.5 | 104 → 100 |

</details>

<details>
<summary>Inside the hourly step, before dispatch</summary>

Why does the step itself rise in both comparisons? Repeat the same
16-guild schedule with the same drawing and fresh interpreters. Take
**32 more pairs** alternating first position. Measure the complete
rounds as before. In a separate inner timer also observe process CPU
and time inside the scheduler. Record nested call spans and ordinary
Python collections. The writer's connection forwards the real SQL
methods and transaction context. Mark the start of `BEGIN IMMEDIATE`
and the return from transaction exit. No expanded SQL traces or
in-memory replacement database. Keep this instrumented run separate.
Instrumentation can change the timing of allocations and collections.

First, the same per-process medians of the three changing rounds.
Then the 96 individual rounds per side, summing each stage over 16
guilds per round. Intervals overlap. The writer includes validation
and generation of the mapping before JSON encoding. The transaction
includes its exit. A classifies transitions inside the transaction
and B just before it. This population has a single journal operation
in the second round. Its insert, consideration for motion and the
interval from the witness query to the writer's return each have 32
observations. Consideration is part of the handoff. The handoff also
routes ordinary updates. That row includes all 16 calls per B round.

| Elapsed | Aureole | Vesper | Δ median | Paired % | Ratio interval % | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Through delivery | 1935.80 / 2554.64 / 3361.16 / 3563.92 | 2052.30 / 2652.23 / 3936.42 / 4073.42 | +3.8% | -0.81% | -6.1 … +9.6 | 16 |
| Original tick timer | 158.58 / 251.93 / 429.57 / 595.39 | 171.77 / 262.43 / 422.16 / 495.66 | +4.2% | +13.37% | -11.7 … +18.9 | 20 |
| Between probes | 158.51 / 251.77 / 429.51 / 595.34 | 171.72 / 262.30 / 422.10 / 495.59 | +4.2% | +13.42% | -11.7 … +18.9 | 20 |
| CPU | 146.45 / 221.44 / 326.17 / 343.46 | 157.09 / 231.41 / 332.14 / 388.96 | +4.5% | +5.11% | -11.0 … +16.7 | 19 |
| Outside collections | 157.58 / 249.95 / 427.72 / 593.39 | 170.77 / 236.06 / 416.34 / 494.04 | -5.6% | -0.36% | -14.7 … +8.0 | 16 |

| Stage | n | Aureole | Vesper |
| --- | ---: | ---: | ---: |
| Within tick | 96 | 151.98 / 247.62 / 444.72 / 994.46 | 163.08 / 266.40 / 542.09 / 2890.33 |
| Process CPU | 96 | 138.29 / 222.28 / 330.99 / 431.08 | 151.03 / 226.57 / 446.01 / 494.63 |
| Grow | 96 | 2.28 / 3.47 / 7.59 / 9.76 | 2.17 / 3.50 / 6.93 / 23.95 |
| Writer | 96 | 135.89 / 215.40 / 413.77 / 939.17 | 144.87 / 221.47 / 476.12 / 2750.37 |
| Body and step checks | 96 | 24.00 / 33.07 / 55.40 / 80.86 | 24.71 / 34.51 / 61.35 / 133.08 |
| Body mapping | 96 | 7.95 / 12.63 / 20.80 / 29.98 | 8.44 / 13.13 / 91.65 / 187.17 |
| Write transaction | 96 | 28.11 / 52.81 / 260.06 / 603.18 | 28.71 / 49.97 / 207.49 / 2506.90 |
| Transaction exit | 96 | 19.69 / 34.70 / 248.46 / 583.99 | 19.59 / 33.49 / 192.98 / 2492.55 |
| Transition classifier | 96 | 0.0556 / 0.0975 / 0.3550 / 1.3242 | 0.0525 / 0.1177 / 0.4238 / 1.4463 |
| GC 0 and 1 | 96 | 0.91 / 1.67 / 3.74 / 5.55 | 0.74 / 1.48 / 4.10 / 8.81 |
| GC 2 | 96 | 0.00 / 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 103.59 / 172.01 |
| Outside collections | 96 | 150.97 / 245.85 / 443.76 / 989.14 | 162.29 / 241.18 / 472.26 / 2888.93 |
| Insert event | 32 | 0.0738 / 0.1038 / 0.2629 / 0.4509 | 0.0787 / 0.0995 / 0.3585 / 1.3475 |
| All handoffs | 96 | — | 0.0355 / 0.0938 / 0.5548 / 2.3871 |
| Consider opening | 32 | — | 0.1121 / 0.1657 / 0.4846 / 0.4902 |
| Query through return | 32 | — | 0.0551 / 0.0740 / 0.5573 / 0.6063 |

All 64 processes record the same first growth, guild 3 in round 2.
In all 32 B cases the check accepts the opportunity. The normal queue
takes precedence at delivery. There are **zero** starts of a movie
and zero intervening PNG draws during the measured ticks. Every
process still delivers the same 42 changed portraits. In B the
median span covering the witness read is 0.0740 ms. Considering the
opening takes 0.1657 ms at the median. Neither is large enough here
to explain a shift of tens of milliseconds in a round.

The B maximum of **2,890.33 ms** inside the scheduler is pair 30,
round 3. It contains 2,492.55 ms summed over 16 transaction exits,
with no event insertion and no full Python collection in that round.
Process CPU is 418.49 ms. This local observation includes waiting
and possible descheduling. It cannot identify a device cause or
establish how often that will happen in service.

| Side | Round | Tick | CPU | With GC 2 | GC 2 if present | Outside GC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1 | 169.55 / 262.33 / 391.23 / 554.97 | 156.86 / 237.38 / 301.47 / 343.46 | 0 | — | 168.56 / 260.01 / 388.81 / 553.18 |
| A | 2 | 151.98 / 234.39 / 444.72 / 994.46 | 138.29 / 209.38 / 344.25 / 431.08 | 0 | — | 150.97 / 233.08 / 443.76 / 989.14 |
| A | 3 | 158.51 / 249.11 / 551.76 / 595.34 | 146.45 / 221.06 / 330.99 / 418.79 | 0 | — | 157.58 / 246.35 / 546.24 / 593.39 |
| B | 1 | 178.40 / 320.28 / 586.81 / 710.63 | 166.41 / 281.64 / 477.62 / 494.63 | 23 | 49.59 / 73.51 / 166.62 / 172.01 | 176.79 / 259.75 / 445.73 / 606.78 |
| B | 2 | 171.72 / 252.24 / 422.10 / 495.59 | 157.09 / 214.93 / 348.37 / 388.96 | 0 | — | 170.77 / 249.90 / 420.13 / 494.04 |
| B | 3 | 163.08 / 236.99 / 652.40 / 2890.33 | 151.03 / 215.60 / 418.49 / 448.03 | 0 | — | 162.29 / 235.63 / 648.65 / 2888.93 |

In **23 of the 32** first rounds on B a generation 2 collection takes
49.59 to 172.01 ms, median 73.51. None occurs in the other two rounds
or in a measured A tick. The median wall times of the first round are
262.33 → 320.28 ms. Removing just the intervals observed in collection
from each sample gives 260.01 → 259.75 ms. This subtraction describes
the overlap. It cannot predict execution with collection disabled.
No production GC policy or timing threshold was changed.

#### Fewer probes and a longer morning

For a lighter check, leave production code and the 16 starting states
unchanged. In temporary copies of the benchmark drivers, record only
the existing start and exit boundaries, the return after each scheduler
tick and the start and end of automatic **generation 2** collections.
Use the normal interpreter thresholds. Do not wrap SQL, growth, storage
or drawing functions in additional timers. After the usual three changing
rounds, continue for **nine more** on the **same clients and bodies**.
These are synthetic observation hours using the same staged last minute
as before. No wall-clock hours are skipped inside a running bot.

Use another 32 fresh process pairs. Each row gives the two distributions
of within-process medians for that span of rounds. Count full collections
by actual location, from the first posts to the last output. The gaps
include the 48 unchanged requests and staging between steps. This trace
does not measure collections at import time or during final shutdown.

| Hours | A | B | Δ median | Paired % | Ratio interval % | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Step 1–3 | 189.49 / 299.51 / 528.23 / 567.78 | 219.55 / 284.98 / 485.77 / 503.79 | -4.9% | +2.26% | -13.4 … +15.4 | 17 |
| Step 4–12 | 229.24 / 304.18 / 497.79 / 503.72 | 224.75 / 303.66 / 394.82 / 475.75 | -0.2% | -0.40% | -5.0 … +10.5 | 15 |
| Step 1–12 | 233.11 / 310.47 / 445.25 / 499.83 | 231.12 / 313.98 / 381.91 / 395.69 | +1.1% | -0.61% | -9.4 … +9.1 | 15 |
| With output 1–3 | 2621.70 / 3253.97 / 4482.32 / 4741.12 | 2508.22 / 2967.99 / 4073.96 / 4582.33 | -8.8% | -9.58% | -14.2 … -1.9 | 11 |
| With output 4–12 | 2380.33 / 2875.08 / 4287.78 / 4627.18 | 2332.77 / 3065.42 / 4478.85 / 4626.09 | +6.6% | +7.72% | -3.5 … +13.8 | 20 |
| With output 1–12 | 2412.79 / 3004.33 / 4234.99 / 4534.27 | 2482.55 / 3002.33 / 4281.48 / 4541.24 | -0.1% | +1.11% | -6.3 … +6.8 | 18 |

Each side made 16 initial portraits. Each then saved all 48 unchanged
renders and uploads. The changing rounds used 168 renders and edits,
37,227,631 bytes in total, on identical inputs. There was no animation.
In every process a single full collection fell inside the observation
window. It happened **during initial posting** in 21 A and all 32 B
runs. The other 11 on A fell in the first step. None fell in steps
2–12 on either revision. The placement reversed under a different
measurement setup. The earlier overlap cannot be attributed to an
unavoidable per-step cost of checking eligibility.

In hours 4–12 the median of step medians changed by −0.2%. Time
through output increased **6.6%** in that same part, with 20 of 32
pairs slower on B. The interval spans a decrease and an increase.
Over all twelve hours the two medians through output are **3,004.33
and 3,002.33 ms**. Both just miss 3 s. Half of the process medians
on each side and 191 of 384 A and 197 of 384 B individual rounds
exceeded 3 s. Keep this longer run separate from the original three
hours. The earlier margin under 3 s is fragile.

| Stage | A n | A ms | B n | B ms |
| --- | ---: | ---: | ---: | ---: |
| First posts | 21 | 51.66 / 75.95 / 126.98 / 130.02 | 32 | 51.36 / 82.15 / 188.03 / 271.58 |
| Stable and gaps | 0 | — | 0 | — |
| Step 1–3 | 11 | 63.08 / 101.40 / 180.35 | 0 | — |
| Output 1–3 | 0 | — | 0 | — |
| Step 4–12 | 0 | — | 0 | — |
| Output 4–12 | 0 | — | 0 | — |

| Round | A step | B step | A with output | B with output |
| --- | ---: | ---: | ---: | ---: |
| 1 | 246.21 / 323.54 / 587.59 / 750.91 | 237.49 / 336.93 / 679.14 / 694.58 | 2415.47 / 3339.80 / 4787.01 / 5699.39 | 2635.22 / 3218.56 / 4300.77 / 4725.22 |
| 2 | 185.30 / 302.74 / 575.19 / 637.16 | 171.29 / 264.70 / 468.96 / 527.91 | 2484.36 / 3258.05 / 4482.32 / 7662.94 | 2396.65 / 2960.14 / 4481.45 / 5295.92 |
| 3 | 168.63 / 291.98 / 913.41 / 1012.84 | 190.56 / 282.28 / 505.56 / 511.40 | 2123.01 / 3244.75 / 4741.12 / 4987.16 | 2321.33 / 3013.59 / 5081.31 / 5723.24 |
| 4 | 165.98 / 274.52 / 414.74 / 492.15 | 191.42 / 313.08 / 499.49 / 610.06 | 1980.16 / 2994.74 / 5015.90 / 5575.84 | 2350.44 / 3175.01 / 4845.03 / 5153.32 |
| 5 | 187.64 / 304.92 / 826.91 / 1436.83 | 190.67 / 288.11 / 474.87 / 621.54 | 2172.55 / 3160.33 / 6144.41 / 7004.02 | 2066.37 / 3092.26 / 4900.77 / 5623.16 |
| 6 | 180.74 / 310.15 / 965.63 / 1200.67 | 207.99 / 318.85 / 591.26 / 626.42 | 2124.78 / 3163.23 / 4640.80 / 4739.57 | 2232.61 / 3231.07 / 4936.46 / 5841.21 |
| 7 | 187.39 / 297.14 / 550.76 / 596.84 | 171.79 / 339.82 / 669.30 / 794.22 | 2302.34 / 2901.85 / 4969.82 / 5221.12 | 2146.69 / 3053.38 / 4824.45 / 5417.86 |
| 8 | 190.84 / 317.82 / 640.27 / 2319.78 | 191.30 / 294.60 / 461.19 / 517.42 | 2140.80 / 2782.49 / 4822.36 / 5464.42 | 1820.84 / 3327.80 / 5608.21 / 5993.26 |
| 9 | 200.69 / 278.58 / 985.04 / 1693.55 | 192.78 / 351.97 / 621.24 / 1757.89 | 1927.20 / 2987.52 / 4809.23 / 4819.18 | 2181.12 / 3259.18 / 5569.48 / 5864.56 |
| 10 | 174.48 / 313.02 / 565.43 / 755.28 | 211.71 / 306.76 / 675.72 / 711.72 | 2208.78 / 2880.40 / 4223.53 / 5017.40 | 2173.52 / 2889.62 / 4678.95 / 5103.94 |
| 11 | 225.43 / 297.96 / 698.41 / 700.66 | 217.80 / 319.66 / 502.75 / 651.47 | 2001.29 / 2871.69 / 4246.46 / 5159.26 | 2187.83 / 2750.32 / 4897.66 / 4995.67 |
| 12 | 173.58 / 308.47 / 808.16 / 869.11 | 199.85 / 280.53 / 634.97 / 801.29 | 2087.37 / 2799.35 / 4625.97 / 6118.57 | 2017.23 / 2789.31 / 4956.65 / 4998.38 |

</details>

### The price of a voice

Each observation is the mean in **microseconds per portrait** over 64
passes through the same 20 inputs after warmup. There are 40 fresh process
pairs. The last column describes individual paired differences. Selection
reuses the signature on the state, while complete composition starts over.
The private reader sends its initial response before any of this work.

| µs / portrait | Aureole | Vesper | Paired Δ |
| --- | ---: | ---: | ---: |
| State | 3.11 / 4.48 / 6.44 / 7.19 | 3.03 / 4.29 / 7.07 / 8.95 | -3.06 / -0.47 / 3.67 / 5.00 |
| Title, passage, milestones | 4.81 / 6.63 / 11.03 / 13.68 | 7.06 / 10.39 / 21.55 / 22.64 | -0.63 / 3.18 / 8.72 / 15.97 |
| Whole panel | 14.16 / 18.92 / 36.73 / 58.06 | 23.39 / 32.80 / 75.52 / 98.67 | -24.25 / 12.40 / 58.69 / 77.87 |
| Greeting | 0.58 / 0.72 / 1.27 / 1.56 | 4.26 / 5.78 / 10.23 / 18.95 | 3.58 / 4.95 / 9.64 / 18.36 |
| Signature | — | 2.78 / 3.48 / 5.41 / 11.85 | — |

The full panel costs 18.92 → 32.80 µs at the median. The median
paired difference is **+12.40 µs**. Sixteen such differences would
amount to about 0.20 ms for one composition per guild. This estimate
gives the order of magnitude. The delivery path can compose again. The selection
itself adds 3.18 µs and the greeting adds 4.95 µs as paired medians.
The signature by itself takes 3.48 µs at the median. The title, passage
and milestones can all read that one result from the transient state.
No change to the PNG key or the byte cache is needed.

<details>
<summary>Before editing 21 of the 324 lines</summary>

| µs / portrait | Aureole | Vesper | Paired Δ |
| --- | ---: | ---: | ---: |
| State | 3.06 / 4.90 / 11.72 / 54.69 | 3.10 / 4.98 / 7.82 / 11.13 | -48.33 / 0.08 / 3.06 / 5.89 |
| Title, passage, milestones | 4.91 / 8.17 / 11.88 / 12.47 | 7.83 / 10.80 / 17.60 / 45.95 | -2.71 / 3.64 / 9.44 / 33.48 |
| Whole panel | 12.30 / 20.92 / 33.34 / 36.65 | 24.05 / 36.22 / 93.07 / 106.64 | 0.91 / 17.35 / 63.37 / 85.56 |
| Greeting | 0.56 / 0.72 / 1.92 / 2.57 | 4.12 / 6.54 / 8.69 / 11.80 | 1.55 / 5.35 / 8.02 / 11.22 |
| Signature | — | 2.68 / 3.95 / 6.04 / 8.34 | — |

The earlier panel's median paired increase was 17.35 µs. A greeting paid a larger
relative increase but only 5.35 µs at the median of the differences.
The separate signature took 3.95 µs at its median. Caching once on the
temporary state avoids several independent reads of the same three traits.
No image work is needed to choose the words.

</details>

## Measuring a single play

Each row measures 24 cold and 24 warm calculations. Cold includes the
exposure and encoder through the returned file. It excludes the separate
identity computation, a subsequent still and all transport. The final
column counts individual cold calls over the case target, then over
the common 3 s review guide. Compare growth against 1 s, small and
medium blooms against 1.5 s, and complex blooms above 10,000 nodes
against 2 s. The last division is for reporting only. Where samples coalesce the
frame count is the actual decoded count.

**Reading these tables.** The measurements retain the original
25,000-node envelope for comparison across every optical revision.
A star marks the original 84,520-node stress control. The body called
`boundary` (24,601 nodes) was inside that envelope. The final
[16,000-node ceiling](#three-first-blooms-at-four-sizes) also excludes
`boundary`. Both get full static portraits. Across the 13 subjects
within the final size limit, **312 of 312** cold draws met the
individual aims. The slowest took 1,322.8 ms, and the largest sampled
increase in resident memory was 37.1 MiB.

| Life | Frames | Bytes | Cold | Warm median | Δ MiB | Over target / 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 17 | 320686 | 272.6 / 364.0 / 593.1 / 637.6 | 357.1 | 31.3 | 0 / 0 |
| fork | 17 | 344164 | 322.6 / 423.8 / 537.6 / 597.4 | 423.6 | 32.6 | 0 / 0 |
| fan | 17 | 287517 | 300.9 / 386.6 / 610.9 / 680.4 | 415.0 | 33.8 | 0 / 0 |
| wait | 17 | 193030 | 215.3 / 317.2 / 463.4 / 569.9 | 331.4 | 29.6 | 0 / 0 |
| lean | 17 | 234390 | 263.0 / 344.7 / 536.3 / 622.6 | 300.0 | 37.1 | 0 / 0 |
| fold | 17 | 345001 | 300.2 / 404.8 / 590.0 / 692.0 | 407.0 | 35.9 | 0 / 0 |
| veiled | 17 | 161279 | 353.8 / 521.0 / 708.3 / 717.3 | 524.9 | 29.6 | 0 / 0 |
| single | 17 | 172496 | 510.5 / 620.8 / 830.2 / 903.4 | 573.0 | 29.6 | 0 / 0 |
| crown | 17 | 263573 | 536.8 / 664.6 / 961.8 / 1322.8 | 680.9 | 33.8 | 0 / 0 |
| cups | 17 | 248001 | 471.0 / 603.9 / 851.8 / 1247.2 | 536.8 | 33.8 | 0 / 0 |
| cluster | 17 | 264788 | 504.2 / 606.1 / 680.1 / 695.7 | 540.9 | 32.1 | 0 / 0 |
| late | 17 | 253261 | 673.2 / 901.0 / 1177.6 / 1247.1 | 783.7 | 37.1 | 0 / 0 |
| bare | 16 | 157127 | 176.9 / 263.1 / 392.2 / 442.8 | 264.2 | 26.4 | 0 / 0 |
| long* | 17 | 227027 | 1362.4 / 1832.2 / 2189.6 / 2279.8 | 1746.6 | 49.5 | — |
| boundary | 17 | 267668 | 1009.6 / 1212.3 / 1398.1 / 1408.2 | 1144.5 | 39.5 | 0 / 0 |

With shared projection, **336 of 336** isolated cold draws within the
tested 25,000-node envelope meet both their individual target and 3 s.
Across 168 shoots the largest value is 692.0 ms (`fold`). Among the
120 smaller blooms the maximum is 1,322.8 ms (`crown`). Across the
48 larger openings it is 1,408.2 ms (`boundary`). The largest file is
345,001 bytes (337 KiB). The largest sampled increase is 39.5 MiB,
including the encoder. The excluded 84,520-node case peaks at
2,279.8 ms and 49.5 MiB. Three of its draws exceed 2 s. The separate
[concurrent series](#concurrent-work) is critical for admission.
Do not infer a runtime bound from these isolated calls.

### What the smaller box saves

Measure the two encoders on **the same prepared object**, with each
going first in 12 of 24 pairs per subject. Compare all 17 sets of indices
and palettes before timing. Require byte-for-byte identical GIFs and
unchanged source planes throughout. Include both light studies, an
over-limit control and the body near the original admission ceiling. This measures
the whole encoder including validation, excluding scene preparation,
the next PNG, the network and all clocks for presenting the result.
Percentages are medians of individual changes. Time columns are
medians in ms. The two order columns split on whether the bounded
version ran first or second. Faster counts the shorter bounded runs.

| Case | Area % | Whole | Box | Δ % | Δ CPU % | Earlier / later % | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 37.6 | 191.6 | 149.8 | -21.8 | -21.9 | -21.8 / -23.9 | 23 |
| stem-unfolding | 41.9 | 190.3 | 151.9 | -21.6 | -21.6 | -17.0 / -21.8 | 24 |
| fork | 41.3 | 178.7 | 151.9 | -18.7 | -18.6 | -15.7 / -21.5 | 20 |
| fan | 33.7 | 187.3 | 143.1 | -22.1 | -22.2 | -20.3 / -24.0 | 22 |
| wait | 18.7 | 166.3 | 110.3 | -34.3 | -34.6 | -30.5 / -36.3 | 24 |
| lean | 25.5 | 187.5 | 131.5 | -29.2 | -29.1 | -29.1 / -30.6 | 24 |
| fold | 37.0 | 189.6 | 154.7 | -15.2 | -15.3 | -14.4 / -18.8 | 22 |
| veiled | 11.2 | 198.9 | 132.2 | -31.5 | -31.6 | -34.4 / -30.8 | 24 |
| single | 10.0 | 210.0 | 141.8 | -35.9 | -35.9 | -32.6 / -40.6 | 23 |
| crown | 44.1 | 194.5 | 170.0 | -19.2 | -19.2 | -22.3 / -14.7 | 21 |
| cups | 48.0 | 184.8 | 154.5 | -16.4 | -16.4 | -22.2 / -13.7 | 21 |
| cups-unfolding | 45.4 | 168.1 | 127.6 | -22.7 | -22.8 | -27.7 / -18.6 | 24 |
| cluster | 49.3 | 205.8 | 199.8 | -11.5 | -11.4 | -13.0 / -6.7 | 15 |
| late | 52.7 | 206.9 | 167.8 | -16.2 | -16.2 | -13.7 / -20.7 | 18 |
| bare | 7.0 | 180.6 | 100.5 | -44.3 | -44.2 | -44.3 / -43.7 | 22 |
| long | 49.9 | 195.6 | 170.8 | -14.7 | -14.8 | -18.1 / -12.7 | 16 |
| boundary | 65.2 | 205.1 | 180.9 | -11.1 | -11.5 | -16.5 / -5.9 | 20 |

The 14 production-size inputs use between 7.0% and 65.2% of the grid
for the pointwise work. Their median area is 37.3%. **299 of 336 pairs
finished sooner** with the bounded encoder at `255b0ec`. The median
of their relative differences is −23.3%, with individual results from
−69.1% to +114.9% and p95 +14.6%. At the boundary the relative median is
−11.1%. The independent trial on the exact candidate source gave 301
of 336 faster and −26.7%. There was a saving on the median for each
fixture, also when the run order is reversed. No guaranteed per-call
saving follows. These percentages apply to the encoder alone.

All 289 indexed views across 17 exposures match, including both
Unfolding studies. The mask check also covers a black response, one
lower-right pixel, the entire field, odd offsets and disjoint channels.
The final file, playback timing and fingerprint recipe are unchanged.

<details>
<summary>Encoder ranges and the independent prototype</summary>

Minimum / median / p95 / maximum in ms, for elapsed and process time.

| Case | Whole | Box | CPU whole | CPU box |
| --- | ---: | ---: | ---: | ---: |
| stem | 131.0 / 191.6 / 292.3 / 297.8 | 101.4 / 149.8 / 208.1 / 351.5 | 130.9 / 191.4 / 286.6 / 292.3 | 101.3 / 149.7 / 206.4 / 324.0 |
| stem-unfolding | 135.7 / 190.3 / 283.5 / 293.2 | 120.3 / 151.9 / 177.6 / 193.1 | 135.7 / 190.1 / 266.6 / 270.5 | 120.3 / 151.9 / 177.6 / 193.1 |
| fork | 157.9 / 178.7 / 277.8 / 299.4 | 124.7 / 151.9 / 232.2 / 257.8 | 157.9 / 178.3 / 277.7 / 290.1 | 123.9 / 151.9 / 232.2 / 257.5 |
| fan | 150.8 / 187.3 / 289.8 / 341.2 | 118.1 / 143.1 / 244.1 / 318.1 | 150.8 / 187.3 / 273.9 / 341.0 | 118.0 / 143.0 / 243.7 / 316.6 |
| wait | 136.3 / 166.3 / 228.2 / 278.3 | 79.2 / 110.3 / 149.3 / 161.8 | 136.3 / 166.2 / 226.7 / 278.2 | 79.2 / 110.3 / 149.2 / 161.7 |
| lean | 146.4 / 187.5 / 264.9 / 281.7 | 101.6 / 131.5 / 163.7 / 188.8 | 144.4 / 187.1 / 264.7 / 281.7 | 101.6 / 129.9 / 163.5 / 187.6 |
| fold | 140.9 / 189.6 / 267.8 / 268.5 | 112.7 / 154.7 / 195.8 / 208.5 | 140.6 / 189.4 / 266.5 / 267.7 | 112.4 / 154.5 / 195.6 / 206.8 |
| veiled | 147.2 / 198.9 / 283.1 / 324.8 | 101.5 / 132.2 / 206.7 / 297.7 | 147.2 / 198.7 / 282.9 / 324.6 | 101.3 / 132.1 / 206.4 / 297.5 |
| single | 155.4 / 210.0 / 313.1 / 322.7 | 113.7 / 141.8 / 221.9 / 236.1 | 155.4 / 209.6 / 307.0 / 322.3 | 113.7 / 141.6 / 221.8 / 236.0 |
| crown | 151.6 / 194.5 / 247.1 / 263.6 | 115.3 / 170.0 / 253.7 / 329.3 | 151.6 / 194.3 / 247.0 / 263.6 | 115.3 / 169.7 / 249.3 / 329.1 |
| cups | 152.5 / 184.8 / 217.4 / 220.4 | 129.2 / 154.5 / 189.0 / 201.3 | 151.8 / 184.7 / 217.3 / 220.0 | 129.2 / 153.1 / 189.0 / 201.2 |
| cups-unfolding | 116.0 / 168.1 / 246.7 / 269.6 | 93.8 / 127.6 / 163.2 / 163.9 | 115.7 / 167.9 / 246.7 / 269.3 | 93.8 / 127.6 / 162.9 / 163.9 |
| cluster | 162.9 / 205.8 / 337.1 / 375.6 | 123.5 / 199.8 / 420.4 / 427.6 | 162.9 / 205.7 / 334.2 / 367.4 | 123.4 / 197.0 / 419.8 / 427.0 |
| late | 146.2 / 206.9 / 261.5 / 276.4 | 120.8 / 167.8 / 232.0 / 252.7 | 146.1 / 206.9 / 260.8 / 276.4 | 120.7 / 167.7 / 231.9 / 252.6 |
| bare | 137.2 / 180.6 / 313.2 / 338.4 | 72.9 / 100.5 / 192.9 / 242.7 | 137.2 / 180.5 / 297.5 / 338.3 | 72.8 / 100.5 / 192.9 / 242.7 |
| long | 131.7 / 195.6 / 293.5 / 318.3 | 132.2 / 170.8 / 220.1 / 221.4 | 131.6 / 195.4 / 293.2 / 318.3 | 132.0 / 170.7 / 219.7 / 221.4 |
| boundary | 160.2 / 205.1 / 274.7 / 280.3 | 127.3 / 180.9 / 248.3 / 248.3 | 160.2 / 205.0 / 274.4 / 280.0 | 127.1 / 180.7 / 240.3 / 246.2 |

First prototype, separate 24 pairs per subject on the same inputs.

| Case | Area % | Whole | Box | Δ % | Δ CPU % | Earlier / later % | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 37.6 | 220.0 | 165.9 | -25.5 | -25.2 | -28.3 / -25.5 | 22 |
| stem-unfolding | 41.9 | 204.3 | 156.9 | -25.7 | -25.7 | -20.9 / -26.8 | 21 |
| fork | 41.3 | 238.0 | 192.0 | -25.6 | -25.6 | -27.8 / -24.5 | 20 |
| fan | 33.7 | 206.5 | 152.3 | -28.1 | -27.9 | -28.1 / -27.2 | 22 |
| wait | 18.7 | 170.3 | 118.9 | -27.1 | -27.1 | -36.9 / -26.8 | 23 |
| lean | 25.5 | 180.5 | 119.8 | -31.6 | -31.6 | -23.9 / -35.3 | 23 |
| fold | 37.0 | 195.2 | 152.2 | -25.2 | -25.1 | -26.4 / -21.6 | 21 |
| veiled | 11.2 | 188.6 | 125.7 | -34.4 | -34.4 | -36.3 / -32.9 | 23 |
| single | 10.0 | 188.0 | 125.0 | -31.8 | -31.8 | -31.5 / -34.2 | 24 |
| crown | 44.1 | 225.7 | 172.9 | -17.8 | -17.8 | -17.9 / -17.8 | 20 |
| cups | 48.0 | 193.3 | 153.8 | -20.9 | -20.8 | -15.7 / -26.7 | 21 |
| cups-unfolding | 45.4 | 193.4 | 149.3 | -25.4 | -25.2 | -28.4 / -20.8 | 21 |
| cluster | 49.3 | 194.3 | 159.3 | -19.4 | -19.4 | -18.3 / -22.8 | 21 |
| late | 52.7 | 211.8 | 166.2 | -19.2 | -19.2 | -24.2 / -14.5 | 20 |
| bare | 7.0 | 196.3 | 113.1 | -37.1 | -37.2 | -35.9 / -41.7 | 24 |
| long | 49.9 | 189.0 | 156.4 | -14.9 | -14.9 | -15.1 / -14.2 | 20 |
| boundary | 65.2 | 211.5 | 184.7 | -12.0 | -11.9 | -13.5 / -8.8 | 17 |

</details>

<details>
<summary>Loaded bodies, all live buffers, CPU and warm draws</summary>

MiB columns here and below give loaded / sampled peak / additional /
change in kernel high water. See [pixel accounting](#pixel-accounting)
for individual allocations. The measurement includes the packed file and
encoder buffers. Each block remains in one process. A change of high-water
mark by itself can miss real temporary use.

| Life | Nodes | Cold | CPU cold | Warm | MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 2 | 272.6 / 364.0 / 593.1 / 637.6 | 272.6 / 363.2 / 586.9 / 637.6 | 260.8 / 357.1 / 427.6 / 434.1 | 27.6 / 58.9 / 31.3 / 30.2 |
| fork | 3 | 322.6 / 423.8 / 537.6 / 597.4 | 322.5 / 423.2 / 537.5 / 597.4 | 329.1 / 423.6 / 588.0 / 823.5 | 27.6 / 60.2 / 32.6 / 30.5 |
| fan | 2 | 300.9 / 386.6 / 610.9 / 680.4 | 300.9 / 386.7 / 610.9 / 680.4 | 292.0 / 415.0 / 502.5 / 539.7 | 27.6 / 61.4 / 33.8 / 31.9 |
| wait | 3 | 215.3 / 317.2 / 463.4 / 569.9 | 215.3 / 317.4 / 463.4 / 569.4 | 229.3 / 331.4 / 408.3 / 418.3 | 27.6 / 57.1 / 29.6 / 27.0 |
| lean | 2 | 263.0 / 344.7 / 536.3 / 622.6 | 263.0 / 343.5 / 536.3 / 622.6 | 225.2 / 300.0 / 415.6 / 512.0 | 27.6 / 64.7 / 37.1 / 34.6 |
| fold | 3 | 300.2 / 404.8 / 590.0 / 692.0 | 298.5 / 404.8 / 589.7 / 691.8 | 271.4 / 407.0 / 456.0 / 519.8 | 27.6 / 63.5 / 35.9 / 33.5 |
| veiled | 1601 | 353.8 / 521.0 / 708.3 / 717.3 | 353.5 / 520.1 / 699.2 / 706.6 | 374.5 / 524.9 / 761.1 / 786.5 | 28.0 / 57.6 / 29.6 / 27.3 |
| single | 1659 | 510.5 / 620.8 / 830.2 / 903.4 | 510.2 / 620.3 / 820.7 / 878.1 | 456.9 / 573.0 / 682.2 / 760.8 | 28.0 / 57.7 / 29.6 / 27.6 |
| crown | 1950 | 536.8 / 664.6 / 961.8 / 1322.8 | 536.4 / 664.3 / 961.4 / 1313.8 | 555.8 / 680.9 / 839.7 / 1002.6 | 28.1 / 61.9 / 33.8 / 31.8 |
| cups | 1691 | 471.0 / 603.9 / 851.8 / 1247.2 | 470.6 / 603.5 / 840.4 / 1245.4 | 354.1 / 536.8 / 929.3 / 935.9 | 28.0 / 61.8 / 33.8 / 31.6 |
| cluster | 1360 | 504.2 / 606.1 / 680.1 / 695.7 | 502.8 / 604.2 / 679.4 / 689.0 | 443.0 / 540.9 / 661.1 / 676.7 | 27.9 / 60.1 / 32.1 / 29.8 |
| late | 13995 | 673.2 / 901.0 / 1177.6 / 1247.1 | 667.6 / 895.5 / 1167.3 / 1239.5 | 638.3 / 783.7 / 936.5 / 939.4 | 32.0 / 69.0 / 37.1 / 36.7 |
| bare | 2 | 176.9 / 263.1 / 392.2 / 442.8 | 176.9 / 263.0 / 391.3 / 433.8 | 181.4 / 264.2 / 363.8 / 378.7 | 27.6 / 53.9 / 26.4 / 23.7 |
| long* | 84520 | 1362.4 / 1832.2 / 2189.6 / 2279.8 | 1326.3 / 1743.7 / 2067.8 / 2197.2 | 1416.2 / 1746.6 / 1916.2 / 2070.4 | 52.9 / 102.3 / 49.5 / 48.8 |
| boundary | 24601 | 1009.6 / 1212.3 / 1398.1 / 1408.2 | 994.6 / 1197.0 / 1371.3 / 1374.6 | 859.9 / 1144.5 / 1466.3 / 1705.5 | 35.3 / 74.8 / 39.5 / 39.2 |

</details>

### Counting the work

12 instrumented repetitions for each of seven actual transitions.
Instrument nested work exclusively, then check on every repetition
that all charged stages sum to elapsed time within 0.002 ms at exported
precision. Each column gives median ms. The two count columns in the
second table distinguish tagged organ and ordinary deposits. A returned
PNG, measured on the very same drawing input to isolate its cost, is a
different job. In the bot it always samples the then-current state.

| Stage | stem | fold | bare | single | cups | late | long |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anatomy | 0.02 | 0.02 | 0.02 | 2.40 | 2.01 | 25.67 | 134.23 |
| Projection | 0.05 | 0.05 | 0.05 | 3.41 | 2.48 | 34.99 | 232.25 |
| Geometry, ordering | 0.21 | 0.62 | 0.04 | 6.03 | 3.74 | 32.64 | 161.25 |
| Optical graph | 0.01 | 0.02 | 0.01 | 1.67 | 1.00 | 16.57 | 87.02 |
| Material | 47.06 | 75.50 | 3.68 | 196.02 | 147.07 | 437.64 | 613.84 |
| Organ, occlusion | 12.78 | 24.15 | 1.45 | 2.20 | 4.02 | 8.26 | 9.43 |
| Other deposits | — | 1.95 | — | 26.73 | 17.56 | 45.91 | 36.98 |
| Setup | 6.71 | 5.75 | 5.14 | 4.94 | 3.24 | 2.35 | 5.85 |
| Exposure glue | 0.06 | 0.07 | 0.04 | 0.39 | 0.35 | 2.51 | 9.48 |
| Focus | 19.10 | 17.90 | 7.47 | 26.87 | 16.30 | 34.41 | 34.28 |
| Environment | 34.65 | 28.30 | 25.56 | 26.15 | 21.74 | 32.37 | 35.72 |
| Water | 30.74 | 27.07 | 20.60 | 21.54 | 17.23 | 34.79 | 27.85 |
| Subject over room | 41.16 | 34.50 | 19.47 | 29.14 | 22.72 | 49.96 | 41.04 |
| Light modulation | 84.39 | 67.74 | 38.75 | 67.35 | 51.26 | 74.47 | 71.72 |
| 17 frames | 31.01 | 30.93 | 10.84 | 11.38 | 20.34 | 42.06 | 26.99 |
| Fixed mask | 2.21 | 2.67 | 2.02 | 2.00 | 1.76 | 3.05 | 1.81 |
| Changed pixels | 25.75 | 22.59 | 15.63 | 16.06 | 15.52 | 26.91 | 20.98 |
| Shared palette | 64.51 | 35.73 | 26.35 | 37.36 | 27.11 | 53.63 | 31.92 |
| Diffusion + mapping | 14.72 | 12.58 | 8.85 | 9.32 | 9.78 | 13.75 | 11.20 |
| Ordered offsets | 10.51 | 12.03 | 2.10 | 2.56 | 8.91 | 16.48 | 11.04 |
| 17 lookups | 7.08 | 7.03 | 1.19 | 1.99 | 5.45 | 9.18 | 8.00 |
| GIF write | 71.36 | 65.48 | 46.95 | 49.89 | 48.56 | 79.28 | 63.10 |
| Encoding glue | 0.71 | 0.63 | 0.55 | 0.47 | 0.45 | 1.01 | 0.68 |
| Remainder | 0.04 | 0.04 | 0.03 | 0.95 | 0.66 | 0.04 | 0.63 |

| Life | Organ | Other | Clip | PNG | Key | Δ MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 6 | 0 | 303.9 / 551.2 / 981.0 | 120.5 / 140.6 / 182.5 | 0.17 / 0.31 / 7.80 | 33.2 |
| fold | 20 | 14 | 414.0 / 512.4 / 631.5 | 156.8 / 195.4 / 336.3 | 0.19 / 0.57 / 0.95 | 34.5 |
| bare | 1 | 0 | 215.8 / 241.8 / 343.3 | 59.8 / 72.7 / 104.1 | 0.19 / 0.36 / 1.19 | 29.5 |
| single | 173 | 172 | 413.0 / 566.4 / 838.7 | 263.9 / 383.7 / 1103.9 | 1.41 / 2.09 / 8.97 | 29.5 |
| cups | 155 | 161 | 393.0 / 476.8 / 587.9 | 177.2 / 239.4 / 362.2 | 1.30 / 1.84 / 3.16 | 31.2 |
| late | 213 | 220 | 930.7 / 1060.9 / 2225.0 | 638.9 / 778.9 / 1490.0 | 13.38 / 16.79 / 58.90 | 35.6 |
| long | 284 | 285 | 1519.0 / 1738.3 / 2065.1 | 1053.6 / 1353.1 / 2353.7 | 72.47 / 107.36 / 258.40 | 46.2 |

Anatomy, projection, optical graph, mark preparation, material and room
each run once per GIF on these single-body fixtures. The new water
column accounts for one fixed projection, four light fields and four
placements. The compositing span now includes the private room copies,
screens and differences inside `_responses` after subtracting nested
stages. Older profiles timed four `Subject.over` calls and left some of
this work under setup. Compare grouped preparation costs across versions.

The seven medians for all 17 compositions together range from
10.8 to 42.1 ms. The corresponding ranges are 123.8 to 1,538.7 ms
for preparing the optical responses and 110.3 to 219.6 ms for mapping
and file work. For `late` the preparation alone takes 818.4 ms,
including a median 495.3 ms for material and the two deposit paths
together. An ordinary PNG on that input takes 778.9 ms. At `long` the
combined anatomy, optical graph, projection and geometry take 642.2 ms.
The region limit and mirror sharing do little to change the cost of
touching all that tissue once. These numbers come from instrumented
runs. Individual medians need not sum to the total median.

<details>
<summary>Can the camera and water hold their material between exposures?</summary>

Take the real source planes, room, seed and extra scatter from each of
15 calls to `prepare` on `255b0ec`. Hold those inputs fixed. Time the
production sequence of four optical responses, then consider three
alternatives. Reuse the Hamming reduction of direct light and transmission
over the room, the projected material and fixed emission in the mirror,
or both. The pool can also keep its gain, drift and refracted material.
Each new scatter still has to be projected and screened against the lit
source, attenuated, refracted and placed behind the body. Room and subject
must meet again even where the crop reaches into the pool.

Every timed call includes its own preparation and the final differences.
Each arm occupies each position six times in 24 groups and follows every
other arm six times. Check all four output surfaces after each call, each
encoded file once per method before timing, and input integrity again at
the end. No anatomy or encoding time enters the stage comparison.

The Rows column counts overlap between the crop and the reflecting band in
output pixels. As is gives the original stage median in ms. The next
three columns give **ms saved** as the median of within-group differences.
The last three report the combined arm's faster groups, median relative
change and its savings divided by that case's independently measured
median cold GIF time. That last percentage shows scale only.

| Life | Box | Rows | As is | Direct | Pool | Both | Faster | Stage Δ % | Scale % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 238 × 306 | 0 | 82.9 | 23.3 | 17.2 | 36.2 | 24 | -44.7 | 8.4 |
| fork | 255 × 306 | 0 | 81.1 | 22.8 | 9.9 | 35.6 | 24 | -44.4 | 8.2 |
| fan | 221 × 340 | 0 | 92.6 | 21.1 | 12.7 | 36.2 | 22 | -42.9 | 7.7 |
| wait | 153 × 221 | 0 | 50.2 | 4.7 | 3.6 | 12.5 | 24 | -25.9 | 3.3 |
| lean | 170 × 255 | 0 | 66.2 | 11.2 | 9.4 | 23.1 | 23 | -35.9 | 5.8 |
| fold | 255 × 289 | 0 | 76.3 | 21.4 | 10.1 | 30.1 | 23 | -40.6 | 6.0 |
| veiled | 323 × 306 | 0 | 87.5 | 25.2 | 12.8 | 40.7 | 23 | -47.3 | 6.4 |
| single | 340 × 289 | 0 | 100.4 | 25.3 | 11.6 | 43.9 | 24 | -44.1 | 6.0 |
| crown | 323 × 272 | 0 | 92.6 | 27.7 | 12.3 | 35.0 | 24 | -44.1 | 4.6 |
| cups | 306 × 289 | 0 | 87.5 | 22.0 | 5.4 | 29.0 | 22 | -39.0 | 4.2 |
| cluster | 340 × 221 | 0 | 88.7 | 28.1 | 18.8 | 40.5 | 24 | -44.3 | 6.1 |
| late | 340 × 391 | 0 | 105.2 | 33.5 | 6.3 | 46.5 | 24 | -47.8 | 4.6 |
| bare | 51 × 153 | 0 | 45.2 | 2.1 | 5.1 | 9.8 | 21 | -20.7 | 3.7 |
| long* | 306 × 408 | 0 | 114.1 | 35.4 | 15.3 | 51.6 | 24 | -48.7 | 3.0 |
| boundary | 357 × 425 | 0 | 130.1 | 50.3 | 23.0 | 70.8 | 24 | -53.7 | 6.3 |

Reusing both terms is faster in 326 of 336 groups admitted under
the original size limit. Median elapsed change is −42.5% for this stage
(−42.6% process CPU). The median saving is 34.9 ms. Across the 14
cases that corresponds to a median 6.0% of a whole cold draw. All
15 crops are disjoint from the pool. Check the overlap separately
before using that fact, since it is not guaranteed by the camera.

Wall time and process CPU time in ms, each as minimum / median / p95 / maximum.

| Life | As is | Direct | Pool | Both |
| --- | ---: | ---: | ---: | ---: |
| stem | 61.9 / 82.9 / 182.4 / 185.9 | 38.8 / 58.9 / 82.7 / 205.2 | 48.1 / 68.5 / 91.1 / 129.4 | 33.2 / 45.8 / 62.6 / 69.0 |
| fork | 68.5 / 81.1 / 120.3 / 155.5 | 47.7 / 59.0 / 95.2 / 127.3 | 55.3 / 71.4 / 98.8 / 101.0 | 38.5 / 48.4 / 59.4 / 60.2 |
| fan | 66.9 / 92.6 / 142.0 / 143.4 | 46.8 / 62.5 / 93.3 / 101.2 | 53.6 / 73.5 / 99.8 / 123.6 | 34.1 / 50.1 / 92.4 / 99.4 |
| wait | 40.5 / 50.2 / 70.3 / 106.0 | 35.8 / 47.7 / 67.7 / 103.2 | 37.2 / 47.3 / 60.6 / 61.0 | 27.9 / 36.9 / 46.6 / 52.0 |
| lean | 45.4 / 66.2 / 78.8 / 94.8 | 39.2 / 49.8 / 76.9 / 101.5 | 38.0 / 53.1 / 71.7 / 87.1 | 29.9 / 39.7 / 57.3 / 68.5 |
| fold | 61.7 / 76.3 / 93.7 / 94.6 | 43.8 / 53.3 / 77.0 / 86.8 | 54.2 / 64.8 / 93.6 / 124.6 | 37.1 / 45.3 / 65.3 / 96.6 |
| veiled | 74.9 / 87.5 / 127.5 / 146.0 | 48.6 / 65.2 / 84.5 / 90.1 | 60.3 / 71.6 / 106.6 / 155.5 | 35.3 / 48.1 / 62.9 / 154.7 |
| single | 81.9 / 100.4 / 160.2 / 189.8 | 58.5 / 77.3 / 111.0 / 117.7 | 73.9 / 89.0 / 111.2 / 142.3 | 41.6 / 56.2 / 79.4 / 84.3 |
| crown | 70.2 / 92.6 / 117.9 / 156.7 | 47.8 / 64.5 / 85.9 / 122.7 | 62.1 / 79.5 / 110.8 / 159.1 | 37.6 / 53.5 / 70.2 / 83.4 |
| cups | 69.8 / 87.5 / 113.1 / 123.5 | 49.5 / 67.1 / 112.4 / 152.7 | 57.9 / 83.4 / 191.8 / 237.3 | 39.1 / 54.5 / 97.2 / 111.2 |
| cluster | 62.6 / 88.7 / 145.2 / 154.2 | 44.8 / 65.2 / 80.1 / 80.2 | 57.1 / 77.0 / 94.6 / 106.6 | 34.6 / 50.3 / 74.2 / 83.3 |
| late | 86.2 / 105.2 / 135.6 / 136.0 | 57.4 / 70.1 / 103.1 / 126.8 | 79.7 / 97.9 / 121.9 / 127.9 | 37.9 / 52.8 / 67.2 / 79.0 |
| bare | 32.8 / 45.2 / 84.1 / 93.7 | 28.6 / 42.1 / 58.3 / 60.8 | 27.7 / 38.0 / 62.5 / 79.1 | 29.9 / 37.7 / 57.3 / 60.8 |
| long* | 97.4 / 114.1 / 146.0 / 182.6 | 58.9 / 76.9 / 106.2 / 106.8 | 82.3 / 100.3 / 152.4 / 161.6 | 45.2 / 58.1 / 73.4 / 98.9 |
| boundary | 102.5 / 130.1 / 171.9 / 186.7 | 60.8 / 80.3 / 107.0 / 109.9 | 83.7 / 111.7 / 145.6 / 156.5 | 43.5 / 63.4 / 86.1 / 98.5 |

| Life | As is | Direct | Pool | Both |
| --- | ---: | ---: | ---: | ---: |
| stem | 61.0 / 82.9 / 181.0 / 182.3 | 38.8 / 58.9 / 82.7 / 190.3 | 48.1 / 68.4 / 91.0 / 125.8 | 33.2 / 45.8 / 62.6 / 69.0 |
| fork | 68.5 / 81.1 / 120.2 / 146.3 | 47.7 / 58.5 / 95.2 / 127.3 | 55.3 / 71.4 / 98.7 / 100.9 | 38.5 / 48.4 / 59.4 / 60.2 |
| fan | 66.9 / 92.6 / 142.0 / 143.4 | 46.8 / 62.4 / 83.5 / 101.0 | 53.6 / 73.5 / 99.8 / 123.6 | 34.1 / 50.1 / 92.4 / 99.3 |
| wait | 40.5 / 50.2 / 70.3 / 105.6 | 35.8 / 47.7 / 67.6 / 103.2 | 37.1 / 47.3 / 60.6 / 61.0 | 27.8 / 36.9 / 46.6 / 52.0 |
| lean | 45.3 / 66.2 / 78.7 / 94.4 | 39.1 / 49.7 / 76.8 / 101.5 | 38.0 / 53.0 / 71.7 / 87.1 | 29.9 / 39.7 / 57.2 / 68.5 |
| fold | 61.6 / 76.2 / 93.7 / 94.5 | 43.8 / 53.2 / 75.2 / 86.7 | 54.2 / 64.8 / 93.3 / 109.0 | 37.1 / 45.3 / 65.3 / 96.6 |
| veiled | 74.9 / 87.5 / 127.0 / 142.5 | 48.6 / 65.2 / 84.5 / 90.1 | 60.3 / 71.5 / 106.6 / 155.4 | 35.3 / 48.0 / 62.9 / 154.6 |
| single | 81.9 / 100.4 / 160.1 / 189.8 | 58.4 / 77.3 / 111.0 / 117.7 | 73.9 / 89.0 / 111.1 / 142.3 | 41.5 / 56.1 / 79.4 / 84.3 |
| crown | 70.2 / 92.6 / 117.8 / 156.7 | 47.8 / 64.5 / 85.9 / 122.7 | 62.1 / 79.5 / 110.8 / 159.1 | 37.6 / 53.4 / 70.1 / 83.4 |
| cups | 69.8 / 87.5 / 113.1 / 123.5 | 49.5 / 67.1 / 112.4 / 152.7 | 57.9 / 83.4 / 191.8 / 236.2 | 39.1 / 54.5 / 97.2 / 111.2 |
| cluster | 62.6 / 88.7 / 145.2 / 154.2 | 44.8 / 65.0 / 80.0 / 80.2 | 57.0 / 77.0 / 94.6 / 106.6 | 34.6 / 50.0 / 74.1 / 83.3 |
| late | 86.2 / 105.1 / 135.6 / 136.0 | 57.4 / 70.1 / 103.1 / 126.8 | 79.7 / 97.9 / 121.9 / 126.1 | 37.9 / 52.8 / 67.2 / 78.9 |
| bare | 32.8 / 45.2 / 84.1 / 93.7 | 28.6 / 42.1 / 58.2 / 60.8 | 27.7 / 38.0 / 62.5 / 78.1 | 29.9 / 36.3 / 55.6 / 60.6 |
| long* | 97.2 / 113.9 / 146.0 / 182.6 | 58.9 / 76.6 / 105.5 / 106.8 | 82.2 / 100.2 / 139.7 / 153.8 | 45.2 / 58.0 / 73.4 / 98.9 |
| boundary | 102.4 / 130.1 / 171.9 / 185.3 | 60.7 / 80.2 / 107.0 / 109.8 | 83.7 / 111.7 / 145.6 / 156.5 | 43.5 / 63.4 / 86.0 / 98.5 |

</details>

#### From four independent exposures to one shared scene

The [implementation](../vesper/motion.py) goes further when the body
and pool are disjoint. It can reuse the direct view of the room itself
without retaining separate transmission maps. Compare complete calls
to `animate`, including the scene and GIF validation, on the very same
bodies. Both sides use the same region-limited encoding. Load the two
versions of motion, scene and water separately, sharing unchanged
primitives. Check static and three difference planes, the 17 RGB
views and the file against the earlier controls before timing.
Clear the three drawing tables between calls. Use 24 paired calls per
life with the order balanced in groups of four. Keep all results.

Each time column starts from a cold draw in the same interpreter.
Δ values are medians of the within-pair differences or relative
changes. Earlier and later show relative elapsed changes grouped by
whether the shared work ran first. Faster counts the 24 pairs.

| Life | Separate | Shared | Δ ms | Δ % | Δ CPU % | Earlier / later % | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 356.5 | 324.7 | -28.0 | -8.3 | -8.3 | -8.4 / -8.3 | 17 |
| fork | 427.3 | 398.2 | -46.7 | -9.7 | -10.2 | -12.9 / -5.4 | 19 |
| fan | 361.6 | 322.0 | -37.0 | -9.5 | -9.5 | -10.6 / -8.2 | 20 |
| wait | 305.3 | 246.2 | -44.2 | -14.9 | -14.9 | -1.9 / -20.3 | 17 |
| lean | 281.3 | 270.6 | -22.4 | -7.7 | -7.6 | -4.7 / -12.9 | 17 |
| fold | 327.1 | 293.5 | -31.7 | -9.6 | -9.6 | -5.7 / -11.7 | 17 |
| veiled | 457.8 | 410.7 | -63.5 | -15.0 | -14.8 | -13.4 / -15.0 | 19 |
| single | 578.7 | 527.0 | -64.4 | -10.7 | -10.7 | -15.6 / -1.9 | 17 |
| crown | 647.9 | 623.2 | -39.7 | -5.9 | -5.9 | -9.8 / -2.5 | 15 |
| cups | 603.0 | 563.5 | -29.7 | -5.3 | -5.7 | -6.2 / -3.1 | 16 |
| cluster | 548.4 | 488.5 | -57.2 | -10.8 | -10.8 | -4.7 / -14.5 | 16 |
| late | 790.4 | 721.2 | -59.1 | -7.4 | -8.0 | -9.3 / -2.5 | 17 |
| bare | 206.8 | 194.0 | -11.8 | -6.0 | -6.0 | -11.6 / -0.6 | 17 |
| long* | 1478.9 | 1364.1 | -72.2 | -4.9 | -4.5 | -5.3 / -1.6 | 17 |
| boundary | 934.5 | 923.4 | -37.2 | -3.8 | -2.2 | -3.3 / -5.3 | 14 |

The shared version finishes earlier in **238 of 336 pairs** up to
25,000 nodes. Median savings are 33.6 ms, 8.2% of elapsed time and
8.5% of CPU. The saving persists in both orders (8.9% first and 7.3%
second). All 14 median paired changes favour sharing. The smallest
relative change is 3.8% at `boundary`, where the analysis of old wood
and the drawing of the body still take considerable time. The larger
`long` control saves 4.9%, outside that count. Thirty-three milliseconds
alone cannot resolve the cost of overlapping two large drawings.

All 60 optical planes, 255 sampled RGB frames and 15 complete GIFs
agree before timing. The 720 timed calls also preserve the original
bytes. This comparison measures test cases with equal weight. Actual
transition rates and the distribution of body sizes are unknown.

<details>
<summary>Paired whole-file ranges and the preceding region-only series</summary>

| Life | Separate | Shared | CPU separate | CPU shared |
| --- | ---: | ---: | ---: | ---: |
| stem | 275.4 / 356.5 / 418.4 / 442.8 | 261.5 / 324.7 / 385.9 / 435.7 | 275.2 / 356.3 / 418.3 / 442.8 | 261.0 / 324.7 / 383.4 / 427.2 |
| fork | 331.8 / 427.3 / 542.4 / 754.8 | 302.3 / 398.2 / 499.4 / 650.0 | 331.7 / 427.3 / 539.8 / 751.2 | 302.3 / 395.7 / 490.4 / 645.6 |
| fan | 256.5 / 361.6 / 444.1 / 454.5 | 227.3 / 322.0 / 392.6 / 435.0 | 256.4 / 361.4 / 444.1 / 454.4 | 227.3 / 321.9 / 392.5 / 434.9 |
| wait | 241.3 / 305.3 / 368.5 / 409.7 | 206.7 / 246.2 / 341.2 / 465.0 | 241.3 / 305.0 / 368.4 / 409.6 | 205.9 / 244.8 / 341.2 / 465.0 |
| lean | 231.4 / 281.3 / 370.8 / 396.5 | 224.9 / 270.6 / 356.3 / 412.6 | 231.1 / 281.3 / 365.6 / 396.4 | 224.8 / 270.6 / 354.0 / 411.2 |
| fold | 284.2 / 327.1 / 428.3 / 436.3 | 255.5 / 293.5 / 383.1 / 383.8 | 284.2 / 327.1 / 427.0 / 436.3 | 255.5 / 293.5 / 383.0 / 383.8 |
| veiled | 368.3 / 457.8 / 669.7 / 711.2 | 337.2 / 410.7 / 537.8 / 551.4 | 368.0 / 456.3 / 669.2 / 710.2 | 336.9 / 410.3 / 537.4 / 550.1 |
| single | 397.8 / 578.7 / 755.3 / 895.0 | 425.3 / 527.0 / 712.3 / 727.0 | 397.5 / 576.0 / 750.2 / 892.9 | 425.0 / 524.6 / 708.1 / 725.2 |
| crown | 470.7 / 647.9 / 842.7 / 885.0 | 483.4 / 623.2 / 806.0 / 951.1 | 470.3 / 646.7 / 834.7 / 884.4 | 483.1 / 620.7 / 805.6 / 947.7 |
| cups | 486.9 / 603.0 / 755.2 / 783.3 | 435.4 / 563.5 / 789.6 / 817.6 | 485.8 / 602.6 / 751.1 / 782.8 | 435.0 / 560.6 / 785.4 / 816.6 |
| cluster | 428.7 / 548.4 / 698.4 / 809.1 | 402.0 / 488.5 / 653.1 / 725.0 | 428.3 / 547.9 / 698.1 / 808.8 | 401.7 / 487.6 / 652.8 / 720.4 |
| late | 586.8 / 790.4 / 886.5 / 993.0 | 589.3 / 721.2 / 1052.4 / 1190.9 | 582.7 / 784.5 / 881.8 / 975.2 | 585.2 / 716.5 / 1023.7 / 1141.0 |
| bare | 165.7 / 206.8 / 259.2 / 265.8 | 164.7 / 194.0 / 258.5 / 271.3 | 165.7 / 206.8 / 259.2 / 265.8 | 164.7 / 193.9 / 258.2 / 271.3 |
| long* | 1163.2 / 1478.9 / 1679.7 / 1697.1 | 1197.4 / 1364.1 / 1735.4 / 1767.1 | 1101.7 / 1402.9 / 1554.2 / 1629.1 | 1130.3 / 1306.6 / 1656.9 / 1680.2 |
| boundary | 806.3 / 934.5 / 1067.0 / 1193.0 | 738.8 / 923.4 / 1090.7 / 1172.1 | 781.2 / 918.3 / 1037.3 / 1134.2 | 729.0 / 894.5 / 1068.3 / 1131.9 |

The following measurements are separate runs of `255b0ec`, before
sharing the mirror and direct placement. Their measurement times differ
from the final series. Use the paired study above for the intervention.

| Life | Frames | Bytes | Cold | Warm median | Δ MiB | Over target / 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 17 | 320686 | 344.4 / 429.2 / 752.6 / 784.1 | 448.4 | 35.1 | 0 / 0 |
| fork | 17 | 344164 | 289.3 / 434.3 / 547.1 / 735.3 | 483.3 | 32.8 | 0 / 0 |
| fan | 17 | 287517 | 348.9 / 468.1 / 686.3 / 694.0 | 447.3 | 32.8 | 0 / 0 |
| wait | 17 | 193030 | 220.9 / 377.4 / 607.0 / 638.5 | 328.7 | 29.0 | 0 / 0 |
| lean | 17 | 234390 | 264.1 / 399.1 / 474.5 / 479.8 | 437.7 | 30.7 | 0 / 0 |
| fold | 17 | 345001 | 403.5 / 505.3 / 688.5 / 1046.4 | 486.6 | 37.0 | 1 / 0 |
| veiled | 17 | 161279 | 486.3 / 635.5 / 830.1 / 935.1 | 578.7 | 31.7 | 0 / 0 |
| single | 17 | 172496 | 463.4 / 729.3 / 894.8 / 1048.0 | 698.4 | 31.4 | 0 / 0 |
| crown | 17 | 263573 | 608.7 / 757.3 / 1023.9 / 1093.6 | 806.8 | 35.2 | 0 / 0 |
| cups | 17 | 248001 | 557.9 / 684.5 / 1190.8 / 1526.7 | 625.9 | 32.8 | 1 / 0 |
| cluster | 17 | 264788 | 530.7 / 667.4 / 890.7 / 935.2 | 614.1 | 31.6 | 0 / 0 |
| late | 17 | 253261 | 764.8 / 1018.0 / 1369.7 / 1667.4 | 1015.8 | 37.1 | 0 / 0 |
| bare | 16 | 157127 | 209.4 / 266.7 / 355.3 / 405.3 | 247.4 | 24.7 | 0 / 0 |
| long* | 17 | 227027 | 1294.0 / 1710.4 / 2061.0 / 2256.8 | 1637.5 | 46.0 | — |
| boundary | 17 | 267668 | 811.7 / 1115.4 / 1360.6 / 1433.7 | 1179.0 | 39.6 | 0 / 0 |

On `255b0ec` the original size check admits 14 of these 15 cases.
All **336** admitted cold calls stay below 3 s. Individual engineering
targets are missed twice. Fold takes 1,046.4 ms once and cups takes
1,526.7 ms once. The slowest permitted call in this series takes
1,667.4 ms (late). The maximum RSS increase is 39.6 MiB. The largest
production file, fold, contains 345,001 bytes. A small file is not
evidence of a cheap scene.

| Work | n | Movie | Δ MiB | Wake latency | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 362.2 / 444.2 / 600.8 / 601.4 | 35.1 | 0.28 / 3.04 / 6.94 / 56.90 | 10 / 4 / 3 / 0 / 0 |
| stem + PNG | 24 | 979.6 / 1473.4 / 1721.0 / 1726.5 | 69.3 | 1.32 / 8.49 / 17.90 / 129.80 | 165 / 40 / 11 / 2 / 0 |
| cups | 24 | 630.0 / 722.4 / 929.6 / 1042.6 | 33.3 | 0.38 / 4.13 / 8.27 / 67.07 | 24 / 5 / 2 / 0 / 0 |
| cups + PNG | 24 | 1378.6 / 2287.7 / 3071.0 / 3811.3 | 75.0 | 1.59 / 9.87 / 20.14 / 137.50 | 265 / 46 / 12 / 2 / 0 |
| late | 24 | 790.7 / 1132.2 / 1405.0 / 1576.9 | 37.6 | 0.44 / 5.39 / 10.15 / 81.51 | 42 / 23 / 10 / 0 / 0 |
| late + PNG | 24 | 2105.2 / 2505.4 / 3328.9 / 3433.2 | 76.8 | 1.11 / 8.70 / 17.99 / 214.51 | 279 / 32 / 9 / 1 / 1 |
| long* | 24 | 1504.5 / 1808.1 / 2333.6 / 2418.9 | 50.1 | 0.58 / 5.99 / 10.77 / 80.14 | 80 / 19 / 8 / 0 / 0 |
| long* + PNG | 24 | 2794.7 / 3436.8 / 4583.4 / 5492.0 | 94.4 | 1.38 / 9.15 / 19.00 / 103.70 | 398 / 84 / 24 / 2 / 0 |
| boundary | 36 | 1016.7 / 1479.2 / 2706.1 / 3174.5 | 43.7 | 0.57 / 6.41 / 12.15 / 131.98 | 138 / 20 / 5 / 1 / 0 |
| boundary + PNG | 36 | 2394.1 / 3075.9 / 4103.7 / 4215.5 | 84.2 | 1.24 / 9.26 / 18.62 / 254.56 | 542 / 91 / 26 / 5 / 1 |

Under the original 25,000-node limit, the permitted shoots and
blooms beside the large still take over 3 s in **27 of 108** attempts.
The counts are zero for stem, two for cups, five for late and twenty
of 36 for boundary. That last case has a 3,075.9 ms median and a
4,103.7 ms p95. Alone, one of its 36 clips crosses 3 s. The earlier
single-job series and these repeated worker runs differ in both
harness and time of execution. The combined RSS increase reaches
84.2 MiB at the boundary. The excluded long case crosses 3 s 21 of
24 times beside the still.

The largest pooled p95 of the admitted groups here is 9.87 ms.
One cups-plus-PNG round exceeds the 15 ms target (15.37 ms). The
longest single wake delay of 254.56 ms is in boundary-plus-PNG.
The excluded long control has another individual round over 15 ms.
These observations justify a closer look at both tails and admission.

| Work | n | Movie | Δ MiB | Wake latency | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 1 | 508.1 | 22.3 | 0.26 / 4.19 / 9.83 / 12.55 | 0 / 0 / 0 / 0 / 0 |
| stem + PNG | 1 | 1674.1 | 54.2 | 1.43 / 7.70 / 16.95 / 22.10 | 7 / 0 / 0 / 0 / 0 |
| cups | 1 | 784.1 | 21.7 | 0.36 / 4.49 / 12.84 / 25.34 | 2 / 0 / 0 / 0 / 0 |
| cups + PNG | 1 | 2206.7 | 55.1 | 1.63 / 9.25 / 18.08 / 23.89 | 7 / 0 / 0 / 0 / 0 |
| late | 1 | 865.7 | 28.5 | 0.29 / 5.26 / 9.31 / 13.78 | 0 / 0 / 0 / 0 / 0 |
| late + PNG | 1 | 2116.1 | 56.6 | 1.00 / 6.44 / 10.79 / 15.29 | 2 / 0 / 0 / 0 / 0 |
| long* | 1 | 1994.5 | 40.6 | 0.63 / 6.50 / 11.66 / 26.34 | 2 / 0 / 0 / 0 / 0 |
| long* + PNG | 1 | 3437.1 | 69.6 | 1.17 / 8.30 / 16.71 / 54.42 | 13 / 3 / 1 / 0 / 0 |

One initial attempt is useful for detecting an unusual start, not
estimating an upper bound. With the still, all three cases within
the initial limit take less than 2.21 s here. The excluded 84,520-node
control takes 3.44 s. The stage that follows repeats first use
systematically.

| Stage | stem | fold | bare | single | cups | late | long |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scene through modulation | 225.2 / 351.2 / 484.1 | 229.9 / 287.5 / 443.9 | 110.5 / 140.9 / 215.6 | 420.5 / 504.5 / 913.7 | 325.6 / 476.6 / 557.7 | 585.6 / 735.2 / 875.0 | 1135.3 / 1526.1 / 1961.9 |
| 17 compositions | 20.4 / 28.4 / 47.9 | 15.2 / 22.0 / 28.5 | 8.6 / 13.0 / 16.5 | 8.6 / 13.0 / 30.4 | 19.3 / 23.8 / 41.0 | 18.7 / 24.4 / 37.4 | 19.2 / 24.1 / 49.1 |
| Mapping, masks and container | 146.0 / 210.2 / 366.2 | 106.4 / 137.3 / 198.4 | 86.8 / 100.3 / 164.3 | 110.3 / 148.9 / 212.6 | 122.7 / 140.0 / 194.0 | 117.4 / 154.7 / 266.5 | 110.0 / 145.0 / 176.8 |
| Total | 391.7 / 619.7 / 826.4 | 381.4 / 456.4 / 620.0 | 208.8 / 278.2 / 364.4 | 543.3 / 668.9 / 1061.2 | 496.6 / 642.5 / 770.2 | 742.0 / 909.1 / 1160.5 | 1316.5 / 1704.0 / 2120.9 |
| PNG fallback | 117.7 / 138.9 / 198.3 | 122.9 / 179.7 / 606.3 | 52.2 / 75.2 / 170.7 | 281.6 / 344.0 / 417.2 | 216.2 / 310.8 / 482.5 | 527.0 / 681.5 / 723.9 | 950.8 / 1304.2 / 1560.9 |
| Key | 0.17 / 0.26 / 0.62 | 0.18 / 0.24 / 0.90 | 0.17 / 0.24 / 2.93 | 1.40 / 1.97 / 8.66 | 1.40 / 1.98 / 4.36 | 11.05 / 16.85 / 25.87 | 66.52 / 92.91 / 192.61 |

The 17 frame compositions together take 13.0 to 28.4 ms across
the seven case medians. The stage through the prepared scene takes
140.9 to 1,526.1 ms. The latter is the 84,520-node stress case. Even
the 13,995-node bloom needs 735.2 ms there and 681.5 ms for a separate
ordinary PNG. Detector, file and return have different costs.

| Method | Life | Bytes | Total | After exposure | Save | Δ MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GIF | stem | 320686 | 339.5 / 447.4 / 738.5 | 125.5 / 157.1 / 324.2 | 42.7 / 58.8 / 77.1 | 33.7 |
| GIF | cups | 248001 | 523.5 / 611.8 / 798.6 | 128.0 / 163.8 / 202.4 | 47.1 / 60.3 / 70.8 | 28.7 |
| plain | stem | 263266 | 292.3 / 434.7 / 685.3 | 115.1 / 179.9 / 348.7 | 34.4 / 58.2 / 92.6 | 45.7 |
| plain | cups | 186418 | 548.4 / 654.4 / 787.9 | 152.0 / 200.5 / 282.7 | 56.6 / 59.9 / 148.1 | 45.5 |
| median | stem | 204499 | 390.0 / 683.3 / 843.9 | 196.9 / 417.2 / 582.9 | 52.0 / 65.3 / 229.6 | 48.4 |
| median | cups | 160423 | 774.3 / 885.1 / 1207.4 | 315.1 / 441.3 / 708.8 | 52.2 / 74.9 / 138.8 | 47.5 |
| ordered | stem | 292879 | 366.6 / 791.8 / 1357.3 | 148.4 / 381.4 / 663.7 | 46.4 / 82.4 / 228.3 | 45.6 |
| ordered | cups | 217500 | 483.4 / 707.5 / 973.5 | 158.0 / 197.7 / 402.8 | 45.8 / 67.0 / 85.1 | 45.2 |
| diffusion | stem | 1119034 | 962.1 / 1121.3 / 1646.0 | 436.8 / 569.5 / 976.6 | 111.1 / 165.5 / 351.9 | 45.7 |
| diffusion | cups | 1164441 | 619.5 / 774.4 / 960.7 | 238.4 / 274.6 / 359.2 | 73.4 / 89.5 / 144.9 | 46.8 |
| local | stem | 1680486 | 3548.2 / 4772.4 / 8058.2 | 3164.5 / 4401.7 / 7637.2 | 77.2 / 94.4 / 161.2 | 47.6 |
| local | cups | 1905087 | 3575.9 / 5145.7 / 5365.5 | 3078.0 / 4618.6 / 4937.9 | 74.1 / 100.8 / 149.2 | 47.5 |
| APNG | stem | 1509864 | 837.3 / 1133.5 / 1563.5 | 609.1 / 871.7 / 1201.2 | 549.6 / 781.5 / 1094.1 | 52.4 |
| APNG | cups | 2137648 | 1364.3 / 1551.6 / 1907.5 | 916.3 / 1069.7 / 1271.2 | 859.5 / 1023.5 / 1191.2 | 56.3 |
| WebP | stem | 726972 | 4219.2 / 5372.4 / 7992.3 | 4015.1 / 5083.0 / 7711.2 | 3981.3 / 5007.5 / 7647.3 | 60.6 |
| WebP | cups | 554946 | 5288.7 / 8251.8 / 9428.9 | 4807.1 / 7513.7 / 8433.2 | 4755.9 / 7443.8 / 8370.4 | 68.5 |
| WebP 88 | stem | 144354 | 583.0 / 839.7 / 1027.3 | 381.2 / 504.3 / 627.4 | 345.4 / 452.3 / 557.0 | 35.6 |
| WebP 88 | cups | 134854 | 778.0 / 1046.2 / 2127.1 | 345.8 / 520.9 / 1181.1 | 303.8 / 452.6 / 1041.0 | 36.4 |

Lossless WebP meets the size limit in both cases here. Its save step
alone takes a median 5.01 and 7.44 s. The second increases RSS by
68.5 MiB. The two APNGs and four GIFs with independent palettes or
moving error diffusion all exceed 1 MiB. WebP at quality 88 wins on
bytes, at the cost of the edge and background errors shown in the
colour controls. The selected GIF has median save times of 58.8 and
60.3 ms. Include composition and palette work and the medians are
447.4 and 611.8 ms.

</details>

<details>
<summary>Full-grid profile before the region limit, on 173f29d</summary>

| Stage | stem | fold | bare | single | cups | late | long |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anatomy | 0.02 | 0.03 | 0.02 | 2.09 | 2.12 | 17.76 | 122.34 |
| Projection | 0.04 | 0.05 | 0.04 | 2.60 | 3.50 | 23.98 | 186.21 |
| Geometry, ordering | 0.27 | 0.50 | 0.04 | 5.35 | 5.00 | 20.37 | 152.08 |
| Optical graph | 0.02 | 0.02 | 0.01 | 1.38 | 1.19 | 10.43 | 91.71 |
| Material | 33.91 | 62.45 | 2.95 | 197.51 | 173.30 | 381.11 | 541.52 |
| Organ, occlusion | 10.69 | 21.83 | 1.41 | 1.35 | 4.56 | 5.39 | 7.41 |
| Other deposits | — | 1.19 | — | 23.39 | 19.55 | 30.87 | 29.64 |
| Setup | 16.36 | 23.61 | 14.93 | 15.61 | 14.89 | 15.68 | 13.56 |
| Exposure glue | 0.06 | 0.08 | 0.04 | 0.48 | 0.40 | 1.47 | 7.76 |
| Focus | 16.02 | 18.30 | 6.57 | 22.11 | 18.08 | 33.08 | 27.32 |
| Environment | 29.47 | 28.39 | 25.44 | 28.66 | 25.38 | 27.44 | 25.69 |
| Water | 34.15 | 40.11 | 26.30 | 34.76 | 36.65 | 38.69 | 37.52 |
| Subject over room | 46.32 | 48.72 | 10.99 | 56.03 | 44.67 | 68.18 | 62.97 |
| Light modulation | 61.21 | 62.63 | 38.42 | 61.65 | 58.49 | 62.39 | 58.99 |
| 17 frames | 46.69 | 48.84 | 47.51 | 48.16 | 46.93 | 46.81 | 44.56 |
| Fixed mask | 2.23 | 1.99 | 1.86 | 2.02 | 1.80 | 2.30 | 1.97 |
| Changed pixels | 22.20 | 22.33 | 24.73 | 21.51 | 20.10 | 20.32 | 23.24 |
| Shared palette | 43.24 | 37.35 | 23.57 | 49.85 | 31.08 | 37.45 | 28.40 |
| Diffusion + mapping | 13.41 | 11.81 | 8.79 | 8.72 | 10.39 | 10.91 | 11.34 |
| Ordered offsets | 25.24 | 24.29 | 25.26 | 25.36 | 22.41 | 21.62 | 23.31 |
| 17 lookups | 16.42 | 13.43 | 14.29 | 13.41 | 13.23 | 13.79 | 12.91 |
| GIF write | 62.05 | 62.89 | 44.56 | 53.18 | 78.04 | 57.61 | 63.22 |
| Encoding glue | 0.72 | 0.73 | 0.47 | 0.36 | 0.49 | 0.55 | 0.57 |
| Remainder | 0.05 | 0.81 | 0.04 | 0.83 | 0.68 | 0.96 | 1.24 |

At 84,520 nodes
each of anatomy, projection and geometry takes more than 120 ms at the
median. The 17 output blends together take about 45 ms. With only two
nodes their total is about 47 ms. The cost of the old body is clearly
visible in the single preparation.

</details>

<details>
<summary>Full ranges of the grouped profile and the format comparison</summary>

Group preparation through light modulation, the 17 frame compositions
and the combined palette, mask and encoder work. Each cell gives minimum / median / maximum in ms.

| Stage | stem | fold | bare | single | cups | late | long |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scene through modulation | 159.9 / 287.9 / 638.1 | 249.4 / 290.7 / 404.6 | 108.2 / 123.8 / 171.3 | 308.5 / 423.5 / 683.0 | 270.3 / 323.1 / 439.7 | 644.5 / 818.4 / 2042.3 | 1304.4 / 1538.7 / 1778.2 |
| 17 compositions | 16.3 / 31.0 / 221.9 | 21.6 / 30.9 / 38.6 | 9.0 / 10.8 / 15.9 | 8.1 / 11.4 / 15.8 | 15.6 / 20.3 / 34.5 | 24.5 / 42.1 / 67.4 | 20.7 / 27.0 / 50.9 |
| Mapping, masks and container | 121.8 / 219.6 / 383.5 | 142.2 / 175.4 / 342.0 | 88.6 / 110.3 / 156.1 | 94.7 / 121.5 / 159.5 | 101.3 / 123.1 / 163.3 | 152.1 / 210.1 / 344.3 | 122.4 / 154.3 / 235.5 |
| Total | 303.9 / 551.2 / 981.0 | 414.0 / 512.4 / 631.5 | 215.8 / 241.8 / 343.3 | 413.0 / 566.4 / 838.7 | 393.0 / 476.8 / 587.9 | 930.7 / 1060.9 / 2225.0 | 1519.0 / 1738.3 / 2065.1 |
| PNG fallback | 120.5 / 140.6 / 182.5 | 156.8 / 195.4 / 336.3 | 59.8 / 72.7 / 104.1 | 263.9 / 383.7 / 1103.9 | 177.2 / 239.4 / 362.2 | 638.9 / 778.9 / 1490.0 | 1053.6 / 1353.1 / 2353.7 |
| Key | 0.17 / 0.31 / 7.80 | 0.19 / 0.57 / 0.95 | 0.19 / 0.36 / 1.19 | 1.41 / 2.09 / 8.97 | 1.30 / 1.84 / 3.16 | 13.38 / 16.79 / 58.90 | 72.47 / 107.36 / 258.40 |

Ten repetitions per [treatment](#actual-container-comparison). Total
starts with the scene. The next interval includes the work after optical
preparation. Save is a subset of it. The comparison encoders keep full
RGB sequences for inspection, whereas the chosen method retains only
the working subset and bounded indexed differences. Compare these
implementations as measured. The memory difference need not generalise
to every implementation of a file format.

| Method | Life | Bytes | Total | After exposure | Save | Δ MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GIF | stem | 320686 | 329.2 / 392.8 / 564.5 | 139.6 / 161.2 / 234.7 | 49.8 / 57.8 / 86.6 | 30.9 |
| GIF | cups | 248001 | 524.4 / 656.2 / 791.7 | 150.9 / 189.3 / 278.0 | 52.3 / 64.0 / 169.8 | 31.7 |
| plain | stem | 263266 | 281.6 / 323.9 / 413.7 | 134.1 / 150.2 / 228.4 | 41.0 / 48.3 / 97.0 | 45.5 |
| plain | cups | 186418 | 524.4 / 579.7 / 734.4 | 151.6 / 203.1 / 235.1 | 45.2 / 61.9 / 88.1 | 45.5 |
| median | stem | 204499 | 481.2 / 607.6 / 915.7 | 311.1 / 431.1 / 636.0 | 40.3 / 63.5 / 97.4 | 47.3 |
| median | cups | 160423 | 711.4 / 829.0 / 1204.7 | 274.8 / 426.6 / 557.6 | 57.9 / 67.6 / 81.0 | 47.4 |
| ordered | stem | 292879 | 294.7 / 485.7 / 615.4 | 152.4 / 216.1 / 362.6 | 46.4 / 60.6 / 139.2 | 46.2 |
| ordered | cups | 217500 | 552.7 / 679.6 / 814.8 | 172.9 / 228.2 / 399.9 | 52.8 / 68.4 / 175.8 | 46.2 |
| diffusion | stem | 1119034 | 458.6 / 542.9 / 631.9 | 276.3 / 334.1 / 388.9 | 75.5 / 81.7 / 148.2 | 46.0 |
| diffusion | cups | 1164441 | 699.9 / 845.3 / 951.5 | 252.2 / 343.6 / 411.7 | 74.9 / 110.0 / 194.7 | 46.5 |
| local | stem | 1680486 | 2727.4 / 5065.1 / 6659.0 | 2575.4 / 4845.0 / 6448.9 | 57.4 / 105.4 / 143.7 | 48.0 |
| local | cups | 1905087 | 3186.5 / 4068.7 / 5018.0 | 2694.1 / 3678.5 / 4679.8 | 73.3 / 102.7 / 137.0 | 47.3 |
| APNG | stem | 1509864 | 789.2 / 1015.9 / 1313.5 | 623.5 / 752.3 / 1088.7 | 577.1 / 697.8 / 973.1 | 52.9 |
| APNG | cups | 2137648 | 1082.9 / 1349.1 / 1527.8 | 749.4 / 919.9 / 1160.5 | 718.5 / 856.2 / 1120.9 | 57.5 |
| WebP | stem | 726972 | 4004.6 / 4617.2 / 5493.3 | 3840.4 / 4441.5 / 5213.9 | 3800.5 / 4395.4 / 5172.8 | 60.6 |
| WebP | cups | 554946 | 4629.6 / 5040.5 / 5239.6 | 4197.8 / 4552.3 / 4820.5 | 4149.1 / 4507.7 / 4722.0 | 68.3 |
| WebP 88 | stem | 144354 | 635.9 / 715.9 / 864.6 | 421.2 / 456.5 / 542.0 | 367.4 / 401.9 / 481.4 | 37.3 |
| WebP 88 | cups | 134854 | 746.8 / 835.5 / 1225.9 | 376.4 / 419.3 / 811.8 | 319.1 / 381.4 / 744.8 | 36.2 |

The chosen GIF takes a median 392.8 ms and 656.2 ms overall on these
two lives. The saves account for 57.8 and 64.0 ms. Both APNGs and all
four examples with fresh palette selection or moving error diffusion
exceed 1 MiB. Lossless WebP meets the byte ceiling but needs 4.40 s
and 4.51 s for the save alone. Its second case reaches an additional
68.3 MiB. Lossy WebP at quality 88 has the fewest bytes, with losses
at the bright edges and in the sky. Plain GIF is faster here but
introduces visible bands. Use the actual colour comparisons to judge
the cost of each compromise.

The **first** codec experiment on `173f29d` yielded the following
results. It used the whole grid for each blend.

| Method | Life | Bytes | Total | After exposure | Save | Δ MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GIF | stem | 320686 | 452.0 / 520.1 / 766.5 | 211.4 / 257.6 / 440.9 | 52.8 / 61.2 / 124.3 | 30.6 |
| GIF | cups | 248001 | 552.2 / 779.4 / 1184.3 | 182.1 / 211.6 / 435.9 | 56.0 / 64.1 / 112.6 | 29.5 |
| plain | stem | 263266 | 373.6 / 434.2 / 602.4 | 137.7 / 184.5 / 292.5 | 46.8 / 64.2 / 108.4 | 45.2 |
| plain | cups | 186418 | 565.1 / 729.7 / 832.4 | 174.0 / 209.7 / 340.5 | 46.8 / 70.9 / 105.4 | 45.8 |
| median | stem | 204499 | 509.2 / 758.7 / 850.3 | 317.0 / 480.9 / 554.1 | 48.6 / 66.4 / 93.5 | 47.3 |
| median | cups | 160423 | 778.6 / 872.4 / 1042.7 | 326.7 / 419.7 / 562.2 | 44.7 / 81.1 / 101.4 | 47.2 |
| ordered | stem | 292879 | 412.5 / 510.7 / 768.2 | 161.8 / 235.5 / 437.8 | 53.4 / 64.0 / 218.8 | 45.8 |
| ordered | cups | 217500 | 518.4 / 607.3 / 881.9 | 134.4 / 173.3 / 306.8 | 41.3 / 56.6 / 148.8 | 46.0 |
| diffusion | stem | 1119034 | 502.6 / 604.0 / 763.3 | 273.6 / 312.8 / 535.2 | 78.2 / 91.7 / 118.2 | 45.7 |
| diffusion | cups | 1164441 | 669.2 / 815.2 / 1150.1 | 260.0 / 351.1 / 575.8 | 72.1 / 104.5 / 163.3 | 46.7 |
| local | stem | 1680486 | 3379.5 / 5982.1 / 7210.5 | 3083.3 / 5625.1 / 6969.4 | 71.6 / 108.1 / 231.2 | 48.3 |
| local | cups | 1905087 | 3489.6 / 5158.7 / 5569.3 | 2974.8 / 4589.4 / 5069.2 | 89.3 / 108.6 / 181.2 | 49.1 |
| APNG | stem | 1509864 | 873.3 / 972.2 / 1237.7 | 590.4 / 736.5 / 872.1 | 555.0 / 684.4 / 824.1 | 52.5 |
| APNG | cups | 2137648 | 1322.4 / 1388.6 / 1986.7 | 849.5 / 915.5 / 1357.5 | 802.4 / 868.4 / 1294.1 | 57.3 |
| WebP | stem | 726972 | 4268.6 / 4850.5 / 5477.3 | 3947.2 / 4562.7 / 5168.6 | 3909.2 / 4507.5 / 5102.4 | 60.5 |
| WebP | cups | 554946 | 4826.6 / 5601.5 / 6336.4 | 4431.7 / 5103.1 / 5597.4 | 4354.3 / 5051.1 / 5527.1 | 68.3 |
| WebP 88 | stem | 144354 | 537.8 / 590.9 / 800.5 | 326.9 / 371.0 / 513.4 | 286.3 / 322.4 / 470.9 | 35.6 |
| WebP 88 | cups | 134854 | 726.9 / 989.3 / 1119.4 | 368.5 / 483.5 / 590.9 | 321.5 / 426.2 / 536.9 | 35.8 |

In that experiment lossless WebP spent a median 4.51 and 5.05 seconds on the saves alone.
Its second case also exceeds the 64 MiB increase sought for one ordinary
movie. APNG fits the local time window but misses the byte limit. Plain
GIF can be cheaper but leaves stronger contour bands. The selected GIF
keeps the unmoving pixels stable and stays under 1.19 seconds end to
end across these two ten-run samples.

</details>

### How much life to admit

These are **earlier exploratory controls** underlying the first 25,000-node
guard. Allow the same actual seed to grow below entry vitality at 0.54
for a varying prelude, then apply the same healthy 336-step run at 0.95.
Measure six cold and six warm calls per body. The last three are
especially long, with no synthetic amplification of the work inside
the renderer. A first opening can occur this late. All have 13 tips.
The limits bound optional work only. Every host still gets the correct
biological bloom and static portrait.

| Nodes | Step | Flowers | Cold | Warm | Δ MiB | Bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24601 | 6836 | 11 | 1056.9 / 1226.4 / 1581.1 | 1133.4 / 1202.7 / 1474.8 | 37.85 | 267668 |
| 38584 | 10836 | 11 | 1036.8 / 1287.8 / 1659.1 | 1238.0 / 1312.4 / 1528.5 | 36.27 | 254158 |
| 52852 | 14836 | 12 | 1132.3 / 1246.1 / 1531.3 | 1321.5 / 1517.9 / 1601.9 | 38.88 | 253703 |
| 68784 | 19336 | 11 | 1200.4 / 1685.8 / 1876.5 | 1090.5 / 1494.5 / 1863.2 | 41.96 | 223830 |
| 116185 | 32836 | 13 | 1506.0 / 1775.5 / 2233.4 | 1664.5 / 1887.3 / 2028.8 | 51.84 | 215076 |
| 166953 | 47336 | 10 | 2244.5 / 2521.7 / 2860.2 | 1991.9 / 2162.4 / 2487.3 | 59.32 | 199201 |
| 249068 | 70836 | 13 | 3627.7 / 5320.5 / 6148.9 | 3129.3 / 3986.4 / 5133.5 | 78.86 | 205027 |

Four also ran beside the largest PNG for 12 repetitions apiece.
Only minimum / median / maximum for elapsed time. The lag summary
counts individual observed wakes on the loop.

| Nodes | Movie | PNG | Total | Over 3 s | Δ MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24601 | 1931.9 / 2527.9 / 3179.9 | 1636.7 / 2107.0 / 2686.1 | 1933.2 / 2529.5 / 3188.0 | 4 | 80.49 |
| 38584 | 2417.1 / 2903.3 / 4140.0 | 2071.9 / 2290.6 / 3579.2 | 2418.1 / 2904.8 / 4141.3 | 5 | 79.40 |
| 52852 | 2348.6 / 3171.3 / 3951.8 | 1878.5 / 2727.0 / 3476.0 | 2349.4 / 3173.2 / 3954.6 | 9 | 81.27 |
| 68784 | 2587.8 / 2900.5 / 3789.0 | 2086.8 / 2407.1 / 3089.8 | 2590.6 / 2903.2 / 3794.3 | 5 | 82.08 |

| Nodes | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 |
| --- | ---: | ---: | ---: | ---: |
| 24601 | 9597 | 1.12 / 7.90 / 16.17 / 161.58 | 117 / 16 / 6 / 2 / 0 | 10.02 |
| 38584 | 10344 | 1.29 / 9.09 / 17.99 / 160.56 | 171 / 32 / 7 / 2 / 0 | 13.11 |
| 52852 | 10256 | 1.29 / 9.50 / 19.33 / 80.51 | 179 / 31 / 7 / 0 / 0 | 12.44 |
| 68784 | 10807 | 1.22 / 8.29 / 16.45 / 68.80 | 133 / 25 / 4 / 0 / 0 | 10.21 |

The 249,068-node movie needs a median 5.32 s and about 79 MiB extra for
only 205,027 bytes of output. Byte size cannot be the only guard.
At 52,852 nodes, nine of twelve overlapped movies crossed 3 s. At
24,601 nodes four of twelve crossed. Even a small tip count does not
make the largest body cheap. The 32-tip guard also bounds the risk of
wide exposed crowns and counts the guest. The combined limits are
conservative controls on admission, with no guarantee of a particular
elapsed time. The next measurements include a separate larger run
of the 24,601-node near-limit case (`boundary`).

## Concurrent work

### One or two static jobs

24 rounds per case per revision. Two simultaneous jobs cross a barrier.
Memory readings include the loaded body before drawing, the sampled
peak, increase and change of the kernel high-water mark, in MiB.
Each following row of wake times gives its pooled p50 / p95 / p99 /
maximum over actual observations. Counts are strict exceedances of 15 /
30 / 50 / 100 / 200 ms. The last two columns consider the p95 **of
each round**, reporting the worst and the number over 15 ms.

| Case | Tree | Wall time | MiB | PNG KiB |
| --- | --- | ---: | ---: | ---: |
| dense × 1 | A | 318.3 / 451.4 / 751.7 / 878.7 | 26.8 / 52.8 / 26.0 / 25.8 | 276.7 |
| dense × 1 | B | 240.6 / 401.3 / 544.1 / 564.9 | 26.8 / 52.9 / 26.1 / 25.2 | 276.7 |
| dense × 2 | A | 478.4 / 703.4 / 1147.6 / 1389.9 | 26.8 / 77.6 / 50.8 / 49.8 | 276.7 / 277.0 |
| dense × 2 | B | 539.7 / 808.0 / 1026.3 / 1093.4 | 26.8 / 77.0 / 50.2 / 49.2 | 276.7 / 277.0 |
| 37762 × 1 | A | 627.7 / 854.5 / 1194.1 / 1448.8 | 39.0 / 72.6 / 33.6 / 33.6 | 222.8 |
| 37762 × 1 | B | 650.4 / 759.3 / 983.1 / 1071.6 | 39.1 / 71.5 / 32.5 / 32.4 | 222.8 |
| 37762 × 2 | A | 1501.1 / 1938.6 / 2270.0 / 2338.3 | 39.0 / 104.8 / 65.7 / 65.4 | 222.8 / 222.5 |
| 37762 × 2 | B | 1131.1 / 1726.4 / 2123.0 / 2159.0 | 39.1 / 101.3 / 62.3 / 62.0 | 222.8 / 222.5 |
| 71472 × 1 | A | 1066.0 / 1384.6 / 1556.5 / 1572.1 | 50.1 / 91.9 / 41.8 / 41.2 | 211.2 |
| 71472 × 1 | B | 1116.7 / 1390.6 / 1633.4 / 1756.8 | 50.1 / 88.1 / 38.0 / 37.5 | 211.2 |
| 71472 × 2 | A | 2020.1 / 2575.0 / 3001.7 / 3558.4 | 50.1 / 130.9 / 80.8 / 80.2 | 211.2 / 211.0 |
| 71472 × 2 | B | 2247.8 / 2796.5 / 3329.5 / 3769.3 | 50.1 / 123.3 / 73.2 / 72.6 | 211.2 / 211.0 |

| Case | Tree | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Rounds >15 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | A | 5877 | 0.37 / 3.72 / 7.24 / 78.99 | 8 / 3 / 1 / 0 / 0 | 6.23 | 0 |
| dense × 1 | B | 5460 | 0.28 / 2.82 / 5.84 / 33.22 | 3 / 1 / 0 / 0 / 0 | 4.57 | 0 |
| dense × 2 | A | 8219 | 0.57 / 4.17 / 8.68 / 92.85 | 19 / 5 / 2 / 0 / 0 | 6.93 | 0 |
| dense × 2 | B | 8426 | 0.61 / 4.82 / 9.88 / 37.38 | 22 / 3 / 0 / 0 / 0 | 7.46 | 0 |
| 37762 × 1 | A | 8779 | 0.70 / 5.69 / 10.12 / 64.86 | 22 / 5 / 3 / 0 / 0 | 7.89 | 0 |
| 37762 × 1 | B | 8337 | 0.62 / 5.15 / 9.04 / 60.78 | 15 / 4 / 1 / 0 / 0 | 7.70 | 0 |
| 37762 × 2 | A | 12546 | 1.46 / 8.80 / 18.13 / 112.61 | 191 / 28 / 7 / 1 / 0 | 13.64 | 0 |
| 37762 × 2 | B | 12297 | 1.35 / 7.78 / 15.30 / 94.77 | 131 / 17 / 5 / 0 / 0 | 10.53 | 0 |
| 71472 × 1 | A | 12072 | 0.83 / 6.29 / 11.60 / 98.44 | 71 / 12 / 4 / 0 / 0 | 7.50 | 0 |
| 71472 × 1 | B | 12254 | 0.90 / 6.19 / 11.73 / 199.82 | 73 / 15 / 5 / 1 / 0 | 7.58 | 0 |
| 71472 × 2 | A | 15602 | 1.72 / 9.28 / 19.27 / 266.62 | 267 / 54 / 20 / 2 / 1 | 12.42 | 0 |
| 71472 × 2 | B | 15833 | 1.83 / 10.10 / 20.97 / 104.54 | 344 / 72 / 24 / 1 / 0 | 15.08 | 1 |

In the first block, all pooled p95s are below 15 ms. The two
largest simultaneous drawings take 2,575.0 → 2,796.5 ms at the median
(+8.6%). Their wake p95 rises from 9.28 to 10.10 ms and one B round
reaches 15.08 ms. B has 344 delays over 15 ms in 15,833 wakes (2.17%)
against 267 in 15,602 (1.71%). The largest pause, 266.62 ms, occurs
on A. On B, one large drawing already produces a 199.82 ms pause.

#### Changing the process order

The first 24 rounds in each row above started one complete process
before the other. The largest two-job comparison warranted repetition.
Repeat the six comparisons three times, reversing the starting order,
also changing the sequence of cases. The following tables include the
original 24 rounds, for **96 per row per revision**. No new inputs or
changed bodies. This remains concurrent rendering without animation.

| Case | A | B | Δ median | Δ p95 | A first | B first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 263.2 / 443.2 / 686.6 / 878.7 | 217.4 / 406.7 / 597.8 / 887.4 | -8.2% | -12.9% | -41.8 | -35.5 |
| dense × 2 | 478.4 / 754.8 / 1207.6 / 1487.3 | 445.1 / 741.4 / 1261.0 / 1350.1 | -1.8% | +4.4% | -2.7 | -10.9 |
| 37762 × 1 | 627.7 / 930.8 / 1365.6 / 1448.8 | 650.4 / 892.7 / 1320.3 / 1395.3 | -4.1% | -3.3% | -54.7 | -26.2 |
| 37762 × 2 | 1198.0 / 1898.9 / 2881.5 / 3132.8 | 1131.1 / 1972.1 / 2589.6 / 3948.3 | +3.9% | -10.1% | -71.5 | +187.8 |
| 71472 × 1 | 895.5 / 1278.6 / 1616.5 / 1966.0 | 890.5 / 1287.9 / 1633.4 / 3037.8 | +0.7% | +1.0% | +69.8 | -46.1 |
| 71472 × 2 | 1842.1 / 2653.2 / 3343.0 / 3558.4 | 1900.7 / 2713.4 / 3368.8 / 3802.7 | +2.3% | +0.8% | -23.3 | +239.0 |

Time is the wall duration of the entire barrier group. Last two columns
give the difference between medians in ms (B minus A) over the 48 rounds
in each order. The latency column below describes the distribution of
the 96 individual round p95s. Max is the largest single delay and peak Δ
the largest sampled RSS increase above the loaded process, in MiB.
These legacy programs preserve per-round distributions and totals,
without a list of individual wakeups for pooling across processes.

| Case | Tree | Wakes | Counts | p95 by round | Rounds >15 | Max | Peak Δ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | A | 23487 | 44 / 11 / 3 / 0 / 0 | 1.59 / 3.02 / 5.53 / 6.23 | 0 | 78.99 | 26.1 |
| dense × 1 | B | 22038 | 32 / 12 / 4 / 1 / 0 | 0.85 / 3.01 / 4.57 / 6.26 | 0 | 125.94 | 26.2 |
| dense × 2 | A | 33258 | 98 / 21 / 9 / 0 / 0 | 1.92 / 4.46 / 6.93 / 8.68 | 0 | 92.85 | 58.9 |
| dense × 2 | B | 33409 | 110 / 18 / 5 / 2 / 1 | 2.15 / 4.19 / 7.35 / 8.45 | 0 | 332.92 | 50.3 |
| 37762 × 1 | A | 35427 | 150 / 34 / 12 / 2 / 0 | 3.04 / 5.92 / 7.43 / 8.95 | 0 | 129.88 | 33.9 |
| 37762 × 1 | B | 35224 | 99 / 19 / 7 / 3 / 1 | 3.27 / 5.54 / 7.73 / 10.29 | 0 | 270.64 | 52.4 |
| 37762 × 2 | A | 50456 | 787 / 133 / 35 / 5 / 0 | 5.12 / 8.56 / 12.94 / 15.50 | 1 | 178.16 | 77.5 |
| 37762 × 2 | B | 50577 | 856 / 134 / 32 / 4 / 0 | 4.95 / 8.87 / 12.05 / 16.46 | 2 | 145.28 | 62.4 |
| 71472 × 1 | A | 47615 | 247 / 45 / 15 / 2 / 0 | 4.35 / 6.02 / 7.50 / 8.89 | 0 | 169.69 | 42.3 |
| 71472 × 1 | B | 47383 | 250 / 52 / 16 / 2 / 0 | 4.42 / 6.03 / 7.58 / 10.72 | 0 | 199.82 | 38.3 |
| 71472 × 2 | A | 62814 | 1328 / 259 / 86 / 9 / 2 | 6.41 / 9.65 / 12.58 / 14.64 | 0 | 303.65 | 81.5 |
| 71472 × 2 | B | 62857 | 1399 / 294 / 80 / 7 / 0 | 6.71 / 10.03 / 13.25 / 15.69 | 2 | 186.19 | 74.8 |

<details>
<summary>All four groups of 24. Each time cell shows A / B in ms.</summary>

| Case | Block | First | Wall p50 | Wall p95 | Wake p95 | Wake max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 1 | A | 451.4 / 401.3 | 751.7 / 544.1 | 3.72 / 2.82 | 78.99 / 33.22 |
| dense × 1 | 2 | B | 428.0 / 372.1 | 630.7 / 507.4 | 3.53 / 2.85 | 41.33 / 125.94 |
| dense × 1 | 3 | A | 435.6 / 404.7 | 597.5 / 509.8 | 2.78 / 2.83 | 38.55 / 57.40 |
| dense × 1 | 4 | B | 473.8 / 452.0 | 617.5 / 614.5 | 3.55 / 3.64 | 68.96 / 57.27 |
| dense × 2 | 1 | B | 703.4 / 808.0 | 1147.6 / 1026.3 | 4.17 / 4.82 | 92.85 / 37.38 |
| dense × 2 | 2 | A | 784.6 / 777.3 | 1356.8 / 1295.5 | 5.26 / 4.74 | 87.84 / 66.49 |
| dense × 2 | 3 | B | 764.5 / 647.8 | 1062.5 / 893.7 | 4.66 / 3.75 | 50.09 / 38.22 |
| dense × 2 | 4 | A | 745.1 / 786.0 | 1021.1 / 1330.0 | 4.36 / 4.66 | 61.15 / 332.92 |
| 37762 × 1 | 1 | B | 854.5 / 759.3 | 1194.1 / 983.1 | 5.69 / 5.15 | 64.86 / 60.78 |
| 37762 × 1 | 2 | A | 908.6 / 891.6 | 1215.5 / 1057.8 | 5.85 / 5.57 | 126.67 / 41.50 |
| 37762 × 1 | 3 | A | 990.2 / 906.3 | 1126.8 / 1365.4 | 6.04 / 5.86 | 129.88 / 270.64 |
| 37762 × 1 | 4 | B | 1007.5 / 1001.9 | 1383.3 / 1360.2 | 6.29 / 6.43 | 72.84 / 120.58 |
| 37762 × 2 | 1 | A | 1938.6 / 1726.4 | 2270.0 / 2123.0 | 8.80 / 7.78 | 112.61 / 94.77 |
| 37762 × 2 | 2 | B | 1858.3 / 2043.3 | 2290.5 / 3069.1 | 8.42 / 9.84 | 131.21 / 104.69 |
| 37762 × 2 | 3 | B | 1869.7 / 2122.5 | 2368.7 / 2520.4 | 8.66 / 10.06 | 119.69 / 145.24 |
| 37762 × 2 | 4 | A | 1962.2 / 1941.3 | 2995.7 / 2298.7 | 9.53 / 9.21 | 178.16 / 145.28 |
| 71472 × 1 | 1 | A | 1384.6 / 1390.6 | 1556.5 / 1633.4 | 6.29 / 6.19 | 98.44 / 199.82 |
| 71472 × 1 | 2 | B | 1275.0 / 1183.0 | 1638.6 / 1469.8 | 6.19 / 6.28 | 68.12 / 96.51 |
| 71472 × 1 | 3 | B | 1261.1 / 1287.9 | 1487.3 / 1467.2 | 5.88 / 5.94 | 159.11 / 109.80 |
| 71472 × 1 | 4 | A | 1270.8 / 1339.4 | 1616.5 / 1555.7 | 6.04 / 6.17 | 169.69 / 85.17 |
| 71472 × 2 | 1 | B | 2575.0 / 2796.5 | 3001.7 / 3329.5 | 9.28 / 10.10 | 266.62 / 104.54 |
| 71472 × 2 | 2 | A | 2685.3 / 2637.1 | 3226.7 / 3179.9 | 10.12 / 10.16 | 115.41 / 86.70 |
| 71472 × 2 | 3 | A | 2599.7 / 2663.2 | 3345.6 / 3211.6 | 10.35 / 9.65 | 137.02 / 186.19 |
| 71472 × 2 | 4 | B | 2720.9 / 2892.3 | 3290.8 / 3420.0 | 9.88 / 11.16 | 303.65 / 166.93 |

</details>

The median difference for two large jobs shrinks to **+2.3%**,
2,653.2 → 2,713.4 ms. Its sign changes with process order. B is
23.3 ms quicker when A starts and 239.0 ms slower when B starts. The
middle pair has a similar reversal. With 96 observations on either side,
the largest increase at p95 is **+4.4%** for two dense crowns, even
though their median decreases. The spread between runs cautions against
attributing any single change to the adapter. None of these jobs edits
a message.

The worst block-level wake p95 is 11.16 ms on B. Four of B's 576
individual rounds exceed 15 ms at p95, two each with the middle and
largest pairs. On A it is one round with the middle pair. A pause of
**332.92 ms** with two dense crowns on B and one of **303.65 ms** with
the two largest drawings on A establish that such stalls can occur
without an animation. This does not exclude additional stalls when
encoding a movie. The longest single large job on B takes 3,037.8 ms.
Keep those maxima visible alongside the medians.

#### The same static load after sharing the mirror

The static entry point delegates parts of the old reflection to the same
functions used to prepare a movie. Recheck the still by itself. Retain the
first four blocks above. Repeat all four in new processes after the split,
using the same starting orders, six cases, byte controls, job counts and
24 rounds per block. The following 96 observations in each row are all
new. Each A column is a new run of the merge.

| Case | A | B | Δ median | Δ p95 | A first | B first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 210.8 / 346.6 / 569.4 / 766.5 | 278.2 / 437.0 / 734.2 / 964.4 | +26.1% | +28.9% | +70.7 | +105.8 |
| dense × 2 | 408.4 / 579.6 / 1199.8 / 1628.3 | 403.2 / 584.3 / 1204.2 / 1429.0 | +0.8% | +0.4% | +22.8 | +13.9 |
| 37762 × 1 | 473.8 / 963.2 / 1754.7 / 2330.1 | 552.8 / 962.1 / 1681.0 / 2172.9 | -0.1% | -4.2% | -116.3 | +32.6 |
| 37762 × 2 | 1152.8 / 1916.9 / 3026.8 / 3984.4 | 1003.7 / 1754.8 / 3169.4 / 4147.0 | -8.5% | +4.7% | -307.7 | +158.5 |
| 71472 × 1 | 869.3 / 1178.2 / 2151.8 / 2998.3 | 708.2 / 1148.5 / 1739.6 / 1909.9 | -2.5% | -19.2% | +80.3 | -180.3 |
| 71472 × 2 | 1518.8 / 2494.2 / 3224.6 / 4901.5 | 1819.7 / 2605.3 / 4340.9 / 5530.6 | +4.5% | +34.6% | +136.9 | +3.3 |

**Two unfavourable changes need checking.** For the dense crown with
one worker the median now rises **26.1%** and p95 rises 28.9%. B has
a higher median in all four blocks. In the earlier experiment its
median fell 8.2%. With two simultaneous 71,472-node hosts the median
rises 4.5% and p95 rises **34.6%**. The second version also has a
higher p95 in every block of this case. Each version finishes a
block of 24 draws before the other starts. The 96 fresh cold pairs
with a switch after each draw use a different harness. They show
+1.5% at the dense median and include no simultaneous pair of PNGs.

Five of 576 B rounds and three of 576 A rounds exceed 15 ms loop p95.
The worst individual delays are 175.74 ms on B and 177.93 on A.
B's largest RSS increases are 39.3 MiB for one and 82.4 MiB for two
draws. In a separate block of 48 cache hits the largest body takes
87.42 → 113.44 ms at the median including the key. Occupancy, render
counts and output bytes agree, including after expiry and eviction.
The timing differences warrant closer pairing.

<details>
<summary>Wakeups, process order, stage and cache controls after extraction</summary>

| Case | Tree | Wakes | Counts | p95 by round | Rounds >15 | Max | Peak Δ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | A | 21034 | 24 / 8 / 3 / 0 / 0 | 1.05 / 2.26 / 3.92 / 4.87 | 0 | 55.82 | 26.1 |
| dense × 1 | B | 24251 | 29 / 8 / 3 / 0 / 0 | 1.28 / 2.78 / 4.45 / 6.37 | 0 | 95.86 | 25.9 |
| dense × 2 | A | 31941 | 84 / 16 / 0 / 0 / 0 | 1.11 / 3.23 / 6.97 / 9.56 | 0 | 44.61 | 50.9 |
| dense × 2 | B | 31512 | 62 / 11 / 3 / 1 / 0 | 1.24 / 3.06 / 5.41 / 11.43 | 0 | 102.10 | 51.4 |
| 37762 × 1 | A | 37367 | 190 / 40 / 15 / 3 / 0 | 2.76 / 5.89 / 8.38 / 11.16 | 0 | 151.92 | 33.9 |
| 37762 × 1 | B | 37675 | 186 / 31 / 11 / 0 / 0 | 2.71 / 5.85 / 9.69 / 14.01 | 0 | 79.12 | 32.5 |
| 37762 × 2 | A | 51450 | 927 / 142 / 40 / 2 / 0 | 5.37 / 8.49 / 13.79 / 17.92 | 2 | 111.18 | 65.6 |
| 37762 × 2 | B | 50280 | 780 / 134 / 39 / 6 / 0 | 4.21 / 7.99 / 14.22 / 17.50 | 2 | 175.74 | 82.4 |
| 71472 × 1 | A | 48629 | 229 / 52 / 18 / 0 / 0 | 4.30 / 5.73 / 8.51 / 10.21 | 0 | 92.97 | 42.3 |
| 71472 × 1 | B | 45517 | 162 / 24 / 5 / 0 / 0 | 3.41 / 5.52 / 7.22 / 7.83 | 0 | 93.66 | 39.3 |
| 71472 × 2 | A | 62432 | 1198 / 260 / 62 / 3 / 0 | 4.77 / 9.08 / 12.30 / 18.06 | 1 | 177.93 | 81.2 |
| 71472 × 2 | B | 64073 | 1419 / 256 / 48 / 7 / 0 | 6.21 / 9.66 / 14.46 / 20.62 | 3 | 157.89 | 74.4 |

| Case | Block | First | Wall p50 | Wall p95 | Wake p95 | Wake max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 1 | A | 362.5 / 418.7 | 634.2 / 530.6 | 2.68 / 2.81 | 45.11 / 14.08 |
| dense × 1 | 2 | B | 316.8 / 476.7 | 481.6 / 867.1 | 2.38 / 3.21 | 55.40 / 95.86 |
| dense × 1 | 3 | A | 343.9 / 455.6 | 534.6 / 734.2 | 2.42 / 3.11 | 40.93 / 85.83 |
| dense × 1 | 4 | B | 377.2 / 403.9 | 498.6 / 516.6 | 2.65 / 3.05 | 55.82 / 42.65 |
| dense × 2 | 1 | B | 489.5 / 531.6 | 571.1 / 647.0 | 2.48 / 2.83 | 39.30 / 102.10 |
| dense × 2 | 2 | A | 688.6 / 708.5 | 1088.3 / 1397.0 | 4.10 / 4.03 | 40.42 / 50.87 |
| dense × 2 | 3 | B | 801.9 / 638.6 | 1376.1 / 1204.2 | 5.30 / 3.93 | 39.58 / 67.03 |
| dense × 2 | 4 | A | 521.9 / 562.7 | 811.3 / 1039.1 | 2.83 / 3.51 | 44.61 / 47.90 |
| 37762 × 1 | 1 | B | 939.8 / 895.0 | 1856.2 / 1153.5 | 6.81 / 5.71 | 137.04 / 61.84 |
| 37762 × 1 | 2 | A | 1180.8 / 922.6 | 1700.8 / 1177.6 | 7.01 / 5.94 | 151.92 / 58.40 |
| 37762 × 1 | 3 | A | 1014.2 / 1050.0 | 1754.7 / 1680.0 | 6.41 / 6.77 | 91.31 / 79.12 |
| 37762 × 1 | 4 | B | 815.8 / 1251.9 | 1460.4 / 1773.8 | 5.77 / 7.42 | 94.97 / 76.47 |
| 37762 × 2 | 1 | A | 2163.5 / 1604.4 | 2859.3 / 2211.0 | 10.16 / 7.45 | 111.18 / 71.38 |
| 37762 × 2 | 2 | B | 1910.1 / 1888.7 | 2992.0 / 2878.6 | 9.11 / 9.54 | 82.49 / 125.84 |
| 37762 × 2 | 3 | B | 2001.7 / 2320.9 | 2877.1 / 3169.4 | 9.83 / 10.15 | 95.95 / 158.17 |
| 37762 × 2 | 4 | A | 1716.0 / 1570.3 | 3026.8 / 3627.4 | 8.55 / 8.05 | 102.67 / 175.74 |
| 71472 × 1 | 1 | A | 1027.4 / 911.7 | 1210.1 / 1456.5 | 5.50 / 5.36 | 55.35 / 93.66 |
| 71472 × 1 | 2 | B | 1132.3 / 1069.4 | 1369.9 / 1457.2 | 5.69 / 5.48 | 68.62 / 54.62 |
| 71472 × 1 | 3 | B | 1524.5 / 1160.9 | 2331.3 / 1739.6 | 6.93 / 5.97 | 92.97 / 47.52 |
| 71472 × 1 | 4 | A | 1344.2 / 1363.7 | 2871.1 / 1748.9 | 6.57 / 6.08 | 69.85 / 38.29 |
| 71472 × 2 | 1 | B | 2721.3 / 2688.7 | 3208.4 / 4656.6 | 9.96 / 11.71 | 107.00 / 157.89 |
| 71472 × 2 | 2 | A | 2548.6 / 2492.2 | 3257.1 / 3376.3 | 10.19 / 9.90 | 84.07 / 118.61 |
| 71472 × 2 | 3 | A | 2425.2 / 2768.1 | 2969.2 / 3560.8 | 8.62 / 10.25 | 126.61 / 124.73 |
| 71472 × 2 | 4 | B | 2264.1 / 2395.5 | 2862.5 / 3968.5 | 8.85 / 9.51 | 177.93 / 82.99 |

Repeat the separate timing by stage (24 draws) and the nine cache
controls (eight simultaneous requests and 48 hits). Check the work
counts, payloads, occupancy and eviction against the first series as
well as the fresh control. As before, each stage shows median ms A / B.

| Stage | first | dense | voice6 | scar | bloom | 11926 | 71472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anatomy, light | 0.17 / 0.11 | 1.48 / 1.24 | 23.21 / 17.91 | 2.89 / 3.43 | 9.99 / 6.55 | 71.87 / 74.92 | 602.09 / 652.05 |
| Geometry, order | 0.63 / 0.40 | 15.90 / 12.65 | 46.53 / 41.84 | 13.45 / 15.99 | 43.21 / 30.27 | 93.09 / 88.92 | 101.20 / 109.19 |
| Wood, silver | 4.14 / 2.65 | 62.90 / 47.89 | 114.58 / 104.13 | 47.24 / 57.42 | 102.46 / 76.12 | 153.49 / 142.24 | 170.84 / 164.81 |
| Leaf | 38.98 / 21.11 | 183.20 / 162.03 | 56.60 / 45.60 | 14.25 / 14.60 | 66.57 / 50.60 | 46.50 / 54.03 | 49.27 / 50.67 |
| Blossom, seed | — | — | 2.43 / 1.36 | — | 10.82 / 8.05 | 3.27 / 2.58 | 1.86 / 2.18 |
| Roots | 0.01 / 0.01 | 0.01 / 0.00 | 5.33 / 4.75 | 0.01 / 0.01 | 0.01 / 0.01 | 0.01 / 0.01 | 0.01 / 0.01 |
| Image buffers | 5.79 / 4.01 | 5.29 / 4.41 | 4.47 / 4.62 | 4.32 / 4.19 | 6.65 / 3.36 | 3.54 / 4.34 | 4.11 / 4.82 |
| Occlusion | 8.33 / 4.69 | 59.12 / 47.23 | 29.28 / 27.34 | 11.74 / 15.64 | 30.98 / 24.14 | 28.25 / 28.16 | 26.99 / 26.43 |
| Isolation, scatter | 21.13 / 17.73 | 36.01 / 29.91 | 38.92 / 30.15 | 17.27 / 22.72 | 33.36 / 24.00 | 23.97 / 22.44 | 24.56 / 23.26 |
| Room, halo | 25.78 / 18.63 | 28.94 / 22.53 | 28.67 / 21.82 | 23.47 / 27.82 | 25.89 / 18.47 | 20.88 / 18.23 | 21.52 / 22.80 |
| Water | 16.66 / 11.23 | 16.18 / 15.55 | 18.79 / 14.59 | 13.04 / 14.69 | 15.32 / 11.18 | 15.21 / 12.48 | 15.52 / 14.88 |
| Composite | 11.23 / 7.79 | 16.16 / 16.56 | 21.27 / 16.44 | 7.68 / 9.36 | 16.64 / 10.93 | 11.91 / 10.59 | 11.09 / 13.72 |
| PNG | 29.57 / 20.17 | 29.87 / 23.99 | 27.24 / 22.37 | 19.85 / 24.41 | 28.86 / 19.01 | 20.34 / 20.35 | 21.57 / 25.83 |
| Key | 0.33 / 0.18 | 0.45 / 0.48 | 4.29 / 3.64 | 0.85 / 1.19 | 2.46 / 1.35 | 11.55 / 12.87 | 99.75 / 125.88 |
| Remainder | 5.54 / 4.00 | 6.80 / 6.81 | 7.60 / 6.53 | 4.58 / 5.36 | 6.54 / 4.49 | 10.69 / 9.30 | 22.60 / 22.77 |
| Total | 171.21 / 116.91 | 470.97 / 404.68 | 462.87 / 379.16 | 183.75 / 222.32 | 401.52 / 311.25 | 535.58 / 521.80 | 1204.20 / 1309.20 |

| Case | First batch | Expired | Evicted | Bytes | Entries | MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seed75 | 292.2 / 183.6 | 184.8 / 141.9 | 337.3 / 152.3 | 276518 | 30 | 7.91 |
| first | 142.4 / 112.4 | 95.6 / 115.6 | 75.8 / 108.3 | 206951 | 32 | 6.32 |
| dense | 339.9 / 316.4 | 363.8 / 274.6 | 305.8 / 241.6 | 283387 | 29 | 7.84 |
| 236 | 207.0 / 262.9 | 176.3 / 190.6 | 263.7 / 181.8 | 246132 | 32 | 7.51 |
| 1449 | 281.7 / 424.3 | 293.0 / 261.7 | 346.9 / 275.6 | 228306 | 32 | 6.97 |
| 4112 | 385.6 / 468.1 | 299.0 / 282.3 | 273.7 / 326.4 | 218885 | 32 | 6.68 |
| 11926 | 568.7 / 571.0 | 315.1 / 315.0 | 381.5 / 323.2 | 226901 | 32 | 6.92 |
| 37762 | 671.7 / 791.7 | 760.2 / 1294.3 | 688.7 / 1502.1 | 228096 | 32 | 6.96 |
| 71472 | 1190.2 / 1565.9 | 942.3 / 1257.8 | 1032.6 / 1319.8 | 216278 | 32 | 6.60 |

| Case | Hit A | Hit V | Δ median |
| --- | ---: | ---: | ---: |
| seed75 | 0.067 / 0.087 / 0.490 / 1.655 | 0.043 / 0.054 / 0.283 / 0.384 | -37.7% |
| first | 0.105 / 0.228 / 1.002 / 2.180 | 0.090 / 0.275 / 8.102 / 21.109 | +20.5% |
| dense | 0.220 / 0.344 / 0.948 / 2.153 | 0.175 / 0.243 / 0.521 / 0.933 | -29.1% |
| 236 | 0.231 / 0.271 / 0.776 / 0.801 | 0.219 / 0.245 / 0.539 / 0.838 | -9.7% |
| 1449 | 1.020 / 1.473 / 2.704 / 2.983 | 0.975 / 1.689 / 3.502 / 4.170 | +14.6% |
| 4112 | 3.026 / 3.911 / 5.680 / 7.348 | 2.778 / 3.747 / 5.467 / 7.092 | -4.2% |
| 11926 | 8.242 / 10.226 / 19.707 / 21.754 | 8.515 / 11.807 / 19.047 / 31.439 | +15.5% |
| 37762 | 33.464 / 50.552 / 96.913 / 136.522 | 35.387 / 42.296 / 61.069 / 70.007 | -16.3% |
| 71472 | 68.761 / 87.418 / 129.534 / 144.907 | 69.397 / 113.442 / 188.199 / 354.949 | +29.8% |

</details>

#### Alternating after each round

A long block can put its entire second half into a different period of
machine load. Keep the two interpreters resident. Let A paint, then B,
then B first and A second. Reverse the opening pair in alternate blocks.
Start fresh interpreters for each of the eight blocks per case. Change
the order of cases as well. A and B never draw at the same time. Within
each arm the simultaneous workers still start at the same barrier.
There are **192 pairs per row** with 24 per block. Each round uses an
empty byte cache. As in the original experiment the material tables
can be warm after their first use.

| Case | A | B | Δ median | Δ p95 | Paired % | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 227.6 / 358.8 / 674.2 / 1081.3 | 226.7 / 356.8 / 677.4 / 964.1 | -0.6% | +0.5% | +1.0% | 98 |
| dense × 2 | 391.0 / 539.4 / 1034.6 / 1304.9 | 399.1 / 536.1 / 1065.3 / 1559.8 | -0.6% | +3.0% | +0.7% | 103 |
| 37762 × 1 | 489.4 / 748.8 / 1228.0 / 1483.7 | 454.5 / 733.7 / 1356.7 / 2094.8 | -2.0% | +10.5% | -1.2% | 90 |
| 37762 × 2 | 1056.0 / 1675.8 / 2443.1 / 2982.2 | 986.6 / 1653.7 / 2754.0 / 3734.2 | -1.3% | +12.7% | 0.0% | 96 |
| 71472 × 1 | 726.7 / 1158.7 / 1874.0 / 2632.7 | 686.5 / 1159.6 / 1795.9 / 2412.9 | +0.1% | -4.2% | -1.8% | 87 |
| 71472 × 2 | 1436.8 / 2291.6 / 3547.7 / 5443.2 | 1392.1 / 2340.1 / 3523.4 / 5650.6 | +2.1% | -0.7% | -1.9% | 89 |

The earlier increases of 26.1% for the dense median and 34.6% for the
largest two-job p95 do not persist here. They are **−0.6% and −0.7%**
respectively. B is slower in 563 of 1,152 pairs. The 71,472-node
cache hit now takes 98.718 → 96.985 ms at the median. Of that,
98.698 → 96.966 ms goes to obtaining the key.

Two reservations remain. The median for the largest pair of PNGs is up
2.1%, although the median paired change is −1.9% and process CPU falls
1.0% at the median. The p95s at **37,762 nodes** are up 10.5% and
12.7% for one and two jobs. For two, the increase survives dropping
any one block, at +5.5% to +13.4%. Six of eight individual block p95s
rise, as does aggregate CPU p95 (+9.6%). The previous comparisons
of that wall p95 gave −10.1% and +4.7%. Higher tails merit a check
on the drawing code itself.

Across 986,918 recorded wakes the largest pooled case p95 is 8.84 ms.
One A round and five B rounds individually exceed 15 ms p95. The B
maximum shown as 15.00 at 37,762 × 2 is 15.0038 ms before rounding.
Three of the other four breaches on B occur in the same process,
at 71,472 × 2. A single wake reaches 223.75 ms on A and 233.58 on B.

<details>
<summary>CPU, individual wake times, warm cache hits and order effects</summary>

Use the original wall timer around the group of misses. Measure process
CPU from just before starting the probe to the stop signal. Leave the
new synchronization outside both intervals. Save every wake in order.
Check the input, both output digests where applicable, the clock order
across both processes and every summary against the original observations.
The time columns for both wall and CPU give minimum / median / p95 /
maximum in ms. Δ compares separate distributions. Paired % is the median
of the individual percentage changes, followed by the number slower on B.

| Case | A | B | Δ median | Δ p95 | Paired % | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 237.0 / 375.7 / 700.2 / 1107.9 | 235.7 / 373.2 / 702.0 / 982.6 | -0.7% | +0.3% | +0.5% | 98 |
| dense × 2 | 562.6 / 763.5 / 1354.5 / 1739.9 | 581.8 / 762.9 / 1405.1 / 2036.9 | -0.1% | +3.7% | +0.9% | 101 |
| 37762 × 1 | 492.1 / 760.1 / 1241.3 / 1484.6 | 457.2 / 739.9 / 1362.7 / 2076.0 | -2.7% | +9.8% | -1.5% | 90 |
| 37762 × 2 | 1189.8 / 1883.1 / 2716.9 / 3264.4 | 1104.4 / 1843.6 / 2979.0 / 4054.5 | -2.1% | +9.6% | -0.6% | 94 |
| 71472 × 1 | 729.7 / 1156.8 / 1863.7 / 2572.2 | 678.4 / 1150.7 / 1775.7 / 2400.1 | -0.5% | -4.7% | -1.2% | 91 |
| 71472 × 2 | 1558.8 / 2540.2 / 3895.2 / 5879.2 | 1515.6 / 2515.5 / 3757.6 / 5985.9 | -1.0% | -3.5% | -3.0% | 87 |

The pooled delays give p50 / p95 / p99 / maximum for all recorded wakes.
Counts give exceedances of 15 / 30 / 50 / 100 / 200 ms. Each individual
round also has a p95. The final columns give minimum / median / p95 /
maximum of those 192 numbers and how many exceed 15 ms.

| Case | Tree | Wakes | Pooled ms | Counts | Round p95 | Rounds >15 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | A | 45109 | 0.24 / 2.63 / 5.95 / 97.15 | 65 / 22 / 8 / 0 / 0 | 1.05 / 2.30 / 3.96 / 5.56 | 0 |
| dense × 1 | B | 44847 | 0.25 / 2.77 / 6.16 / 101.43 | 61 / 26 / 9 / 1 / 0 | 0.95 / 2.26 / 4.44 / 6.18 | 0 |
| dense × 2 | A | 61125 | 0.38 / 3.20 / 7.25 / 117.87 | 106 / 25 / 3 / 1 / 0 | 1.36 / 2.73 / 5.21 / 6.79 | 0 |
| dense × 2 | B | 61817 | 0.38 / 3.34 / 7.20 / 135.51 | 109 / 25 / 7 / 2 / 0 | 1.21 / 2.79 / 5.27 / 7.11 | 0 |
| 37762 × 1 | A | 67422 | 0.57 / 5.27 / 9.18 / 107.78 | 140 / 39 / 12 / 1 / 0 | 2.24 / 4.71 / 6.65 / 8.93 | 0 |
| 37762 × 1 | B | 67704 | 0.56 / 5.38 / 9.30 / 73.18 | 132 / 35 / 8 / 0 / 0 | 2.45 / 4.80 / 6.99 / 9.69 | 0 |
| 37762 × 2 | A | 99630 | 1.30 / 7.60 / 15.22 / 135.93 | 1039 / 185 / 67 / 11 / 0 | 3.85 / 7.28 / 10.51 / 12.01 | 0 |
| 37762 × 2 | B | 99113 | 1.35 / 7.89 / 15.57 / 167.80 | 1097 / 176 / 61 / 6 / 0 | 3.96 / 7.16 / 11.18 / 15.00 | 1 |
| 71472 × 1 | A | 96181 | 0.66 / 5.76 / 10.89 / 108.10 | 388 / 89 / 26 / 1 / 0 | 2.81 / 5.47 / 7.57 / 9.30 | 0 |
| 71472 × 1 | B | 94276 | 0.68 / 5.75 / 10.84 / 133.08 | 363 / 77 / 28 / 2 / 0 | 3.23 / 5.56 / 7.13 / 9.97 | 0 |
| 71472 × 2 | A | 125781 | 1.56 / 8.83 / 19.00 / 223.75 | 2078 / 452 / 140 / 20 / 1 | 5.30 / 8.08 / 13.35 / 17.08 | 1 |
| 71472 × 2 | B | 123913 | 1.57 / 8.84 / 18.97 / 233.58 | 2075 / 495 / 153 / 19 / 1 | 4.48 / 8.27 / 12.70 / 20.72 | 4 |

Use the same protocol on **384 paired hits per case**, 48 per block,
after eight simultaneous readers have shared one actual draw per arm.
Include the worker trip for the key. Split that part from the lookup and
check both in ms. Discard the first batch from these timings. Still check
the original expiry and eviction behaviour after the alternating calls.

| Case | A | B | Δ median | Δ p95 | Paired % | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seed75 | 0.063 / 0.186 / 0.975 / 4.830 | 0.065 / 0.187 / 0.760 / 3.546 | +0.6% | -22.1% | -0.7% | 189 |
| first | 0.089 / 0.280 / 1.348 / 3.495 | 0.091 / 0.287 / 1.472 / 4.389 | +2.6% | +9.2% | -1.1% | 188 |
| dense | 0.213 / 0.498 / 2.371 / 9.807 | 0.204 / 0.521 / 1.798 / 6.457 | +4.6% | -24.2% | +1.6% | 197 |
| 236 | 0.210 / 0.437 / 1.805 / 6.632 | 0.214 / 0.419 / 1.521 / 4.238 | -4.1% | -15.7% | -3.8% | 187 |
| 1449 | 0.919 / 1.744 / 6.753 / 78.932 | 0.926 / 1.776 / 6.114 / 26.231 | +1.8% | -9.5% | +1.0% | 197 |
| 4112 | 3.130 / 4.821 / 10.779 / 36.783 | 2.930 / 4.808 / 9.627 / 128.289 | -0.3% | -10.7% | -1.8% | 177 |
| 11926 | 9.021 / 13.254 / 23.240 / 81.783 | 7.984 / 13.645 / 23.666 / 93.877 | +2.9% | +1.8% | -0.4% | 189 |
| 37762 | 32.153 / 47.592 / 95.427 / 205.620 | 32.115 / 47.216 / 95.690 / 346.407 | -0.8% | +0.3% | +0.2% | 193 |
| 71472 | 62.505 / 98.718 / 164.212 / 380.358 | 64.734 / 96.985 / 158.117 / 271.553 | -1.8% | -3.7% | -2.1% | 168 |

| Hit | Key A | Key B | Lookup A | Lookup B |
| --- | ---: | ---: | ---: | ---: |
| seed75 | 0.060 / 0.178 / 0.966 / 4.811 | 0.062 / 0.180 / 0.740 / 2.354 | 0.0014 / 0.0028 / 0.0072 / 0.0738 | 0.0014 / 0.0028 / 0.0086 / 1.1822 |
| first | 0.086 / 0.266 / 1.303 / 3.482 | 0.088 / 0.279 / 1.425 / 4.375 | 0.0014 / 0.0031 / 0.0079 / 0.6703 | 0.0013 / 0.0031 / 0.0077 / 0.5116 |
| dense | 0.209 / 0.485 / 2.208 / 9.784 | 0.201 / 0.512 / 1.785 / 6.430 | 0.0017 / 0.0036 / 0.0098 / 0.9678 | 0.0017 / 0.0039 / 0.0088 / 0.2926 |
| 236 | 0.206 / 0.427 / 1.787 / 6.612 | 0.211 / 0.412 / 1.512 / 4.224 | 0.0016 / 0.0033 / 0.0088 / 0.2719 | 0.0016 / 0.0030 / 0.0076 / 0.1832 |
| 1449 | 0.912 / 1.727 / 6.727 / 78.910 | 0.921 / 1.764 / 6.093 / 26.057 | 0.0025 / 0.0066 / 0.0244 / 0.5297 | 0.0028 / 0.0061 / 0.0126 / 1.4326 |
| 4112 | 3.116 / 4.806 / 10.757 / 36.762 | 2.918 / 4.774 / 9.603 / 124.992 | 0.0052 / 0.0096 / 0.0216 / 0.3370 | 0.0043 / 0.0087 / 0.0138 / 3.2703 |
| 11926 | 9.003 / 13.194 / 23.220 / 81.354 | 7.971 / 13.626 / 23.645 / 93.842 | 0.0064 / 0.0097 / 0.0248 / 0.4840 | 0.0059 / 0.0091 / 0.0272 / 0.2059 |
| 37762 | 32.131 / 47.568 / 95.401 / 205.600 | 32.096 / 47.197 / 95.672 / 346.383 | 0.0079 / 0.0101 / 0.0146 / 0.3806 | 0.0075 / 0.0098 / 0.0543 / 0.4007 |
| 71472 | 62.478 / 98.698 / 164.193 / 380.338 | 64.713 / 96.966 / 158.099 / 271.532 | 0.0079 / 0.0099 / 0.0319 / 1.6790 | 0.0072 / 0.0094 / 0.0534 / 0.2990 |

Higher blocks counts the blocks with a higher median / higher p95 on B,
out of eight. Each of the next two ranges comes from dropping one entire
block at a time and comparing the remaining distributions in percent.
The two order columns give the median paired difference in ms, B minus A.
The final interval is the resampled change between medians using adjacent
pairs of rounds, one in each order. This short unit does not capture drift
across a whole process. Read it alongside the longer block checks.

| Case | Higher blocks | Δ median % | Δ p95 % | A first ms | B first ms | Interval % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dense × 1 | 3 / 5 | -2.9 … +0.8 | -3.7 … +17.1 | -6.38 | +8.03 | -5.8 … +5.6 |
| dense × 2 | 6 / 3 | -1.8 … +1.0 | -1.3 … +6.8 | +15.74 | -0.23 | -5.3 … +4.9 |
| 37762 × 1 | 3 / 2 | -2.7 … -0.9 | -7.9 … +12.9 | -11.46 | -10.73 | -5.9 … +2.0 |
| 37762 × 2 | 5 / 6 | -2.4 … +0.4 | +5.5 … +13.4 | +0.88 | -7.21 | -5.3 … +3.3 |
| 71472 × 1 | 5 / 4 | -3.1 … +2.0 | -6.0 … -3.8 | -28.31 | -5.19 | -5.0 … +5.3 |
| 71472 × 2 | 6 / 4 | +0.4 … +3.6 | -4.9 … +0.4 | -31.66 | -59.48 | -2.7 … +5.9 |
| hit seed75 | 5 / 4 | -4.7 … +5.8 | -28.8 … +4.4 | +0.042 | -0.041 | -12.5 … +13.8 |
| hit first | 4 / 6 | +0.6 … +6.4 | -8.6 … +12.2 | +0.059 | -0.053 | -7.7 … +17.3 |
| hit dense | 4 / 3 | +1.2 … +9.5 | -26.0 … -6.6 | +0.063 | -0.059 | -7.6 … +17.7 |
| hit 236 | 4 / 3 | -7.6 … -1.0 | -20.4 … -2.7 | +0.049 | -0.060 | -11.0 … +4.6 |
| hit 1449 | 2 / 3 | -1.5 … +2.0 | -14.8 … -3.0 | +0.128 | -0.157 | -5.0 … +6.6 |
| hit 4112 | 3 / 3 | -2.7 … -0.1 | -11.8 … -1.4 | +0.087 | -0.184 | -5.6 … +2.9 |
| hit 11926 | 6 / 5 | 0.0 … +3.3 | +0.9 … +7.7 | +0.279 | -0.422 | -2.2 … +6.4 |
| hit 37762 | 3 / 5 | -2.4 … +1.1 | +0.5 … +9.5 | +0.239 | -0.205 | -3.9 … +3.3 |
| hit 71472 | 2 / 4 | -4.3 … -0.8 | -9.9 … +3.9 | -0.922 | -4.078 | -5.0 … +0.5 |

</details>

#### Does the cost move with the rendering code?

At 37,762 nodes the two-job p95 rose twice after the reflection change.
At 71,472 nodes the median for two jobs rose in all three series.
Isolate the renderer at those loads. Include one job at 37,762 as well.
There is no movie here.

The first letter names the tree providing the cache and the rest of the
application. The second names the tree providing all eight modified
drawing files, including scene capture and water. **AA** and **BB** are
the unmodified pair. **AB** substitutes the Vesper renderer in Aureole.
**BA** makes the opposite substitution. These last two are temporary
diagnostic combinations for ordinary PNGs. For each of the three loads,
use 18 fresh groups of four interpreters. Run all 24 orders once per
group. Each interpreter paints once per order under the same barrier
as in the preceding experiment. This yields 432 matched observations
per cell. Check the actual loaded paths, nine file digests including
`flow.py`, original inputs and each PNG.

| Case | Cell | n | Elapsed | CPU |
| --- | --- | ---: | ---: | ---: |
| 37762 × 1 | AA | 432 | 460.2 / 810.3 / 1450.8 / 2081.3 | 461.2 / 810.6 / 1454.1 / 2071.6 |
| 37762 × 1 | AB | 432 | 465.4 / 807.0 / 1460.3 / 2077.8 | 467.5 / 813.4 / 1454.0 / 2057.1 |
| 37762 × 1 | BA | 432 | 497.0 / 842.4 / 1375.9 / 1966.7 | 503.4 / 845.9 / 1382.5 / 1931.2 |
| 37762 × 1 | BB | 432 | 478.3 / 815.7 / 1449.0 / 1900.0 | 483.2 / 822.6 / 1466.3 / 1903.6 |
| 37762 × 2 | AA | 432 | 981.4 / 1574.7 / 2628.0 / 3425.5 | 1123.4 / 1766.6 / 2880.7 / 3711.6 |
| 37762 × 2 | AB | 432 | 908.8 / 1601.4 / 2688.6 / 3461.2 | 1029.3 / 1796.2 / 2942.1 / 3850.5 |
| 37762 × 2 | BA | 432 | 946.6 / 1592.9 / 2644.6 / 3903.1 | 1085.8 / 1789.7 / 2904.0 / 4391.2 |
| 37762 × 2 | BB | 432 | 937.8 / 1566.1 / 2517.7 / 3580.2 | 1058.8 / 1762.0 / 2799.3 / 4037.1 |
| 71472 × 2 | AA | 432 | 1377.1 / 2197.6 / 3560.2 / 6036.5 | 1510.6 / 2403.3 / 3824.9 / 6267.9 |
| 71472 × 2 | AB | 432 | 1417.2 / 2206.7 / 3778.1 / 6078.0 | 1561.9 / 2408.0 / 4030.3 / 6404.9 |
| 71472 × 2 | BA | 432 | 1380.6 / 2212.8 / 3640.1 / 5305.5 | 1514.1 / 2422.3 / 3871.2 / 5678.5 |
| 71472 × 2 | BB | 432 | 1256.8 / 2217.5 / 3669.6 / 5182.4 | 1369.0 / 2414.0 / 3862.1 / 5568.5 |

**The large p95 jump at 37,762 does not follow the renderer.**
With two jobs, AA → BB gives **−4.2%** for elapsed p95. Exchanging
only the renderer gives +2.3% on A and −4.8% on B. In A the newer
renderer has the higher median in 13 of 18 groups. Its overall
median rises 1.7% there, but falls 1.7% in B.

The single-job comparison on B does give a higher p95 with the new
renderer (+5.3%, interval +1.1% to +10.1%). Its median falls 3.2%.
Changing the rest of the application alone with the old renderer
also moves a single-job median up 4.0% (+0.6% to +8.0%). Neither
movement carries through to the same extent between the two native
versions (+0.7% median, −0.1% p95).

At 71,472 nodes with two jobs the native medians now differ by
**+0.9%**, p95 by +3.1%. This is the fourth positive median change.
Allow for a small cost here. The interval spans −3.1% to +3.7%.
Changing just the renderer shifts the median by less than 0.5%
in each environment. These runs cannot establish equal performance.
They give no consistent explanation for a large increase that would
justify reverting the shared exposure.

Of 2,639,271 individual wakes, the longest lasts 314.27 ms beyond
the planned wait on AA. With the largest pair, all four pooled p95s
are between 8.44 and 8.72 ms. Six individual rounds on AA and three
on BB exceed 15 ms p95 across the three loads.

<details>
<summary>Same cache, changed renderer and the converse</summary>

Compare AA → AB and BA → BB to change the renderer alone. AA → BA and
AB → BB keep the renderer. These comparisons cannot separate every other
source of timing variation. Use 2,500 resamples of the 18 complete
quartets with replacement. Keep all 24 rounds in each. The two intervals
give the middle 95% of the changes in the median and p95 of elapsed
time respectively. These are exploratory intervals for individual
contrasts. They are sensitive to the small number of independent
quartets and make no correction for multiple comparisons.

Paired % is the median individual change. Slower counts increases out
of 432. Higher blocks counts groups with a higher median / higher p95
out of 18. The final two changes describe total process CPU.

| Case | Change | Δ median | Interval % | Δ p95 | Interval % | Paired % | Slower | Higher blocks | Δ CPU median | Δ CPU p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 37762 × 1 | AA → BB | +0.7% | -2.9 … +5.5 | -0.1% | -9.5 … +6.7 | +0.5% | 222 | 11 / 7 | +1.5% | +0.8% |
| 37762 × 1 | AA → AB | -0.4% | -3.3 … +4.1 | +0.7% | -10.9 … +7.2 | +0.5% | 220 | 11 / 5 | +0.3% | 0.0% |
| 37762 × 1 | BA → BB | -3.2% | -5.8 … +1.5 | +5.3% | +1.1 … +10.1 | +0.7% | 219 | 7 / 12 | -2.8% | +6.1% |
| 37762 × 1 | AA → BA | +4.0% | +0.6 … +8.0 | -5.2% | -13.8 … +2.0 | +1.3% | 225 | 10 / 6 | +4.3% | -4.9% |
| 37762 × 1 | AB → BB | +1.1% | -3.2 … +5.1 | -0.8% | -4.7 … +11.0 | +1.3% | 230 | 8 / 8 | +1.1% | +0.9% |
| 37762 × 2 | AA → BB | -0.6% | -3.8 … +2.9 | -4.2% | -8.6 … +5.8 | -0.3% | 212 | 9 / 10 | -0.3% | -2.8% |
| 37762 × 2 | AA → AB | +1.7% | -2.8 … +4.8 | +2.3% | -9.0 … +15.7 | +1.0% | 222 | 13 / 9 | +1.7% | +2.1% |
| 37762 × 2 | BA → BB | -1.7% | -4.3 … +2.5 | -4.8% | -8.8 … +3.5 | -1.3% | 205 | 10 / 7 | -1.5% | -3.6% |
| 37762 × 2 | AA → BA | +1.2% | -3.2 … +3.5 | +0.6% | -6.9 … +10.9 | +0.4% | 222 | 10 / 9 | +1.3% | +0.8% |
| 37762 × 2 | AB → BB | -2.2% | -5.0 … +1.5 | -6.4% | -14.2 … +6.9 | +0.1% | 217 | 8 / 11 | -1.9% | -4.9% |
| 71472 × 2 | AA → BB | +0.9% | -3.1 … +3.7 | +3.1% | -4.4 … +8.9 | +2.2% | 234 | 11 / 11 | +0.4% | +1.0% |
| 71472 × 2 | AA → AB | +0.4% | -3.0 … +3.3 | +6.1% | -1.0 … +12.0 | +2.4% | 237 | 11 / 13 | +0.2% | +5.4% |
| 71472 × 2 | BA → BB | +0.2% | -2.8 … +2.6 | +0.8% | -4.0 … +6.2 | +1.4% | 230 | 8 / 10 | -0.3% | -0.2% |
| 71472 × 2 | AA → BA | +0.7% | -3.6 … +4.5 | +2.2% | -6.1 … +8.0 | -0.1% | 216 | 12 / 11 | +0.8% | +1.2% |
| 71472 × 2 | AB → BB | +0.5% | -2.8 … +2.9 | -2.9% | -7.4 … +2.6 | +0.3% | 219 | 9 / 6 | +0.2% | -4.2% |

Each row below gives pooled p50 / p95 / p99 / maximum, counts over
15 / 30 / 50 / 100 / 200 ms, the spread of the 432 individual round
p95s and how many exceeded 15 ms.

| Case | Cell | Wakes | Pooled ms | Counts | Round p95 | Rounds >15 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 37762 × 1 | AA | 159282 | 0.63 / 5.58 / 9.85 / 168.30 | 412 / 109 / 41 / 6 / 0 | 2.11 / 5.22 / 7.59 / 10.74 | 0 |
| 37762 × 1 | AB | 158865 | 0.62 / 5.62 / 10.02 / 123.24 | 401 / 113 / 44 / 7 / 0 | 2.39 / 5.33 / 7.54 / 9.68 | 0 |
| 37762 × 1 | BA | 159784 | 0.62 / 5.59 / 9.89 / 189.36 | 410 / 123 / 48 / 6 / 0 | 2.48 / 5.33 / 7.04 / 10.15 | 0 |
| 37762 × 1 | BB | 160085 | 0.63 / 5.67 / 9.97 / 113.90 | 408 / 109 / 47 / 3 / 0 | 2.27 / 5.30 / 7.31 / 9.72 | 0 |
| 37762 × 2 | AA | 221025 | 1.26 / 7.45 / 15.47 / 193.21 | 2383 / 418 / 135 / 23 / 0 | 4.03 / 6.83 / 11.61 / 15.41 | 1 |
| 37762 × 2 | AB | 222416 | 1.28 / 7.60 / 15.39 / 224.04 | 2403 / 417 / 136 / 23 / 1 | 3.71 / 6.97 / 11.35 / 15.90 | 2 |
| 37762 × 2 | BA | 221245 | 1.28 / 7.56 / 15.30 / 231.92 | 2322 / 402 / 147 / 29 / 1 | 3.49 / 6.89 / 11.20 / 14.86 | 0 |
| 37762 × 2 | BB | 220764 | 1.27 / 7.51 / 15.29 / 202.07 | 2310 / 409 / 119 / 10 / 1 | 3.47 / 6.87 / 11.39 / 13.84 | 0 |
| 71472 × 2 | AA | 279282 | 1.51 / 8.47 / 17.99 / 314.27 | 4147 / 900 / 279 / 37 / 5 | 4.93 / 7.70 / 12.41 / 21.83 | 5 |
| 71472 × 2 | AB | 278995 | 1.56 / 8.72 / 17.96 / 271.06 | 4298 / 888 / 271 / 46 / 1 | 5.06 / 7.77 / 13.17 / 19.65 | 5 |
| 71472 × 2 | BA | 279744 | 1.51 / 8.44 / 17.73 / 227.41 | 4095 / 942 / 270 / 40 / 2 | 4.51 / 7.71 / 12.70 / 18.10 | 5 |
| 71472 × 2 | BB | 277784 | 1.55 / 8.57 / 17.82 / 217.49 | 4145 / 889 / 269 / 30 / 3 | 4.61 / 7.69 / 12.86 / 16.39 | 3 |

</details>

### Motion with and without a large still

Same barrier, but the second worker, when present, paints the 71,472
host and 8,260 guest. The worker times overlap. Total includes the wait
for both. Each sample exercises normal cache admission with an idle
slot requirement. The direct raster driver retains both
`boundary` and `long*`. The public path now sends a still for both.

| Work | n | Movie | PNG | Total | MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 359.8 / 496.4 / 1117.1 / 1140.0 | — | 360.2 / 498.7 / 1118.0 / 1142.2 | 27.6 / 58.1 / 30.6 / 30.4 |
| stem + PNG | 24 | 1098.8 / 1417.2 / 1929.5 / 2156.8 | 1398.1 / 1911.0 / 2528.2 / 2958.3 | 1400.5 / 1913.3 / 2528.8 / 2961.7 | 51.4 / 119.3 / 67.9 / 67.1 |
| cups | 24 | 416.9 / 672.1 / 965.6 / 992.9 | — | 417.4 / 675.3 / 968.1 / 995.3 | 28.0 / 62.7 / 34.7 / 33.4 |
| cups + PNG | 24 | 1386.5 / 1899.5 / 2420.4 / 2441.4 | 1265.3 / 1813.7 / 2283.7 / 2420.8 | 1387.2 / 1905.4 / 2422.3 / 2449.0 | 51.8 / 126.3 / 74.4 / 73.8 |
| late | 24 | 873.3 / 1075.1 / 1287.2 / 1460.1 | — | 875.4 / 1076.1 / 1292.8 / 1460.9 | 32.0 / 69.0 / 37.1 / 36.9 |
| late + PNG | 24 | 1488.3 / 2284.9 / 2951.4 / 3123.3 | 1266.3 / 1943.0 / 2650.5 / 3031.7 | 1490.9 / 2286.7 / 2952.5 / 3125.5 | 55.2 / 133.6 / 78.4 / 77.8 |
| long* | 24 | 1473.5 / 1962.7 / 2559.1 / 3126.5 | — | 1473.8 / 1963.2 / 2560.9 / 3127.6 | 52.9 / 106.4 / 53.6 / 52.8 |
| long* + PNG | 24 | 2168.5 / 3316.0 / 4376.2 / 4627.2 | 1739.2 / 2804.7 / 3798.3 / 4244.5 | 2169.3 / 3318.4 / 4378.4 / 4631.1 | 76.8 / 169.3 / 92.5 / 92.4 |
| boundary | 36 | 814.3 / 1172.0 / 1530.0 / 1823.6 | — | 815.1 / 1174.3 / 1530.4 / 1824.0 | 35.3 / 78.3 / 43.0 / 43.0 |
| boundary + PNG | 36 | 1590.0 / 2607.2 / 4442.9 / 4678.4 | 1274.0 / 2336.9 / 4081.0 / 4193.0 | 1591.3 / 2609.5 / 4444.1 / 4679.3 | 58.6 / 141.4 / 82.8 / 82.1 |

| Work | n | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Rounds >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 6310 | 0.34 / 4.51 / 9.28 / 151.45 | 19 / 8 / 3 / 1 / 0 | 8.47 | 0 |
| stem + PNG | 24 | 12062 | 1.43 / 9.59 / 18.78 / 111.42 | 194 / 36 / 11 / 1 / 0 | 12.88 | 0 |
| cups | 24 | 7665 | 0.44 / 4.55 / 9.64 / 76.70 | 28 / 12 / 3 / 0 / 0 | 5.80 | 0 |
| cups + PNG | 24 | 12969 | 1.36 / 8.26 / 16.58 / 93.46 | 166 / 26 / 9 / 0 / 0 | 11.10 | 0 |
| late | 24 | 11379 | 0.47 / 5.66 / 9.77 / 114.41 | 28 / 6 / 3 / 1 / 0 | 6.58 | 0 |
| late + PNG | 24 | 16533 | 1.12 / 8.10 / 16.14 / 76.73 | 210 / 35 / 6 / 0 / 0 | 12.83 | 0 |
| long* | 24 | 17882 | 0.69 / 6.60 / 12.92 / 158.63 | 138 / 36 / 15 / 2 / 0 | 9.68 | 0 |
| long* + PNG | 24 | 21143 | 1.38 / 9.63 / 20.32 / 105.01 | 423 / 78 / 23 / 2 / 0 | 15.05 | 1 |
| boundary | 36 | 18543 | 0.51 / 5.45 / 9.51 / 269.24 | 46 / 11 / 6 / 2 / 1 | 6.64 | 0 |
| boundary + PNG | 36 | 28389 | 1.27 / 9.05 / 18.61 / 152.61 | 462 / 89 / 23 / 4 / 0 | 14.38 | 0 |

Overlapping the largest PNG is expensive. In the 25,000-node envelope
**12 of 108 movies exceed 3 s**. The counts are 0/24 for `stem`, 0/24
for `cups`, 1/24 for `late` and **11/36** for `boundary`. This last
case reaches 2,607.2 ms at the median but 4,442.9 ms at p95. The tighter
case goals are missed in 24, 23, 19 and 35 calls respectively. With no
PNG at the barrier, two `stem` draws still miss the tighter 1 s goal.
All 108 solo calls here stay under 3 s. The additional RSS peaks at
43.0 MiB alone and 82.8 MiB together, reaching 141.4 MiB in total.
For the excluded `long` the corresponding 3 s overruns are one alone
and 16 with the PNG.

Across the four sizes tested up to 25,000 nodes, the highest group p95
for loop delay is 9.59 ms. No individual round has a p95 above 15 ms.
One delay in `boundary` alone reaches 269.24 ms. There are four waits
over 100 ms in 43,897 solo observations, five in 69,953 overlapping.
One round beside the excluded `long` has a p95 of 15.05 ms. Earlier series
also have individual violations. Keep the distinction between local
movie time, the loop distribution and the risk of a single missed wake.

**Repeat after the thread-start check.** All **72** solo clips inside
the current limit meet their individual targets here. With the large
PNG, 17 of 24 shoots exceed 1 s, 14 of 24 small blooms exceed 1.5 s
and 9 of 24 larger blooms exceed 2 s. The largest of those exceeds
the 3 s review line by **39.9 ms**. The highest extra RSS is 37.1 MiB
alone and 80.7 MiB with the PNG. The highest group p95 for loop delay
is 7.30 ms and the highest individual round p95 is 11.79 ms among
the admitted cases. This test has no extra readers.

The two excluded controls cross 3 s with the PNG in 7 of 36 and
13 of 24 calls. The 24,601-node body also crosses once on its own.
This repetition supports the size limit. Its results cannot guarantee
that a particular eligible draw will complete in time.

<details>
<summary>Repeating the joining and single-job cases after the final thread-start check</summary>

This repeats the ten combinations on `78d45bc` in a separate series.
Use the same cache and the same two-worker limit. Inside each timed
worker, start after the barrier. A time outside the graphics call,
such as a delay in the executor, contributes to total wall time. Check
the inputs and actual movie and still file hashes against the first
series. The two oversized cases are still offline controls. This
comparison changes no biological threshold.

| Work | n | Movie | PNG | Total | MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 303.1 / 499.9 / 969.5 / 978.8 | — | 305.7 / 500.6 / 970.7 / 979.4 | 27.6 / 58.2 / 30.7 / 30.5 |
| stem + PNG | 24 | 800.8 / 1107.4 / 1396.4 / 1442.4 | 980.0 / 1352.2 / 1734.4 / 1740.2 | 981.1 / 1353.9 / 1735.4 / 1741.4 | 51.3 / 119.2 / 67.9 / 67.2 |
| cups | 24 | 467.8 / 610.5 / 851.3 / 880.4 | — | 471.5 / 611.9 / 852.2 / 881.0 | 28.0 / 62.8 / 34.7 / 33.3 |
| cups + PNG | 24 | 1095.6 / 1553.2 / 2034.2 / 2138.4 | 972.8 / 1395.8 / 1916.7 / 1919.4 | 1096.2 / 1555.0 / 2035.2 / 2139.9 | 51.8 / 125.5 / 73.6 / 72.8 |
| late | 24 | 570.2 / 752.2 / 1435.1 / 1526.5 | — | 570.5 / 752.9 / 1436.0 / 1528.6 | 32.0 / 69.0 / 37.1 / 37.0 |
| late + PNG | 24 | 1462.8 / 1862.5 / 2644.4 / 3039.9 | 1234.4 / 1594.3 / 2345.8 / 2624.7 | 1463.7 / 1866.0 / 2659.1 / 3042.2 | 55.2 / 135.9 / 80.7 / 80.2 |
| long* | 24 | 1207.5 / 1578.6 / 2162.3 / 2292.7 | — | 1207.9 / 1579.8 / 2162.7 / 2294.1 | 52.9 / 106.4 / 53.5 / 52.8 |
| long* + PNG | 24 | 2114.1 / 3036.7 / 4201.6 / 4496.0 | 1834.6 / 2613.1 / 3853.5 / 4016.5 | 2118.6 / 3040.9 / 4207.9 / 4503.7 | 76.8 / 168.0 / 91.2 / 91.3 |
| boundary | 36 | 748.7 / 1031.4 / 1908.2 / 3256.0 | — | 751.0 / 1032.1 / 1921.7 / 3259.0 | 35.3 / 78.3 / 43.0 / 42.9 |
| boundary + PNG | 36 | 1712.0 / 2452.4 / 4232.3 / 4707.0 | 1452.5 / 2144.3 / 3832.5 / 4328.0 | 1712.8 / 2455.2 / 4236.2 / 4708.0 | 58.6 / 142.3 / 83.7 / 83.1 |

| Work | n | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Rounds >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 6641 | 0.32 / 4.20 / 8.93 / 75.71 | 13 / 5 / 3 / 0 / 0 | 6.43 | 0 |
| stem + PNG | 24 | 10765 | 1.04 / 7.30 / 14.21 / 74.87 | 97 / 12 / 1 / 0 / 0 | 9.26 | 0 |
| cups | 24 | 7788 | 0.35 / 3.63 / 7.74 / 79.45 | 18 / 4 / 2 / 0 / 0 | 5.63 | 0 |
| cups + PNG | 24 | 12610 | 0.96 / 6.92 / 13.44 / 58.40 | 98 / 9 / 4 / 0 / 0 | 9.55 | 0 |
| late | 24 | 10206 | 0.34 / 5.18 / 9.14 / 60.46 | 26 / 9 / 6 / 0 / 0 | 6.95 | 0 |
| late + PNG | 24 | 15595 | 0.96 / 7.30 / 14.72 / 68.68 | 143 / 17 / 4 / 0 / 0 | 11.79 | 0 |
| long* | 24 | 16663 | 0.55 / 5.89 / 11.08 / 148.69 | 78 / 10 / 1 / 1 / 0 | 6.88 | 0 |
| long* + PNG | 24 | 20881 | 1.34 / 8.78 / 17.89 / 111.11 | 313 / 60 / 14 / 1 / 0 | 12.99 | 0 |
| boundary | 36 | 18108 | 0.46 / 5.34 / 9.79 / 133.62 | 58 / 11 / 2 / 1 / 0 | 8.82 | 0 |
| boundary + PNG | 36 | 27252 | 1.18 / 8.86 / 17.42 / 129.70 | 399 / 89 / 25 / 3 / 0 | 14.73 | 0 |

| Work | n | p95 by round | Max by round | Clips >3 s |
| --- | ---: | ---: | ---: | ---: |
| stem | 24 | 2.31 / 3.49 / 6.32 / 6.43 | 6.33 / 10.93 / 61.02 / 75.71 | 0 |
| stem + PNG | 24 | 5.43 / 7.14 / 9.05 / 9.26 | 14.37 / 26.86 / 50.00 / 74.87 | 0 |
| cups | 24 | 2.55 / 3.48 / 5.21 / 5.63 | 5.66 / 11.69 / 56.67 / 79.45 | 0 |
| cups + PNG | 24 | 4.74 / 6.46 / 8.66 / 9.55 | 13.78 / 24.68 / 53.73 / 58.40 | 0 |
| late | 24 | 3.18 / 4.38 / 6.39 / 6.95 | 8.22 / 14.86 / 57.95 / 60.46 | 0 |
| late + PNG | 24 | 5.21 / 6.57 / 10.62 / 11.79 | 15.53 / 28.29 / 67.00 / 68.68 | 1 |
| long* | 24 | 5.26 / 5.83 / 6.61 / 6.88 | 15.71 / 27.46 / 45.56 / 148.69 | 0 |
| long* + PNG | 24 | 6.03 / 8.45 / 11.36 / 12.99 | 28.41 / 40.42 / 86.53 / 111.11 | 13 |
| boundary | 36 | 3.48 / 4.84 / 7.10 / 8.82 | 7.73 / 16.90 / 70.02 / 133.62 | 1 |
| boundary + PNG | 36 | 5.64 / 8.06 / 14.04 / 14.73 | 15.37 / 44.70 / 123.87 / 129.70 | 7 |

</details>

<details>
<summary>Within-round outliers, a single fresh round and a repeat with instrumentation</summary>

| Work | n | p95 by round | Max by round | Clips >3 s |
| --- | ---: | ---: | ---: | ---: |
| stem | 24 | 2.49 / 4.14 / 6.43 / 8.47 | 7.13 / 12.69 / 71.67 / 151.45 | 0 |
| stem + PNG | 24 | 7.53 / 9.02 / 12.49 / 12.88 | 17.37 / 44.56 / 83.79 / 111.42 | 0 |
| cups | 24 | 2.62 / 4.66 / 5.74 / 5.80 | 6.04 / 15.57 / 53.37 / 76.70 | 0 |
| cups + PNG | 24 | 6.62 / 8.05 / 10.34 / 11.10 | 17.72 / 35.65 / 91.03 / 93.46 | 0 |
| late | 24 | 4.94 / 5.63 / 6.34 / 6.58 | 10.18 / 14.31 / 60.72 / 114.41 | 0 |
| late + PNG | 24 | 5.29 / 7.64 / 11.45 / 12.83 | 19.80 / 39.58 / 75.45 / 76.73 | 1 |
| long* | 24 | 5.28 / 6.28 / 8.02 / 9.68 | 16.97 / 32.05 / 93.71 / 158.63 | 1 |
| long* + PNG | 24 | 5.29 / 9.11 / 13.29 / 15.05 | 31.10 / 53.19 / 103.28 / 105.01 | 16 |
| boundary | 36 | 3.66 / 5.43 / 6.60 / 6.64 | 9.43 / 18.80 / 110.71 / 269.24 | 0 |
| boundary + PNG | 36 | 5.42 / 8.14 / 14.31 / 14.38 | 18.70 / 42.66 / 148.99 / 152.61 | 11 |

The next rows retain one cold start per case. A wake distribution is
available within that run. It provides only one draw time.

| Work | n | Movie | Δ MiB | Wake latency | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 1 | 518.2 | 22.3 | 0.24 / 4.17 / 7.48 / 9.70 | 0 / 0 / 0 / 0 / 0 |
| stem + PNG | 1 | 1615.5 | 54.1 | 1.18 / 11.91 / 20.87 / 36.17 | 12 / 1 / 0 / 0 / 0 |
| cups | 1 | 803.1 | 21.8 | 0.37 / 4.75 / 7.62 / 9.49 | 0 / 0 / 0 / 0 / 0 |
| cups + PNG | 1 | 2449.5 | 53.0 | 1.93 / 11.58 / 21.19 / 57.09 | 15 / 1 / 1 / 0 / 0 |
| late | 1 | 1210.6 | 28.5 | 0.43 / 6.48 / 12.13 / 162.40 | 1 / 1 / 1 / 1 / 0 |
| late + PNG | 1 | 2847.5 | 61.5 | 1.42 / 9.28 / 19.18 / 93.59 | 10 / 2 / 1 / 0 / 0 |
| long* | 1 | 2306.8 | 40.6 | 0.77 / 6.64 / 14.02 / 21.54 | 6 / 0 / 0 / 0 / 0 |
| long* + PNG | 1 | 3352.9 | 69.6 | 1.55 / 9.33 / 18.04 / 32.89 | 15 / 2 / 0 / 0 / 0 |

With the large still, the movie takes 1,615.5 ms for `stem`,
2,449.5 ms for `cups` and 2,847.5 ms for `late`. The excluded `long`
takes 3,352.9 ms. Across these eight single runs the greatest p95
is 11.91 ms and the longest individual delay is 162.40 ms, during
`late` without the PNG. The two statistics describe different risks.

In the earlier full-grid trial (`76f5567`), the first cold `late` movie
beside a PNG took **5,008.6 ms**. Its
partner needed **3,987.2 ms** in the same interval. Keep this probe
separate from both the long series and the independent follow-up.

| Work | n | Movie | Δ MiB | Wake latency | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 1 | 643.9 | 23.8 | 0.33 / 4.80 / 7.46 / 13.75 | 0 / 0 / 0 / 0 / 0 |
| stem + PNG | 1 | 1991.5 | 56.8 | 1.76 / 11.30 / 27.61 / 113.95 | 14 / 2 / 2 / 1 / 0 |
| cups | 1 | 1023.4 | 22.2 | 0.46 / 6.06 / 9.79 / 29.99 | 2 / 0 / 0 / 0 / 0 |
| cups + PNG | 1 | 2683.8 | 52.9 | 1.45 / 10.19 / 16.00 / 88.27 | 10 / 1 / 1 / 0 / 0 |
| late | 1 | 1768.5 | 28.5 | 0.67 / 5.90 / 10.13 / 50.38 | 3 / 2 / 1 / 0 / 0 |
| late + PNG | 1 | 5008.6 | 59.9 | 1.65 / 13.49 / 24.97 / 102.74 | 41 / 7 / 2 / 1 / 0 |
| long* | 1 | 2409.3 | 41.6 | 0.77 / 7.42 / 12.06 / 80.69 | 5 / 1 / 1 / 0 / 0 |
| long* + PNG | 1 | 3157.9 | 69.6 | 1.05 / 7.83 / 15.00 / 38.96 | 9 / 1 / 0 / 0 / 0 |

</details>

#### First use in independent processes

The long series reuses its interpreter and loaded body. To check the
first concurrent paint, run 24 cycles over 12 loads with one new process
for every group. Balance positions and direct predecessors twice using
an even Williams design. Each treatment also occurs earlier than each
other one in exactly 12 of the 24 cycles. Use the same drivers and
barriers. Load the synthetic bodies before starting the timer and make
one call per group. No clock includes launching Python or growing a body.

`A1` and `B1` are the 71,472 + 8,260 node PNG in 1.5 and 1.6.
`A2` and `B2` also draw the windy view. The eight remaining rows pair
each Vesper exposure with itself plus the ordinary large PNG. Time
columns give minimum / median / p95 / maximum in ms. Σ CPU sums
per-thread CPU inside the barrier. Peak Δ is the largest additional
sampled RSS in MiB. Compare each movie to its case target and to 3 s.

| Load | Group | Movie | Parallel PNG | Σ CPU | Peak Δ | Over aim / 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 900.6 / 1342.9 / 1694.0 / 1748.0 | — | — | 836.0 / 1153.7 / 1505.3 / 1522.9 | 38.5 | — |
| B1 | 1011.8 / 1270.2 / 2096.3 / 2395.9 | — | — | 938.6 / 1131.2 / 1810.5 / 2099.8 | 35.4 | — |
| A2 | 1924.6 / 2554.9 / 3801.3 / 4264.9 | — | — | 1992.8 / 2685.5 / 3866.9 / 4346.3 | 76.8 | — |
| B2 | 1785.9 / 2631.0 / 3514.2 / 3653.7 | — | — | 1838.4 / 2669.5 / 3356.3 / 3760.2 | 70.1 | — |
| stem | 375.5 / 515.1 / 780.0 / 1253.9 | 373.3 / 512.0 / 775.1 / 1249.3 | — | 356.0 / 492.9 / 749.0 / 1115.5 | 23.8 | 1 / 0 |
| stem + PNG | 1191.7 / 1770.8 / 2882.3 / 3171.4 | 1026.4 / 1353.6 / 2065.0 / 2717.3 | 1189.4 / 1765.3 / 2870.1 / 3167.5 | 1356.0 / 1974.5 / 2981.4 / 3449.9 | 54.1 | 24 / 0 |
| cups | 560.5 / 734.3 / 1049.2 / 1571.6 | 557.5 / 731.4 / 1047.9 / 1564.8 | — | 538.2 / 696.2 / 993.6 / 1412.7 | 21.9 | 1 / 0 |
| cups + PNG | 1248.7 / 1922.3 / 2412.3 / 3852.0 | 1244.2 / 1918.5 / 2405.7 / 3842.2 | 1107.0 / 1878.5 / 2359.7 / 3643.9 | 1379.1 / 2185.1 / 2732.9 / 4171.1 | 56.2 | 21 / 1 |
| late | 709.7 / 1071.1 / 1865.1 / 2133.5 | 706.3 / 1066.3 / 1863.5 / 2129.1 | — | 676.4 / 1006.6 / 1689.5 / 1937.6 | 28.5 | 1 / 0 |
| late + PNG | 1648.3 / 2348.0 / 2834.4 / 4714.5 | 1644.1 / 2342.6 / 2826.6 / 4706.3 | 1451.0 / 1978.8 / 2602.8 / 4129.3 | 1786.6 / 2515.0 / 2961.4 / 4861.9 | 64.3 | 20 / 1 |
| boundary | 1060.6 / 1425.6 / 1754.3 / 2413.6 | 1057.2 / 1421.9 / 1752.9 / 2408.7 | — | 1006.7 / 1285.9 / 1601.0 / 2196.9 | 32.7 | 1 / 0 |
| boundary + PNG | 1799.3 / 2731.3 / 3285.3 / 3587.6 | 1794.0 / 2724.6 / 3278.7 / 3572.0 | 1548.7 / 2388.8 / 2924.3 / 3064.0 | 1858.8 / 2848.1 / 3518.3 / 3555.3 | 68.3 | 22 / 4 |

**All 96 first movies alone took less than 3 s.** Each of the four
subjects crossed its own tighter target once. With the large PNG, 87 of
96 movies exceeded those targets and 6 crossed 3 s. Four of the six
were the 24,601-node body. Three of the six occurred in cycle 21,
including the 4,706.3 ms late bloom. In that same cycle the small bloom
with a still reached 3,842.2 ms and an individual wake p95 of **16.23 ms**.
The two concurrent stills alone took 3,356.2 ms in A and 3,653.7 ms in B.
The late bloom and PNG used 4,861.9 ms of summed drawing CPU in that
cycle, against a median 2,515.0 ms. No worker reported a major page
fault. Retain the whole cycle. Concurrency and host conditions vary
together here. The data cannot attribute that spike to a single cause.

The highest pooled wake p95 for a load with a movie was 8.88 ms. The
longest individual delay across such loads was 124.53 ms. A2 in cycle
10 also crossed the p95 target at 16.13 ms. B2 recorded the largest
single delay of all 288 starts, **276.10 ms**, with no movie. With a
concurrent film, the large PNG took longer than B1 in 92 of 96 pairs.
There is real interference even when the pair finishes before B2.
For B2 against A2, 13 of 24 pairs took longer and the median relative
difference was +1.0%. The sign changed with order. Compare this with
the longer repeated PNG series before inferring a regression.

<details>
<summary>Interference within each cycle and the complete first-use wake distributions</summary>

Subtract the separate measurement from the overlapped paint **within
each cycle**, then take the median signed difference in ms. Columns
for slower calls count positive elapsed-time differences out of 24.
The CPU clocks include native work in each drawing thread. Elapsed
time also includes waiting. Neither measure can identify who held the
interpreter lock or when the host was busy with other work.

| Case | Movie time | Movie CPU | PNG time | PNG CPU | Movies slower | PNGs slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | +845.6 | +139.3 | +316.1 | +64.9 | 24 | 22 |
| cups | +1150.3 | +157.5 | +469.0 | +35.1 | 24 | 23 |
| late | +1220.1 | +249.9 | +733.9 | +125.0 | 24 | 24 |
| boundary | +1250.2 | +119.3 | +1058.1 | +184.6 | 24 | 23 |

How long until **both** jobs have returned? The first two comparisons
use identical PNGs on both revisions. The last four replace one of
Vesper's two PNGs with a movie. This changes the workload. It cannot
isolate the price of an encoder. Within each cycle subtract the second
group from the first. Report median differences in group time, total
worker CPU and individual wake p95 in ms. Take the median of the 24
relative time changes separately. Split these percentages by whether the
first group in the label ran earlier or later in the cycle (12 each).
Count positive group differences in the last column. Consecutive
measurements on the same host may share scheduling conditions.

| Pair | Δ group | Δ % | Earlier / later % | Δ CPU | Δ wake p95 | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 − A1 | +24.1 | +1.6 | +6.9 / -5.4 | +33.2 | -0.04 | 12 |
| B2 − A2 | +26.4 | +1.0 | -2.8 / +4.4 | -65.1 | +0.42 | 13 |
| stem + PNG − B2 | -908.0 | -32.1 | -32.1 / -31.3 | -713.1 | -0.97 | 2 |
| cups + PNG − B2 | -722.9 | -27.8 | -27.8 / -28.9 | -488.7 | -1.59 | 1 |
| late + PNG − B2 | -324.4 | -12.5 | -13.4 / -10.9 | -178.1 | -1.82 | 4 |
| boundary + PNG − B2 | -29.9 | -0.8 | +2.2 / -1.2 | +119.6 | -0.94 | 12 |

For these fresh starts we keep each wake. Pool by load. Counts above
15 / 30 / 50 / 100 / 200 ms. The two right columns give the worst
individual p95 and the number of cycles where that p95 exceeds 15 ms.

| Load | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Over 15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 | 12343 | 0.73 / 5.98 / 10.25 / 67.06 | 38 / 13 / 4 / 0 / 0 | 7.98 | 0 |
| B1 | 12223 | 0.77 / 6.35 / 11.40 / 81.90 | 55 / 10 / 4 / 0 / 0 | 10.08 | 0 |
| A2 | 16467 | 1.64 / 9.81 / 19.66 / 128.28 | 331 / 46 / 16 / 4 / 0 | 16.13 | 1 |
| B2 | 16467 | 1.70 / 9.63 / 17.84 / 276.10 | 268 / 32 / 8 / 1 / 1 | 13.70 | 0 |
| stem | 6907 | 0.33 / 4.36 / 8.04 / 39.68 | 11 / 2 / 0 / 0 / 0 | 6.70 | 0 |
| stem + PNG | 12324 | 1.23 / 8.88 / 16.53 / 68.71 | 160 / 27 / 2 / 0 / 0 | 13.69 | 0 |
| cups | 8849 | 0.40 / 4.81 / 9.53 / 82.84 | 33 / 8 / 4 / 0 / 0 | 6.87 | 0 |
| cups + PNG | 13425 | 1.32 / 8.46 / 16.71 / 81.61 | 179 / 15 / 5 / 0 / 0 | 16.23 | 1 |
| late | 12041 | 0.46 / 5.75 / 10.31 / 61.40 | 52 / 13 / 2 / 0 / 0 | 7.31 | 0 |
| late + PNG | 17273 | 1.15 / 8.25 / 15.36 / 81.44 | 183 / 21 / 6 / 0 / 0 | 13.33 | 0 |
| boundary | 13863 | 0.54 / 5.83 / 10.67 / 99.15 | 71 / 22 / 8 / 0 / 0 | 7.72 | 0 |
| boundary + PNG | 18823 | 1.14 / 8.20 / 15.87 / 124.53 | 216 / 37 / 12 / 2 / 0 | 11.26 | 0 |

</details>

<details>
<summary>Before bounding the encoder at 76f5567, including the slowest competing jobs</summary>

The same fixtures and clocks in a separate full-grid trial.
Compare pointwise work using the paired encoder test above. These
two longer series run hours apart and include much more than encoding.

| Life | Frames | Bytes | Cold | Warm median | Δ MiB | Over target / 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 17 | 320686 | 414.7 / 535.3 / 855.8 / 1170.8 | 505.2 | 33.3 | 1 / 0 |
| fork | 17 | 344164 | 402.7 / 530.4 / 658.8 / 844.1 | 536.1 | 32.7 | 0 / 0 |
| fan | 17 | 287517 | 376.0 / 482.0 / 721.4 / 807.6 | 505.7 | 31.7 | 0 / 0 |
| wait | 17 | 193030 | 444.7 / 717.9 / 941.2 / 1033.2 | 441.0 | 25.2 | 1 / 0 |
| lean | 17 | 234390 | 322.7 / 408.2 / 580.4 / 651.5 | 422.8 | 29.7 | 0 / 0 |
| fold | 17 | 345001 | 446.2 / 578.2 / 697.5 / 700.9 | 530.0 | 32.5 | 0 / 0 |
| veiled | 17 | 161279 | 571.0 / 760.6 / 978.9 / 1630.7 | 732.5 | 27.9 | 1 / 0 |
| single | 17 | 172496 | 533.6 / 746.7 / 1184.7 / 2253.1 | 676.1 | 30.0 | 1 / 0 |
| crown | 17 | 263573 | 561.7 / 829.5 / 1059.5 / 1111.1 | 795.2 | 32.3 | 0 / 0 |
| cups | 17 | 248001 | 566.7 / 772.1 / 989.1 / 1007.9 | 675.8 | 30.9 | 0 / 0 |
| cluster | 17 | 264788 | 503.7 / 671.7 / 971.7 / 981.2 | 667.9 | 33.4 | 0 / 0 |
| late | 17 | 253261 | 820.8 / 1206.5 / 1668.6 / 1691.1 | 1077.5 | 37.8 | 0 / 0 |
| bare | 16 | 157127 | 296.7 / 408.2 / 639.8 / 659.7 | 396.4 | 26.1 | 0 / 0 |
| long* | 17 | 227027 | 1402.0 / 1959.9 / 2210.9 / 2455.8 | 2114.7 | 47.0 | — |
| boundary | 17 | 267668 | 874.6 / 1210.8 / 1522.4 / 1606.5 | 1122.5 | 40.9 | 0 / 0 |

At the former 25,000-node admission ceiling the 14 eligible fixtures give
336 cold calls. **No cold call exceeded 3 s alone.** Four missed their
class guide. The slowest growth was `stem` at 1,170.8 ms. The longest
eligible call was `single` at 2,253.1 ms, with 2,245.7 ms of process CPU
in the slowest CPU observation. A small crown can take longer than a
larger one. Only the two large eligible blooms had medians above 1 s.
The boundary trial added at most 40.9 MiB in this series. The largest
GIF was `fold` at 345,001 bytes.

A warm call still builds a whole movie. The warm median even rose on
some bodies. On the excluded 84,520-node body the maximum warmed time
reached 3,455.0 ms. No cost here includes another render competing for
CPU. See [parallel work](#concurrent-work) before applying a budget.

| Work | n | Movie | Δ MiB | Wake latency | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 529.7 / 681.7 / 1157.9 / 1176.8 | 34.5 | 0.41 / 5.30 / 10.08 / 171.87 | 35 / 7 / 6 / 4 / 0 |
| stem + PNG | 24 | 1225.4 / 1468.9 / 1734.3 / 2039.9 | 68.1 | 1.39 / 8.86 / 17.82 / 121.69 | 185 / 30 / 10 / 1 / 0 |
| cups | 24 | 459.1 / 685.5 / 1191.0 / 1230.1 | 29.4 | 0.37 / 3.91 / 8.04 / 86.61 | 19 / 10 / 3 / 0 / 0 |
| cups + PNG | 24 | 1789.7 / 2401.4 / 4097.0 / 4621.8 | 69.9 | 1.94 / 11.78 / 22.48 / 175.53 | 421 / 56 / 16 / 2 / 0 |
| late | 24 | 785.2 / 1314.2 / 1763.6 / 1782.6 | 36.3 | 0.47 / 6.03 / 11.78 / 90.70 | 74 / 21 / 9 / 0 / 0 |
| late + PNG | 24 | 2138.3 / 2952.5 / 3641.6 / 10261.7 | 74.1 | 1.41 / 11.02 / 24.22 / 159.95 | 531 / 114 / 35 / 5 / 0 |
| long* | 24 | 1494.6 / 1963.9 / 2406.9 / 2446.8 | 51.2 | 0.64 / 6.16 / 11.59 / 74.83 | 104 / 24 / 3 / 0 / 0 |
| long* + PNG | 24 | 2871.3 / 3610.8 / 4897.0 / 5056.1 | 91.8 | 1.43 / 10.14 / 22.13 / 144.38 | 519 / 101 / 27 / 4 / 0 |
| boundary | 36 | 1194.6 / 1584.2 / 2389.7 / 2737.1 | 41.7 | 0.58 / 6.53 / 12.28 / 179.12 | 139 / 29 / 8 / 1 / 0 |
| boundary + PNG | 36 | 1713.3 / 2961.7 / 4771.0 / 5612.2 | 82.8 | 1.24 / 9.54 / 19.94 / 426.69 | 593 / 111 / 30 / 11 / 2 |

The large still changes the outcome. At the original gate the clip
itself exceeds 3 s in **37 of 108 paired jobs**. None of the 24 first
shoots do, but 9/24 `cups`, 11/24 `late` and 17/36 `boundary` do.
Those medians are 2,401.4, 2,952.5 and 2,961.7 ms. In one `late`
run both jobs are very slow, at 10,261.7 ms for the movie and
9,964.4 ms for the still. Keep this round. A small crown can suffer
too. Lowering a node cap alone cannot make timing independent of load.
The **additional** high point for an eligible pair is 82.8 MiB.
Even the excluded `long` stays inside the 160 MiB overlap guide.

No complete group of wakes has a p95 above 15 ms. **Individual
rounds do**, including four beside `cups` and one beside `late`,
where its p95 reaches 33.69 ms. In the boundary series there are
two delays above 200 ms, about 426.69 and 347.59 ms. Even the
longest single delay can coexist with a passing p95. The timings
alone cannot assign that pause to a thread or function.

The following trial ran 288 fresh processes on that same full-grid
revision. Retain the two sides of each measured cycle.

| Load | Group | Movie | Parallel PNG | Σ CPU | Peak Δ | Over aim / 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 928.0 / 1392.8 / 1913.2 / 3064.8 | — | — | 850.8 / 1233.0 / 1653.6 / 2639.7 | 38.5 | — |
| B1 | 878.5 / 1349.0 / 1930.3 / 2821.2 | — | — | 822.1 / 1188.3 / 1651.7 / 2370.2 | 35.4 | — |
| A2 | 2329.2 / 2859.9 / 3618.0 / 5433.8 | — | — | 2435.5 / 2988.3 / 3641.2 / 5381.5 | 76.5 | — |
| B2 | 2331.5 / 3102.2 / 3626.5 / 3725.1 | — | — | 2330.4 / 3182.7 / 3700.6 / 3728.2 | 70.3 | — |
| stem | 423.7 / 711.0 / 968.9 / 1139.5 | 422.0 / 705.4 / 965.5 / 1132.9 | — | 416.4 / 678.0 / 924.0 / 1014.7 | 23.8 | 1 / 0 |
| stem + PNG | 1475.3 / 1944.3 / 2820.3 / 3278.2 | 1142.4 / 1694.0 / 2318.2 / 2637.2 | 1468.7 / 1936.8 / 2811.8 / 3271.0 | 1663.5 / 2194.2 / 3090.7 / 3545.0 | 56.9 | 24 / 0 |
| cups | 483.9 / 1005.7 / 1354.9 / 1896.3 | 482.5 / 1002.5 / 1346.7 / 1891.5 | — | 474.5 / 948.5 / 1217.8 / 1729.6 | 22.3 | 1 / 0 |
| cups + PNG | 1616.2 / 2408.1 / 3143.8 / 4233.1 | 1610.3 / 2400.9 / 3134.2 / 4226.6 | 1334.2 / 2201.5 / 2817.2 / 4169.5 | 1753.7 / 2638.0 / 3317.4 / 4805.0 | 57.0 | 24 / 2 |
| late | 990.0 / 1343.8 / 1969.6 / 2136.6 | 988.4 / 1336.9 / 1963.7 / 2132.2 | — | 948.9 / 1248.5 / 1840.6 / 1967.6 | 28.5 | 1 / 0 |
| late + PNG | 2155.9 / 2943.1 / 3951.1 / 5345.1 | 2152.6 / 2935.5 / 3943.5 / 5334.9 | 1864.7 / 2416.0 / 3154.4 / 4671.1 | 2401.9 / 3144.1 / 4319.4 / 5400.1 | 63.9 | 24 / 11 |
| boundary | 962.2 / 1338.8 / 2359.0 / 2457.9 | 958.1 / 1334.9 / 2354.1 / 2452.4 | — | 921.1 / 1259.3 / 2168.5 / 2296.2 | 32.7 | 2 / 0 |
| boundary + PNG | 2023.3 / 2956.3 / 4378.0 / 4577.3 | 2012.3 / 2949.6 / 4370.9 / 4571.7 | 1640.8 / 2459.6 / 3538.4 / 3656.9 | 2175.1 / 3077.4 / 4544.4 / 4777.0 | 69.0 | 24 / 9 |

| Pair | Δ group | Δ % | Earlier / later % | Δ CPU | Δ wake p95 | Slower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 − A1 | -53.2 | -3.9 | +0.1 / -9.0 | -34.2 | -0.02 | 11 |
| B2 − A2 | -93.8 | -3.1 | +2.3 / -7.0 | -189.2 | +0.56 | 11 |
| stem + PNG − B2 | -1096.1 | -35.7 | -37.4 / -35.0 | -899.6 | -1.93 | 2 |
| cups + PNG − B2 | -473.1 | -16.1 | -13.1 / -21.0 | -146.2 | -1.38 | 2 |
| late + PNG − B2 | -16.8 | -0.6 | +1.9 / -11.0 | +38.2 | -1.87 | 10 |
| boundary + PNG − B2 | -65.3 | -2.1 | +9.9 / -11.2 | +60.7 | -1.70 | 11 |

| Load | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Over 15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 | 12620 | 0.80 / 6.46 / 11.94 / 125.69 | 68 / 20 / 9 / 1 / 0 | 9.06 | 0 |
| B1 | 12409 | 0.79 / 6.52 / 12.42 / 250.68 | 73 / 14 / 2 / 2 / 1 | 10.97 | 0 |
| A2 | 16701 | 1.84 / 11.01 / 22.44 / 146.25 | 415 / 80 / 23 / 3 / 0 | 17.93 | 1 |
| B2 | 16395 | 1.89 / 11.27 / 21.89 / 121.66 | 422 / 68 / 16 / 2 / 0 | 14.94 | 0 |
| stem | 8299 | 0.32 / 4.57 / 8.81 / 72.58 | 31 / 8 / 4 / 0 / 0 | 7.68 | 0 |
| stem + PNG | 12709 | 1.39 / 9.36 / 18.00 / 157.83 | 215 / 31 / 9 / 1 / 0 | 11.90 | 0 |
| cups | 10653 | 0.43 / 5.26 / 10.04 / 112.96 | 38 / 11 / 3 / 1 / 0 | 6.97 | 0 |
| cups + PNG | 14872 | 1.51 / 10.29 / 20.86 / 136.20 | 309 / 48 / 9 / 1 / 0 | 17.76 | 1 |
| late | 13645 | 0.47 / 5.93 / 10.86 / 89.90 | 57 / 17 / 4 / 0 / 0 | 7.80 | 0 |
| late + PNG | 19366 | 1.18 / 9.84 / 18.86 / 203.96 | 340 / 46 / 17 / 3 / 1 | 15.52 | 1 |
| boundary | 14946 | 0.48 / 5.50 / 9.80 / 74.28 | 47 / 9 / 5 / 0 / 0 | 7.30 | 0 |
| boundary + PNG | 20792 | 1.12 / 9.25 / 18.04 / 93.45 | 344 / 41 / 7 / 0 / 0 | 15.30 | 1 |

**All 96 first movies alone took less than 3 s.** With a concurrent
PNG, 22 of 96 movies ran over. The counts for stem, cups, late and
boundary were 0, 2, 11 and 9 respectively. Every paired movie missed
its narrower engineering aim. One round each for cups, late and
boundary with a still had a wake p95 above 15 ms. The longest delay in
all 288 fresh processes was 250.68 ms on one Vesper PNG alone.

For the identical pair of large PNGs the ratio of the two group medians
suggests an 8.5% increase from 2,859.9 to 3,102.2 ms. But B2 was slower
in only 11 of the 24 cycles. The median of paired relative changes is
−3.1%, or +2.3% when Vesper ran earlier and −7.0% when it ran later.
Those statistics answer different questions. Neither establishes that
the algorithm changed the cost of the same pixels. Keep the time of
each pair and the repeated within-process comparison alongside them.

</details>

<details>
<summary>Earlier probe and separate instrumented repeats</summary>

The following earlier probe predates the size guard. Its pooled p95
tops out at 9.55 ms, yet one of 24 stem-plus-PNG rounds has a 15.82 ms
p95. A different run, the late bloom alongside the large PNG, contains a
303.94 ms wake delay. Individual tails and a pooled p95 can tell very
different stories. The long control produced a 200.46 ms delay.

| Work | n | Wakes | p50 / 95 / 99 / max | Counts | Worst p95 | Rounds >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 24 | 6912 | 0.32 / 3.74 / 7.56 / 117.89 | 22 / 3 / 3 / 1 / 0 | 5.54 | 0 |
| stem + PNG | 24 | 11675 | 1.30 / 9.01 / 18.50 / 164.17 | 195 / 37 / 3 / 1 / 0 | 15.82 | 1 |
| cups | 24 | 9058 | 0.41 / 4.77 / 9.86 / 63.72 | 33 / 10 / 2 / 0 / 0 | 6.54 | 0 |
| cups + PNG | 24 | 14205 | 1.28 / 8.22 / 16.55 / 77.96 | 181 / 23 / 5 / 0 / 0 | 9.79 | 0 |
| late | 24 | 12495 | 0.41 / 5.58 / 9.83 / 54.65 | 36 / 6 / 2 / 0 / 0 | 7.68 | 0 |
| late + PNG | 24 | 18201 | 1.08 / 8.58 / 16.34 / 303.94 | 236 / 33 / 8 / 2 / 1 | 10.94 | 0 |
| long* | 24 | 18898 | 0.59 / 5.86 / 10.78 / 85.16 | 77 / 12 / 3 / 0 / 0 | 8.37 | 0 |
| long* + PNG | 24 | 21838 | 1.37 / 9.55 / 19.62 / 200.46 | 431 / 72 / 25 / 4 / 1 | 13.09 | 0 |

I repeated 22 loads for 24 rounds each with the same drawing inputs and
output hashes. I timed the gaps between actually scheduling a 1 ms wait
and waking up, worker phases and Python garbage collections against a
common monotonic clock. For every lag above 15 ms I kept the process and
loop thread CPU times and the intersecting phases per worker. The clock
includes instrumentation overhead. These are separate runs.

Of 256,255 wakes, 2,395 were more than 15 ms late. Only two of 528
rounds crossed 15 ms at p95, both B with two large PNGs (19.52 and
15.14 ms). Across all 24 rounds of a load the highest p95 was 8.10 ms
for A, 10.01 for B and 9.65 for the movie experiments.

Of the 21 interruptions over 100 ms, five overlapped garbage collection,
three for more than half of the interval. None intersected image saving,
palette work or frame differences. In seven of the ten with a movie, the
largest span on the movie worker fell inside raster exposure. The loop
thread used under 1 ms of CPU in five of the 21 and over half of the
interval in four. There were no major page faults. The longest lag here,
169.21 ms, occurred on A with one 37,762-node PNG. That worker was in
raster exposure and there was no overlapping collection.

This narrows where to look. It does not isolate a cause. A worker span
also covers time when a thread was waiting. A collection can overlap
that span. This run never reached 200 ms and cannot attribute the
previously observed 300 ms pauses. Scheduling and collection policies
are unchanged.

Max GC* reports the longest collection recorded above 5 ms, or zero if
none reached the recording threshold. Overlap counts lags over 15 ms
intersecting any collection. The second table counts overlaps with
collection, colour or differences, and saving in any worker. Categories
can overlap. The third gives the longest lag per load with the largest
accumulated phase per worker, in ms. The two-part names pair a job with
the innermost timed phase.

| Case | Path | Wakes | p50 / 95 / 99 / max | Counts | Max GC* | Overlap | Runs >15 | Worst p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| late × 2 | GIF | 16688 | 1.34 / 9.65 / 19.04 / 100.65 | 273 / 40 / 10 / 1 / 0 | 47.74 | 31 | 0 | 13.79 |
| late × 1 | GIF | 10672 | 0.44 / 5.88 / 10.33 / 121.16 | 29 / 7 / 4 / 1 / 0 | 49.69 | 3 | 0 | 7.33 |
| 71472 × 2 | A | 15388 | 1.51 / 8.02 / 17.31 / 105.68 | 210 / 44 / 8 / 1 / 0 | 57.63 | 37 | 0 | 10.80 |
| 71472 × 2 | B | 15417 | 1.68 / 10.01 / 21.96 / 129.71 | 341 / 79 / 18 / 6 / 0 | 81.05 | 36 | 2 | 19.52 |
| 71472 × 1 | B | 12018 | 0.77 / 6.37 / 11.97 / 97.23 | 69 / 8 / 3 / 0 / 0 | 33.82 | 14 | 0 | 9.86 |
| 71472 × 1 | A | 11154 | 0.62 / 5.52 / 10.63 / 42.77 | 38 / 8 / 0 / 0 / 0 | 43.52 | 14 | 0 | 6.84 |
| stem × 2 | GIF | 10410 | 0.97 / 6.99 / 14.37 / 95.95 | 92 / 12 / 4 / 0 / 0 | 48.55 | 24 | 0 | 8.63 |
| stem × 1 | GIF | 5082 | 0.23 / 3.14 / 6.36 / 34.26 | 4 / 1 / 0 / 0 / 0 | 0.00 | 1 | 0 | 4.50 |
| cups × 2 | GIF | 12630 | 1.39 / 7.85 / 16.68 / 129.82 | 162 / 34 / 9 / 2 / 0 | 117.78 | 28 | 0 | 10.08 |
| cups × 1 | GIF | 8988 | 0.41 / 4.95 / 9.21 / 66.92 | 20 / 7 / 2 / 0 / 0 | 13.16 | 0 | 0 | 8.00 |
| 37762 × 2 | B | 12527 | 1.51 / 8.98 / 18.24 / 86.79 | 189 / 31 / 9 / 0 / 0 | 59.83 | 30 | 0 | 12.17 |
| 37762 × 2 | A | 12477 | 1.42 / 8.10 / 16.34 / 109.97 | 155 / 25 / 7 / 3 / 0 | 29.25 | 25 | 0 | 11.26 |
| 37762 × 1 | A | 8758 | 0.66 / 5.56 / 9.52 / 169.21 | 23 / 9 / 4 / 1 / 0 | 18.27 | 1 | 0 | 7.68 |
| 37762 × 1 | B | 8858 | 0.72 / 5.90 / 10.32 / 48.20 | 21 / 2 / 0 / 0 / 0 | 16.42 | 2 | 0 | 8.88 |
| long × 2 | GIF | 20768 | 1.36 / 8.87 / 18.73 / 108.39 | 340 / 67 / 19 / 1 / 0 | 88.14 | 50 | 0 | 10.77 |
| long × 1 | GIF | 17033 | 0.57 / 5.88 / 11.52 / 153.28 | 77 / 21 / 8 / 3 / 0 | 65.28 | 22 | 0 | 7.14 |
| dense × 2 | A | 8345 | 0.55 / 3.79 / 9.73 / 42.02 | 30 / 5 / 0 / 0 / 0 | 0.00 | 1 | 0 | 6.81 |
| dense × 2 | B | 7604 | 0.41 / 3.28 / 6.90 / 66.50 | 17 / 4 / 2 / 0 / 0 | 0.00 | 1 | 0 | 6.30 |
| dense × 1 | B | 5252 | 0.26 / 2.57 / 5.88 / 29.39 | 6 / 0 / 0 / 0 / 0 | 0.00 | 0 | 0 | 4.75 |
| dense × 1 | A | 5775 | 0.30 / 2.99 / 6.19 / 48.19 | 3 / 1 / 0 / 0 / 0 | 0.00 | 0 | 0 | 4.84 |
| boundary × 2 | GIF | 18004 | 1.19 / 8.53 / 17.28 / 100.35 | 241 / 41 / 11 / 1 / 0 | 65.52 | 27 | 0 | 14.43 |
| boundary × 1 | GIF | 12407 | 0.50 / 5.57 / 10.52 / 141.97 | 55 / 18 / 7 / 1 / 0 | 17.29 | 2 | 0 | 8.28 |

| Path | Over ms | Pauses | GC overlap | GC >50% | GC >90% | Colour / differences | Save |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 15 | 459 | 78 | 68 | 44 | 0 | 6 |
| A | 30 | 92 | 21 | 21 | 12 | 0 | 1 |
| A | 50 | 19 | 2 | 2 | 1 | 0 | 0 |
| A | 100 | 5 | 0 | 0 | 0 | 0 | 0 |
| A | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 15 | 643 | 83 | 74 | 49 | 0 | 5 |
| B | 30 | 124 | 32 | 30 | 21 | 0 | 2 |
| B | 50 | 32 | 7 | 5 | 3 | 0 | 1 |
| B | 100 | 6 | 3 | 1 | 0 | 0 | 0 |
| B | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| GIF | 15 | 1293 | 188 | 163 | 53 | 50 | 34 |
| GIF | 30 | 248 | 67 | 64 | 34 | 11 | 9 |
| GIF | 50 | 74 | 18 | 17 | 12 | 3 | 4 |
| GIF | 100 | 10 | 2 | 2 | 0 | 0 | 0 |
| GIF | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | 15 | 2395 | 349 | 305 | 146 | 50 | 45 |
| Total | 30 | 464 | 120 | 115 | 67 | 11 | 12 |
| Total | 50 | 125 | 27 | 24 | 16 | 3 | 5 |
| Total | 100 | 21 | 5 | 3 | 0 | 0 | 0 |
| Total | 200 | 0 | 0 | 0 | 0 | 0 | 0 |

| Case | Path | Run | Lag | CPU | Loop | GC | Largest span per worker |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| late × 2 | GIF | 6 | 100.65 | 114.17 | 51.450 | 0.00 | movie/raster 101.7 + draw/flow 101.7 |
| late × 1 | GIF | 10 | 121.16 | 134.01 | 62.237 | 0.00 | movie/raster 122.2 |
| 71472 × 2 | A | 9 | 105.68 | 54.91 | 0.227 | 0.00 | draw/arrangement 106.7 + draw/arrangement 106.7 |
| 71472 × 2 | B | 10 | 129.71 | 127.08 | 22.244 | 0.00 | draw/flow 130.7 + draw/flow 130.7 |
| 71472 × 1 | B | 4 | 97.23 | 100.27 | 1.448 | 0.00 | draw/raster 98.2 |
| 71472 × 1 | A | 14 | 42.77 | 47.13 | 0.365 | 0.00 | draw/draw 43.1 |
| stem × 2 | GIF | 23 | 95.95 | 100.57 | 3.228 | 92.52 | draw/arrangement 96.9 + movie/palette 96.9 |
| stem × 1 | GIF | 10 | 34.26 | 35.67 | 13.098 | 0.00 | movie/mirror 35.3 |
| cups × 2 | GIF | 12 | 129.82 | 136.21 | 6.977 | 116.78 | draw/arrangement 130.8 + movie/raster 130.8 |
| cups × 1 | GIF | 14 | 66.92 | 74.76 | 35.646 | 0.00 | movie/raster 67.9 |
| 37762 × 2 | B | 10 | 86.79 | 51.34 | 0.273 | 0.00 | draw/raster 87.8 + draw/raster 87.8 |
| 37762 × 2 | A | 19 | 109.97 | 114.26 | 8.864 | 0.00 | draw/projection 111.0 + draw/projection 111.0 |
| 37762 × 1 | A | 21 | 169.21 | 212.94 | 69.322 | 0.00 | draw/raster 170.2 |
| 37762 × 1 | B | 3 | 48.20 | 56.18 | 21.943 | 0.00 | draw/arrangement 49.2 |
| long × 2 | GIF | 20 | 108.39 | 156.67 | 48.901 | 0.00 | movie/raster 109.4 |
| long × 1 | GIF | 19 | 153.28 | 172.34 | 20.011 | 0.00 | movie/setup 152.6 |
| dense × 2 | A | 9 | 42.02 | 50.76 | 13.099 | 0.00 | draw/raster 43.0 + draw/raster 43.0 |
| dense × 2 | B | 17 | 66.50 | 62.98 | 0.259 | 0.00 | draw/encode 55.0 |
| dense × 1 | B | 18 | 29.39 | 28.71 | 13.284 | 0.00 | draw/blend 30.1 |
| dense × 1 | A | 8 | 48.19 | 45.67 | 0.136 | 0.00 | draw/raster 49.2 |
| boundary × 2 | GIF | 13 | 100.35 | 98.15 | 7.918 | 0.00 | draw/projection 101.4 + movie/arrangement 101.4 |
| boundary × 1 | GIF | 20 | 141.97 | 144.69 | 1.894 | 0.00 | movie/raster 143.0 |

All intervals with more than 100 ms of lag follow in descending order.
GC % uses the entire interval, including the scheduled millisecond.
CPU is process time and Loop is CPU time of the event-loop thread.
When both workers run, their wall times can overlap.

| Case | Path | Run | Lag | CPU | Loop | GC | GC % | Worker phase |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 37762 × 1 | A | 21 | 169.21 | 212.94 | 69.322 | 0.00 | 0.0 | draw/raster 170.2 |
| long × 1 | GIF | 19 | 153.28 | 172.34 | 20.011 | 0.00 | 0.0 | movie/setup 152.6 |
| boundary × 1 | GIF | 20 | 141.97 | 144.69 | 1.894 | 0.00 | 0.0 | movie/raster 143.0 |
| cups × 2 | GIF | 12 | 129.82 | 136.21 | 6.977 | 116.78 | 89.3 | draw/arrangement 130.8 + movie/raster 130.8 |
| 71472 × 2 | B | 10 | 129.71 | 127.08 | 22.244 | 0.00 | 0.0 | draw/flow 130.7 + draw/flow 130.7 |
| 71472 × 2 | B | 20 | 129.46 | 131.29 | 28.791 | 21.78 | 16.7 | draw/raster 130.5 + draw/raster 130.5 |
| 71472 × 2 | B | 23 | 128.09 | 122.01 | 0.290 | 0.77 | 0.6 | draw/flow 83.6 + draw/arrangement 67.9 |
| long × 1 | GIF | 4 | 122.72 | 126.62 | 17.644 | 64.92 | 52.5 | movie/raster 67.9 |
| long × 1 | GIF | 12 | 122.49 | 123.62 | 113.635 | 0.00 | 0.0 | movie/analysis 123.5 |
| late × 1 | GIF | 10 | 121.16 | 134.01 | 62.237 | 0.00 | 0.0 | movie/raster 122.2 |
| cups × 2 | GIF | 20 | 119.61 | 111.98 | 43.384 | 0.00 | 0.0 | draw/projection 120.6 + movie/raster 120.6 |
| 37762 × 2 | A | 19 | 109.97 | 114.26 | 8.864 | 0.00 | 0.0 | draw/projection 111.0 + draw/projection 111.0 |
| 37762 × 2 | A | 1 | 109.96 | 163.88 | 4.229 | 0.00 | 0.0 | draw/transfer 111.0 + draw/transfer 98.9 |
| 37762 × 2 | A | 10 | 109.88 | 100.25 | 0.224 | 0.00 | 0.0 | draw/flow 110.9 + draw/flow 65.4 |
| long × 2 | GIF | 20 | 108.39 | 156.67 | 48.901 | 0.00 | 0.0 | movie/raster 109.4 |
| 71472 × 2 | A | 9 | 105.68 | 54.91 | 0.227 | 0.00 | 0.0 | draw/arrangement 106.7 + draw/arrangement 106.7 |
| 71472 × 2 | B | 5 | 103.89 | 149.84 | 83.557 | 0.00 | 0.0 | draw/analysis 104.9 + draw/analysis 104.9 |
| 71472 × 2 | B | 20 | 101.53 | 113.01 | 0.327 | 0.00 | 0.0 | draw/raster 102.5 + draw/raster 102.5 |
| 71472 × 2 | B | 10 | 100.76 | 102.42 | 0.770 | 78.13 | 76.8 | draw/raster 101.8 + draw/raster 101.8 |
| late × 2 | GIF | 6 | 100.65 | 114.17 | 51.450 | 0.00 | 0.0 | movie/raster 101.7 + draw/flow 101.7 |
| boundary × 2 | GIF | 13 | 100.35 | 98.15 | 7.918 | 0.00 | 0.0 | draw/projection 101.4 + movie/arrangement 101.4 |

</details>

#### Three first blooms at four sizes

The boundary result varies enough to warrant more than a single large
plant. Vary only the prelude at 0.54 before the first 336 healthy steps
in each of the long, late and crown trials. The digit indexes the
prelude within that life. All twelve transitions must have at least one
actual flowering tip and yield a real GIF. Run each with the same large
PNG in 24 balanced cycles, a new process for each pair. The check keeps
all 288 observations, including those outside the eventual admission
limit. Its order balances positions, direct predecessors and relative
order. Match byte digests with existing controls wherever inputs agree.

The first table gives elapsed time for the GIF in ms. Count calls over
3 seconds. Δ ms is the median within-cycle difference from the same
seed without a prelude. Δ MiB here is the largest observed RSS increase.
The ordered cases vary in shape as well as size.

| Life | Prelude | Nodes | Tips | Bytes | GIF | Over 3 s | Δ ms | Δ MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| long0 | 0 | 2052 | 13 | 284109 | 1462.8 / 2244.4 / 2547.9 / 3622.9 | 1 | — | 59.2 |
| long1 | 2000 | 8915 | 13 | 316452 | 1883.5 / 2434.5 / 3043.0 / 3060.8 | 2 | +240.3 | 61.7 |
| long2 | 3800 | 15117 | 12 | 261087 | 1669.2 / 2444.0 / 3165.6 / 4205.4 | 4 | +247.7 | 61.6 |
| long3 | 6500 | 24601 | 13 | 267668 | 2323.0 / 3004.5 / 3620.4 / 3633.4 | 12 | +746.2 | 67.5 |
| late0 | 0 | 1720 | 10 | 282461 | 1632.2 / 2313.5 / 3221.4 / 3236.7 | 2 | — | 59.0 |
| late1 | 2200 | 8097 | 9 | 265404 | 1539.4 / 2494.6 / 3246.3 / 3326.4 | 4 | +317.8 | 59.7 |
| late2 | 4200 | 13995 | 10 | 253261 | 1754.1 / 2438.9 / 3352.1 / 3463.7 | 2 | +244.9 | 62.5 |
| late3 | 7100 | 22640 | 12 | 294093 | 1976.9 / 2606.0 / 2926.0 / 2951.8 | 0 | +352.0 | 65.8 |
| crown0 | 0 | 1950 | 16 | 263573 | 1653.8 / 2154.3 / 3154.4 / 3216.5 | 2 | — | 56.6 |
| crown1 | 1700 | 9281 | 16 | 292027 | 1512.4 / 2381.0 / 3390.0 / 5542.6 | 4 | +324.1 | 55.2 |
| crown2 | 3100 | 15264 | 16 | 229856 | 1747.2 / 2518.0 / 2822.9 / 3244.6 | 1 | +266.2 | 58.9 |
| crown3 | 5200 | 24089 | 15 | 287154 | 1815.5 / 2617.8 / 4339.8 / 4576.6 | 5 | +365.2 | 54.6 |

Combine all three lives at each prelude level. Each row represents
72 independent process starts in 24 cycles. The last column counts
individual runs whose loop p95 exceeded 15 ms.

| Level | Nodes | GIF | Over 3 s | GIF CPU | Max Δ MiB | Loop p95 >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1720–2052 | 1462.8 / 2230.3 / 3216.5 / 3622.9 | 5 | 703.7 / 1077.8 / 1546.9 / 1597.0 | 59.2 | 0 |
| 1 | 8097–9281 | 1512.4 / 2441.7 / 3246.3 / 5542.6 | 10 | 757.0 / 1284.5 / 1678.8 / 2641.5 | 61.7 | 1 |
| 2 | 13995–15264 | 1669.2 / 2445.1 / 3244.6 / 4205.4 | 7 | 879.0 / 1298.1 / 1704.3 / 2180.1 | 62.5 | 1 |
| 3 | 22640–24601 | 1815.5 / 2680.8 / 3633.4 / 4576.6 | 17 | 955.0 / 1451.2 / 2105.0 / 2359.5 | 67.5 | 1 |

Compare adjacent levels within each cycle and seed. Take the median
of the 72 signed changes in elapsed and GIF worker CPU time, and
split elapsed time by which ran first (36 each). Count the slower
draws at the higher level. The last two columns instead compare
the two medians as a percentage change. Resample 24 intact cycles
with replacement 2,500 times and give the central 95% of the results.
The measurements share one machine and these three seeds. The range
describes sensitivity to cycles on this machine.

| Change | Δ ms | Δ CPU | Younger first | Older first | Slower | Medians | Resampled % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 → 1 | +306.1 | +203.6 | +210.9 | +336.7 | 48 | +9.5% | +2.6 … +16.0 |
| 1 → 2 | +76.3 | +54.1 | +116.8 | +61.5 | 40 | +0.1% | -4.4 … +7.5 |
| 2 → 3 | +249.6 | +154.3 | +265.3 | +242.0 | 50 | +9.6% | +3.4 … +13.1 |

**Set the public limit at 16,000 total nodes.** At 22,640–24,601
nodes, 17 of 72 movies took over 3 s. For the 24,601-node body alone
the median reached 3,004.5 ms and 12 of 24 calls crossed the guide.
The larger trials cost a median 249.6 ms more in paired wall time and
154.3 ms more in worker CPU than their counterparts at 13,995–15,264.
They were slower in 50 of 72 pairs, with a positive median difference
in both orders. At 22,640 the late family still completed all 24 calls
under 3 s. A conservative constant-time guard sacrifices some acceptable
movies. It keeps both middle groups, whose median times were very
close, and leaves room above the largest tested body in the 13,995–15,264
group.

The cutoff cannot guarantee 3 s. **22 of 216** draws inside the new
limit were slower during this sweep. The longest took **5,542.6 ms**
at 9,281 nodes. The same companion PNG took at least 2,502.5 ms
in every one of the 39 slow pairs overall. In 14 it also took more
than 3 seconds. Two of the 216 runs crossed 15 ms at loop p95, at
15.26 and 16.10 ms. For these sizes the highest case p95 was
9.19 ms, the longest single overrun 216.01 ms and the peak sampled
memory increase 62.5 MiB. This sweep had different plants and load
conditions from the previous series.

For the three original fixtures remaining inside the limit,
computation together with a PNG exceeded 3 s in **1 of 72** movies
in the fixed-process series and **2 of 72** in the fresh-start series.
Neither series crossed 3 s for any of the same 72 movies alone.
These subsets describe the same observations under the final limit.

<details>
<summary>Thread CPU time, the companion PNG and individual wakeups</summary>

The memory column here shows the full distribution of per-process
increases. The delay table pools individual wakes within each case,
then shows how many cycles had a p95 above 15 ms and the largest
such per-cycle statistic.

| Life | GIF CPU | PNG | PNG CPU | Together | Δ MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| long0 | 703.7 / 1096.1 / 1319.6 / 1589.2 | 1278.9 / 1995.8 / 2321.9 / 3303.9 | 897.5 / 1334.5 / 1541.1 / 2188.5 | 1470.4 / 2250.1 / 2557.9 / 3634.8 | 53.5 / 55.5 / 59.0 / 59.2 |
| long1 | 988.1 / 1309.4 / 1633.4 / 1678.8 | 1582.7 / 2058.4 / 2682.3 / 2732.6 | 1026.8 / 1323.5 / 1652.8 / 1695.6 | 1890.5 / 2441.9 / 3047.3 / 3067.4 | 52.9 / 58.1 / 61.4 / 61.7 |
| long2 | 931.6 / 1334.8 / 1711.6 / 2180.1 | 1289.6 / 2085.0 / 2776.5 / 4016.1 | 831.7 / 1302.6 / 1672.4 / 2273.1 | 1675.5 / 2451.3 / 3172.6 / 4211.7 | 53.8 / 58.0 / 60.8 / 61.6 |
| long3 | 1262.4 / 1626.1 / 1998.3 / 2107.1 | 1957.1 / 2648.6 / 3058.7 / 3110.8 | 1134.9 / 1528.0 / 1784.3 / 1801.7 | 2329.2 / 3011.2 / 3627.5 / 3637.6 | 58.2 / 59.6 / 65.8 / 67.5 |
| late0 | 768.8 / 1095.4 / 1546.9 / 1548.2 | 1278.2 / 2055.3 / 2792.6 / 3200.7 | 927.9 / 1399.1 / 1798.7 / 2063.5 | 1644.4 / 2323.9 / 3235.8 / 3244.8 | 50.8 / 54.5 / 58.0 / 59.0 |
| late1 | 784.0 / 1332.7 / 1639.2 / 1720.2 | 1262.6 / 2165.0 / 2971.4 / 3003.5 | 841.9 / 1373.8 / 1817.6 / 1821.1 | 1545.6 / 2505.1 / 3255.9 / 3335.4 | 52.3 / 56.1 / 59.5 / 59.7 |
| late2 | 908.6 / 1277.9 / 1641.7 / 1905.4 | 1496.5 / 2161.1 / 3170.5 / 3211.6 | 930.4 / 1332.8 / 1790.0 / 1922.5 | 1759.3 / 2446.4 / 3357.5 / 3468.3 | 55.1 / 59.8 / 62.2 / 62.5 |
| late3 | 1048.5 / 1391.2 / 1576.8 / 1646.3 | 1670.8 / 2244.9 / 2522.1 / 2526.6 | 1031.8 / 1318.4 / 1476.8 / 1532.1 | 1981.0 / 2612.3 / 2941.6 / 2958.8 | 54.5 / 57.2 / 65.8 / 65.8 |
| crown0 | 780.7 / 1069.8 / 1526.6 / 1597.0 | 1334.5 / 1883.0 / 2759.5 / 2874.3 | 945.8 / 1242.4 / 1767.7 / 1798.5 | 1660.4 / 2162.7 / 3164.1 / 3226.4 | 48.8 / 50.6 / 56.0 / 56.6 |
| crown1 | 757.0 / 1204.0 / 1722.8 / 2641.5 | 1210.9 / 1948.7 / 3027.2 / 4994.8 | 841.3 / 1268.4 / 1874.5 / 2936.2 | 1516.6 / 2389.2 / 3404.4 / 5548.0 | 47.7 / 49.8 / 55.1 / 55.2 |
| crown2 | 879.0 / 1298.1 / 1499.9 / 1599.6 | 1455.1 / 2119.5 / 2524.8 / 2781.9 | 931.8 / 1299.4 / 1583.7 / 1721.5 | 1751.3 / 2531.0 / 2833.3 / 3250.8 | 50.8 / 51.7 / 52.8 / 58.9 |
| crown3 | 955.0 / 1380.6 / 2165.0 / 2359.5 | 1503.3 / 2173.3 / 3874.2 / 4014.1 | 930.1 / 1266.4 / 2127.7 / 2194.4 | 1820.8 / 2625.8 / 4356.0 / 4600.4 | 52.5 / 53.5 / 54.6 / 54.6 |

Split all 288 observations by GIF duration to look at the same
companion PNG and its thread time. Loop p95 gives the distribution
of individual runs' p95 values here. The split uses the measured
outcome and does not establish a cause.

| GIF | Count | GIF elapsed | PNG elapsed | GIF CPU | PNG CPU | Loop p95 | PNG >3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ≤3 s | 249 | 1462.8 / 2394.1 / 2882.3 / 2993.5 | 1210.9 / 2037.0 / 2522.1 / 2682.3 | 703.7 / 1226.2 / 1535.8 / 1687.8 | 831.7 / 1285.8 / 1566.3 / 1714.7 | 4.9 / 8.0 / 10.4 / 12.8 | 0 |
| >3 s | 39 | 3021.7 / 3221.4 / 4576.6 / 5542.6 | 2502.5 / 2870.2 / 4016.1 / 4994.8 | 1435.5 / 1697.9 / 2359.5 / 2641.5 | 1489.7 / 1754.7 / 2273.1 / 2936.2 | 8.5 / 11.0 / 15.5 / 16.1 | 14 |

| Life | Wakes | Delay | Over limits | Rounds over | Largest p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| long0 | 15782 | 1.08 / 8.43 / 17.06 / 130.08 | 223 / 30 / 7 / 1 / 0 | 0 | 14.15 |
| long1 | 16874 | 1.18 / 8.48 / 16.73 / 173.32 | 218 / 47 / 19 / 4 / 0 | 0 | 10.99 |
| long2 | 17767 | 1.11 / 8.78 / 16.85 / 216.01 | 260 / 30 / 11 / 1 / 1 | 1 | 16.10 |
| long3 | 19127 | 1.36 / 9.46 / 18.44 / 96.43 | 328 / 44 / 11 / 0 / 0 | 0 | 11.71 |
| late0 | 16293 | 1.09 / 8.38 / 16.52 / 123.01 | 204 / 39 / 10 / 1 / 0 | 0 | 13.61 |
| late1 | 16701 | 1.17 / 9.19 / 18.72 / 179.41 | 281 / 39 / 15 / 2 / 0 | 0 | 13.21 |
| late2 | 16985 | 1.18 / 8.69 / 16.61 / 102.47 | 228 / 27 / 6 / 1 / 0 | 0 | 11.55 |
| late3 | 18581 | 1.08 / 8.14 / 15.88 / 51.61 | 210 / 31 / 2 / 0 / 0 | 0 | 10.05 |
| crown0 | 16473 | 1.06 / 8.26 / 16.07 / 123.13 | 192 / 31 / 8 / 1 / 0 | 0 | 13.30 |
| crown1 | 18406 | 1.06 / 8.33 / 16.82 / 124.77 | 250 / 35 / 12 / 2 / 0 | 1 | 15.26 |
| crown2 | 18203 | 1.07 / 7.98 / 16.07 / 114.35 | 210 / 31 / 12 / 2 / 0 | 0 | 11.69 |
| crown3 | 19382 | 1.11 / 8.88 / 17.33 / 135.32 | 283 / 44 / 10 / 2 / 0 | 1 | 15.48 |

</details>

#### A passenger at the limit

A separate delivery check uses a living guest. With seed 42 grow at
0.55 through step 3,423. There are four earlier flowers, a guest and
335 units in the bank. Pause accrual at 0.54 for either 2,083 or 2,093
steps. Use these as independent imports, each with a reading of 0.60
at the start of the observed hour. Let the hour decay normally.
Both produce three visible flowers and one journal witness. Neither
host would exceed the limit alone.

| Step | Host | Guest | Combined | First file with motion enabled |
| --- | ---: | ---: | ---: | --- |
| 5,507 | 14,496 | 1,473 | 15,969 | GIF |
| 5,517 | 14,525 | 1,480 | 16,005 | PNG, no movie job |

Repeat each case with motion off. For each pair compare the protected
biological records and the full body after commit. At 20 s take the
scheduled return or request a new ordinary refresh if no GIF was sent.
That second reading incorporates further decay. The final image keys
and complete PNG bytes agree within each pair. A further refresh at
the same instant needs no edit.

### Eight additional private readers

One batch contains eight `/plant` requests 12.5 ms apart for the same
71,472 + 8,260 drawing, beginning when both workers have started.
A and B use two PNGs, with and without wind. **+ GIF** substitutes an
admitted movie for the windy drawing. **+ GIF + PNG** retains the extra
drawing as a waiting job. This is a queue of one, never a third worker.
In each arm with a movie, compare all eight replies byte for byte with
the complete windless PNG. A and B run the older workload, which checks
the PNG signature. Every batch checks the unchanged body and counts all
eight joins or completed cache hits.

**1** uses the shared projection revision. It includes the earlier
24,601-node limit case. **2** repeats the small bloom and uses the
13,995-node bloom as a separate large case. **3** repeats both current
inputs after checking withdrawal at physical thread start. Each series
runs the same A controls again, with 40 batches on each small case and
24 on each large one. Keep these results separate.

All four distribution columns here give **p50 / p95 / p99 / maximum**.
Scheduled measures from due time to entry into the ephemeral defer.
Callback measures from actual entry to the same point. Complete uses
due time to local completion. Each run's separate loop probe contributes
its own actual wakes.

Compare the definitions in Git. Between 1.5 and `78d45bc` the
entire `plant` callback and its three local checks before defer have
identical source. So does `lumenflow_delivery.ack`. In the movie
experiment the inner per-reader function changes only its reply
check. Both sample the clock at the same points around callback entry.
An earlier reader can already be doing other work. Identical
definitions do not control for imports, earlier requests, heap
history, changed callees or the two active workers.

| Input | Mode | n | Scheduled | Callback | Complete | Loop |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| cups · 1 | A | 320 | 8.68 / 44.05 / 57.44 / 71.61 | 0.0138 / 0.1040 / 0.3559 / 0.9587 | 3500.2 / 4514.6 / 4952.4 / 4989.9 | 1.94 / 13.15 / 37.09 / 307.35 |
| cups · 1 | B | 320 | 5.73 / 53.98 / 98.46 / 113.24 | 0.0156 / 0.0851 / 0.4500 / 1.0521 | 3174.8 / 4257.2 / 5160.9 / 5198.4 | 2.05 / 13.26 / 31.14 / 224.34 |
| cups · 1 | + GIF | 320 | 3.83 / 29.54 / 47.53 / 69.89 | 0.0161 / 0.0336 / 0.0989 / 0.4000 | 2558.6 / 3513.8 / 3638.1 / 3675.5 | 1.58 / 12.03 / 28.64 / 240.92 |
| cups · 1 | + GIF + PNG | 320 | 4.93 / 53.86 / 138.47 / 150.63 | 0.0159 / 0.0755 / 0.4354 / 0.7794 | 2532.7 / 3618.6 / 5843.2 / 5876.2 | 1.25 / 9.97 / 24.03 / 266.85 |
| boundary · 1 | A | 192 | 4.44 / 22.96 / 37.74 / 44.19 | 0.0144 / 0.0629 / 0.4089 / 0.9849 | 3556.7 / 4421.4 / 4654.2 / 4666.7 | 2.01 / 13.34 / 34.26 / 309.42 |
| boundary · 1 | B | 192 | 6.00 / 62.14 / 105.68 / 128.57 | 0.0154 / 0.1138 / 0.5087 / 1.4637 | 3232.0 / 4206.9 / 4911.4 / 4923.8 | 2.05 / 12.54 / 31.67 / 307.45 |
| boundary · 1 | + GIF | 192 | 4.64 / 38.08 / 51.06 / 51.36 | 0.0167 / 0.0430 / 0.4073 / 1.4273 | 2725.0 / 3866.7 / 4144.7 / 4157.1 | 1.25 / 10.08 / 23.57 / 212.87 |
| boundary · 1 | + GIF + PNG | 192 | 3.80 / 28.38 / 42.54 / 50.94 | 0.0168 / 0.0629 / 0.2579 / 1.1615 | 2801.2 / 4052.4 / 6632.5 / 6645.1 | 1.50 / 10.38 / 23.58 / 216.01 |
| cups · 2 | A | 320 | 5.41 / 42.50 / 70.58 / 97.60 | 0.0151 / 0.0749 / 0.7201 / 25.0499 | 3471.5 / 4915.0 / 5766.3 / 5803.6 | 1.92 / 12.97 / 34.26 / 420.03 |
| cups · 2 | B | 320 | 4.89 / 45.66 / 107.03 / 119.37 | 0.0166 / 0.0787 / 0.3397 / 0.7460 | 3224.6 / 3856.5 / 5096.9 / 5134.3 | 1.99 / 12.35 / 30.58 / 214.85 |
| cups · 2 | + GIF | 320 | 3.72 / 26.16 / 39.56 / 53.27 | 0.0176 / 0.0884 / 1.6830 / 4.1411 | 2435.9 / 3503.1 / 4928.6 / 4966.0 | 1.54 / 11.45 / 29.15 / 207.02 |
| cups · 2 | + GIF + PNG | 320 | 3.32 / 18.13 / 28.34 / 127.36 | 0.0170 / 0.1516 / 0.3734 / 0.5814 | 2344.5 / 3288.1 / 3554.7 / 3570.0 | 1.15 / 8.95 / 20.60 / 295.67 |
| late · 2 | A | 192 | 4.73 / 22.39 / 48.85 / 49.95 | 0.0159 / 0.0839 / 0.1509 / 0.1514 | 3502.2 / 4211.2 / 4373.5 / 4386.2 | 2.02 / 13.04 / 34.66 / 322.98 |
| late · 2 | B | 192 | 4.24 / 95.67 / 113.13 / 119.68 | 0.0160 / 0.1073 / 0.6137 / 2.0688 | 3117.4 / 4008.2 / 4622.7 / 4635.3 | 1.96 / 12.59 / 30.59 / 207.59 |
| late · 2 | + GIF | 192 | 3.20 / 34.92 / 141.04 / 150.76 | 0.0170 / 0.1556 / 0.8375 / 2.5915 | 2591.2 / 3404.2 / 3982.6 / 3995.1 | 1.19 / 10.70 / 26.79 / 245.15 |
| late · 2 | + GIF + PNG | 192 | 3.54 / 33.65 / 59.34 / 62.55 | 0.0167 / 0.0885 / 0.7859 / 0.7941 | 2768.4 / 3562.8 / 3687.5 / 3700.1 | 1.33 / 9.69 / 23.09 / 255.38 |
| cups · 3 | A | 320 | 4.99 / 42.62 / 63.65 / 80.06 | 0.0148 / 0.0631 / 0.1879 / 0.7792 | 2905.7 / 3762.3 / 4030.6 / 4068.0 | 1.58 / 10.33 / 28.52 / 486.68 |
| cups · 3 | B | 320 | 4.77 / 52.74 / 112.88 / 212.68 | 0.0161 / 0.1384 / 0.6554 / 1.7036 | 2889.7 / 3976.0 / 4609.6 / 4647.1 | 1.79 / 11.22 / 27.65 / 289.18 |
| cups · 3 | + GIF | 320 | 2.98 / 24.08 / 91.22 / 147.40 | 0.0171 / 0.2278 / 3.0846 / 4.5251 | 2301.9 / 3200.0 / 3958.3 / 3996.4 | 1.37 / 9.92 / 25.99 / 230.66 |
| cups · 3 | + GIF + PNG | 320 | 3.23 / 22.74 / 37.94 / 49.88 | 0.0168 / 0.0715 / 0.5759 / 2.0915 | 2221.9 / 3340.7 / 4255.4 / 4293.3 | 1.05 / 8.80 / 21.46 / 296.76 |
| late · 3 | A | 192 | 6.38 / 47.53 / 88.52 / 99.84 | 0.0147 / 0.0926 / 1.2532 / 1.2665 | 3173.5 / 5297.1 / 5641.9 / 5654.3 | 1.90 / 12.25 / 31.14 / 422.77 |
| late · 3 | B | 192 | 6.62 / 109.68 / 291.87 / 320.88 | 0.0161 / 0.1401 / 1.7710 / 3.9672 | 3151.5 / 4380.0 / 4697.2 / 4709.8 | 2.00 / 12.71 / 32.67 / 362.60 |
| late · 3 | + GIF | 192 | 3.50 / 28.88 / 207.94 / 372.29 | 0.0162 / 0.0892 / 0.5393 / 1.0451 | 2583.2 / 4480.1 / 4625.1 / 4637.2 | 1.22 / 10.62 / 27.33 / 379.83 |
| late · 3 | + GIF + PNG | 192 | 2.68 / 20.08 / 30.58 / 31.56 | 0.0160 / 0.0364 / 0.1697 / 0.3514 | 2664.8 / 4109.6 / 4310.6 / 4323.5 | 1.28 / 9.47 / 22.85 / 229.88 |

Without a movie the combined p95 in series 1 rose from 39.02 to
57.95 ms. In series 2 it rose from 34.32 to 51.63 ms. The latter
interval for the paired difference, +1.4 to +65.2 ms, stays above
zero. Both gaps grow when B runs after A. In the 24-run part of
series 2, the B p95 was **95.67 ms**. Its counterpart A came in at
22.39 ms. All eleven B readings of at least 95 ms in this set
came from four batches. Ten were in runs 7, 9 and 20. Keep this failure visible even though the
[separate repeats](#compare-each-ordinary-version-with-itself)
went the other way.

With a movie the scheduled p95s in series 2 were lower than with
the two stills on the same Vesper tree. They ranged from 18.13 to
34.92 ms, missing the 10 ms aim. The slowest defer in that series
was the late bloom alongside **one** PNG. Of 150.76 ms, 148.17
elapsed before entry. Of 672 late requests across all four modes
in series 1, 667 had already missed 10 ms at entry. In series 2
it was 515 of 516. Even entry-to-defer can contain a scheduling
gap. The worst was 25.05 ms in the ordinary Aureole control.

Series 3 adds 2,048 defers across the four modes. The two ordinary
controls give **43.80 ms p95 on A and 64.24 on B**, a change of
+20.44 ms with an interval of +0.3 to +67.1. This time the difference
is larger when B starts first. The longest wait on B is 320.88 ms.
Only four of the 64 B processes account for all 15 of its waits over
100 ms. A has none above 100. Counting misses of 10 ms alone would
hide that difference. A has 184, B 172.

The movie arms in series 3 have scheduled p95s of 20.08 to 28.88 ms.
The largest single wait is now **372.29 ms** on the large bloom with
one PNG. It spends 372.21 ms before entry and 0.0781 ms from entry
to defer. All 555 delays over 10 ms in this series are already late
at entry. Across the three series that holds for **1,737 of 1,743**
delays over 10 ms, out of 6,144 replies.

The highest pooled loop p95 in series 3 is 12.71 ms for two stills
on B. The highest with a movie is 10.62 ms. Individual processes
cross 15 ms p95 in 5 of 64 A trials, 8 of 64 B trials, 5 of 64
trials with an overlapping movie and none of 64 with an additional
PNG queued. A records the longest isolated wake delay at **486.68 ms**.
The movie cases do not show a consistent increase in p95. The upper
end on B without motion warrants investigation in its own right.

<details>
<summary>Ranges, paired contrasts and the slowest requests in each batch</summary>

For the p95 change, resample 2,500 sets of four-run blocks. Each block
retains the eight readers in every run, all four arms and each possible
starting position. Show the middle 95% of the resulting differences in
ms. There are only ten or six independent blocks to sample. These ranges
test sensitivity to the observed blocks. Results on other hardware can
vary.

| Input | From | To | Pairs | p95 Δ ms | Interval ms | Δ % |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| cups · 1 | A | B | 40 | +9.93 | -14.2 … +32.5 | +22.5% |
| cups · 1 | A | + GIF | 40 | -14.51 | -23.5 … -3.7 | -32.9% |
| cups · 1 | B | + GIF | 40 | -24.44 | -49.6 … +2.1 | -45.3% |
| cups · 1 | A | + GIF + PNG | 40 | +9.81 | -15.1 … +80.4 | +22.3% |
| cups · 1 | B | + GIF + PNG | 40 | -0.12 | -37.7 … +72.0 | -0.2% |
| boundary · 1 | A | B | 24 | +39.18 | +7.2 … +73.4 | +170.6% |
| boundary · 1 | A | + GIF | 24 | +15.12 | +2.6 … +28.0 | +65.8% |
| boundary · 1 | B | + GIF | 24 | -24.06 | -52.9 … +0.3 | -38.7% |
| boundary · 1 | A | + GIF + PNG | 24 | +5.42 | -8.5 … +16.7 | +23.6% |
| boundary · 1 | B | + GIF + PNG | 24 | -33.76 | -65.5 … -9.4 | -54.3% |
| cups · 2 | A | B | 40 | +3.16 | -14.7 … +34.6 | +7.4% |
| cups · 2 | A | + GIF | 40 | -16.34 | -32.8 … -1.6 | -38.5% |
| cups · 2 | B | + GIF | 40 | -19.50 | -51.5 … -9.3 | -42.7% |
| cups · 2 | A | + GIF + PNG | 40 | -24.37 | -40.5 … -10.2 | -57.3% |
| cups · 2 | B | + GIF + PNG | 40 | -27.53 | -63.8 … -14.0 | -60.3% |
| late · 2 | A | B | 24 | +73.28 | +6.4 … +85.4 | +327.3% |
| late · 2 | A | + GIF | 24 | +12.52 | -16.5 … +90.9 | +55.9% |
| late · 2 | B | + GIF | 24 | -60.75 | -83.7 … +51.2 | -63.5% |
| late · 2 | A | + GIF + PNG | 24 | +11.26 | -6.7 … +30.7 | +50.3% |
| late · 2 | B | + GIF + PNG | 24 | -62.02 | -76.7 … -7.6 | -64.8% |
| cups · 3 | A | B | 40 | +10.11 | -7.1 … +40.0 | +23.7% |
| cups · 3 | A | + GIF | 40 | -18.54 | -31.8 … +23.5 | -43.5% |
| cups · 3 | B | + GIF | 40 | -28.65 | -51.6 … +16.0 | -54.3% |
| cups · 3 | A | + GIF + PNG | 40 | -19.89 | -29.0 … +2.0 | -46.7% |
| cups · 3 | B | + GIF + PNG | 40 | -30.00 | -48.8 … -9.8 | -56.9% |
| late · 3 | A | B | 24 | +62.15 | +0.4 … +152.6 | +130.8% |
| late · 3 | A | + GIF | 24 | -18.65 | -33.7 … +132.2 | -39.2% |
| late · 3 | B | + GIF | 24 | -80.80 | -93.1 … -13.1 | -73.7% |
| late · 3 | A | + GIF + PNG | 24 | -27.44 | -38.6 … -18.8 | -57.7% |
| late · 3 | B | + GIF + PNG | 24 | -89.60 | -179.2 … -25.9 | -81.7% |

The two observations at defer use a **single timestamp**. Subtract
the callback interval from the scheduled interval for each individual
request, then compute p50 / p95 / p99 / maximum of the time before
callback entry. This includes preparing the local interaction. The
two rounded intervals give at most 0.0001 ms of subtraction error.
Count requests over 10 ms at entry and at defer. For the slowest
scheduled defer in each row, show how much of that specific request
was spent before and inside the callback, respectively. Completion
order can differ. The completion distribution is independent of this
pairing.

| Input | Mode | n | Before entry | Late at entry | Late at defer | Before | Inside |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cups · 1 | A | 320 | 8.64 / 44.04 / 57.34 / 71.59 | 146 | 148 | 71.59 | 0.0139 |
| cups · 1 | B | 320 | 5.73 / 53.63 / 98.04 / 113.14 | 119 | 119 | 113.14 | 0.0991 |
| cups · 1 | + GIF | 320 | 3.81 / 29.53 / 47.51 / 69.78 | 74 | 74 | 69.78 | 0.1046 |
| cups · 1 | + GIF + PNG | 320 | 4.90 / 53.86 / 138.47 / 150.56 | 113 | 114 | 150.56 | 0.0638 |
| boundary · 1 | A | 192 | 4.42 / 22.95 / 37.73 / 44.18 | 48 | 48 | 44.18 | 0.0126 |
| boundary · 1 | B | 192 | 5.98 / 62.14 / 105.25 / 128.55 | 69 | 70 | 128.55 | 0.0214 |
| boundary · 1 | + GIF | 192 | 4.62 / 38.06 / 51.04 / 51.34 | 57 | 57 | 51.34 | 0.0201 |
| boundary · 1 | + GIF + PNG | 192 | 3.79 / 28.38 / 42.53 / 50.83 | 41 | 42 | 50.83 | 0.1060 |
| cups · 2 | A | 320 | 5.33 / 35.20 / 70.57 / 97.58 | 90 | 90 | 97.58 | 0.0177 |
| cups · 2 | B | 320 | 4.87 / 45.60 / 107.02 / 119.35 | 110 | 110 | 119.35 | 0.0157 |
| cups · 2 | + GIF | 320 | 3.70 / 26.14 / 39.54 / 53.25 | 78 | 79 | 53.25 | 0.0202 |
| cups · 2 | + GIF + PNG | 320 | 3.29 / 18.06 / 28.26 / 127.34 | 48 | 48 | 127.34 | 0.0181 |
| late · 2 | A | 192 | 4.70 / 22.39 / 48.78 / 49.93 | 45 | 45 | 49.93 | 0.0188 |
| late · 2 | B | 192 | 4.20 / 95.19 / 113.11 / 119.67 | 61 | 61 | 119.67 | 0.0152 |
| late · 2 | + GIF | 192 | 3.18 / 34.75 / 140.99 / 148.17 | 33 | 33 | 148.17 | 2.5915 |
| late · 2 | + GIF + PNG | 192 | 3.52 / 33.65 / 58.55 / 62.54 | 50 | 50 | 62.54 | 0.0138 |
| cups · 3 | A | 320 | 4.98 / 42.61 / 63.65 / 79.29 | 109 | 109 | 79.29 | 0.7792 |
| cups · 3 | B | 320 | 4.76 / 52.72 / 111.64 / 212.16 | 105 | 105 | 212.16 | 0.5225 |
| cups · 3 | + GIF | 320 | 2.87 / 24.06 / 91.22 / 146.44 | 56 | 56 | 146.44 | 0.9540 |
| cups · 3 | + GIF + PNG | 320 | 3.22 / 22.72 / 37.93 / 49.86 | 63 | 63 | 49.86 | 0.0154 |
| late · 3 | A | 192 | 6.36 / 47.52 / 88.01 / 99.83 | 75 | 75 | 99.83 | 0.0161 |
| late · 3 | B | 192 | 6.61 / 109.68 / 290.10 / 320.86 | 67 | 67 | 320.86 | 0.0188 |
| late · 3 | + GIF | 192 | 3.45 / 28.82 / 207.71 / 372.21 | 45 | 45 | 372.21 | 0.0781 |
| late · 3 | + GIF + PNG | 192 | 2.67 / 20.07 / 30.56 / 31.55 | 35 | 35 | 31.55 | 0.0142 |

The next two tables return to minimum / median / p95 / maximum.
The second counts scheduled requests over each of three thresholds,
then shows batch maxima and the join / cached split.

| Input | Mode | n | Scheduled | Callback | Complete |
| --- | --- | ---: | ---: | ---: | ---: |
| cups · 1 | A | 320 | 0.07 / 8.68 / 44.05 / 71.61 | 0.0011 / 0.0138 / 0.1040 / 0.9587 | 2272.11 / 3500.16 / 4514.63 / 4989.91 |
| cups · 1 | B | 320 | 0.05 / 5.73 / 53.98 / 113.24 | 0.0013 / 0.0156 / 0.0851 / 1.0521 | 2180.27 / 3174.79 / 4257.22 / 5198.35 |
| cups · 1 | + GIF | 320 | 0.08 / 3.83 / 29.54 / 69.89 | 0.0012 / 0.0161 / 0.0336 / 0.4000 | 1397.53 / 2558.64 / 3513.78 / 3675.51 |
| cups · 1 | + GIF + PNG | 320 | 0.12 / 4.93 / 53.86 / 150.63 | 0.0013 / 0.0159 / 0.0755 / 0.7794 | 1423.68 / 2532.70 / 3618.61 / 5876.21 |
| boundary · 1 | A | 192 | 0.09 / 4.44 / 22.96 / 44.19 | 0.0016 / 0.0144 / 0.0629 / 0.9849 | 2557.69 / 3556.69 / 4421.39 / 4666.67 |
| boundary · 1 | B | 192 | 0.15 / 6.00 / 62.14 / 128.57 | 0.0011 / 0.0154 / 0.1138 / 1.4637 | 2017.90 / 3231.96 / 4206.89 / 4923.82 |
| boundary · 1 | + GIF | 192 | 0.08 / 4.64 / 38.08 / 51.36 | 0.0011 / 0.0167 / 0.0430 / 1.4273 | 1491.57 / 2724.97 / 3866.68 / 4157.11 |
| boundary · 1 | + GIF + PNG | 192 | 0.09 / 3.80 / 28.38 / 50.94 | 0.0016 / 0.0168 / 0.0629 / 1.1615 | 2254.70 / 2801.17 / 4052.37 / 6645.13 |
| cups · 2 | A | 320 | 0.10 / 5.41 / 42.50 / 97.60 | 0.0011 / 0.0151 / 0.0749 / 25.0499 | 2331.21 / 3471.55 / 4914.96 / 5803.56 |
| cups · 2 | B | 320 | 0.11 / 4.89 / 45.66 / 119.37 | 0.0016 / 0.0166 / 0.0787 / 0.7460 | 2102.68 / 3224.62 / 3856.52 / 5134.32 |
| cups · 2 | + GIF | 320 | 0.07 / 3.72 / 26.16 / 53.27 | 0.0018 / 0.0176 / 0.0884 / 4.1411 | 1550.99 / 2435.94 / 3503.08 / 4966.02 |
| cups · 2 | + GIF + PNG | 320 | 0.10 / 3.32 / 18.13 / 127.36 | 0.0014 / 0.0170 / 0.1516 / 0.5814 | 1566.05 / 2344.55 / 3288.10 / 3570.02 |
| late · 2 | A | 192 | 0.12 / 4.73 / 22.39 / 49.95 | 0.0017 / 0.0159 / 0.0839 / 0.1514 | 2856.38 / 3502.19 / 4211.17 / 4386.18 |
| late · 2 | B | 192 | 0.06 / 4.24 / 95.67 / 119.68 | 0.0016 / 0.0160 / 0.1073 / 2.0688 | 2177.08 / 3117.36 / 4008.20 / 4635.27 |
| late · 2 | + GIF | 192 | 0.07 / 3.20 / 34.92 / 150.76 | 0.0018 / 0.0170 / 0.1556 / 2.5915 | 1774.92 / 2591.20 / 3404.16 / 3995.14 |
| late · 2 | + GIF + PNG | 192 | 0.15 / 3.54 / 33.65 / 62.55 | 0.0011 / 0.0167 / 0.0885 / 0.7941 | 1614.70 / 2768.37 / 3562.77 / 3700.14 |
| cups · 3 | A | 320 | 0.05 / 4.99 / 42.62 / 80.06 | 0.0013 / 0.0148 / 0.0631 / 0.7792 | 2016.93 / 2905.69 / 3762.28 / 4068.04 |
| cups · 3 | B | 320 | 0.13 / 4.77 / 52.74 / 212.68 | 0.0013 / 0.0161 / 0.1384 / 1.7036 | 1920.46 / 2889.71 / 3976.01 / 4647.11 |
| cups · 3 | + GIF | 320 | 0.14 / 2.98 / 24.08 / 147.40 | 0.0012 / 0.0171 / 0.2278 / 4.5251 | 1527.62 / 2301.88 / 3199.97 / 3996.38 |
| cups · 3 | + GIF + PNG | 320 | 0.07 / 3.23 / 22.74 / 49.88 | 0.0013 / 0.0168 / 0.0715 / 2.0915 | 1360.71 / 2221.95 / 3340.74 / 4293.30 |
| late · 3 | A | 192 | 0.16 / 6.38 / 47.53 / 99.84 | 0.0011 / 0.0147 / 0.0926 / 1.2665 | 2166.10 / 3173.45 / 5297.08 / 5654.32 |
| late · 3 | B | 192 | 0.09 / 6.62 / 109.68 / 320.88 | 0.0011 / 0.0161 / 0.1401 / 3.9672 | 2227.17 / 3151.54 / 4379.97 / 4709.77 |
| late · 3 | + GIF | 192 | 0.06 / 3.50 / 28.88 / 372.29 | 0.0012 / 0.0162 / 0.0892 / 1.0451 | 1775.80 / 2583.24 / 4480.14 / 4637.21 |
| late · 3 | + GIF + PNG | 192 | 0.09 / 2.68 / 20.08 / 31.56 | 0.0016 / 0.0160 / 0.0364 / 0.3514 | 1535.89 / 2664.76 / 4109.59 / 4323.52 |

| Input | Mode | Runs | >10 | >15 | >100 | Run maxima | Shared | Hit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cups · 1 | A | 40 | 148 | 115 | 0 | 2.67 / 25.12 / 57.44 / 71.61 | 320 | 0 |
| cups · 1 | B | 40 | 119 | 86 | 3 | 1.83 / 21.21 / 106.19 / 113.24 | 320 | 0 |
| cups · 1 | + GIF | 40 | 74 | 45 | 0 | 3.67 / 14.31 / 47.53 / 69.89 | 320 | 0 |
| cups · 1 | + GIF + PNG | 40 | 114 | 71 | 8 | 2.77 / 19.91 / 93.79 / 150.63 | 320 | 0 |
| boundary · 1 | A | 24 | 48 | 23 | 0 | 4.68 / 12.54 / 37.74 / 44.19 | 192 | 0 |
| boundary · 1 | B | 24 | 70 | 54 | 2 | 3.47 / 22.25 / 105.68 / 128.57 | 192 | 0 |
| boundary · 1 | + GIF | 24 | 57 | 33 | 0 | 5.12 / 13.39 / 51.06 / 51.36 | 192 | 0 |
| boundary · 1 | + GIF + PNG | 24 | 42 | 27 | 0 | 3.54 / 16.26 / 40.74 / 50.94 | 192 | 0 |
| cups · 2 | A | 40 | 90 | 70 | 0 | 3.03 / 19.65 / 67.82 / 97.60 | 320 | 0 |
| cups · 2 | B | 40 | 110 | 86 | 4 | 3.37 / 25.45 / 64.79 / 119.37 | 320 | 0 |
| cups · 2 | + GIF | 40 | 79 | 47 | 0 | 3.18 / 16.38 / 41.28 / 53.27 | 320 | 0 |
| cups · 2 | + GIF + PNG | 40 | 48 | 23 | 2 | 3.18 / 11.44 / 28.34 / 127.36 | 320 | 0 |
| late · 2 | A | 24 | 45 | 25 | 0 | 3.99 / 14.16 / 34.78 / 49.95 | 192 | 0 |
| late · 2 | B | 24 | 61 | 47 | 8 | 2.89 / 16.26 / 113.13 / 119.68 | 192 | 0 |
| late · 2 | + GIF | 24 | 33 | 23 | 5 | 4.01 / 10.39 / 128.14 / 150.76 | 192 | 0 |
| late · 2 | + GIF + PNG | 24 | 50 | 26 | 0 | 4.24 / 14.07 / 47.42 / 62.55 | 192 | 0 |
| cups · 3 | A | 40 | 109 | 70 | 0 | 3.93 / 16.87 / 48.45 / 80.06 | 320 | 0 |
| cups · 3 | B | 40 | 105 | 80 | 4 | 3.71 / 21.07 / 74.06 / 212.68 | 320 | 0 |
| cups · 3 | + GIF | 40 | 56 | 33 | 3 | 2.68 / 10.39 / 56.21 / 147.40 | 320 | 0 |
| cups · 3 | + GIF + PNG | 40 | 63 | 33 | 0 | 2.85 / 12.16 / 36.30 / 49.88 | 320 | 0 |
| late · 3 | A | 24 | 75 | 57 | 0 | 3.86 / 22.17 / 72.38 / 99.84 | 192 | 0 |
| late · 3 | B | 24 | 67 | 51 | 11 | 5.80 / 20.27 / 214.73 / 320.88 | 192 | 0 |
| late · 3 | + GIF | 24 | 45 | 26 | 8 | 3.54 / 12.71 / 207.94 / 372.29 | 192 | 0 |
| late · 3 | + GIF + PNG | 24 | 35 | 14 | 0 | 3.16 / 14.04 / 30.58 / 31.56 | 192 | 0 |

| Input | Mode | Runs | Wakes | p50 / 95 / 99 / max | Counts | p95 by run | Runs >15 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cups · 1 | A | 40 | 27363 | 1.94 / 13.15 / 37.09 / 307.35 | 1074 / 367 / 177 / 68 / 15 | 7.18 / 12.41 / 18.93 / 24.35 | 8 |
| cups · 1 | B | 40 | 26019 | 2.05 / 13.26 / 31.14 / 224.34 | 998 / 280 / 114 / 30 / 2 | 7.15 / 12.85 / 17.57 / 24.31 | 6 |
| cups · 1 | + GIF | 40 | 23712 | 1.58 / 12.03 / 28.64 / 240.92 | 785 / 223 / 104 / 26 / 2 | 6.74 / 11.59 / 16.90 / 19.56 | 4 |
| cups · 1 | + GIF + PNG | 40 | 41044 | 1.25 / 9.97 / 24.03 / 266.85 | 948 / 273 / 126 / 25 / 5 | 7.09 / 9.60 / 12.84 / 15.87 | 1 |
| boundary · 1 | A | 24 | 16149 | 2.01 / 13.34 / 34.26 / 309.42 | 653 / 197 / 97 / 42 / 15 | 9.80 / 12.72 / 17.33 / 18.08 | 6 |
| boundary · 1 | B | 24 | 15922 | 2.05 / 12.54 / 31.67 / 307.45 | 577 / 172 / 69 / 23 / 2 | 7.81 / 12.05 / 15.66 / 19.90 | 2 |
| boundary · 1 | + GIF | 24 | 19332 | 1.25 / 10.08 / 23.57 / 212.87 | 453 / 129 / 50 / 7 / 1 | 5.95 / 10.15 / 11.93 / 13.94 | 0 |
| boundary · 1 | + GIF + PNG | 24 | 26486 | 1.50 / 10.38 / 23.58 / 216.01 | 642 / 176 / 77 / 22 / 2 | 7.62 / 9.85 / 13.62 / 17.89 | 1 |
| cups · 2 | A | 40 | 27429 | 1.92 / 12.97 / 34.26 / 420.03 | 1036 / 337 / 165 / 73 / 22 | 7.63 / 12.38 / 17.08 / 18.73 | 6 |
| cups · 2 | B | 40 | 26855 | 1.99 / 12.35 / 30.58 / 214.85 | 901 / 276 / 125 / 29 / 3 | 7.12 / 11.96 / 16.54 / 17.53 | 3 |
| cups · 2 | + GIF | 40 | 23933 | 1.54 / 11.45 / 29.15 / 207.02 | 761 / 227 / 112 / 33 / 1 | 6.67 / 10.94 / 17.49 / 20.01 | 3 |
| cups · 2 | + GIF + PNG | 40 | 40345 | 1.15 / 8.95 / 20.60 / 295.67 | 758 / 213 / 98 / 27 / 3 | 6.38 / 8.97 / 11.24 / 11.67 | 0 |
| late · 2 | A | 24 | 16350 | 2.02 / 13.04 / 34.66 / 322.98 | 648 / 203 / 94 / 38 / 7 | 10.51 / 13.33 / 16.49 / 17.26 | 4 |
| late · 2 | B | 24 | 15790 | 1.96 / 12.59 / 30.59 / 207.59 | 573 / 161 / 73 / 18 / 1 | 7.43 / 12.35 / 16.06 / 16.64 | 5 |
| late · 2 | + GIF | 24 | 17567 | 1.19 / 10.70 / 26.79 / 245.15 | 478 / 146 / 62 / 16 / 3 | 7.39 / 10.35 / 14.01 / 15.97 | 1 |
| late · 2 | + GIF + PNG | 24 | 25499 | 1.33 / 9.69 / 23.09 / 255.38 | 545 / 162 / 75 / 21 / 1 | 7.50 / 9.87 / 12.42 / 12.97 | 0 |
| cups · 3 | A | 40 | 26582 | 1.58 / 10.33 / 28.52 / 486.68 | 715 / 254 / 143 / 69 / 9 | 5.70 / 10.28 / 12.79 / 16.26 | 1 |
| cups · 3 | B | 40 | 26359 | 1.79 / 11.22 / 27.65 / 289.18 | 753 / 240 / 105 / 30 / 3 | 5.92 / 10.31 / 15.64 / 16.20 | 3 |
| cups · 3 | + GIF | 40 | 23829 | 1.37 / 9.92 / 25.99 / 230.66 | 596 / 186 / 107 / 35 / 1 | 6.85 / 9.36 / 12.88 / 16.81 | 2 |
| cups · 3 | + GIF + PNG | 40 | 39127 | 1.05 / 8.80 / 21.46 / 296.76 | 723 / 220 / 110 / 26 / 2 | 5.92 / 8.42 / 12.26 / 13.71 | 0 |
| late · 3 | A | 24 | 16080 | 1.90 / 12.25 / 31.14 / 422.77 | 529 / 169 / 95 / 43 / 8 | 7.46 / 10.74 / 18.57 / 18.80 | 4 |
| late · 3 | B | 24 | 15733 | 2.00 / 12.71 / 32.67 / 362.60 | 571 / 182 / 81 / 25 / 3 | 7.90 / 11.87 / 17.17 / 17.73 | 5 |
| late · 3 | + GIF | 24 | 17851 | 1.22 / 10.62 / 27.33 / 379.83 | 460 / 149 / 70 / 19 / 4 | 7.19 / 10.17 / 15.56 / 16.22 | 3 |
| late · 3 | + GIF + PNG | 24 | 25016 | 1.28 / 9.47 / 22.85 / 229.88 | 527 / 164 / 66 / 17 / 2 | 5.74 / 8.96 / 13.68 / 13.72 | 0 |

The two arms without a movie use exactly the same body, two PNG jobs
and reader schedule in the 40-run and 24-run sets. The movie choice
does not enter either control. Combine those two sets **within each
revision only** to compare 64 paired batches. The interval again
resamples four-run blocks. Draw ten from the first set and six from
the second. The last two columns give the number of batches with a
higher B value and the median of the paired differences, for the
batch median and batch maximum respectively.

| B | n | A p95 | B p95 | Δ | Interval | Batch p50 | Batch max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 27dceb9 | 512 | 39.02 | 57.95 | +18.93 | -2.1 … +37.9 | 33 / +0.53 | 36 / +3.05 |
| 48eac92 | 512 | 34.32 | 51.63 | +17.31 | +1.4 … +65.2 | 36 / +1.78 | 34 / +3.84 |
| 78d45bc | 512 | 43.80 | 64.24 | +20.44 | +0.3 … +67.1 | 30 / -0.94 | 35 / +0.85 |

AB means that Aureole ran before Vesper in that batch. The other
two arms can come between them. The 32 pairs in each order illustrate
the sensitivity to scheduling and start position.

| B | Order | Batches | A p95 | B p95 | Δ | Batch p50 | Batch max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 27dceb9 | AB | 32 | 38.70 | 74.57 | +35.88 | 18 / +1.01 | 20 / +6.06 |
| 27dceb9 | BA | 32 | 39.19 | 43.43 | +4.24 | 15 / -0.42 | 16 / +1.06 |
| 48eac92 | AB | 32 | 42.96 | 95.20 | +52.23 | 18 / +1.89 | 17 / +5.93 |
| 48eac92 | BA | 32 | 30.12 | 44.10 | +13.98 | 18 / +1.50 | 17 / +3.28 |
| 78d45bc | AB | 32 | 43.50 | 51.90 | +8.40 | 13 / -0.97 | 16 / -0.89 |
| 78d45bc | BA | 32 | 46.71 | 71.68 | +24.97 | 17 / +0.25 | 19 / +1.31 |

</details>

#### Compare each ordinary version with itself

The two stills have a higher scheduled p95 on Vesper in the first
series. Splitting by start order changes that gap considerably. Test
whether it persists in a separate experiment. Run **only** the two
ordinary arms of the same driver. There is no GIF. Each process paints
both original PNGs, starts eight private readers and measures the same
four clocks. Run each tree twice per block, always in new interpreters.
Use all six orders of AABB exactly once per cycle of six blocks, in a
fixed shuffle. Repeat for eight cycles. No observations from the first
series enter these results.

A1 and A2 are the first and second Aureole processes **within the same
block**, B1 and B2 the corresponding Vesper processes. A and B combine
their two positions. Times are p50 / p95 / p99 / maximum. Count scheduled
readings exceeding each threshold in the last column.

| Run | n | Scheduled | Callback | Complete | >10 / 15 / 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 | 384 | 4.88 / 50.92 / 85.11 / 113.15 | 0.0148 / 0.0530 / 0.2632 / 9.1058 | 3056.7 / 4196.4 / 4360.8 / 4382.5 | 130 / 95 / 2 |
| A2 | 384 | 5.42 / 37.44 / 60.27 / 85.98 | 0.0151 / 0.0636 / 0.3162 / 0.8371 | 3192.0 / 3923.5 / 4743.7 / 4781.3 | 132 / 85 / 0 |
| B1 | 384 | 3.54 / 30.78 / 54.25 / 131.31 | 0.0168 / 0.1241 / 0.9363 / 6.4146 | 2815.5 / 3584.3 / 5548.5 / 5586.0 | 91 / 67 / 1 |
| B2 | 384 | 4.51 / 44.42 / 93.80 / 107.15 | 0.0162 / 0.0380 / 0.3486 / 1.0570 | 2888.7 / 4090.5 / 4898.3 / 4935.7 | 122 / 82 / 2 |
| A | 768 | 5.23 / 43.37 / 80.40 / 113.15 | 0.0149 / 0.0577 / 0.2748 / 9.1058 | 3157.3 / 4158.9 / 4693.9 / 4781.3 | 262 / 180 / 2 |
| B | 768 | 3.79 / 36.05 / 81.19 / 131.31 | 0.0164 / 0.0829 / 0.4384 / 6.4146 | 2853.2 / 3810.3 / 5498.7 / 5586.0 | 213 / 149 / 3 |

On `48eac92` the combined comparison went the other way.
Scheduled p95 fell from 43.37 to 36.05 ms. The interval for the
difference, −22.8 to +7.1 ms, spans zero. Taking the first process
alone favours B by 20.14 ms. Taking the second favours A by 6.98 ms.
Even within a single version the two p95s differ by 13.49 ms on A
and 13.64 ms on B. In the 48 paired blocks the Vesper maximum was
higher 19 times. Its largest single wait was longer, 131.31 against
113.15 ms. Completion also has a heavier far end, 5,586.0 against
4,781.3 ms. These are changing observations on the same machine.
They leave both the 10 ms target and the origin of the long delays
open.

Loop p95 across actual wakes was 11.44 ms on A and 11.22 ms on B.
Six A and seven B processes individually exceeded 15 ms p95. The
longest single wakes were 300.06 and 323.91 ms respectively. None
of those runs involved an animation.

<details>
<summary>Order, paired variation, all ranges and loop wakes</summary>

Each group of eight blocks has one order, with 64 private readings for
each of the four individual process labels. Values are scheduled p95
in ms. Read the small groups as an order check.

| Order | Blocks | A1 | A2 | B1 | B2 | A | B | Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AABB | 8 | 45.56 | 16.41 | 33.49 | 29.32 | 32.18 | 32.05 | -0.13 |
| ABAB | 8 | 80.40 | 59.73 | 18.53 | 22.02 | 76.44 | 20.99 | -55.45 |
| ABBA | 8 | 50.43 | 35.98 | 32.25 | 21.41 | 47.94 | 26.37 | -21.57 |
| BAAB | 8 | 34.93 | 37.81 | 19.26 | 41.67 | 37.13 | 30.61 | -6.52 |
| BABA | 8 | 37.76 | 19.63 | 25.12 | 69.96 | 34.16 | 56.82 | +22.66 |
| BBAA | 8 | 45.51 | 41.26 | 41.01 | 73.55 | 45.51 | 54.25 | +8.74 |

The first two lines below compare a version with itself. For the interval
on the difference of p95s, resample 2,500 sets of 48 complete blocks,
preserving eight per order. The other columns compare values inside
each block. Count later medians, show the median of those signed changes
and repeat for maxima. The last column is the median **absolute**
difference between block maxima. A and B contribute 16 private responses
each per block when their two runs are combined.

| From | To | Δ p95 | Interval | Later p50 | Δ p50 | Later max | Δ max | Abs. Δ max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | A2 | -13.49 | -38.9 … +4.8 | 26 | +1.69 | 28 | +6.93 | 18.67 |
| B1 | B2 | +13.64 | -3.5 … +42.4 | 25 | +0.66 | 28 | +2.23 | 11.25 |
| A1 | B1 | -20.14 | -43.0 … -1.9 | 20 | -0.83 | 24 | -0.48 | 12.75 |
| A2 | B2 | +6.98 | -11.6 … +37.2 | 24 | +0.15 | 21 | -1.11 | 10.10 |
| A | B | -7.32 | -22.8 … +7.1 | 20 | -0.72 | 19 | -1.41 | 16.92 |

| Run | n | Scheduled | Callback | Complete | Joins | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 384 | 0.15 / 4.88 / 50.92 / 113.15 | 0.0011 / 0.0148 / 0.0530 / 9.1058 | 1982.45 / 3056.66 / 4196.40 / 4382.50 | 384 | 0 |
| A2 | 384 | 0.08 / 5.42 / 37.44 / 85.98 | 0.0009 / 0.0151 / 0.0636 / 0.8371 | 2184.97 / 3191.98 / 3923.48 / 4781.26 | 384 | 0 |
| B1 | 384 | 0.05 / 3.54 / 30.78 / 131.31 | 0.0013 / 0.0168 / 0.1241 / 6.4146 | 1680.44 / 2815.52 / 3584.28 / 5586.01 | 384 | 0 |
| B2 | 384 | 0.09 / 4.51 / 44.42 / 107.15 | 0.0012 / 0.0162 / 0.0380 / 1.0570 | 2119.98 / 2888.71 / 4090.47 / 4935.74 | 384 | 0 |
| A | 768 | 0.08 / 5.23 / 43.37 / 113.15 | 0.0009 / 0.0149 / 0.0577 / 9.1058 | 1982.45 / 3157.31 / 4158.93 / 4781.26 | 768 | 0 |
| B | 768 | 0.05 / 3.79 / 36.05 / 131.31 | 0.0012 / 0.0164 / 0.0829 / 6.4146 | 1680.44 / 2853.17 / 3810.31 / 5586.01 | 768 | 0 |

| Run | Batches | Wakes | p50 / 95 / 99 / max | Counts | p95 by batch | Batches >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 48 | 32515 | 1.76 / 11.51 / 31.52 / 294.43 | 1019 / 352 / 167 / 73 / 18 | 6.23 / 10.81 / 16.04 / 16.70 | 5 |
| A2 | 48 | 32191 | 1.82 / 11.37 / 32.94 / 300.06 | 1030 / 365 / 182 / 80 / 15 | 6.51 / 11.60 / 14.84 / 16.74 | 1 |
| B1 | 48 | 31366 | 1.81 / 10.74 / 26.32 / 323.91 | 842 / 265 / 126 / 29 / 2 | 5.60 / 10.57 / 14.53 / 19.47 | 1 |
| B2 | 48 | 31084 | 1.88 / 11.73 / 30.35 / 275.78 | 1000 / 321 / 146 / 26 / 5 | 7.76 / 11.27 / 16.77 / 17.31 | 6 |
| A | 96 | 64706 | 1.79 / 11.44 / 32.14 / 300.06 | 2049 / 717 / 349 / 153 / 33 | 6.23 / 11.10 / 15.60 / 16.74 | 6 |
| B | 96 | 62450 | 1.84 / 11.22 / 28.52 / 323.91 | 1842 / 586 / 272 / 55 / 7 | 5.60 / 10.69 / 16.25 / 19.47 | 7 |

</details>

#### How many blocks account for the longer waits?

Repeat the 48-block experiment unchanged on the last code revision.
This is a fresh comparison of 192 processes with just the two stills.
No allocation or collection probes. Both controls use exactly the same
driver as the ordinary arms in the series containing movies.

| Run | n | Scheduled | Callback | Complete | >10 / 15 / 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 | 384 | 2.73 / 14.43 / 29.82 / 50.96 | 0.0148 / 0.0346 / 0.2112 / 0.4541 | 2595.1 / 3419.4 / 3741.9 / 3779.4 | 41 / 16 / 0 |
| A2 | 384 | 2.76 / 36.16 / 87.89 / 114.96 | 0.0150 / 0.0797 / 0.1672 / 0.2671 | 2517.1 / 3649.1 / 3988.8 / 4005.2 | 68 / 50 / 3 |
| B1 | 384 | 2.86 / 27.44 / 74.05 / 101.58 | 0.0152 / 0.0551 / 0.2376 / 0.9162 | 2347.6 / 3383.7 / 3563.7 / 3601.1 | 73 / 47 / 1 |
| B2 | 384 | 2.81 / 26.96 / 53.33 / 77.10 | 0.0159 / 0.0472 / 0.1784 / 0.3028 | 2304.1 / 3440.9 / 4106.7 / 4143.3 | 69 / 43 / 0 |
| A | 768 | 2.73 / 24.81 / 70.50 / 114.96 | 0.0149 / 0.0499 / 0.1784 / 0.4541 | 2538.2 / 3612.5 / 3963.4 / 4005.2 | 109 / 66 / 3 |
| B | 768 | 2.85 / 27.06 / 61.67 / 101.58 | 0.0156 / 0.0478 / 0.1784 / 0.9162 | 2335.2 / 3404.4 / 4057.3 / 4143.3 | 142 / 90 / 1 |

The new control gives **24.81 → 27.06 ms**, a rise of 2.25 ms
with an interval of −12.5 to +13.8. The two A positions alone
differ by 21.73 ms. B takes 13.01 ms longer in the first position
and 9.20 ms less in the second. Its batch maximum is higher in
31 of 48 blocks. This time the loop p95s are 9.16 → 9.08 ms. Two A
and one B process miss 15 ms p95. The slowest single wake is on A
at 286.43 ms. No callback takes 1 ms from entry to defer in this
particular control.

One pause can delay several readers. For each of the three direct
comparisons and both separate controls (× 2), count individual waits
above each limit as A / B. The block columns count A alone / B alone /
both with at least one such wait. Use 64 matched blocks with eight
readings on each side in the direct rows, 48 blocks with sixteen each
in the repetitions. Keep the two designs and the five runs separate.

| B | n | >10 | >50 | Blocks >50 | >100 | Blocks >100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 27dceb9 | 512 | 196 / 189 | 10 / 30 | 4 / 11 / 1 | 0 / 5 | 0 / 5 / 0 |
| 48eac92 | 512 | 135 / 171 | 11 / 29 | 3 / 13 / 1 | 0 / 12 | 0 / 5 / 0 |
| 78d45bc | 512 | 184 / 172 | 15 / 38 | 4 / 13 / 2 | 0 / 15 | 0 / 4 / 0 |
| 48eac92 × 2 | 768 | 262 / 213 | 30 / 20 | 9 / 9 / 2 | 2 / 3 | 1 / 3 / 0 |
| 78d45bc × 2 | 768 | 109 / 142 | 16 / 14 | 4 / 4 / 2 | 3 / 1 | 1 / 1 / 0 |

**The direct comparisons still show a difference in the tail.**
In the three direct series, only B has waits over 100 ms. Its
5, 12 and 15 waits come from 5, 5 and 4 blocks respectively.
There are also more blocks with waits above 50 ms on B in all
three series. In the repeated controls each side has the same
number of affected blocks above 50 ms, eleven in the first run
and six in the second. Both trees have waits above 100 ms here.
There is no movie running during any of these observations. The
experiments differ in the order and kinds of work between ordinary
trials. This does not isolate a cause or justify discarding the
slower comparisons.

<details>
<summary>Changes, spread, ordering and loop wakeups for the final control</summary>

| From | To | Δ p95 | Interval | Later p50 | Δ p50 | Later max | Δ max | Abs. Δ max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | A2 | +21.73 | +2.7 … +56.1 | 23 | -0.14 | 26 | +0.45 | 6.41 |
| B1 | B2 | -0.48 | -14.5 … +15.5 | 23 | -0.18 | 24 | -0.13 | 10.59 |
| A1 | B1 | +13.01 | +4.0 … +22.7 | 26 | +0.38 | 29 | +1.11 | 6.80 |
| A2 | B2 | -9.20 | -44.3 … +12.8 | 24 | -0.19 | 28 | +2.10 | 7.27 |
| A | B | +2.25 | -12.5 … +13.8 | 24 | +0.10 | 31 | +6.16 | 10.46 |

| Run | n | Scheduled | Callback | Complete | Joins | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 384 | 0.06 / 2.73 / 14.43 / 50.96 | 0.0015 / 0.0148 / 0.0346 / 0.4541 | 1856.50 / 2595.13 / 3419.38 / 3779.45 | 384 | 0 |
| A2 | 384 | 0.06 / 2.76 / 36.16 / 114.96 | 0.0013 / 0.0150 / 0.0797 / 0.2671 | 1764.17 / 2517.09 / 3649.08 / 4005.15 | 384 | 0 |
| B1 | 384 | 0.06 / 2.86 / 27.44 / 101.58 | 0.0016 / 0.0152 / 0.0551 / 0.9162 | 1601.16 / 2347.61 / 3383.69 / 3601.07 | 384 | 0 |
| B2 | 384 | 0.05 / 2.81 / 26.96 / 77.10 | 0.0013 / 0.0159 / 0.0472 / 0.3028 | 1741.44 / 2304.12 / 3440.89 / 4143.33 | 384 | 0 |
| A | 768 | 0.06 / 2.73 / 24.81 / 114.96 | 0.0013 / 0.0149 / 0.0499 / 0.4541 | 1764.17 / 2538.20 / 3612.46 / 4005.15 | 768 | 0 |
| B | 768 | 0.05 / 2.85 / 27.06 / 101.58 | 0.0013 / 0.0156 / 0.0478 / 0.9162 | 1601.16 / 2335.22 / 3404.43 / 4143.33 | 768 | 0 |

| Order | Blocks | A1 | A2 | B1 | B2 | A | B | Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AABB | 8 | 18.17 | 87.89 | 16.55 | 32.01 | 29.82 | 29.31 | -0.51 |
| ABAB | 8 | 7.24 | 48.14 | 23.95 | 12.59 | 24.27 | 22.34 | -1.93 |
| ABBA | 8 | 14.43 | 10.93 | 18.81 | 52.34 | 13.18 | 26.78 | +13.60 |
| BAAB | 8 | 12.16 | 35.85 | 14.65 | 25.06 | 20.49 | 20.37 | -0.11 |
| BABA | 8 | 24.20 | 24.81 | 67.96 | 14.08 | 24.81 | 38.81 | +14.00 |
| BBAA | 8 | 10.86 | 59.60 | 33.55 | 31.75 | 43.02 | 33.55 | -9.47 |

| Run | Batches | Wakes | p50 / 95 / 99 / max | Counts | p95 by batch | Batches >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 48 | 31113 | 1.51 / 9.33 / 25.81 / 235.86 | 684 / 248 / 131 / 66 / 5 | 6.01 / 8.87 / 13.00 / 15.32 | 1 |
| A2 | 48 | 31020 | 1.52 / 8.99 / 23.41 / 286.43 | 662 / 246 / 149 / 65 / 7 | 5.32 / 8.38 / 13.17 / 16.57 | 1 |
| B1 | 48 | 30680 | 1.58 / 9.12 / 20.79 / 156.09 | 563 / 183 / 78 / 20 / 0 | 5.54 / 8.79 / 12.76 / 14.79 | 0 |
| B2 | 48 | 30883 | 1.58 / 9.03 / 22.07 / 145.25 | 576 / 183 / 73 / 11 / 0 | 5.88 / 8.18 / 13.00 / 16.99 | 1 |
| A | 96 | 62133 | 1.51 / 9.16 / 24.68 / 286.43 | 1346 / 494 / 280 / 131 / 12 | 5.32 / 8.68 / 13.07 / 16.57 | 2 |
| B | 96 | 61563 | 1.58 / 9.08 / 21.25 / 156.09 | 1139 / 366 / 151 / 31 / 0 | 5.54 / 8.42 / 13.00 / 16.99 | 1 |

</details>

#### Did cyclic collection overlap a late reader?

A different result from two ordinary processes can concern time
**before** either has entered the callback. Test one possible source
of a shift in that window. Run the existing dual PNG and eight-reader
workload in 96 more fresh processes. Use all 24 orderings of the
following four runs, once each in a fixed shuffle. A and B keep the
usual collector history of their own imports and synthetic growth.
Only in the controls **a** and **b**, collect once through generation 2
after constructing the subject and before preparing its keys. Use the
same collection thresholds throughout. The control moves work outside
the timed interval and changes the state of the heap. It is an experiment
on initial conditions. No production code requests that collection.

Record the original clock calls. Recover the eight individual deadlines
and match both reported delays for each request before intersecting it
with any pauses. The observer adds overhead. Its times are separate
from the uninstrumented comparison. Show p50 / p95 / p99 / maximum in ms.

| Run | n | Scheduled | Callback | Before entry | Complete |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 192 | 3.54 / 36.39 / 72.07 / 100.13 | 0.0157 / 0.0661 / 0.8323 / 6.1880 | 3.52 / 36.37 / 72.06 / 100.12 | 2941.0 / 3897.9 / 4786.6 / 4799.0 |
| B | 192 | 2.71 / 22.38 / 68.64 / 89.23 | 0.0166 / 0.0838 / 0.5458 / 0.9937 | 2.69 / 22.38 / 67.64 / 89.13 | 2564.7 / 3377.8 / 4183.8 / 4196.1 |
| a | 192 | 2.46 / 51.46 / 90.11 / 102.47 | 0.0156 / 0.0988 / 0.6437 / 5.9860 | 2.45 / 51.44 / 90.11 / 102.43 | 2675.2 / 4165.8 / 4422.4 / 4434.9 |
| b | 192 | 3.94 / 32.27 / 201.82 / 213.74 | 0.0172 / 0.1058 / 0.4209 / 1.7565 | 3.89 / 32.25 / 201.80 / 213.72 | 2763.5 / 4571.1 / 5440.8 / 5453.4 |

None of the 96 processes has a generation 2 collection overlapping
those first eight deadlines and defers. Of 25 requests delayed by
over 50 ms, eight waited for entry during at least one shorter
generation's collection of 1 ms or more. All eight belong to the
two groups that had forced a collection before timing. The scheduled
p95s rise from 36.39 to 51.46 ms on A and from 22.38 to 32.27 ms
on B in those controls. Even B's 213.74 ms outlier followed a
preparatory collection. There is no basis here for forcing collections
in production. The reversal between A and B in this diagnostic also
makes it unsafe to use it to predict the original p95 difference.

<details>
<summary>How to read the overlaps and ranges</summary>

Count batches with a generation 2 collection between the first scheduled
request and the last defer. Count those collections and those on the
loop thread. Give minimum / median / maximum full duration in ms. Of
the defers more than 50 ms late, count requests whose pre-entry wait
intersects such a collection at all, then those where the overlap
covers at least half the entire scheduled delay. The last column counts
intersections with **other** cyclic collections lasting at least 1 ms.
The columns may overlap. Several readers can wait through the same
pause. Intersection is timing evidence only.

| Run | Batches | Full | On loop | Duration | >50 | Full overlap | At least half | Other overlap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 0 | 0 | 0 | — | 6 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | — | 3 | 0 | 0 | 0 |
| a | 0 | 0 | 0 | — | 10 | 0 | 0 | 4 |
| b | 0 | 0 | 0 | — | 6 | 0 | 0 | 4 |

The ranges below are minimum / median / p95 / maximum. The last two
columns use one loop p95 per process and count batches with that p95
over 15 ms.

| Run | Scheduled | Before entry | Callback | Complete | Loop p95 | Batches >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 0.08 / 3.54 / 36.39 / 100.13 | 0.05 / 3.52 / 36.37 / 100.12 | 0.0013 / 0.0157 / 0.0661 / 6.1880 | 2280.5 / 2941.0 / 3897.9 / 4799.0 | 7.98 / 9.80 / 13.77 / 13.99 | 0 |
| B | 0.07 / 2.71 / 22.38 / 89.23 | 0.05 / 2.69 / 22.38 / 89.13 | 0.0014 / 0.0166 / 0.0838 / 0.9937 | 2014.2 / 2564.7 / 3377.8 / 4196.1 | 6.87 / 9.57 / 12.82 / 15.98 | 1 |
| a | 0.08 / 2.46 / 51.46 / 102.47 | 0.06 / 2.45 / 51.44 / 102.43 | 0.0013 / 0.0156 / 0.0988 / 5.9860 | 1998.7 / 2675.2 / 4165.8 / 4434.9 | 6.83 / 9.78 / 16.28 / 17.84 | 2 |
| b | 0.08 / 3.94 / 32.27 / 213.74 | 0.06 / 3.89 / 32.25 / 213.72 | 0.0014 / 0.0172 / 0.1058 / 1.7565 | 2030.3 / 2763.5 / 4571.1 / 5453.4 | 7.42 / 10.38 / 17.61 / 20.04 | 2 |

</details>

#### What if the two painters change the order of work?

One remaining difference starts just as the first requests arrive.
Aureole allocates the working plate **after** preparing the anatomy
and ordered marks. The first Vesper implementation allocates it
**before** graph analysis. The latter can pass the actual optical
observer into the same exposure. It also lets layers and marks go
out of scope before focus. [Single-PNG measurements](#checking-allocation-order)
did not settle what happens near the first reader deadlines.

I exchanged the capture plans in a separate experiment. Keep all
imports, biological inputs, words, other drawing stages and callback
code from the tree before the slash. Take the capture plan after the
slash. **A / 1.5** and **B / 1.6** are the native pair for this probe.
A is the Aureole merge and B is `78d45bc`. Check the two plans against
their original source and check both resulting PNG digests against
the earlier dual render, with and without wind. None of these trials
uses an animation.

Each block runs all four combinations in four fresh interpreters. Run
all 24 permutations once per cycle, four cycles with a fixed shuffle.
This yields 96 processes and 768 reader timings per cell. Keep this
instrumented experiment separate from the direct measurements. The
first table gives p50 / p95 / p99 / maximum in milliseconds.

| Code / plan | n | Scheduled | Before entry | Callback | Complete |
| --- | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 768 | 7.07 / 44.88 / 99.05 / 179.98 | 7.05 / 44.86 / 99.05 / 179.89 | 0.0150 / 0.1037 / 0.2658 / 1.0742 | 2982.7 / 3954.8 / 4208.2 / 4283.7 |
| A / 1.6 | 768 | 4.71 / 30.59 / 68.35 / 107.43 | 4.68 / 30.57 / 68.34 / 107.21 | 0.0155 / 0.0762 / 0.4022 / 1.9677 | 3053.9 / 4096.0 / 5179.1 / 5266.4 |
| B / 1.5 | 768 | 5.00 / 44.24 / 90.58 / 185.64 | 4.99 / 44.22 / 89.78 / 185.32 | 0.0159 / 0.0800 / 0.8006 / 1.6590 | 2877.1 / 3670.8 / 4202.1 / 4252.2 |
| B / 1.6 | 768 | 3.55 / 35.51 / 124.06 / 171.60 | 3.51 / 35.26 / 119.98 / 171.58 | 0.0160 / 0.0744 / 0.3086 / 16.8337 | 2742.1 / 3733.6 / 4531.2 / 4583.0 |

Switching from the later to the earlier plate on **the same tree**
moves the observed p95 by **−14.29 ms** on A and **−8.74 ms** on B.
The respective intervals are −25.4 to +1.8 and −24.9 to +17.3.
Every earlier allocation overlaps the time between the first planned
request and the last defer. No later allocation does. All 92 waits
over 50 ms intersect graph analysis before entry. The panel and alt
text start after all eight defers in **every** process. Rendering the
words cannot directly account for these waits.

The two original plans here give 44.88 ms on A and 35.51 ms on B.
The direction reverses in cycle three alone. B's p99 is higher at
124.06 versus 99.05 ms. In block 68 one call on B spends **16.8337 ms**
between entry and defer after waiting 114.14 ms to enter. The two
allocations finished within 45 ms on that clock. This is a separate
trace with extra probes. It does not cancel the higher scheduled p95s
in the three direct comparisons. There is no consistent evidence that
moving the plate back would remove the delays. Keep the shared exposure
and report the spread, including the remaining risk under dual PNG load.

<details>
<summary>Paired effects, independent clock readings and four complete cycles</summary>

A positive p95 change means a longer wait from scheduled time to defer.
Resample whole groups of four consecutive blocks with replacement,
2,500 times. Keep all four arms and all eight requests in each process.
The interval uses the central 95% of the resulting differences. Per
batch, compare the two medians and the two maxima. Show the number
of increases out of 96 and the median change in ms.

| From | To | p95 Δ | Interval | Batch p50 | Batch max |
| --- | --- | ---: | ---: | ---: | ---: |
| A / 1.5 | B / 1.6 | -9.37 | -23.7 … +21.7 | 30 / -1.68 | 31 / -6.69 |
| A / 1.5 | A / 1.6 | -14.29 | -25.4 … +1.8 | 37 / -0.90 | 44 / -2.20 |
| B / 1.5 | B / 1.6 | -8.74 | -24.9 … +17.3 | 39 / -1.01 | 40 / -3.88 |
| A / 1.5 | B / 1.5 | -0.63 | -11.3 … +15.2 | 43 / -1.13 | 38 / -3.55 |
| A / 1.6 | B / 1.6 | +4.92 | -5.7 … +26.4 | 37 / -0.70 | 31 / -7.12 |

For each phase, count batches in which it started before the last defer.
The second value is the median first start relative to the first
scheduled reader. A negative start is possible because the two painters
have met at their barrier before scheduling the readers. The last column
gives the range, median and p95 of the absolute offset to the last defer,
in minimum / median / p95 / maximum order.

| Code / plan | Plate | Graph | Raster | Focus | Panel | Alt | Last defer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 0 / 1730.44 | 96 / 3.97 | 0 / 1766.05 | 0 / 2797.12 | 0 / 654.35 | 0 / 655.44 | 89.49 / 107.12 / 160.00 / 267.48 |
| A / 1.6 | 96 / 3.61 | 96 / 15.10 | 0 / 1891.68 | 0 / 2910.38 | 0 / 659.81 | 0 / 660.15 | 88.27 / 110.63 / 157.31 / 194.93 |
| B / 1.5 | 0 / 1637.72 | 96 / 0.69 | 0 / 1677.97 | 0 / 2750.89 | 0 / 644.56 | 0 / 644.86 | 87.63 / 94.75 / 148.55 / 260.06 |
| B / 1.6 | 96 / 0.58 | 96 / 10.13 | 0 / 1626.04 | 0 / 2617.54 | 0 / 636.61 | 0 / 637.43 | 87.59 / 91.55 / 148.21 / 234.51 |

The two painters allocate one working plate each. Count starts before
the reference epoch and allocations overlapping the interval from the
epoch until the last defer. The CPU column counts only time on the
allocating thread.

| Code / plan | n | Start <0 | Overlap | Wall | CPU |
| --- | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 192 | 0 | 0 | 4.19 / 35.61 / 63.20 / 116.16 | 3.23 / 33.66 / 58.85 / 105.85 |
| A / 1.6 | 192 | 53 | 192 | 4.30 / 14.52 / 38.68 / 58.96 | 3.41 / 8.17 / 22.40 / 43.25 |
| B / 1.5 | 192 | 0 | 0 | 3.19 / 36.78 / 81.34 / 116.28 | 3.13 / 35.00 / 77.43 / 110.21 |
| B / 1.6 | 192 | 50 | 192 | 3.75 / 13.75 / 53.40 / 191.23 | 3.23 / 9.04 / 33.70 / 95.31 |

Count delays longer than 10, 100 and 50 ms respectively. Only among
the last group, count requests that waited for entry during some
part of each named span or a generation 2 collection. Spans can occur
together. A function can be waiting throughout part of its interval.
A phase that starts later cannot account directly for a delay that
has already ended.

| Code / plan | >10 | >100 | >50 | Plate | Graph | Raster | Panel | Alt | Full GC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 288 | 7 | 27 | 0 | 27 | 0 | 0 | 0 | 0 |
| A / 1.6 | 205 | 1 | 13 | 0 | 13 | 0 | 0 | 0 | 0 |
| B / 1.5 | 269 | 7 | 29 | 0 | 29 | 0 | 0 | 0 | 0 |
| B / 1.6 | 184 | 14 | 23 | 12 | 23 | 0 | 0 | 0 | 0 |

Zoom in on scheduled waits above 100 ms. Count the affected runs,
individual requests and requests already over that threshold at entry.
Within this subset check for overlap before entry with allocation and
with a recorded generation 0 or 1 collection lasting at least 1 ms.
On loop is the subset with such a collection on the loop thread itself.
The final column counts callbacks over 10 ms **after** entry among
all 768 requests in the row.

| Code / plan | Runs | >100 | At entry | Plate | GC 0/1 | On loop | All callbacks >10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 4 | 7 | 7 | 0 | 2 | 1 | 0 |
| A / 1.6 | 1 | 1 | 1 | 0 | 1 | 1 | 0 |
| B / 1.5 | 5 | 7 | 7 | 0 | 6 | 6 | 0 |
| B / 1.6 | 4 | 14 | 14 | 9 | 14 | 6 | 1 |

All 29 waits above 100 ms are that long before entry. On native B
there are 14 such requests in **four** processes. All 14 overlap
a shorter generation's collection and nine also overlap an allocation.
On native A there are seven requests in four processes, two overlapping
such a collection. In B's block 60 a plate spans roughly 170 ms,
but the allocating thread consumes only 26 ms of CPU during that span.
The other painter has already started graph analysis and a collection
spans 35.56 to 169.47 ms. An overlap is no proof of which thread
held the interpreter lock or when the host ran it. The smallest
generations as well as the longest collections deserve attention when
reproducing the delays.

| Code / plan | Cycle | Scheduled | Max per run | >50 |
| --- | ---: | ---: | ---: | ---: |
| A / 1.5 | 1 | 0.08 / 7.05 / 28.74 / 72.50 | 3.84 / 23.10 / 50.56 / 72.50 | 2 |
| A / 1.5 | 2 | 0.15 / 7.35 / 59.89 / 111.38 | 8.06 / 22.95 / 88.33 / 111.38 | 11 |
| A / 1.5 | 3 | 0.21 / 7.73 / 46.94 / 179.98 | 5.46 / 20.90 / 67.09 / 179.98 | 7 |
| A / 1.5 | 4 | 0.10 / 6.07 / 48.10 / 138.15 | 10.30 / 22.21 / 115.32 / 138.15 | 7 |
| A / 1.6 | 1 | 0.12 / 5.01 / 29.51 / 48.31 | 8.12 / 25.97 / 43.96 / 48.31 | 0 |
| A / 1.6 | 2 | 0.20 / 5.36 / 28.66 / 96.72 | 7.06 / 21.13 / 53.87 / 96.72 | 6 |
| A / 1.6 | 3 | 0.06 / 4.36 / 38.50 / 107.43 | 9.68 / 23.28 / 82.11 / 107.43 | 6 |
| A / 1.6 | 4 | 0.11 / 4.14 / 30.50 / 77.52 | 8.49 / 25.24 / 43.92 / 77.52 | 1 |
| B / 1.5 | 1 | 0.13 / 4.96 / 35.21 / 161.03 | 2.54 / 17.50 / 56.93 / 161.03 | 4 |
| B / 1.5 | 2 | 0.09 / 6.38 / 47.58 / 185.64 | 3.83 / 33.42 / 82.68 / 185.64 | 7 |
| B / 1.5 | 3 | 0.10 / 5.11 / 44.24 / 112.73 | 7.34 / 16.60 / 61.05 / 112.73 | 6 |
| B / 1.5 | 4 | 0.15 / 4.23 / 53.54 / 136.82 | 3.22 / 18.20 / 100.54 / 136.82 | 12 |
| B / 1.6 | 1 | 0.09 / 3.04 / 18.66 / 60.71 | 3.98 / 12.65 / 40.38 / 60.71 | 1 |
| B / 1.6 | 2 | 0.08 / 4.02 / 36.20 / 124.06 | 3.98 / 13.43 / 60.65 / 124.06 | 5 |
| B / 1.6 | 3 | 0.07 / 4.54 / 94.34 / 141.70 | 5.83 / 15.16 / 130.97 / 141.70 | 12 |
| B / 1.6 | 4 | 0.08 / 2.92 / 37.20 / 171.60 | 2.94 / 13.43 / 56.91 / 171.60 | 5 |

| Code / plan | Scheduled | Before entry | Callback | Complete |
| --- | ---: | ---: | ---: | ---: |
| A / 1.5 | 0.08 / 7.07 / 44.88 / 179.98 | 0.06 / 7.05 / 44.86 / 179.89 | 0.0011 / 0.0150 / 0.1037 / 1.0742 | 1871.7 / 2982.7 / 3954.8 / 4283.7 |
| A / 1.6 | 0.06 / 4.71 / 30.59 / 107.43 | 0.04 / 4.68 / 30.57 / 107.21 | 0.0013 / 0.0155 / 0.0762 / 1.9677 | 1793.4 / 3053.9 / 4096.0 / 5266.4 |
| B / 1.5 | 0.09 / 5.00 / 44.24 / 185.64 | 0.06 / 4.99 / 44.22 / 185.32 | 0.0011 / 0.0159 / 0.0800 / 1.6590 | 1853.1 / 2877.1 / 3670.8 / 4252.2 |
| B / 1.6 | 0.07 / 3.55 / 35.51 / 171.60 | 0.05 / 3.51 / 35.26 / 171.58 | 0.0011 / 0.0160 / 0.0744 / 16.8337 | 1897.8 / 2742.1 / 3733.6 / 4583.0 |

| Code / plan | Wakes | p50 / 95 / 99 / max | Counts | p95 per run | Runs >15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A / 1.5 | 64798 | 1.67 / 10.39 / 28.55 / 387.99 | 1726 / 618 / 337 / 160 / 28 | 5.92 / 10.25 / 14.14 / 15.46 | 3 |
| A / 1.6 | 63600 | 1.86 / 11.38 / 29.47 / 412.84 | 1902 / 624 / 313 / 140 / 20 | 5.87 / 11.01 / 15.02 / 19.02 | 6 |
| B / 1.5 | 64811 | 1.71 / 10.86 / 28.02 / 268.67 | 1825 / 582 / 254 / 54 / 6 | 6.49 / 10.57 / 14.96 / 16.53 | 4 |
| B / 1.6 | 62777 | 1.78 / 10.82 / 26.79 / 252.24 | 1729 / 528 / 227 / 52 / 2 | 6.15 / 10.32 / 15.50 / 19.47 | 6 |

</details>

## Delivery, failure and recovery

The [event exercise](../bench/vesper_events.py) starts at a real one-hour
edge in a temporary database. It confirms the journal count, tick and
final static fingerprint for every affected guild. Use real media, local
edit responses and a controlled wall and monotonic clock for the display
interval only. Elapsed time, SQLite work, worker contention and loop
latency are real. Advance past the 20 s display interval without sleeping.
Opening and recovery times therefore exclude the intended dwell.

* **Growth and bloom** measure the ordinary two edits separately from
  unchanged presentations. Start a shoot from seed 42. For the flower
  begin with the same seed at 335 healthy steps.
* **Plus 16** preserves the entire established 16-guild population.
  Start one separate bloom, add eight competing stills once its renderer
  starts and eight more as its own PNG becomes due. This is a different
  population timing from the steady three-round comparison.
* **Burst** stages 16 qualifying first extensions. Start the remaining
  15 as soon as the first worker signals. Windows means the cumulative
  local admissions. Peak is the simultaneous count. Attempts count jobs
  that reached the movie worker. Omitted counts the other eligible edges,
  even if a temporary window was granted. GIF and PNG count edits applied
  by the mock remote, including when its answer never arrives.
* **Failures** lose a response, fail in the encoder, cancel the worker
  after receipt by the remote, shut down during that wait or restart
  during display. Check for no pending window, return handle, retry,
  stranded update or animation job after recovery.

| Load | n | Edges | Windows | Peak | Attempts | Omitted | GIF edits | PNG edits | Peak pending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Growth | 24 | 24 | 24 | 1 | 24 | 0 | 24 | 24 | 1 |
| Bloom | 24 | 24 | 24 | 1 | 24 | 0 | 24 | 24 | 1 |
| Plus 16 | 12 | 12 | 12 | 1 | 12 | 0 | 12 | 204 | 3 |
| Burst | 12 | 192 | 12 | 1 | 12 | 180 | 12 | 192 | 3 |
| Lost ack | 8 | 8 | 8 | 1 | 8 | 0 | 8 | 8 | 1 |
| Encoder | 8 | 8 | 8 | 1 | 8 | 0 | 0 | 8 | 1 |
| Cancelled | 8 | 8 | 8 | 1 | 8 | 0 | 8 | 8 | 1 |
| Shutdown | 8 | 8 | 8 | 1 | 8 | 0 | 8 | 8 | 1 |
| Restart | 8 | 8 | 8 | 1 | 8 | 0 | 8 | 8 | 1 |

Across **112 runs** the writer confirms **292** qualifying events.
The workers make 112 attempts. The mock records **104 GIF edits**
and **484 PNG edits** after setup. Eight injected encoder errors
produce only PNGs. In the 32 other failure and restart trials the
remote accepts exactly one GIF each. All 40 finish with the current
PNG and a confirmed receipt. No trial replays a GIF.

Twelve groups of 16 simultaneous extensions give 192 journal entries.
**180** optional movies are omitted, 12 run and all 192 stills arrive.
Each group has at most three distinct image jobs pending. The 192
writer calls take 13.16 ms at the median and up to 455.84 ms in this
contention test. The complete candidate check takes 12.15 µs at
the median here, where the busy case can exit early. With just
one growth or bloom it takes 139.78 or 195.80 µs respectively.

With one extra bloom competing with the 16 stills, the restored
image reaches the mock a median **2.59 s** after the due time,
up to **3.49 s**. Eight ordinary requests enter the FIFO before it.
The 20 s timer schedules a return. It cannot guarantee the time of
the edit. In isolation those medians are 97.3 ms for growth and
290.4 ms for bloom. The highest pooled loop p95 across these nine
scenarios is 5.39 ms, the highest per run 6.30 ms. One wake reaches
125.97 ms.

Times below give one observation per invocation for the draws. The last
two columns give one observation per run. Restored edit starts at expiry
and ends at local replacement for the affected guild. An em dash means
there is no separate scheduled return. Overall completion includes the
reopen of the temporary database where applicable.

| Load | n | GIF attempt | PNG per draw | To restored edit | To end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Growth | 24 | 286.8 / 390.2 / 613.0 / 628.7 | 72.6 / 93.8 / 158.6 / 244.2 | 75.8 / 97.3 / 166.2 / 257.8 | 373.8 / 492.7 / 766.2 / 795.5 |
| Bloom | 24 | 390.4 / 533.1 / 743.9 / 760.6 | 189.7 / 283.1 / 470.7 / 489.5 | 193.7 / 290.4 / 476.5 / 495.9 | 631.7 / 941.1 / 1092.5 / 1122.6 |
| Plus 16 | 12 | 607.3 / 746.3 / 1409.5 | 115.0 / 425.6 / 834.7 / 1205.7 | 1939.0 / 2590.6 / 3493.2 | 3409.0 / 4577.9 / 5457.2 |
| Burst | 12 | 419.6 / 547.8 / 975.6 | 69.5 / 149.8 / 248.0 / 346.6 | 73.5 / 120.8 / 162.9 | 1375.9 / 1665.2 / 2313.4 |
| Lost ack | 8 | 318.0 / 438.8 / 691.2 | 84.3 / 116.9 / 169.5 | — | 427.2 / 608.5 / 843.8 |
| Encoder | 8 | 210.3 / 338.0 / 470.5 | 80.7 / 114.6 / 160.4 | — | 301.3 / 478.6 / 609.7 |
| Cancelled | 8 | 321.6 / 388.7 / 497.0 | 85.5 / 95.1 / 174.2 | — | 445.3 / 541.8 / 615.1 |
| Shutdown | 8 | 286.9 / 399.9 / 518.1 | 75.9 / 105.1 / 150.0 | — | 389.0 / 554.6 / 691.6 |
| Restart | 8 | 310.0 / 387.6 / 508.5 | 80.5 / 84.8 / 180.1 | — | 424.1 / 519.2 / 709.8 |

| Load | n | Wakes | p50 / 95 / 99 / max | Counts | p95 by run | Runs >15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Growth | 24 | 7496 | 0.21 / 3.04 / 6.37 / 80.37 | 11 / 3 / 1 / 0 / 0 | 1.91 / 2.67 / 4.95 / 5.00 | 0 |
| Bloom | 24 | 10899 | 0.33 / 3.95 / 8.21 / 92.88 | 29 / 11 / 5 / 0 / 0 | 2.73 / 3.95 / 5.21 / 5.82 | 0 |
| Plus 16 | 12 | 21748 | 0.65 / 5.39 / 10.66 / 125.97 | 77 / 13 / 4 / 1 / 0 | 4.26 / 5.37 / 6.30 | 0 |
| Burst | 12 | 9834 | 0.39 / 4.42 / 8.26 / 56.57 | 22 / 8 / 3 / 0 / 0 | 3.06 / 4.16 / 5.82 | 0 |
| Lost ack | 8 | 2728 | 0.24 / 3.48 / 7.16 / 28.04 | 3 / 0 / 0 / 0 / 0 | 2.30 / 3.20 / 4.48 | 0 |
| Encoder | 8 | 2374 | 0.21 / 2.76 / 5.88 / 12.52 | 0 / 0 / 0 / 0 / 0 | 2.15 / 2.78 / 3.56 | 0 |
| Cancelled | 8 | 2466 | 0.23 / 3.18 / 6.10 / 37.13 | 2 / 1 / 0 / 0 / 0 | 2.81 / 3.21 / 3.62 | 0 |
| Shutdown | 8 | 2506 | 0.23 / 3.06 / 6.77 / 16.01 | 1 / 0 / 0 / 0 / 0 | 2.52 / 2.94 / 3.86 | 0 |
| Restart | 8 | 2506 | 0.22 / 2.93 / 6.32 / 43.76 | 3 / 1 / 0 / 0 / 0 | 2.43 / 2.92 / 4.12 | 0 |

<details>
<summary>Event proof, candidate work, local transport and return</summary>

Each cell starts with the number of calls, then their time distribution.
Classification runs inside the writer. Query to return starts at the
post-commit journal SELECT and ends as the writer returns. It includes
the read of the witness. Consideration and revalidation can include
tip checks. A local edit records the time to receive and inspect the
attachment, before any simulated response loss. These spans overlap.

| Stage | Unit | Growth | Bloom | Plus 16 | Burst |
| --- | --- | ---: | ---: | ---: | ---: |
| Classify | µs | 24 · 3.41 / 4.68 / 6.31 / 7.99 | 24 · 10.26 / 12.69 / 14.72 / 15.67 | 12 · 9.72 / 12.05 / 131.47 | 192 · 1.14 / 3.96 / 7.56 / 125.74 |
| Query to return | µs | 24 · 12.95 / 18.40 / 99.20 / 110.60 | 24 · 21.89 / 37.63 / 92.62 / 815.20 | 12 · 24.30 / 40.95 / 504.64 | 192 · 15.96 / 43.77 / 2764.09 / 7150.32 |
| Writer incl. query | ms | 24 · 1.26 / 1.98 / 4.47 / 7.70 | 24 · 14.78 / 22.79 / 38.93 / 88.07 | 12 · 14.05 / 19.95 / 26.01 | 192 · 1.54 / 13.16 / 199.68 / 455.84 |
| Consider | µs | 24 · 98.09 / 139.78 / 446.67 / 797.60 | 24 · 167.79 / 195.80 / 493.31 / 3816.76 | 12 · 175.75 / 201.40 / 589.37 | 192 · 2.81 / 12.15 / 168.81 / 989.98 |
| Revalidate | µs | 168 · 29.20 / 84.67 / 393.61 / 11494.63 | 168 · 38.36 / 123.68 / 385.93 / 1296.58 | 84 · 38.15 / 142.78 / 527.26 / 954.51 | 84 · 26.24 / 109.09 / 423.92 / 553.53 |
| Visible tips | µs | 216 · 0.88 / 2.17 / 4.00 / 51.20 | 216 · 9.85 / 21.27 / 77.85 / 2419.66 | 108 · 10.53 / 24.97 / 119.24 / 288.55 | 108 · 1.13 / 2.74 / 5.70 / 178.39 |
| GIF attempt | ms | 24 · 286.78 / 390.16 / 612.99 / 628.70 | 24 · 390.40 / 533.08 / 743.85 / 760.58 | 12 · 607.26 / 746.25 / 1409.49 | 12 · 419.56 / 547.76 / 975.63 |
| Mock edit | µs | 48 · 32.10 / 64.15 / 539.00 / 1671.40 | 48 · 35.30 / 82.25 / 238.80 / 543.00 | 216 · 23.30 / 32.35 / 261.60 / 2418.80 | 204 · 22.70 / 34.30 / 145.50 / 595.60 |
| Paint PNG | ms | 24 · 72.62 / 93.85 / 158.58 / 244.15 | 24 · 189.74 / 283.13 / 470.75 / 489.52 | 204 · 115.00 / 425.59 / 834.73 / 1205.74 | 192 · 69.50 / 149.76 / 248.02 / 346.61 |

First step, time to the motion signal or the group of competitors,
first drain and end are cumulative from entry. On shutdown the first
drain ends at the blocked remote. Reopening measures just a new connection
and client setup. Recovery drain includes every ordinary job scheduled
with the return. The mock endpoint has no real network time.

| Load | n | First step | To worker signal or burst | First drain | To end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Growth | 24 | 3.99 / 6.77 / 14.78 / 15.69 | 5.68 / 7.82 / 17.40 / 18.08 | 296.4 / 404.8 / 626.9 / 658.7 | 373.8 / 492.7 / 766.2 / 795.5 |
| Bloom | 24 | 18.55 / 28.23 / 44.88 / 92.31 | 19.56 / 29.75 / 45.50 / 93.82 | 432.6 / 572.2 / 795.3 / 799.8 | 631.7 / 941.1 / 1092.5 / 1122.6 |
| Plus 16 | 12 | 16.57 / 24.78 / 32.67 | 17.28 / 25.63 / 33.72 | 1423.5 / 1876.8 / 2553.7 | 3409.0 / 4577.9 / 5457.2 |
| Burst | 12 | 4.44 / 8.85 / 23.66 | 155.08 / 344.47 / 783.28 | 1251.4 / 1563.3 / 2175.7 | 1375.9 / 1665.2 / 2313.4 |
| Lost ack | 8 | 6.01 / 6.90 / 13.18 | 6.86 / 8.10 / 15.19 | 427.2 / 608.5 / 843.8 | 427.2 / 608.5 / 843.8 |
| Encoder | 8 | 3.65 / 7.88 / 18.90 | 4.20 / 9.78 / 21.36 | 301.3 / 478.6 / 609.7 | 301.3 / 478.6 / 609.7 |
| Cancelled | 8 | 5.08 / 6.87 / 13.81 | 6.14 / 7.67 / 14.84 | 445.3 / 541.8 / 615.1 | 445.3 / 541.8 / 615.1 |
| Shutdown | 8 | 4.85 / 5.50 / 12.41 | 5.94 / 6.35 / 13.36 | 299.1 / 412.0 / 526.5 | 389.0 / 554.6 / 691.6 |
| Restart | 8 | 4.17 / 8.34 / 15.49 | 4.66 / 10.12 / 18.24 | 325.6 / 404.4 / 542.2 | 424.1 / 519.2 / 709.8 |

| Load | n | Reopen | To restored edit | Recovery drain | To end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Growth | 24 | — | 75.8 / 97.3 / 166.2 / 257.8 | 77.1 / 98.5 / 171.3 / 260.7 | 373.8 / 492.7 / 766.2 / 795.5 |
| Bloom | 24 | — | 193.7 / 290.4 / 476.5 / 495.9 | 194.8 / 292.1 / 478.3 / 497.1 | 631.7 / 941.1 / 1092.5 / 1122.6 |
| Plus 16 | 12 | — | 1939.0 / 2590.6 / 3493.2 | 1942.1 / 2707.2 / 3495.9 | 3409.0 / 4577.9 / 5457.2 |
| Burst | 12 | — | 73.5 / 120.8 / 162.9 | 75.2 / 123.1 / 166.2 | 1375.9 / 1665.2 / 2313.4 |
| Lost ack | 8 | — | — | — | 427.2 / 608.5 / 843.8 |
| Encoder | 8 | — | — | — | 301.3 / 478.6 / 609.7 |
| Cancelled | 8 | — | — | — | 445.3 / 541.8 / 615.1 |
| Shutdown | 8 | 4.13 / 5.12 / 9.78 | — | — | 389.0 / 554.6 / 691.6 |
| Restart | 8 | 3.57 / 5.05 / 10.39 | — | — | 424.1 / 519.2 / 709.8 |

</details>

<details>
<summary>How much work can one synchronous recheck do?</summary>

The drawing used to check a window includes root spread. The ordinary
reader decays all stored voice weights, including those below the floor.
Measure this synchronous work separately on a confirmed first shoot.
Change only the length of a synthetic in-memory map after display.
The first series has no qualifying weights. The second keeps exactly
six. Every ordinary read must still describe the identical image.
Within each group take 32 alternating pairs, 16 in either order. Check
that neither map, body, window nor receipt changes, then require a normal
PNG return. The mock clock stays fixed during each sweep.

The two distributions are for the ordinary drawing input and the complete
window check including that input. Δ is the median paired difference in
ms. Count rechecks lasting over 15 ms and valid results separately. These
are synchronous call times, distinct from scheduled loop wakeups. The
largest maps are synthetic stress cases. They say nothing about the size
of any community.

| Counted | Stored | Ordinary | Recheck | Δ ms | >15 ms | Valid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0.005 / 0.005 / 0.020 / 0.033 | 0.011 / 0.012 / 0.026 / 0.328 | +0.007 | 0 | 32 |
| 0 | 16 | 0.010 / 0.011 / 0.013 / 0.020 | 0.016 / 0.017 / 0.039 / 0.221 | +0.006 | 0 | 32 |
| 0 | 128 | 0.049 / 0.050 / 0.151 / 0.212 | 0.055 / 0.057 / 0.222 / 0.390 | +0.007 | 0 | 32 |
| 0 | 512 | 0.178 / 0.182 / 0.484 / 0.535 | 0.186 / 0.207 / 0.660 / 1.341 | +0.018 | 0 | 32 |
| 0 | 1024 | 0.353 / 0.414 / 3.481 / 5.862 | 0.361 / 0.493 / 3.613 / 3.630 | +0.066 | 0 | 32 |
| 0 | 2048 | 0.714 / 1.779 / 4.799 / 5.515 | 0.738 / 0.953 / 3.954 / 4.336 | -0.108 | 0 | 32 |
| 0 | 4096 | 1.498 / 1.619 / 4.593 / 5.121 | 1.477 / 1.664 / 3.274 / 3.986 | +0.048 | 0 | 32 |
| 0 | 8192 | 3.056 / 3.726 / 23.352 / 26.677 | 3.216 / 3.612 / 14.385 / 39.036 | +0.043 | 1 | 32 |
| 0 | 16384 | 6.752 / 9.238 / 19.236 / 28.141 | 6.393 / 10.470 / 14.472 / 14.875 | +0.883 | 0 | 32 |
| 0 | 32768 | 14.140 / 18.285 / 25.028 / 103.299 | 15.157 / 19.234 / 30.284 / 54.436 | -0.124 | 32 | 32 |
| 0 | 65536 | 25.324 / 34.088 / 60.085 / 157.275 | 25.613 / 34.781 / 53.386 / 55.436 | +0.448 | 32 | 32 |
| 6 | 16 | 0.010 / 0.012 / 0.258 / 0.519 | 0.017 / 0.019 / 0.536 / 2.228 | +0.007 | 0 | 32 |
| 6 | 128 | 0.049 / 0.052 / 0.376 / 0.579 | 0.055 / 0.065 / 0.257 / 0.384 | +0.008 | 0 | 32 |
| 6 | 512 | 0.177 / 0.252 / 0.640 / 0.778 | 0.189 / 0.349 / 0.925 / 1.076 | +0.033 | 0 | 32 |
| 6 | 1024 | 0.361 / 0.526 / 0.997 / 1.238 | 0.360 / 0.515 / 1.300 / 1.364 | +0.022 | 0 | 32 |
| 6 | 2048 | 0.823 / 1.400 / 4.782 / 8.223 | 0.837 / 1.887 / 3.831 / 3.859 | +0.207 | 0 | 32 |
| 6 | 4096 | 1.777 / 2.462 / 4.738 / 5.064 | 1.717 / 2.616 / 5.040 / 5.865 | +0.225 | 0 | 32 |
| 6 | 8192 | 3.325 / 5.314 / 9.993 / 13.007 | 3.483 / 5.649 / 13.211 / 66.230 | +0.209 | 1 | 32 |
| 6 | 16384 | 6.748 / 10.058 / 30.151 / 38.310 | 6.715 / 9.513 / 16.035 / 17.982 | +0.059 | 3 | 32 |
| 6 | 32768 | 12.929 / 18.058 / 32.436 / 34.465 | 13.540 / 18.747 / 26.355 / 63.973 | +0.590 | 30 | 32 |
| 6 | 65536 | 24.068 / 31.954 / 42.667 / 97.948 | 24.582 / 31.214 / 47.443 / 51.025 | -0.034 | 32 | 32 |

Seven rechecks occur through confirmation in the ordinary local
transport. At 32,768 entries on `255b0ec` the median of a single recheck
is 19.23 or 18.75 ms, depending on spread. Of 64 rechecks at that
size, 62 exceed 15 ms. The ordinary input read already has that linear
cost. Repeating it for optional media would add synchronous stalls.

Use 2,048 rows as a conservative work limit. Both initial p95 values
there are below 4 ms and the next doubling reaches 5.04 ms in one
series. Leave room for successive checks and unrelated work. Rerunning
the sweep on `216da44` gives the table below. All 352 rechecks within
the limit pass. Their maximum is 4.15 ms. All 320 over the limit
decline before re-reading spread, with a median 0.018 ms and maximum
0.861 ms. The ordinary read still takes the full input, up to 97.34 ms
in this stress experiment. The [boundary tests](../tests/test_vesper_races.py)
also exercise exactly 2,048 and 2,049 entries at offer, claim and display.
This addresses the additional reads only. An ordinary scan can still
take longer than a nominal loop budget.

| Counted | Stored | Ordinary | Recheck | Δ ms | >15 ms | Valid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0.005 / 0.005 / 0.009 / 0.012 | 0.011 / 0.012 / 0.121 / 0.121 | +0.007 | 0 | 32 |
| 0 | 16 | 0.011 / 0.011 / 0.087 / 0.155 | 0.017 / 0.018 / 0.069 / 1.221 | +0.007 | 0 | 32 |
| 0 | 128 | 0.052 / 0.055 / 0.251 / 0.258 | 0.059 / 0.062 / 0.195 / 0.209 | +0.008 | 0 | 32 |
| 0 | 512 | 0.192 / 0.238 / 0.608 / 0.787 | 0.205 / 0.256 / 0.820 / 0.824 | +0.009 | 0 | 32 |
| 0 | 1024 | 0.381 / 0.492 / 1.266 / 2.608 | 0.392 / 0.505 / 2.066 / 2.502 | -0.001 | 0 | 32 |
| 0 | 2048 | 0.928 / 1.745 / 3.017 / 3.768 | 1.113 / 1.794 / 4.121 / 4.153 | +0.175 | 0 | 32 |
| 0 | 4096 | 2.046 / 3.188 / 4.377 / 4.475 | 0.001 / 0.015 / 0.020 / 0.143 | -3.175 | 0 | 0 |
| 0 | 8192 | 3.609 / 4.408 / 9.904 / 12.395 | 0.001 / 0.015 / 0.055 / 0.204 | -4.401 | 0 | 0 |
| 0 | 16384 | 7.310 / 8.598 / 17.282 / 19.533 | 0.001 / 0.019 / 0.073 / 0.093 | -8.579 | 0 | 0 |
| 0 | 32768 | 14.976 / 20.629 / 41.894 / 81.294 | 0.001 / 0.020 / 0.095 / 0.861 | -20.610 | 0 | 0 |
| 0 | 65536 | 28.304 / 40.226 / 85.616 / 97.343 | 0.002 / 0.019 / 0.022 / 0.487 | -40.216 | 0 | 0 |
| 6 | 16 | 0.011 / 0.011 / 0.024 / 0.036 | 0.017 / 0.018 / 0.036 / 0.037 | +0.007 | 0 | 32 |
| 6 | 128 | 0.051 / 0.053 / 0.209 / 3.425 | 0.059 / 0.062 / 1.211 / 2.817 | +0.009 | 0 | 32 |
| 6 | 512 | 0.187 / 0.234 / 0.512 / 0.530 | 0.197 / 0.268 / 2.176 / 2.554 | +0.019 | 0 | 32 |
| 6 | 1024 | 0.377 / 0.828 / 3.602 / 5.078 | 0.388 / 0.660 / 2.741 / 3.004 | +0.049 | 0 | 32 |
| 6 | 2048 | 0.760 / 0.932 / 1.326 / 2.932 | 0.760 / 0.967 / 2.536 / 2.550 | -0.011 | 0 | 32 |
| 6 | 4096 | 1.709 / 2.548 / 4.436 / 4.524 | 0.001 / 0.012 / 0.018 / 0.018 | -2.544 | 0 | 0 |
| 6 | 8192 | 3.409 / 4.517 / 7.091 / 8.889 | 0.001 / 0.015 / 0.107 / 0.267 | -4.498 | 0 | 0 |
| 6 | 16384 | 7.799 / 9.809 / 14.605 / 20.752 | 0.001 / 0.019 / 0.100 / 0.153 | -9.800 | 0 | 0 |
| 6 | 32768 | 14.163 / 17.647 / 27.752 / 31.505 | 0.002 / 0.019 / 0.025 / 0.046 | -17.634 | 0 | 0 |
| 6 | 65536 | 29.007 / 35.589 / 40.913 / 41.541 | 0.002 / 0.019 / 0.088 / 0.142 | -35.579 | 0 | 0 |

</details>

## Review decision

**Ready for review with performance exceptions.** Leave the GIF
switch off. The submitted treatment keeps an unchanged opening image
when playback is disabled. Compare one cup, a dry shoot and a crowded
crown at the sizes people actually see. Review the inherited lines
aloud. Please decide separately whether the [current milestone paragraph](#historical-boundary)
should follow the same truth conditions on the annual day.

| Question | What the local evidence supports |
| --- | --- |
| Do ordinary posts still skip? | Yes. All 48 unchanged drawings and uploads saved with an empty byte cache. All 42 changed PNGs in the direct replay match the base. |
| Is the additional work small? | For the 16-guild comparison, +0.44% at the median, 2.841 → 2.854 s. The interval still admits more than 5%. Two twelve-hour medians just over 3 s leave little headroom. The full panel costs 18.92 → 32.80 µs. |
| Is drawing stable? | In 2,592 additional cold pairs, 1,273 slower. The 218-node crown remains too slow on both trees. Its repeated p95 is 462.3 → 477.2 ms. With two 71,472-node hosts the median rises in four series, most recently by 0.9%. A small overhead remains possible. |
| Is the local media budget reliable? | The three eligible fixtures meet their individual targets in all 72 solo repeats. With the large PNG, 40 of 72 miss their target and one crosses 3 s. In a separate size sweep 22 of 216 eligible concurrent clips cross 3 s. Peak extra RSS in the three-case repeat is 37.1 MiB alone and 80.7 MiB with the PNG. |
| Do readers see a difference? | Under two large stills all three direct scheduled p95s rise. The last is 43.80 → 64.24 ms. With motion in that series, 20.08 to 28.88 ms. All miss 10 ms. A separate two-still control gives 24.81 → 27.06 ms, with a much smaller gap and an interval spanning zero. |
| Can a controlled p95 hide long pauses? | Yes. With the three eligible movies and no readers the worst group p95 is 7.30 ms in the repeat. With a movie and eight readers the final direct series reaches 10.62 ms. Individual batches can cross 15 ms. A single wake on A with readers and no movie reached 486.68 ms. |
| Is a return visible after exactly 20 seconds? | No. That is a local request time. With 16 competing posts the local edit took up to 3.49 s more. The mock cannot establish client visibility. |

The living message and actual Discord clients still need human review.
Use the [client checklist](#client-review) before enabling public motion.
The [six open Aureole conditions](STATUS.md#lucent-obligations) still
belong to Lucent. This revision makes no production change.
