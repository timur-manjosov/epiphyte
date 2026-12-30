# Aureveil 1.2 · Clearwater

[Operating procedure](../DEPLOY.md#firstlight-upgrade) · [Verification](STATUS.md) · [Firstlight format](FIRSTLIGHT.md)

A guild owns one living body. The writer accepts an input, consumes an observed
hour or changes a destination in separate, ordered transactions. The clock
survives generations. Discord receives a projection of committed state. Viewing
a plant can move its message but cannot advance its clock.

The approved 1.2 change supersedes two assumptions in [CLAUDE.md](../CLAUDE.md).
“Zeitmodell (zwei Uhren)” counted offline time in evaporation and tied a step
to real scheduler time. The channel design tied each heartbeat to a redraw.
Only observed time now evaporates, and delivery has its own schedule. The
ordinary one-hour step, growth functions, six signals, default intents, three
commands, Firstlight and Nord images were unchanged in 1.2.
[Jadeweave](JADEWEAVE.md) replaces the grown display projection in 1.3.
[Aureole](AUREOLE.md#quiet-seasons) carries Lumenflow's illuminated
body into a shared room in 1.5. Only the grown key reads a UTC quarter.
The observation clock and delivery receipts keep the contracts below.

## Identity and retention

`identity.py` uses Python's `hmac.digest` with SHA-256. For signal domain
`d` and integer guild and person IDs `g,u` the input bytes are

```text
ASCII("epiphyte/v1/" + d) || 00 || uint64be(g) || uint64be(u)
```

IDs are positive signed-SQLite-range integers. Booleans are invalid. The four
domains are `water`, `reaction`, `voice` and `thread`. Each key is the full
32-byte digest. Stable within a guild and domain, the keys do not expose a
common cross-server identifier. SQLite permits BLOBs even in the four legacy
INTEGER-affinity columns. Full length avoids a 63-bit collision budget. For n
distinct inputs the random-output approximation gives about n(n−1)/2²⁵⁷
colliding pairs. A collision remains possible. A conflicting migration aborts
on the existing composite primary key. There is no identity map or merge rule.

`EPIPHYTE_KEY_FILE` names a private regular file, default
`/run/secrets/epiphyte_key`. Generate 32 independent random bytes, with no
encoding or newline. Keep it separate from the token. Read it at writer or
offline tool startup. Reject missing, unreadable, wrong-length, uniform and
group/world-accessible files. A length check cannot certify entropy. The
database stores format 1 and HMAC of ASCII `epiphyte/v1/database`, compared
with `hmac.compare_digest`. Recover the exact secret on another host. A
mismatch stops the writer. There is no automatic rotation. If the key is lost,
preserve all files and history, stop and recover the escrowed key. Irrecoverable
loss or planned rotation requires a separate reviewed migration decision.
A new key cannot translate existing pseudonyms or restore active limits.

| Table | Data and purpose | Lifetime while running |
| --- | --- | --- |
| `author_presence` | water key, weight, last receipt for breadth | 7-day half-life, prune below .01 on living steps, maximum 56 days since last receipt |
| `reactor_presence` | reaction key, weight, last receipt for bloom colour | same |
| `voice_presence` | voice key, weight, last credit for roots | same |
| `thread_activity` | thread ID, thread key, count and first/last receipts | census drops a thread after 7 days inactive, individual rows expire after 56 days even if others continue |
| `contribution` | domain and person, window start and count | 86,400 seconds from first credit, independent per domain |
| `replay` | event HMAC and receipt instant | 24 hours or the 8,192 latest rows per guild, whichever is shorter |
| `daily_activity` and `coverage` | aggregate daily counts and observed seconds | 56 UTC day buckets including today |

The hourly expiry sweep runs on scheduler pulses for bound, healthy plants,
including disconnected and unavailable guilds. Allow one sweep interval plus
scheduling latency for physical row removal. A stopped service, a quarantined
row or failed maintenance needs operator attention. Retention uses wall time
even if observation stops. Eligibility checks expire windows on use. A
succession clears all three presence tables, active rooms and fragments,
voice windows and the departed year's live records. Water and reaction caps,
replay protection, threads and day aggregates cross that boundary.

The pulse cannot drop a contribution window from memory ahead of
an earlier input waiting for its guild timeline. Under that timeline
the UTC sweep reads the keys being retired in the same immediate
transaction as their deletion. Publish those removals only on commit,
including on cancellation while waiting for the writer. A failed
sweep leaves both copies intact. Between sweeps the next quote applies
the same 24-hour boundary as the storage check. A wall clock that
later moves back cannot restore rows already removed.

Only routing IDs (guild, channel, thread and living message) remain directly
addressable. The Gateway adapter and short-lived interaction authorization need
person IDs transiently. The library message cache is disabled. Neither activity
keys nor person IDs are part of images, queued jobs, life events or portraits.
Exception logging keeps class and stack locations without exception payloads.
Keep dependency logs private and debug payload logging disabled. Pseudonyms
are personal data. A key holder can test a known ID. Timing and local context
can identify a participant. This design provides neither anonymity nor file
encryption. Long-lived biology contains aggregate effects of activity.

### Administrative deletion

Authenticate the request and its scope privately. Stop all writers. Use a
verified backup, work on an isolated copy with the matching key, open
`storage.Storage`, call `start(key)` and require a clean verdict on the target.
Use a single `BEGIN IMMEDIATE` transaction on that authorized connection.
Bind all values as SQL parameters.

* For a person in a given guild, derive all four keys with
  `identity.pseudonym(key, domain, guild, user)` in memory. Delete matching
  rows in the corresponding `ledger.PEOPLE` columns and `contribution`
  by guild, domain and person. Event HMACs cannot be searched by person.
  Expire them under the short policy or remove the entire guild's replay
  set if required immediately. The latter loses duplicate protection.
  Agree on a quiet period if needed. No individual contribution can be
  subtracted reliably from the aggregate body, weather or annual totals.
* For a whole-guild erasure, remove that guild from every table in
  `ledger.PROTECTED` including both history tables, deleting `plant_state`
  last. Retain the installation marker and other guilds. Include the
  Discord message in the administrative review. Never use erasure to
  clear quarantine. Escalate a blocked row to an authorized offline
  recovery and deletion procedure.
* Roll back on any error. Verify counts, run the keyed check and review
  surviving history before replacing files. Restart to clear old mirrors.
  Apply the same decision to recovery copies, replicas and later restores.
  Retain only the necessary private record of the decision.

## Migration design

Use the [cumulative procedure](../DEPLOY.md#firstlight-upgrade) with the old
writer stopped. `clearwater.py DB --backup PATH` reserves a new verified
original through `baseline.capture`. Firstlight captures missing Nord witnesses
as one batch, then `baseline.verify` checks them independently. That capture
uses the legacy UTC decay at capture time for the **portrait**, retaining the
actual old sample separately. The **live** plant keeps the stored sample
unchanged. No old observation history or missing anti-farming window can
be reconstructed. The first active Clearwater window starts on the first
accepted credit. The gap to activation earns zero observed seconds.

One exclusive SQLite transaction creates `observation`, `contribution`,
`replay`, `coverage` and `delivery`, converts each identity by immutable
rowid in batches of 512, initializes clocks, installs triggers and records
the version and key verifier in `clearwater`. It checks all required triggers,
guild references and BLOB types. All existing PKs, weights, counts, timestamp
fields, body JSON and Firstlight bytes remain intact. Conversion of valid
person IDs attached to unreadable bodies is the sole offline privacy operation
on those activity rows. A quarantined body receives no initial clock. Invalid
IDs, collisions, incomplete sets or incompatible schemas stop the migration.
A transaction failure leaves the verified Firstlight intermediate. A repeated
run on format 1 verifies and never hashes again or replaces an original.

Only fresh empty files can be commissioned by the bot on an expressly
new local boot. With `EPIPHYTE_REQUIRE_EXISTING=1` (image and Compose),
check the key and existing format before login. Open installed writers
without SQLite CREATE and authenticate on each such handle before setup.
An independent expected count is still needed at release. The offline
tool's `--expect-plants N` includes quarantine and applies before the
action and to the final verdict. A separate stopped `--checkpoint`
requires healthy verification before and after a complete WAL truncation.
See the [new installation](../DEPLOY.md#fresh-installation) and
[interrupted upgrade](../DEPLOY.md#interrupted-jobs-and-release-holds) procedures.
A read-only activation check refuses old populated files before normal schema setup. Each authorized
connection supplies `cw_writer(guild)`. SQLite triggers require it on insert,
update and delete, reject guild moves and enforce 32-byte activity keys.
An ordinary former writer fails, even where an old reader can open the file.
These are compatibility barriers. Filesystem administrators can alter a
database. Operate one writer and exclude all external modifications.

The conversion enables `secure_delete` and requests a TRUNCATE checkpoint.
No guaranteed physical erasure follows. Old freelist pages, WALs, rollback
journals, block remapping, snapshots and backups may contain raw IDs. Reserve
exclusive maintenance space for a stopped, verified rebuild or VACUUM if
needed. Keep earlier backups encrypted, access controlled and expiring.
A restore needs the matching key and independent verification of the database
and witnesses. See [retention and deletion](../DEPLOY.md#retention-and-deletion).

## Eligible signals

All events need a bound, writable and currently observed guild and a positive
actor ID. Require explicit false bot and system flags, and exclude this
client. Default intents only. Membership metadata can be incomplete. Reject
uncertain events without a member lookup. The rules classify accounts using
available evidence. They cannot establish who controlled an account.

| Input | Admission and effect |
| --- | --- |
| Message | Guild default or ordinary reply including in threads. Skip webhook, application, system, automated and other message classes. No text or attachments are inspected. Water, presence, day count and any eligible thread increment commit together. |
| Raw reaction add | Require the matching member in that guild and a known different target author. Only the reacting account supplies warmth. One credit per actor and target while the replay record survives. No emoji tracking, removals or new reactions inferred from removals. |
| Thread create | Verify the cached human owner against owner ID. Record a zero-message start only once. An absent owner supplies no evidence. Later eligible messages can still establish a thread. Cap tracking at 300 threads. Qualification still requires at least two people with two posts each over at least 30 minutes. |
| Voice state | Require two or more eligible co-present members outside AFK, excluding muted, deafened and suppressed participants. Settle the prior room before a change. Every 900 shared observed seconds earns a credit per participant. Voice feeds roots only. This measures presence. It cannot detect speech. No audio or voice connection. |
| Typing | Eligible actor and visible guild only. One transient guild timestamp, 90 seconds of wind on an otherwise requested projection. No biological change. |

Voice sessions and sub-credit fragments are transient. Drop stale fragments
after 24 hours, and clear unconfirmed rooms at observation boundaries.
Disconnect, restart, failed settlement or succession can lose partial evidence.
A new qualifying callback is needed to establish a room again. The durable
window tracks only banked credits. Duplicate joins into the same known room
have no effect. A repeated event lacks a universal Discord transaction ID.

Test a fragment's age at settlement, using the accepted boundary.
Between settlements the scheduler can discard expired fragments at
the guild's last published wall time. Its own later timestamp cannot
invalidate a partial credit before a waiting departure has settled.
See [the expiry interleavings](../tests/test_lucent_expiry.py).

For a fixed 24-hour window with n prior credits the next amount is
`0.05 × 0.5ⁿ`. The mathematical sum after k credits is
`0.1 × (1 − 2⁻ᵏ) ≤ 0.1`. Existing binary float rounding, underflow and
clamping apply. An expired window resets at the next credit. Freeze the
sample and window timestamp at the durable UTC high-water mark on clock
regression. Preserve the actual reading for biological event dates.

An event token is HMAC-SHA-256 of `epiphyte/v1/event`, a zero byte, two
big-endian 64-bit integers (guild and message) and, for reactions only, the
32-byte reactor key. Under the guild timeline and SQLite write transaction,
claim the token, validate the clock, recheck the proposed count, weight and
sample against durable values and commit all effects. A duplicate cannot
advance the balance. A failed operation cannot consume its replay token.
Beyond expiry or eviction a repeated event is indistinguishable from a new
input. No event log or universal exactly-once claim.

## Observation and time

```text
start / restart → UNKNOWN
UNKNOWN → eligible Ready, Resume or guild availability → anchor (zero credit)
anchor → accepted boundary → OBSERVED → checkpoint or one due step
OBSERVED → disconnect, unavailable, removal, lost visibility or close → UNKNOWN
OBSERVED → rejected interval → discard interval and take a new anchor
```

A Ready callback reuses existing boundaries. The scheduler is installed once
in setup. Eligibility requires a usable guild, the bot's member record and at
least one visible non-category channel. Availability, permission and channel
callbacks plus the next pulse reconsider visibility. An unreachable public
message alone cannot stop observation. Partial visibility, delayed permission
changes and lost packets cannot be measured exactly. This is coverage of
accessible signals only. Reception while disconnected is ignored. A queued
input that crosses a session boundary is dropped. A post-resume event is
dated at receipt, subject to the same duplicate fence. No reconstruction
of a missed conversation or retrospective simulation.

Lucent takes both coordinates of a boundary together at local receipt,
before waiting for the guild timeline or doing UTC expiry. This includes
audibility changes. A wait behind a committed step cannot lengthen a room
visit or masquerade as a clock jump. A scheduled pulse carries the same
observation-session check across those waits. UTC retention still runs
while disconnected. A due hour already observed in a previous session
can finish its commit. Its optional motion cannot cross into the new one.

For guild g store `(W,E,S,K)`, the UTC high-water mark in seconds, observed
seconds since commissioning, observed coordinate of the last moisture
sample and completed biological hours. All values are finite and nonnegative.
Persisted seconds are below 253402300800. The integer K survives a change of
generation. A transient boundary is a UTC and a process-monotonic reading.

* Let w and m be the two differences from that boundary. Accept `δ = w`
  exactly when both are in [0,180] seconds, their difference in absolute
  value is at most 5 seconds and the observation session remained eligible.
  Otherwise δ is zero. Equal UTC timestamps add no time. Choosing UTC within
  this tolerance preserves identical timestamps and exact day boundaries.
  Sub-tolerance corrections can shift exposure by a few seconds. Process
  monotonic time is never compared across restarts.
* `W′ = max(W, utc)`, `E′ = E + δ` and `K′ = floor(E′ / 3600)`. Thus
  `K′ − K ∈ {0,1}`. Maintain `3600K ≤ S ≤ E < 3600(K+1)`. With no new
  sample S stays fixed. A water or step commit sets `S′ = E′`.
* From sample M read `M × 2^(-(E′ − S)/86400)` clamped to [0,1]. Add
  only the admitted amount after evaporation. Stored samples avoid repeated
  rounding on heartbeats. A private projection may include a currently
  plausible interval. It never advances E or S. Losing that interval on
  disconnect can make a later projection slightly wetter.
* Sample a due hour at the first qualifying boundary, including the end of
  a late interval, **before** accepting a new input there. Carry the excess
  seconds into the next hour. There is no second catch-up step. A missed
  or excessively late boundary discards exposure because the input order is
  unknown. Retry a failed step from the previous checkpoint within a valid
  interval. If an input arrives first after failure, re-anchor before taking
  it. A committed step cannot be replayed by another callback at the same
  time. Clock admission and the biological effects share a transaction.
* One coalescing scheduler pulse every 60 seconds, plus accepted inputs.
  No Gateway heartbeat writes. Both orderly and abrupt shutdown resume
  from the last successful commit. Normally the uncommitted tail is up
  to a minute, at most 180 seconds for a still admissible interval. The
  unknown span can be arbitrarily long. No upper bound on outage duration
  or on the amount of discarded evidence is implied.
* Calendar recency still governs the three presence weights, thread activity
  and caps. Their significance is evidence of recent participation. The
  56-day rhythm sample includes known positive counts and only treats a
  zero as observed with at least 86,399 covered seconds that UTC day.
  This allows one second of rounding and boundary slack. Split intervals
  at UTC midnight, excluding repeats below W. Partial positive days are
  lower bounds. A bad host clock can still misdate events or expire data.
* A living step alone adds one tick, its actual vitality and its new dead
  nodes to the real UTC year at that boundary. Do not insert missing years.
  The first 24 recorded steps of the new year can show finished rings.
  Death waits two committed hours, with succession on the third. Waiting
  and succession advance K without adding wood or year entries. Growth,
  reserve, drought and bloom require actual steps.

## State integrity and history

One worker connection per active guild, one shared connection for setup and
maintenance. The process owning `EpiphyteClient` is the only writer.
`plant_state`, observed clock, applicable activity, annual rows and immutable
history are authoritative. Memory mirrors committed rows. Only the ordered
tip cache, genome, projections and work queues can be discarded freely.

At load reject repeated JSON fields, unknown node states, invalid identity
mirrors, non-integral or negative counters, booleans in numeric fields,
invalid parent references, impossible birth order, a malformed root or tip
index, nonfinite geometry, invalid stats, nested or unrelated epiphytes,
inconsistent death waits, invalid weights and incoherent clocks. Integer
coordinates remain valid. Missing legacy fields retain their documented
defaults. This is structural validation, without inference of the complete
growth inputs. Digest checks establish consistency with a stored witness,
without proving authenticity against a privileged file editor.

For a new step, check actual predecessor identity and age, irreversible
tissue, existing geometry, tip parents of new nodes, bloom counters and
passenger continuity. An immutable predecessor already verified by this
writer can be reused after a byte digest check. Recheck the stored body and
sample in the write transaction. The new clock, expected moisture, actual
year and count of newly dead nodes must agree. Watering only touches
its own columns and ledgers. Routing only changes the destination, message,
failure timestamp and technical receipt. Neither operation reserializes the
body. A stale body cannot be installed by a metadata update.

* A first binding creates a real founder, its clock and germination event.
* A living step commits the body, clock, year and all applicable sparse
  life events together. An unchanged dead step commits the exact countdown
  and clock. The durable identity is guild plus incrementing K guarded by
  generation, step and predecessor state. Body age alone would repeat.
* On succession verify the actual dead parent and exact deterministic
  successor. Prepare the final still-air Nord PNG off-loop before taking
  the SQLite write transaction and compare the source again inside it.
  Carry the original sample, add `clock = observed/v1` for new final
  portraits and use the actual observed vitality. Commit final portrait,
  succession, child, germination, clock and resets together. No automatic
  VACUUM is on the critical path. Reuse free space or schedule maintenance.
* Check origin and event versions, event ranges, generation and seed,
  portrait digests and identity, final death, matching transitions and
  parent-to-child continuity. A valid existing baseline is never regenerated.
  A captured witness records its own capture instant. Pre-existing deaths
  and historical Discord image contents cannot be inferred.

A bad local row remains quarantined for that writer lifetime. It is absent
from active state, mirrors, rendering and biological scheduling. Connection
guards share the blocked set, including on fresh guild handles. Direct
storage calls and SQLite triggers refuse mutations. Inspection, backup and
explicit offline recovery remain possible. Global defects such as a verifier
mismatch or mixed identity formats block the entire writer. The offline
gate reports quarantines even when the runtime could isolate them. Never
release an installation on counts alone. Verify the expected population.

Scheduler lock → guild timeline → message merge lock → succession lock →
guild database lock, omitting unused levels. Presentation uses its own lane
and slot, then the short merge and database locks only for routing. Never
acquire a presentation lane from a biological lock. No shared database lock
inside a guild lock. SQLite still serializes writes across connections.
A cancelled waiter shields its worker until the transaction outcome is
known, publishes a successful commit under the lock, then propagates
cancellation. On rollback retain prior memory. Maintenance pruning of
expired inputs may commit independently of a later failed step.

## Delivery architecture

An hourly outcome offers only a guild ID. The FIFO holds 64, with at most
three ordinary workers and one additional dirty marker per known guild.
Repeated requests coalesce. A completed worker schedules a refill in order.
A busy guild returns to the tail. A per-guild lane serializes sending,
re-anchoring and rebinding. A shared three-slot semaphore covers public
work including manual delivery. A slow destination occupies a slot, never
a timeline. A full pool can delay every picture. It cannot consume a
biological hour. The biological pulse still visits guilds sequentially,
so an expensive growth or historical transaction can delay another one.

Each send resolves the latest state. An intervening body or water change
before transmission causes a fresh request. During REST a newer request can
mark the guild dirty. An acknowledgement merges routing into the latest
state. It cannot restore the snapshot's sample or body. A picture can be
temporarily stale in flight. All pending work is reconstructible.

### Fingerprints and cache

Separate SHA-256 digests cover image inputs, PNG bytes, alt text and the
public panel (complete embed and file name). Stable sorted JSON excludes
nonfinite inputs. Image identity includes the projection revision, Pillow
version and physical dimensions. Bump that revision whenever drawing
semantics change. It deliberately omits routing data and activity keys.

| Projection | Additional image inputs |
| --- | --- |
| Firstlight | Exact seed and effective moisture. A lone live tip looks the same at different biological ages. |
| Grown body | Immutable seed, lineage, generation, age, statistics, every node field, recursively hosted plant, moisture, root spread and wind. Numeric node records stream in fixed big-endian order with an explicit representation tag. Integer coordinates use a separate exact JSON digest. |
| Cross-section | Seed and ordered complete ring records. The living body, current wind and roots do not enter this painting. |

In 1.3 the grown domain changed from `nord/1` to `jadeweave/1` and began
identifying the Python runtime and Pillow's zlib codec. Seed and ring keys
kept the 1.2 format. [Lumenflow](LUMENFLOW.md#dispatch-and-delivery) uses
`lumenflow/1` for grown portraits and `firstlight/2` for the closed seed.
It preserves the streamed body bytes, the shared envelope and `rings/1`.
Historical capture still uses Nord.

Conservative inputs can miss a reuse opportunity. In that case the content
hash can still avoid uploading equal bytes. No quantization or reduced image
quality. A confirmed match of image, alt and embed needs no painting, file
or edit. A panel-only change calls `edit(embed=...)` with attachments
omitted. A changed description uses a complete replacement attachment.
Private replies always attach their own image and never certify public
delivery. Defer the interaction before projection. Both faces refer to that
one reading. A re-anchor after answering changes presentation only.

The process-local LRU accepts at most 32 finished byte strings, 8 MiB total,
1 MiB per entry, 900 s lifetime. Evict on access or insertion. At most eight
distinct paints can be admitted, two run in worker threads. Concurrent
identical requests share an in-flight task. One cancelled viewer does not
cancel it. Failed renders are uncached. Private callbacks can wait outside
the paint pool. The limits exclude Python overhead, in-flight images, model
references, per-guild connections and the compulsory historical render.
Fingerprinting, ordinary drawing, growth and blocking transactions run off
the event loop. Python's GIL and SQLite contention still cost latency.
In 1.4, private reads also build both faces and the description on the
worker. The eight private reading permits remain occupied until the
respective workers finish, even if a viewer cancels. These reads precede
admission to the same render cache. While an immutable body is being
hashed, concurrent reads of that object can share the ongoing traversal.
The owner never waits on another slot. A lock covers registration and
removal only. Water, spread and wind remain caller-specific. Neither
the result nor an error survives for a later request.

### Recovery

`delivery` carries one receipt per guild. Use `missing`, `creating`,
`editing`, `failed` or `sent`. Write intent **before** the external call.
Only confirmed delivery records the four digests and confirmation time.

* Ready or re-availability requests reconciliation. A pending edit can be
  retried at the same target. Recheck a confirmed message on reconciliation
  or at the next delivery after 24 hours. Verify ownership, attachment count,
  file name and description. No download of user content or stored CDN URL.
  A read cannot prove image bytes unchanged. The bot assumes sole authorship.
  Without history permission try an edit as the existence check.
* Single or bulk deletion and an unknown-message response invalidate the
  target. Recreate once in the serialized lane. A channel change drops the
  old receipt. A rebind waiting on a send acknowledges early. It reads
  the old target inside the lane after any pending confirmation and can
  then remove the prior post on a best-effort basis. An unreachable channel or missing permission marks delivery
  trouble for the private view. Permission or channel changes can request
  an earlier retry. Routine retries use monotonic exponential delays from
  15 minutes to 24 hours. discord.py retains route and global rate limiting.
  Ordinary attempts have a 90-second budget. Transient backoff resets on
  restart.
* A create uses a fresh nonce. A lost response or crash leaves `creating`.
  Inspect up to 50 recent messages for a unique post by this bot with one
  `plant.png`. If found, adopt and refresh it. Zero, ambiguous or unreadable
  results stay pending. Inspect the channel manually, resolve stale copies,
  restore history permission or bind a different channel deliberately.
  A lost preflight without a real POST can also require intervention.
  The nonce does not provide permanent cross-restart exactly-once delivery.
* Shutdown stops admission and observation, cancels reconstructible work
  and gives the active transaction its existing bounded grace. Close guild
  handles before the shared WAL checkpoint and Gateway. A running Python
  thread can outlive a cancelled paint. The existing final process budget
  and failure reporting remain. Pending delivery is checked after restart.

Local evidence uses discord.py 2.7.1. Its HTTP builder leaves omitted
attachments out of an edit and supplies nonce enforcement when given a nonce.
Verify actual attachment retention, file descriptions, permission recovery,
Resume ordering and rate limits on a prepared test guild before release.
The following references are for that review. There was no live web or
Discord validation in this implementation.

[Gateway](https://docs.discord.com/developers/events/gateway) ·
[Events](https://docs.discord.com/developers/events/gateway-events) ·
[Message](https://docs.discord.com/developers/resources/message) ·
[Rate limits](https://docs.discord.com/developers/topics/rate-limits) ·
[Terms](https://discord.com/developers/docs/policies-and-agreements/developer-terms-of-service) ·
[Policy](https://discord.com/developers/docs/policies-and-agreements/developer-policy)

## Performance and limits

The [measurement record](STATUS.md#clearwater-measurements) separates real
paintings, synthetic larger populations, mixed bodies and isolated operations.
Three subsequent dry rounds across 16 seeds avoided 48 paints, 48 uploads,
48 edits and 12,101,253 PNG bytes. All 48 changed wet states were uploaded.
A repeated dry snapshot used 14 cache hits after one cold request. The
ordinary skip avoids even a cache lookup. Startup and each observed minute
now cost additional I/O. A message performs more work in one commit.

Per observed pulse expect work proportional to the active population, plus
maintenance and concurrent activity. SQLite guard and lookup costs include
indexed reads. The replay fence is bounded but eviction can scan up to
8,193 index entries. Day history is bounded. Validation, codec, full body
digests and drawing scale with tissue. History checks scale with preserved
witnesses and events. Identity conversion updates indexed keys by row, in
one transaction. Memory grows with active plants, activity mirrors, queued
callers and opened SQLite handles. Archive disk usage grows with generations.
Large simultaneous successions and real Discord throughput remain capacity
checks. There is no process pool, extra service or new dependency.
