# Lucent · Aureveil release gate

**1.7 · Ascension step 7 of 21 · last update of Upgrade I**

Aureveil follows one real organism from a closed seed through its
visible life, a section of its recorded years, and the arrival of
its successor. The public surface is still one quiet message.
`/plant` reads a private snapshot. Turning it over reveals what
was known at the same instant. Neither action grows the plant.

This is the engineering record for human review. See the [decision
register](STATUS.md), [operator's runbook](../DEPLOY.md) and
[botanical laboratory](LAB.md). Real Discord clients, real VPS
capacity, permission to deploy and permission to show public motion
are separate decisions. The shipped motion default is **off**.

**Do not install this review build.** The independent repeat missed
three [budgets](#reading-the-release-budgets). Cold crown p95 was
562.94 ms, the mixed median was 4.491 s and private defer p95 was
68.96 ms. Under concurrent local work [two tests failed](#two-failures-with-other-local-work-running).
Review the repeats and the longest pauses. The [stopped rehearsal](#running-the-instructions)
used a substitute image, and its requested memory limit was not enforced.
A human decision on the exceptions, a verified production build and a
tested recovery path on the real host are still required.

| Find | Sections |
| --- | --- |
| Read first | [Scope and evidence](#scope-and-evidence) · [Reading the release budgets](#reading-the-release-budgets) |
| Still images | [Whole stills on the same host](#whole-stills-on-the-same-host) · [Exact changes before and alongside the new art](#exact-changes-before-and-alongside-the-new-art) · [One or two occupied image slots](#one-or-two-occupied-image-slots) |
| Shared work | [Sixteen guilds](#sixteen-guilds) · [Waiting for a private reading](#waiting-for-a-private-reading) · [Acknowledgement under peak load](#acknowledgement-under-peak-load) · [The earlier change in private response time](#the-earlier-change-in-private-response-time) · [What occupied the longest gaps](#what-occupied-the-longest-gaps) · [Thread starts and time outside the loop](#thread-starts-and-time-outside-the-loop) · [A late wake during a write](#a-late-wake-during-a-write) · [Memory over many owners](#memory-over-many-owners) · [Painting in a second interpreter](#painting-in-a-second-interpreter) |
| Optional motion | [Optional motion on a shared renderer](#optional-motion-on-a-shared-renderer) · [The price of a complete opening](#the-price-of-a-complete-opening) |
| Integrity | [Integrity and ownership](#integrity-and-ownership) · [Regression ledger](#regression-ledger) · [Passage from Nord](#passage-from-nord) · [Boundaries of the deployment exercise](#boundaries-of-the-deployment-exercise) |
| Reproduction | [A botanical laboratory outside the client](#a-botanical-laboratory-outside-the-client) · [Reading the genetic and life trials](#reading-the-genetic-and-life-trials) |
| What people see | [A closer portrait](#a-closer-portrait) · [A section through the recorded years](#a-section-through-the-recorded-years) · [Reading the same life twice](#reading-the-same-life-twice) · [Domain boundaries and a first delivery](#domain-boundaries-and-a-first-delivery) |
| Evidence and limits | [Reading the review](#reading-the-review) · [Verification record](#verification-record) · [Reproducing a decision](#reproducing-a-decision) · [Five separate decisions](#five-separate-decisions) |

## Scope and evidence

| Work | What to check |
| --- | --- |
| Clarity | Matching inputs, cold and warm work, raw rounds, CPU and wall clocks, known limits of the observations |
| Equilibrium | Dense membranes, old skeletons, GIL contention, early defer, optional work and queue ownership |
| Integrity | A failed or cancelled calculation cannot lend its occupied slot to another job. Only durable biology can become visible |
| Passage | One stopped transfer from the actual Nord generation, verified originals, interruption and recovery |
| Botanical laboratory | An offline, repeatable experiment from a real origin with a finite output budget |
| Final Radiance | The same plant and years at two editions, full size and small, still and in motion, with the corresponding words |

No changes to the three commands, intents, permissions, contribution
limits, observation clock, allele interpretation, growth, decay, mutation,
death, succession or database schema. No new dependency or online service.
There is no new source of biological signals. The laboratory calls the
existing laws. The work stops at Aureveil.

### Source of the comparison

The starting point is the [Vesper merge](https://github.com/timur-manjosov/epiphyte/commit/d0a5eb0c495932c2fd0f464338ab13b962d8e6d5).
Its first parent is the Aureole merge `93d6254`, its second the reviewed
`032c3f22c184018a33100170bcf6553e25537c82`. Both the merge and the
reviewed head have tree `976c94b706e4ca610d9f6660cea6ff21ca52d83a`.
All six merge checks in the [roadmap](ROADMAP.md) sequence passed.
The old review label did not determine ancestry. The operating point
for migration is earlier, at Nord. Moving from one **renderer**
to another and commissioning a **store** are different operations.

I used separate, clean local checkouts. The source pin in
[lab/control.py](../lab/control.py) covers all 131 Python sources
in the Vesper export, including its fixtures. In sorted path order
it streams the UTF-8 POSIX relative path, a zero byte and the literal
file contents into a single SHA-256. An extra in-tree virtual environment
invalidates this check. Use a trusted tree with a separate interpreter.
This detects experimental drift. It is not a way to run unknown code.

The control alone ran 1,840 tests in 453.81 s. I also reproduced the
pinned visual material before changing it, down to the original bytes.
[Historical measurements](VESPER.md) identify open risks. All columns
labelled **Vesper** in the new paired tables come from the control
measured here, unless the table explicitly says historical.

### Which edition produced each result

| Lucent checkout | What its results cover |
| --- | --- |
| `624f9959e577d65212e98d8b0a456617010d10d4` | First main comparison, including the complete still matrix and first extended crown, private, population and delivery cases. The still painter and its projection remain the same through the offered code |
| `2305dfba165a0518830d39aa2071eee5c5320515` | Later diagnostic series including the writer, large object, placement and occupancy studies. This already contains the final application changes for guild sessions, observation, contribution expiry, storage, commands and words |
| `325c67e749286c8d703f7ee0353e90439a99d66f` | Dedicated-thread diagnostic after the public test setup correction. The only other changes since `2305dfb` are tests and malformed recording handling in the lab |
| `90946605b7697cbf91825e83eb50e78586f35e02` | Frozen program for the independent confirmations, direct moving comparisons, paired installation, laboratory and full visual controls. The last change tests a gust on the two grids |
| `3e94cbd79c2e5911038bba1e31f3b70ebe68e5e2` | Corrected the review diagnostic at the waterline and added an independent test of the first row. No change to a shipped file or a laboratory experiment |
| `eb63a8f80c34c7a4348f66c3ef50c7653b473280` | Corrected the original timing harness and added five tests. Those changes affect neither the bot nor the laboratory. The two later source changes are checked separately |

The last three checkouts contain 252 Python files including tests.
Using the same path-and-content convention as the control, the
confirmation at `9094660` has SHA-256
`50c803f65b269566d68a4331ed4de114266ae74963fd31ec48c7072dd2a396e4`.
The corrected review program at `3e94cbd` has SHA-256
`42ff3af2f0674fcffd302369b43601c736c64996b463444a1d9569d3ac52810c`.
The corrected meter at `eb63a8f` has SHA-256
`78c9fcd719ef89f6a6277f51e492097b7d598159ed06b8602b1d254c2a673ce0`.
The four changed Python paths across the two steps belong to
two offline programs and their two tests. The other 248 files
are byte-identical. Each reported series keeps its original source.
For independent review compare every path and mode too. Treat a
change in code, fixtures or input sequence as a new series.
Do not concatenate the first measurements with the confirmations.

### Reading the numbers

The measurement host ran Debian 13.7 on x86-64, CPython 3.11.18,
Pillow 12.3.0, SQLite 3.53.1 and discord.py 2.7.1. Pillow reports
zlib 1.3.1 (zlib-ng 2.3.3). The Python zlib binding used by the
current grown and annual PNG writer reports runtime 1.4.
The host exposed five logical CPUs to the process with a shared allowance
of four CPU-seconds per second and 16 GiB of memory. Both main
series kept the inherited CPU affinity. A separate sensitivity
check restricted the eligible CPUs of individual child processes.
All series kept the switch interval, cyclic collection and SQLite
durability intact. Another tenant, clock frequency, page
faults and scheduler delays can change the times. A cgroup with
no recorded throttling can still be slow.

The independent variable is the source tree. Cases use the same
synthetic history, body, passenger, moisture, spread, wind, season
and journal transition. Code that resolves a derived display quantity
runs in **its own** checkout. Each process pair starts with a new
interpreter on each side. The two sides take turns. The base leads one
block of a case and the candidate leads the next. The order of cases
rotates. The cold series also reverses the order on every draw inside
a block. Warm runs, profiles, deliveries and asynchronous trials
alternate at block granularity.

The first campaign ran from a separate fixed checkout. No full
suite, gallery or second benchmark campaign ran beside it. There
was light activity in the development directory. Brief targeted
tests coincided with portions of the secondary stills, with
fixture preparation near the end of the first defer run (pairs
42, 44 and 48), and around the second short mixed pair. Small
checks overlapped parts of the fourth, fifth, seventh and eighth
long mixed pairs, the projection changeover and the first traced
stages. Two short lowered-priority button tests also overlapped
the third Lucent process in the supplemental tick case, at
15:02:46–48 and 15:03:33–35 UTC. Brief channel-binding tests at
the same low priority touched the fourth pair (Lucent 15:06:59 to
15:07:03, Vesper 15:08:21–25, 15:09:01–04 and 15:09:19–23) and
sixth pair (Lucent 15:14:59–15:15:02 and 15:15:14–19). These
overlaps concern supplemental tick trials, separate from the
primary defer case. During the separate study locating collections
at the leaf boundary, two low-priority archive checks (about 2 s
each) and brief CLI record checks (about 6 s) coincided with
parts of the diagnostic runs. These are cause-finding windows.
Small ledger summaries used seconds or less. Pair counts
start at one.
The records do not permit exclusion of all interference.
No pair has been removed. Treat the independent repeats as a
check on this limitation, especially near a budget.

The confirmation, starting with the 48 peak pairs, ran from
22:42 UTC on 30 December to 00:24 UTC on 31 December 2026.
It used another fixed checkout. No other large computation ran
alongside it in this study. Brief reads, post-processing of
completed results, writing and script checks continued. These
included checking two source inventories and the previous pair
records at low priority during the extra one-PNG run. The cgroup
throttle count stayed at 2,934. That count excludes neither shared
host contention nor pauses before a runnable thread is scheduled.

| Clock or sample | Boundary |
| --- | --- |
| Cold still | Already resident biological inputs and genome. Reset each revision's lazy raster tables, then time the actual renderer through complete PNG bytes. Excludes import, input construction, reset, fingerprint and transmission |
| Warm still | Redraw the same inputs through encoding with those tables available. No byte-cache lookup |
| Fingerprint | Semantic key only. A body just read by the same worker may be known. Separate experiments require a new body |
| Shared miss and hit | One draw, seven other consumers, then independent warm lookups. The tiny lookup and end-to-end wait are different columns |
| Media worker | Inside a real worker after the job barrier. Compare completion of both workers separately. The optional public guard starts earlier, at admission |
| Private defer | From the planned arrival of the interaction, including any wait **before** its callback. Also record callback, confirmation and full reply where the protocol exposes them |
| Loop wake | One millisecond sleep, then `max(0, elapsed_ms - 1)`. One blocked 200 ms interval is one late wake. The sampler cannot count every missed millisecond |
| RSS | Linux resident pages, also sampled from outside the worker on approximately 2 ms polls in the isolated parallel and cache studies. Extra RSS subtracts loaded RSS. The lifetime high-water increase is a different number. Neither is the sum of Python allocations |

Wall time uses a monotonic high-resolution clock. CPU time is
process time, or explicitly marked **thread** time. Concurrent worker
intervals can overlap. The original delivery harness records elapsed
time. The twelve-hour harness adds CPU and transaction observations.
Mock responses exercise the adapter locally. They measure no Discord
network or client time.

[lab/statistics.py](../lab/statistics.py) reports the ordinary median,
nearest-rank upper quantiles `x[ceil(q n)]` with one-based indexing,
the maximum and counts strictly above each line. It reports p95 from
20 observations and p99 from 100. A dash means insufficient samples.
For a strict target use the unrounded value at the boundary, even
when an observation exactly equals the line.

For pair `i` the difference is `L_i - V_i`. The paired percentage
is `100 (L_i - V_i) / V_i` where the denominator is positive.
The median of these paired differences need not equal the difference
of the two medians. A change of marginal p95 compares the two tails.
It is not a percentile of paired slowdowns. At eight or more blocks,
the paired interval uses 4,096 deterministic bootstrap samples of the
**whole process pairs** with replacement, and their 2.5th and 97.5th
percentiles. All responses in a burst, hours in a run and their
corresponding observations on the other side move together.
Different numbers of wakes cannot be zipped into fictitious pairs.
Pooled wakes, per-load wakes and paired round summaries answer
different questions. Intervals describe sensitivity to the observed
blocks. An interval spanning zero does not establish equivalence or
predict tail behaviour on a VPS.

For budget decisions I also measured **absolute** sensitivity in
the private workbook. In 4,096 resamples draw intact process
pairs with replacement **within** the two starting orders. Restore
each original stratum's size. Compute the requested marginal
statistic over the resulting observations, then take ranks
103 and 3,994 of those statistics. I also split by order and by
time, and measured the range on omitting each single process pair.
All primary values use all pairs. These further checks cannot
turn a miss into a pass. They do not model serial dependence across
successive process pairs on the same host.

Profiling, controlled alternatives and final end-to-end timings are
separate series. Tracing can itself move an allocation or collection.
Exclusive stage medians are useful for choosing where to work.
They do not sum to a measured total. Failed alternatives, uncovered
tails and budget misses stay in the review material.

## Reading the release budgets

Use these results for **review**. Keep the installation on hold
until the maintainer decides the exceptions, accepts the pictures
and language and verifies a real target. A local pass gives no
authority to use real identities or to turn on motion.

The crown, 16 guilds, private defer and loop lines use the
independent confirmation on `9094660`. Below, keep the first
series and the different simultaneous loads visible. Each time
limit has a signed margin **from the limit** in the same units.
Without a target, a signed result is Lucent minus Vesper. A
positive time change is slower. These are sample summaries.
They make no promise about the next request.

| Measure | Target | Vesper | Lucent | Result |
| --- | ---: | ---: | ---: | --- |
| 218 nodes, cold · p95 | ≤ 300 ms | 692.65 | 562.94 | Open · +262.94 (+87.6%) |
| 16 guilds · median | < 2.40 s | 4.587 | 4.491 | Open · +2.091 (+87.1%) |
| 12 due hours · median in s | — | 3.298 | 2.841 | −0.457 |
| Scheduled to defer · p95 | < 10 ms | 71.817 | 68.959 | Open · +58.959 (+589.6%) |
| Callback to defer · p95 in ms | — | 0.067 | 0.433 | +0.366 |
| Private completion · p95 in s | — | 6.615 | 3.973 | −2.642 |
| Loop lag · p95 | ≤ 15 ms | 17.704 | 11.670 | Met · −3.330 (−22.2%) |
| Loop lag · p50 / p99 / max in ms | — | 2.91 / 39.40 / 269.49 | 1.97 / 23.66 / 470.31 | Inspect tails |
| Avoided paints and uploads, each | 48/48 | 48/48 | 48/48 | Every run |
| GC · sum in s | — | 2.057 | 2.369 | +0.312 |
| 71,472 + 8,260 nodes · p95 | ≤ 1500 ms | 1239.08 | 898.91 | Met · −601.09 (−40.1%) |
| Its fingerprint · p95 in ms | — | 172.326 | 0.799 | −171.528 |
| 27 PNGs · p95 | ≤ 350 KiB | 270.41 | 270.41 | Met |
| Extra RSS · 1 job, max | ≤ 64 MiB | 39.21 | 57.61 | Met |
| Extra RSS · 2 jobs, max | ≤ 160 MiB | 73.76 | 75.73 | Met |
| Solo · 1 × 24 · in time and max in s | 1 / 1.5 / 2 s | 72/72 · 1.531 | 72/72 · 1.158 | Met |
| With PNG · 1 × 24 · in time and max in s | ≤ 3 s | 62/72 · 4.393 | 72/72 · 2.710 | Met |
| Solo · 8 × 4 · in time and max in s | 1 / 1.5 / 2 s | 82/96 · 2.532 | 93/96 · 2.027 | 3 late |
| With PNG · 8 × 4 · in time and max in s | ≤ 3 s | 75/96 · 5.518 | 91/96 · 3.224 | 5 late |
| Size sweep · over 3 s | 0 | 78/216 | 30/216 | Open |
| GIF · max | ≤ 1024 KiB | 336.92 | 390.68 | Met |
| Upgrade · median in s | — | 12.046 | 12.363 | +0.317 |
| Verify again · median in s | — | 2.007 | 2.352 | +0.345 |
| Installed start · median in s | — | 2.350 | 2.235 | −0.115 |
| 16 more handles · median in ms | — | 21.91 | 20.95 | −0.95 |

The last column uses unrounded data. The twelve-hour series
tests persistence beyond the three-hour target case. At the
same 2.40 s reference its median is still 440.65 ms (18.4%)
high. The first three misses need explicit decisions even if the
median wait feels short on the actual host.

- The cold crown includes encoding (24 process pairs × 12 images).
  The mixed service uses 16 pairs × 3 due hours and 8 × 12 hours.
  Both end after local acknowledgements. Each skip covers the
  image and the upload. In production the transport adds work.
- The private case has 48 pairs of eight scheduled readers.
  Loop lag covers that experiment's wake stream, including
  completion. Other concurrent loads can produce very different
  results. The GC sum is the separate first marked campaign
  (56 windows per side). It excludes untracked deallocation.
- The 79,732-node picture and key have 112 cold draws each.
  Key construction can reuse verified facts on the same living
  object. A new body has its own cost. The size p95 weights
  each of the 27 still conditions once. Extra RSS covers the
  specific one and two worker sweeps, six pairs each. Use the
  whole-service high-water marks for host planning.
- Each solo row groups three fixtures against their own limits.
  The paired rows use a simultaneous large PNG and an absolute
  3 s comparison. The size sweep covers only the in-range subset.
  These are full costs without withdrawal. The independent
  deadline and delivery tests have their own denominators.
- Startup uses 20 pairs. The upgrade step includes a backup.
  Verification runs the same command against an installed
  database. Loading the 16 plants and subsequently opening
  16 per-guild handles are separate steps.

### What each comparison rules out

Use these as pointers into the experiments. The clocks and sample
counts belong to the named runs. Some show a change under intervention,
others only where events overlapped. A better pooled p95 still permits
long individual stalls.

| Question | Intervention and countercheck | Remaining exposure |
| --- | --- | --- |
| [Does the crown just have too many nodes?](#following-one-cold-draw) | Keep all 160 leaves. The turned grid and shared veins changed the instrumented membrane median from 161.49 to 114.73 ms. In the 288 cold pairs 215 improved. | In all 149 misses process CPU alone exceeded 300 ms. The timer on any one stage does not identify a fixed share of the tail. |
| [Must a reader visit every node again?](#exact-changes-before-and-alongside-the-new-art) | Reuse only a witnessed immutable object. In a separate 32-pair trial repeat key cost fell from 100.645 to 0.030 ms median. | First use rose from 92.709 to 101.623 ms there. A reloaded object is a first use. |
| [Would faster commits be enough?](#sixteen-guilds) | Spend less time preparing writes and rendering. The union of painting intervals alone exceeded 2.40 s in 42 of the 48 confirmation hours. | Unchanged visits avoid 48/48 paints and uploads. The batch of real changes still exceeds the limit before network time. |
| [Does the command wait for its own picture?](#acknowledgement-under-peak-load) | Defer before the expensive read. Of 107 late acknowledgements 105 were already late on entry. Full reply p95 fell from 6.615 to 3.973 s. | One reader can delay a later one. The interval for the p95 change in scheduled defer includes a loss. |
| [Does collection explain the pauses?](#what-occupied-the-longest-gaps) | Retain normal collection. Observe 100.75 ms of overlap in one 102.08 ms wake. Even with fewer young collections the total time in them rose. | Six other wakes above 100 ms in the same comparison had no such overlap. |
| [Do two workers imply two CPUs?](#one-interpreter-different-kinds-of-work) | Two jobs resizing planes took 51 ms wall with 107 ms CPU at the medians. Two whole JSON calls took 802 ms wall and 812 ms CPU. Reusing verified blocks gave 77 and 115 ms. | A separate interpreter adds transfer and startup costs. The overlap probes do not measure actual GIL ownership. |
| [Is it all the disk?](#a-late-wake-during-a-write) | Delay the connection lock, the writer and the reader separately. A Vesper wake overlapped serialisation for 646.28 of 656.10 ms without a commit. | One Lucent wake of 124 ms fell inside a commit. Time waiting on physical storage remains unknown. Preserve durability. |
| [Is admission sufficient to protect later work?](#the-price-of-a-complete-opening) | In the size comparison 30 of 216 openings with a large PNG missed three seconds, down from 78. Withdraw permission at expiry. | The worker can remain occupied. Earlier withdrawal did not reliably accelerate later service. Keep public motion off. |

### Are the central misses confined to one bad pair?

For each Lucent statistic below, the first interval resamples whole
process pairs, keeping the number in each starting order fixed. The
next two columns give the same statistic by which arm starts, and
by time. The last column omits each pair once. Values are ms.
The first campaign uses the same primary fixtures and order rules.
The 12-hour advance is an additional service check.

| Statistic | Lucent 95% | Vesper first / Lucent first | First / last half | Leave one out |
| --- | ---: | ---: | ---: | ---: |
| First crown p95 | 347.88–424.50 | 376.43 / 393.47 | 377.95 / 380.16 | 376.43–388.64 |
| Repeat crown p95 | 495.48–586.85 | 551.01 / 562.94 | 562.94 / 551.01 | 537.78–567.51 |
| First 3-hour median | 2,524.77–2,809.71 | 2,731.31 / 2,550.12 | 2,599.93 / 2,688.20 | 2,604.96–2,706.57 |
| Repeat 3-hour median | 3,757.72–4,845.82 | 4,434.20 / 4,559.59 | 4,542.49 / 4,471.47 | 4,429.94–4,576.51 |
| First 12-hour median | 2,592.99–2,798.02 | 2,656.75 / 2,677.80 | 2,613.81 / 2,778.17 | 2,631.87–2,703.37 |
| Repeat 12-hour median | 2,596.83–3,175.96 | 2,850.54 / 2,816.65 | 3,072.45 / 2,708.30 | 2,767.97–3,036.10 |
| First scheduled p95 | 5.99–15.79 | 10.32 / 8.17 | 7.09 / 11.60 | 7.60–9.87 |
| Repeat scheduled p95 | 36.07–80.40 | 68.96 / 69.28 | 65.64 / 69.28 | 62.47–69.25 |

No single pair explains any of the four misses on the confirmation.
None of the 4,096 order-balanced resamples meets its time limit on
any confirmation row. On the first scheduled p95, 2,772 meet it.
Those counts describe the samples. They do not give probabilities
for the next burst.

### Checking adjacent process pairs

A separate calculation using only the raw readings and the Python
standard library reproduced every block, contrast and 95% interval
for the eight comparisons. To check for short runs of similar host
load, keep two or four successive process pairs together, starting
at the beginning of each series. Draw 4,096 samples of those whole
groups. Keep at least eight units, which rules out further grouping
on the 12-hour comparison. The following sensitivity check on the
repeat was designed **after** observing the large differences. The
original result still uses all pairs. The last column is the change
of the two marginal statistics, Lucent minus Vesper, in ms.

| Statistic | Consecutive pairs per group | Groups | Absolute Lucent 95% | Change 95% |
| --- | ---: | ---: | ---: | ---: |
| Crown p95 | 2 | 12 | 495.48–586.85 | −186.01 to −12.16 |
| 3-hour median | 2 | 8 | 3,474.56–4,899.49 | −1,770.28 to +807.44 |
| Scheduled p95 | 2 | 24 | 42.64–80.40 | −58.85 to +22.59 |
| Scheduled p95 | 4 | 12 | 44.90–77.85 | −46.76 to +23.51 |

The interpretation survives that change of grouping. There is
evidence of a lower dense p95. The service median and scheduled
p95 remain uncertain relative to Vesper. The time targets remain
open. These intervals cannot exclude longer correlations, systematic
changes in the host or a joint shift in the two arms.

## Whole stills on the same host

The static timing tree is `624f9959e577d65212e98d8b0a456617010d10d4`.
It includes the final camera, drawing order, light, annual projection,
PNG writer, early receipt check, pose sharing and cache ownership.
The same control is `d0a5eb0` throughout. I kept an independent,
longer series for the dense crown. The earlier series measures other
sizes, states and the identical dense specimen, so both results matter.

### Cold PNG, 14 process pairs of eight draws per condition

Each timing cell gives **median / p95 / p99 / maximum**, in ms,
112 per side per row. The next column gives p95 change in ms, relative
change, then a 95% block interval for the change in ms. A negative
difference favours Lucent. The interval is for this difference,
not the absolute p95. The final column retains Aureole's aim and
review limits, adding the original 300 ms target on the dense row.

| Host + guest | Vesper | Lucent | Δ p95 · % · interval | Aim / review |
| --- | ---: | ---: | ---: | ---: |
| 2 | 113.65 / 182.87 / 218.96 / 241.14 | 98.55 / 159.06 / 196.22 / 206.42 | −23.81 · −13.0% · [−64.82, 17.58] | 220 / 350 |
| 218 dense | 319.67 / 451.63 / 586.37 / 698.77 | 249.15 / 427.78 / 533.64 / 873.38 | −23.84 · −5.3% · [−190.66, 62.41] | 300, 350 / 400 |
| 236 | 223.39 / 305.95 / 413.11 / 499.94 | 188.16 / 326.78 / 417.01 / 445.66 | +20.84 · +6.8% · [−45.02, 89.50] | 300 / 400 |
| 1,449 | 291.56 / 386.14 / 515.33 / 684.87 | 236.44 / 357.55 / 433.56 / 547.90 | −28.58 · −7.4% · [−138.95, 10.21] | 400 / 550 |
| 4,112 | 355.59 / 489.58 / 510.53 / 521.11 | 252.78 / 392.61 / 405.76 / 445.24 | −96.97 · −19.8% · [−149.97, −74.03] | 500 / 700 |
| 11,926 + 266 | 461.13 / 637.68 / 733.45 / 815.23 | 346.44 / 516.21 / 639.95 / 703.18 | −121.47 · −19.0% · [−177.63, −41.30] | 700 / 1,000 |
| 37,762 + 3,563 | 686.98 / 932.55 / 1,152.96 / 1,212.51 | 485.57 / 659.61 / 758.07 / 802.85 | −272.94 · −29.3% · [−336.53, −146.24] | 1,000 / 1,500 |
| 71,472 + 8,260 | 961.94 / 1,239.08 / 1,244.71 / 1,413.62 | 656.25 / 898.91 / 986.03 / 1,135.31 | −340.17 · −27.5% · [−388.86, −268.71] | 1,500 / 2,000 |

Six p95s meet their aims. The 236-node case misses by 26.78 ms
(8.9%). Six Vesper and nine Lucent draws exceeded 300 ms, two
and three exceeded 400 ms. All 14 block medians fell. That does
not settle the sign of the p95 change. The dense p95 exceeds even
the old review limit in this series. The slowest of the 112 new
dense images took 873.38 ms and used 870.63 ms of process CPU.
No job was deleted for being slow.

At 4,112 nodes the slower p95 limit of 700 ms was never crossed
and the tighter 500 ms line went from three crossings to none.
At 11,926 + 266 the 700 ms count fell from two to one.
At 37,762 + 3,563 the 1,000 ms count fell from two to zero.
At 71,472 + 8,260 neither edition crossed 1,500 ms. At this last
size the paired median difference is −315.52 [−361.13, −281.54] ms,
the slower Vesper block medians fall in all 14 comparisons, and CPU
median / p95 falls from 896.64 / 1,142.84 to 609.83 / 823.52 ms.
The median wall-minus-CPU difference fell from 59.16 to 44.23 ms.
The large decrease in CPU remains even with that delay accounted
for. Shared cache hits cannot explain this rendering improvement.

### Independent dense repetition

Seed `7fffffffffffffff`, step 45, 218 host nodes, 16 tips, moisture
one, no guest, no flower or fruit, voice zero, still air, first
phase. The body digest starts `b2011dbddf1420b0`. Both stills
expose 160 membranes and 28 other local deposits. The first
series has 112 pairs. The repeat has **24 new process pairs × 12**
and the same batch of warm redraws. The four figures are again
median / p95 / p99 / max in ms.

| Boundary | Vesper | Lucent | Paired median Δ [95%] | Δ p95 [95%] |
| --- | ---: | ---: | ---: | ---: |
| Cold wall | 320.66 / 467.59 / 534.63 / 749.46 | 241.64 / 380.16 / 493.69 / 531.69 | −78.12 [−84.76, −71.49] | −87.43 [−123.23, −43.09] |
| Cold CPU | 320.28 / 464.02 / 532.51 / 747.61 | 240.88 / 375.17 / 481.13 / 510.19 | −76.66 [−84.48, −71.81] | −88.85 [−120.18, −42.89] |
| Warm wall | 297.71 / 455.49 / 603.87 / 739.83 | 244.12 / 363.58 / 520.68 / 770.20 | −52.15 [−64.89, −43.41] | −91.91 [−143.75, −40.17] |
| Key only | 0.383 / 1.478 / 4.120 / 8.390 | 0.422 / 1.455 / 2.883 / 38.676 | +0.035 [0.005, 0.054] | −0.024 [−0.582, 0.410] |

The independent cold wall medians fell by 79.02 ms (24.64%),
the p95 by 87.43 ms (18.70%). All 24 block medians fell, by
31.01 to 128.18 ms. The median change across blocks with Vesper
first was −80.03 ms, with Lucent first −77.51 ms. Cold draws
above 300 / 350 / 400 ms went from 194 / 99 / 53 to 56 / 24 / 11.
Warm counts went from 140 / 72 / 36 to 55 / 19 / 10. The small
key has a modest paired penalty and one long outlier. That key still
scans a small body. Sharing it at this scale would alter neither
the design problem nor the expensive part of this workload.

**The 300 ms budget is open.** The longer cold series misses by
80.16 ms (26.72%). The 112-pair series misses by 127.78 ms
(42.59%). Its 70 / 31 / 16 counts fell to 19 / 9 / 6. The longer
series resolves a decrease that the wider series alone cannot.
Even the longer result exceeds the later 350 ms aim. A machine
sized around 300 ms would underestimate occupancy and the wait
behind two busy painters. Confirm the whole distribution under the
intended concurrency on the actual VPS before considering an
exception. No controller, display quality limit or cache budget
automatically adapts itself to these numbers.

The longer Lucent series has an absolute p95 sensitivity interval
of 347.88–424.50 ms, against 446.34–486.12 for Vesper. Removing
one whole pair at a time gives Lucent p95s of 376.43–388.64 ms.
Twenty-one of the 24 Lucent blocks had at least one draw above
300 ms. A single slow block does not account for the miss.

### Dense replication at the last executable revision

A fresh run of the 24 × 12 test on `9094660` and `d0a5eb0` has the
same specimen, projection per arm, image key, PNG size and file hash
as its counterpart in the previous 24 pairs. The renderer is unchanged.
Both arms took longer this time. The order and statistical conventions
are the same. Keep the runs separate.

| Boundary | Vesper | Lucent | Paired median Δ [95%] | Δ p95 [95%] |
| --- | ---: | ---: | ---: | ---: |
| Cold wall | 363.00 / 692.65 / 831.76 / 1,055.99 | 304.41 / 562.94 / 694.63 / 832.35 | −53.54 [−67.01, −43.01] | −129.71 [−204.45, −15.91] |
| Cold CPU | 361.89 / 691.32 / 822.34 / 1,040.01 | 302.15 / 562.10 / 694.50 / 802.12 | −54.11 [−67.07, −42.33] | −129.21 [−202.73, −11.26] |
| Warm wall | 344.49 / 630.35 / 703.88 / 735.69 | 261.37 / 510.32 / 668.31 / 734.05 | −77.31 [−91.48, −64.50] | −120.03 [−177.40, +3.21] |
| Key only | 0.348 / 2.248 / 5.231 / 10.030 | 0.443 / 2.393 / 3.662 / 4.939 | +0.054 [+0.039, +0.072] | +0.145 [−1.457, +0.762] |

215/288 cold draws and 23/24 process medians improved. Change
in process median ranged from −131.13 to +79.06 ms, with a median
of −45.14 ms when Vesper went first and −66.13 ms otherwise.
The pooled medians fell by 58.59 ms (16.14%). The p95 gain of
18.73% is almost exactly the relative gain in the first 24 pairs.
**The absolute miss is now 262.94 ms (87.65%)**. Counts over
300 / 350 / 400 ms went from 206 / 156 / 96 to 149 / 99 / 62
cold and from 210 / 138 / 91 to 101 / 58 / 34 warm.

Every Lucent process had at least one cold miss. All 149 cold
misses also exceeded 300 ms of process CPU. The slowest draw
took 802.12 ms of CPU. The largest elapsed excess over CPU time
in any Lucent draw was 53.33 ms. The median excess was 0.032 ms.
The cgroup throttle count stayed constant throughout. A wall clock
penalty outside the renderer cannot explain the size of this gap.
These aggregate observations do not identify why CPU cost varied.

### Additional temperatures and states

V is Vesper, L is Lucent. Each CPU (cold) and wall (warm) cell
gives the median and p95 in ms. The fifth numeric column reports
the median of the **paired differences in cold wall time** and its
95% interval. KiB refers to the actual encoded image, identical
across the 112 draws of one case on each side.

| Input | CPU V | CPU L | Warm V | Warm L | Paired Δ [95%] | PNG KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 113.58 / 182.89 | 98.57 / 159.08 | 103.13 / 181.83 | 81.33 / 140.06 | −16.73 [−19.10, −10.42] | 202.1 → 227.3 |
| 218 dense | 318.88 / 449.79 | 247.78 / 426.23 | 312.14 / 455.86 | 244.33 / 378.55 | −73.47 [−81.04, −59.45] | 276.7 → 315.8 |
| 236 | 223.41 / 305.92 | 187.95 / 324.25 | 201.48 / 330.90 | 169.65 / 246.27 | −35.53 [−42.29, −20.03] | 240.4 → 270.2 |
| 1,449 | 291.04 / 381.87 | 234.62 / 354.18 | 272.28 / 412.97 | 239.01 / 418.95 | −43.80 [−56.50, −37.12] | 223.0 → 250.5 |
| 4,112 | 351.84 / 474.92 | 249.32 / 376.33 | 348.30 / 514.43 | 238.01 / 401.48 | −98.12 [−111.65, −86.48] | 213.8 → 240.3 |
| 11,926 + 266 | 453.61 / 615.17 | 340.64 / 503.07 | 445.16 / 617.78 | 335.61 / 476.01 | −114.69 [−132.63, −103.12] | 221.6 → 249.5 |
| 37,762 + 3,563 | 654.70 / 848.62 | 461.23 / 634.60 | 727.85 / 976.28 | 520.76 / 708.93 | −198.72 [−217.35, −167.94] | 222.8 → 250.2 |
| 71,472 + 8,260 | 896.64 / 1,142.84 | 609.83 / 823.52 | 974.16 / 1,230.54 | 680.27 / 935.95 | −315.52 [−361.13, −281.54] | 211.2 → 237.5 |

The additional 19 states use exactly the same design and unit.
The cold times below are median / p95 / p99 / maximum. The
first interval is for p95 change, the second for paired change.

| Case | Vesper | Lucent | Δ p95 [95%] | Paired Δ [95%] |
| --- | ---: | ---: | ---: | ---: |
| `dry` | 188.1 / 301.0 / 342.2 / 534.3 | 158.4 / 298.7 / 310.4 / 340.0 | −2.3 [−84.6, 31.6] | −28.7 [−38.1, −16.9] |
| `middle` | 261.4 / 415.2 / 485.2 / 496.6 | 216.9 / 321.3 / 348.3 / 364.0 | −93.8 [−171.1, −28.0] | −37.7 [−51.2, −26.6] |
| `wet` | 323.0 / 438.8 / 516.2 / 609.1 | 281.7 / 466.9 / 554.4 / 575.3 | +28.1 [−41.5, 110.5] | −31.8 [−51.3, −18.2] |
| `voice0` | 298.0 / 444.1 / 673.9 / 693.8 | 241.1 / 375.0 / 410.0 / 667.7 | −69.2 [−279.7, −42.6] | −68.1 [−79.4, −49.8] |
| `voice5` | 306.3 / 473.3 / 508.4 / 649.6 | 247.9 / 403.1 / 446.4 / 472.8 | −70.1 [−134.6, −8.9] | −66.0 [−70.9, −50.4] |
| `voice6` | 316.1 / 449.8 / 559.0 / 732.0 | 251.7 / 368.0 / 424.6 / 426.8 | −81.8 [−178.8, −10.6] | −55.4 [−73.0, −37.3] |
| `scar` | 162.0 / 245.6 / 327.9 / 345.1 | 137.8 / 220.4 / 291.3 / 361.3 | −25.2 [−112.7, 21.7] | −22.6 [−29.6, −16.8] |
| `bloom` | 312.0 / 414.5 / 467.3 / 476.5 | 266.1 / 415.4 / 479.1 / 560.6 | +0.9 [−86.3, 22.8] | −44.2 [−56.3, −30.7] |
| `fruit` | 276.5 / 393.3 / 476.4 / 511.6 | 222.9 / 339.7 / 413.1 / 422.1 | −53.6 [−153.4, 12.6] | −43.8 [−60.4, −35.8] |
| `tipless` | 152.3 / 269.1 / 294.7 / 309.9 | 126.2 / 195.0 / 213.5 / 241.0 | −74.1 [−106.4, −18.1] | −19.0 [−27.9, −13.3] |
| `dead` | 135.2 / 186.6 / 227.0 / 273.8 | 109.1 / 168.0 / 194.9 / 280.5 | −18.7 [−53.0, 3.0] | −25.3 [−31.7, −20.0] |
| `seed00` | 187.4 / 279.9 / 305.9 / 372.8 | 193.7 / 293.5 / 331.1 / 483.1 | +13.5 [−14.8, 61.7] | +4.1 [−2.0, 11.9] |
| `seed40` | 195.4 / 310.7 / 435.1 / 465.6 | 196.5 / 341.7 / 369.6 / 414.9 | +31.0 [−81.9, 55.6] | +2.7 [−10.0, 10.0] |
| `seed75` | 205.3 / 281.2 / 302.8 / 329.7 | 197.3 / 323.9 / 469.7 / 480.9 | +42.6 [−15.2, 187.9] | +3.4 [−12.9, 11.8] |
| `seed100` | 198.8 / 275.7 / 374.2 / 551.0 | 203.3 / 315.4 / 433.3 / 501.0 | +39.7 [−48.8, 78.0] | +3.8 [−6.2, 15.5] |
| `phase0` | 319.7 / 456.8 / 599.2 / 720.0 | 275.7 / 383.0 / 452.3 / 458.8 | −73.8 [−216.2, −28.3] | −50.6 [−58.0, −32.2] |
| `phase1` | 309.9 / 468.7 / 577.0 / 590.6 | 258.7 / 386.3 / 471.6 / 481.3 | −82.3 [−173.6, −37.3] | −53.5 [−76.3, −41.4] |
| `phase2` | 312.0 / 438.7 / 526.6 / 537.4 | 250.6 / 391.1 / 477.1 / 481.3 | −47.5 [−135.4, 39.6] | −48.7 [−60.9, −40.1] |
| `phase3` | 316.7 / 453.9 / 550.7 / 550.8 | 260.8 / 415.4 / 534.5 / 583.4 | −38.5 [−135.3, 60.1] | −45.4 [−67.2, −35.7] |

The wet p95 increased by 28.05 ms. Bloom was within one millisecond
on that statistic. Both intervals include either sign. Across the
four seed controls the same Firstlight painter delivered identical
bytes while p95s rose by 13.52 to 42.65 ms. Even an unchanged
algorithm shows appreciable variation in this environment. Some
short tests on separate trees overlapped parts of the secondary
series (tips absent, dead, seeds, moisture and phase). I report all
of them. I kept large concurrent tests out of the extended dense
series and the latency experiments.

Counting each of the 27 inputs once, encoded size rose from
230,404 to 258,928 bytes at the median. The p95 is 276,902 bytes
in both, the maximum 283,387 → 323,399. All fit the 350 KiB budget.
This statement covers this matrix. Visual studies and delivery
cases also check their actual output. They cover a finite set of
organisms. The hard one-entry cache limit remains 1 MiB.

### Did other work slow down too

A single-threaded control bracketed each cold dense PNG with two
fixed costs. One is 80,000 sine and cosine products. The other
makes five masked RGB pastes into a 576 × 640 image, blurs it
and resizes to 288 × 320. Each operation runs once before and once
after. Alternate which one is nearest to the draw. Check their
actual outputs on both sides. Average the two observations of
each adjacent task. No normalization or filtering of draw times.
Twelve new process pairs with ten repetitions each alternated
which painter went first. A collector callback and boundary
samples were active in this separate study.

| Per draw, n = 120 each | Vesper | Lucent |
| --- | ---: | ---: |
| Wall ms, median / p95 / p99 / max | 317.18 / 439.84 / 516.19 / 555.57 | 258.54 / 383.84 / 715.97 / 729.71 |
| CPU ms, same order | 314.42 / 438.00 / 516.18 / 553.48 | 256.69 / 383.82 / 687.38 / 715.97 |
| Wall over 300 ms | 79 | 35 |
| Median range across process pairs, ms | 273.82–433.86 | 215.35–311.42 |
| Generation-zero collections during drawing | 24 | 12 |
| Longest total GC per draw, ms | 1.84 | 0.29 |
| p95 wall minus CPU per draw, ms | 4.70 | 5.65 |
| Spearman ρ with draw CPU time | .999 | .999 |
| ρ with nearby scalar work | .352 | .399 |
| ρ with nearby Pillow work | .436 | .584 |
| ρ with the sum of those two | .456 | .584 |

Paired wall change −53.96 ms [−72.91, −43.76], −17.25%.
The difference of p95s is −56.00 ms [−107.15, +9.18].
On CPU time these are −54.87 ms [−72.50, −44.17] and
−54.18 ms [−99.39, −6.73]. Lucent's 35 misses have nearby
Pillow work at 23.69 ms median vs 17.96 on the 85 within
budget. Omitting any one pair leaves its rank correlation
between .544 and .607. The within-process sign is positive in
all twelve Lucent processes. This is a useful diagnostic for
variation in the cost of the same operations on this host.

No measured draw had generation 1 or 2 collection, major faults,
charged block reads or writes, or a cgroup throttle count increase.
The longest Lucent draw took 687.38 ms of CPU plus 42.34 ms
elapsed beyond CPU time and had an ordinary neighbouring workload.
Another took 715.97 ms, virtually all CPU, with slower neighbours.
Neither had any GC during the draw. Thus the association cannot
explain individual misses or identify a physical cause. CPU time
accumulates even while instructions retire slowly. Faster delivery
and shorter disk waits cannot on their own recover this budget.

### Following one cold draw

[The painter profile](../bench/lumenflow_cost.py) places a stack
of clocks around real functions. Each revision uses its own worker.
Subtract the elapsed time of a nested call from its parent once.
I then combine these exclusive times **per draw** before computing
each median. Cells give Vesper / Lucent ms, four fresh pairs of six
draws. The same groups were used in [Vesper](VESPER.md). Geometry
now includes the separate fan posture. The two forms of coverage
accounting belong in one occlusion row, since the functions that
own the three blends changed. Each image had to match a preceding
unprofiled call of the same painter exactly.

| Exclusive group | first | dense | voice6 | scar | bloom | 11926 | 71472 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anatomy, light | 0.11 / 0.12 | 1.29 / 1.12 | 18.90 / 13.33 | 2.92 / 2.12 | 9.38 / 5.56 | 82.23 / 56.50 | 647.05 / 401.15 |
| Geometry, order | 0.38 / 0.45 | 11.93 / 12.58 | 44.32 / 23.35 | 13.00 / 12.30 | 39.37 / 33.00 | 109.58 / 34.92 | 119.55 / 59.29 |
| Wood, silver | 2.54 / 2.67 | 47.04 / 43.96 | 101.80 / 94.17 | 40.60 / 42.35 | 100.76 / 81.77 | 180.38 / 127.34 | 181.89 / 168.76 |
| Membrane, veins | 24.77 / 12.42 | 161.49 / 114.73 | 48.97 / 31.17 | 12.24 / 6.80 | 64.27 / 43.81 | 62.41 / 34.79 | 55.98 / 36.19 |
| Blossom, seed | — | — | 1.54 / 1.40 | — | 8.95 / 9.35 | 3.14 / 2.90 | 2.35 / 1.72 |
| Roots | 0.01 / 0.01 | 0.01 / 0.01 | 4.11 / 4.65 | 0.01 / 0.01 | 0.01 / 0.01 | 0.01 / 0.01 | 0.01 / 0.01 |
| Image buffers | 3.91 / 3.08 | 4.56 / 2.67 | 4.01 / 2.23 | 3.78 / 4.33 | 4.19 / 2.14 | 4.37 / 2.32 | 4.76 / 4.41 |
| Occlusion | 4.74 / 5.97 | 46.40 / 46.95 | 26.42 / 31.13 | 11.42 / 14.63 | 32.06 / 29.39 | 34.51 / 29.78 | 27.05 / 30.07 |
| Isolation, scatter | 15.08 / 19.41 | 28.02 / 29.62 | 33.29 / 28.46 | 17.25 / 17.54 | 24.86 / 27.02 | 27.82 / 24.81 | 21.99 / 23.90 |
| Room, halo | 19.13 / 23.16 | 21.87 / 22.99 | 23.59 / 21.79 | 21.48 / 23.64 | 20.74 / 23.93 | 21.97 / 22.66 | 25.07 / 21.19 |
| Water | 11.13 / 12.41 | 13.99 / 13.54 | 13.79 / 15.55 | 12.76 / 13.00 | 14.31 / 14.20 | 14.88 / 14.42 | 14.48 / 15.62 |
| Composite | 7.89 / 9.09 | 14.77 / 16.69 | 15.38 / 17.24 | 7.59 / 8.97 | 14.54 / 15.40 | 12.09 / 13.92 | 12.80 / 11.88 |
| PNG | 19.24 / 10.34 | 24.07 / 11.68 | 23.10 / 10.87 | 19.82 / 10.70 | 20.53 / 10.81 | 22.49 / 11.15 | 23.17 / 10.42 |
| Key | 0.21 / 0.30 | 0.42 / 0.46 | 3.59 / 0.20 | 0.95 / 0.16 | 2.27 / 0.14 | 14.92 / 0.15 | 113.50 / 0.14 |
| Remainder | 3.76 / 4.05 | 6.29 / 6.43 | 6.61 / 5.76 | 4.63 / 4.91 | 5.87 / 6.25 | 10.43 / 10.59 | 19.72 / 19.46 |
| Draw without key | 118.35 / 106.14 | 393.01 / 337.36 | 386.87 / 326.09 | 173.75 / 166.09 | 365.29 / 320.80 | 600.84 / 419.95 | 1147.68 / 817.42 |
| Total with key | 118.58 / 106.51 | 393.32 / 338.24 | 390.30 / 328.12 | 174.97 / 166.35 | 368.22 / 321.21 | 619.15 / 420.12 | 1243.81 / 829.02 |

The measured draw includes wrapper overhead. The key comes after
the picture. It has separate timing and **does** include reuse of
facts on the second through sixth calls where available. Clearing
the lazy optical tables does not kill a still-live structure. For
example the four first large Lucent keys took 113.83, 151.15,
168.38 and 114.60 ms. Reporting the pooled 0.14 ms as first use
would misrepresent a new tree. Repeated PNGs still went through
the complete painter.

| State | Patches | Leaves | Wood calls | Blossoms | Heads | Patch pixels, V / L | Blended pixels, L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| first | 6 | 5 | 2 | 0 | 0 | 332967 / 356536 | 199070 |
| dense | 188 | 160 | 29 | 0 | 0 | 1881870 / 2100948 | 1635821 |
| voice6 | 175 | 60 | 96 | 0 | 5 | 1006109 / 1031965 | 626505 |
| scar | 117 | 7 | 110 | 0 | 0 | 422953 / 430167 | 351388 |
| bloom | 177 | 84 | 79 | 14 | 0 | 1125279 / 1181908 | 672439 |
| 11926 | 263 | 72 | 182 | 0 | 9 | 930537 / 970243 | 634118 |
| 71472 | 318 | 64 | 248 | 0 | 6 | 765484 / 801183 | 502190 |

The two arms agree on these counts of biological drawings and
deposits. A wood painter can visit a base without laying down a
tile. A tile can include empty corners. Vesper passed each full
rectangle to the three blends. Lucent kept 188 complete deposits
for the dense plant but made 229 pairs of surface and light pastes
on its smaller rectangles. Their area is 77.86% of Lucent's full
local area. The area reduction does not guarantee a time saving.
Occlusion took 0.55 ms more here. Time in the two light and
coverage operations moves between the internal method names.

The largest change on this crown is the membrane group, down
46.76 ms (29.0%). The old pair of meshes and the turn covered
2,991,676 and 1,373,502 samples across 480 transforms. The new
wash uses 160 affine transforms on 1,335,912 samples. Median time
inside these calls fell from 59.85 to 6.18 ms. The shared thread
work rose from 16.55 to 24.93 ms. The two changes describe part
of the leaf total. Conversely at 71,472 nodes, the anatomy and
light group accounts for a much greater share than leaves. There
the work follows ordered graph size even when relatively few tips
remain visible.

### Which pixels and which instructions

The preceding table follows Vesper's groups. A second experiment
asks where the leaf time went. It uses three separate interpreters
per matched input, in all six orders. A fresh copy of the exact
checkpoint (`1468ee3`) lies between the two editions in the
following tables. All three execute their own high-level painter
and clear their own derived tables before each rendering. Each
child first establishes a reference, then produces five complete
unprofiled draws and five complete instrumented draws. The order
of the two sets alternates. The diagnostic has no post-draw key.
That gives 30 readings of each kind per edition per fixture.
I used the dense crown, first leaves and the two large bodies
with 11,926 and 71,472 nodes.

Every draw had to match its own control. The first two editions
also match each other on every file. The monitor records nested
function entries and selected Pillow primitives. It subtracts child
clocks from their enclosing clock before summing for a draw. The
root retains the time between calls. Every draw reconciles to the
nanosecond and the counts and operand sizes must repeat. Python
allocation, dispatch and counting still cost time, especially around
short line segments. No median correction is applied. The production
budget uses the separate uninstrumented series.

| Median on dense in ms | Vesper | Exact | Lucent |
| --- | ---: | ---: | ---: |
| Draw without hooks | 339.87 | 363.58 | 260.70 |
| Draw with hooks | 385.41 | 406.12 | 329.27 |
| Leaf group including blade and table setup | 161.76 | 171.96 | 116.03 |
| Geometry of individual blades | 3.96 | 4.15 | 2.58 |
| Tile excluding nested named scopes | 64.01 | 62.58 | 10.43 |
| Fixed relief, all calls | 9.13 | 9.00 | 2.89 |
| Projected shade | — | — | 46.94 |
| Surface threads with their geometry | 17.72 | 16.13 | 25.34 |
| Transmission | 20.69 | 18.57 | 13.54 |
| Leaf owner outside these scopes | 44.47 | 46.17 | 10.85 |
| Wood group including sections | 58.77 | 62.95 | 49.01 |
| All deposits | 43.76 | 48.31 | 44.84 |
| Scatter | 13.12 | 10.67 | 12.79 |
| Transfer to isolated light | 13.77 | 11.78 | 11.11 |
| Ripples | 5.69 | 5.32 | 5.82 |
| Reflection | 8.41 | 7.57 | 7.41 |
| Over the background | 13.49 | 10.99 | 14.17 |
| PNG | 22.75 | 21.64 | 10.80 |

A leaf group includes time inside the drawing primitives. For
example, the tile in Vesper includes its two meshes but excludes
the separately named relief. In Lucent the tile returns the
turned coordinates. The new shade routine handles the surface.
Threading the veins now writes to both pigment and transmission
fields in the same pass. Some time moved between scopes. The
new shared pose has 16 calls and costs 0.15 ms. The exact
checkpoint has a slower observed whole draw on this crown,
despite a reduction from 29.79 to 24.45 ms inside the tile
outside all its observed children. On 71,472 nodes the three
unprofiled medians are 1,011.54, 780.57 and 746.90 ms.

| Selected operand views on dense | Vesper ms | Lucent ms | Calls V / L | Samples or vertices V / L |
| --- | ---: | ---: | ---: | ---: |
| Leaf mesh | 29.55 | — | 320 / 0 | 2,991,676 / 0 |
| Leaf affine | 24.17 | 5.32 | 160 / 160 | 1,373,502 / 1,335,912 |
| All leaf transforms | 54.90 | 5.32 | 480 / 160 | 4,365,178 / 1,335,912 |
| Leaf polygons | — | 11.92 | 0 / 960 | 0 / 26,796 |
| Leaf lines | 10.63 | 9.57 | 2,586 / 2,654 | 25,207 / 23,341 |
| Leaf blur | — | 12.25 | 0 / 160 | 0 / 1,335,912 |
| Leaf conversions | 6.33 | 7.27 | 320 / 320 | 2,233,668 / 2,671,824 |
| Wood polygons | 14.07 | 8.67 | 380 / 190 | 25,014 / 12,334 |
| Wood blur | 6.33 | 5.90 | 22 / 22 | 748,953 / 748,953 |
| Surface and light blends | 34.15 | 30.75 | 376 / 458 | 3,763,740 / 3,271,642 |
| Coverage blends | 7.94 | 7.53 | 188 / 229 | 1,881,870 / 1,635,821 |
| Final two direct resizes | 11.66 | 12.69 | 2 / 2 | 225,998 / 282,302 |
| All resizes | 24.81 | 25.68 | 28 / 28 | 1,311,234 / 1,427,910 |
| All new images through Image.new | 12.87 | 8.18 | 751 / 592 | 15,851,389 / 14,709,337 |
| All explicit copies and crops | 7.27 | 4.44 | 171 / 161 | 3,806,427 / 3,797,909 |

These are overlapping views. The sample counts use output area,
or nominal source area for a paste. For a polygon or line they
count the supplied points. Neither image allocation nor the memory
bus is measured by multiplying area by a fixed byte count. A crop
may allocate. A blur has several internal passes. A paste may be
clipped at the boundary. Tables made by `membranes` and the two
`pigments` cost 2.38 vs 2.24 ms. Loading all 376 local palettes
took 6.01 vs 4.82 ms. The palette alone is a poor candidate
for closing the remaining gap. The cost of the new light mask
and the additional copies inside strip selection is included.

Paired by iteration within the diagnostic, the median instrumented
minus plain dense draw was +39.67, +13.16 and +74.36 ms across
the three editions. For Lucent that is +26.92% by median ratio.
The same contrast ranged from −5.53% on the large fixture
to +8.97% at 11,926. Even the sign can change with run order,
background load or collection placement. The process high-water
medians for the dense children were 51.06, 51.34 and 52.20 MiB.
They include fixture generation, reference, both sets of draws
and previous allocator peaks. Standalone incremental memory figures
come from a different experiment.

## Exact changes before and alongside the new art

### Reading a body

There are three distinct reuse decisions. A cached semantic key
can outlive a reader. A painted PNG can be evicted while the same
body stays alive for many hours. The database must still verify
its own actual predecessor when the clock advances.

1. [The wire identity](../flow.py) is Vesper's. SHA-256 starts with
   the digest of a compact JSON header containing the seed, step,
   generation, parent seed, lineage blooms, all life statistics,
   node count and host seat or null. Each ordered node whose four
   coordinates and angles are built-in floats contributes an F tag
   and the original big-endian fields. Parent −1 represents only the
   root. The node record also includes birth step, order and tissue
   state. An integer in any of the four positions selects J and
   the full JSON record digest. This preserves even integers beyond
   binary64 precision. The guest contributes its own complete digest.
   An absent guest contributes no trailing digest.
2. The derived tip index must enumerate exactly the active nodes
   encountered in that same order. It contributes no extra bytes.
   Count dead wood in the host during the traversal. Supply this
   number separately to the voice, description and back of the
   instrument. A miss takes the ordinary scan. The mere absence of
   active tips cannot establish death.
3. Storage still validates topology, field ranges, the connection
   to the prior life, the actual transition and the observed clock.
   A render identity cannot authorise a write.

A mutable object hidden inside a frozen record would invalidate
the second step. Nodes, stats, bodies and seats use frozen slots.
Publication of [snapshot facts](../snapshot.py) requires exactly
the model classes, exact immutable containers and primitive fields
through the guest. The address identifies a slot. The weak witness
must resolve to the **same living object** under the lock. A new
equal body traverses the graph again. This contract covers normal
publication and the model's APIs, including objects read from disk.
It assumes trusted application code respects frozen objects.

The owner holds the object through publication. A second worker
waiting for that object joins its in-progress future. Neither
the traversal nor the wait holds the registry lock. Failure wakes
the waiters and clears the entry. Only at 512 or more nodes across
the pair do up to 32 weak entries retain a digest and a count.
An expired weak reference can occupy a slot until reuse or eviction.
No graph, text, water reading, time, image or exception is retained
by those slots. Cache lifetime is independent of the 900 s PNG
limit. The time for a cold body of size N is O(N). A successful
witness lookup and the remaining constant-size grown key are O(1).
The front, description and instruments can still examine active
tips and annual records. Keep them on the bounded worker path.

In a focused 32-pair trial on 71,472 nodes plus 8,260 guest nodes
I made a **new owner** per cold reading. Vesper's cold median was
92.709 ms. The checked first traversal took 101.623 ms. Repeating
a full key on that owner took 100.645 and 0.030 ms respectively.
The combination of key, face and description after that reading
fell from 110.766 to 0.210 ms. These are exploratory medians,
with the earlier optical domains, for the change in reading cost.
A fresh hour, a replacement object and an eviction can all pay
the cold cost. Large lookup gains are most relevant to bursts
of readers, alternate winds and attempts to reuse a receipt.

### Writing one clock step

One huge native JSON call can compete with the scheduler even
inside a worker. [The active writer](../body_json.py) keeps the
standard field order, separators, integer spelling and float
conversion. A batch has at most 128 nodes per call to the standard
encoder. Separate headers are always new. Host and passenger have
separate arrays of spans under a common cap of 1,024 pairs of
offsets. Beyond the cap, encode normally in the same small blocks.

Read the predecessor text from SQLite. Compare the exact proposed
predecessor by identity with the verified current body and check
the complete SHA-256 of that text, streamed as UTF-8. Only the
writer's own offsets and a full block of the **very same frozen
nodes in the same positions** permit copying a substring. Numeric
equality alone would equate `1` with `1.0` and `0.0` with `-0.0`.
A freshly decoded row has no offsets. An unknown spelling can
be read and verified without guessing where its nodes start.
On a miss the existing decoder and validation path run. Partial
blocks are always re-encoded.

Compare the actual row again inside `BEGIN IMMEDIATE`, including
the predecessor timestamp and moisture for a growth step. Commit
the state, accrual, annual record and events together. Publish the
new offsets only after the commit. The record refers to the same
current body held by the writer, plus a digest and those bounded
offsets. It retains no old JSON. Succession drops the index. A
failed write leaves the prior spans usable only against the prior
document. Fresh startup and eviction require no persisted index.
Reading, validating and assembling a very large record still take
linear time and transient space. This change limits individual
encoder calls. It does not bound the duration of a SQLite operation
or of the final join and binding of a full document.

### Geometry without changing coordinates

[The first pass](../jadeweave/anatomy.py) reads nodes backwards.
At each index its child information is complete. A zero count
identifies a terminal, including a dead or guest terminal. Otherwise
the count is already the sum of child counts. The last matching
assignment in this direction picks the **first** eligible continuation
in birth order. A later branch cannot silently rename the older
path. Inclusive comparisons replace equal extrema on the way back,
so that even the sign of a first zero is retained.

When the origin is a float, factor the repeated multiplication
of that origin by 1/8. Keep the two scaled operands of the difference
in the original order. Two integer operands still subtract exactly
before scaling. A positive camera factor preserves extrema, so the
fit can use those bounds before projecting positions once. Keep
the crown reserve of every terminal and its passenger, including
when no green leaf remains. Radius evaluation can be shared along
a run only while its support count is the same. Chord length and
tangent computations keep the actual short-segment and cusp cases.

The neutral foliage painter retains its curved two-panel sampler.
Share at most 128 schedules of integer rows, and reuse each strip's
last section as the next first section. A schedule is independent
of a blade's profile. Each nonempty fan reads its original three
tip-local random draws once. Every slot retains its separate stream
and ordering. No stream is advanced for the benefit of another
tip. The tests compare the old floating-point results and component
draws, including wind, passengers, wet, dry and masked controls.

A 483-case section replay compared 775,865 cross sections before
and after exact geometry work. The ordered digest was
`13f38f7ec2daafa9ae6506927ce77de2456744c82f045bc33f240fb55dee0648`.
A second checkpoint before the new image recipe reproduced the
entire pinned image set at 1,452/1,452. That equality applies at
the checkpoint. The current projection has deliberate differences
described below.

### Three optical buffers

The neutral painter and the working [plate](../jadeweave/composition.py)
still walk back to front. In units of one, for each incoming RGBA
patch with alpha a, colour C and unassociated emission E, update

$$
M' = aC+(1-a)M,\qquad
V' = aE+(1-a)V,\qquad
A'=a+(1-a)A.
$$

Pillow rounds these blends in byte space. An unlit foreground
with a positive alpha still darkens the previous V. At a = 0
the operation is the identity even with byte rounding. Keep full
patches for the organ observer. For areas at least 18,000 working
pixels and both sides greater than 66, take disjoint bands up to
52 rows high and blend only the nonempty alpha rectangle within
each band. All three buffers use identical positions. A diagonal
limb can be almost entirely transparent in its large bounding box.
At small sizes the scan, crops and Python calls cost more than
three simple blends. I tried full-box trimming, different strip
directions, a range of band heights, a packed light/alpha plane
and tighter blur support. The disjoint pointwise operation is easy
to audit. Replaying all 85 optical controls through it preserved
every patch ledger, all 510 intermediate images and all 85 PNGs
at the same recipe.

Let the background be B. Direct light arrives as

$$
\operatorname{screen}(M+(1-A)B,V)
 = \operatorname{screen}(M,V)+(1-A)(1-V)B.
$$

Compute the lit material and extinction before resizing. Use the
same nonnegative kernel on each term. The diffuse field sees only
surviving V. Scattering the unoccluded sources earlier, or merging
their hue with the reflective pigment, would allow a hidden flower
or an unlit scar to generate light. Neither is a safe optimisation.

### Encoding the new RGB images

The current [room writer](../aureole/portrait.py) takes an 8-bit
RGB image. The first `floor(3h/4)` rows use PNG Up. Subsequent
rows use Sub. The upper predictor is zero on row zero. The left
predictor starts at zero in each of the last rows, even at the
change of filter. The byte difference is modulo 256. Reversing
the same recurrence recovers every colour exactly. One raw row
stride of `3w + 1` leaves space for each selector. A single level
one `Z_RLE` stream, one IDAT and the usual PNG chunk machinery
complete the file. Tests reverse the rows independently as well
as checking Pillow's decoder, CRCs, output mode and stream position.

In the encoder-only confirmation on 85 earlier folded exposures
I alternated both writers on the *same* RGB input. There were
four repetitions per case, 48 for Dense, 384 pairs in all.

| Writer | Median wall ms | p95 wall ms | Dense CPU median ms | KiB p50 / p95 / max over 85 |
| --- | ---: | ---: | ---: | ---: |
| Prior Pillow save | 19.64 | 43.17 | 19.75 | 227.17 / 256.11 / 277.15 |
| Up then Sub | 10.32 | 23.49 | 9.79 | 248.28 / 276.20 / 302.88 |

This trades bandwidth for CPU. It preserves decoded pixels, changes
file bytes and has an observed long tail of its own. The full
portrait experiments below include the encoder. Fixed predictors
do not select a different quality on a slow host. The room and
section use this writer within their new domains. Seeds, archived
portraits and historical controls keep their own writers.

## One or two occupied image slots

These are the older [barrier jobs](../bench/jadeweave_cost.py).
They paint a real resident body with one or both wind settings.
The keys are synthetic and distinct, prepared before the clock.
The cache starts empty every round. No reading has to hash or
describe the plant here. In particular a synthetic key cannot give
Lucent the verified live body facts that let two public readers
borrow a pose. The two large reads use the analysis lock and can
both run to completion. The workers still overlap in later phases.

For each revision, six new processes of four rounds. One collection
after fixture assembly, no collector changes inside the workload.
Each cell of the two timing columns is wall median / p95 / max in
ms to **finish the round**, including all admitted jobs. The 24
rounds have only six independent starts. I use no interval estimate
for them. RSS is in MiB. The last two columns give median / largest
increment of the six sampled peaks over each process's own loaded
baseline. An outside reader samples resident pages on a 2 ms wait.
The historical process high water is a separate observation.

| Host | Jobs | Vesper wall | Lucent wall | Vesper Δ RSS | Lucent Δ RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| 218 | 1 | 491 / 716 / 735 | 383 / 679 / 708 | 25.45 / 25.47 | 25.93 / 25.93 |
| 218 | 2 | 947 / 1,386 / 1,407 | 692 / 938 / 946 | 49.70 / 50.30 | 50.03 / 51.81 |
| 37,762 | 1 | 998 / 1,228 / 1,322 | 775 / 1,127 / 1,185 | 31.78 / 31.79 | 31.83 / 31.99 |
| 37,762 | 2 | 1,998 / 2,644 / 2,746 | 1,358 / 1,640 / 1,865 | 61.20 / 61.76 | 62.12 / 62.63 |
| 71,472 | 1 | 1,420 / 1,816 / 1,983 | 982 / 1,375 / 1,575 | 37.91 / 39.21 | 39.57 / 57.61 |
| 71,472 | 2 | 2,758 / 5,440 / 5,641 | 1,943 / 2,505 / 2,530 | 72.61 / 73.76 | 75.37 / 75.73 |

With the largest body and its 8,260-node guest the loaded median
dropped from 50.68 to 47.54 MiB. The two-job high water over the
entire process reached 123.73 vs 122.77 MiB. The largest increases
in that high water during Lucent painting were 57.54 MiB for one
job and 75.47 MiB for two. The sampled increments were below
64 / 160 MiB in all these workers. **Keep the headroom.** One
single-job process used an extra 57.61 MiB where the other five
used 39.55 to 39.94. The aggregate increase above a smaller loaded
baseline can be *higher*. Neither the byte cache nor an isolated
worker peak bounds RSS in a long-lived service.

### Wakes during these same jobs

One millisecond probe, Vesper → Lucent. Median of the per-round
p95s, slowest round p95 and single worst wake, all in ms. The two
count columns give total observations then strictly over
15 / 30 / 50 / 100 / 200 ms. Each overrun causes one late
observation. Total counts depend on the time the rounds took.

| Host · jobs | Typical p95 | Largest p95 | Worst | Vesper wakes | Lucent wakes |
| --- | ---: | ---: | ---: | --- | --- |
| 218 · 1 | 3.61 → 3.71 | 7.26 → 8.08 | 38.85 → 42.38 | 5,879 · 24 / 3 / 0 / 0 / 0 | 4,677 · 12 / 4 / 0 / 0 / 0 |
| 218 · 2 | 5.36 → 4.60 | 9.83 → 7.55 | 86.83 → 79.95 | 9,091 · 58 / 15 / 8 / 0 / 0 | 6,848 · 31 / 6 / 3 / 0 / 0 |
| 37,762 · 1 | 5.80 → 5.09 | 8.15 → 10.75 | 55.53 → 111.44 | 8,933 · 38 / 6 / 3 / 0 / 0 | 7,413 · 56 / 16 / 7 / 1 / 0 |
| 37,762 · 2 | 9.37 → 7.43 | 14.06 → 10.43 | 131.87 → 102.47 | 12,311 · 232 / 40 / 16 / 2 / 0 | 10,253 · 99 / 17 / 6 / 1 / 0 |
| 71,472 · 1 | 6.50 → 5.52 | 9.07 → 7.65 | 97.62 → 168.88 | 11,870 · 85 / 21 / 8 / 0 / 0 | 9,498 · 70 / 14 / 5 / 1 / 0 |
| 71,472 · 2 | 9.90 → 7.83 | 19.64 → 11.66 | 108.48 → 135.78 | 15,901 · 404 / 74 / 19 / 2 / 0 | 13,143 · 173 / 49 / 15 / 3 / 0 |

All 144 Lucent round p95s stayed within 15 ms in this experiment.
There were still six wakes above 100 ms against four on Vesper.
In particular a single large job can coincide with a worse pause.
The two-wind comparison on the oldest organism alone cannot certify
the response of an interaction. Its callback and concurrent state
read are absent. They have separate experiments below.

### Identical requests, expiry and eviction

Each of four starts per side and body measures one identity in a
worker thread and eight simultaneous calls on the resulting key.
In all 72 starts there was **one** painter call, **seven** joins
and **32** subsequent hits, each of those including another threaded
identity. These hits total 128 per row and revision. The first
column of times gives the initial group median. Warm cells give
median / p95 / p99 / maximum from asking for a key to having the
complete cached bytes. All in ms.

| Host | First group V → L | Vesper warm | Lucent warm |
| --- | ---: | ---: | ---: |
| Seed 75% | 279 → 285 | 0.179 / 5.482 / 25.600 / 38.414 | 0.175 / 1.138 / 2.676 / 3.057 |
| 2 | 166 → 191 | 0.195 / 0.610 / 1.313 / 1.423 | 0.257 / 2.040 / 7.355 / 13.217 |
| 218 | 492 → 410 | 0.430 / 1.269 / 4.214 / 5.135 | 0.369 / 1.225 / 3.456 / 3.600 |
| 236 | 354 → 250 | 0.343 / 2.086 / 3.611 / 7.457 | 0.403 / 1.190 / 1.594 / 2.199 |
| 1,449 | 412 → 336 | 2.798 / 7.790 / 9.800 / 11.752 | 0.117 / 0.699 / 2.004 / 2.920 |
| 4,112 | 490 → 436 | 5.783 / 11.925 / 17.827 / 20.933 | 0.149 / 1.181 / 1.594 / 1.633 |
| 11,926 | 703 → 537 | 12.471 / 33.923 / 84.900 / 92.325 | 0.224 / 1.645 / 2.430 / 6.010 |
| 37,762 | 880 → 791 | 57.690 / 85.439 / 133.118 / 169.108 | 0.145 / 0.731 / 2.114 / 3.784 |
| 71,472 | 1,296 → 991 | 118.255 / 205.178 / 251.619 / 271.673 | 0.122 / 0.800 / 1.899 / 1.950 |

On the last row the Vesper identity alone takes 118.237 ms at
the median, the lookup 0.010 ms. The Lucent figures are 0.117
and 0.002 ms. This includes the return from a worker thread.
The lookup is not where the large saving comes from. At two
nodes there is no fact reuse and the warm tail actually grew.
The processes, rather than the individual calls, limit inference.

In a fresh cache the clock then reaches exactly 900 seconds.
That entry must miss. Insert 33 distinct keys with independent
byte copies of the original PNG, evict the earlier entry and
request it again. The expired and evicted draws have to reproduce
the PNG. A representative dense byte cache now holds 25 of those
objects (8,084,975 bytes) instead of 29 (8,218,223). The 236-node
case holds 30 instead of 32. The 75% seed still holds 30 and the
others 32. No cap changed. Expiry / eviction medians for the largest
host were 1,091 / 1,226 ms in the control and 827 / 855 ms here.
These are real misses on request. The independent durable receipt
can avoid making such a request at all.

## Sixteen guilds

### The inherited comparison

[The old driver](../bench/jadeweave_delivery.py) stages each clock
at one minute short of its next hour. In particular it moves the
maintenance marker forward, so this run **excludes** the hourly UTC
sweep. It captures the actual requests of the due metabolic pulse and
then dispatches those requests through the ordinary bounded outbox.
The second clock stops after the last mocked reply. This deliberately
separates the two costs. The live scheduler releases a guild's request
without awaiting the picture. The biology does not wait behind sixteen
network acknowledgements.

In the first campaign both versions still allowed an installed
destination to publish with no observation session. A later
disconnect fix correctly stopped such a send. The first pool
pilot on `2305dfb` caught this at the assertion for sixteen initial
uploads. The original driver also failed on its own. I kept the
failed pilot separately and corrected the setup in `325c67e`.
For Lucent establish visibility before the first publish, keeping
its civil time fixed through the three unchanged rounds. Restore
the ordinary clock before advancing. Cache age and elapsed timers
still run. Likewise, the [quarter test](../bench/aureole_quarter.py)
starts each group of identical requests at its specified civil
instant with zero prior observed decay. No delivery guard is
disabled. The Vesper source and the expected images, counts,
inputs, calendar changes and skips of each test stay fixed.

Both sides start at these node counts, in order.

```text
1 1 1 1 2 5 14 218 236 265 647 1149 1449 2092 4112 11926
```

There are four closed seeds and twelve grown states. The starting
clocks are identical. In every process the initial publication had
16 uploads. The three unchanged rounds saved all 48 renderings and
all 48 uploads, including 36 grown portraits. The next three advances
had 42 real paints, 42 static uploads and 42 edits. There were no
byte-cache hits, shared jobs or animations during those advances.
The foreground and passenger histories, actual projection inputs and
ending body digests agree across the pair. The programme refuses an
incomplete round.

The first complete series ran 16 process pairs at each of three due
hours. The table gives median / p95 / max in ms across 48 results.
The last column is the median of the 48 matched differences with
a process-pair interval.

| Interval | Vesper | Lucent | Paired Δ [95%] |
| --- | ---: | ---: | ---: |
| Due biology | 328.52 / 611.92 / 619.94 | 210.79 / 368.38 / 391.65 | −136.51 [−167.77, −107.44] |
| Through delivery | 3,434.29 / 4,409.16 / 5,197.34 | 2,651.46 / 3,186.56 / 4,445.90 | −743.91 [−1,020.27, −444.60] |

The independent medians differ by −782.83 ms (−22.79%, interval
−1,007.13 to −478.14 ms). Forty-three matched hours were faster.
The p95 difference is −1,222.60 ms [−2,019.24, +62.36]. Only the
central tendency is clearly resolved in this table. The Lucent median
exceeds the strict 2.40 s budget by 251.46 ms (10.48%). 36/48
advances exceeded that line, down from 48/48. Computing the median
of the three hours in each process first gives 3,501.69 vs
2,640.25 ms. Thirteen of sixteen Lucent process medians missed.

| Other observations | Vesper | Lucent |
| --- | ---: | ---: |
| Initial publish, median ms, n = 16 | 3,839.60 | 3,134.84 |
| Unchanged dispatch, median / p95 ms, n = 48 | 39.72 / 102.41 | 12.00 / 35.78 |
| Hour 1, 2, 3 median through delivery, ms | 3,623.88 / 3,481.04 / 3,163.63 | 2,832.27 / 2,599.94 / 2,615.67 |
| Union of paints, median / p95 ms | 3,032.95 / 4,128.91 | 2,401.06 / 2,893.90 |
| Fraction of each total covered by paint, median | 89.7% | 91.4% |
| Time outside that union, median ms | 344.55 | 227.99 |
| Sum of painter times / union, median | 1.928 | 1.907 |
| Union of mock sends or edits, median / p95 ms | 0.493 / 1.146 | 0.401 / 1.247 |
| Initial bytes uploaded per process | 3,736,957 | 4,085,062 |
| Bytes uploaded per three advances | 9,541,053 | 10,626,048 |

Within an hour the union counts each instant only once, including
when both jobs are drawing. I measured elapsed intervals, including
stalls. The overlap ratio describes concurrency. It is not a measure
of CPU utilisation. Across the complete worker, setup included, the
median process CPU / wall ratio was 1.244 vs 1.225. **Painting alone
occupied a median of 2.40 seconds of elapsed time.** Eliminating even
all mock send time would not meet the budget. The measurements point
to image cost and contention. They do not predict the duration of a
Discord upload, especially with the additional 1,084,995 bytes over
the three advances. Keep the queue and cache limits. Allow for a
slow last picture and run simultaneous interactions on the target
machine before accepting any deviation.

### Three hours after the session correction

Same 16 fresh process pairs and 48 due hours per revision on
`9094660` versus `d0a5eb0`. All initial and changed upload counts and
bytes, every input and final digest, every portrait input batch,
each of the 48 unchanged skips, misses and joins match the same
revision's first campaign. Two Lucent runs ended with 8,077,897
bytes resident in the bounded cache and fourteen with 8,068,570.
The earlier split was one and fifteen. A completed cache entry is
inserted when its paint finishes. Order can affect the set still
resident after 42 uploads into a 32-entry budget. All 32 Lucent
starts observed either of the same two totals within 8 MiB.
The count of paintings and the total payload did not change.
Neither set of elapsed times is a deterministic record.

| Interval, median / p95 / max ms | Vesper | Lucent | Paired median change [95%] |
| --- | ---: | ---: | ---: |
| Due biology | 427.70 / 783.62 / 873.52 | 283.53 / 535.27 / 730.18 | −134.05 [−208.89, −38.94] |
| Through delivery | 4,586.94 / 7,409.61 / 9,758.59 | 4,490.57 / 6,085.04 / 6,818.56 | −436.06 [−1,130.30, +421.15] |

**The median exceeds 2.40 s by 2,090.57 ms (+87.11%).** Only one
advance finished under 2.40 s and all 16 Lucent process medians
missed. Using the three-hour median in each process first yields
4,586.94 vs 4,559.59 ms. Twenty-eight hours finished sooner.
The difference of pooled medians is −96.37 ms (−2.10%,
[−1,632.63, +717.99]). The p95 change is −1,324.57 ms
[−3,827.41, −84.43]. The clearer biological gain of 144.18 ms
between the medians does not establish a comparable end-to-end gain.

| Other observations | Vesper | Lucent |
| --- | ---: | ---: |
| Initial publish, median ms | 5,577.75 | 5,056.25 |
| Unchanged dispatch, median / p95 ms | 60.22 / 155.80 | 15.41 / 51.04 |
| Hour 1, 2, 3 median through delivery, ms | 4,883.40 / 5,242.05 / 4,194.68 | 4,615.01 / 4,488.39 / 4,351.05 |
| Union of paints, median / p95 ms | 4,107.62 / 6,553.70 | 4,130.34 / 5,691.63 |
| Share of each hour covered by paint, median | 90.26% | 92.85% |
| Time outside that union, median ms | 474.87 | 314.25 |
| Sum of painter times / union, median | 1.931 | 1.913 |
| Union of mock sends or edits, median / p95 ms | .502 / 3.426 | .550 / 1.709 |
| Worker including setup, CPU / wall median | 1.222 | 1.202 |

In 42 of 48 Lucent hours the union of **just** the real painting
intervals is already at least 2.40 s. Even a free database could
not bring those particular intervals under the target at unchanged
painting cost. These intervals include time asleep or preempted
inside the painter. The full workers spent more process CPU time
in both revisions than in the first campaign (24.48 to 31.63 s
in Vesper and 20.68 to 30.53 s in Lucent, medians). CPU quota
throttling did not increase in this trial. Do not equate that
observation with fixed execution speed.

### Twelve fully observed hours

[The extended run](../lab/batches.py) connects all sixteen, publishes
the population, replaces the byte cache, then checks the 48 unchanged
requests. Each of eight fresh pairs visits 720 actual metabolic ticks
per arm. [The clock](../lab/transport.py) advances by one minute each
time. Only the wall clock sleeps are absent. The first 59 ticks of each
hour have their own counter. The last tick must start without pending
pictures and request exactly one portrait per guild. It uses the same
split at the request point as the three-hour comparison. All entries
are ms. The two middle columns show median / p95 / max over 96 hours
per revision. The last column pairs hours within the same process pair.

| Interval | Vesper | Lucent | Paired Δ [95%] |
| --- | ---: | ---: | ---: |
| 59 prior checkpoints, wall | 2,228.62 / 3,412.00 / 4,079.45 | 1,999.59 / 3,318.77 / 4,216.81 | −222.68 [−432.76, +6.13] |
| Due biology, wall | 334.38 / 531.28 / 678.83 | 200.31 / 381.27 / 471.93 | −128.62 [−152.92, −99.44] |
| Due biology, CPU | 299.71 / 462.05 / 595.10 | 163.75 / 323.99 / 446.61 | −137.00 [−149.00, −112.88] |
| Due delivery alone, wall | 3,095.95 / 4,141.66 / 5,052.29 | 2,473.07 / 3,371.48 / 3,801.39 | −541.65 [−629.74, −401.87] |
| Due through delivery, wall | 3,447.64 / 4,610.73 / 5,444.32 | 2,677.80 / 3,566.52 / 4,182.71 | −678.82 [−901.86, −574.76] |
| Due through delivery, CPU | 4,632.05 / 5,974.53 / 7,155.89 | 3,518.64 / 4,807.31 / 5,263.93 | −968.04 [−1,116.04, −740.90] |

At the due tick the difference of wall medians is −769.84 ms
[−893.69, −621.27]. The difference of p95s is −1,044.22 ms
[−1,727.05, −442.28]. 83/96 paired hours were faster. The count
over 2,400 ms fell from 95 to 76. All eight Lucent process medians
still exceed that threshold, ranging from 2,499.03 to 2,994.49 ms.
Adding the measured work of all 60 ticks within each hour gives a
median of 5,787.59 vs 4,880.23 ms. The first 59 checks are spread
across nearly an hour in service.

Every pass had the same initial and final body fingerprints, all
thirteen readings of portrait inputs and samples, annual records and
life event digest. The final in-memory states and rings also had to
match a database read, then all sixteen seals had to verify again
after close. Each hour changed fourteen images in each arm. Across
twelve hours there were 168 renders, uploads and edits, no GIFs, no
image hits and no joined jobs after the 48 skips. Uploaded bytes grew
from 37,227,631 to 41,785,118. End-of-run cache occupancy went from
6,968,850 to 7,840,057 bytes. The two series remain separate.

### Repeat of the twelve observed hours

The same eight fresh pairs and 96 due hours now gave the following
ms. Column definitions and pairing are as above.

| Interval | Vesper | Lucent | Paired Δ [95%] |
| --- | ---: | ---: | ---: |
| 59 prior checkpoints, wall | 2,270.44 / 3,556.57 / 4,233.12 | 1,982.13 / 3,433.76 / 4,370.52 | −66.47 [−370.50, +124.40] |
| Due biology, wall | 330.74 / 626.57 / 783.81 | 200.17 / 431.54 / 578.01 | −128.36 [−182.75, −91.54] |
| Due biology, CPU | 288.94 / 534.82 / 704.93 | 171.36 / 370.89 / 413.71 | −120.77 [−163.93, −85.78] |
| Due delivery alone, wall | 2,958.36 / 5,561.77 / 6,861.62 | 2,610.63 / 5,334.94 / 6,494.53 | −373.74 [−739.19, −92.60] |
| Due through delivery, wall | 3,297.67 / 6,088.73 / 7,318.44 | 2,840.65 / 5,688.42 / 6,677.07 | −451.80 [−888.71, −31.38] |
| Due through delivery, CPU | 4,337.43 / 7,760.18 / 9,170.29 | 3,781.29 / 6,993.92 / 8,257.13 | −686.46 [−1,183.79, −248.22] |

61/96 paired hours finished faster. The difference of wall medians
is −457.02 ms [−950.87, +14.50]. The change in p95 is −400.31 ms
[−1,701.69, +93.76]. The interval for the median paired change
excludes zero, the intervals for these two other statistics include
zero. At eight process pairs that distinction matters. The count over
2,400 ms fell from 92 to 72, with **every process median over** on both
sides. Lucent ranged from 2,540.74 to 3,487.35 ms. The median for all
60 ticks summed within an hour fell from 5,527.26 to 4,760.17 ms.
The counts, input digests, yearly and life records, attachment bytes,
end cache sizes and checks above all repeat. The two flowering plants
have updated alt text at each reading. All 208 Lucent image keys and
file digests agree across the two campaigns.

### Keep the two Lucent revisions close in time

The slower three-hour confirmation coincided with slower Vesper
workers too. Compare `624f995` with `9094660` directly. Use each
revision's original worker, including the corrected session setup
at the second. In each of 16 new blocks pair the complete three-hour
job and, separately, twelve cold and twelve warm dense draws. Alternate
which task goes first. Balance which revision starts each task, and
reverse within a cold pair on alternate draws. Use the same processor
limits. Pilot separate. One extra throttled period was recorded in
block 2, counting from zero. The timing cannot locate it within
that block.

The cold crown is a control for variation with identical painting
code. The complete Aureole and Jadeweave Python packages match,
as do `render.py`, `structure.py` and the relevant still driver.
The issued PNG, byte count and semantic key match the first
series and the confirmation. Each service process made exactly
16 initial PNGs, then 48 skips, 42 new images and 42 uploads with
the same body and portrait histories and byte totals. Both arms
retained 8,068,570 cache bytes in all sixteen runs.

| Clock in ms | n per arm | First Lucent median / p95 | Offered median / p95 | Paired median Δ [95%] |
| --- | ---: | ---: | ---: | ---: |
| Due tick through final local edit | 48 | 3,972 / 6,041 | 4,354 / 5,767 | −196 [−475, +480] |
| Due biology | 48 | 268 / 562 | 250 / 474 | −25 [−81, +30] |
| At least one paint active | 48 | 3,567 / 5,505 | 4,078 / 5,515 | −121 [−477, +427] |
| Outside that union | 48 | 294 / 594 | 272 / 495 | −26 [−93, +38] |
| Whole service process CPU | 16 | 29,357 / — | 27,696 / — | −428 [−1,930, +2,342] |
| Cold dense | 192 | 301.72 / 500.60 | 288.88 / 548.21 | −3.72 [−19.68, +5.14] |
| Warm dense | 192 | 302.70 / 595.13 | 260.00 / 540.33 | −24.21 [−71.65, −2.20] |

The later service finished first in 26 hours but only seven process
medians fell. The shift in median service time was +382 ms (+9.62%)
[−1,413, +1,676] and the p95 shift −274 ms [−1,887, +742].
43 and 40 hours exceeded 2.40 s. Even the union of active painting
exceeded it in 36 and 37. The interval for the cold crown p95
difference of +47.61 ms is [−69.68, +95.47]. Even the warm time
shows a paired change relative to the same painting source. The
median of per-process paired warm changes was −2.64 ms with the
early revision first versus −59.73 ms starting with the later one.
Do not attribute that to new drawing arithmetic. The direct
observations neither establish equivalence nor justify reversing
a correction to delivery eligibility.

## Waiting for a private reading

A user can arrive while a different wind is being painted on an old
specimen. Start the acknowledgement immediately. The guild check,
quarantine and the presence of a home decide whether to reply directly.
Otherwise capture the current public anchor (epoch, channel, message),
then defer privately with the thinking state. No graph traversal,
media, literature or database request precedes that defer. After the
acknowledgement, read the current display moisture, voice, cross
section, wind and quarter into one immutable drawing. A worker under
one of eight reading permits computes the key, front, alt and reverse.
All four belong to that drawing. Wait for the PNG on that key. The
private snapshot can still be truthful after a new observation, but
it no longer authorises moving a changed public anchor.

The [extra load driver](../lab/loads.py) records planned arrival,
actual callback entry, defer start and local completion, and callback
return after a complete private follow-up. Read these as

$$
t_{\mathrm{ack}}-t_{\mathrm{due}} =
(t_{\mathrm{enter}}-t_{\mathrm{due}})+(t_{\mathrm{ack}}-t_{\mathrm{enter}}).
$$

The first term includes scheduling. A near-zero second term can
coexist with a late first one. [The mock](../lab/interactions.py)
requires one acknowledgement, one full response, the same front
on the view, a description and both faces, then verifies them
against the organism. Running the command callback directly excludes
upstream gateway traffic, dispatch, Discord's rate limiter and
network acknowledgement. A local 10 ms engineering target tells us
something different from Discord's three-second initial-response
deadline. The optional health window starts **inside** the callback
and can only observe the latter part of the local path.

### Diagnostic clock

[Timeline](../lab/trace.py) stores bounded integers on one monotonic
clock. [Worker and writer hooks](../lab/probes.py) are temporary in a
disposable offline process. [A window](../lab/windows.py) takes up to
65,536 stamps, 65,536 wake samples and 4,096 kernel samples. A separate diagnostic thread takes kernel readings. Its 25 ms
poll has to run to take a sample, so its intervals get longer during
a stall. Overflows and unmatched spans invalidate the diagnostic.
The production service does not collect these traces.

Use phase, synthetic group, lane, job ordinal and edge to reconstruct
the activity at a given instant. Count open READING and RENDER spans
separately. SUBMIT to WORKER is an executor delay. ADMIT marks a
reserved cache miss or, with value 1, an animation submission.
ANIMATION spans the optional request, including the waiter's exit.
Follow the worker through its own end even if that waiter leaves.
Queue counts are observations at offers and sends. A callback can
still be waiting without an active worker. The time waiting for
MEDIA may contain most of the same interval as a RENDER. A full
collection can start inside that renderer. Summing these would count
a single interval multiple times.

For a wake due at d and observed at w, an overlapping phase [a,b]
contributes `max(0, min(w,b) - max(d,a))`. The ledger reports the
sum **across jobs** by phase. Eight readers can accumulate eight
milliseconds in one millisecond. Inspect the union and the raw edges
to attribute any one delay. Kernel deltas span the enclosing samples.
Read thread CPU, process CPU, main-thread runnable wait, RSS, I/O
accounting and cgroup throttling with those timestamps. A bracketing
window can be much longer than the delay, and a cgroup includes other
work. None of these counters is a GIL ownership log, a disk trace or
proof of physical blocking.

### One interpreter, different kinds of work

Before choosing a worker design I measured an intermediate build
(`95be748`) with an already warm pair of executor threads, a start
barrier, 12 trials each of one and two simultaneous calls, alternating
which came first. The image is the occupied 71,472-node host with
8,260 passenger nodes, except for the cups animation and the dense
control. A single interpreter retained prepared inputs throughout.
Native-only probes use a prepared image, text or frame sequence.
These are instrumented experiments, subject to other development
activity. They are unsuitable for grading cold or interaction time.

Each entry gives **median wall / process CPU ms** for the whole
batch followed by the **largest delayed wake in ms**. Two calls
do twice the work. The monitor consumes CPU too.

| Operation | One call | Max | Two calls | Max |
| --- | ---: | ---: | ---: | ---: |
| Make ordinary Python serialisation graph | 94 / 96 | 34 | 227 / 235 | 165 |
| One native JSON dump of that ready graph | 396 / 405 | 564 | 802 / 812 | 1,368 |
| New exact text from scratch | 472 / 479 | 49 | 1,012 / 1,062 | 121 |
| New exact text with all full blocks reusable | 52 / 53 | 25 | 77 / 115 | 79 |
| Structural validation | 152 / 156 | 36 | 331 / 340 | 596 |
| Uncached body traversal for key | 149 / 143 | 19 | 262 / 263 | 40 |
| SHA-256 of ready UTF-8 text | 14 / 15 | 13 | 16 / 30 | 10 |
| Anatomy with handoffs | 104 / 104 | 43 | 205 / 210 | 30 |
| Anatomy without handoffs | 97 / 100 | 21 | 219 / 223 | 104 |
| Projection with handoffs | 217 / 207 | 40 | 421 / 418 | 59 |
| Projection without handoffs | 162 / 164 | 113 | 408 / 419 | 73 |
| Arrange and release marks | 99 / 94 | 13 | 184 / 183 | 30 |
| Light field | 91 / 91 | 31 | 172 / 179 | 26 |
| Gaussian blur | 19 / 20 | 2 | 33 / 67 | 18 |
| Four premultiplied reductions | 34 / 37 | 3 | 51 / 107 | 7 |
| Room | 41 / 46 | 10 | 84 / 136 | 42 |
| PNG encoding | 26 / 29 | 5 | 37 / 85 | 5 |
| GIF encoding | 162 / 176 | 31 | 266 / 405 | 175 |
| Complete dense | 431 / 462 | 103 | 723 / 942 | 64 |
| Complete old host | 1,093 / 1,103 | 262 | 2,310 / 2,605 | 127 |

Projection here includes the earlier position fit, since shortened.
One full JSON call holds the interpreter for much longer than one of
the new 128-node pieces. Building the graph and dumping it are
separate controls. Hashing ready bytes is a different
operation from constructing the semantic digest. The ratios for
two analysis or two projection calls are near one CPU-second per
elapsed second. Two native resizes can use about two. It would be
wrong to extrapolate either to the entire painter.

The cooperative handoffs remain at actual boundaries in long passes
(512 nodes for the key and 1,024 for the anatomy chunks). The one-call
anatomy wake p95 rose from 6.06 to 16.78 ms with its handoffs removed.
For two projections it rose from 10.34 to 33.37 ms. The shorter
uninterrupted single projection is a real trade-off. I also tested a
512-node geometry stride below. Neither a global switch interval nor
a change to the collector is needed.

### Shared geometry under contention

The [ordinary scene](../aureole/scene.py) now allocates its large
working plate at the first deposit, after resolving positions and
arranging marks. Analysis above 16,384 combined nodes uses one lock
for the initial read. Projection, lighting, drawing and encoding
remain separate per call. This keeps both render permits, reduces
competition in the early reading burst and lets a worker in native
image code overlap a worker in Python.

A live overlapping view of the same verified immutable plant can
lend one frozen anatomy to the other. The last set consists of at
most two weak references, a host and its passenger. A borrower
resolves **all** of them under the lock, checks plant identity and
the host's genome, and takes its own list. An evicted witness, a
nonstandard genome, a different object or one lost member makes
this a miss. The passenger's placement and genome follow from this
same host. Hints contain no plate, projected weather, key, storage
state or static image. No job waits for another worker to acquire
a permit in order to finish an analysis.

### An explicit choice between scheduling alternatives

I compared six designs in separate fresh interpreters on the same
two-wind burst. The starting point for this experiment was `a0ba26f`,
**after** the weak facts and the first large-read lock. Each design
ran 20 bursts of eight replies, followed by six additional instrumented
bursts excluded from the timing table. The order rotated and reversed.
All rows remain. These numbers justify an implementation trial.
Release decisions use the actual build below. Times are milliseconds.

| Design | Defer p95 | p99 | Max | Over 10 | Completion median | Wakes | Wake p95 | Max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intermediate control | 33.56 | 92.83 | 104.01 | 19 | 1,784 | 11,245 | 7.07 | 80.93 |
| Allocate late | 13.55 | 28.36 | 34.16 | 14 | 1,646 | 11,114 | 6.26 | 141.02 |
| Allocate late, lend analysis | 10.49 | 28.31 | 39.65 | 11 | 1,496 | 10,548 | 6.17 | 95.51 |
| Also serialise projection | 11.20 | 15.34 | 17.95 | 10 | 1,596 | 10,860 | 6.62 | 148.67 |
| Late allocation and shorter geometry chunks | 14.72 | 21.97 | 32.43 | 18 | 1,843 | 13,220 | 6.16 | 93.63 |
| Late allocation and serial warm reads | 10.29 | 20.63 | 26.68 | 10 | 1,637 | 10,934 | 6.76 | 172.49 |

The middle course had the shortest typical completion. Its paired
change by completion order was −425 ms [−499, −134]. Its defer
p95 change had interval [−70.37, +6.48]. Evidence for a shorter
completion is stronger than evidence for the acknowledgement tail.
Serial projection improved the largest observed defer here, but
would place an entire additional pass behind the lock. Serial
warm reads would make the late readers wait for each other and
gave the largest wake in this comparison. I retained separate
projections and the eight existing reading permits.

One further recorded cold start saw `_submit` spend 28.91 ms on
the loop, 28.80 ms of that in `Thread.start`, with only 0.29 ms
of thread CPU in the latter. The next reader was already 19.48 ms
late. A worker can be running while the submitting thread is still
waiting to return. This event also rules out reading every such
pause as a collection.

The unchanged [original comparison](../bench/lumenflow_delivery.py)
appends acknowledgement and callback delays at defer, and completion
delays at return. The eight positions of those two arrays therefore
represent different orderings. Pair positions **within the same
metric** across blocks. Never subtract entry i of one array from
entry i of the other to infer an individual's work. The extended
load driver preserves the association by scheduled reader, including
when a later response finishes first.

## Acknowledgement under peak load

### Original workload, first campaign

`624f995`, **48 paired interpreter starts × eight interactions**.
Each worker generated the original 71,472 + 8,260 structure from
the same origin. Two real image misses, wind off and wind on, start
behind a barrier. The original Lumenflow callback schedule starts
when the loop has seen both painters enter the barrier. A slow
interval **before** the schedule begins is not counted as waiting
for an interaction. The eight deadlines lie 12.5 ms apart. Every
burst on both sides recorded two misses, eight concurrent shares
and zero cache hits. Every callback returned a local private PNG
and the state remained unchanged.

Values in ms are median / p95 / p99 / maximum. The paired column
reports median change and the last column the difference between
the two p95s. Both have 95% block intervals. The old program records
defer calls in service order and final replies in completion order.
Pair **positions within each of those two streams**. Do not join
them as if response five necessarily completed fifth.

| Interval | Vesper | Lucent | Paired Δ | Δ p95 |
| --- | ---: | ---: | ---: | ---: |
| Scheduled → local defer, 384 | 6.317 / 60.434 / 139.670 / 176.964 | 1.167 / 9.834 / 37.273 / 97.467 | −4.127 [−5.627, −3.004] | −50.600 [−95.050, −32.474] |
| Entered → local defer, 384 | .016 / .079 / .311 / .583 | .029 / .211 / .613 / 1.807 | +.014 [.013, .016] | +.132 [−.012, .215] |
| Scheduled → private return, 384 | 3,446.81 / 4,195.68 / 5,695.20 / 5,732.73 | 1,691.71 / 2,305.27 / 3,116.99 / 3,154.22 | −1,695.50 [−1,866.75, −1,580.42] | −1,890.41 [−3,414.73, −1,060.47] |

The scheduled p95 fell by **83.73%**. The burst median fell in
47 of the 48 pairs. The small after-entry cost grew. At 10 / 15 /
30 / 50 / 100 / 200 ms, counts strictly above each line are
152 / 100 / 55 / 26 / 8 / 0 for Vesper and 17 / 10 / 4 / 1 / 0 / 0
for this Lucent run. The 17 late acknowledgements came in 11
different bursts. The median of the eight-response maximum fell
from 24.96 to 4.45 ms. Delay before the callback remains the
important part. A client can wait seconds for the actual picture
even after a timely acknowledgement.

The p95 was **0.1661 ms inside** the target. Its 95% absolute
sensitivity interval, resampling whole bursts separately within
each starting order, was **5.99–15.79 ms**. With Vesper first it
was 10.32 ms, with Lucent first 8.17. First and second halves
give 7.09 and 11.60 ms. Leaving out one pair at a time gives
7.60–9.87 ms. The latter is a sensitivity range, not a confidence
interval. The improvement is much better supported here than a
claim that the target will reliably hold.

| Wakes in these same runs | n | Median | p95 | p99 | Max | >15 / >30 / >50 / >100 / >200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper | 31,978 | 2.153 | 13.652 | 33.465 | 244.760 | 1,334 / 392 / 161 / 37 / 3 |
| Lucent | 25,849 | 1.250 | 7.462 | 15.924 | 211.492 | 305 / 53 / 18 / 4 / 1 |

The faster runs yielded fewer wake samples. At least one wake
exceeded 15 ms in **every** run on both sides. Thirteen Vesper
runs and one Lucent run exceeded 15 ms at their **own p95**.
For that per-run p95 the median fell from 13.03 to 7.00 ms
(paired median difference −5.95 [−7.01, −5.29]). Median maximum
delay fell from 122.55 to 34.05 ms. The p95 change for the
per-burst maxima still has an interval spanning zero,
[−141.22, 29.77] ms. A pooled p95 inside budget is perfectly
compatible with noticeable interruptions.

These are untraced observations. A collection, runnable delay or
native call cannot be attributed to an individual outlier from
this file. Use the independent timed windows for that question.

### Independent confirmation on the program revision

Repeat the inherited schedule from cold interpreters on `9094660`.
Again 48 complete pairs with 384 private replies per side, two new
images, eight joins and zero completed hits per process. Subtract
the two original rounded readings of each **acknowledgement** to
estimate the pre-entry component. Do not join these to replies by
reader. All four timings below are in ms.

| Interval | Vesper p50 / p95 / p99 / max | Lucent p50 / p95 / p99 / max | Paired median change | Change of p95 |
| --- | ---: | ---: | ---: | ---: |
| Scheduled to entry | 7.161 / 71.800 / 226.188 / 250.977 | 2.696 / 68.875 / 100.528 / 163.717 | — | −2.925 |
| Scheduled to local defer | 7.424 / 71.817 / 226.193 / 250.995 | 2.808 / 68.959 / 100.577 / 163.740 | −1.879 [−3.882, −.207] | −2.857 [−55.538, +20.851] |
| From entry to local defer | .016 / .067 / .508 / 4.780 | .025 / .433 / 3.232 / 14.817 | +.009 [.008, .011] | +.366 [.130, .577] |
| Scheduled to complete reply | 4,668 / 6,615 / 7,300 / 7,337 | 3,017 / 3,973 / 4,941 / 4,976 | −1,956 [−2,206, −1,430] | −2,642 [−3,414, −1,502] |

**The 10 ms p95 target fails by 58.959 ms (+589.6%).** The
estimated p95 difference from Vesper is now only −3.98%, with a
block interval in ms spanning a substantial loss. The median
defer fell in 35 pairs and the median complete reply in 42. The
p95 of completion fell by 39.94%. That does not make the first
local answer prompt. At 10 / 15 / 30 / 50 / 100 / 200 ms, counts
above the line were 161 / 132 / 79 / 42 / 10 / 4 and
107 / 87 / 54 / 37 / 4 / 0. Of those 107, 105 were already
more than 10 ms late on entry. Only one after-entry interval
alone exceeded 10 ms. The 107 span 32 different bursts, with
55 cases in the first half of the series and 52 in the second.

| Wakes, ms | n | Median | p95 | p99 | Max | Over 15 / 30 / 50 / 100 / 200 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Vesper | 35,196 | 2.911 | 17.704 | 39.404 | 269.492 | 2,377 / 614 / 233 / 52 / 8 |
| Lucent | 30,035 | 1.973 | 11.670 | 23.662 | 470.311 | 885 / 173 / 53 / 13 / 3 |

Pooled lag meets 15 ms by 3.330 ms (22.2%), but 7 of 48
Lucent bursts and 36 Vesper bursts exceeded it at their own p95.
The median of the burst maxima changed from 124.46 to 65.14 ms.
For their p95 the interval on the change is [−131.91, +216.84] ms.
The worst wake is #58 in the fifth Lucent burst, whose slowest
acknowledgement took only 5.44 ms. The ticker could first run
after the schedule began. Its 57 earlier waits, adding each
1 ms interval and the recorded excess, already took at least
276.59 ms allowing for rounding. The last defer was due at
87.5 ms. The same burst also had the slowest full reply.
No phase instrumentation was active to explain that 470 ms.

Both processes were more expensive this time. The median recorded
process CPU cost including preparation of the same body rose from
9.70 to 12.23 s in Vesper and 8.01 to 10.40 s in Lucent. Across
the entire confirmation of this workload the shared cgroup throttle
count stayed at 2,934. That does not bound host interference.
Results from separate times do not identify a revision effect.

### Two active PNGs, repeated groups in one process

The [independent driver](../bench/lucent_events.py) keeps the
immutable resident fixture and warm tables. Four groups each
get a replacement owner of the same body, a new loop, default
executor, client and cache. There are twelve process pairs and
384 replies on each revision. At the barrier one large portrait
has wind and one is still. Eight private arrivals are scheduled
12.5 ms apart. They need the still reading. The report keeps the
original arrival order through completion. It checks the complete
PNG, alt description, two embeds and all eight acknowledgement
flags. Local confirmation does not include real network time.

| Interval, ms | Vesper median / p95 / p99 / max | Lucent median / p95 / p99 / max |
| --- | ---: | ---: |
| Scheduled → callback entry | 4.875 / 39.351 / 94.841 / 131.321 | 1.176 / 18.503 / 91.684 / 104.831 |
| Inside callback → defer | 0.011 / 0.028 / 0.224 / 0.755 | 0.019 / 0.086 / 0.399 / 1.792 |
| Scheduled → defer | 4.882 / 39.356 / 94.846 / 131.352 | 1.199 / 18.517 / 91.687 / 104.878 |
| Scheduled → local confirmation | 4.883 / 39.357 / 94.846 / 131.354 | 1.200 / 18.518 / 91.688 / 104.879 |
| Scheduled → reply | 3,452 / 4,967 / 5,266 / 5,304 | 1,687 / 2,407 / 3,539 / 3,577 |

The defer p95 **missed** by 8.517 ms (85.17%). The interval on
its change (−20.840 ms) spans −41.408 to +35.672 ms. This result
and the earlier near-threshold reading are compatible with burst
clustering. Answers over 10 / 15 / 30 / 50 / 100 / 200 ms fell
from 118 / 72 / 31 / 12 / 3 / 0 to 27 / 21 / 15 / 12 / 2 / 0.
Eleven of 48 Lucent bursts had a late answer against 38 of 48
before. All twelve Lucent answers over 50 ms came from three
bursts. Looking at the first to fourth groups in each process,
counts above 10 ms were 12, 12, 2 and 1 of 96. This identifies
a time window to study. It does not identify a cause.

The change in median completion was −1,765 ms [−2,048, −1,564].
At p95 the change was −2,561 ms [−2,798, −1,454]. For wakes
the pooled median / p95 / p99 / max went from
2.251 / 14.529 / 35.390 / 311.849 ms (n = 31,821) to
1.326 / 7.821 / 16.563 / 143.744 (n = 24,894). Wakes over
15 / 30 / 50 / 100 / 200 ms fell from 1,498 / 407 / 170 / 47 / 5
to 300 / 77 / 27 / 3 / 0. Seventeen original bursts and one
Lucent burst had a p95 above 15 ms. The latter peaked at
15.565 ms. The faster typical completion leaves less observation
time but the proportions of late wakes also fell.

### Eight arrivals across thirteen settings

[Load definitions](../lab/loads.py). The still fixture is the large
body unless marked dense. A miss starts with no work. A hit starts
with the phase-zero still already cached. In the wind case only the
other still has to be produced. One job draws the requested still,
two draw both winds. A writer advances a separate guild through an
observed hour including the transaction, new anchor and outbox drain.
A motion case takes the first of two slots. With two PNGs the second
still queues. A barrier starts the active workers before placing
the arrivals. Pre-existing jobs have keys. All readers pay the
ordinary cost of finding their own picture. Each additional setting
uses six alternating pairs of processes and four rounds per process.
The repeated two-PNG sample above uses twelve pairs and is included
once here.

Independent p95 values in ms from scheduled arrival to callback entry,
defer start, mocked ACK completion and full reply. Only *Inside*
starts at callback entry and ends at defer start. Differences of
column percentiles cannot be read as stage lengths. Each arrow runs
from Vesper to Lucent and *n* applies to each edition. The final
count is scheduled-to-defer above 10 ms.

| Load | n | Entry | Defer | Inside | Local ACK | Reply | Above 10 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cached, no painter | 192 | 7.25 → 1.49 | 7.26 → 1.61 | 0.079 → 0.035 | 7.26 → 1.61 | 580.28 → 7.71 | 8 → 0 |
| Miss, no painter yet | 192 | 7.11 → 3.24 | 7.12 → 3.26 | 0.071 → 0.037 | 7.13 → 3.26 | 2454.09 → 1345.12 | 7 → 1 |
| Cached, wind drawing | 192 | 17.26 → 18.50 | 17.27 → 18.51 | 0.205 → 0.089 | 17.27 → 18.51 | 966.18 → 43.38 | 19 → 16 |
| One PNG | 192 | 10.84 → 12.70 | 10.86 → 14.94 | 0.146 → 0.059 | 10.86 → 14.94 | 1955.24 → 1164.12 | 11 → 16 |
| Two PNGs | 384 | 39.35 → 18.50 | 39.36 → 18.52 | 0.028 → 0.086 | 39.36 → 18.52 | 4967.10 → 2406.53 | 118 → 27 |
| Two dense | 192 | 11.24 → 25.93 | 11.25 → 25.94 | 0.037 → 0.032 | 11.25 → 25.94 | 1031.32 → 1621.70 | 10 → 31 |
| Two PNGs and a writer | 192 | 105.21 → 45.33 | 105.23 → 45.35 | 0.023 → 0.038 | 105.23 → 46.35 | 4496.78 → 3281.72 | 140 → 66 |
| GIF and PNG · cups | 192 | 26.85 → 20.99 | 26.86 → 21.01 | 0.033 → 0.047 | 26.86 → 21.01 | 3067.68 → 1622.38 | 37 → 27 |
| GIF and two PNGs · cups | 192 | 43.12 → 84.54 | 43.13 → 84.56 | 0.069 → 0.102 | 43.13 → 84.56 | 3369.96 → 2167.51 | 54 → 31 |
| GIF and PNG · stem | 192 | 16.55 → 10.59 | 16.56 → 10.61 | 0.040 → 0.082 | 16.56 → 10.61 | 2986.45 → 1890.25 | 27 → 12 |
| GIF and two PNGs · stem | 192 | 29.52 → 9.73 | 29.57 → 9.77 | 0.049 → 0.083 | 29.57 → 10.01 | 4290.45 → 2645.16 | 47 → 9 |
| GIF and PNG · late | 192 | 31.43 → 27.22 | 31.45 → 27.23 | 0.022 → 0.073 | 31.45 → 27.23 | 3534.58 → 2441.98 | 58 → 26 |
| GIF and two PNGs · late | 192 | 44.26 → 26.20 | 44.27 → 26.21 | 0.036 → 0.055 | 44.28 → 26.21 | 5238.17 → 1875.40 | 80 → 27 |

All 2,688 answers arrived per edition. Of the 616 → 289 late ones,
615 → 288 had already missed at entry. The one additional Lucent
crossing was the later flowering beside a single still. At least
one was late in 201 → 119 of 336 bursts. Only two → three of
thirteen p95s were under 10 ms. The longest wait to **start** the
local ACK was 180.74 → 164.74 ms and to finish the reply
5,340.33 → 3,651.51 ms. No network delay is included.

Median / p95 / p99 / maximum in ms from schedule. The last two
columns count late Lucent callbacks and bursts with a late defer.

| Load | Vesper defer | Lucent defer | Vesper reply | Lucent reply | Late at entry · L | Late bursts · L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cached, no painter | 0.95 / 7.26 / 50.16 / 96.96 | 0.62 / 1.61 / 5.64 / 8.66 | 396.98 / 580.28 / 616.27 / 628.72 | 2.47 / 7.71 / 15.22 / 21.51 | 0 | 0 |
| Miss, no painter yet | 0.86 / 7.12 / 30.64 / 69.94 | 0.92 / 3.26 / 7.77 / 12.97 | 1692.23 / 2454.09 / 2665.79 / 2682.30 | 1070.83 / 1345.12 / 1529.38 / 1541.74 | 1 | 1 |
| Cached, wind drawing | 1.87 / 17.27 / 26.53 / 30.19 | 1.17 / 18.51 / 46.13 / 58.51 | 640.56 / 966.18 / 1022.46 / 1029.98 | 6.43 / 43.38 / 75.70 / 85.66 | 16 | 8 |
| One PNG | 1.82 / 10.86 / 19.04 / 45.84 | 1.27 / 14.94 / 41.02 / 42.76 | 1681.67 / 1955.24 / 2180.19 / 2192.75 | 827.93 / 1164.12 / 1262.25 / 1274.69 | 16 | 7 |
| Two PNGs | 4.88 / 39.36 / 94.85 / 131.35 | 1.20 / 18.52 / 91.69 / 104.88 | 3452.47 / 4967.10 / 5266.05 / 5303.93 | 1687.31 / 2406.53 / 3539.36 / 3576.62 | 27 | 11 |
| Two dense | 1.27 / 11.25 / 20.20 / 28.88 | 1.67 / 25.94 / 46.77 / 56.39 | 715.54 / 1031.32 / 1385.20 / 1397.59 | 835.75 / 1621.70 / 2137.44 / 2149.55 | 31 | 8 |
| Two PNGs and a writer | 29.94 / 105.23 / 176.55 / 180.74 | 6.75 / 45.35 / 105.51 / 112.78 | 3653.25 / 4496.78 / 4975.86 / 4985.99 | 2599.51 / 3281.72 / 3639.28 / 3651.51 | 66 | 24 |
| GIF and PNG · cups | 3.80 / 26.86 / 94.84 / 107.00 | 2.39 / 21.01 / 84.17 / 96.45 | 2521.21 / 3067.68 / 3319.02 / 3331.95 | 1285.11 / 1622.38 / 1657.92 / 1670.01 | 27 | 13 |
| GIF and two PNGs · cups | 4.17 / 43.13 / 129.44 / 139.46 | 2.69 / 84.56 / 136.02 / 145.58 | 2643.17 / 3369.96 / 3444.86 / 3457.09 | 1348.23 / 2167.51 / 2241.67 / 2253.89 | 31 | 11 |
| GIF and PNG · stem | 3.49 / 16.56 / 23.78 / 32.48 | 1.68 / 10.61 / 22.90 / 43.41 | 2426.31 / 2986.45 / 3035.38 / 3036.33 | 1339.69 / 1890.25 / 2026.87 / 2039.29 | 12 | 10 |
| GIF and two PNGs · stem | 3.96 / 29.57 / 47.61 / 54.75 | 1.96 / 9.77 / 22.97 / 32.70 | 3417.68 / 4290.45 / 4616.24 / 4629.15 | 1595.73 / 2645.16 / 2715.64 / 2728.07 | 9 | 6 |
| GIF and PNG · late | 5.61 / 31.45 / 155.25 / 165.40 | 1.98 / 27.23 / 155.82 / 164.74 | 3078.52 / 3534.58 / 3609.39 / 3621.97 | 1716.18 / 2441.98 / 2523.57 / 2535.98 | 25 | 10 |
| GIF and two PNGs · late | 6.62 / 44.27 / 54.88 / 67.18 | 2.29 / 26.21 / 71.47 / 83.74 | 3258.46 / 5238.17 / 5329.10 / 5340.33 | 1468.49 / 1875.40 / 2537.98 / 2550.38 | 27 | 10 |

The frequency and size of a miss can move in opposite directions.
For cups with two stills, only 31 Lucent arrivals were late against
54, yet p95 nearly doubled. The dense pair had more late arrivals
and worse reply times. Two simultaneous dense jobs, the warm lookup
under wind and a single large job all merit a second comparison. A
hit can cut the cost after the callback without getting that callback
scheduled on time.

### Wakes in the same windows

Add five controls without readers. Over these 456 rounds per edition
the pooled median / p95 / p99 / maximum fell from
1.350 / 10.686 / 26.729 / 756.783 to
1.034 / 7.495 / 16.310 / 169.003 ms.
The probe registered 286,163 → 233,759 wakes. Counts over
15 / 30 / 50 / 100 / 200 ms fell from
7,719 / 2,364 / 1,055 / 280 / 50 to
2,796 / 630 / 235 / 44 / 0. The number of individual rounds with
p95 above 15 ms fell from 58 to one. Each setting below gives
median / p95 / p99 / maximum and its own threshold counts. An
individual late wake can be much larger than any of the round p95s.
The separate traced and repeated runs matter for the tail.

| Load | n V → L | Vesper ms | Lucent ms | Over 15 / 30 / 50 / 100 / 200 · V | Over · L | Late rounds V → L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cached, no painter | 1951 → 1495 | 0.79 / 28.57 / 86.70 / 182.82 | 0.18 / 1.45 / 3.59 / 19.66 | 136 / 94 / 49 / 14 / 0 | 1 / 0 / 0 / 0 / 0 | 22/24 → 0/24 |
| Miss, no painter yet | 13476 → 11110 | 0.85 / 7.13 / 19.33 / 159.89 | 0.65 / 5.08 / 11.27 / 147.77 | 186 / 93 / 45 / 13 / 0 | 66 / 13 / 4 / 1 / 0 | 0/24 → 0/24 |
| Cached, wind drawing | 11397 → 8451 | 0.98 / 7.57 / 27.43 / 248.47 | 0.65 / 5.10 / 13.19 / 86.83 | 209 / 108 / 56 / 21 / 3 | 61 / 13 / 6 / 0 / 0 | 0/24 → 0/24 |
| One PNG | 11824 → 9009 | 0.95 / 7.62 / 23.52 / 220.01 | 0.60 / 5.12 / 11.70 / 100.38 | 199 / 96 / 55 / 15 / 2 | 56 / 12 / 4 / 1 / 0 | 0/24 → 0/24 |
| Two PNGs | 31821 → 24894 | 2.25 / 14.53 / 35.39 / 311.85 | 1.33 / 7.82 / 16.56 / 143.74 | 1498 / 407 / 170 / 47 / 5 | 300 / 77 / 27 / 3 / 0 | 17/48 → 1/48 |
| Two dense | 8089 → 8038 | 0.56 / 4.93 / 11.15 / 101.35 | 0.86 / 7.00 / 14.92 / 91.52 | 48 / 11 / 5 / 1 / 0 | 78 / 18 / 5 / 0 / 0 | 0/24 → 0/24 |
| Two PNGs and a writer | 27731 → 23575 | 1.00 / 10.46 / 28.74 / 756.78 | 0.93 / 9.19 / 21.65 / 169.00 | 759 / 266 / 123 / 42 / 25 | 484 / 123 / 64 / 10 / 0 | 0/24 → 0/24 |
| One PNG alone | 11546 → 9051 | 0.75 / 6.16 / 11.06 / 181.49 | 0.60 / 4.94 / 11.72 / 75.66 | 43 / 13 / 7 / 1 / 0 | 52 / 17 / 3 / 0 / 0 | 0/24 → 0/24 |
| Two PNGs alone | 15371 → 12688 | 1.71 / 9.88 / 20.18 / 115.56 | 1.29 / 7.55 / 16.58 / 143.08 | 291 / 64 / 15 / 2 / 0 | 161 / 33 / 13 / 1 / 0 | 0/24 → 0/24 |
| GIF and PNG alone · cups | 12729 → 11395 | 1.50 / 9.27 / 18.73 / 128.58 | 1.24 / 8.53 / 18.74 / 143.70 | 218 / 48 / 20 / 6 / 0 | 186 / 46 / 14 / 4 / 0 | 0/24 → 0/24 |
| GIF and PNG · cups | 13369 → 11546 | 1.67 / 11.94 / 30.23 / 207.65 | 1.14 / 7.27 / 15.50 / 111.51 | 439 / 136 / 65 / 16 / 1 | 122 / 24 / 7 / 2 / 0 | 3/24 → 0/24 |
| GIF and two PNGs · cups | 24261 → 19140 | 1.33 / 10.27 / 25.23 / 515.10 | 1.07 / 7.38 / 16.21 / 160.16 | 596 / 182 / 89 / 18 / 2 | 224 / 43 / 20 / 7 / 0 | 0/24 → 0/24 |
| GIF and PNG alone · stem | 11460 → 9383 | 1.23 / 8.30 / 16.34 / 94.48 | 1.04 / 6.70 / 13.99 / 138.89 | 151 / 21 / 2 / 0 / 0 | 80 / 20 / 5 / 1 / 0 | 0/24 → 0/24 |
| GIF and PNG · stem | 12473 → 9840 | 1.67 / 11.90 / 33.32 / 261.71 | 1.22 / 8.17 / 17.98 / 100.59 | 416 / 136 / 69 / 16 / 3 | 141 / 33 / 9 / 1 / 0 | 4/24 → 0/24 |
| GIF and two PNGs · stem | 19665 → 15604 | 1.93 / 12.20 / 29.29 / 248.07 | 1.25 / 8.19 / 16.61 / 110.01 | 656 / 191 / 84 / 17 / 4 | 193 / 35 / 10 / 3 / 0 | 2/24 → 0/24 |
| GIF and PNG alone · late | 16401 → 13887 | 1.27 / 9.01 / 17.74 / 200.41 | 1.09 / 7.30 / 15.79 / 121.23 | 260 / 44 / 15 / 2 / 1 | 154 / 28 / 13 / 3 / 0 | 0/24 → 0/24 |
| GIF and PNG · late | 16518 → 14877 | 1.60 / 13.02 / 30.09 / 175.13 | 1.21 / 8.59 / 16.38 / 117.57 | 638 / 166 / 71 / 20 / 0 | 188 / 42 / 13 / 2 / 0 | 7/24 → 0/24 |
| GIF and two PNGs · late | 26081 → 19776 | 1.57 / 12.66 / 31.17 / 321.90 | 1.15 / 7.62 / 16.73 / 128.57 | 976 / 288 / 115 / 29 / 4 | 249 / 53 / 18 / 5 / 0 | 3/24 → 0/24 |

### Concurrent opening and the private reader

Median / p95 / maximum in ms from submission through worker exit or
the caller getting its answer. The final column is the largest time
the worker continued after the waiter returned. In these specific
216 trials the worker exceeded 3 s in 53 → 2. Both late Lucent
animations were withdrawn. In one, 267 ms still belonged to the
renderer after the result was abandoned. All still work drained.
These windows start two jobs at a barrier. The original, separately
matched unguarded cost experiment and the end-to-end attempt exercise
different clocks.

| Load | n | Vesper to exit | Lucent to exit | Lucent to waiter | Over 3 s V → L | Withdrawn · L | Max after waiter · L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GIF and PNG alone · cups | 24 | 1868.2 / 2796.5 / 2803.8 | 1535.3 / 2330.8 / 2565.9 | 1535.6 / 2331.2 / 2566.1 | 0 → 0 | 0 | 0.0 |
| GIF and PNG · cups | 24 | 2621.4 / 2995.9 / 3371.5 | 1522.8 / 1909.7 / 1945.1 | 1523.2 / 1909.9 / 1945.8 | 1 → 0 | 0 | 0.0 |
| GIF and two PNGs · cups | 24 | 3009.4 / 3588.1 / 3650.6 | 1806.3 / 2621.5 / 2678.7 | 1808.2 / 2622.7 / 2679.8 | 12 → 0 | 0 | 0.0 |
| GIF and PNG alone · stem | 24 | 1228.1 / 1536.7 / 1540.7 | 978.2 / 1409.9 / 1489.0 | 979.9 / 1411.3 / 1491.5 | 0 → 0 | 0 | 0.0 |
| GIF and PNG · stem | 24 | 1891.7 / 2342.6 / 2392.8 | 1193.0 / 1565.0 / 1618.6 | 1198.5 / 1576.2 / 1620.2 | 0 → 0 | 0 | 0.0 |
| GIF and two PNGs · stem | 24 | 2026.8 / 2395.7 / 2428.0 | 1082.7 / 1615.8 / 1758.0 | 1084.7 / 1616.2 / 1759.8 | 0 → 0 | 0 | 0.0 |
| GIF and PNG alone · late | 24 | 2415.6 / 2947.0 / 3720.3 | 1830.1 / 2651.2 / 2788.5 | 1830.3 / 2651.4 / 2789.7 | 1 → 0 | 0 | 0.0 |
| GIF and PNG · late | 24 | 3319.8 / 3915.4 / 3992.4 | 2070.2 / 2847.7 / 3282.8 | 2070.4 / 2847.9 / 3016.2 | 16 → 1 | 1 | 266.6 |
| GIF and two PNGs · late | 24 | 4031.9 / 4931.2 / 6187.8 | 2247.5 / 2950.2 / 3013.4 | 2250.8 / 2960.2 / 3004.5 | 23 → 1 | 1 | 8.9 |

### Four load cases measured again

Use the identical supplemental driver in `9094660`. Each row keeps
all 8 readers per round. Two dense images received 24 new process
pairs × 4 rounds, a single large image and the warm reading during
wind received 12 × 4 each, and a simultaneous observation and two
large images received 8 × 2. These are separate from the inherited
48-pair peak comparison. Use the same clocks and units as in the
first thirteen sets above.

* Two dense crowns gave 96 rounds of two misses, eight concurrent
  joins, no completed hits and a peak of two paints on both sides.
  The scheduled p95 changed by −14.608 ms [−20.574, −9.620].
  The Lucent p95 is 10.033 ms, still 0.033 ms over 10. The count
  above 10 fell from 133 in 54 rounds to 39 in 25. In the first
  series this case had worsened. Completed replies now have a p95
  change of −463 ms [−667, −98]. Every late acknowledgement was
  already late at callback entry.
* A single large job gave 48 rounds of one miss, eight joins and
  no completed hit in each edition. The p95 change is −7.191 ms
  [−18.532, +8.287]. At 13.775 ms this remains over the limit.
  Again all misses occurred by callback entry, 60 in 30 rounds vs
  27 in 12. The p95 of completed replies fell by 1,357 ms
  [825, 1,681]. Even with a new p95 of 1,773 ms a user can miss
  a quick initial acknowledgement.
* The warm reading while a wind portrait runs returned all eight
  cached images in all 48 rounds on both sides. Each also included
  one preparatory image and one new wind image. The p95 change for
  the first acknowledgement is −14.787 ms [−30.525, −5.580] to
  9.168 ms. There were 66 misses in 31 rounds and 18 in nine.
  All occurred by entry. The p95 of full replies changed by
  −1,205 ms [−1,888, −1,125] to 31.26 ms, more than a second
  faster. The cache hit counts alone do not explain this difference.
  The reading still has to identify the body and produce both
  panels and alt text. A cached PNG does not cache those.
* The due write with two PNGs admitted three distinct pending
  keys in each of 16 rounds. There are still only two execution
  slots. Each write advanced one observed hour and supplied one
  public file. Every round returned eight private replies with
  eight joins. The p95 change is −120.21 ms [−166.08, −52.16].
  At 36.32 ms the miss is still 26.32 ms (263.2%). All 101 vs
  42 late replies were already late at entry, across 16 vs 15 of
  the 16 rounds. The p95 of full replies improved by 1.779 s
  [1.232, 3.216] and is still over four seconds.

The first table gives the p95 in ms. The second uses median /
p95 / p99 / maximum and separates whole replies from defer calls.
Counts over 10 ms dropped from 360 to 126 of 1,664 in each arm.
A late defer occurred in 131 vs 61 of the 208 rounds. Only the
warm case meets the 10 ms p95 target on this repeat.

| Load | n | Entry | Defer | Inside | Local ACK | Reply | Above 10 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Two dense | 768 | 24.37 → 10.01 | 24.64 → 10.03 | 0.066 → 0.160 | 24.64 → 10.03 | 2085.65 → 1622.61 | 133 → 39 |
| One PNG | 384 | 20.95 → 13.66 | 20.97 → 13.78 | 0.034 → 0.174 | 20.97 → 13.78 | 3130.28 → 1772.84 | 60 → 27 |
| Cached, wind drawing | 384 | 23.94 → 9.15 | 23.95 → 9.17 | 0.112 → 0.051 | 23.96 → 9.17 | 1236.75 → 31.26 | 66 → 18 |
| Two PNGs and a writer | 128 | 156.51 → 36.28 | 156.53 → 36.32 | 0.042 → 0.030 | 156.53 → 36.33 | 6010.08 → 4231.43 | 101 → 42 |

| Load | Vesper defer | Lucent defer | Vesper reply | Lucent reply | Late at entry · L | Late bursts · L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two dense | 2.41 / 24.64 / 56.57 / 146.78 | 1.51 / 10.03 / 21.50 / 33.83 | 1181.42 / 2085.65 / 2211.64 / 2256.77 | 894.80 / 1622.61 / 1710.06 / 1753.18 | 39 | 25 |
| One PNG | 2.41 / 20.97 / 79.24 / 110.75 | 1.69 / 13.78 / 82.75 / 113.30 | 2331.90 / 3130.28 / 3404.16 / 3420.77 | 1135.00 / 1772.84 / 2200.69 / 2236.67 | 27 | 12 |
| Cached, wind drawing | 2.74 / 23.95 / 82.51 / 135.20 | 1.27 / 9.17 / 23.87 / 28.34 | 827.77 / 1236.75 / 2100.81 / 2150.92 | 7.31 / 31.26 / 55.23 / 67.99 | 18 | 9 |
| Two PNGs and a writer | 37.15 / 156.53 / 218.57 / 230.79 | 6.56 / 36.32 / 48.38 / 60.35 | 4199.92 / 6010.08 / 6072.12 / 6085.02 | 2307.48 / 4231.43 / 4293.31 / 4305.72 | 42 | 15 |

### Wakes in the four repeated load cases

All 208 rounds on each side had a p95 within 15 ms. Counts over
15 / 30 / 50 / 100 / 200 ms were 2,154 / 726 / 351 / 127 / 34 in
113,235 Vesper wakes and 875 / 199 / 79 / 13 / 0 in 90,752 Lucent
wakes. The shorter jobs contribute fewer samples. In the writer
case all sixteen Vesper rounds had a wake exceeding 200 ms and
the longest took 812 ms beyond its due time. Five Lucent rounds
had wakes over 100 ms. In contrast, the two dense portraits have
five Lucent wakes over 100 ms compared to four in Vesper, despite
the decrease in late reader count. Do not extrapolate the absence
of a 200 ms wake to the separate peak comparison. Late rounds here
means a round with **p95** above 15 ms.

| Load | n V → L | Vesper ms | Lucent ms | Over 15 / 30 / 50 / 100 / 200 · V | Over · L | Late rounds V → L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two dense | 41484 → 33392 | 0.88 / 6.64 / 14.23 / 199.05 | 0.87 / 6.69 / 13.65 / 124.87 | 368 / 76 / 27 / 4 / 0 | 260 / 63 / 25 / 5 / 0 | 0/96 → 0/96 |
| One PNG | 26974 → 21616 | 1.22 / 9.31 / 27.24 / 328.48 | 0.85 / 6.21 / 13.25 / 131.58 | 577 / 235 / 117 / 45 / 10 | 160 / 27 / 9 / 2 / 0 | 0/48 → 0/48 |
| Cached, wind drawing | 25515 → 20019 | 1.19 / 9.72 / 27.16 / 292.43 | 0.88 / 6.24 / 12.46 / 81.06 | 578 / 225 / 124 / 46 / 6 | 135 / 26 / 5 / 0 / 0 | 0/48 → 0/48 |
| Two PNGs and a writer | 19262 → 15725 | 1.06 / 11.61 / 29.78 / 812.20 | 0.79 / 9.10 / 20.65 / 136.13 | 631 / 190 / 83 / 32 / 18 | 320 / 83 / 40 / 6 / 0 | 0/16 → 0/16 |

### Did the program change explain the different confirmation?

The first scheduled p95s of 9.834 and 68.959 ms came from Lucent
processes that ran hours apart. Compare the two Lucent revisions
directly. The original task, caller, painter and top-level
measurement scripts have identical sources. Other code, including
session checks, differs. Recheck both complete source inventories,
and use each revision's own workers. This post hoc experiment does
not replace either full comparison with Vesper.

A and B use the unmodified original call at `624f995` and `9094660`.
C and D are the same two choices with diagnostic marks. Each letter
starts a fresh interpreter, one two-image burst and eight complete
responses. Pilot separate. Repeat ABDC, BCAD, CDBA, DACB eight times.
Each letter occurs eight times in every position, and each ordered
immediate neighbour within a block occurs eight times. The 32 blocks
had one body digest, 71,472 nodes plus 8,260, two misses and eight
joins or hits per process. No additional throttle counts. The
scheduled columns give median / p95 / p99 / maximum in ms for 256
responses per row. The slow counts use 10 ms and indicate the number
of affected eight-reader groups.

| Revision | Scheduled to defer | Entry p95 | Inside p95 | Slow / groups | Reply p95 | Wakes n · p95 / max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · first | 1.698 / 11.969 / 23.152 / 34.998 | 11.942 | .501 | 16 / 7 | 3,603 | 19,928 · 10.65 / 122.97 |
| B · offered | 1.791 / 20.149 / 32.527 / 37.031 | 20.146 | .349 | 27 / 12 | 3,855 | 18,728 · 10.01 / 92.15 |
| C · first, timed phases | 1.506 / 48.923 / 122.061 / 135.399 | 46.931 | .486 | 24 / 9 | 3,433 | 19,301 · 10.88 / 135.16 |
| D · offered, timed phases | 2.979 / 21.923 / 33.018 / 34.492 | 21.893 | .398 | 52 / 22 | 3,608 | 18,956 · 10.23 / 111.22 |

A to B changes p95 by **+8.181 ms** (+68.35%). The interval is
[−1.990, +18.863] resampling 32 blocks, [−2.604, +18.414] resampling
eight complete four-order cycles. The paired median is −0.074 ms
[−0.459, +0.480]. The p95s by position in a block are 5.05, 10.69,
9.75, 18.09 for A and 15.64, 24.72, 14.03, 19.88 for B. There are
only 64 observations at each position. The complete response p95
change of +253 ms has an interval of [−518, +470]. A slowing of
initial responses is plausible and needs operational attention. The
data do not support assigning the earlier 59 ms shift to a specific
code change or declaring the two sources equivalent.

### Can a collection move to the first reader?

Use C and D only for this question. Keep fixed-size integer records
on the inherited clock for each call and the actual defer point.
Reconcile the 12.5 ms deadlines and the two rounded original values.
In both diagnostic arms all eight readers entered in order in all
32 bursts. For each late response, partition the interval from the
deadline through defer into the union of collection spans, loop
thread starts outside collection, other executor submission,
the loop's selector call and the remainder, in that order. Count
a category only above half. Independently overlap with worker phases.
Several readers can be waiting on the same interval. A selector call
can include the system wait, scheduling and resumption in Python.
It is not a direct measure of time waiting for the GIL.

| Late responses | GC | Start | Other submission | Select | Remaining | No majority | Also mostly within analysis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C · 24 in 9 bursts | 0 | 4 | 0 | 4 | 11 | 5 | 24 |
| D · 52 in 22 bursts | 22 | 13 | 1 | 4 | 4 | 8 | 44 |

In D, **32/32** periods from first deadline through last defer
contained a generation-zero collection on the loop. Starts were
0.018–0.588 ms after the first deadline. Every one ended before the
first invocation reached its sleep. Collection durations ranged from
2.78 to 32.49 ms, median 10.61 ms, with a median of 7.27 ms of loop
thread CPU. In C, only one collection overlapped this period. It
had already begun on another thread. This is a placement result
**with the observer installed**.

* In D block 17 (zero-based), collection took 32.49 ms, of which
  27.52 ms was loop CPU. The first two delays were 34.22 and
  34.49 ms. The third, 33.02 ms, included two loop thread starts
  totalling 19.80 ms. In block 2, the sixth reader was 28.79 ms
  late and spent 25.08 ms within two selector intervals.
* C block 0 had a 135.40 ms defer and a 135.16 ms late wake.
  Analysis spanned the wait. The recorded collection, starts and
  selector were not its main occupants. Seven late readers in this
  single block affect the marked distribution. In D the longest
  wake was 111.22 ms, outside the period of the first answers. Of
  the 33 wakes over 50 ms across C and D, only two were due before
  the last defer. Sixteen had a strict majority overlap with GC.
  Selector records stop at that last defer. No subsequent absence
  of such marks can be interpreted as absence of a selector wait.

B had no late first-position defer but twelve late second ones. D
had 21 late first and eleven late second. The marked p95 change
C to D is −27.00 ms [−85.92, +15.71], opposite to the point
estimate without marks. B to D added 0.695 ms [0.010, 1.628]
by paired median. There were no full collections in the marked
runs. These facts identify large costs and observer effects.
They cannot diagnose individual delays in the earlier unmarked
comparison.

## The earlier change in private response time

Did Vesper actually make a private acknowledgement slower, or did
two editions sample different parts of a long tail? The 43.80 and
64.24 ms figures in the Vesper handoff are observations of two
p95s. Their difference does not identify a cause. The ordinary
experiment has two stills. Charging the cost of making a GIF to
this comparison would misidentify the work.

### Testing the earlier risk again

I ran Aureole `93d6254`, Vesper `d0a5eb0` and Lucent `2305dfb`
as fresh triplets. The first two use the old [Vesper
runner](../bench/vesper_delivery.py) at the Vesper revision, the
last uses the corresponding one at the candidate. Verify the actual
module origins, Python inventories and the parsed body of the
inherited `ack`. Both historical branches select the same task.
Turn the old optional flag on **inside the isolated driver**. With
no eligible transition this makes no animation. Each test has
the same two-image barrier, body hash, water and eight responses.

There are 48 triplets and all six orders recur eight times. The
p95 of a position in the order thus represents 128 defer calls,
the pooled p95 represents 384. Separately compute changes with
intact triplets as the sampling unit and with intact cycles of all
six orders as a coarser unit. The second view has only eight
units. A difference of p95s of two streams is distinct from the
median paired change. Entry here is the difference of two timings
for the *same* acknowledgement in the old record. The readings
are rounded. Final answers remain in their own completion order.

A separate six triplets of fresh interpreters examine what each
reader does **after** acknowledgement. There is one untimed
read, then twelve rotations per process with reversed order in
the second six. Use the same live body, both winds for key
checks, and the same projection drivers. The complete call reads
the key, face, alternative description and reverse instrument.
It must reproduce its own result on every iteration. Other
operations run separately. These single-thread clocks test
repeated work and do not include an executor wait or predict
a simultaneous burst.

### How much lateness precedes entry

| Same 384 readings | Aureole | Vesper | Lucent |
| --- | ---: | ---: | ---: |
| Scheduled to defer, p50 / p95 / p99 / max, ms | 11.639 / 61.010 / 159.974 / 416.655 | 4.339 / 42.637 / 104.818 / 151.534 | 1.228 / 12.990 / 43.541 / 100.376 |
| Scheduled to entry p95 | 60.975 | 42.623 | 12.674 |
| Inside callback p95 / max | 0.081 / 1.800 | 0.042 / 1.940 | 0.214 / 1.464 |
| Scheduled to completion, p50 / p95 / max | 3,472.75 / 4,154.23 / 8,695.68 | 3,302.27 / 4,092.03 / 4,756.52 | 1,712.91 / 2,613.90 / 2,703.30 |
| Above 10 ms at entry / at defer | 202 / 203 | 117 / 117 | 24 / 24 |
| Bursts with a late defer, of 48 | 47 | 39 | 11 |
| Defer p95 when first / second / third | 67.34 / 55.92 / 68.66 | 58.91 / 22.57 / 40.62 | 5.98 / 22.37 / 8.60 |
| Loop wakes | 32,450 | 31,740 | 25,811 |
| Wake p50 / p95 / p99 / max | 2.00 / 13.64 / 34.95 / 509.94 | 2.15 / 13.41 / 33.13 / 279.65 | 1.26 / 7.63 / 16.71 / 183.11 |
| Round p95 above 15 ms, of 48 | 11 | 10 | 0 |
| Wakes over 15 / 30 / 50 / 100 / 200 ms | 1,382 / 424 / 183 / 58 / 6 | 1,311 / 391 / 139 / 32 / 2 | 329 / 78 / 21 / 5 / 0 |

All 144 bursts had two misses, eight pending shares and zero
byte-cache hits. The striking difference between the two historical
editions changed sign here.

| Difference of scheduled p95s, ms | Observed | Interval over triplets | Interval over cycles |
| --- | ---: | ---: | ---: |
| Vesper minus Aureole | −18.37 | [−42.91, −0.53] | [−42.91, +0.91] |
| Lucent minus Vesper | −29.65 | [−49.37, −11.62] | [−50.31, −12.77] |
| Lucent minus Aureole | −48.02 | [−74.35, −32.57] | [−77.24, −37.49] |

The historical difference is particularly sensitive to the sampling
unit. The paired change in the per-burst p95 of loop delay from
Aureole to Vesper was only −0.48 ms [−1.65, +1.11]. On the same
scale Vesper to Lucent was −6.12 ms [−7.01, −4.87]. I kept all
starts, including a brief low-priority document check around
triplet 20 during this diagnostic. This remains a shared host.

### What the original reader did after defer

| Single thread, 72 calls, median / p95 ms | Aureole | Vesper | Lucent |
| --- | ---: | ---: | ---: |
| Repeated fingerprint | 95.49 / 148.71 | 103.12 / 147.53 | 0.012 / 0.055 |
| Face | 0.134 / 0.503 | 0.177 / 0.778 | 0.033 / 0.115 |
| Description | 15.05 / 32.32 | 15.75 / 28.92 | 0.076 / 0.425 |
| Instrument | 10.51 / 16.39 | 9.96 / 18.33 | 0.030 / 0.136 |
| Ordinary state, heading, passage and milestones | 0.062 / 0.128 | 0.116 / 0.398 | 0.024 / 0.084 |
| Whole reading | 124.99 / 182.55 | 129.38 / 177.62 | 0.155 / 0.963 |
| Whole, thread CPU | 108.18 / 153.20 | 110.78 / 152.77 | 0.155 / 0.968 |

The historical `plant` callback, guild requirement, `_drawing`,
`_read_portrait`, `_render_bytes`, `_describe`, embed builders,
`read_state`, mood, heading, passage, body hash, fingerprint and
inherited driver had identical Python syntax trees. This controls
function definitions. It does not imply equality of the code
that they call. For instance, Vesper checked the actual flower
before giving it a line. Its alternative description used a
more accurate size comparison for a passenger. Its cache included
the animation indicator in its peak count, zero here. Both earlier
editions used the same two image keys.

There is no evidence here of a new multi-millisecond step before
defer in Vesper. Almost every late callback was already late on
entry. The new wording costs very little in this exercise. Work
*after* defer still competes with the next reader, due only 12.5 ms
later. Both older editions repeatedly traversed a very large body
to derive the key and describe the plant. In this experiment a
single full historical reading cost over 100 ms of median thread
CPU. Lucent can reuse the facts of that same verified object. The
first lookup on a new plant still pays the full walk.

The historical increase is a reproducible **risk of lateness**
but its direction between those two editions is not stable. The
actual thread that owned the interpreter at a given instant in
the original run is unknown. The Lucent p95 here is **2.99 ms
or 29.90% over 10 ms**. The first paired series under 10 ms does
not close that decision.

## What occupied the longest gaps

### The same hour under three kinds of work

Eight real observed-hour windows per edition with instrumentation
(four process pairs × two rounds). One body advances. Two portraits of
another living body begin with eight readers. Local Discord operations
complete against the synthetic transport. All answers and the new stored
state are checked. The loop can become late at any point in this work,
well after the eighth defer.

| Late by more than, ms | 15 | 30 | 50 | 100 | 200 | Worst, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper | 277 | 97 | 42 | 15 | 8 | 681.676 |
| Lucent | 261 | 84 | 33 | 3 | 2 | 253.165 |

The raw addresses below are **zero based** in
`measurements/diagnosis-tick.json.gz`. The clock begins with the timed
window. The study also keeps the trace-relative nanoseconds before
subtracting that origin. CPU readings bracket the named calls and
must not be allocated proportionally to their overlaps.

* **Vesper, one gap above 200 ms in every round.** Each overlapped
  serialisation for at least 96% of the gap. None included a recorded
  collection longer than 1.10 ms **within** the gap. In pair 3,
  round 0, wake 16 among the late wakes, a timer due at 820.567 ms
  ran at 1,502.243. The second serialisation call, the full JSON
  encoding, ran at 825.412–1,509.285, occupying 676.831 ms of
  that gap and consuming 668.800 ms of its own thread CPU over
  683.873 ms. The timer became due before the call. The overlap
  cannot establish the cause of the first few milliseconds. The
  separate single-call experiment reproduces a long stalled loop
  without waiting for a commit.
* **Lucent, both gaps in pair 2, round 1.** Wake 16 was due at
  943.452 ms. The query occupied the first 3.842 ms of its 253.165 ms
  gap. This probe measures execute separately from any subsequent
  fetch. Both projections and the save were active throughout.
  Serialisation had yet to begin. Wake 44 was due at 2,464.494 ms.
  Both arrangements and serialisation overlapped all 208.636 ms.
  The latter phase ran for 2,251.294 ms with 1,136.550 ms thread
  CPU. This is the entire incremental encoder, including hashing
  and release of the interpreter between calls. It does not show
  one 2.25 s uninterrupted JSON operation.
* Neither Lucent gap intersects GC or the transaction's commit,
  which ran at 3,907.217–4,088.191 ms. The preceding main-thread
  marks were 1.047 and 1.441 ms before the two deadlines. From those
  marks to the late wakes, process CPU was 262.48 and 247.94 ms,
  with only 2.63 and 28.69 ms on the main thread. The nearest
  enclosing kernel samples show 0.063 and 0.085 ms of added
  main-thread runnable wait. Neither bracket shows charged block
  reads, writes or cgroup throttling. This is compatible with
  interpreter contention. It cannot identify a single exclusive
  holder or rule out suspension, page cache traffic or host pressure.

### A large delay without a writer

In `diagnosis-double` pair 3, round 1 on Lucent, late wake 4,
the two rasters alone cover the entire 228.821 ms delay starting
1,361.974 ms into the timed work. All eight interactions were
already waiting for media. No recorded collection, new reader,
commit or journal write. From the preceding main-thread mark to
the wake, 229.833 ms elapsed, 268.459 ms of process CPU accumulated,
including 51.45 ms on the main thread. The 282.828 ms kernel
bracket includes 12.113 ms of additional main-thread runnable
delay, no change to physical I/O counters or throttled time.
These clocks have different start and end points. They do not
provide a partition of the gap. This run cannot be used to
explain the 211.492 ms maximum of the independent untraced study.

### How often each overlap occurs

These are the twelve **instrumented** settings. Four rounds each
with eight for double and for the concurrent tick give 56 windows
per arm, 44 containing an eight-reader burst. The opening controls
use cups. All 352 replies arrived. Intersect the interval from the
probe's deadline to the observed wake with the actual begin / end
pairs on every thread. For a reader use scheduled arrival through
defer start. Within one category take the union of intersections
first. Count a category below only when it covers at least half the
delay. Two categories can account for the same interval. A thread in
a function might itself be waiting for another thread.

| Interval | Edition | n | Collection | Graph | Raster | Reading | Serialisation | Executor or DB wait |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Wake > 15 ms | Vesper | 1,073 | 51 | 749 | 426 | 636 | 45 | 315 |
| | Lucent | 547 | 59 | 324 | 252 | 25 | 111 | 13 |
| Wake > 100 ms | Vesper | 45 | 0 | 33 | 13 | 38 | 8 | 19 |
| | Lucent | 8 | 2 | 5 | 4 | 0 | 1 | 0 |
| Wake > 200 ms | Vesper | 9 | 0 | 8 | 0 | 9 | 8 | 8 |
| | Lucent | 3 | 0 | 2 | 1 | 0 | 1 | 0 |
| Defer > 10 ms | Vesper | 114 | 5 | 107 | 12 | 110 | 0 | 21 |
| | Lucent | 44 | 7 | 43 | 13 | 0 | 0 | 12 |

Graph covers analysis, projection and arrangement. Raster covers
painting, composition and the two encoders. Reading groups the
snapshot, key, prose, alt and instrument spans. Serialisation
includes decoding. Neither DB commit nor checkpoint touched a
delay over 100 ms. SQL begin, read, write or rollback *touched*
one of 45 and two of eight such wakes. No recorded kernel
bracket containing a wake over 100 ms had a positive disk read or
write byte delta. All 1,620 late wakes had zero observed cgroup
throttling delta. The counter brackets are coarse and include work
outside the wake. Absence of a change is no guarantee of immediate
storage or processor service.

During the cache miss with readers in pair 0, round 0 of Lucent,
a wake was 102.08 ms late. Generation 1 collection overlapped
100.75 ms and occupied 97.95 ms of collector-thread CPU over its
101.24 ms callback bracket. During the queued opening at pair 1,
round 1 a wake was 100.33 ms late. Generation 0 overlapped 96.68 ms,
92.73 ms of thread CPU over 98.34 ms. These are strong candidates
for actual collector interference. The other six long delays
had no collector overlap. The largest runnable delay in the
containing brackets fell from 98.81 to 12.11 ms.

| Generation | Edition | Runs | Wall sum ms | Median ms | Longest ms | Thread CPU sum ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | Vesper | 1,221 | 1,120.52 | 0.008 | 74.18 | 931.46 |
| | Lucent | 341 | 1,727.89 | 0.403 | 98.34 | 1,538.44 |
| 1 | Vesper | 107 | 936.00 | 0.222 | 65.08 | 825.45 |
| | Lucent | 33 | 640.80 | 12.911 | 101.24 | 583.26 |

There were no generation 2 events **inside these windows**. Initial
construction and later cleanup are outside them. Fewer collections
can coincide with *more* total collector time and a different
distribution of surviving objects. Subtracting these spans from
wall time would not establish a speedup.

### Seven large containers can be expensive to scan

Even several hundred young **objects** can carry many more
**references**. One projected body has four anatomical sequences
and three fresh arrays for a pose. In the 71,472 + 8,260 example
there are 7 × 79,732 = 558,124 slots. An integer with a small
value can have many references from the same tuple. Counting
unique integers would answer the wrong question.

Try five layouts on the same inspected arithmetic on `2305dfb`.
Only the host reaches the experimental 16,384 cutoff. Replace
the working coordinates with privately writable binary64 storage,
or freeze the two anatomical coordinate sequences and two index
sequences into bytes viewed as doubles and signed 64-bit integers.
The final variation also constructs anatomy directly in numeric
storage. Compare the host **and** guest, with and without wind,
at water 0, 0.7 and 1. Check ordered numerical results as binary64,
including coordinates, indexes (exactly representable here), path
lengths, pitch, envelopes and both bases. Check the protection
bytes alongside the numerical arrays. Check both fully encoded
PNGs. All five layouts matched. No representation is substituted
for authoritative plant data or the actual image keys.

For discovery only, take an inventory when GC starts. Inspect
tracked tuples and lists of length at least 8,192 in generations
about to be visited. Classify them by first element. These are
the counts of their **slots** at the first generation-zero start
in the second isolated draw of each layout. The listener itself
perturbs allocation and timing. A slot count is not a trace of
the collector's internal visits.

| Layout | Float tuples | Integer tuples | Float lists | Total |
| --- | ---: | ---: | ---: | ---: |
| Plain | 159,464 | 159,464 | 239,196 | 558,124 |
| Projected only | 159,464 | 159,464 | 24,780 | 343,708 |
| Anatomy only | 16,520 | 16,520 | 239,196 | 272,236 |
| Both | 16,520 | 16,520 | 24,780 | 57,820 |
| Both, direct build | 16,520 | 16,520 | 24,780 | 57,820 |

For the relative test, drop the enumeration. Use the same small
preallocated start / stop recorder around each complete asynchronous
run including loop teardown. Compare plain, sealed anatomy, and
both with ordinary initial construction. Use twelve process groups,
all six orders twice, four bursts in each fresh interpreter. Each
burst has two real winds and eight answers. Check the same body,
answer, water and two image digests on all 144 runs. Wall time for
the actual load and the reader and wake intervals have their own
boundaries inside the longer collection window. The process high
water includes constructing the very large test organism.

| Observation | Plain | Anatomy | Both |
| --- | ---: | ---: | ---: |
| Process peak MiB, median of 12 | 147.98 | 144.82 | 131.47 |
| Peak increase over loaded high water MiB | 77.84 | 74.85 | 61.28 |
| Generation 0 / 1 / 2 collections | 227 / 12 / 0 | 238 / 12 / 0 | 245 / 12 / 0 |
| Sum in collections per burst ms, median / p95 | 36.68 / 76.28 | 29.51 / 79.53 | 18.80 / 41.70 |
| Largest single collection ms | 71.25 | 176.32 | 33.01 |
| Collector thread CPU per burst ms, median | 33.63 | 25.55 | 14.03 |
| Load CPU ms, median | 1,881 | 1,931 | 1,942 |
| Load wall ms, median / p95 | 1,662 / 2,176 | 1,723 / 2,411 | 1,699 / 2,195 |
| Response ms, median / p95 | 1,597 / 2,144 | 1,647 / 2,338 | 1,648 / 2,159 |
| Defer p95 ms / above 10 in 384 | 6.59 / 9 | 9.36 / 16 | 7.41 / 12 |
| Wakes / above 15 | 24,734 / 259 | 25,070 / 275 | 25,070 / 278 |
| Pooled wake p95 / max ms | 7.30 / 141.53 | 7.54 / 198.88 | 7.57 / 710.09 |

The combined treatment saved a paired 16.55 MiB [14.75, 19.98]
of high water and 17.48 ms [13.87, 18.87] of GC per burst. In
exchange, changes to load CPU and wall were −1.27 [−125.14, +260.52]
and +31.25 [−102.31, +242.14] ms. Response +15.40 [−107.06,
+242.18] ms. Numeric buffers avoid many GC references, but reading
a double back into Python has a cost. The remaining thread and
native work is substantial. With anatomy alone the p95 response
even lengthened by 194.13 [43.60, 518.93] ms.

The largest wake delay in the combined arm is real and retained.
In process group 1, trial 1, zero-based, that burst had just
20.95 ms **total** recorded collection. Its load took 2,777.91 ms,
and the next one took 3,604.83 with wake p95 15.99 ms. No phase
trace in this study can assign the long delay. The shared cgroup
recorded seven extra throttled periods and 152.7 ms of throttled
time across the complete experiment. This is not a timeline for
either burst. Conversely, in the anatomy-only arm, group 6 trial 2,
there were 307.36 ms of collection, 261.83 ms of collector-thread CPU
and a 178.30 ms wake maximum. The intervals need not coincide.
An isolated peak or an average GC improvement does not predict
the loop tail.

I kept the existing arrays. The packed versions show genuine savings
on large poses but offer no clear gain for the end-to-end wait here.
Storing a releasable view directly in a loaned body would also break
the intended ownership contract. Even a read-only view over immutable
bytes can be released by a reader. A future alternative could store
only immutable bytes behind private per-reader views. It would have
to repeat the end-to-end and ownership checks on that actual design.
The ordinary isolated-image process peaks already meet the targets.

### An apparent regression inside blade geometry

At 71,472 nodes the earlier cold profile showed an abrupt jump
on repeated calls to build the **same 64** leaves. There are two
plausible explanations. A blade could have become expensive, or
an expensive operation might happen while its clock is running.
I repeated three fixtures with both editions. Four fresh pairs
of eight draws each ran the existing profile, reading its live
innermost label when a collection started and stopped. Four more
pairs timed just the blade call inside an otherwise ordinary draw
and took a key afterwards. In both cases the observer writes
fixed numeric fields into preallocated space. No GC policy
changed. The profile keeps its preliminary collection after
fixture construction. The lighter control first checks a known
image and has no explicit collection.

| At 71,472 + 8,260 | G0 / G1 inside blade | Blade ms | GC there ms | Remainder ms | All GC through key ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vesper, profile | 4 / 0 | 1.75 | 0 | 1.67 | 11.93 |
| Lucent, profile | 20 / 4 | 14.12 | 12.95 | 1.02 | 14.69 |
| Vesper, lighter control | 0 / 0 | 1.80 | 0 | 1.80 | 13.48 |
| Lucent, lighter control | 24 / 4 | 14.16 | 12.51 | 1.19 | 13.50 |

Times are medians across 32 draws per row. The remainder is a
per-draw difference. Stack labels can include the few instructions
outside the two clock reads. None of the 52 Lucent collections
in these leaf spans recovered an object. None of the 384 draws
across the three fixtures triggered a generation-2 event through
the key. At 11,926 and at 218 nodes no Lucent collection was
inside this function. At 71,472 it happened in every profile
draw from the third on, and in every lighter draw from the
second on. In Vesper's profile 24 young collections instead
fell inside the optical graph. Across all 32 lighter draws,
collection used 422.36 ms of CPU in 422.30 ms of elapsed time
on Lucent, compared with 474.45 and 473.88 on Vesper.

The repeated jump is predominantly a collection charged to the
current caller. The earlier array experiment shows how many slots
such a collection can encounter. A small trigger allocation does
not identify the objects whose scan took the time. This observation
also explains why forcing a collection before the blade clock
would produce an attractive and misleading result. The ordinary
cost of collection belongs to the complete draw.

### What the clocks cost

One and the same Lucent build (`624f995`). This comparison toggled
only the diagnostic treatment in `lab.windows`. Both modes use a
monotonic clock and an ordinary 1 ms ticker. The treatment adds
phase hooks, collection callbacks, traced wakes and a separate
thread sampling kernel counters every 25 ms when scheduled. Sampler
setup, export and offline correlation are outside the timed interval.
For each load ten fresh interpreter pairs in alternating order
ran two rounds each. Every round required two misses and eight
shared reads. Inputs, deliveries and image identities agreed within
each pair. No trace overflow. No observer penalty is subtracted
from any other series.

| Two jobs plus eight readers | Ordinary | Traced | Paired difference [95% interval] |
| --- | ---: | ---: | ---: |
| 218, CPU per round | 948.99 | 1,066.88 | +262.35 [+32.16, +346.81] |
| 218, elapsed per round | 676.27 | 766.36 | +166.91 [−2.62, +267.32] |
| 218, scheduled to defer | 1.179 | 1.481 | +0.339 [+0.030, +0.798] |
| 71,472, CPU per round | 2,026.50 | 2,513.53 | +401.93 [+13.19, +614.13] |
| 71,472, elapsed per round | 1,770.12 | 2,042.82 | +217.48 [−51.27, +470.17] |
| 71,472, scheduled to defer | 1.426 | 1.684 | +0.254 [−0.043, +1.015] |

Medians in ms. There are 20 rounds and 160 defers per cell. The
two instrumented loads produced 10,908 and 15,302 trace records
and 534 and 964 counter samples respectively. The CPU change is
large enough to matter (+24.56% paired on the dense fixture,
+20.05% paired on the large fixture). It is a cost of
the **treatment as a whole**, including any change in scheduling.
Even the sign of the p95 shift for defers remains uncertain.
The intervals for traced minus ordinary p95 were −110.56 to
+10.65 ms and −61.70 to +25.35 ms. The longest individual wakes
were **shorter** with tracing in both cases (124.22 to 59.87 ms
and 177.89 to 168.18 ms). Use the traces to locate a particular
pause. Estimate the frequency and budget impact separately in
the ordinary runs. See `precision` and `precision-results`.

### Change the four sequences only while building them

At the first scheduled arrival, the worker may still be filling
the first four large lists. Changing the returned sequences has
little effect on that part of the call. I tested a narrower
alternative on `9094660` in one private source copy. For a body
of at least 16,384 nodes create the working x and y as double
arrays and the counts and continuation indices as signed 64-bit
arrays. Each count is bounded by the list length, each index is
a valid slot or −1 or −2. The public result stays a frozen set of
ordinary tuples. No reader receives a shared memory view. Neither
the guest here nor the pose working lists changed.

At the first analysis checkpoint the four temporary host
containers exposed 285,888 Python referents in all vs four in
the alternative. The guest retained four groups of 8,260. Count
references, including duplicates. A separate untimed check matched
every final value, signed coordinates and masks, the six projections
at moisture 0, 0.7 and 1 with and without wind, and the two PNG files.
The later conversion back into tuples has to materialise numbers.

Run another 32 four-order blocks, each with a fresh process for
each of two ordinary and two separately instrumented treatments.
Same order design as in the direct Lucent comparison. Exclude one
pilot. Values are ms for 256 replies per treatment. The final
column uses every wake. The process CPU includes fixture preparation.

| Temporary storage | Defer median / p95 / p99 / max | Late / bursts | Reply p95 | Median CPU | Wakes n · p95 / max |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lists | 1.882 / 18.071 / 26.341 / 31.761 | 39 / 17 | 3,787 | 9,252 | 18,689 · 10.74 / 139.66 |
| Arrays | 1.683 / 28.534 / 225.825 / 237.743 | 25 / 7 | 3,788 | 9,662 | 18,813 · 10.46 / 238.24 |
| Lists with marks | 2.646 / 23.508 / 53.327 / 78.549 | 59 / 20 | 3,656 | 9,023 | 18,589 · 10.32 / 163.10 |
| Arrays with marks | 1.858 / 22.703 / 205.534 / 217.753 | 35 / 11 | 3,652 | 8,167 | 19,027 · 9.99 / 217.07 |

In the marked runs, each first response group overlapped one
generation-zero collection. 32 vs 31 of these ran on the loop.
Median duration fell from 9.84 to 5.31 ms, collector thread
CPU from 7.10 to 4.80 ms. Collections lasting at least 10 ms
fell from 15 to seven. The marked array run's longest wake
(block 15) started at 38.37 ms and ended at 255.44 ms, after
the collection ended at 19.31 ms. Analysis overlapped all
217.07 ms and a reading overlapped 197.76 ms. The monitored
submission and selector calls leave 187.28 ms elsewhere.
Neither a scheduling diagnosis nor a specific native or
collector cause follows from this overlap.

**Keep the lists.** Without timing hooks the paired defer change
is −0.112 ms [−0.773, +0.416]. The p95 change is +10.46 ms
[−10.78, +189.11]. Six responses in the last array burst exceeded
100 ms. All remain in the estimate. Omitting one burst at a time
moves that arm's p95 between 16.21 and 28.53 ms. The complete
reply p95 change is +1.34 ms [−492.55, +676.33]. The lower number
of misses and the reduction in observed early collection cost do
not buy a reliable gain in response time.

## Thread starts and time outside the loop

### Bring the workers forward

A start can delay an acknowledgement. Is it worth preparing the
executor at launch? I changed the timing of the starts in an
isolated comparison at `2305dfb`. The three treatments were the
normal cold executor and barriers requiring three or five
simultaneously running threads before the real work. The
executor was otherwise unmodified. All three used the same
light instrumentation. I measured calls to `Thread.start`,
submission, description, body analysis and projection, and
recorded collection callbacks. These scopes include waits.
The calls to `Thread.start` run **on the event loop**.

Twelve blocks, rotating all six orders twice. For each treatment
each fresh process completes four separate rounds with a new
event loop and client each time. The fixture stays resident.
Every round brings up both actual painters, then schedules all
eight readers, 12.5 ms apart. Every result, payload identity,
body, water value, miss count and peak job count is checked.
Preparation follows instrumentation setup and precedes the
client. Total elapsed time here includes preparation, opening
the synthetic client, the work, checking and closing it. The
ordinary defer and wake clocks do not include the warm-up.
Only the measurements without a warm-up are comparable with
the intended startup path.

The following tables give milliseconds. Per treatment, 384
responses and 48 rounds. The final column is the median
through the client, including preparation. Wake statistics
are pooled. Each folder also holds per-round observations.

| Body, threads beforehand | Prep | Defer p50 / p95 / p99 / max | >10, affected rounds | Final response p50 / p95 | Wakes p95 / max | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 71,472, none | <.01 | 1.16 / 6.72 / 84.81 / 114.02 | 9, 4 | 1,651 / 2,296 | 7.48 / 160.74 | 2,113 |
| 71,472, 3 | 3.05 | 1.13 / 5.72 / 25.10 / 49.71 | 10, 5 | 1,682 / 2,698 | 7.36 / 439.32 | 2,085 |
| 71,472, 5 | 3.80 | 1.11 / 5.71 / 51.88 / 73.80 | 15, 9 | 1,627 / 2,282 | 7.36 / 200.26 | 2,022 |
| 218, none | <.01 | 1.41 / 18.52 / 76.13 / 109.15 | 32, 8 | 591 / 972 | 5.16 / 254.00 | 668 |
| 218, 3 | 2.64 | 1.31 / 10.78 / 92.56 / 117.71 | 22, 6 | 600 / 1,358 | 5.04 / 113.41 | 681 |
| 218, 5 | 3.55 | 1.15 / 10.51 / 30.78 / 78.69 | 21, 14 | 591 / 948 | 4.75 / 159.52 | 667 |

Compare each number of prepared threads against no preparation in
the **same** block. The defer p95 changes for three and five on
the large body were −1.00 ms [−6.57, +2.51] and −1.01
[−6.85, +12.69]. On Dense they were −7.73 [−45.49, +44.93]
and −8.01 [−46.48, +4.45]. None of these 95% block intervals
excludes zero. All four intervals for the paired median change
in total time through the client, including preparation, also
straddle zero. Compare tail counts with the number of distinct
groups that experienced one. The latter can grow while the
former falls.

Let each reader's interval start at its due time and end at its first
local defer call. Intersect it with the union of collection intervals,
then the part of thread startup outside collection, then the
remaining synchronous `run_in_executor` calls, leaving the rest
unassigned. Count a row only for a strict majority of its time.
This partitions **the reader's own delay**, including work on
behalf of other readers. Several readers can wait for the same start.

| Body, threads | Over 10 | GC | Start | Other submission | Elsewhere | No majority |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 71,472, none | 9 | 0 | 0 | 0 | 8 | 1 |
| 71,472, 3 | 10 | 1 | 1 | 0 | 8 | 0 |
| 71,472, 5 | 15 | 0 | 0 | 0 | 15 | 0 |
| 218, none | 32 | 3 | 6 | 1 | 17 | 5 |
| 218, 3 | 22 | 0 | 10 | 4 | 6 | 2 |
| 218, 5 | 21 | 1 | 1 | 0 | 19 | 0 |

Starts beginning between the first due time and the last defer
fell from 63 to 14 to 1 with the large body and from 60 to 12
to 1 with the dense crown. There were no full collections in
any of the 288 client rounds. Three examples from `marks.csv` and
`readers.csv` (block starts at 0, round and reader at 1) show
why advance thread creation is an incomplete remedy.

* Dense, block 3, none, round 3. A submission took 116.79 ms,
  including an 83.96 ms generation-0 collection **on the loop**
  (80.76 ms of its thread CPU) and a separate 26.12 ms start.
  Reader 2 waited 109.15 ms, intersecting 74.70 ms of that
  collection and 26.12 ms of the start.
* Dense, block 5, three, round 2. There were still starts of
  26.38 and 80.79 ms. The latter used 39.33 ms of loop CPU
  in an interval with 134.38 ms of process CPU. Reader 4 was
  117.71 ms late. Its delay overlapped 89.86 ms of thread
  starts and no recorded collection.
* Large, block 8, none, round 1. All six responses over 50 ms
  in the cold treatment came from this one round. The fourth
  callback entered 113.85 ms late. It deferred at 114.02 ms.
  This overlaps one analysis the whole way and no collection
  or thread start. Fully 99.52 ms was outside both GC and
  synchronous submission. In contrast, the whole second
  body lookup used 0.11 ms of **its own** CPU in 289.92 ms
  elapsed. A waiting worker is not doing a second traversal.

### A bound on the long gaps

Unlike the full trace, these diagnostic rounds kept the ordered
wake delays, without the absolute time of each wake. It is
possible to bound the overlap rather than guess a point.
The client starts before the ticker. Every positive sample
`d` consumes at least `1 ms + d` from its own arming until
its return. Give a reported zero a lower bound of zero.
Sum the predecessors and add 1 ms to obtain a lower bound
on a particular due time. For the upper bound work back
from the earlier of client exit and the first reader's due
time plus timed wall plus the final recorded delay. The
first reader is scheduled after timed begin. Every included
wake is due by timed end, even if it returns later. Subtract
the following samples' lower bounds and the delay in question.

Over that range the overlap of a sliding gap of fixed length
with a union of intervals is piecewise linear. Test both
endpoints and each possible coincidence of a gap edge with
an interval edge. The private `wake-bounds.py` does this
in integer ns for all 18 delays over 100 ms. Bounds apply
to observed scopes, including time away from the CPU.

* Large, block 10, three, round 1. Wake 130 of 504 missed
  by 439.322 ms. It fell due between +172.28 and +383.15 ms
  relative to the first reader. At least 433.31 ms intersects
  projection. A worker collection occupied 28.67 ms inside
  the gap. A projection spanning +164.64 to +816.46 ms used
  152.82 ms of its own CPU, with 515.28 ms of process CPU
  over its whole extent. No new cgroup throttle in the block
  for this treatment. The last defer was already over.
* Large, block 7, five, round 1. Of 200.26 ms, at least
  200.21 were inside analysis or projection. No overlap
  with collection and no new throttle for that process.
* Dense, block 3, none, round 3. Wake 2 missed by 120.00 ms
  and overlaps at least 76.31 ms of collection. Wake 247,
  **in the same round**, missed by 254.00 ms with no
  overlap with collection, analysis or projection. The
  throttle count advanced once across **four** rounds.
  There is no basis to assign it to that delay.

A scope can be active while another thread holds the GIL, or
while neither thread runs. Even a tight bound on wall overlap
is insufficient to assign CPU or blame. The long wakes
persist with the starts moved. The test does not justify
mandatory work before accepting connections.

## A late wake during a write

### A fully correlated observation

I repeated `tick` with a second layer of diagnostic hooks around
the predecessor read, validation, the writer's compare, its upsert
and the context manager's actual exit. In Lucent I also timed each
call that builds the next list of node dictionaries, each JSON
piece and each digest. `diary` holds four alternating process pairs
on Vesper and `2305dfb`, two independent hours each, with new
clients and databases. Every hour here means **one** synthetic
biological step on an occupied old body while two different images
and eight replies are in flight. Each had one public edit after
the tick. Body digests before and after the step agreed across
runs. All 16 traces were complete.

| Diagnostic, 8 hours per build | Vesper | Lucent |
| --- | ---: | ---: |
| Median elapsed / process CPU, ms | 5,094.63 / 6,126.96 | 3,896.85 / 4,625.12 |
| Observed wakes | 9,258 | 7,975 |
| Over 15 / 30 / 50 / 100 / 200 ms | 304 / 101 / 45 / 16 / 8 | 223 / 60 / 23 / 4 / 0 |
| Median / highest round p95, ms | 11.05 / 13.97 | 11.15 / 12.45 |
| Median / highest round p99, ms | 31.32 / 45.77 | 26.07 / 28.84 |
| Longest delay, ms | 634.53 | 124.00 |

For each row below, sum all same-kind spans in an hour and take
the median of those eight sums for wall and thread CPU separately.
Nested rows overlap. The three commits include the other transactions
in the window. The predecessor execute and the subsequent fetch are
measured independently because `execute` need not return the full row.

| ms, wall / thread CPU | Vesper | Lucent |
| --- | ---: | ---: |
| save_tick | 1,624.40 / 1,282.38 | 1,811.97 / 1,234.95 |
| Traced serialisation | 736.63 / 647.09 | 985.80 / 620.52 |
| Start predecessor read | 48.15 / 30.14 | 64.09 / 61.37 |
| Fetch row | 72.87 / 59.22 | 54.27 / 50.39 |
| Compare under lock | 120.64 / 111.78 | 177.72 / 172.47 |
| Write proposed state | 178.61 / 153.14 | 143.51 / 138.73 |
| Three commits | 65.22 / 27.33 | 64.25 / 35.01 |

There is a price to interruptible encoding. Lucent's writer
spent **longer** inside `save_tick` in this series. The CPU
difference is modest. The serialisation hooks see three Vesper
spans and one large Lucent span. In Lucent the latter includes
the internal measurements of 624 node lists and 627 JSON calls
per hour. Do not treat their timing as a direct estimate of the
production CPU cost. Nor does an interval that includes competing
work measure exclusive possession of the interpreter.

### Where the late pulse falls

* In **every** Vesper delay over 200 ms, serialisation occupied
  at least **95.95%** of the overdue interval. No commit overlapped
  these eight events. The longest interval, 634.53 ms, contained
  634.51 ms of serialisation and 28.73 ms of collection while both
  painters were analysing. Neither a full collection nor slow
  commit time accounts for this magnitude. Two other, shorter
  Vesper delays spent 119.78 and 111.95 ms in access to the prior
  record.
* The maximum intersection of any late interval with a commit
  was 47.32 ms on Vesper, 28.41 ms on Lucent. **Nine** late
  intervals on Vesper and **one** on Lucent touched a commit.
  An individual Lucent commit could still last 107.06 ms.
* None of the four Lucent delays over 100 ms overlapped a commit,
  a query or a collection. The surrounding counter samples showed
  no cgroup throttle increment in these four cases. Three coincided
  with both painters doing geometric work and the full interval
  lay inside the proposal encoder. The other lay entirely within
  public raster work after the save.

`join-edge.csv` puts two bounds on assembly, the return of the last
piece and entry into the digest of the complete text. The interval
includes Python bookkeeping, possible descheduling and the join.
It excludes every timed JSON call. The delayed portion is the
intersection with the overdue window. The process and loop CPU
columns start at the **preceding loop mark**, 1.02–1.06 ms before
the deadline in these four cases.

| Pair / hour / late wake, zero-based | Delay | Assembly window | Delayed portion | Bracket process / loop CPU, ms |
| --- | ---: | ---: | ---: | ---: |
| 1 / 0 / 21 | 124.00 | 122.39 | 119.15 | 137.31 / 1.18 |
| 0 / 0 / 21 | 116.00 | — | — | 117.31 / 31.75 |
| 3 / 1 / 23 | 114.23 | 100.62 | 100.62 | 114.53 / 0.51 |
| 3 / 0 / 26 | 100.15 | 88.16 | 88.16 | 108.07 / 2.40 |

In three other hours the assembly interval was under 13 ms.
The data identify a remaining long stretch between bounded work
units. The trace cannot show which thread held the GIL at each
instant or how much time the kernel spent mapping pages. Socket
time is absent. Per-wake rows, participating spans, counter deltas
and the disjoint subcalls are retained in `notebook`.

### Is the final join the problem

After the joint observation I ran a separate diagnostic on
`2305dfb`, adding the worker's own clocks, switches, minor and
major page faults immediately around the complete encoder, last
assembly operation, proposal digest and write. The ordinary trace
continued through the commit, publication and completion. Each
child used one of the following bodies of code for its two
independent observed hours, in every case with both images, eight
private replies and the public edit.

1. Flat, the list of strings with one final join and a digest over
   bounded UTF-8 slices.
2. Sections, up to 32 groups of pieces. Join each group and append
   locally. CPython can sometimes extend the result in place. If
   every append copies the prefix, the fixed cap keeps the work
   linear but does not keep the constant small.
3. Stream, append each ASCII piece to `BytesIO`, obtain immutable
   bytes, digest those bytes and bind them explicitly as text on
   a UTF-8 database. A quick `getvalue` could simply relocate a
   large allocation or copy to an earlier append or to SQLite.

All three used the actual transaction. The postcondition includes
the SQL storage class, byte agreement with an independent complete
`json.dumps`, successful reading against the proposed index and
ordinary state, journal and media checks. In a separate in-memory
control I bound both a string and its ASCII bytes through
`CAST(? AS TEXT)` on UTF-8, UTF-16le and UTF-16be databases.
The string worked throughout. The bytes produced the wrong
content on **both** UTF-16 databases even though `typeof` still
reported text. A raw binding without evidence of matching encodings
is unsafe.

All six orders ran in fresh processes, two measured hours per arm
in each triplet. All 36 stored texts were 15,109,849 bytes, with
SHA-256 `17231cb4dc95a45c02e37ca16c538ea5e16f556e8be095d80336969f4a5a77da`.
The values below are medians over twelve hours per arm unless
labelled otherwise. Time is in ms. The high RSS sample includes
the loaded population and all concurrent work. The sample before
the run supplies the baseline for the increment.

| Diagnostic | Flat | Sections | Stream |
| --- | ---: | ---: | ---: |
| Elapsed / process CPU | 3,923 / 4,845 | 3,845 / 4,645 | 3,332 / 4,195 |
| Sampled peak / increase, MiB | 423 / 116 | 419 / 116 | 383 / 91 |
| Whole save, elapsed / thread CPU | 1,774 / 1,280 | 1,467 / 1,122 | 1,427 / 1,081 |
| Complete encoder, elapsed / thread CPU | 897 / 591 | 700 / 482 | 675 / 505 |
| Final assembly, elapsed / thread CPU | 66.23 / 64.00 | 97.90 / 84.71 | 0.04 / 0.04 |
| Proposal digest, elapsed / thread CPU | 125 / 31 | 109 / 25 | 16 / 15 |
| Upsert, elapsed / thread CPU | 169 / 156 | 138 / 131 | 145 / 141 |
| Commit total | 66 | 52 | 55 |
| Minor faults in last assembly / upsert | 3,689 / 7,379 | 4,835 / 7,379 | 0 / 3,690.5 |
| Total wakes | 12,413 | 11,941 | 11,469 |
| Above 15 / 30 / 50 / 100 / 200 | 396 / 108 / 45 / 8 / 0 | 313 / 74 / 28 / 5 / 0 | 263 / 89 / 34 / 5 / 0 |
| Per-hour wake p95 / largest individual delay | 11.42 / 156.91 | 10.88 / 162.47 | 8.59 / 174.59 |
| Per-hour median confirmation / completion | 4.71 / 2,908 | 7.05 / 2,668 | 8.17 / 2,509 |

In Flat, assembly occupied at least half the overdue interval on
eight wakes over 50 ms, including three over 100. In Sections the
counts were two and zero. Spreading the work can shorten a pause
and **increase** the duration of assembly. Sections also made
more memory references that trapped into the kernel. A minor fault
can mean first use of a newly allocated page. There were no major
faults within these encoder or upsert intervals. A fault count
does not measure disk time.

With Stream the paired change in the sampled peak was −39.65 MiB
and that in wake p95 was −2.77 ms. Both were lower at the median
of each of the six blocks. The corresponding change in elapsed
time was −464 ms, with block medians from −2,661 to +941. These
are observed ranges. With only six blocks I would not infer a
reliable improvement of elapsed time or of reply latency. The
174.59 ms delay was entirely inside the save and another worker's
analysis, outside the encoder and upsert. Another 148.18 ms delay
lay in both the encoder and two geometry passes. The final buffer
access overlapped only 0.04 ms of it. No collection or reported
throttle covered either delay. Stream merits independent testing
because of memory and the specific assembly cost.

### Testing the complete buffer path separately

For this question I made a separate copy of the 252 Python files
of `2305dfb`, changing the encoder, writer and their tests only.
After the failing tests, the experiment determined the encoding
on each opened connection, used ordinary text for other encodings
and refused a mismatched buffer at the binding site. The three
encodings, a second connection, commit failure, restart, exact
digest and span checks passed. There was **no** schema change.
This variant is preserved in the private measurements, outside
the shipping tree.

Twelve new alternating process pairs, excluding one separate pilot.
Each child ran one normal `tick` with the phase probes off, two
stills and eight scheduled readers. The child then prepared three
separate commissioned stores and saved four real hours per store.
Each hour used all prior minute checkpoints. The first proposed
body followed a fresh open and had no reusable ranges. The next
three could reuse ranges published at commit. Time the entire
`save_tick`, including the predecessor check, annual entry, history
and transaction. Exclude generation of the proposed organism,
the 59 preceding checkpoints and the independent postcondition.
After each write the stored text had to equal the single-call
standard encoder and the reference digest had to match. A fresh
open had to reproduce the final body and year. All 288 writes
agreed. This tests preservation of the historical hour in the
current model. No real data entered either process.

| Host and step | n per arm | Original ms | Buffer ms | Median paired change [95%] |
| --- | ---: | ---: | ---: | ---: |
| 218, first | 12 | 5.20 | 4.86 | +0.02 [−14.69, 1.43] |
| 218, later | 36 | 3.97 | 3.93 | −0.01 [−0.41, 0.90] |
| 11,926, first | 12 | 114.87 | 97.58 | −19.36 [−36.46, 19.18] |
| 11,926, later | 36 | 57.02 | 58.22 | +0.06 [−11.86, 15.08] |
| 71,472, first | 12 | 795.97 | 833.11 | +57.28 [−118.12, 119.44] |
| 71,472, later | 36 | 348.44 | 342.91 | +18.90 [−79.42, 74.06] |

All intervals keep a pair of processes together. For the largest
host, summing the four saves first gave paired changes of −28 ms
[−364, 520] elapsed and −41 ms [−360, 426] CPU. Total minor faults
during the four calls **increased** by 3,662 [1,832, 7,413] in
the paired comparison. The reduction inside the upsert in the
first diagnostic cannot stand for this result.

| Concurrent hour | Original | Buffer | Change [95%] |
| --- | ---: | ---: | ---: |
| High-water RSS including setup and readback, MiB | 532.65 | 506.13 | −28.44 [−42.53, −17.54] |
| Elapsed inside the burst, ms | 3,944 | 5,017 | +278 [−490, 1,643] |
| CPU inside the burst, ms | 4,552 | 5,638 | +364 [−737, 1,620] |
| Wake p95 per burst, ms | 9.39 | 10.64 | +1.87 [−0.53, 2.96] |
| Scheduled defer p95, 96 per arm, ms | 31.40 | 22.80 | −8.60 [−18.60, 9.13] |
| Scheduled completion, 96 per arm, ms | 2,802 | 3,338 | +302 [−415, 842] |

RSS here is the child high water through the first client
exercise, before the three isolated stores. A high water includes
preparation and can differ from peaks sampled during active work.
The defer line compares pooled p95s, the other lines medians of
paired changes. Of 96 defers, 26 vs 37 exceeded 10 ms. Of 14,552
vs 14,180 observed wakes, 38 vs 42 exceeded 50 ms, 7 vs 12
exceeded 100 ms and 1 vs 0 exceeded 200 ms. The two maxima were
204.82 and 188.09 ms. The memory reduction is useful evidence.
The two tests together fail to show faster whole saves on large
bodies or a reliable reduction in severe delays. Keep the simpler
text binding and the existing verified block index.

### Start of the transaction through publication

I also measured the normal path without the two private paints.
Each side here is **one** separate long-lived process per fixture.
Use `2305dfb` and the unmodified Vesper control. Alternate the lead
across fixtures. Open every guild connection first, keep the same
clients across hours and do all 59 preceding observations in each
hour before starting the timer on the due one. Match the initial
bodies, each final state witness and request count, the plans and
database settings. Require agreement with both the persisted states
and year tables, then verify every installation after close.

Run the population to hand-off, a single 71,472-node host, the
population through mocked delivery, and the 11,926-node case. Only
the delivery fixture actually drains the queue. It first installs
the public messages and empties the image cache. The long-lived
queue holds a bound method from setup. Bind that same delivery
through the phase observer during each measurement to see all
16 visits including the two skips. The other exercises record
requests on the usual call boundary.

Hours 1, 2, 7 and 12 are plain. Make a separate online backup on
3 and 11. Hold the guild lock before 4 and 10. Reserve SQLite's
writer without writing on 5 and 9. On 6 and 8 pin a read, request
a truncating checkpoint in another thread, release the read and
repeat that checkpoint outside timing. For the delivery case use
six hours, copies on 2 and 5, the other four plain. Extra hooks
mark selected calls before and after the database interface. No
expanded SQL or row values are recorded. These short series locate
work on their own transitions. There are too few independent
repetitions to infer a host-level speed ratio.

The cells are Vesper / Lucent. Use the median of sums within the
four plain hours, except the largest individual wake across the
four. CPU is process time. Transactions run from return of BEGIN
to return of commit. A request to begin can itself wait separately.
Writes are deltas in Linux process `write_bytes` between sampled
boundaries. They cannot establish physical persistence latency.
The combined case can include receipt transactions and overlapping
work. The second table counts the predecessor execute and fetch,
the **union** of structural validation intervals and, separately,
the union of serialisation intervals, the under-lock comparison and
the state upsert. Its final column runs from the end of each
biological commit to the exit of its enclosing store operation,
including handoff and publication. Nested times are not additive.
The third table pairs the two hours of each deliberate perturbation.

| Four hours each, ms | Elapsed | CPU | Transactions | Commit | Writes, MiB | Peak lag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 to request | 603.55 / 403.97 | 549.16 / 397.41 | 131.00 / 117.45 | 80.94 / 67.22 | 5.03 / 5.03 | 113.57 / 33.62 |
| 11,926 | 227.91 / 159.12 | 234.46 / 160.57 | 45.40 / 72.62 | 24.59 / 29.70 | 4.44 / 4.44 | 119.88 / 19.86 |
| 71,472 | 1599.29 / 408.18 | 1763.53 / 410.02 | 474.65 / 106.95 | 99.20 / 39.02 | 29.01 / 29.01 | 656.10 / 93.46 |
| 16 to reply | 8075.64 / 5581.54 | 11020.68 / 7540.85 | 780.41 / 722.55 | 351.58 / 328.99 | 8.62 / 8.62 | 220.54 / 229.59 |

| During the hour, ms | Fetch body | Validate | Serialise | Compare | Upsert | After commit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 to request | 20.35 / 20.69 | 61.82 / 68.07 | 176.12 / 46.82 | 15.01 / 22.80 | 13.99 / 16.16 | 18.40 / 12.84 |
| 11,926 | 4.77 / 6.59 | 27.51 / 48.67 | 119.43 / 17.50 | 4.10 / 6.09 | 4.89 / 26.50 | 3.85 / 0.77 |
| 71,472 | 18.87 / 17.92 | 217.13 / 132.30 | 687.54 / 34.93 | 63.47 / 23.89 | 232.50 / 43.21 | 40.09 / 0.85 |
| 16 to reply | 62.35 / 52.20 | 88.37 / 65.65 | 221.99 / 75.40 | 29.94 / 38.97 | 49.95 / 46.94 | 61.02 / 46.87 |

| Two interventions each, ms | BEGIN | BEGIN CPU | App lock | Checkpoint | Online copy |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 to request | 136.99 / 135.12 | 4.01 / 2.06 | 120.98 / 120.80 | 103.87 / 103.71 | 138.05 / 197.50 |
| 11,926 | 131.65 / 132.57 | 1.01 / 1.15 | 121.05 / 120.96 | 104.28 / 104.96 | 84.91 / 76.69 |
| 71,472 | 130.50 / 130.07 | 1.10 / 0.38 | 120.93 / 120.72 | 103.14 / 103.34 | 261.30 / 271.48 |

Both arms used WAL, 4,096-byte pages, synchronous 2 (FULL),
automatic checkpoint at 1,000 pages and the unchanged 5,000 ms
busy timeout. The synthetic held reader tests used a separate
100 ms connection for the test checkpoint only. The largest
sampled end-of-hour WAL was 15.02 MiB on the large fixture on
each side. A large file is not a count of still-needed frames.
The six deliberate failed truncations per build left a busy
result. All twelve succeeded with zero remaining frames on the
repeat after releasing the reader. Neither changed an hour's
outcome. Holding the SQLite writer for 120.40–123.95 ms put
the delay in BEGIN. Holding a guild lock for 120.26–121.14 ms
put it in the application. Neither needs a longer timeout.

The five inspected plans use a rowid primary-key search for
the predecessor, the conditional comparison and the observation
clock, and the existing indexes for a given year and for the
first witness in a generation. Qualifying by the primary key
still leaves the work of comparing long values. No additional
index or second author is needed.

| Instrumented connection calls, all 42 windows per side | Vesper count | Lucent count | Vesper sum / thread CPU, s | Lucent sum / thread CPU, s |
| --- | ---: | ---: | ---: | ---: |
| Read, including pragmas | 1,268 | 1,284 | 2.956 / 2.368 | 2.502 / 1.785 |
| Write | 1,588 | 1,588 | 3.986 / 2.676 | 3.094 / 1.915 |
| Begin | 480 | 480 | 1.722 / 0.184 | 1.689 / 0.165 |
| Commit | 488 | 488 | 4.059 / 1.541 | 3.914 / 1.574 |

These are [connection methods](../lab/probes.py), counting an
`executemany` as one, with neither row counts nor trigger work
expanded. A cursor can do further work on fetch. Each of the
eight online copies per build includes an extra commit. The
difference of exactly 16 read calls occurs in these windows,
the source and destination page checks. Six rollback calls
per build release the test reservations. There are also six
measured checkpoint calls per build. Both editions can reuse
a previously verified **identical** body with its full text
digest. Neither called `decode_structure` on these hot paths.
The earlier check is inline. Charging its digest as zero in an
isolated comparison against `Record.read` would be wrong.

**An intact live backup can span two biological hours.** All
16 copies passed verification with their matching fixture.
Each overlapped at least one measured transaction. In both
editions all four multi-guild copies contained one clock on
the new hour and 15 on the prior one. All four single-guild
copies per edition were on the earlier hour. The unit of
commit is a guild. Do not equate SQLite consistency to a
simultaneous biological boundary. Use the stopped original
for the cumulative migration.

### Separating commits from the return to the loop

All 624 biological saves had their own commit exit on the
corresponding worker, a subsequent annual fold on the loop
and release in that order. From commit end through release,
23 of 312 vs 7 of 312 took more than 10 ms. With concurrent
delivery, maxima were 44.58 vs 28.73 ms. In that case the
handoff on Lucent took up to 28.54 ms, the fold itself at most
1.65 ms. The high of 97.05 ms in Vesper was in the large
single writer, whose Lucent maximum was 1.92 ms. Time spent
leaving the synchronous save, including releasing local
references, still belongs inside the measurement.

The combined arm tracked 96 visits per side, 84 edits and
12 skips. The four plain hours gave median **sums** per hour
of 22.24 vs 15.00 seconds inside the visits, of which media
waiting or execution covered 20.93 vs 14.01. The median sum
of actual render intervals was 15.44 vs 10.57 s. Concurrent
intervals count more than once here. Snapshot work totalled
2.23 vs 2.21 ms, key work 205.16 vs 121.57 ms. The median
sum outside the union of media, other worker, submission wait,
guild lock, snapshot and local reply was 236.77 vs 200.87 ms.
It still includes dispatch, reconciliation, interruptions and
unmarked operations. This is a more heavily observed fixture
than the normal three-hour service benchmark.

Across the 42 windows some transaction phases cost more in the
candidate. The 11,926-node transaction median rose 45.40 to
72.62 ms. A smaller validation or data preparation cost elsewhere
does not explain away this increase. The four unperturbed mixed
hours spent 51–162 vs 50–122 ms on their 16 commits combined.
Even the largest recorded **sum** including all the other
interventions was 383.46 vs 377.67 ms, in a different case with
44 or 45 commits. I did not reproduce the historical 2.49 s spent
inside 16 commits. Linux sample differences showed no new group
throttling time here. The difference between elapsed and thread CPU
can include blocked I/O, run-queue delay and interpreter contention.
Even a measured file write does not distinguish these durations.

| All hours, including deliberate waits | Wakes | >15 ms | >30 | >50 | >100 | >200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper | 17,247 | 415 | 140 | 76 | 33 | 14 |
| Lucent | 15,198 | 224 | 39 | 20 | 6 | 1 |

Three traces are especially useful for diagnosis.

* On the largest single host, Vesper's 656.10 ms first-hour
  delay overlapped 646.28 ms of serialisation and no commit.
  Encoding covered at least half the lateness in 15 of its
  18 wakes above 100 ms. Lucent had just one wake above 100 ms
  there. The first encoding after loading can still be expensive.
* That Lucent delay, 124.00 ms in hour four, came **after** the
  intentional application lock wait. The full overdue interval
  lay inside a 238.50 ms SQLite commit with 203.70 ms of thread
  CPU. The surrounding process samples advanced by 9,039,872
  written bytes, with 22.32 ms of runnable wait on the main
  thread and no group throttling. Its 238.66 ms outer database
  exit had no new major or minor faults. A commit can accompany
  a late wake without proving 124 ms of device latency.
* The other five Lucent delays above 100 ms were in the delivery
  case. Each overlapped a render for at least half the interval,
  none overlapped commit, collection or serialisation. The
  229.59 ms peak in hour one fell entirely inside **two** raster
  passes. The local attachment check and mock confirmation also
  occupied 86.60 ms elapsed and 30.37 ms of main-thread CPU.
  That adapter reads and hashes the local bytes. It is not
  present on the real transport. The loop CPU bracket covers
  97.47 ms and starts 1.01 ms before the missed wake. It cannot
  account for all the delay. The remaining split between
  interpreter waits and system scheduling is unresolved.

## Memory over many owners

### Who still owns a body

An initial 48-block exposure showed a rising process footprint.
A short apparent plateau is weak evidence either way. Follow the
same real ownership path from `lab.endurance.painters` for longer.
Reconstruct and validate a fresh organism each time. Alternate
71,472 + 8,260 with 218. Vary water by exactly 1/1,024 per block,
make two different PNGs, abandon the owner *during* a running job,
join that same job and answer eight readers with checked content.
Deliberately keep one byte cache across all blocks. The actual
organisms made for the next trial are independent even when equal.

Count references after joins, an event-loop drain and the last
cross-thread weakref notifications. Job completion can still precede
deletion of the callable and arguments by the worker. Record the
state on both sides, time out at five seconds if needed. No forced
collection, heap walk in the painter, thread sleeps or runtime
allocator settings. A type census between blocks can perturb both
the allocator and natural collections. Test actual ledger sizes,
tasks, permits and ownership. On Vesper check only the real
antecedent contracts. The Lucent observer has an empty fact table
there, no private split between the reading budgets and no access
to a Lucent submission registry. Check body, water and node
sequences across editions and PNG digests within each edition.

An extra diagnostic on `e5268f2` samples Linux `smaps_rollup`,
process high water, Pillow block counters and glibc `mallinfo2`.
Use fresh interpreters. Only after all work ends, clients and
prototypes have been dropped and executor threads have joined,
try cyclic collection and then `malloc_trim(0)` in that disposable
process. Neither operation runs in the service. Heap figures have
allocator-specific coverage and include free space. A fall after
trim shows that pages *can* return to the OS without any new
object being freed by the application. It cannot say which caller
originally touched each page.

### Extending the observation

Over 256 alternating blocks the initial 70.42 MiB rose to 104.71
after one, 197.14 at the first-quarter median and 217.48 at the
last-quarter median. Highest boundary 249.09, lifetime high 275.35.
Median of all slopes between pairs of blocks was +0.089 MiB per
block. Omit the first 48 and it was +0.015. Within the final
128 it was −0.059, with first and last 32 medians of 217.25 and
211.09. These are descriptive, highly dependent points in one
process. Extrapolating the first or the last slope is unsafe.

The final 216.39 MiB included 205.89 MiB anonymous PSS. The
allocator reported 100.19 MiB free, 23.76 in use and 0.93 in
separate mappings. After teardown 163.38 MiB remained, also 163.38
after collection. Trimming alone brought it to 102.26, including
91.74 anonymous. The in-use figure before and after that final
step stayed at 14.15 MiB. The import baseline was 50.44. The
remaining gap is **not** all attributed. Logs of allocations by
Python alone could not quantify page reuse by native routines.

Every watched copy released. That covers 256 hosts, 128 guests,
512 plates and each of their two observed images, 3,328 submitted
futures and 3,328 callable witnesses. Watch counts are observations
and need not be distinct object identities. The largest byte cache
had 8,388,285 bytes and the largest entry count was 30, each at
its own peak. Every boundary had zero geometries, plates, layers,
sections, marks and live snapshot owners. No extra nodes above
the prototypes in this run. There was one live task, six file
descriptors and at most eight active Python threads. One join
needed the final handoff check. Expired work did not accumulate
in the queue.

### Counting the observer

There were also 136,951 → 139,938 tracked objects. In the last
128 blocks alone the pairwise median grew by 11 per block.
The observer itself keeps nested results. Change one thing in
a separate 128 + 128 run on `2305dfb`. Write each result to a
disposable file in both, but in the second process clear the
dictionary after writing. Keep the empty shells. Cross-check
all 256 PNGs in each arm against the first 128 blocks above.
These secondary object observations overlapped other memory
work at low priority. No duration claims depend on them.

| Boundary measure | Keep | Clear |
| --- | ---: | ---: |
| Result graph bytes, counted once by identity | 809,929 | 9,272 |
| Of its objects, tracked by GC | 1,158 | 3 |
| Tracked heap, block 1 → 128 | 136,921 → 138,198 | 136,748 → 137,054 |
| Tracked objects per block, last 64 | +9.00 | 0.00 |
| Python allocated blocks per block, last 64 | +102.82 | +3.86 |
| RSS MiB first / last / max boundary | 95.25 / 224.67 / 267.81 | 94.10 / 188.11 / 197.81 |
| Lifetime high at final block MiB | 274.71 | 231.09 |

Count only simple data recursively in the result itself, before
loading the file again. This leaner diagnostic omits several fields
of the allocator study. The extra observation rows explain much of
the **count** trend. Less than a MiB of direct data cannot account
for the whole RSS difference. Thread placement, allocator history
and outliers differ, and both trails still rise locally.

Every boundary had three prototype bodies. The expected 79,950
nodes were exceeded by exactly 218 on block 94 with retention and
68 and 98 without. Each time the next boundary was back at 79,950.
There was no additional structure or retained witness. Probe node
ownership separately over 192 alternating and 192 small-only blocks.
Neither extra run reproduced an excess, so attribution is open.
These brief observations provide no evidence of an increasing
inventory of historical bodies.

The harness retains a client on import and creates the client under
test. Image count and net Pillow block count each stayed at 13.
Apart from the first streamed block there were eight snapshot
views and nine plain futures at every boundary, including objects
in cycles. In the 256-block trial eight views and eight plain
futures survived executor teardown, zero after terminal collection.
Neither count should be conflated
with executor jobs. A local response capture also omits a real
client's live view registry and its timers.

### Placement in the same thread budget

Repeat on both editions with one common pool and then study
counterfactuals on Lucent. At the CPython 3.11 default ceiling
here, five visible CPUs plus four gives nine workers. Route only
the two still jobs per block to a pool of two and leave seven
for everything else. At four total compare four shared with
two and two. No changes to the admission or reading budgets.
The last column reports measured active Python threads **including
the main thread**. Workers are assigned lazily. Entries are MiB.

| Work and process | Initial | Max boundary | Final block | High water | After joins | After GC | After trim | Max threads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper 128 | 72.20 | 242.94 | 242.03 | 278.85 | 168.41 | 167.97 | 102.44 | 10 |
| Lucent 128 | 70.42 | 296.80 | 260.67 | 316.48 | 122.66 | 122.01 | 97.44 | 10 |
| Lucent 128, 2 + 7 | 70.42 | 157.57 | 148.08 | 176.87 | 116.75 | 116.75 | 105.84 | 7 |
| Lucent 128, four | 69.84 | 195.51 | 164.21 | 211.74 | 125.05 | 124.84 | 101.32 | 5 |
| Lucent 128, 2 + 2 | 70.39 | 152.44 | 151.95 | 171.46 | 103.79 | 103.79 | 92.92 | 5 |
| Vesper two larger hosts, 16 | 95.77 | 307.53 | 307.53 | 338.44 | 184.84 | 182.32 | 121.72 | 10 |
| Lucent two larger hosts, 32 | 89.81 | 214.32 | 212.92 | 253.38 | 130.54 | 128.55 | 108.77 | 5 |

The larger alternation uses 105,176 and 138,751 nodes, with a
passenger in both. Different lengths measure exposure. Compare
only the common prefix if comparing performance. Keeping both
prototype clocks alive also shares unchanged node objects. The
fresh bodies, by contrast, must come from round trips through the
complete representation. Across all eight processes including
the earlier 256, 944 blocks delivered 7,552 answers and 1,888
images. Each abandoned one reader. In nine blocks at least one
watched reference still existed at the first check. None survived
the notification deadline. Counts of bodies and nodes at the
post-handoff census matched the initial fixtures throughout.
Net Pillow blocks stayed at 14 for Vesper and 13 for Lucent.

In the fresh 128-block process the final 64 still rose by a median
0.986 MiB per block with ordinary placement, versus 0.046 with
two dedicated painters. At the last boundary the free allocator
space was 146.82 vs 34.41 MiB and space in use 23.96 vs 22.53.
At four total workers these pairs were 50.23 vs 38.28 and
22.84 vs 22.54. The latter comparison keeps the observed thread
count the same. A thread ceiling alone cannot say how many
different workers ever touch a large image. These single starts
suggest a reason to test the distribution of work directly.

### How many threads actually paint

In eight new pairs with the final words, each process ran 32
alternating blocks as above. I reversed the run order every pair.
A wrapper around the painter counted distinct workers in each
process. Ended threads are not replaced in this pool. I exported
counts only. These are simultaneous **ceilings**, two painters
in either case, with nine total workers allowed. One arm lets
any thread take a still job. The second routes the same admission
to two reserved threads with seven remaining. Each arm produced
512 images, 256 abandoned calls, 2,048 completed private reads
and the same occupancy, images and body keys as the long experiment.

| Per process, medians | Shared | 2 + 7 | Paired Δ [95%] |
| --- | ---: | ---: | ---: |
| Threads that drew at least once | 5.5 | 2 | −3.5 [−5, −2] |
| Threads alive at the last census, including main | 6.5 | 6 | −0.5 [−3, 1] |
| RSS before first block, MiB | 70.35 | 70.36 | +0.01 [−0.08, 0.04] |
| RSS after first block | 102.27 | 103.24 | +2.36 [−1.05, 3.19] |
| Highest RSS at a boundary | 194.84 | 142.23 | −48.53 [−84.97, −29.36] |
| Process high water at last boundary | 212.88 | 164.66 | −48.69 [−72.70, −38.32] |
| RSS at last boundary | 184.42 | 136.99 | −39.60 [−82.76, −23.07] |
| Free heap at last boundary | 76.05 | 30.92 | −38.67 [−80.42, −22.15] |
| Occupied heap at last boundary | 22.38 | 21.67 | −0.72 [−1.03, −0.38] |
| RSS after executor joins | 138.47 | 102.17 | −35.33 [−44.18, −16.95] |
| RSS after subsequent full collection | 136.42 | 99.94 | −35.96 [−44.66, −16.99] |
| RSS after subsequent trim | 104.90 | 91.36 | −11.74 [−14.35, −1.86] |
| First through last block, s | 48.59 | 47.71 | −0.72 [−3.96, 2.25] |

The high water fell in all eight pairs. Four through eight workers
saw a paint in the usual pool. The difference in unused space
and the response to releasing it both support allocator retention.
Neither demonstrates which allocator owns every page.

| Private answers, 1,024 per cell | Shared p95 / max ms | 2 + 7 p95 / max ms | Interval on p95 change |
| --- | ---: | ---: | ---: |
| Dense, defer | 12.73 / 168.29 | 9.31 / 53.09 | [−20.43, 2.31] |
| Large, defer | 9.99 / 103.48 | 8.53 / 205.44 | [−5.91, 2.09] |
| Dense, complete | 771.24 / 1,610.30 | 681.22 / 1,266.61 | [−431.07, 111.00] |
| Large, complete | 2,050.48 / 3,747.66 | 1,795.67 / 2,097.02 | [−1,061.05, 159.91] |

Six of the seven large defers above 100 ms in the reserved arm
fell in its first block in pair three. The first-block census
includes setup and the collection counter already reached 344 ms
for generation 2. These counters do not locate the pauses within
the block. In four shared dense blocks containing defers above
100 ms the generation-2 totals did not advance at all. The
distributions still allow appreciable latency regression.
This series has a cancelled owner and prepared fingerprints.
Do not use it to settle the ordinary burst budget.

### Keeping two threads exclusively for images

I revisited that result in the presence of the real first read,
the optional encoder, a due hour and the historical population.
Both configurations on `325c67e` put the same short observer in
front of `run_in_executor`. Only the two callbacks that actually
paint a still or run the encoder may enter the reserved pair.
Static and moving images **share** these two places. All other
submissions, including preparing requests, using SQLite and reading
private snapshots, use the other seven places. The control has all
nine in one pool. I also compared five in one pool against two plus
three. Five is the CPython 3.11 default count with one visible
CPU. The actual CPU quota did not change. There was no pre-warm.

A separate functional trial occupied both physical slots with
two blocking test calls, cancelled the owner of the still, then
withdrew the pending motion. A barrier across three or seven
other threads completed with neither worker released. Cache
shutdown still found both slots occupied. After the test allowed
both workers to return it took back both render slots and all
eight admission permits. It found no image, pending entry or
running animation. All four combinations returned to just the
main Python thread. A successful answer to a waiting task alone
would have been insufficient evidence.

In a separate timing pilot each option completed each case once.
For the main comparison I rotated case order across eight pairs
per cell, four starts in each order. Each process runs one
treatment. Use four fresh loops per process for two large images
and for the late opening with a large still, two for the hour
transition with public renewal and two large images, and one for
the three due hours in the 16-guild exercise. A new default pool
and, where applicable, a second pool belong to each loop. Input
generation, startup and all rounds contribute to a process high
water. These are whole-process peaks, **not** the incremental
picture budgets. The dedicated allocation is an experiment on
the existing callbacks. It carries no assertion about shutting
down a hypothetical two-pool daemon on the real host.

In each pair of numbers the ordinary executor comes first. The
first table gives the median of eight peaks, then medians of
within-pair changes with their 95% block intervals. CPU covers
the child from before application imports, elapsed time wraps
the whole process and private directory. The second table gives
median times per due hour and the count at or beyond 2.40 s.
The last table counts individual readers, eight per group. Its
intervals are on the difference of the two scheduled-to-defer p95s.

| Case and slots | Peak RSS, MiB | Paired MiB | Paired CPU, s | Paired process, s |
| --- | ---: | ---: | ---: | ---: |
| 16 guilds · 9 | 174.33 / 183.42 | +7.41 [−0.50, +16.25] | +3.31 [−2.07, +9.04] | +3.04 [−1.49, +8.00] |
| 16 guilds · 5 | 186.80 / 183.71 | −6.40 [−18.86, +13.13] | −0.17 [−8.52, +1.69] | −0.21 [−7.12, +1.66] |
| Two stills · 9 | 137.31 / 145.70 | +8.49 [+6.40, +15.79] | +0.98 [−1.12, +2.59] | +1.44 [−1.11, +2.78] |
| Two stills · 5 | 137.73 / 146.54 | +8.84 [+7.09, +12.27] | +1.63 [−3.46, +5.34] | +1.44 [−3.57, +5.79] |
| Hour · 9 | 555.18 / 525.02 | −24.85 [−55.07, −7.02] | −4.60 [−25.69, +12.94] | −4.75 [−25.61, +13.51] |
| Hour · 5 | 544.02 / 506.95 | −43.38 [−47.89, −31.54] | −6.43 [−9.92, −1.56] | −5.91 [−9.32, −0.99] |
| Opening · 9 | 142.39 / 170.51 | +29.11 [+6.92, +29.73] | +1.43 [−1.76, +5.75] | +1.29 [−1.86, +5.28] |

| 24 hours each, ms | Biology | To last reply | Paired to end | At least 2.40 s |
| --- | ---: | ---: | ---: | ---: |
| 16 guilds · 9 | 277.84 / 343.16 | 4604.49 / 4482.31 | +139.05 [−1002.10, +1558.81] | 23 / 24 |
| 16 guilds · 5 | 247.72 / 206.94 | 3270.20 / 2782.67 | −459.01 [−978.88, −333.33] | 23 / 20 |

| Readers, ms | n | Defer p95 | > 10 | > 100 | Max | Complete p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two stills · 9 | 256 | 9.84 / 11.06 [−3.57, +7.84] | 12 / 15 | 3 / 0 | 230.80 / 48.01 | 3882.08 / 4314.65 |
| Two stills · 5 | 256 | 10.58 / 12.13 [−10.97, +7.43] | 13 / 15 | 0 / 0 | 65.02 / 52.34 | 3077.61 / 3550.66 |
| Hour · 9 | 128 | 29.88 / 30.95 [−18.68, +10.84] | 49 / 48 | 0 / 0 | 51.23 / 49.48 | 5944.07 / 5153.56 |
| Hour · 5 | 128 | 65.56 / 33.57 [−103.88, +7.30] | 62 / 38 | 3 / 0 | 151.20 / 49.94 | 5901.22 / 6129.52 |
| Opening · 9 | 256 | 17.82 / 23.64 [−8.35, +28.41] | 34 / 37 | 1 / 0 | 107.55 / 88.86 | 2592.39 / 3290.56 |

Splitting the smaller pool reduced the median paired delivery
time by 459 ms, though even then **20 of 24** missed 2.40 s.
The corresponding five-thread hour completed private replies
860 ms sooner by paired median [539, 1,091]. At nine the median
of paired mixed changes and the change of mixed medians differ
even in sign. Each trial still did 58 paints, including 16 at
startup, and avoided 48 more and their uploads. Across both
editions of the pool there were 4 quota throttles, all in the
five-thread hour, three shared and one split.

The split saved memory during a due hour and reduced extreme
wakes. At nine threads, the 20 of 19,589 wakes above 100 ms
in that case became 6 of 16,907. The maximum went from 436.92
to 160.48 ms. At five it was 24 of 20,163 vs 8 of 17,543,
232.22 vs 167.08 ms. There were seven defers above 100 ms in
1,024 shared readings across all five groups and none of the
1,024 with a reserved pair. Yet with two large images, **first**
bursts at nine also moved from 6.90 to 10.07 ms at p95
[+1.28, +8.28] on the difference. Their 64 defers come from
only eight independent starts. Large stills on the same nine
also saw a wake above 290 ms in **both** configurations.

With the late opening, 30 of 32 vs 24 of 32 returned media
to the waiting task. The others withdrew. Maximum actual finish
was 3,003.18 vs 3,125.91 ms from submission. Work after the
waiter lasted up to 2.56 vs 124.55 ms. Neither a return to the
experiment nor an eventual thread finish confers publishing rights.
The longest executor joins were 14.51 vs 38.11 ms across
all these short-lived pools. All registered futures finished
and the Python thread counts at both process boundaries were
one. No residual media jobs were credited as savings.

**Keep the shared pool.** The short heavy-hour results and the
long placement trial establish a possible benefit. The two
ordinary stills, opening, first defer and actual mixed work at the
host's default concurrency fail the joint test. In particular,
the savings in one kind of hour do not buy a smaller peak during
an isolated opening. The second pool would require its own daemon
startup, failure and stop ownership. Revisit placement if the real
host shows sustained allocator growth or frequently simultaneous
heavy transitions. Do not select the favourable five-thread row
as the nine-thread baseline.

### Two or four allowed CPUs

A host can list more processors than its quota permits. Would
a wider choice alone make the hour or acknowledgement meet its
budget? In a supplementary comparison at `3e94cbd` and the
Vesper merge, grant each new Linux child two or four of the five
logical processors **before import**, with the common quota still
four. Keep each pair inside its corresponding four, vary the
omitted processor and cover each pair four times. No reservation.
No change to the service, thread counts or host. The extra pilot
under concurrent work is separate.

Each of 40 blocks starts a fresh process for every cell below
for the [three due hours](#sixteen-guilds) and another set of
four for the [eight readers](#acknowledgement-under-peak-load).
Each task goes first in 20 blocks. For each
CPU pair use each of ABDC, BCAD, CDBA and DACB once. In total
320 processes, 120 advances and 320 defers per row. Every service
trial saved 48 paints and uploads, then drew and delivered 42.
Every burst shared two actual misses across eight readers. No hits.
Times in ms. The two counts after the defer quantiles are late
responses and distinct affected bursts, respectively.

| Revision and allowed CPUs | Hour median / p95 | ≥ 2,400 | Defer p50 / p95 / p99 / max | ≥ 10 · bursts | Entry p95 | Reply p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Vesper 2 | 3,412.82 / 6,269.54 | 119 | 2.308 / 22.644 / 86.646 / 111.343 | 62 · 28 | 22.631 | 4,805 |
| B · Vesper 4 | 3,272.64 / 4,919.96 | 118 | 4.032 / 29.340 / 42.697 / 46.617 | 74 · 29 | 29.326 | 5,777 |
| C · Lucent 2 | 2,695.62 / 5,096.78 | 91 | 1.081 / 8.801 / 88.988 / 168.330 | 15 · 6 | 8.783 | 3,147 |
| D · Lucent 4 | 2,692.01 / 4,229.68 | 90 | 1.499 / 67.191 / 151.559 / 170.609 | 53 · 12 | 66.529 | 3,305 |

Changes of the two marginal statistics, 95% intervals from
4,096 draws of 40 whole blocks. Adjacent columns give the median
of paired differences. Negative values are earlier.

| Change | Hour median | Paired | Defer p95 | Paired |
| --- | ---: | ---: | ---: | ---: |
| B − A | −140.18 [−287.70, +72.33] | −84.65 | +6.70 [−51.80, +15.84] | +.551 |
| D − C | −3.61 [−177.25, +175.66] | −37.05 | +58.39 [+7.91, +131.79] | +.316 |
| C − A | −717.20 [−844.84, −534.07] | −644.79 | −13.84 [−69.59, −2.62] | −.916 |
| D − B | −580.63 [−790.14, −407.85] | −571.67 | +37.85 [−12.60, +110.30] | −1.552 |

More allowed CPUs did little for the observed service median.
C and D were faster than the corresponding Vesper hour 100 and
96 times out of 120. Both medians remain roughly 12% over target.
Over the entire worker including preparation, median CPU/wall
ratios for C and D were 1.21 and 1.24 for service, 1.02 and
1.02 for readers. They do not measure utilisation during a
particular delay.

* In C and D **all** late defers were late upon entry, subtracting
  two readings at the same defer point. Only one in each case
  also took 10 ms after entry. The 19 D responses over 50 ms
  came from just four blocks (16, 17, 20, 38 from zero).
  No D burst coincided with increased group throttle counts.
  The only C burst with such an increase had zero late defers.
  The unmarked data leave the actual scheduling cause open.
* Pooled wake p95s in C and D were 7.25 and 8.01 ms on 21,022
  and 21,390 samples, maxima 214.93 and 266.63. A low pooled
  wake p95 misses the concentration near the first responses.
  Defer p95s in the two halves were 15.01 and 3.81 ms for C,
  45.07 and 69.37 for D. Omitting each block once gives D − C
  in [+31.42, +63.07]. The absolute interval for C alone is
  [3.83, 17.57]. Do not make a 10 ms promise on two CPUs.
* A separate standard-library calculation reproduces the primary
  intervals on integer units. Keeping four consecutive blocks
  together gives [+6.12, +126.58] for D − C. Holding the sample
  count fixed within CPU pairs gives [+8.92, +131.79]. These
  are checks after seeing the results. For the difference in
  responses to CPU width, (D − C) − (B − A), the original
  interval [+0.68, +131.93] becomes [−0.92, +124.74] under
  four-block grouping. A version-specific effect is uncertain.

Keep the ordinary scheduler. Test the actual processor allocation
with concurrent work on the target. Neither run emulates a two-CPU
quota, guarantees dedicated cores or replaces the primary comparison.

## Painting in a second interpreter

The warm anatomy and projection controls leave little doubt that
two large Python walks share one interpreter. The native resizes
behave quite differently. I therefore tested local separation for
**static painting** in a private harness against `624f995`. The question
is whether reclaiming time during the walks also pays for startup,
materialising another copy of each body and keeping it warm.
No process transport is part of the bot.

### Boundary of the experiment

* Zero helpers leaves both render slots in the normal interpreter.
  One uses a persistent helper if idle and otherwise paints locally.
  Two uses one helper for each simultaneous painting. The ordinary
  cache, reader schedule and two render permits remain in the
  parent. A request occupies its slot through return of the PNG.
* Each helper is a separate `python -I -B` on the same host. Its
  work directory is empty. The environment supplies only the paths
  for the disposable home and temporary files, program search path,
  locale and time zone. Unrelated descriptors are closed. The helper
  checks that the bot, Discord client, identity, persistence and
  SQLite modules are absent, including after painting. The helpers
  have no role in sampling, growth, storage or delivery.
* The input is the complete frozen synthetic **grown** subject.
  A typed header contains the statistics, tips, seat, display drivers
  and fingerprint. The node records occupy 50 bytes each. A bit
  mask preserves integer vs binary64 fields. The control explicitly
  refuses an integer that cannot round-trip. This bounded experiment
  admits at most 131,072 nodes across host and guest, and no annual
  recipe. The helper rebuilds and validates the graph and checks
  the key before painting. The parent checks PNG type and byte
  limit. The comparison requires the **same multiset of PNG hashes
  in every round**.
* Failure at the explicit error boundary and termination of the
  helper during a held job produced no cache hit. The unrelated
  helper could still paint. Cancelling only the reader left the
  actual job and its capacity occupied. With a live cache its
  successful completion populated that key. Shutdown withheld the
  result. After each controlled case all eight admissions and
  both slots were recovered and no pending job survived. These tests
  exercised the channel and cache directly. They do not establish a
  respawn policy or portability of the Linux resource monitor.

### Counting the cost of the boundary

Twelve fresh triplets per workload, all six orders twice. The
ordinary workloads use four successive cold cache bursts per
process, reusing the interpreter and any helpers. The first is a
cold start for the renderer after process launch. Each mixed test
has 16 initial renders and 42 later renders across three ordinary
hours, with the original 48 saves. Equality also covers the
application's own checks on returned readings, receipts and
biological state.

* Elapsed time in the mixed comparison uses the interval through
  the last delivery for each hour. The outer wake trace in that
  experiment **includes synchronous setup and inspection**. It
  cannot establish an internal service pause. Use the separate
  in-service trace for the mixed comparison.
* Total process CPU runs from just before router construction to
  the end of shutdown and adds the reaped children. Child decode,
  paint, release and the parent's packet construction have separate
  clocks. Residual time after the last write can be negative, since
  the reader can already be working when the sender returns.
  Transport here includes the whole outbound send plus that signed
  residual, and so includes return, copying and waits for scheduling.
* A separate observer reads resident pages from the parent and its
  helpers approximately every 25 ms. Each sample sums simultaneous
  readings. This double counts shared pages and can miss brief peaks.
  The extra value subtracts the ready parent before router launch.
  In the mixed case that parent has yet to construct its fixtures.
  Summing individual sampled peaks sets an upper bound on the same
  samples with all helpers present. Separately, `rough_high` adds
  the parent's high-water mark to the helper count times the largest
  high-water reading **reported by a helper at a return boundary**.
  It cannot account for new allocations after that last report.
  There is no subtraction for the observer's influence on scheduling.

### Where separation helped

All 2,808 requests for distinct paintings returned the expected
images. Of those, 1,458 crossed the process boundary. There were
56 negative signed residuals. The table shows medians in ms for
the first burst and all subsequent bursts pooled. The next two
columns use all 48. Each burst has eight readers, 384 per cell.
The single and double cases have the same 71,472 + 8,260 node
body. Dense uses both winds. Δ is the median paired difference in
wall time with a 95% resampling interval over the twelve starts.
A cold burst here has its own cache and event loop. There is
**no change to the single cold 218 test** in this experiment.

| Load | Helpers | First | Later | All p50 | All p95 | Paired Δ | Defer p95 | Answer p95 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Dense | 0 | 759.53 | 674.34 | 704.53 | 1,137.28 | — | 20.11 | 1,070.95 |
| Dense | 1 | 571.91 | 423.34 | 444.95 | 1,073.28 | −207.33 [−359.38, −135.36] | 20.68 | 1,034.25 |
| Dense | 2 | 532.99 | 358.04 | 430.86 | 685.05 | −302.04 [−391.31, −201.17] | 9.30 | 607.49 |
| Single | 0 | 998.01 | 907.44 | 918.93 | 1,241.03 | — | 7.68 | 1,200.06 |
| Single | 1 | 1,674.80 | 1,374.27 | 1,448.86 | 2,364.18 | +538.76 [408.66, 685.14] | 25.66 | 2,314.28 |
| Single | 2 | 1,702.09 | 1,399.41 | 1,424.59 | 2,073.66 | +503.69 [382.75, 690.55] | 30.75 | 2,010.21 |
| Double | 0 | 1,925.49 | 1,740.01 | 1,815.84 | 2,637.92 | — | 9.91 | 2,584.13 |
| Double | 1 | 1,868.63 | 1,554.36 | 1,588.57 | 2,212.30 | −183.20 [−383.72, −33.23] | 47.15 | 1,548.35 |
| Double | 2 | 2,208.68 | 1,606.38 | 1,715.70 | 2,645.00 | −43.36 [−190.92, 183.80] | 96.78 | 2,566.85 |

Each row had 384 joins or hits, including three already available
hits for Dense with one helper. In all other rows all 384 joined
active work. There were 48 distinct jobs in each Single row and
96 per Double or Dense row. The barrier opens at work entry.
Packing a large graph competes during the very interval in which
the eight readers wake. In Double the count over 10 ms went from
18 to 152 and 252. The p95 defer differences were +37.24 ms
[21.49, 46.59] and +86.87 [56.98, 100.15]. For Dense with two
helpers the observed improvement of 10.81 ms has an interval
[−70.74, +6.57] on the signed change. The three modes are
contemporaneous with each other only.

| Load | Helpers | Wakes | p95 / max ms | >50 | >100 | >200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dense | 0 | 14,126 | 5.30 / 255.68 | 17 | 4 | 1 |
| Dense | 1 | 10,452 | 4.82 / 308.93 | 14 | 4 | 2 |
| Dense | 2 | 12,033 | 2.99 / 94.79 | 13 | 0 | 0 |
| Single | 0 | 18,018 | 5.37 / 146.24 | 11 | 1 | 0 |
| Single | 1 | 50,652 | 1.26 / 498.76 | 14 | 3 | 2 |
| Single | 2 | 48,603 | 1.24 / 151.71 | 11 | 2 | 0 |
| Double | 0 | 25,336 | 7.87 / 299.18 | 34 | 5 | 2 |
| Double | 1 | 38,118 | 3.97 / 144.25 | 21 | 1 | 0 |
| Double | 2 | 49,279 | 2.16 / 220.69 | 63 | 11 | 1 |

A longer wait while a child paints permits many more short wakes in
the parent. The wake p95 by itself would miss the interaction
regression. A faster final answer also need not mean a faster
acknowledgement. In Double with one helper the last answer had
median 1,104.03 ms vs 1,794.93 locally, while the paired median
time to completion of *all* work fell by only 183.20 ms. The two
winds can finish in a different order.

| Three-hour service, 36 readings | Helpers | Delivery p50 / p95 / max ms | Paired Δ | First / last hour medians | Jobs sent / total |
| --- | ---: | ---: | --- | ---: | ---: |
| Local | 0 | 3,621.30 / 4,576.30 / 5,636.77 | — | 4,138.14 / 3,443.63 | 0 / 696 |
| Shared | 1 | 2,477.78 / 3,127.44 / 3,210.47 | −1,198.89 [−1,472.25, −679.53] | 2,531.78 / 2,322.60 | 378 / 696 |
| Separate | 2 | 2,195.32 / 3,874.22 / 3,959.57 | −1,337.11 [−1,574.36, −895.86] | 2,482.74 / 2,094.79 | 696 / 696 |

This is a substantial parallelism benefit on a relatively light
packet load. The median body has 247 nodes and the largest has
12,211, including passengers. Each mode completed 576 saves
across the twelve starts. With two helpers each start carried
4,385.40 KiB of node records and received 14,366.32 KiB of PNGs.
Medians with one helper were 2,302.56 and 7,815.04 KiB. Header
traffic is additional. The two-helper **experiment** reached the
mixed time target in this series. It cannot replace the measurements
of the proposed release on the original schedule.

### CPU and simultaneous residency

Medians per start, twelve starts in each row. Begin immediately
before constructing the router. Include the launch, fixture use,
all four reader bursts or the complete mixed test, verification,
and closing the channels in the wall and CPU columns. In reader
tests the specimen already exists at the initial RSS reading.
Durations are in ms. Memory is the sampled simultaneous peak and
its increase over the parent, in MiB, each as median / maximum.

| Load | Helpers | Launch | Close | Whole wall | CPU | Total peak | Increase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dense | 0 | 0.26 | 0.01 | 3,098.74 | 4,185.96 | 106.36 / 106.75 | 52.76 / 53.16 |
| Dense | 1 | 271.51 | 68.45 | 2,567.77 | 4,531.08 | 135.15 / 135.55 | 81.56 / 81.96 |
| Dense | 2 | 559.80 | 206.07 | 2,537.41 | 4,458.07 | 153.64 / 154.37 | 100.04 / 100.52 |
| Single | 0 | 0.34 | 0.01 | 4,987.53 | 4,703.92 | 119.67 / 120.33 | 46.48 / 47.16 |
| Single | 1 | 257.60 | 92.97 | 7,682.14 | 7,786.33 | 170.14 / 170.39 | 96.74 / 97.21 |
| Single | 2 | 587.27 | 236.95 | 8,034.29 | 8,233.69 | 195.21 / 195.88 | 122.03 / 122.70 |
| Double | 0 | 0.55 | 0.01 | 8,184.56 | 8,992.65 | 152.55 / 156.47 | 79.38 / 83.29 |
| Double | 1 | 327.10 | 116.67 | 7,991.32 | 11,146.31 | 215.47 / 219.68 | 142.29 / 146.50 |
| Double | 2 | 605.42 | 161.04 | 8,979.10 | 14,814.27 | 258.04 / 258.95 | 184.76 / 185.42 |
| Mixed | 0 | 0.24 | 0.00 | 20,319.12 | 25,494.88 | 183.00 / 195.34 | 129.44 / 141.04 |
| Mixed | 1 | 255.01 | 92.12 | 16,628.48 | 24,891.80 | 216.10 / 227.45 | 162.54 / 173.90 |
| Mixed | 2 | 519.47 | 207.64 | 15,849.59 | 24,045.49 | 248.63 / 257.14 | 195.07 / 203.59 |

The two-helper Single row keeps an idle second interpreter. Even
the *one*-helper row exceeds the 64 MiB one-job aim by 32.74 MiB
at the median. Double with two exceeds the 160 MiB aim by
24.76 MiB. Double with one reached 146.50 MiB. Median residency
at successive completed Double bursts was 114.46, 114.99, 116.86,
113.61 MiB locally and 148.36, 161.04, 169.43, 172.74 MiB with
two helpers. Four points cannot distinguish bounded allocator
retention from a leak.

For Double with two helpers each job sends 3,986,600 bytes of
coordinates. The median wall costs by component are 168.94 ms
to prepare, 35.48 ms in transport, 674.11 ms rebuilding and
checking, 700.04 ms painting and 10.94 ms releasing. The median
of the whole is 1,638.89 ms. With Dense the analogous packet is
10,900 bytes. Preparation, transfer, decode, paint and release
are 0.43, 4.91, 1.39, 397.10 and 0.03 ms. In Mixed with two
helpers the medians are 0.57, 4.23, 1.84, 225.62, 0.06 ms.
Components do not add at the median.

On the entire four-burst Double process the paired CPU increase
is 2,516 ms [1,797, 3,351] for one helper and 5,767
[5,194, 7,836] for two. The paired wall changes through release
are +61 [−484, 338] and +689 [133, 1,813]. The extra RSS changes
are +64.23 MiB [59.04, 66.88] and +105.54 [105.13, 107.27].
In Mixed the corresponding wall changes are −4,269
[−6,508, −2,674] and −5,040 [−7,442, −2,793]. Both Mixed
intervals for CPU change include zero. Even with the measured
launch and release, the Mixed wall benefit survives. The one
helper Single cost also survives at +2,557 ms [2,111, 3,293]
wall and +50.14 MiB [49.92, 54.01] extra RSS.

Moving all still work across this boundary would therefore make
the most demanding single portrait slower, introduce another
body representation and increase the cost of the worst reader
competition. A worker policy that did this indiscriminately is
ruled out.

### A helper only during overlap

The cost of transferring the largest specimens motivated a second
policy on the same revision. Keep the first painter local. Admit at
most one helper, only on overlap and only for at most 4,096 nodes
combined (200 KiB of node records plus the header). This round
number was chosen before the trial. It is far below the problematic
payload. It is not a measured optimum. Exclude annual work. Reuse
the helper while at least one painter is active. The last worker
waits for its exit before it returns. Arrivals during teardown stay
local. After a fault the current job fails and the rest stay local.
The same observer and admission bookkeeping run on both sides.

With a large and a single subject the separate exclusion controls
started no children. The overlap control returned all three PNGs,
including two successive jobs in one child. A forced broken
connection disabled further transfers and left its peer intact.
All controls ended with zero active jobs. The timing trial adds
48 fresh parents, alternating sides over twelve pairs per case,
1,584 jobs, 297 transfers and 98 launches. Every per-round PNG
digest and required result matched its control. Pilot excluded.
The intervals below again resample the twelve parent pairs.

| Case and measure | Local | On demand | Paired median change [95%] |
| --- | ---: | ---: | ---: |
| Mixed, through delivery, 36 hours, ms | 3,265 | 2,920 | −386 [−992, −109] |
| Mixed, whole process, ms | 19,722 | 17,872 | −1,748 [−2,826, 475] |
| Mixed, whole CPU, ms | 24,111 | 26,722 | +3,149 [1,562, 4,783] |
| Mixed, extra sampled peak, MiB | 127.26 | 154.99 | +21.93 [14.94, 33.29] |
| Dense, two images, 48 bursts, ms | 742 | 853 | +121 [40, 253] |
| Dense, completion, 384 readers, ms | 682 | 809 | +147 [69, 267] |
| Dense, whole CPU, ms | 4,383 | 6,060 | +1,741 [1,148, 2,513] |
| Dense, extra sampled peak, MiB | 53.10 | 68.84 | +14.39 [10.18, 16.16] |

Mixed transferred 249 of 696 images, with 50 launches for twelve
sequences of initial delivery and three hours. Median startup was
359 ms and teardown 66 ms. Delivery p95 fell from 5,968 to 4,698 ms.
At 2.92 s the median still exceeds 2.40 s by about 22%. The largest
sampled increase over baseline rose from 156.61 to 162.82 MiB for
the entire fixture. This includes many jobs and stores.

With Dense it took 48 launches to transfer 48 of 96 images.
Median startup was 381 ms and teardown 67 ms. The scheduled
confirmation p95 changed from 13.09 to 12.00 ms, a difference of
−1.09 [−5.19, 22.90]. Each side exceeded 10 ms in 26 answers.
The benefit to Mixed would thus also buy additional CPU, later
completed private replies under another load and a second runtime
to support. Keep the bounded threads.

## Optional motion on a shared renderer

Only the exact deployment value `EPIPHYTE_VESPER_GIF=1` permits public
motion. Absence and all other values produce the full static service.
Nothing in the database, a plot, a successful encoding or a Discord
control can turn it on. The development renderer has no authority to edit
messages. Even with the switch set there is no obligation to animate.

### Four different intervals

| Owner | Start and limit | What is allowed at the end |
| --- | --- | --- |
| Observed writer, then `vesper.Moment` | Witness at the real observation boundary, **before** the durable handoff. Dispatch in `[start, start + 90 s)` exactly once | No new edit, retry or regeneration. The timer discards stale evidence. A previously started HTTP request can still settle |
| `flow.AnimationGuard` | One admission. **3 s** of monotonic elapsed time including waiting for an executor thread, local rendering, encoding, description and return to the loop | Stop the waiter and refuse late bytes. A job in progress retains its physical permits up to actual completion |
| `_deliver` | Outer timeout of 90 s from delivery, separate from the witness and work clocks | Withdraw optional work. Leave ordinary delivery responsible for a still. Timing out does not reverse a completed commit or a remote side effect |
| Confirmed visible attachment | Positive response to the edit, display interval of **20 s** | Enqueue a current still. This is a return request, never a promise that a remote client has changed frames by that instant |

Check the supplied response, including message, author, attachment and
description, before accepting the receipt. An acknowledgment after dispatch
can start a display interval only if the witness still exists. A discarded
window cannot be resurrected. Discord may cache, loop, suppress or leave a
GIF on screen through downtime. The programmed dwell of a single encoded
pass (3.60 s) and the time it takes to generate that pass are independent.

### Which work may borrow a slot

1. A real, committed first extension or flowering can create a **weak**
   body witness. It needs the current uninterrupted observation epoch, the
   same confirmed message, a recent sent receipt and a visible event on a
   living portrait. Ring day, missing route, retry, verification, pending
   delivery for this destination or already busy image work for any guild
   disqualifies it. A later login, history reader, timer or old journal row
   cannot infer another opportunity.
2. Count host **and** passenger by tuple lengths first. The limits are
   16,000 nodes, 32 active tips and 2,048 rows in the repeated voice presence
   check, inclusive. Large ordinary root readings keep every row. Additional
   optional readings are denied wholesale above the limit.
3. At most three in-memory windows, one per guild, share one earliest timer.
   There is no separate animation queue. The regular FIFO carries guild IDs.
   At claim check backlog, dirty work, delivery slots, descriptions, public
   read capacity, route lane and current receipt again. Even one pending
   still prevents media admission. A new still arriving later can always
   compete for the second physical image slot, subject to normal limits.
   This reserves capacity, not CPU time. An overlapping GIF can still cost
   the next PNG throughput and can delay readers.
4. Keep the public lane free while painting. Compare the observed body by
   identity, the epoch by identity, wall and monotonic continuity, quarter,
   moisture, roots, wind and both effective fans. Revalidate after routing,
   before publish and in `_Once.reset` after any library rate limit wait.
   This last check relies on the pinned discord.py 2.7.1 upload path. It
   consumes permission even if the request outcome becomes unknowable.
   There is no second upload of these bytes and no new message for a GIF.
5. The editing receipt makes an ambiguous interruption visible. Discarding
   a candidate withdraws authority immediately. Expiry, cancellation,
   disconnection, supersession, an ineligible body, no visible signal or a
   failed encoding all converge on the ordinary current portrait, subject
   to normal route, retry and observation constraints. A GIF and a PNG use
   distinct image and panel keys. An old animated receipt therefore cannot
   suppress the restoring PNG. No motion is required for the biological
   journal to be complete.

### CPU work after withdrawal

The optional job counts towards **both** the eight admissions and two
running slots. At most one is animated. `asyncio.wait` watches the executor
future, a withdrawal notice and the remaining work time. Cancelling the
waiting task or timing it out cannot cancel this underlying future or free
either permit. Its completion callback returns them, including after a
late exception. A job queued in the shared executor checks time and
withdrawal **before** entering the painter. The loop checks again on
receipt of the result. A negative elapsed interval fails closed.

A plate records actual visible signal with the same material alpha and
occlusion as the still. One anatomy and one exposure produce rest and
three response fields, including reflection. No frame reruns growth,
reconstructs anatomy or shifts the subject. Check permission around
expensive phases, on individual deposits, when making the response fields,
around palette construction and sky mapping, per indexed view, and on
both sides of the native GIF save. Respect the limit of one MiB, the exact
dimensions, 12 to 17 distinct consecutive frames after dwell merging and
absence of a loop extension. Do not retry at lower quality. The public
path also checks the description and final result. Offline optical
measurement can deliberately omit the deadline to see all of the cost.

There is no signal that safely preempts an arbitrary Pillow call. Planning,
one material preparation, a native write or a delayed loop callback can
overrun a checkpoint. Neither the 3 s guard nor coroutine cancellation is
a hard wall guarantee. A non-returning worker would hold the slot and
block further animation. It cannot grant an unbounded sequence of
replacement jobs. The local work deadline ends with accepted bytes. It
does not extend the original 90 s right to dispatch them.

The [budget regressions](../tests/test_lucent_deadline.py) cover elapsed
time at completion, held work, phase cuts and actual committed openings
whose late bytes never reach the edit. The inherited [capacity](../tests/test_vesper_capacity.py),
[attachment](../tests/test_vesper_attachment.py), [race](../tests/test_vesper_races.py)
and [restart](../tests/test_vesper_recovery.py) cases retain the competing
still, real local multipart path, expiry, interruption and restoration
obligations.

## The price of a complete opening

First let every scheduled local GIF finish, even if it is too late
or too large a **body** to enter a public slot. In a separate
experiment apply the actual three-second guard and wait for physical
release. This avoids measuring only the fastest surviving files.

Each side runs its own [Vesper driver](../bench/vesper_cost.py)
on the same real [growth edge](../scripts/vesper_study.py) at the
Vesper merge or `9094660`. Validate the step, inputs, kind, body,
media identity on repetition, dimensions of the load and peak
occupancy. In competition, admit the movie to an empty cache
without the optional work deadline, submit one new large still
(71,472 + 8,260 nodes), then start both in the workers at a
barrier. Exactly one miss, no sharing, no hits. A solo run has
no still and no miss. Use the same immutable input, fresh
`RenderCache` per iteration and resident optical tables within
each sequence. Entry, the barrier and return to the loop cost
time **outside** the media clock. Thread CPU, voluntary and
involuntary switches, page faults and 1 ms relative wakes are
recorded separately. None of these media times include a transport.

### Original number of repetitions

One pair of processes per row, 24 calls per side. Vesper → Lucent.
Times are median / p95 / max in ms from worker entry **after** the
barrier to complete bytes. *Inside* counts compliance with the
original solo limit even when overlapping. The three-second test
is less strict. For an overlap also read the time spent on the
other worker drawing the required PNG.

| Opening | Alongside | Solo limit | GIF Vesper | GIF Lucent | Inside | Above 3 s | PNG Vesper | PNG Lucent |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shoot · 2 | — | 1,000 | 401 / 643 / 643 | 395 / 483 / 566 | 24 → 24 | 0 → 0 | — | — |
| Cups · 1,691 | — | 1,500 | 658 / 907 / 1,185 | 540 / 980 / 1,158 | 24 → 24 | 0 → 0 | — | — |
| Late · 13,995 | — | 2,000 | 950 / 1,524 / 1,531 | 687 / 913 / 932 | 24 → 24 | 0 → 0 | — | — |
| Shoot | PNG | 1,000 | 1,228 / 1,522 / 1,677 | 880 / 1,290 / 1,415 | 0 → 18 | 0 → 0 | 1,684 / 2,053 / 2,174 | 1,090 / 1,496 / 1,625 |
| Cups | PNG | 1,500 | 2,117 / 2,995 / 3,143 | 1,581 / 2,410 / 2,710 | 1 → 11 | 1 → 0 | 2,158 / 3,019 / 3,035 | 1,521 / 2,285 / 2,397 |
| Late | PNG | 2,000 | 2,735 / 4,318 / 4,393 | 1,536 / 2,044 / 2,157 | 3 → 22 | 9 → 0 | 2,451 / 3,846 / 3,948 | 1,304 / 1,796 / 1,832 |

All **72/72** solo times on both sides met their limits. With
the still, **4/72 → 51/72** met those same limits. **10 → 0**
over three seconds. The older Vesper record was 32/72 and one over
three. The difference even at the control is a reason to require
fresh pairs, especially in the tail. The final concurrent pair
spans four additional cgroup throttling periods. Neither arm
can be assigned all four from the pair counters. Largest extra
sampled RSS was 37.07 → 35.43 MiB alone and 81.16 → 75.27 MiB
together. The three GIFs grew from 320,686 / 248,001 / 253,261
to 371,359 / 271,731 / 279,104 bytes respectively.

### Repeating in eight process pairs

Per fixture and mode 8 × 4 complete local GIFs. Vesper started four pairs and Lucent four. Wall median / p95 / maximum in ms. Δ is the difference of medians with its whole-pair interval. Also read the median thread CPU, count within the original solo limit and count over three seconds. Vesper → Lucent throughout.

| Opening | PNG | Vesper | Lucent | Δ [95%] | CPU | Within | > 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | — | 492 / 1177 / 1213 | 616 / 1159 / 1205 | +124 [−183, +174] | 477 → 582 | 26 → 30 | 0 → 0 |
| cups | — | 868 / 1439 / 1510 | 609 / 947 / 1184 | −259 [−402, −63] | 802 → 591 | 31 → 32 | 0 → 0 |
| late | — | 1614 / 2496 / 2532 | 1099 / 1896 / 2027 | −514 [−912, −1] | 1478 → 995 | 25 → 31 | 0 → 0 |
| stem | 1 | 1405 / 2218 / 2298 | 1229 / 2501 / 2611 | −175 [−540, +167] | 706 → 632 | 4 → 10 | 0 → 0 |
| cups | 1 | 2292 / 4538 / 4753 | 1452 / 2782 / 3042 | −840 [−1442, −390] | 1144 → 811 | 2 → 20 | 9 → 1 |
| late | 1 | 2383 / 5496 / 5518 | 1742 / 3177 / 3224 | −642 [−2605, +232] | 1281 → 1084 | 4 → 21 | 12 → 4 |

In the independent repeat, solo targets held for **82/96 → 93/96**.
Alongside the large still **10/96 → 51/96** met the same strict
solo targets and **21/96 → 5/96** GIFs took over three seconds.
The paired processes span no additional cgroup throttling periods.

* The first shoot is **slower** by median alone. Two first calls took
  1,158.90 and 1,205.16 ms, missing by 158.90 and 205.16 ms
  (15.89 and 20.52%). The movie thread alone used 1,063 and 1,071
  ms of CPU. Fixing waits alone cannot recover that second. A fourth
  call on the late flower missed by 27.30 ms (1.36%, 1,850 ms CPU).
* The five long overlaps occurred in four of the eight blocks, in
  both starting orders. Four were late flowers and one was the cups.
  The overruns range from 34.90 to 223.79 ms (1.16 to 7.46%).
  The corresponding GIF threads took 1,348 to 1,795 ms CPU,
  alongside 1,379 to 1,703 ms of PNG CPU. Their overlapping wall
  times cannot be added. In the slowest case the GIF thread took
  1,760 ms CPU over 3,224 ms and yielded voluntarily 2,358 times.
  The two threads had no major faults in these five cases. A
  voluntary context switch is not a measurement of time in the GIL.
* The PNG median / p95 / max across the 96 overlaps went from
  2,093 / 4,348 / 5,184 ms to 1,401 / 2,636 / 2,923 ms.
  This compares versions under the same concurrent demand.
  It does not estimate the cost of enabling motion.
* Peak added RSS was 35.71 → 34.89 MiB alone and 81.23 → 79.13 MiB
  beside the large still. The Lucent process high-water marks were
  at most 66.47 and 130.59 MiB respectively.

| Relative wakes | n | Median / p95 / p99 / max in ms | Over 15 / 30 / 50 / 100 / 200 ms |
| --- | ---: | ---: | ---: |
| Vesper solo | 39,628 | 0.50 / 6.21 / 11.55 / 122.89 | 173 / 51 / 16 / 1 / 0 |
| Lucent solo | 35,098 | 0.44 / 4.85 / 9.51 / 89.26 | 94 / 25 / 9 / 0 / 0 |
| Vesper with PNG | 59,271 | 1.61 / 10.54 / 20.03 / 174.69 | 1,288 / 184 / 38 / 4 / 0 |
| Lucent with PNG | 50,965 | 1.18 / 8.09 / 16.04 / 84.36 | 594 / 92 / 17 / 0 / 0 |

### Three families at four sizes

Each row uses 24 fresh process pairs with one large simultaneous PNG. A suffix denotes the prelude index. *Fits* tests only the body limits. GIF median / p95 / maximum and difference of p95s in ms. The PNG column gives the concurrent still's median in ms.

| Case | Nodes | Fits | Vesper | Lucent | Δ p95 [95%] | > 3 s | PNG |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| long0 | 2052 | Yes | 2615 / 4153 / 4185 | 2313 / 3210 / 3979 | −943 [−1384, +141] | 11 → 3 | 2393 → 1869 |
| long1 | 8915 | Yes | 2604 / 4352 / 4377 | 1867 / 3001 / 3322 | −1350 [−1568, −161] | 8 → 2 | 2252 → 1574 |
| long2 | 15117 | Yes | 2315 / 3955 / 4762 | 1786 / 3059 / 3768 | −896 [−2286, +361] | 6 → 2 | 2089 → 1499 |
| long3 | 24601 | No | 3123 / 5379 / 5581 | 2057 / 4534 / 4578 | −844 [−1435, +354] | 13 → 7 | 2720 → 1670 |
| late0 | 1720 | Yes | 2336 / 3871 / 4138 | 1576 / 3663 / 3890 | −208 [−1233, +205] | 7 → 4 | 2033 → 1300 |
| late1 | 8097 | Yes | 2256 / 4381 / 4397 | 1754 / 2778 / 3523 | −1602 [−1652, −874] | 8 → 1 | 1965 → 1556 |
| late2 | 13995 | Yes | 2521 / 4136 / 4581 | 2012 / 3466 / 4244 | −671 [−1131, −337] | 11 → 5 | 2291 → 1672 |
| late3 | 22640 | No | 3514 / 5237 / 5409 | 2458 / 3975 / 4087 | −1262 [−1805, −754] | 16 → 8 | 3054 → 1935 |
| crown0 | 1950 | Yes | 2271 / 3493 / 5671 | 2148 / 3400 / 3667 | −93 [−2777, +411] | 7 → 2 | 1991 → 1756 |
| crown1 | 9281 | Yes | 2644 / 4405 / 5041 | 2502 / 3361 / 3949 | −1044 [−1680, −112] | 10 → 5 | 2115 → 2010 |
| crown2 | 15264 | Yes | 2790 / 4526 / 5158 | 2115 / 3577 / 3884 | −948 [−1996, −67] | 10 → 6 | 2444 → 1728 |
| crown3 | 24089 | No | 3306 / 5215 / 5514 | 2215 / 3951 / 4245 | −1264 [−1886, +34] | 13 → 10 | 2731 → 1755 |

Before each real growth edge, advance the plant at fixed inputs
0.54 and 0.5. The extra steps by index are 0 / 2,000 / 3,800 /
6,500 for `long`, 0 / 2,200 / 4,200 / 7,100 for `late` and
0 / 1,700 / 3,100 / 5,200 for `crown`. In each of 24 blocks
run every case exactly once per side. Each case takes each
position twice, immediately follows each other case twice and
leads each other case in twelve blocks. Each side starts twelve
pairs per row. All 288 pairs reproduced their own bodies and
per-version file hashes. No added cgroup throttling periods.

Over **216 pairs within the body limits**, the median was
2,521.07 → 1,971.99 ms and p95 was 4,351.62 → 3,465.66 ms.
Lucent was faster in 166. Success against the stricter individual
solo limits rose from 19 to 66. **78 → 30 over 3 s** leaves
13.9% of Lucent calls late and its p95 465.66 ms (15.5%) above
that mark. Twenty-one pairs were late on both sides. The old
record of 22/216 is a historical point. Treating it as the paired
control here would reverse the direction of the conclusion.

The 30 Lucent misses span all nine cases, 19 blocks and both
starting orders (16 when Lucent started, 14 when Vesper started).
There were 9 / 8 / 13 misses across levels 0 / 1 / 2, each out
of 72. At level 0 all bodies have at most 2,052 nodes. A smaller
node ceiling alone would still admit expensive films.
The three extra oversized controls account for a separate
42/72 → 25/72 misses. None can enter the public path.

No in-range GIF spent 3 s on its own thread CPU on either side.
The 30 late Lucent calls used median 1,887.92 and maximum
2,350.38 ms of thread CPU. Their wall time includes waiting.
The other, **required** PNG took 2,171.54 → 1,625.24 ms
median, 3,845.68 → 2,937.27 ms p95. All eight Lucent stills
above three seconds coincided with a late GIF (50 such pairs for
Vesper). The pooled wake p95 eased 9.44 → 8.11 ms while the
maximum rose 144.90 → 158.82 ms. Nine wakes exceeded 100 ms
on each side. The two workers shared one process. This experiment
cannot isolate how much an earlier withdrawal would have helped.
The separate arrival experiment below tests that question directly.

### Controls above the body limit

A separate control ran the two oversized specimens alone and in
competition, four process pairs × three calls per mode. `boundary`
is the same opening as `long3`. These trials stay separate. Both
control specimens exceed 16,000 nodes, even on runs that happened
to finish quickly. Values are wall median / maximum in ms followed
by the count over three seconds, out of twelve.

| Control | Nodes | PNG | Vesper | Lucent | > 3 s | GIF thread CPU median, ms |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| boundary | 24,601 | — | 1,367 / 3,053 | 1,067 / 2,291 | 1 → 0 | 1,249 → 999 |
| boundary | 24,601 | 1 | 3,816 / 7,061 | 1,944 / 4,176 | 7 → 3 | 1,998 → 1,225 |
| long | 84,520 | — | 2,333 / 3,847 | 1,612 / 3,064 | 2 → 1 | 2,147 → 1,420 |
| long | 84,520 | 1 | 4,004 / 6,714 | 2,191 / 3,759 | 8 → 4 | 2,302 → 1,324 |

Every Lucent job used under 2.35 s of its own
thread CPU beside the still, yet seven of those 24 GIFs ran for
over 3 s. The accompanying PNG crossed 3 s in 3/24. That gap
includes time off CPU and contention in the process. It cannot
assign a cause or excuse a late image. Keep the existing ceiling.

### All fifteen openings

Three process pairs per motif with four cold and four warm calls each. Each cold call starts with cleared derived optical tables. The warm series retains them. No outer media cache or early withdrawal. Medians in ms. Counts use the twelve cold calls per subject including two oversize technical controls. File size in KiB.

| Fixture | Nodes | Goal | Cold | Warm | Cold CPU | Within | KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 2 | 1000 | 491 → 380 | 409 → 440 | 488 → 378 | 11 → 12 | 313.2 → 362.7 |
| fork | 3 | 1000 | 427 → 447 | 452 → 423 | 424 → 447 | 12 → 12 | 336.1 → 389.0 |
| fan | 2 | 1000 | 567 → 572 | 414 → 505 | 565 → 572 | 12 → 12 | 280.8 → 318.7 |
| wait | 3 | 1000 | 593 → 471 | 369 → 351 | 593 → 471 | 12 → 12 | 188.5 → 198.2 |
| lean | 2 | 1000 | 444 → 368 | 411 → 320 | 441 → 363 | 12 → 12 | 228.9 → 258.6 |
| fold | 3 | 1000 | 543 → 511 | 476 → 470 | 541 → 511 | 12 → 12 | 336.9 → 390.7 |
| veiled | 1601 | 1500 | 660 → 641 | 730 → 573 | 658 → 640 | 12 → 12 | 157.5 → 163.0 |
| single | 1659 | 1500 | 950 → 585 | 918 → 706 | 942 → 580 | 12 → 12 | 168.5 → 175.1 |
| crown | 1950 | 1500 | 975 → 1112 | 970 → 858 | 971 → 1104 | 10 → 9 | 257.4 → 285.2 |
| cups | 1691 | 1500 | 1168 → 1033 | 943 → 890 | 1163 → 1032 | 11 → 12 | 242.2 → 265.4 |
| cluster | 1360 | 1500 | 986 → 788 | 950 → 540 | 985 → 786 | 12 → 12 | 258.6 → 292.7 |
| late | 13995 | 2000 | 877 → 921 | 822 → 807 | 864 → 897 | 11 → 12 | 247.3 → 272.6 |
| bare | 2 | 1000 | 289 → 299 | 248 → 256 | 289 → 299 | 12 → 12 | 153.4 → 157.5 |
| long | 84520 | 2000 | 2769 → 1306 | 1823 → 1158 | 2635 → 1257 | 2 → 12 | 221.7 → 241.1 |
| boundary | 24601 | 2000 | 1266 → 1156 | 960 → 1015 | 1223 → 1128 | 11 → 11 | 261.4 → 289.1 |

Take the thirteen in-range subjects on their own. The cold series
met the individual limits **151/156 → 153/156**. By limit that
is 83/84 → 84/84 at one second, 57/60 → 57/60 at 1.5 s and
11/12 → 12/12 at two seconds. Under this equal weighting of
motifs, median wall fell 646.24 → 565.28 ms, while pooled nearest
rank p95 **rose** 1,287.27 → 1,383.77 ms. The latter is a
description of a heterogeneous collection. Each timing still
belongs to one motif with one budget.

The three Lucent misses were all `crown`, all in the first
process. Even the measured process CPU times of 1,772.80,
1,515.91 and 1,670.96 ms exceed 1,500. More scheduling priority
alone could not make that CPU cost disappear. The fourth call
narrowly passed at 1,485.25 ms wall. The two other pairs passed
all eight calls. Even warm, 156/156 → 153/156 met the deadlines.
The three later misses are different (`stem`, `fold`, `cluster`).
Tables that have already been built are no guarantee.

### Time inside the movie

Two additional instrumented process pairs with three calls per motif. Median per-call sums of exclusive nested spans in ms. Materials include the optical graph, deposits and occlusion. Response includes exposure, scattering, reflection and frame assembly. Colour includes the palette, masks, ordered pattern and mapping. Writing is the native encoder. Smaller costs remain in the individual records. The medians are not additive. The last column times the fallback PNG separately.

| Fixture | Shape | Materials | Response | Colour | Write | Total | PNG |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stem | 0 → 0 | 82 → 43 | 245 → 183 | 157 → 142 | 127 → 109 | 787 → 568 | 256 → 189 |
| fold | 2 → 1 | 97 → 90 | 169 → 272 | 95 → 172 | 74 → 110 | 496 → 767 | 231 → 154 |
| bare | 0 → 0 | 6 → 8 | 118 → 168 | 72 → 95 | 47 → 66 | 302 → 442 | 88 → 135 |
| single | 16 → 13 | 360 → 285 | 174 → 181 | 122 → 102 | 79 → 79 | 890 → 814 | 444 → 289 |
| cups | 11 → 9 | 227 → 229 | 133 → 166 | 87 → 106 | 60 → 72 | 580 → 611 | 290 → 304 |
| late | 100 → 58 | 674 → 305 | 214 → 193 | 136 → 161 | 85 → 95 | 1331 → 891 | 956 → 476 |
| boundary | 188 → 114 | 526 → 345 | 196 → 165 | 125 → 150 | 82 → 86 | 1244 → 919 | 1214 → 785 |
| long | 863 → 410 | 1119 → 735 | 247 → 206 | 128 → 129 | 93 → 75 | 2811 → 1887 | 3083 → 1045 |

These six calls per subject locate work. They are too few to rate a
tail. The observed paths have one anatomy, one projection and one
sort, one optical graph per body, one composite, nine reflection
calls across all levels, seventeen frame calls and one write.
Each instrumented movie must match the original bytes and the
nested spans must account for its total wall time. A sparse GIF may store fewer frames.

For `late` shape went from 99.7 to 58.1 ms, materials from
674.4 to 304.6 ms. Colour grew from 136.3 to 161.3 ms. For
`bare` the shape and material together take single-digit
milliseconds on typical calls. Once again even the small
sprout still needs full frame, palette and encoder work.
On `fold` the response, colour and writing all got slower in
this sample. This rules out a universal gain from faster
geometry. For a renderer close to the work limit a final
PNG also has a cost. Starting optional work late in the hope
of saving a later still puts necessary work at risk.

### What later arrivals wait for

A large still starting at the same instant estimates contention.
A different question matters to an operator. Once the first
effect is running, will two other communities and eight readers
wait longer? Use a new local database, session, cache and process
on `9094660` for each arm. Give the first plant a confirmed
static message. Take its actual flowering step after 335 hours
of growth. After the first worker enters, schedule two other
public posts 75 ms later (71,472 + 8,260 and 218 nodes). Schedule
eight private readings of the large body from that same due
time, 12.5 ms apart. Replace the network endpoint locally.
Use real bot logic for ownership, service, ACK, cache, storage,
renewal and the three-second work budget.

- **A**. Ordinary default, still only.
- **B**. Actual opt-in. Admit only if the bot allows it.
- **C**. As B, experimentally withdraw while painting if a second
  distinct required PNG is outstanding when new work enters the
  cache's render coroutine.
- **D**. Same intervention at the first other required PNG.

C and D call the existing stop notice. Neither returns a worker
permit early. Neither is a shipping option. Both can lose a real
opening. A successful GIF has to return to its own current PNG.
The observation clock advances 20 seconds once the arrivals have
drained. No local work time is skipped. Final comparison includes
one common reread after that clock advance.

Use 24 complete matched blocks of four new interpreters, rotating
ABDC, BCAD, CDBA, DACB six times. Exclude one rehearsal. Each arm
takes every position and immediately follows each other arm six
times. Measure the later of the two new public stills from the due
time to completed local receipt and private time from scheduled
arrival to defer. Preserve each block's eight replies together
when resampling. Total service starts at the biological edge and
ends when the restored image and its receipts have drained. It
excludes the synthetic dwell time and the verification reread.

All 96 sessions ended with the same three checked final displays,
clocks and events, one flowering each. Both required public
messages were sent. Every one of the 768 private replies passed
content, attachment and timing-order checks. All three PNGs cost
one miss each. The readers were served by shares or hits. At
most two physical media jobs overlapped. There were 360 measured
worker entries and no added throttling periods.

Times are ms. Public columns show medians from 24 independent
processes per row. Private columns show p95 from 192 scheduled
readings. Late means at least 10 ms to defer. Total and process
CPU cover the full service window. The GIF column counts actual
public animations on the local endpoint.

| Arm | GIFs | Both new PNGs | Large | Crown | Defer | Late | Reply | Total median | CPU median |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 0 | 1,488.87 | 1,488.87 | 1,218.77 | 52.73 | 61 | 3,481.97 | 1,825.80 | 2,128.73 |
| B | 24 | 2,464.32 | 2,464.32 | 1,086.15 | 26.92 | 49 | 3,985.02 | 3,531.30 | 4,001.91 |
| C | 0 | 1,847.03 | 1,847.03 | 1,630.37 | 41.13 | 47 | 3,485.55 | 2,282.85 | 2,848.47 |
| D | 0 | 1,772.17 | 1,772.17 | 1,211.37 | 69.35 | 50 | 3,673.18 | 2,254.03 | 2,587.93 |

The two public medians can coincide even when order varies.
The crown arrived last three times in C. Both new images took
more than 3 s to finish as a pair on 1 / 5 / 1 / 4 occasions
(A / B / C / D). The maximum times until both had arrived
were 3,453 / 3,758 / 3,451 / 3,294 ms.

| Difference, ms | Both, Δ median [95%] | Both, paired median [95%] | Crown, Δ median [95%] | Defer, Δ p95 [95%] |
| --- | ---: | ---: | ---: | ---: |
| B − A | +975 [+41, +1,238] | +262 [−52, +973] | −133 [−380, +207] | −25.81 [−46.03, +18.68] |
| C − B | −617 [−1,259, +599] | −152 [−1,375, +421] | +544 [+103, +966] | +14.21 [−10.51, +35.67] |
| D − B | −692 [−1,143, +474] | −30 [−663, +329] | +125 [−302, +575] | +42.43 [−18.21, +74.19] |

The public cost with motion deserves attention. B was slower
in 15 of 24 pairs. The difference of public medians is +65.5%.
The smaller paired median and its interval make the magnitude
uncertain. Across the first and second halves the medians went
1,426 → 1,988 and 1,702 → 2,563 ms. With the arm in first
position the medians were 1,344 → 2,543 ms, in third position
2,410 → 2,074 ms. Even with balanced order, small subsets vary.
B spent more total worker CPU in **all 24 pairs**. Its process
CPU rose 88% by the medians. Returning a real static portrait is
part of that price. The median time to a complete private answer
rose 1,682.75 → 2,875.37 ms. Every missed defer in all four
arms was already late on callback entry.

C and D stopped all 48 openings. After the waiting coroutine
returned, 24/24 C and 11/24 D workers were still painting.
Remaining time reached 56.00 and 34.04 ms respectively, with
no premature reuse of the slot. C penalised the other crown.
For B and C every physical order was GIF, crown, large, final
still. In D the replacement still started ahead of the large one
22 times. D saved worker CPU but its defer p95 estimate rose,
its longest wake was 258.10 ms and its public benefit is
uncertain. Declining on either count of pending cache keys
does not establish the needed improvement in both services.

### Where the other communities actually wait

In a second reading of the same records, count elapsed time
during which at least one of the two new PNGs had entered the
cache's render path but had yet to start painting **and** two
physical painters were working. Form half-open intervals at every
recorded edge. Count a span once even with two waiters. The three
PNG requests have anonymous entry times. Try all permutations
consistent with scheduled arrival, the return of the motion
attempt before the restored PNG and each actual worker entry.
In two of 96 cases more than one assignment was possible. Both
gave the same occupancy time and the same part with a GIF.

| Median ms | Two busy with demand | Of this, GIF present | To start large | Painting large | To start crown | Painting crown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 231.51 | 0 | 592.86 | 883.89 | 23.43 | 1,150.98 |
| B | 699.10 | 699.10 | 1,022.99 | 1,084.76 | 16.01 | 967.73 |
| C | 9.48 | 9.48 | 354.41 | 1,322.03 | 16.75 | 1,591.79 |
| D | 398.17 | 0 | 696.57 | 813.75 | 14.35 | 1,166.70 |

Time to start begins at the scheduled arrival. It includes
preparation. Worker spans include descheduling. Relative to A,
B increased occupied time with demand in 23 of 24 pairs
(median +332.51 ms). The large worker began later in 20
(median +302.18 ms). Its own duration had a paired change
of −106.45 ms, with a higher median across the whole arm.
With C the competing overlap fell in every pair against B,
but actual crown work took longer in 19 (paired +507.40 ms).
With D, another PNG occupied the second place during the wait
in 22 runs. This locates competition. Subtracting these spans
from receipt time would assume unchanged subsequent work,
which the measurements contradict.

### Can the outbox give earlier warning?

E tries withdrawal as soon as the sum of active and queued public
deliveries reaches three, if the optional job is still pending.
It uses the same stop signal. The later requests might still
prove to be unchanged. This **experimental** trigger can cost an
opening even if the new requests need no PNG. A and B remain the
two real settings. All three observe the same request boundaries.

Repeat the bloom, two other communities and eight readers. Schedule
the new arrivals for 75 or 650 ms after the first actual media job
starts. Include a completed job at the later time. Use 24 triplets
per delay. Each consecutive group of six has every order once.
Alternate which delay goes first. The two delays have separate
whole-block intervals. All 144 clean processes returned to the
same verified final state, with one recorded flowering per process
and 1,152 complete private replies. The shared quota counter rose
by one period each in early B block 13 and late A and E blocks
4 and 12. Neither of the longest B delays below had such a change.

Here and in the two following studies, each line covers 24 processes
and 192 private readings. Times are ms. Delay is the planned offset,
Both the median time from that deadline until both new PNG receipts.
Large and Crown are separate medians. Total and process CPU cover
the service through the static return. Defer and Reply start at
each reader's own deadline. Late counts defers at or above 10 ms.
Both Δ and Crown Δ compare medians. Both paired takes the median
of within-block differences. Intervals use 4,096 draws of whole
blocks from this study, separately for each contrast.

| Delay | Arm | GIFs | Both | Large | Crown | Total | CPU | Defer p95 | Late | Reply p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 75 | A | 0 | 1930 | 1930 | 1372 | 2404 | 2774 | 53.81 | 73 | 3895 |
| 75 | B | 23 | 1703 | 1703 | 969 | 2410 | 2836 | 29.93 | 40 | 4028 |
| 75 | E | 0 | 1915 | 1915 | 1281 | 2332 | 2678 | 18.79 | 39 | 3896 |
| 650 | A | 0 | 1724 | 1714 | 1630 | 2698 | 2619 | 28.77 | 30 | 3417 |
| 650 | B | 24 | 1489 | 1489 | 1288 | 2908 | 3098 | 173.82 | 57 | 3699 |
| 650 | E | 16 | 1644 | 1644 | 1223 | 2782 | 3000 | 21.85 | 35 | 3487 |

| Delay | Pair | Both Δ | Both paired | Crown Δ | Defer Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 75 | B − A | −227 [−578, +498] | +77 [−626, +706] | −403 [−694, −38] | −23.88 [−199.36, +13.32] |
| 75 | E − B | +212 [−426, +875] | +39 [−454, +347] | +312 [−20, +857] | −11.14 [−33.45, +4.43] |
| 75 | E − A | −15 [−471, +744] | +72 [−367, +390] | −91 [−514, +518] | −35.02 [−207.69, −10.33] |
| 650 | B − A | −236 [−688, +428] | −50 [−388, +561] | −341 [−653, +263] | +145.04 [−19.29, +300.42] |
| 650 | E − B | +156 [−716, +642] | −47 [−415, +324] | −65 [−607, +337] | −151.97 [−302.76, −6.70] |
| 650 | E − A | −80 [−641, +320] | +78 [−429, +245] | −406 [−647, −27] | −6.93 [−70.21, +21.89] |

At 75 ms the direction of the public median difference reversed
from the first study. B finished both images earlier in 11 pairs.
With waiting demand and both slots occupied the median was still
263.81 → 597.61 ms. The large job started at 729.28 → 927.77 ms,
but its own median span fell from 1,025.47 to 722.27 ms. B block
8 used 3,083.82 ms from admission through actual animation work.
The waiter returned after 3,005.76 ms without the GIF. The
remaining 78.06 ms still held its permit. Both PNGs reached
the local endpoint after 6,077.05 ms. The longest wake in this
run was 415.16 ms.

E lost every early film. Two busy painters still coincided with
demand in all 24 cases, now both doing PNG work (457.16 ms
median). Relative to B, E saved worker CPU in 18 pairs
(paired median −441 ms [−782, −147]). The point estimate for
crown receipt rose by 312 ms. The proportion of late readers
barely changed. Six workers outlasted the waiter by up to
24.30 ms.

At 650 ms, ten B and eight E runs still had a pending optional
attempt when the third delivery arrived. E stopped those eight.
Six workers outlasted the waiter, one by 250.02 ms. The other
16 attempts produced films. Both painters actually overlapped
waiting demand in zero A, six B and eight E cases. The public
maxima were 2,977, 3,476 and 3,981 ms respectively. E beat B on
the second new receipt in 13 pairs. Neither public contrast
demonstrates reliable relief for the last recipient.

The private tail at 650 ms deserves separate treatment. B's
16 defers above 100 ms occurred in four processes. Fifteen were
in the ten processes where withdrawal was still possible. These
are slower *selected* processes. The table keeps all of them.
All 57 late B requests were already late on entry. Its defer
p95 rose from 107.79 in the first half to 314.34 in the second.
The change E − B was −73.63 and −296.06 ms in those halves.
Omitting any **one** block as a sensitivity check leaves a
difference between −159.91 and −74.11 ms. There is real reason
to investigate the apparent private gain. Even with the early
rule 35 late defers remain. The public cost of B versus A at 75 ms
also varied substantially across studies. A rule that discards
every early opening still lacks convincing evidence of protection
for both public recipients across these loads.

### Can a long wake precede both later paints?

**Yes.** Consider the four late-arrival B processes with entry
delays above 100 ms. The raw records give exact scheduled arrival,
entry, worker start and finish. The 1 ms ticker keeps ordered lags,
without an absolute stamp per return in these lighter trials. Bound
the possible due time of a wake as follows.

* The main task records its first inner time before the ticker can
  return. The event signalling readiness queues this task before
  the ticker sleeps. Its first due time can be earlier. The end
  of measurement is at most that inner time plus measured wall.
* After the first return, each subsequent positive lag d uses at
  least 1 ms + d, each clipped zero at least zero. Add these costs
  forward. From the upper end plus the last lag subtract later
  costs and this lag for the reverse bound. For a clipped zero
  allow the due time to follow an early return by up to 1 ms.
* For each long positive lag, slide its interval between the two
  bounds. Overlap with a fixed union is piecewise linear. Check
  endpoints and align either end with each edge of the union.
  Use the minimum intersection with delayed entries, counting
  shared time once. This post hoc diagnostic retains all runs.

| B block at 650 ms | Entries over 100 ms | Wake ms | Possible due ms after first worker start | At least this many ms inside those waits | Physical work throughout wake |
| --- | ---: | ---: | ---: | ---: | --- |
| 7 | 1 | 108.29 | 685.71–692.87 | 97.11 | PNG |
| 8 | 5 | 165.29 | 645.08–666.06 | 141.71 | GIF |
| 17 | 8 | 390.56 | 657.27–675.03 | 373.71 | GIF |
| 23 | 2 | 231.39 | 737.20–773.16 | 195.82 | GIF and PNG |

The ranges round outward. Minimums round down. A second 120.63 ms
wake in block 23 fell outside the eight entry waits. In block 17
the public calls started 9.53 ms behind schedule. All commands
entered by 1,048.74 ms after the opening began. The first new
PNG started at 1,504.11 ms. All eight defers were 309.81–340.07
ms late relative to schedule. By contrast the longest early B
wake of 415.16 ms fell within **both** GIF and PNG work and
outside those reader waits. The early A wake of 292.68 ms in
block 0 was over before the first painter even started.
Coincidence with a worker leaves its actual CPU, a collection,
interpreter contention and host scheduling as distinct questions.

### Is there time to wait for actual contention?

F schedules an experimental 300 ms recheck when a PNG needs
a permit, both places are occupied and an animation is pending.
It never delays the PNG to wait for this alarm. Revoke only
if the same optional job is still pending, the same PNG owner
is still waiting, that PNG is unsubmitted and both places are
still taken. The threshold is the time budget for a whole
dense draw. It is also between the A and B occupancy medians
in the first study. Ten controlled exit paths tested the probe.
Repeat A, B and immediate C with F in 24 balanced blocks at
75 ms. Both time and eligibility checks use real work.

| Delay | Arm | GIFs | Both | Large | Crown | Total | CPU | Defer p95 | Late | Reply p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 75 | A | 0 | 1391 | 1391 | 996 | 1755 | 2124 | 30.61 | 33 | 3427 |
| 75 | B | 24 | 1618 | 1618 | 849 | 2442 | 2867 | 94.31 | 48 | 4608 |
| 75 | C | 0 | 1659 | 1564 | 1383 | 2025 | 2637 | 33.76 | 39 | 3375 |
| 75 | F | 3 | 1603 | 1603 | 786 | 2009 | 2520 | 33.01 | 40 | 3916 |

| Delay | Pair | Both Δ | Both paired | Crown Δ | Defer Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 75 | B − A | +227 [−176, +654] | +131 [−29, +556] | −146 [−337, +54] | +63.70 [−41.90, +307.68] |
| 75 | F − B | −15 [−497, +360] | +5 [−146, +352] | −63 [−275, +148] | −61.30 [−307.68, +34.14] |
| 75 | F − A | +212 [−212, +507] | +295 [+121, +477] | −209 [−312, −45] | +2.40 [−49.18, +44.12] |
| 75 | F − C | −56 [−325, +263] | +159 [−200, +289] | −597 [−998, −383] | −0.74 [−25.46, +42.99] |

There was one interruption of the Cloud session after 14 complete
blocks. The log preserves the first C result in unfinished block 14.
Resume at the start of that block in the same order. Only whole
blocks enter the comparison. The first 14 and last 10 had markedly
different times. The median until both receipts in A fell from
1,846 to 1,232 ms. B → F went 2,450 → 2,031 ms before and
1,319 → 1,552 ms after. Excluding the entire resumed block as a
sensitivity check gives 1,663 → 1,632 ms and the same two defer
p95s as the main table. Two throttled periods occurred in A block
1. The 96 complete runs verified all 768 private answers, 360
actual painter invocations and identical final readings.

All 24 F timers ran after 300.17–307.94 ms. Three found the PNG
already submitted and preserved the film. There were 21 actual
withdrawals. In 20 of them the animation worker was still busy
when the waiter returned, by up to 166.30 ms. The two busy painters
coincided with waiting demand for 199 / 519 / 7 / 313 ms by median
(A / B / C / F). F reduced this time against B in 22 pairs, by
151 ms [57, 314] at the paired median. The large painter started
earlier by arm median (795 → 580 ms), then worked longer
(777 → 993 ms). The last PNG arrived sooner in only 12 pairs
against B and six against A. Four times in B and five in F that
delivery took over three seconds.

The longer wait for the crown in C was substantially reduced.
F's shorter private tail against B has a wide interval. In block
9 one F request entered at 9.77 ms but still needed another
13.53 ms to defer. All 39 other late F requests were already
late on entry. The largest wakes in A / B / C / F were
128 / 427 / 93 / 147 ms. In B block 15 the longest pause was
outside GIF work. The 352 ms wake in B block 6 fell within
simultaneous work on a film and a still.

These three lighter studies cover 336 processes and 347,495
observed wakes. Of these, 42 were over 100 ms. There were 38
entry delays over 100 ms in 2,688 private calls. Pooling them
would hide changes in the distribution with workload and order.
All four attempts to preempt an already admitted film remain
experiments. There is direct evidence of competition for the
two places. Avoiding part of the overlap, or saving CPU alone,
did not reliably protect both later stills and the private service.
Keep the tested admission, expiry and permit controls.
**Keep public motion off.**

### Rechecking the late arrival on the laboratory clock

The 390.56 ms pause prompted one diagnostic repeat at 650 ms.
Use the actual off and on settings twice per block. In **this
table only**, A and B retain the lighter clock, C is A with the
observer, D is B with the observer. Six cycles of ABDC, BCAD,
CDBA and DACB. No experimental withdrawal. One pilot excluded.
In 96 fresh processes all 768 private and all public checks held.
Every enabled option produced the film. No additional throttle
periods. Retain the same units, pair definitions and intervals.

| Delay | Arm | GIFs | Both | Large | Crown | Total | CPU | Defer p95 | Late | Reply p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 650 | A | 0 | 1322 | 1295 | 1050 | 2224 | 2143 | 67.07 | 32 | 1917 |
| 650 | B | 24 | 1475 | 1345 | 1291 | 2596 | 2831 | 15.70 | 21 | 2513 |
| 650 | C | 0 | 1547 | 1540 | 1343 | 2493 | 2642 | 30.69 | 31 | 3343 |
| 650 | D | 24 | 1517 | 1502 | 1348 | 2836 | 3154 | 35.20 | 47 | 2591 |

| Delay | Pair | Both Δ | Both paired | Crown Δ | Defer Δ p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 650 | B − A | +153 [−104, +306] | +93 [+10, +180] | +242 [−30, +501] | −51.38 [−103.95, +15.78] |
| 650 | D − C | −29 [−197, +149] | −80 [−229, +173] | +6 [−167, +284] | +4.51 [−17.03, +60.95] |
| 650 | C − A | +225 [+35, +439] | +277 [−10, +417] | +293 [+5, +458] | −36.38 [−86.52, +22.27] |
| 650 | D − B | +42 [−112, +302] | +169 [−100, +473] | +57 [−190, +275] | +19.50 [−21.88, +66.72] |

The large B defer tail **did not recur**. Without added marks B
was slower on both new receipts taken together in 18 pairs and
on total service in 20. The paired median CPU difference was
+613 ms [+433, +855]. The additional observer changed the
static control median through both receipts by +225 ms and
moved both defer tails. Both directions of the effect of motion
on defer p95 are compatible with the measured variation.

C and D use the bounded cross-thread timeline and Linux sampler,
plus numeric spans for selector calls, thread starts, the palette,
quantization and GIF writing. The first interaction's target and
the known 650 ms offset place all stamps relative to the first
worker. All 53,984 observed due times fit the bounds computed
independently from the lighter fields. The pooled p95s were
3.98 / 4.79 / 5.64 / 5.51 ms in A / B / C / D. The corresponding
worst single wakes were 223.36 / 121.90 / 126.63 / 196.44 ms.
Examine the 346 C and D wakes above 15 ms and 78 entries at
or above 10 ms. For each phase count a strict majority of
the delay covered by its union of spans. Categories overlap.

| Phase | C wakes | D wakes | C entries | D entries |
| --- | ---: | ---: | ---: | ---: |
| All examined | 153 | 193 | 31 | 47 |
| Thread start | 16 | 23 | 23 | 32 |
| Selector | 113 | 145 | 3 | 5 |
| Generation zero collection | 19 | 18 | 0 | 0 |
| Key calculation | 32 | 50 | 28 | 37 |
| Raster | 111 | 126 | 12 | 12 |
| Entire opening worker | 0 | 45 | 0 | 19 |
| GIF encode within that worker | 0 | 17 | 0 | 6 |
| Palette / quantization / GIF write | 0 | 5 / 3 / 5 | 0 | 2 / 0 / 3 |
| SQL commit | 7 | 4 | 0 | 0 |

All eight marked wakes over 100 ms lay **outside** opening work.
Seven overlapped a raster for most of the delay. The other one
included 104.8 ms in thread starts. No generation one or two
collection overlapped these 424 delays. Three examples illustrate
the limits of a single explanation.

* In C block 18 the eighth callback entered 148.26 ms late.
  Thread starts covered 119.7 ms. One start took 74.66 ms but
  used only 1.89 ms of thread CPU on the loop. A concurrent key
  calculation spanned the entire wait.
* In D block 8 the first two callbacks entered 107.91 and
  100.88 ms late. The film worker ended at 458.13 ms and the
  next painter started at 912.90 ms. Between wakes at 649.57
  and 725.06 ms the loop used 53.17 ms of its own CPU, with
  both public offers inside that interval. Neither the GIF
  nor a collection covers these two waits.
* In D block 18 the 196.44 ms wake occurred during the restored
  **still**. One selector call covered 196.30 ms but used only
  0.10 ms of loop CPU. Linux recorded 114.31 ms more main-thread
  scheduler wait between samples starting 64.37 ms before and
  8.94 ms after the late interval. These are non-atomic counters.
  Selector wall time includes delays returning to Python.

Static demand alone can exhibit such pauses. The observations do
not establish which part of the unmarked earlier event was waiting
on the interpreter or descheduled. They do show why the motion
decision needs both deadline tests and competing demand on the
target host.

## Integrity and ownership

There is one biological writer. SQLite is the durable record.
The loop publishes committed bodies and small mirrors of the active
windows, clock, years, route and receipt. The per-guild timeline
serialises accepted observations and inputs, including the due hour
before a new contribution. A signal while disconnected cannot extend
observed time. A new anchor starts with zero credit. A private read
looks at display decay without accepting a boundary. A less visible
channel, a missed Discord event or an unavailable server is never
evidence of a real hour of silence.

### Order and lifetime of owners

* The scheduler takes the tick lock, then enters a guild's timeline.
  Input and voice admission can start at the timeline. The ordinary
  step takes message and guild DB for the final write. Succession
  takes message, rebirth, then guild DB. A contribution or clock
  checkpoint needs only the applicable timeline and guild DB.
  No path holds a later one while asking for an earlier one.
* Initialisation, maintenance of the shared handle and its final
  checkpoint take the separate shared DB lock outside the guild
  locks. A cold guild opening takes its own DB lock before publishing
  its own handle. It can reuse the immutable startup verdict but
  cannot use the shared connection as an additional writer.
  Closing first detaches the path, then drains open **and opening**
  guild handles. The shared checkpoint follows that drain.
  The final close and checkpoint are shutdown work on the loop.
  They are outside ordinary service timing.
* Presentation takes the destination lane then a delivery slot.
  The lane orders an external call already in flight with a later
  edit or rebind. A route update takes message then guild DB.
  Neither external I/O nor a portrait holds a biological lock.
  A rebind takes the previous target from inside the lane after any
  confirmation. Deleting the old post is best effort. A new action
  can occur while Discord is handling the previous one.
* After submission [`_finish_write`](../bot.py) keeps awaiting the
  actual executor future under the caller's lock, even on repeated
  cancellation. It raises a write failure or returns cancellation
  as a pending action. Success publishes **before** propagation.
  A detached commissioned write cannot advance the clock, tissue,
  annual fold or generation in memory. An aborted handoff cannot
  prove eligibility for an animation. Resume uses the durable state.
  The earlier calculation also owns its timeline until it stops.
  At that earlier boundary a cancelled proposal is thrown away.
  It never enters the database. A new valid pulse can retry it.
* A viewer owns a wait. The admitted task owns an image key, and
  after submission the executor owns the work. [`RenderCache`](../flow.py)
  shares waits under a shield. Closing admission withdraws observers
  and prevents a queued callable entering its painter. After submission
  only physical completion returns the worker and admission permits.
  A late failure is observed. Private reading permits use the same
  physical boundary. During final process teardown, cancellation of
  all tasks cannot itself cancel the worker's completion witness.
* The FIFO holds guild ordinals only. A second request for an active
  guild or a full queue sets one dirty bit per guild. Failed admission
  closes the unused coroutine. A departed worker can no longer be the
  last apparent owner of pending work. A later refill can resume even
  a completely full FIFO. Shutdown stops new work. It has a finite
  drain budget and reports an incomplete shutdown. No native call is
  promised preemptible.

### Capacity contract

| Resource | Bound | Outside the bound |
| --- | ---: | --- |
| Actual simultaneous paintings | 2 | A stopped viewer can still leave one occupied |
| Admitted distinct jobs | 8 | More callers may wait for admission |
| Active public deliveries | 3 | Operations on one destination are serial |
| Public descriptions | 3, independent of private reads | Counts abandoned reads until their workers finish |
| FIFO | 64 guilds | Dirty and retry state scale with installed guilds |
| Private reading workers | 8 | Acknowledgement precedes waiting for one |
| Finished PNG cache | 32 entries, 8 MiB total, 1 MiB each, 900 s | Ordinary process memory and the producing job |
| Optional animation | 1, **inside** both image limits | No animated cache, no optional backlog |
| Frozen readings | 32 weak witnesses | One fact pair per entry, never a graph |
| Overlapping large analysis | One weak set with at most two members | Only active painters keep the anatomy alive |
| Committed text offsets | At most 1,024 block locations per indexed body | Current guild records and one transient read and write still scale with body size |

The two-painter limit applies to the shared presentation path.
[The mandated historical portrait](../storage.py) is part of the
succession transaction with separate ownership. Do not infer a process
RSS ceiling from the PNG allowance. Every connected guild also has
potential demand for a database handle, file descriptors, active
body and history. No new long-lived per-guild raster or observer was
introduced.

### Confirmed failures and regressions

Severity here measures the consequence for an offline release
candidate. High means a wrong durable or published state, an invalid
recovery decision or a broken ownership boundary. Medium means
stale delivery, avoidable availability loss or a material cost.
Low refers to text or development workflow. These are engineering
classifications of reproduced behaviour.

| Impact and location | Observed cause and fix | Reproduction and remaining limit |
| --- | --- | --- |
| Medium · `bot.HelpView` and `PlantSnapshotView` | A second component event could index past a help page, overwrite a private reading or reverse retirement order. A private edit owns only its own view. Acknowledge busy, expired or out-of-range events without another turn. Retire after a submitted edit. | [Buttons](../tests/test_lucent_buttons.py) tests both directions, independence, timeout, failure and cancellation. A lost reply can still leave the remote display uncertain. An unconfirmed turn restores the local cursor. |
| High · `bot._expire` and `ledger.prune` | A global memory sweep could cross a queued input or a failed SQL sweep. SQLite rejected the resulting full-price quote as stale. Publish exactly the keys retired by the committed transaction, still under the timeline. Check partial voice credits at the accepted instant. | [Expiry](../tests/test_lucent_expiry.py) covers messages, reactions, UTC regression with and without commit, an interrupted sweep and both sides of the 24-hour boundary for voice. Physical removal still needs a working scheduler and storage. |
| High · `bot.advance_life` | A pulse could carry an old wall time across a pause while waiting for the timeline or UTC expiry. Keep expiry independent and require the original epoch for observation | [Pulse](../tests/test_lucent_pulse.py) checks short and long interruptions at both edges against the state read back from SQLite. Unobserved time remains unknown |
| High · `bot._receive`, `advance_life` and `on_voice_state_update` | Taking one clock reading after the wait could discard eligible time. Dating a room change at the front of the queue could count the wait. Pair both clocks at receipt in all three paths | [Pulse](../tests/test_lucent_pulse.py) waits behind an actual timeline owner, then checks the observation, water, room ledger and next pulse. Receipt is still a local instant. The gateway may already have delayed the event |
| High · `bot._store_tick` and `_store_rebirth` | A handle could disappear between preparation and write. The in-memory hour or successor could then pass the last durable state. Fail closed on detach | [Publication](../tests/test_lucent_publication.py) detaches during preparation. Restart still requires the correct volume |
| High · `bot._finish_write` and `_read_portrait` | Wrapping offloaded work in another task exposed the owner to the final all-task sweep. Use shielded executor futures and retain locks, publication and permits through actual completion | [Teardown](../tests/test_lucent_teardown.py) holds work across cancellation. A stalled native call can still exhaust the shutdown budget |
| High · `bot._step` | Cancellation released the timeline before the old calculation had stopped. Hold the timeline through preparation, discard a cancelled proposal before writing | [Teardown](../tests/test_lucent_teardown.py) checks a paused worker, free DB lock, separate re-open, no edit and a single successful retry. Another pulse must still pass the ordinary clock rules |
| High · `bot._open_storage`, `_connect`, `_close_storage` and `Storage.fork` | Failed verification, startup or late fork could leak or partly publish a handle. A closing process could miss an opening handle. Stage startup, close failed construction, wait for real opens and reclamation | [Connections](../tests/test_lucent_connections.py) checks handles and checkpoint order. Filesystem failures must still be acted on |
| High · installed open and cold `Storage` | A missing path was eligible for SQLite creation. Require the existing commissioned store on installed restart and on each cold fork | [Volume](../tests/test_lucent_mount.py) includes an explicitly fresh empty installation. A human must still identify the right backup and volume |
| High · `backup.verify` and `backup.backup` | An empty reservation could pass a structural check. A misplaced copy could share an active file family. Verify evidence of an actual store and separate source, output and sidecars | [Backup](../tests/test_lucent_backup.py) includes failed exclusive creation. A usable rollback also needs the right application and binding |
| High · `flow.RenderCache` | A cancelled task could miss its own `finally` before first entry, or return capacity while native work remained. Separate task completion, real submission and retirement | [Dispatch](../tests/test_lucent_dispatch.py) covers both workers busy, eight admissions, withdrawal and failed submission. A running paint must still finish |
| High · `bot._send_current` | After three withdrawals the free lanes could submit a fourth public description before any of the first three had returned. Limit the actual work independently of the waiter and refuse new optional openings at saturation | [Handoff](../tests/test_lucent_handoff.py) holds all public and private places, checks submissions and verifies one final delivery. A slow worker can still delay the next draft |
| Medium · `flow.Outbox` | Failed task creation or departure before entry could strand queued work. Return ownership or resume the remaining FIFO on exit and refill | [Dispatch](../tests/test_lucent_dispatch.py) forces refusal even with the FIFO full. A closed loop is terminal |
| High · `bot._begin_post` and `_superseded` | Water, a new observation session or deletion could invalidate a prepared frame during the intent write. Recheck the state at the last local boundary. Retract only our known unsent create marker | [Handoff](../tests/test_lucent_handoff.py) forces a change through creation and edit. An attempted POST with a lost reply remains uncertain |
| Medium · `bot._pause`, `_project` and `_publish` | Old queued or active work could cross a pause. A resumed reconciliation could also precede the final observed commit. Withdraw the old session and request the committed successor without replaying motion. Require a live commissioned epoch even for direct refresh after a channel confirmation | [Handoff](../tests/test_lucent_handoff.py) covers queue, lane, raster, intent, final hour, first binding and rebind. No local action recalls an already submitted request |
| Medium · `bot.plant`, `_publish` and gateway repair | A delayed private viewer could reanchor a newer destination. Concurrent viewers could move it twice. Compare the original epoch and post under the lane, and retain deletion evidence across a pause | [Anchor](../tests/test_lucent_anchor.py) waits at defer and follow-up. Unavailable history can still require manual inspection |
| Medium · `history.check_origin` | Verification accumulated whole predecessor graphs. Retain the adjacent evidence and small life summaries while still checking every edge | [History](../tests/test_lucent_history.py) includes a missing middle event and seven retired bodies. Total reading work still grows with the archive |
| Medium · `flow.fingerprint` | Pillow's reported codec did not identify the actual Python zlib used by the new RGB writers. Record the runtime which actually encodes grown and annual images | [PNG version](../tests/test_lucent_png.py) checks the selected edition. Other hosts still require replay |
| Low · `presentation` and `voice` | A single day could take the plural ending. Use the same inflection on the face, instruments, passenger and lifetime. Keep one-year phrasing and help consistent | [Age](../tests/test_lucent_age.py) covers one and many. Real client typography remains open |
| Low · `presentation._epiphyte_field` | The age of a dead guest kept increasing because the host advances its clock. State death and recorded time since settlement on the private panel | [The 45 and 117 step cases](../tests/test_lucent_age.py) separate it from a dead host carrying a living guest. No date of death can be reconstructed |
| Medium · `bot.ConfirmGerminationView.confirm`, `epiphyte_channel`, `set_channel` and `_binding_display` | The first private answer could await SQL. A lost result or cancellation after commit could strand the public display, including behind the previous route's retry. Acknowledge before storage, allow only one submission per dialog and recover a committed display through the ordinary lane. Retire a retry only on a committed change and recheck the channel after old post cleanup | [Binding](../tests/test_lucent_notice.py) forces both sides of the commit, an old 900 s retry, concurrent presses and two moves. A previously delivered stale post can still require manual cleanup |

### Forced overlaps

These are source-level cases with explicit gates or clocks. The
stress and timing populations add variety, but the correctness
argument must still hold with this specific ordering.

| Earlier work | Concurrent change | Required outcome and local evidence |
| --- | --- | --- |
| Observed tick | Water arrives at a held commit | [Lanes](../tests/test_lucent_lanes.py) orders the contribution once behind the due step |
| Active hour | Private cache hit, miss or failure | [Clearwater flow](../tests/test_clearwater_flow.py) calls the real private callback. The snapshot cannot grow, commit or water the plant |
| Calculating an opening | New observation or a change to the appearance | [Vesper races](../tests/test_vesper_races.py) rejects superseded evidence before the edit and still allows current work |
| SQL commit | Cancel the waiting task, including the final sweep | [Teardown](../tests/test_lucent_teardown.py) and [input](../tests/test_clearwater.py) keep the owner and publish once on success |
| Portrait of the dying generation | Commit the successor | [Lanes](../tests/test_lucent_lanes.py) lets the generation cross while the old painter is busy |
| Held painting | Rebind the destination | [Vesper races](../tests/test_vesper_races.py) keeps the late worker from claiming the new route |
| Displayed animation | Reanchor after a private snapshot | [Passive view](../tests/test_vesper_passive.py) can bring back a still and cannot start another opening |
| Deleted message | Recovery and re-availability | [Recovery](../tests/test_vesper_recovery.py) requires a single confirmed still. [Anchor](../tests/test_lucent_anchor.py) covers deferred deletion |
| Edit started | Missing, wrong or unconfirmed response | [Recovery](../tests/test_vesper_recovery.py) and [flow](../tests/test_clearwater_flow.py) keep the receipt uncertain until the right attachment and panel are verified |
| Shared in-flight picture | Evict a warm neighbour | [Lanes](../tests/test_lucent_lanes.py) preserves the admitted job through eviction |
| Delivery worker | Cancel before entry or refuse a replacement | [Dispatch](../tests/test_lucent_dispatch.py) recovers the queue or returns the dirty bit |
| Native work | Close or cancel the process's tasks | [Dispatch](../tests/test_lucent_dispatch.py), [connections](../tests/test_lucent_connections.py) and [teardown](../tests/test_lucent_teardown.py) keep the real owner accountable |
| Scheduled delivery | Pause and reconnect before or after commit | [Handoff](../tests/test_lucent_handoff.py) invalidates unsent work and repairs at the current revision |

### What the checks did and did not reveal

An already accepted receipt can survive expiration of the byte
cache. Conversely a cached picture cannot confirm a missing post.
A new edit may be retried on its known target. An uncertain create
requires reconciliation. [Clearwater](CLEARWATER.md) explains the
unique recent-message check and when a human must inspect the channel.
No code infers a successful upload from an HTTP status alone or
infers equality of remote file bytes from a filename. Verifying
Discord ownership and the attachment metadata still relies on the
single-author contract.

The existing [clock and identity tests](../tests/test_clearwater.py)
cover repeated Ready, unavailable guilds, silence, restarts, invalid
steps, interrupted input, scoped pseudonyms, domain separation,
incomplete commissioning, duplicate events, expiry and caps. The
durable scope stays the same. A pseudonym is still personal data.
There is no new message content, input identity, replay channel or
person-level diagnostic. The development lab deals in artificial
specimens, ordinal positions and checks of synthetic data. The live
operator still needs identifiers for the affected destination and
has to protect logs, sidecars and backups accordingly.

A missing period of observation remains missing. A legitimate
repeated save of the same accepted state is idempotent. A dead-wait
counter with living tissue is already invalid. These did not call for
new laws. Nor did a short overlap between the completion of a future
and the executor releasing its work item establish a leak. Their
different outcomes are important when interpreting stress traces.

The container context and default user are covered by
[configuration checks](../tests/test_lucent_container.py). Local
rehearsals use real SQLite and controlled local endpoints. No
offline test proves a live channel's permissions, mobile rendering,
rate limits, the operator's disk behaviour, crash-safe physical
storage or indefinite memory stability. The only approved subject
here is the present growth model. Carrying capacity, ecological
interaction and a new biological clock would invalidate these
comparisons and require a separate mandate.

### Hygiene and reproducibility

* [The formatting commit](https://github.com/timur-manjosov/epiphyte/commit/4af2b2e937399bb82118e747a31aee241edeb693)
  precedes semantic edits. Of 131 original Python sources, 29
  changed. I compared their parsed syntax trees including type
  comments, ignoring positions and the line numbers of existing
  type-ignore markers. All matched. The remaining files matched
  literally. The pre-existing line-length exception keeps the
  author's sentence pools legible. The format check includes them.
* [The configuration](../pyproject.toml) lists the root modules,
  `aureole`, `jadeweave`, `vesper`, `bench`, `scripts` and `lab`.
  Use `python -m mypy` without a positional directory. The old
  configured invocation passed for 62 sources. The added coverage
  includes every production module and every laboratory and review
  program. No new type-check waiver was needed.
* Why `mypy .` is still a different and failing experiment matters.
  Direct scripts import `jadeweave_study` from their own directory.
  Several tests import `scripts.jadeweave_study` through the project
  namespace. A recursive discovery pass gives the same source two
  names. Explicit package bases alone did not repair those imports.
  In a disposable Vesper copy with test discovery normalised to the
  flat spelling, strict checking exposed 1,151 issues in 55 existing
  test modules. Converting those tests to a new package or weakening
  rules to hide their untyped helpers would be disproportionate.
  Ruff and pytest still cover the tests.
* The supported deployment line remains Python 3.11 with the pinned
  requirements. The single deprecation warning comes from
  `discord/player.py` importing `audioop` at line 30 of discord.py
  2.7.1. Its PCM volume path uses `audioop.mul`. Epiphyte consumes
  gateway voice-state events. It plays and records no audio. The
  warning remains visible. Python 3.13 removed this standard-library
  module. A future interpreter transition needs a separate dependency
  and replay check.

## Regression ledger

The starting point is the 1,840 passing Vesper cases. No archive or
expected historical digest was regenerated to pass a new test. For
the original contracts compare the tests on the merge, the
format-only change `4af2b2e` and the following semantic edits. New
tests are in `tests/test_lucent_*.py`, with extra controls alongside
the cases they complement. This ledger covers *all*
pre-existing test modules with semantic edits. Some tests have
new names because they now distinguish current from historical
reproduction.

| Existing test module | Earlier expectation | Current expectation and reason |
| --- | --- | --- |
| [Bot confirmation](../tests/test_bot.py) | A single `response.edit_message` carried both the first acknowledgement and the result of a potentially slow commit | Require exactly one `response.defer()` on the component, then exactly one `edit_original_response` on that private message. Verify removal of the controls, the installed founder, the competing dialog's result and one public post. [Binding](../tests/test_lucent_notice.py) also checks the ordering at the transaction boundary, cancellation after commit, a lost reply and two overlapping moves. |
| [Bot help](../tests/test_bot.py) | “for a minute and a half after the last keystroke” | “for a minute and a half after the last typing signal I receive”. The English reference now describes the actual input, as required for factual, comprehensible text and privacy. Keep the 89 s and 91 s tests, add the inclusive 90 s case and [a real event callback](../tests/test_lucent_help.py). No keystroke observation, new permission or change to wind. |
| [Aureole delivery](../tests/test_aureole_delivery.py) | `aureole/1` with four quarters and `rings/1` without a runtime | The new camera, material and writer use `aureole/2`. All four keys must be disjoint from the previous series. The new section uses `rings/2` and its writer runtime, never the quarter. |
| [Portrait contract](../tests/test_jadeweave_contract.py) | Seed and section both retain their prior receipts. Expect “glow” in the flowering control. | Preserve the seed receipt. Reconstruct the changed section and grown keys field by field and explicitly reject equality with the old domains. Require “Fine veins shine” and “The plant bears flowers.” Test real nectar light separately on the same nine-cup control. |
| [Persistence](../tests/test_persistence.py) | `render_rings` draws the historical golden pixels | `render_rings_legacy` now draws them. Keep the old image hash verbatim. |
| [Annual anatomy](../tests/test_rings.py) | The scar band has the exact Nord dead wood colour | Keep that exact assertion on the historical renderer. The current band is cool silver, sampled with red below green below blue. The new section suite also checks scar placement and intensity. |
| [Alt text](../tests/test_alt_text.py) | “one of them grey from drought” | “One silver ring marks wood lost to drought.” Also require “The other ring is jade.” Orientation, count and the drought fact are retained. |
| [Annual voice](../tests/test_vesper_voice.py) | “I keep no memory” in the one-year example | The inherited register now yields “A fine thread of light runs along the outer edge of my wood.” Check exact selection *and* equality with `ring_passage`. The seed note and shared milestone are still required. |
| [Review](../tests/test_aureole_review.py) | One full paste per deposit, identical tiles across 1.4 and 1.5, `aureole/1` and `study/vellum-1` | Count six actual deposits and five transmitting leaves. Pair every strip mask, origin and paste. Check fewer blended pixels. Verify each ordered sequence against its own unseparated control and retain the Lumenflow replay and same deposit count. Test `aureole/2` and the changed unkeyed diagnostic studies `study/vellum-2` and `study/undertow-2`. |
| [Scatter](../tests/test_aureole_scene.py) | Four observed small resizes at two sizes | Six at three sizes with the same area limit. Add 456 × 570 and retain 408 × 510 and full size. |
| [Pool](../tests/test_aureole_water.py) | Fixed 92-row band beginning at 508 | Test the same four fractional slices on **both** 92 and 82 rows with the same intensity ordering. Check current precomputed gains for the active height, and edge clipping for 82, 92, 110 and 124 rows. |
| [Motion geometry](../tests/test_vesper_motion.py) | Four overlaps at `(17, 2, 508)` with width 136 | Keep all four and add all four at `(19, 0, 518)`. Width is eight cells of the actual camera in both cases. |
| [Motion media](../tests/test_vesper_media.py) | The pool changes below 508. One cup is hidden, the second is below the eligibility threshold | Check below **518**. The first is still hidden. The same second body at depth 0.45 now has exactly 12 indexed frames. Decode it and verify every dwell time. A third actual opening at 0.855 has eight frames and must never reach the writer. Keep the minimum of twelve and the 3,600 ms total. |
| [Motion delivery](../tests/test_vesper_delivery.py) | A two-argument observer wraps the encoder | The observer takes and forwards the third argument and verifies it belongs to that guild's actual deadline. Keep the off-loop, event, commit, file and recovery assertions. |
| [Overlapping quarters](../tests/test_aureole_delivery.py) | Refresh an installed public destination while still paused to freeze moisture | Resume after the one-second calendar transition, just before refresh. Zero observed decay. Keep the two distinct images, old blocked painter, shared new result, unchanged body and archive |
| [Passive delivery](../tests/test_vesper_passive.py) | Only guild 3 entered a live session. All 16 were asked to publish | Enter a visible session for each destination. Only guild 3 advances. Keep the 16 initial PNGs, all repeated skips, a real GIF, the static return, cache eviction and restart verification |
| [Wind](../tests/test_wind.py) | Fifty fixed rows above the water at 508 | Preserve that test on the 17/20 grid, as well as the neutral Lumenflow limit. At 19/20 the attachment itself lies inside the old strip. Test every joint, the direct material on black and white, diffuse light, the completed image and its reflection separately. |

The old cameras are explicit **controls**. No legacy live display
setting was introduced. The two alternative rooms in the review
are measurements only. Updating their edition prevents an export
with new leaf tissue from being filed alongside the old study under
the same name. The motion comparison boards carry the current
painter's edition even though the timing and palette recipe keep
their own Vesper version.

### Where the trunk stays still

The full run on `325c67e` had one failure and 2,394 passes. A gust
changed the old fifty-row strip in the wind fixture. The 2,754 nodes
in the two paintings still follow exactly the same geometry. For
seed 4242, height 500 at the attachment maps to 427 on the earlier
grid and **475** today, just 43 pixels from the waterline. The
highest node shifts by four source pixels, the root by zero.
With the earlier camera the Vesper exposure changes through row
434 and the new material through 430, both inside the old bound.
The new camera changes the complete image through row 477. It
changes 25 pixels within that fifty-row strip by at most four
channel levels.

The direct image before diffusion, on black and on white, has its
last change at 469. From 470 to the surface the final image changes
19 pixels by at most **two** levels and the last 40 rows stay
exactly fixed. The new test checks that bound on black and on the
finished PNG. The water still reflects the moving crown. No
production pixels changed to resolve this failure.

### A flower in shadow

The 2,262-node control at step 339 has sixteen tips and one
actual bloom at 2,250. Its signal is completely covered in the
motion plate. I compared the real PNG with a diagnostic exposure
on the same body with only the flower selector suppressed. Just
62 of 288,000 RGB pixels change, including the reflection. The
largest channel difference is 14 out of 255. This is evidence of
some material and no surviving motion source. The old “A flower
glows at its centre.” promises more than the selection rule knows.
The [description](../presentation.py) now states “The plant bears
one flower.” or “The plant bears flowers.” Only the actual number
of selected tips can trigger either change. No sentence is added
for an empty selection. The [paired comparator](../lab/comparison.py)
also checks that the clip retains the exact introduction and carries
the precise corrected suffix. The [two optical cases](../tests/test_lucent_cup_text.py)
distinguish this plant from the flowering body with nine selected
cups and measurable light. No extra paint is required to describe
either one.

## Passage from Nord

Use the [stopped-service instructions](../DEPLOY.md) for all operations.
The lab creates new artificial sites in private temporary directories.
Nothing in that experiment points at an installed store. A real operator
must inventory the volume, current image, configuration and number of
plants independently. An unknown, empty or unexpectedly small mount
is grounds to stop. Initialising an empty service requires the explicit
fresh installation path. An ordinary installed restart now requires the
existing file and binding. A failed reopen cannot create a substitute.

### Rehearsed population

[The old process](../lab/nord.py) used the complete trusted Python
export of `85070ccca585152af330c7c134cd4a876a70c016`, the historical
`nord/85070cc` renderer and the original Nord storage functions.
It grew tissue with those laws, folded the observed yearly samples
using the old code and created controlled activity and routing fixtures.
The test records the eight SQL table definitions, counts and logical
digests, input recipes, original text hashes, years, old display
parameters and PNG hashes before the new client touches the store.
This is a representative mix. It estimates no real guild's age or
future growth.

| Life | Steps | Host nodes | Tips | Dead tissue | Guest nodes | Year rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eight closed seeds | 0–7 | 1 each | 1 each | 0 | 0 | 11 total |
| Young shoot | 2 | 2 | 1 | 0 | 0 | 1 |
| Dense canopy | 45 | 218 | 16 | 0 | 0 | 2 |
| Flowering | 360 | 1,449 | 14 | 0 | 0 | 2 |
| Recorded years | 2,688 | 11,926 | 13 | 0 | 266 | 2 |
| Scarred | 139 | 524 | 1 | 165 | 0 | 2 |
| Living without tips | 106 | 265 | 0 | 59 | 0 | 2 |
| Old host | 17,520 | 71,472 | 11 | 0 | 8,260 | 3 |
| Dead, two waits | 16 | 4 | 0 | 4 | 0 | 2 |

There were 16 readable lives, 27 annual rows, eight daily totals, a
command-cleanup flag and 528 synthetic records in each of four legacy
identity tables. A closed seed can have recorded time without a
branch. A living host without tips is distinct from a dead one.
The old process read the restored original on a separate volume
before any simulated new activity.

### One cumulative transition

[The call observer](../lab/commission.py) records entries and exits
around the existing functions. It does not duplicate their logic.
Use the normal `clearwater.py` upgrade once. The inventory and
independent extra copy precede that operation. There is no separate
Firstlight production pass.

1. With the writer stopped, verify the expected number and legacy
   state. Keep a verified independent original. Reserve a **new**
   path for the cumulative backup. Read the separate activity key
   through the normal permission and shape checks.
2. `clearwater.upgrade` enters `baseline.capture`. That call owns
   the SQLite backup and its verification **before** the capture
   transaction. `Storage.capture_baseline` writes the eligible
   origins. `baseline.verify` requires a usable database and checks
   the evidence independently.
3. `Storage.commission` invokes `ledger.migrate` and `ledger.verify`.
   All 2,112 conversions must match their per-guild and per-domain
   pseudonyms with every other column unchanged. No raw activity
   identities are in the results. The lab checks the set of 42
   integrity triggers, 16 new clocks and empty initial coverage.
4. Require the committed checkpoint, then `clearwater.verify` on
   reopen, including the binding and ledger. A busy result is a
   hold. Repeating on a fully commissioned site verified it without
   generating another backup at the unused target.
5. [Compare](../lab/preservation.py) every original row and text with
   the still-protected source. Each readable origin has exactly one
   baseline event and one portrait at its actual step and generation.
   The original structure text includes the precise coordinates.
   Check its digest, every parameter, the actual Nord PNG and the
   archived digest, including voice, year rows, observation sample and
   capture time. The baseline is evidence as of capture. Past wind,
   event times and untold lives are not reconstructed.

Partial Firstlight coverage in a three-life fixture retained the one
existing witness and added two. Complete Firstlight coverage retained
all three and added zero. A marker alone, an unsupported step, a
missing event, portrait or parent, an inconsistent origin, an invalid
ledger and a mismatched reference were independent constructed holds.
The new illustration and annual versions do not change the schema.

### Fifteen interrupted writers

[Controlled child exits](../lab/interruption.py) take place only
inside a recognised synthetic cohort. [Reopening](../lab/cuts.py)
verifies both the durable prefix and the continuation. There are three
artificial lives per cut. A reserved file is not proof of a successful
copy. Throughout the cuts the verified independent original remains
available. No trial reuses or overwrites that return point.

| Cut | Observed durable prefix | Safe next action on the rehearsal copy |
| --- | --- | --- |
| Before capture starts | Nord, no cumulative backup | Verify inventory and use a fresh target |
| While copying | Nord, reservation only | Set aside the partial output, start with a new name |
| Immediately after backup | Nord, verified return point | Protect the copy, use another target |
| During first capture | Firstlight schema, zero committed origins | Verify contents before retrying cumulatively |
| Page limit during capture | Same, real `SQLITE_FULL` | Stop for capacity, check storage and originals, retry on a new path |
| Before commissioning | Three origins, no commissioned writer | Verify those witnesses, then retry with a new target |
| During commissioning | Same, no partial identity pass | Verify all three and the old domains before retry |
| Before checkpoint | Three commissioned lives, zero accrued time | Verify with the same key and finish the stopped checkpoint |
| Busy checkpoint | Committed, reader holding the WAL | Keep the complete family together, release the reader, verify and checkpoint |
| Before final verification | Committed, no accepted activation | Reopen and verify, inspect the checkpoint |
| Loading the new writer | Committed, zero accrued time | Reopen, verify and check the population before activation |
| Inside the first due transaction | 3,599 s, no partial hour | Observe the final second exactly once |
| After first due commit | 3,600 s, one complete step | Reopen without adding the step again |
| Inside archival | 3,599 s, prior generation intact | Observe the final second, then check one final portrait and successor |
| After successor commit | 3,600 s, one final portrait | Use the successor and check the generation edge, never repeat succession |

The storage limit is a SQLite page budget on that disposable
connection. The busy case uses a real open read transaction.
An abrupt exit exercises SQLite recovery across a process boundary.
It cannot model controller write caches, media failure or an
incomplete filesystem flush after power loss.

### Quarantine, restoration and the first observed hours

The ordinary acceptance rule is **zero unresolved quarantines**.
Unreadable tissue, a damaged historical portrait, a missing clock
and an inconsistent event were tested separately. Each affected one
of three lives. The checks separated two healthy records, exercised
four refused write paths for the isolated one, advanced the healthy
control by 60 s and left the operator command in a hold state.
Preserve the complete family and the corresponding version.
A fresh seed, improvised chronology, dropped guard or new key is
never recovery.

The main population continued through the offline adapter with
motion disabled, including two reopens, 32 private readings, the
two annual views, two true hours per guild and the real change of
generation. The discontinuities were 266,400 s and 31,968,000 s.
No extra hour was charged for either gap. All three groups of 48
redundant stills were avoided. The restored record had 16 current
lives, 17 historical portraits, 42 annual rows and 20 life events
(16 origins, two tissue losses, one succession and one germination).
The separate old-media experiment presented actual Vesper receipts
after first growth and flowering to the new still-only service.
Both required static recovery with no new animation attempt.

Before activity, the protected original and the corresponding old
code and configuration are the route back. After activity, preserve
the **current** state first. Verify a fresh copy, its binding, history,
clock, contributions and delivery state on a new path. A positively
verified new-store restore was followed by checks with the key
missing, mismatched, too short and incorrectly protected, and with
a damaged copy. Each incorrect combination was rejected. Prefer a
compatible forward recovery. Replacing newer life with an older
snapshot risks irreversible loss and needs an explicit human
decision.

### How long the stopped operations take

For a separate comparison, build a single full-size Nord fixture
with its pinned writer, check the checkpoint and close it. Use a
fresh copy per side in each of 20 process pairs, in ABBA
order. Within a pair both sides use the same newly generated key.
Remove the temporary key files and working copies after comparison. A
separate pilot does not enter the timings. No cold filesystem or
device was simulated.

One process calls the actual cumulative upgrade with the lab's
capture time and call markers on both sides. A repeat on the
commissioned installation must verify without creating another
backup. A second fresh process takes the application's database
startup path. Time the required existing-installation preflight
on Lucent, the shared lock, first worker and the complete read.
Then open one more connection per guild sequentially. Check all
17 handles before and after the normal close. Exclude command
sync, login and any display. Compare the entire schema and each
row in order between the two stopped results, including the
portraits, as well as both historical backups against the source.

Cells give median / p95 / max. The last two columns are changes
in medians and medians of paired changes respectively, with 95%
whole-pair intervals. The upgrade contains the following rows
through the first Clearwater verification. Capture includes backup,
commissioning includes identity conversion and installed start
includes load. Do not sum those rows. Process CPU includes the
outer probe. HWM is the process high water up to the end of the
named step. Only the last two elapsed times include launching
and leaving the interpreter.

| Phase, ms | Vesper | Lucent | Δ of medians | Paired |
| --- | ---: | ---: | ---: | ---: |
| Upgrade | 12045.91 / 14523.99 / 15097.87 | 12362.95 / 16025.21 / 16278.54 | +317.04 [−1728.05, +1547.66] | +465.75 [+144.97, +1545.14] |
| Initial backup | 104.34 / 311.17 / 330.48 | 87.74 / 140.11 / 202.46 | −16.60 [−60.70, +1.12] | −26.95 [−61.17, +8.00] |
| Capture Firstlight | 4764.69 / 6272.58 / 6501.73 | 4967.99 / 6383.43 / 7286.09 | +203.30 [−371.82, +1071.65] | +281.28 [−180.36, +805.78] |
| Verify Firstlight | 2338.42 / 3647.03 / 3699.98 | 2383.39 / 3418.87 / 4149.18 | +44.97 [−353.74, +421.41] | −90.24 [−394.36, +389.55] |
| Commission Clearwater | 2008.58 / 3340.94 / 3606.93 | 2169.77 / 3281.46 / 3447.57 | +161.18 [−337.33, +491.84] | +142.97 [−110.36, +410.44] |
| Convert identities | 30.58 / 65.90 / 80.50 | 34.38 / 88.16 / 196.44 | +3.80 [−9.39, +10.16] | −2.58 [−8.09, +11.78] |
| Checkpoint | 5.64 / 16.80 / 23.52 | 5.24 / 11.21 / 18.65 | −0.40 [−3.15, +0.63] | −0.16 [−1.36, +2.00] |
| Verify Clearwater | 2172.92 / 3346.95 / 3761.35 | 2197.25 / 3463.73 / 3530.65 | +24.33 [−519.61, +878.22] | −63.37 [−320.43, +415.01] |
| Verify on repeat | 2007.43 / 3340.09 / 3350.18 | 2352.44 / 3061.40 / 3558.62 | +345.01 [−372.28, +520.86] | +95.85 [−335.51, +591.63] |
| Installed start | 2349.82 / 3466.15 / 4334.18 | 2234.69 / 3140.32 / 3676.72 | −115.13 [−463.78, +397.39] | −70.77 [−443.25, +138.94] |
| Load within start | 2349.78 / 3466.12 / 4334.10 | 2229.94 / 3134.68 / 3675.25 | −119.85 [−466.09, +395.54] | −73.66 [−444.70, +135.61] |
| 16 connections | 21.91 / 62.51 / 108.97 | 20.95 / 56.74 / 136.48 | −0.95 [−10.02, +7.61] | +0.64 [−3.72, +9.56] |
| Close | 9.13 / 22.27 / 25.21 | 7.36 / 12.40 / 41.32 | −1.77 [−5.69, +1.34] | −2.78 [−7.19, +1.35] |

| Resource | Vesper | Lucent | Δ of medians | Paired |
| --- | ---: | ---: | ---: | ---: |
| Upgrade CPU, ms | 11862.55 / 14307.24 / 14952.53 | 12244.16 / 15890.28 / 16138.44 | +381.61 [−1734.49, +1667.12] | +453.05 [+166.68, +1600.78] |
| Upgrade HWM, MiB | 213.47 / 213.75 / 213.80 | 207.12 / 207.45 / 207.48 | −6.35 [−6.49, −6.18] | −6.43 [−6.53, −6.14] |
| Start CPU, ms | 2344.01 / 3405.59 / 4298.64 | 2230.80 / 3128.74 / 3642.91 | −113.21 [−445.77, +396.74] | −73.00 [−435.71, +130.59] |
| Start HWM, MiB | 197.85 / 198.10 / 198.13 | 192.42 / 192.56 / 192.57 | −5.43 [−5.49, −5.32] | −5.39 [−5.51, −5.35] |
| Both upgrade calls in child, ms | 15116.21 / 18917.30 / 18938.38 | 16761.93 / 19795.04 / 21716.24 | +1645.72 [−1518.50, +2743.32] | +856.90 [+233.66, +2014.95] |
| Second process through exit, ms | 3575.41 / 5027.60 / 5614.05 | 3726.83 / 4976.19 / 5241.96 | +151.41 [−621.22, +773.49] | −169.64 [−525.63, +290.69] |

The extra Lucent preflight took a median of 2.55 ms and at most 8.08 ms.

In all 20 pairs the stopped databases had identical schemas and
all 2,213 rows agreed, including the portraits. The original
backups were 18,046,976 bytes each, with every original row
checked against the source. Both commissioned stores were
36,454,400 bytes. A second call made no second original.

**Budget for some additional upgrade time.** It ran longer in
16 of 20 pairs, with paired median changes of +466 ms elapsed
and +453 ms CPU. The elapsed difference was +811 ms in the
ten pairs starting with Vesper and +235 ms in the ten starting
with Lucent. This is too little evidence to estimate a reliable
order effect. The interval for the difference between group
medians spans zero. No single nested step has a clear adverse
interval. Installed start took less time in twelve pairs with
no clear gain. Both process peaks were lower in every pair,
by paired medians of 6.43 MiB and 5.39 MiB respectively.

The slowest Lucent child covering upgrade and verification took
21.72 s on this setup. Do not set a timeout from that sample.
Allow time on the actual volume for stop, independent backup
and restore, verification, acceptance and a way back.

### Two full system rehearsals

The two migration profiles at `9094660` agreed on the complete
deterministic record, including the cohort, all 15 fault outcomes,
the original reopened under Nord and the newer history restored
under Lucent. The two columns below use different hash seeds,
random seeds and time zones. Both follow the required chronological
upgrade sequence. The profile includes its own old-code launch,
validation, controls, deliberately interrupted writers and cleanup.
Keep these observations separate from the 20 controlled upgrade pairs.

| Scope, seconds elapsed | First | Second |
| --- | ---: | ---: |
| Whole profile | 134.27 | 116.16 |
| Prepare the original under Nord | 17.54 | 15.58 |
| Inventory including the independent safety copy | 0.25 | 0.24 |
| Cumulative upgrade | 14.43 | 8.97 |
| Compare the original with every captured plant | 5.63 | 4.30 |
| Repeat, verify, copy, check and compare | 11.20 | 9.65 |
| Separate restore and reopen under Nord | 3.04 | 2.44 |
| Subsequent operation including current recovery | 50.81 | 45.20 |
| Fault cases on the smaller cohort | 20.16 | 19.21 |
| Additional refusal and quarantine cases | 4.06 | 4.10 |
| Vesper event controls | 5.82 | 4.58 |

The rows describe selected intervals. Their sum excludes work such
as constructing the smaller cohort. The parent reached 476.44 and
510.82 MiB. Its measured CPU time (90.94 and 76.72 s) excludes
the child processes. In both runs the Nord WAL had 18,272,232 bytes
before the successful checkpoint and zero on closure. Original and
rolled-back stores were each 18,046,976 bytes. The commissioned
store occupied 36,454,400 bytes and the forward recovery point
51,585,024 bytes. These are separate files at different instants.
Plan space for coexistence, ordinary growth and working copies.
In particular, preserving the original cannot substitute for
backing up the additional history.

### Memory and disk during a stopped rehearsal

How much of the parent peak coincides with work in another process?
Repeat both migration settings at `eb63a8f`. Start the real laboratory
CLI in a fresh Linux session. Keep the observer outside it. Select
only members of this session and read their `smaps_rollup` and
the lengths and allocated blocks of regular files in this job's
new directory. Count visible device and inode pairs once per
sample and exclude key files. Use the same input and require
the same stable files as in the two runs without this observer.

| Sampled quantity | First | Perturbed |
| --- | ---: | ---: |
| Peak simultaneous RSS, MiB | 526.42 | 533.46 |
| Peak simultaneous PSS, MiB | 513.47 | 520.48 |
| Peak RSS while a helper was visible, MiB | 446.65 | 403.51 |
| Highest total file lengths and allocated blocks, each in MiB | 266.00 | 266.00 |
| Complete samples / attempts | 3,106 / 3,110 | 3,712 / 3,716 |
| Complete samples with a helper | 844 | 959 |
| Median / largest interval between starts, ms | 50.35 / 301.70 | 50.40 / 427.68 |
| Median / largest duration of a scan, ms | 17.69 / 301.66 | 19.98 / 426.62 |

RSS counts shared pages repeatedly. PSS apportions them. The third
row includes the CLI, worker and at least one helper. The larger
peaks in both runs occurred with only two processes visible.
Avoid adding maxima attained at separate times. These readings omit
the separate observer, memory outside the session and part of the
filesystem cache. They cannot establish a cgroup limit.

In both runs the disk peak was 278,921,216 bytes. Only one
complete sample in each run reached that figure. Six databases
accounted for 227,303,424 bytes. Two originals, the commissioned
snapshot, the working file and two later copies coexisted. The
remaining 32,768 bytes of shared memory and 51,585,024 bytes in
another file are consistent with [preparing a separate copy for
the deliberate damage check](../lab/recovery.py). That last copy
belongs to the fault test. The original, live history, backups
and separate restore are real needs. Calculate their overlap on
each volume. The 17.21 MiB synthetic original is a poor estimate
of the space required.

Target interval 50 ms. Sequential reads can miss short helpers,
deleted open files and brief higher peaks. File names can change
during a scan. Keep the raw samples with detected departures and
exclude them only from the simultaneous maxima. Including them
produced the same RSS and disk peaks. The observer itself
used 44.77% and 48.52% of one CPU on average. The migration
worker's elapsed times were 162.09 and 192.71 s with
this observer and 133.66 and 134.38 s in the separate earlier runs. These
are uncontrolled observations. Keep them out of the paired cost
comparison. The private migration archive contains the per-process
readings by depth, file lengths, actual intervals, scan costs and
comparison with the stable records of the original runs.

## Boundaries of the deployment exercise

**The production image is still an operator check.** The local
engine was Docker 29.9.2, rootless with the vfs driver, on x86-64.
Compose was v2.40.3. The image inventory was empty. In particular
there was no `python:3.11-slim`. No image download, package download,
production mount or remote session was attempted. The unmodified
[Dockerfile](../Dockerfile) could not be built offline.

There are three different levels of evidence.

1. The Python rehearsal above uses the locked local interpreter
   with the real storage, migration, renderer and verification code.
   It can establish the semantics of these operations on the tested
   states without crossing a container boundary.
2. The [Compose file](../docker-compose.yml) was resolved against a
   disposable project with a generated local key, a test volume and
   no token. Check the real settings before applying any test
   overrides. A value of zero in the fixture environment file must
   not turn off the service's require-existing rule. The explicit
   volume must not manufacture a missing source directory. Retain
   the 10 s stop budget, SIGTERM, JSON log rotation at three files
   of `10m` each, external read-only key, default-off motion and
   no published ports.
3. For an actual local engine run, construct an isolated substitute
   base from the installed CPython runtime, declared distributions,
   local shared objects and test user files. Check each declared
   version in the dependency layer. Reuse the production copy,
   ownership, working directory and entry command instructions.
   The account already exists here. The service test separately
   overrides the command to keep its entry point offline.
   Containers use no network and the image is always local. Give
   this project its own container names. Run finite one-shot commands
   with restart disabled. Exercise restart separately.

The substitute does **not** exercise resolution or contents of the
actual base tag, package installation from the lock file, the
distribution's group and user creation, its shared-library or
certificate sets, DNS, a Discord login, or a real host's ownership,
limits and filesystem. The private evidence includes the substitute
build instructions and input hashes. Those images must never be
promoted to the rollout image.

The [operator procedure](../DEPLOY.md) starts with identification of
the running image, actual mount, old checkout and old code's reader.
Do not start a copy of the running writer to perform inventory.
Disable automatic restart before a stopped transition. Retain the
source, original backup, matching keys and old executable. Use a
fresh target and prove recovery from the files that would actually
be available after loss. Lost key material, conflicting evidence,
a busy checkpoint, any unexplained extra or missing life or an
inability to stop a writer closes the window.


### Running the instructions

All 29 Bash blocks in the runbook passed `bash -n`. The rehearsal
also executed selected blocks in order from the text, with synthetic
settings, temporary paths and the local images only. Check all 41
allowlisted runtime files against the target tree. Do not equate
syntax checks on the live, build and inventory blocks with having
performed those operations.

| Path | Fixture | Required result, observed |
| --- | --- | --- |
| Stopped copy in the engine | 16 Nord lives | Read, back up, trial, commission, compare, checkpoint, recover into a fresh path, verify before and after the switch |
| Direct Python | Three lives | Stopped transfer and independent readback |
| Fresh engine volume | No lives | Commission, back up, restore and reject repeat initialisation |
| Static service configuration | Motion off, then on | Accept the first and reject the second, without a start |
| Local setup in the README | Empty directory, then existing files | Initialise once and reject the repeat |

In each transfer exercise, attempting to create the key twice
failed without changing the first value. One preliminary run stopped
after 420 s in the **test harness**. The first restore had compared
equal, but the second recovery sequence was incomplete. A full
repeat from a new fixture with a 1,800 s watchdog completed the
combined command in 535.22 s under concurrent load. No service
deadline changed. This measures a long script with repeated
verifications and temporary containers. The 20 paired upgrades
above time the migration itself. Neither figure is a maintenance
window for an unknown host.

### Restart and the difference between requested and effective limits

The local engine rejected the missing bind, invalid key mode,
empty database path, uncommissioned check and wrong count.
On a fresh synthetic Nord population the rollback copy had
18,046,976 bytes. The checkpointed database, independent backup
and separately opened restore each had 36,405,248 bytes. The
semantic checks covered 16 lives and clocks, all 42 write guards
and the four sets of 528 identity references. The ordinary signal
control closed all 17 handles with exit 0. No Discord client
logged in. Database size varies with the fixture and checkpoint
state. Use the logical comparisons as the release condition.

In a second isolated project keep the actual `unless-stopped`
policy. The replacement for the network start opened 16 routes
and one main connection. Request two views per life, still and
wind at 0.7 water, through the real media path. Write only digests
to a private test marker. Notify the parent on the fixture FIFO
and exit with code 47, with no orderly shutdown. The engine
restarted the container exactly once. It opened the same 16 hosts
and two guests. Both starts returned the same full body digest
and ordered digest of 32 PNGs. Each had 24 misses, eight shared
requests, zero cache hits and 5,941,860 cached bytes. The second
turn received a real Docker stop with a ten-second allowance,
closed all 17 handles and exited 0 in a 491 ms stop command.
The post-stop check read all 16 lives. No OOM was reported.
These are functional checks under shared load.

**The engine accepted a limit it could not enforce.** Compose
and inspection both showed four CPUs and 2,147,483,648 bytes.
The rootless engine reported cgroup v2 with driver `none` and
no CPU quota or memory limit support. Both starts saw
`cpu.max = 400000 100000` and `memory.max = 17179869184`.
Process high-water marks were 201.97 and 202.63 MiB. The visible
counters include the other work of the Cloud environment. They
are not measurements of a two-GiB service. Check delegation and
parent constraints on the target, then repeat under the approved
effective limits. The [sizing procedure](../DEPLOY.md) keeps
that hold separate from the restart result.

### One contribution, a concurrent backup and two encoders

Run four isolated cases on copies of the same commissioned
16-table database. Submit a synthetic thread message through
`water_plant`. Only one second is observed. In three cases keep
the route and timeline occupied and hold the real writer at
a known instruction. Start the official backup and two cold
still paintings at a barrier. Independently validate the copy,
then complete eight private plant callbacks on a different
route through the local adapter. All returned one identical
image and description-bearing attachment per call. Seven
requests joined in-flight work. The ordered pair of distinct
earlier PNGs also matched across the three cases.

Hold two more painters on entry to PNG encoding, both physical
slots occupied. There are five cache misses, peak three keys,
two pending encodes, 17 open stores and an unpublished state
at this point. Only the durable case has committed to SQLite.
Intersect the measured backup interval with **both** initial
painting intervals. Report high water at the second hold and
the staging WAL length in bytes, excluding the concurrent
sibling processes from the process RSS sample.

| Writer hold, intervention | Backup and both paints, ms | Peak RSS to hold, MiB | WAL at hold | Concurrent copy | Durable store after reopening |
| --- | ---: | ---: | ---: | --- | --- |
| In transaction after credit, exit 47 | 420.89 | 204.86 | 0 | Previous | Previous |
| After commit before publication, exit 48 | 474.40 | 226.48 | 61,832 | Committed | Committed |
| In transaction after credit, Docker SIGTERM | 351.26 | 208.18 | 0 | Previous | Committed |

A zero-length WAL in the first case coexists with the new replay
entry visible to the writer in the open transaction. The old
state has 2,213 logical rows. The committed state has 2,219.
Derive the six new entries independently in author presence,
contribution, coverage, daily activity, replay and thread
activity. Only the observation row and plant water and time
change among existing rows. Compare the schema and every row,
including row IDs, with a second restore of each backup. A
fourth container opens the durable copy and presents the same
message. The duplicate is ignored. The three committed stores
agree throughout. None of these probes contacted a gateway.

In the signal case the test releases the writer and the two
painters when the service reaches its shutdown path. Both
encoders physically finished, the new state was published,
all stores closed and the checkpoint was clean. From internal
shutdown entry to the final process sample took 90.75 ms.
The Docker stop operation took 2.269 s with a 10 s allowance.
This is one deliberately synchronised overlap. It does not
test a permanently blocked disk or predict the operator's
actual stop time. Keep real wall-clock supervision.

## A botanical laboratory outside the client

A reference case should outlive the version that made its image.
This means distinguishing the origin of a plant, its actual
biography, the camera, the words and the system under load. A
moisture change on a fixed crown is a useful optical control.
It cannot serve as evidence of drought in a life. A synthetic
annual reading on a day-old specimen checks a boundary of the
instrument. It never writes an event or grants an opening.

There is one operator entry point, [lucent_lab.py](../scripts/lucent_lab.py).
Use [the laboratory guide](LAB.md) for all profiles, bounds, local
Git exports, exit codes, clean replay and artifact interpretation.
No laboratory modules run on the Discord path. The tools use
trusted code, synthetic rooms, local adapters and private temporary
work. The worker starts with an explicit environment, selects a single
revision of the application, checks its imports and checks the edition
again on exit. Inputs include neither real installation data nor an
application token. The socket guard is a check against accidental
network use. It cannot protect against untrusted code.

### Anatomy of a comparison

| Question | Evidence | Failure to investigate |
| --- | --- | --- |
| Same start and driver? | Recipe, input moisture, branch or line, synthetic clock, pauses, wind, voice, ring entries and phase | A trial name alone does not establish equality |
| Same organism? | Full canonical state and original binary body digests, genotype, tips and statistics, guest and seat, observed clock and journal where applicable | A single moved point, relabelled birth, missed scar, invented hour or changed succession |
| Same inherited references? | Historical media controls on the actual body | A historical byte difference remains a regression under a new current camera |
| Identifiable new view? | Projection, runtime, content, key and decoded pixels. A clip also gives all frame digests and delays | A picture changed under an unchanged key or an unexplained edition |
| Same language? | Entire UTF-8 readings and alt text checked against the narrow changes in this edition | Loss of a milestone, changed opening preface or changed ordinary cadence |
| Same cost? | Separate observations and paired runners with raw blocks | A future load study should remeasure on one machine before attributing a regression to code |

[Specimens](../lab/specimens.py) reuse the actual case libraries.
[Life histories](../lab/lifetimes.py) drive normal accepted water,
reactions and shared room time, minute pulses and post-commit
renderings. [Lineages and geometry](../lab/genetics.py) use the
same biological functions, including germination, inherited
alleles, mutation, growth and irreversible loss. In addition
to fixed splits, a seed-dependent internal split and JSON
round-trip must give the same result at each constant-input
phase boundary. The 512 corners and 128 stratified genotypes
cover extrema and every marginal level. Twelve real parent-child
pairs, nine edits and 1,152 one-axis coordinates specifically
test inheritance and independence. None infer the frequency of
any trait across all 63-bit seeds.

[Stress](../lab/stress.py) starts ten bounded workloads separately.
[Passage](../lab/passage.py) uses the historical writers and the
same operator path as the stopped rehearsal. In all profiles
[comparison](../lab/comparison.py) assigns findings by contract,
[validation](../lab/validation.py) checks associations and
[records](../lab/records.py) checks the finite package on readback.
In particular the manifest binds a stable reference and an inventory
of variable observations separately. A reader must keep the original
reference independently. Different timings and process time zones
can coexist with an identical fixed reference.
A new Git commit changes the reference even for a prose edit.

Keep the command results in chronological order. Name the failing
case and inspect its row in `matrix.csv` before looking at a board.
The arm, edition, source hashes and path into `evidence.json` let
a second reader go back to the same point without a bot account.
`unexpected` and `review` both hold a comparison. The check command
verifies the package that is present. To test reproducibility, run
the experiment again and compare with the separately held reference.

### Checking the actual annual inverse

The [radial study](../lab/radial.py) also reads the historical
240-vertex contour for each of the 640 seeds. It checks every directed
edge, including the last to the first, against a positive turn of
$2\pi/240$ to $10^{-12}$ radians. The digest covers the contour
before rasterization. Compare the archived domain independently.

For the new sampler independently enumerate the reflected grid.
Read back every included Pillow cell in order. Verify shared radii,
the angular branch cut, the quadrant choice at the pith and the
presence of every cell with an in-range vertex. Hash each box as
four big-endian unsigned 32-bit integers followed by the eight
big-endian binary64 sample coordinates.

For a bilinear radius $R$ on one box centered in pith-relative
coordinates, $Q=x R_x + y R_y$ is itself bilinear. For each
noncentral corner, measure the dimensionless ratio $Q_i/R_i$.
At the pith both values vanish. With the nonnegative bilinear
weights $w_i$ the ratio anywhere else satisfies

$$
\frac{Q}{R}=\sum_{i:R_i>0}\frac{w_i R_i}{R}\frac{Q_i}{R_i}.
$$

The weights of those ratios sum to one. Strictly positive corner
minima therefore certify outward increase throughout each sampled
cell, including the two one-sided derivatives on a shared edge.
This complements the analytical bound. It checks the actual
discrete plan before finite precision resampling. It cannot certify
an individually visible band for every year on a 480 pixel disc.
No synthetic year has to be attributed to a founder to perform
this test.

## Reading the genetic and life trials

### Endpoints, interior levels and history

The exhaustive profile crosses both endpoints of all nine traits
(512 masks). Another 128 founders visit each of the 128 allele
levels once in every column, in separately shuffled order. All
640 seeds are distinct. These designs test extremes and marginal
coverage. They do not enumerate all combinations of intermediate
alleles. The separate one-axis test fixes the eight other genes
and checks a strictly increasing ornament coordinate over 128
levels. Keep the nine synthetic edits apart from the twelve actual
successions in the lineage study.

Each founder has three successive phases with the same four
additional inputs (0.8, 0.5, 0.5, 0.5). Verify full growth against
splitting each phase at a seed-dependent point, serialising,
reading it back and finishing the same phase. Validate both
continuations and check each light source against living tissue.
The following sums count the population at each endpoint.

| Steps in phase | Water | Nodes, min–max | Nodes, total | Dead nodes | Bodies without a live tip |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 45 | 1 | 17–349 | 108,194 | 0 | 0 |
| 6 | 0 | 17–349 | 108,194 | 31,730 | 530 |
| 17 | 0.89 | 17–352 | 109,571 | 31,730 | 530 |

The same 530 remained without tips. In every case the dead
count survived the third phase. This is a fixed, severe water
experiment. No community-level drought rate follows from it.
The 640 genetic and structural records and the full lineage
record matched the Vesper side. The smallest measured gap between
neighbouring halo contours in normalised coordinates was
0.01418108 across the four nested contours.

At the first, wet checkpoint there were 57,864 blades with
positive tile checks, 360,870 material sections and 8,960
intrinsic aerial fibres. Both arms sampled 120,735 arm
positions, counting junctions per arm. The count was equal
within each seed as well. This set does **not** exercise point
removal on the large, closely spaced limbs. The separate
short-chord and silhouette controls matter. Root fitting changed
the root path record used for projection for 572 of the 640 founders,
while the original intrinsic geometry record stayed exact.

The historical ring controls matched at 640 × 240 vertices.
The candidate used 5,095,794 annual mesh cells in total,
7,915–7,989 per founder. The measured normalised radial slopes
at noncentral corners ranged from 0.456034 to 1.284292.
The mesh and the new optical record receive their own 640
expected changes each. In particular, a new annual picture
cannot count as a successful reproduction of the old one.

### What the four lives say

The paired lifecycle run compared the whole time series,
events, final records, annual records and selected views for
each of four independent synthetic communities. Both revisions
used their own shipped code for the plant under observation.
The laboratory drove the same inputs into each.

| Life | Accepted hours | View labels | Journal entries | Observation |
| --- | ---: | ---: | ---: | --- |
| Tide | 2,304 | 11 | 7 | Five days away after hour 912 contribute no growth. A guest arrives at 2,160 |
| Haze | 840 | 12 | 210 | Flowering and seed formation precede tissue loss at 633. No live tip by 666 |
| Fern | 288 | 9 | 110 | A one-day gap and the end of the wet phase leave living, scarred wood |
| Reed | 20 | 9 | 7 | No active tip at 16, death at 17 and a successor at 20 |
| Total | 3,452 | 41 | 334 | One completed generation in these four trials |

Each full history, all 41 biological checkpoints and inputs,
all Nord controls and the historical annual control matched.
The file and the pixels of the nine closed seeds stayed
unchanged. Thirty-one grown portraits and one annual section
changed. The 8 changed word records separate cleanly.

- The three `young` views of Fern, Haze and Tide correct
  “1 days” to “1 day” on front and back. The age is unchanged.
- On both Haze and Tide, `flowering` and `seed-formation` each
  change only the alternative description. The latter label
  names the observation. The description follows the organs
  actually present, including bloom.
- `tide-rings` changes the front and its description.

Two labels can denote the same instant, for instance the first
lost tissue and absence of an active tip on Reed. The laboratory
stops on the first actual succession or at the declared limit.
The 41 labels are neither 41 independent plants nor 41 complete
lives. No statistical lifespan estimate follows from the count.

### How to count the results

The first two runs of each profile at `9094660` used the reference
and perturbed settings described in [the lab guide](LAB.md).
The stable records matched in both runs. Count the following
decisions **once**. A row is a single comparison contract inside
a trial. Different contracts can test the same plant.

| Profile | Equal | Expected change | Observation | Total |
| --- | ---: | ---: | ---: | ---: |
| Smoke | 16 | 5 | 0 | 21 |
| Standard | 96 | 34 | 0 | 130 |
| Exhaustive | 1,281 | 1,280 | 0 | 2,561 |
| Lifecycle | 170 | 40 | 0 | 210 |
| Stress | 0 | 0 | 10 | 10 |
| Migration | 0 | 0 | 1 | 1 |
| Total | 1,563 | 1,359 | 11 | 2,933 |

In particular the ten workloads and one transition are current
observations with independent internal checks. Counting those
eleven as Vesper equivalence would overstate the comparison.
The smoke, standard and full life sets contain 70 appearances
but only 65 distinct input records, 55 distinct biological records
and 62 distinct candidate PNGs. The separate readback compared
inputs, biology and history, decoded the PNGs and all 51 stored
frames per edition in the three standard openings and checked
the original durations against the decoded frames. All three
opening keys, files and displayed sequences changed. All frame durations
were unchanged. Two of their descriptions changed.

### Route pressure with a mostly dormant population

[The crowd test](../lab/crowd.py) starts with one seed about to
open, one prior shoot per group of sixteen, and dry seeds elsewhere.
The two times per condition are seconds from the first session
entry attempt on a prepared store through the initial publications.
Each off/on pair shares an interpreter, off first. The isolated
first growth **follows** this timing. Do not ascribe time
differences here to animation. These are service checks with
a local endpoint and no real rate limits.

| Routes | Off, s | On, s | Peak FIFO | Settled database handles / open descriptors | Stable visits per condition and run |
| ---: | --- | --- | ---: | --- | ---: |
| 16 | 4.75 / 5.27 | 3.79 / 2.69 | 16 | 17 / 41 | 192 |
| 64 | 17.23 / 18.00 | 12.26 / 19.11 | 64 | 65 / 137 | 768 |
| 256 | 43.19 / 52.77 | 45.57 / 56.84 | 64 | 257 / 521 | 3,072 |

The first opportunity got exactly one moving picture with the
option enabled and returned to stillness. Final portrait, clock
and event digests agreed between settings and across restarts.
Each of the twelve combinations included eight lost responses
and eight incomplete acknowledgements on the repair of deleted
messages. All 192 repairs found the replacement again without
a second post. Four starts per combination, three stable visits
per route per start, gave **16,128** no-change visits without
a cache lookup or write. Verification could still read the remote
record. Each of the 48 stops left six descriptors and no database
handles. Route count alone cannot predict workload or safe capacity.
These results include only 16 already grown plants even at 256 routes.

### What remained after the load

At `9094660`, each of the ten stress cases ran in a separate
interpreter. Both passes used the default collector. Measure the live population
during tests, drain sessions, join their workers and then take
another census. Run one manual collection **only** after this
last point in each disposable process. The table gives process
high water, RSS after drain and RSS after that collection. Each
pair reads first run / perturbed run. The last column counts
structures, including guests, still visible to Python's collector
at the middle census.

| Case | Peak, MiB | Drained, MiB | Collected, MiB | Structures at drain |
| --- | ---: | ---: | ---: | ---: |
| 16 routes | 124.34 / 136.21 | 91.96 / 85.30 | 91.96 / 85.30 | 80 / 80 |
| 64 routes | 204.05 / 165.95 | 134.88 / 143.39 | 134.88 / 143.39 | 192 / 192 |
| 256 routes | 308.43 / 307.46 | 167.25 / 258.09 | 167.23 / 214.35 | 512 / 512 |
| 12 observed hours | 221.34 / 206.23 | 116.18 / 146.73 | 109.22 / 118.09 | 17 / 17 |
| Eviction and reopen | 151.73 / 157.04 | 103.88 / 125.56 | 95.96 / 119.91 | 17 / 17 |
| Changing owners | 223.15 / 226.03 | 123.78 / 114.02 | 122.39 / 112.37 | 0 / 0 |
| Third and fourth years | 200.37 / 211.35 | 89.90 / 105.81 | 86.45 / 93.78 | 0 / 0 |
| Six successions | 114.00 / 130.81 | 81.13 / 92.89 | 81.13 / 92.89 | 2 / 2 |
| Private loads | 630.28 / 591.44 | 336.00 / 353.90 | 303.50 / 287.20 | 7 / 7 |
| Events | 289.10 / 287.24 | 229.76 / 227.62 | 190.44 / 183.28 | 37 / 37 |

All twenty had six descriptors, one sampled task, one thread and
one import-time client at both ends. At the final census there
were no structures, no nodes and no reported uncollectable objects.
That does not mean all native pages had returned to the OS. Nor
does a terminal collection establish a bound in a running service.

In each 48-block exposure the weak references recorded the release
of 48 reread hosts, 24 guests, 96 plates and each of their two
observed images, 624 callables and 624 futures. One owner dropped
out per block, two real images completed and all eight readers
received checked results. Cache size reached 8,388,285 bytes and
at most 30 entries. Neither run exceeded two concurrent keys.
Each boundary had four to seven threads, one task, six descriptors
and no store, pending job, outstanding window, dirty route,
queued retry or live fact owner. Natural collection counts from
start through drain were 5,347 / 486 / 38 for the three generations
in each run.

| Boundary RSS, MiB | First | Perturbed |
| --- | ---: | ---: |
| Median of blocks 1–12 | 127.91 | 138.34 |
| 13–24 | 162.86 | 152.50 |
| 25–36 | 180.08 | 176.42 |
| 37–48 | 184.09 | 198.10 |
| Maximum | 193.66 | 209.66 |
| Last | 185.38 | 209.66 |

The second run was still rising. Compare the longer 256-block
probe and its separate allocator and observer controls above.
Short-run RSS growth is real and budgeted. No indefinite plateau
is inferred. A further four blocks alternated hosts of 138,751 and
105,176 nodes, above and below the 131,072-node indexing limit,
again with full reads, cancellation, two paints and eight answers.

Over 471 simulated hours on two routes, each run made 56,520
observations and saw six actual changes of generation. All 930
watched body references and 61,856 witnesses each for callables
and futures released. At the first check in two hours in one run
and nine in the other, a callable and future remained, with
no body. The second check after the handoff cleared each one.
The 26 settled samples per run had three database connections,
13 descriptors, at most 32 cached items and 6,958,631 cached
bytes, up to five threads and one task. No growing set of live
superseded bodies was observed.

### Additional service checks on the same pair of passes

These small runs check behaviour. They do not replace the larger
Vesper comparisons in the budget decision.

- With 16 mixed plants over 720 simulated minutes, both series
  made 168 stills, uploads and edits, 41,785,118 bytes and no
  animation. Median due biology took 202.39 / 198.91 ms, delivery
  3,414.22 / 2,865.27 ms and the full due hour 3,606.58 / 3,035.38 ms.
  Eleven / eight of twelve reached 2.40 s. Keep the small gap
  between the component clocks in each whole measurement. It
  includes checking the pending set and ranged from 0.041 to
  0.278 ms allowing for rounding.
- The initial 16 images took 3,116.18 / 2,834.78 ms. Reopening
  the same projection took 107.38 / 113.50 ms with 16 fetches
  and no drawing. All 48 stable visits in each of four cache
  states still skipped in each pass.
- The nine event exercises included a burst with 16 events, one
  admitted window and one animation attempt. The burst made
  16 PNGs and one GIF with at most three pending keys.
  Also check the separate admission, failure, lost reply,
  cancellation, shutdown and restart paths. An attempted edit
  alone is insufficient to conclude that a platform accepted it.
- In the twelve private cases per run, nine include eight readers.
  Of 72 replies per pass, eight / seven missed 10 ms locally, all
  already late on entry. Five misses were beside dense paintings,
  six during a concurrent tick, three with motion and two large
  stills, one with the two large stills alone. The maximum measured
  callback-to-defer was 1.458 / 0.231 ms. In the first pass with
  readers the two optional jobs were withdrawn, workers finishing
  8.24 / 8.57 ms after their waiters. In the second both made it
  through, with local finishes at 1,813 / 1,782 ms. Their verdicts
  are observations. Neither animation availability nor clock time
  defines the biological or portrait comparison.

### Who still held the bodies

Repeat six of the stress workloads in separate fresh processes.
Match the digest of each functional record first. After all executor
joins and loop shutdowns take a single object census. For each
retired client, follow only its own state table, host, present
passenger and nodes. Compare the union by identity with **all**
tracked objects of the two biological types. Check membership in
both directions. The process-wide import client has an empty state
table and is excluded from the retired count.

| Workload | Retired clients | Structures | Distinct nodes | Weak references live after final collection |
| --- | ---: | ---: | ---: | ---: |
| Sixteen-route day | 1 | 17 | 22,877 | 0 of 18 |
| Event matrix | 7 | 39 | 24,030 | 0 of 46 |
| Alternating paintings | 1 | 0 | 0 | 0 of 1 |
| 256 routes | 2 | 512 | 1,098 | 0 of 514 |
| Private reads | 3 | 7 | 239,203 | 0 of 10 |
| Succession | 1 | 2 | 2 | 0 of 3 |

All 15 retired clients had completed shutdown. Each still had both
a command tree pointing back to the client and a bound sender in
the outbox. Across processes the two inventories matched on all 577
structures and 287,210 nodes. Each retired client had zero open
stores, queued outbox jobs, active paints and cached bytes. Drop
the census and its temporary references, then run one collection
at the end of the diagnostic. All 592 weak references had cleared.
There was one import client, no bodies and no nodes. Descriptor
and thread counts returned to their starting levels. The experiment
identifies collectible cycles. It gives no bound on when the normal
collector will reclaim one, and does not imply the allocator will
return resident pages to the OS.

Check the remaining Pillow objects separately by weak reference.
Each process began with 11. After the last collection there were
13, or 14 on private reads. In these disposable processes only,
clearing the four-phase sky cache released one 480 × 600 RGB
image, two for private reads. The parameterless membrane relief
released one 80 × 72 L raster. Emptying the other three caches
released no further Pillow images. The final count was 11 in all
six. These are end-of-process diagnostics with no adjustment to
the shipping collector, cache limits or client shutdown.

### Sizing across six laboratory runs

The [host table](../DEPLOY.md#host-budget) keeps the confirmation
pair above and adds the largest process peak from all six runs
before reconstruction. Repeat each case in a fresh interpreter
twice per revision. The application is unchanged across these
three revisions. The later two correct diagnostics. Use the same
two execution settings per revision. The table shows the larger
high-water mark within each pair, in MiB. The migration reading
is for the laboratory worker alone.

| Peak RSS | `9094660` | `3e94cbd` | `eb63a8f` |
| --- | ---: | ---: | ---: |
| 16 routes | 136.21 | 137.69 | 150.70 |
| 64 routes | 204.05 | 165.00 | 184.96 |
| 256 routes | 308.43 | 304.62 | 280.25 |
| 12 observed hours | 221.34 | 216.93 | 229.97 |
| 48 blocks of alternating images | 226.03 | 234.72 | 229.63 |
| Private loads | 630.28 | 600.08 | 626.32 |
| Migration worker | 510.82 | 539.93 | 486.81 |

All 60 stress processes ended with a single thread, six file
descriptors and no tracked structures or nodes after collection.
The 256-route settled reading still reached 521 descriptors.
Across the six private load processes, the final RSS after
collection varied from 270.73 to 342.01 MiB. Allocate for both
the working peak and the resident floor. The cost of the system
outside that interpreter remains to be measured at the destination.

These are repetitions of functional tests, some with other work
on the host. Their timing variation is useful for planning. It
cannot distinguish the effect of a revision. The median for a
twelve-hour run varied from 2.349 to 3.607 seconds, with 58 of
72 individual hours at or above 2.40 s. In the heterogeneous
private loads, 33 of 432 local deferrals reached 10 ms and all
33 were late on entry. Use the [paired hours](#sixteen-guilds)
and [peak arrivals](#acknowledgement-under-peak-load) to evaluate
the actual release budgets.

## A closer portrait

The emblem makes the flower a small, almost white point inside a
much broader fan of translucent jade. The seam between leaves can
be as dark as the air. Fine root tips pass the gold boundary.
In the wide composition the water returns very little light, even
directly under the foot. The small distant bodies make the depth
legible without becoming a second foreground. These observations
guided the balance. All the pixels here come from the painters.
The originals remain private. The portrait contains one actual
host and, when present, its own epiphyte.

### One fixed camera

The camera sees the reserve of the **wet** crown. Keep that
reserve for drought, wind, dormancy, bare wood and a change of voice.
Fitting a tight box around today's visible tips would magnify a
thirsty subject and move everything when the first root appeared.
Work in Jadeweave's 480 × 600 coordinates, with two material samples
per linear pixel. The following maps are affine in both axes.

| Item | `aureole/1` | `aureole/2` |
| --- | --- | --- |
| Direct map of a point | `(36 + .85x, 2 + .85y)` | `(12 + .95x, .95y)` |
| Full destination | `(36, 2, 444, 512)` | `(12, 0, 468, 570)` |
| Material cell → world → reflected rows | 40 → 17 → 3 | 40 → 19 → 3 |
| Water origin and return depth | 508, 92 | 518, 82 |
| Orbit centre y | `238 + .038 dy` | `251 + .014 dy` |

Here `dx, dy` are the offsets of the fitted base from
`anatomy.CENTRE`. The horizontal orbit centre follows `.045 dx`,
the pool follows `.76 dx`, both from x = 240. The radius is
`151 + .061 (width + height) / 2`. The grain and inherited irregular
annuli retain their identity. A veil at 88% of the former mask
weight leaves more contrast for the organism. The foil ends at
row 504, on the four-pixel lattice, clear of the pool. Eight
grazing waves keep their own seeded variation.

To separate support from opacity, hold the inherited calibration
view fixed at centre (240, 240) and radius 176. For **551** seeds
all nine parameters, four closed 385-point contours per seed and
the common area of the grain field match Vesper exactly. Only the
12 rows with a recorded calibration picture have a changed RGB
hash in the old gallery table. The other 539 rows carry no such
hash. Test all 551, including those 539, from actual masks.

| Support height | Full weight | Multiply by 0.88 before lighting |
| --- | --- | --- |
| 488 | Original | Matches the new picture |
| 504, pad with zeroes | Matches the original | Matches the new mask and picture |

The sum of 8-bit mask values falls from 259,588,985 to 229,012,814
after rounding. The largest channel difference per 480-pixel
square is 20 to 22 levels, with a median 44,029 positions changed.
This accounts for the colour change on that jig. It does not
factor out scale, placement or water in a free portrait.

On the same projected skeleton the linear increase is 19/17, about
11.76%. The geometric area ratio before clipping and filtering is
361/289. Neither ratio predicts the count of perceived pixels.
I compared five placements on 23 exposures and a second set of
eight treatments on 17 states. Translating the subject upwards
saved the foot at the expense of the space over the crown. A full
20/20 projection with water at 520 placed a long fan about 47
pixels below the line. Even 19/20 with the old fan immersed some
tips by more than 20 pixels. The selected camera gives a young,
rootless body the same scale increase as a crowded or asymmetric
one. It leaves a short quiet gap at the base when voice is absent.

For a base `(x, y)`, with positive spread `s` capable of producing
nonzero opacity, define the following quantities in Jadeweave pixels.

$$
\begin{aligned}
L &= 20(518-1)/19, \qquad M=\min(132,600-y-17),\\
D &= \min(M,L-y),\\
d &= D\,s^{0.86},\\
w &= \min(64,(\min(x,480-x)-14)/1.6)\,s^{0.79}\sqrt{D/M}.
\end{aligned}
$$

The square root makes width respond half as quickly as reach in
relative terms. It keeps short fans from flattening into a shelf.
The old neutral exposure uses the full height and hence `D = M`.
A nonfinite or exhausted active reserve is an error. At zero or
unrepresentable opacity the painter emits no fibres. No special
voice value is needed to choose a camera.

Seven curves leave the foot. Each has one attached lateral.
Their original seeds, order, thickness law and point counts survive.
The longest possible descent is `d`. The lateral starts on its
parent and uses at most 70% of the remaining descent. The first
Bézier handle has vertical component at most a third of that length.
The second is at two thirds. The branch therefore descends without
turning back. The root paths end at or above row 517. This is a
**centreline** bound. It would be an error to assume that transparent
padding, filter support or scattered light must also end there.

### Reflected and emitted light

[Scene](../aureole/scene.py) expands occupied bounds by four
working samples on each side and twenty above and below, rounds
outwards to whole 40-sample cells and clips to the plate. The direct
Hamming filter and [water](../aureole/water.py) see fixed phases.
The material and lit projections integrate 2 × 10 blocks before
bilinear reduction and reversal. The guard contains two dark
samples on this intermediate grid. One sample can put a clipped
kernel and tissue in the same tap. A change of crop by one cell
changes the vertical offset of the reversed patch by exactly three
rows. Its untrimmed bottom can pass the water plane. Paste and
clip, preserving the phase. The entire diffuse field uses the same
line, with `round(518 × 3 / 19) = 82` rows.

Keep the material's own reflection apart from illumination.
Screen the lit material with 40% of the reflected diffuse field,
subtract the plain material and refract that increment. The water
sees neither halo nor atmospheric particles as tissue. A silver
branch can be reflected while emitting no light. Both still and
motion must handle a nonempty overlap between the direct rectangle
and the reflected band. The crop oracle compares the complete
exposure with the cropped rendering, including this overlap. Tests
cover 1-sample perturbations around a boundary and both camera grids.

### A membrane with one optical footprint

[The leaf painter](../jadeweave/lamina.py) deposits every blade
once. It uses the inherited length, width, angle, face, bend, grain,
twist, depth, pigment and light potential. The two outer lines and
the rib come from the same section at each station. With working
length ℓ and `n = max(3, round(ℓ))`, choose
`k = max(7, round(1.26 √n))`. The ordered unique rounded values of
`n(1 − cos(πi/k))/2` for `i = 0…k` give extra stations near both ends.
Only the schedule depends on the integer n. The projection uses
the actual length.

I tried a uniform strip, turned washes and a relief with two
unequal crests. The uniform surface lost the difference between
the translucent face and its shadow. The selected sheet uses
six overlapping bands between those three curves, a narrow
crease and two fine return edges. The outer line carries a dark
seam. Pearl points catch ambient light. The short pale edge is
interrupted along its length so that the eye can follow the turn.

An 80 × 72 scalar field carries the two soft crests and oblique
grain. It has no anatomical information. Invert the projected
growth basis and shear this illumination by `.57 hook`. Quantise
the four affine increments to multiples of `2⁻¹⁵` before computing
the translation. A half increment still fits Pillow's nearest
16.16 path. Integer padding now advances whole steps, including on
very oblique surfaces. Tissue coordinates and biological inputs
keep their original precision. The nested bands use a finite box
filter of radius `clamp(.057 ℓ breadth, .55, 7)` in working samples.

One prototype made tiny transparent holes in otherwise continuous
folds. The issue occurred in five interior samples of a young
plant and one in bloom. With a darkest band of 118, a subtractive
wash reaching 115 can drive the scalar to zero. On the possible
input range [115, 255] use

$$
f(v)=v+\frac{\max(0,180-v)^2}{130}.
$$

Its slope rises from zero to one and stays one above 180. After
rounding the minimum is 148. At full coverage the lower bound is
`118 + 148 − 255 = 11`. Blur at the *edge* can still taper to
transparent. A 4,096-blade study counted 80,628,029 interior
samples with no remaining zero, also none in ten whole-plant
controls. An independent padding check on 4,096 projections found
zero discrepancies and at least two samples of margin.

The rib and its ramifications carry potential. The mask for
the vessel follows the same curves and is clipped by the actual
material. Neither the rim nor a pearl is a light source. Up to
eight secondary veins extend in a fixed order. The ith, counting
from one, grows from zero to full length over eight working
samples centred at `29i`. A smaller fork emerges over sixteen.
Integer line widths and inclusion counts can still step. This
is a local spatial approximation. It does not choose a different
genome, omit a remote leaf, reuse a neighbour's texture as anatomy
or choose a cheaper image under load.

### Wood and subpixel structure

On [the wood surface](../jadeweave/wood.py), the widest projected
radius in a run determines its relief. Retain the five original
twig bands at or below 3.2 Jadeweave pixels. Retain all seventeen
bands when even .06 radii span at least one working sample. In
between, combine the contiguous groups delimited by indices
`0, 1, 4, 7, 10, 14, 16, 17`. For each half-open run of levels
`[a,b)` with knots `u`, append a terminal knot at 1 and use

$$
\operatorname{round}
\left(\frac{\sum_{i=a}^{b-1} L_i(u_{i+1}-u_i)}{u_b-u_a}\right).
$$

This preserves mean **unpleated scalar** tone to rounding. It does
not preserve alpha, a nonlinear tint or the final colour exactly.
The pleat `u + p(1 − u²)` fixes both banks. Its derivative remains
positive because `|p| ≤ .46`. Longitudinal grain and the independent
vascular pass remain. In the 218-node crown, 19 of 28 runs used this
middle profile. Tests at the two transitions, including each inward
floating-point neighbour, isolate the effect of the bands from the
effect of sampling the spine.

A separate rule concerns extremely short, nearly straight segments
of very large trees. The biological arm, its ordering, material,
chronology and its depth key remain whole. For paint only, consider
every second **interior** vertex B of the original path A,B,C. Skip
both ends and their immediate neighbours. Keep the triple intact
if any vertex is protected. The root, tips, forks, both sides of
dead/live transitions and the host seat are protected. Never change
parity after a rejected candidate.

Let `v = C − A`, `w = B − A` and `q = v · v`. A replacement needs
all three strict tests

$$
0<q<1.5^2,\qquad
q/4<w\cdot v<3q/4,\qquad
(w_x v_y-w_y v_x)^2<q/1024.
$$

B projects inside AC, within 1/32 Jadeweave pixel of the segment,
under .030 display pixel in this camera. Each original subchord has
length below `√((.75 × 1.5)² + 1/1024) < 1.5`. The three relevant
chords therefore use the straight case of the original sampler.
There is never a jump across two consecutive vertices. This is
a bound on the centreline error at the replaced vertex. Normals,
adjacent interpolation, radii, phase, alpha, emission and final
pixel values can still change. Laboratory checks retain the entire
skeleton and audit the selected paint samples separately. Changing
one bend cannot shift a long series of pairs.

### Controls at intermediate stages

The 85-view optical study paired 13 individual states and six
moistures on each of twelve inherited shapes. I recorded 9,628
ordered deposits per implementation, including the unassociated
emission of each patch. Compare identities, kinds and order before
comparing arrays. Check that dead material has no source. Keep
the coverage, surviving radiance, material, scatter and both
components of the reflection. The following ratios are the area
of intersection divided by the area of union at coverage **above
48/255** in the unscaled working plate. The threshold is a
diagnostic choice, unrelated to the 48-pixel thumbnail.

| Vesper compared with | Minimum | Median | Observation |
| --- | ---: | ---: | --- |
| Exact early changes | 1 | 1 | Same ledger, six layers and PNG throughout |
| New leaf and bough before the camera | 0.982 | 0.987 | Folds and relief change within real silhouettes |
| New camera including root fit | 0.915 | 0.980 | Lowest in the tipless control with fine roots |

Before the root fit, the bough-only change on the dense control
changed 19 material patches and **zero** source masks. Changing
the camera after the short-chord sampler left the dense, young,
flower, fruit, scar and 71,472-node study silhouettes identical
on this working plate. The final images still change in all those
cases. At the opposite extreme a body with very little leaf area
can have a large share of its covered samples in roots. This is
why a single acceptance threshold on full-frame mean error, or
even this coverage ratio, would miss important changes.

### What survives at 48 pixels

I compared the actual 480 × 600 RGB outputs on the same 85
inputs. Replaying a full plate and a cropped plate had to give
the same pixels in each edition. Hamming projection of the true
occlusion mask defines the body. At a cut of at least 48/255
the median covered area grew from 17,974 to 22,664 pixels.
Individual ratios ranged from 1.215 to 1.264 with median
1.251. The closest approach to water fell from 24 to 13 clear
rows, the median from 89 to 63. Counting **any** nonzero
coverage left a minimum of four rows in Lucent, including the
fine ends of the fully extended roots. The nearest body and
halo mask margins were 53 and 29 pixels respectively. These
are observed bounds for the sample. The separate overlap
tests deliberately go beyond it.

For each width I resized the complete image, the room without
the plant and the mask independently with Lanczos. In the mask
at or above 20/255 I counted pixels differing by at least 20
Pillow `L` levels from the room. Shadows count too. These are
code values, neither physical flux nor a perceptual standard.

| Local width | Median count in Vesper | Median in Lucent | Higher in Lucent |
| ---: | ---: | ---: | ---: |
| 48 | 232 | 271 | 85/85 |
| 96 | 786 | 921 | 85/85 |
| 120 | 1,168 | 1,380 | 85/85 |
| 240 | 4,183 | 5,091 | 85/85 |
| 480 | 15,776 | 19,202 | 85/85 |

At 48 pixels median integrated absolute difference increased
from 13,059 to 15,466. The median of the per-body means fell
slightly from 48.77 to 48.55. A separate pair of empty rooms,
with and without the halo, gave a median sum within the projected
foil mask of 3,105 and 2,498 respectively. The body occupies more
space while the gold recedes. No client-specific sharpening or
new light source was used.

A stricter cut of **48 luma levels** at width 48 gave 77 gains,
five ties and three losses. All three are dry. Lines 7, 8 and
10 went from 1 to 0, 4 to 2 and 5 to 4 pixels at that cut. At
20 levels the same pairs went from 72 to 73, 83 to 97 and 75
to 78. At width 96 dry line 1 also lost four pixels at the
stricter cut. Line 11 has no high-contrast sample in either
48-pixel edition. These branches still ask more of the viewer
than a lit crown. Inspect the dry forks, the ash of dead wood,
the isolated surviving leaf and the outline of the first shoot
at actual size. The large guest can read as a small knot in
the host even when the main fans remain distinct. Flower detail
and individual root tips need the larger view and the written
description. Real mobile scaling and compression remain open.

### Colour at the return to the still

Keep **Resonance** and `vesper/animation/1`. Changing its source
to `aureole/2` changes actual films **and** their keys. The
[shared palette and delays](../vesper/media.py) preserve the
established recipe. First extension and flowering remain the only
openings. The following comparisons use actual GIFs, not an
animated approximation of a crop. See the [single cup](../assets/reviews/lucent/single-lucent.gif),
its [earlier reading](../assets/reviews/lucent/single-vesper.gif)
and [both beside their stills](../assets/reviews/lucent/openings.jpg).

One palette is drawn from instants 0, 6 and 9 out of 0–16. Pool
six-bit cells, weight population `n` by `1 + isqrt(n)` and refine
a 255-colour median cut. Keep index 255 for unchanged positions
in later frames. Diffuse error **once** over the resting image.
Only locations reachable from the three light fields receive the
pointwise moving treatment. The fixed 2 × 2 offset follows the
coordinates of the image even when an odd crop origin would move
it. This keeps small changes in the flower out of a stationary
background. The palette still compresses colour. Compare the
last fully composed frame against the actual PNG.

The private study includes 15 real transitions, seven first
extensions and eight blooms. Two oversized blooms are explicit
optical controls outside normal admission. Compare the Vesper
merge, the final camera and variants of the palette on the
**same final exposures**. Each retained base clip matched the
complete media run at the executable revision. Fourteen films per
edition have 17 displayed frames. The bare extension merges a
hold and has 16. The total is always 3,600 ms. First and last
source RGB are the ordinary portrait. First and last **decoded**
RGB also match each other. Both have a visible palette error
against the ordinary portrait. Validate every hold and fully
composited opaque view against its intended indexed view.
No loop extension. At every adjacent pair, a pixel whose complete
source RGB stayed fixed also stayed fixed after decoding.

| 15 openings | Start MAE | Dark RMS | Peak | Over 16 | Over 32 | Small step to ≥8 | To >32 | Turns ≥8 | Largest file B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper | 1.7052 | 0.5872 | 51 | 9,104 | 205 | 156,730 | 30 | 1,046 | 345,001 |
| Lucent | 1.7430 | 0.5894 | 34 | 9,667 | 8 | 193,469 | 32 | 1,051 | 400,059 |
| Haze | 1.7532 | 0.5808 | 39 | 10,010 | 28 | 199,716 | 24 | 1,074 | 396,507 |
| Silverdust | 1.7549 | 0.5914 | 43 | 11,903 | 306 | 199,403 | 34 | 1,095 | 399,286 |

* MAE averages absolute 8-bit RGB error in the first view equally
  across clips. Dark RMS takes the mean of channel RMS errors on
  the stationary petrol field with resting luminance below 72.
  Apply the same box blur of radius 4 to each image first. This
  isolates some broad steps. It cannot certify invisible banding.
* Peak and threshold counts use maximum absolute channel error
  per pixel at each of the 17 instants, including merged holds.
  The two step columns count original changes of one or two
  levels amplified to at least eight or more than 32 respectively,
  using the maximum over channels. There were 2,602,426 →
  3,228,091 changing source samples of **any** magnitude.
  The first count is 6.02% → 5.99% of that broader population.
* A turn requires a monotone three-sample greyscale source and a
  false middle extremum at least eight levels beyond **both**
  neighbours in the decoded view. These are counts of local
  events, not counts of visibly faulty films.

The change in camera covers more of the frame. The worst errors
decrease, but the overall mean at the return rises. Every one of
the eight Lucent samples over 32 belongs to the single cup. At
the initial and final instant, the gold near `(114, 212)` goes
from RGB `245/226/160` to `233/220/194`. A return to full colour
can bring back yellow at that point. On the dark field a faint
texture remains, especially by the halo and water. Haze favoured
dark cells and some bright accents. It helped the smooth field but
worsened the local errors. Silverdust redistributed more samples
to cool shadows and the brightest cells, with a much larger tail.

The six-subject pilot produced 72 files including further sampling,
mapping and light trials. Some settings produced identical files.
For example, the two phase-shifted refinements gave the same six
outputs. Giving more samples to the dark field reduced the
smoothed error from 0.5961 to 0.5608, but raised errors over 32
from 8 to 68 and false turns from 454 to 584. Favouring the
bright cells reduced turns to 315, at a field error of 0.6313
and 85 errors over 32. Neither a fixed offset nor a larger 4 × 4
pattern improved the complete set of criteria.

### One cup in a large fan

For each of three experimental gains, lift only light already
present after occlusion. For value `x` in 0–255 use
`round(g x / (1 + (g − 1) x / 255))` before reflection.
Zero and full scale stay fixed. In the soft trial the heart, fold
and edge gains are 1.10, 1.15 and 1.22. The light cannot reveal
a flower behind opaque wood. The [eligibility controls](../tests/test_vesper_media.py)
retain obscured and barely moving cups as separate cases.

At instant 10 of the single cup, the sum of absolute decoded
luminance differences from rest was 21,936 on Vesper, 27,534 on
Lucent and 32,136 with the extra soft lift. At width 48, comparing
instant 6 with rest, the largest change was 32, 31 and 34 levels
respectively. The increase reads as a warmer patch around the
already bright centre at full scale. At small scale it adds little
information about where the cup sits. Across all eight flowering
controls the soft lift reduced jumps over 32 from 30 to 17 but
increased false turns from 789 to 845 and peak error from 34 to
36. There is no clear reason to replace the accepted response.
Judge the small light against the seam of its own leaf. A true
hidden source should remain quiet. The definitive return is the
current PNG, even if a real client never played the sequence.

## A section through the recorded years

### What the picture knows

The clock still belongs to the adapter. Both the public reading and
`/plant` ask `_cross_section` for the record. The current calendar year
must have a row with at most 24 observed ticks. An offline gap can make
that window differ from a civil day. Only previous years with at least
720 observed ticks qualify. An empty record leaves the normal portrait
in place. There is no new timer, command, post, seasonal transition or
animated annual view.

`structure.rings` sorts the qualifying years, keeps gaps, takes the
clamped mean of observed moisture and sets a scar precisely when the
recorded wood loss was positive. `ring_layout` still divides the radius
in proportion to $0.35+0.65v$ for each vitality $v$. The darker
end of each pigment scale corresponds to denser wood at high vitality.
A silver year has its own dark end too. A sequence of equally dry years
may fill the entire section, but each still has its pale absolute colour.

`aureole.heartwood` works in display pixels. The pith ends at 10,
the wood at 190 and the gold binding at 196. A fraction $b$ of the
historical layout maps to $10+180b$. The light on each bevel rises on
the inner side of its own band. The width of that lip is at most 17%
of the band and at most 2.7 pixels. The remaining fine lines travel
along the radius. The air uses the shared sky at fixed phase zero,
with a darker wash and the inherited motes. No room animation or
weather enters the recipe.

We compared the old section, three initial material studies and three
refinements on twelve fixed records, then two treatments of the origin
on eight of them. Opal's flares crowded the early years. Reed gave the
cut a convincing irregular edge but its centre nearly closed over.
The first Jade study put a second glint inside broad bands. Silk gave
the cleanest single dividing edge. Elm and Shell were rounder and less
legible where adjacent years had similar vitality. The final cut keeps
Silk's outline, the cooler separation between jade and silver from the
later studies and a diffuse fleck at the pith. A sharp gold kernel there
read like another object. These are artistic judgements for review.

### Why the boundaries remain nested

All contours on the same trunk use the same seven integral harmonics
and the same seed-local phases, independent of the number of years.

$$
F(\theta)=1+\sum_i a_i\sin(n_i\theta+p_i),\qquad
r_b(\theta)=(10+180b)F(\theta).
$$

The harmonic pairs are `(0.031,1) (0.023,2) (0.023,3) (0.011,5)
(0.007,7) (0.003,12) (0.00075,23)`. Their absolute sum is 0.09875.
Thus $m=0.90125 \le F \le M=1.09875$. The functions close after one
turn and the largest radius is less than 216 pixels in a 480 pixel
square. At every angle, increasing $b$ strictly increases the radius.
Even adjacent years thinner than a pixel have separate boundaries
in this model.

The inverse actually used for rasterisation deserves its own check.
Pillow interpolates $\sigma(x,y)=\sqrt{x^2+y^2}/F(\theta)$ bilinearly
between corners of square or rectangular cells. The axes include the
origin and are symmetric. Each positive coordinate is at most twice
the preceding positive coordinate. Reflect a quadrant into the first
one, writing $c=\cos\theta$, $s=\sin\theta$. Reflection preserves the
bound on the angular log derivative.

$$
k=\frac{\sum_i n_i a_i}{m}=0.33647\ldots
<\frac{m}{m+\sqrt 2 M}=0.36709\ldots < \frac12 .
$$

- In the origin cell the two coordinate directions increase along
  both parallel edges since $\sqrt 2/M>1/m$. The bilinear interpolant
  inherits both inequalities.
- In any other cell on the diagonal, $1/2\le y/x\le 2$. With
  $q=F'/F$, the exact partial derivatives $(c+s q)/F$ and
  $(s-c q)/F$ are positive. Each interpolated derivative is a convex
  combination of two parallel edge slopes.
- Below the diagonal $x\ge y$. The first derivative is at least
  $(1-k)/(\sqrt 2 M)$ and the second at least $-k/m$. Each finite
  difference obeys its bound, as does each bilinear derivative.
  Their lower bounds sum to a positive number. As $c\ge s$, the
  outward radial derivative is strictly positive. Exchange axes for
  cells above the diagonal.

Shared edges agree, so every positive level up to the binding has one
crossing on every ray. A cell can be skipped only when **all four**
corner radii exceed the binding. The angular texture wraps on the
negative horizontal axis, with guard rows on both sides. The pith
has no angular signal near the origin. See
[the geometry and colour tests](../tests/test_lucent_heartwood.py).

The continuous map and a finite image have different limits. We
integrate every linear part of each bevel over its overlap with each
one-third-pixel radial sample before rounding the sums. The midpoint
value times the overlap length is the exact integral of a linear
segment. Processing takes linear time in years plus radial samples
after the calendar sort. The paint buffers have fixed dimensions.
A uniform 350-year test exposed a beat of 35 grey levels in the
unlit strip. An optical filter of 1.6 samples, about 0.53 display
pixels, brought that to one level in the same interior interval.
It acts only inside the record, before the turn through 1,344 angular
samples, the 960 pixel square projection and the Lanczos reduction.

### Optical evidence and limits

In the geometric study, 48 seeds and 512 directions each gave
344,064 crossings. We located 14 levels on each ray by 19 bisection
steps from the preceding crossing to radius 220. The absolute
displacement from the exact contour had median 0.0101, p95 0.0381 and
maximum 0.1192 pixels rounded up at the maximum. The probes include
pairs 0.015 pixels apart near both limits of the wood. This checks the
interpolant before pigment filtering. It cannot certify what a person
can distinguish in a thumbnail.

We also decoded the actual PNGs. For each of four equal years with
seed 3 we sampled the centre of each band in 128 directions. Mean
display luma, using coefficients 0.2126, 0.7152 and 0.0722 on byte
RGB, went from 172.20 to 70.37 for jade and from 191.13 to 109.41 for
silver as the common vitality rose from 0.04 to 0.92. For twelve mixed
years, the sign of green minus blue identified the material at all
1,536 band centres even at 96 pixels. For 52 mixed years it agreed at
6,656 of 6,656 full-size positions, 6,638 at 220 pixels, 6,252 at 128
and 5,935 at 96. This is a colour diagnostic. Equal adjacent years
can have the same sign regardless of whether a human can see the join.
At 350 years the test widths ran from 0.33 to 0.73 pixels. At 9,998
the mean unmagnified width is 0.018 pixels. The record and count survive
even when separate bands cannot. The alt text flags very narrow bands.
The scar field lists actual years up to its 1,024 character allowance,
then gives the exact count and the first and last observed losses.
A synthetic alternating record exposed the previous 34,438 character
field. The summary implies no continuity between the two dates.

### A voice for a single year

`vesper-voice/1`, its seed greeting and all three inherited coordinates
stay in place. Hue in thirds selects the motif, internode length split
at 10.5 selects cadence and branch angle split at 38 selects register.
`ring-voice/2` uses that register for one of two groups of four
headings. Motif and cadence select one of six groups of three passages.
Within a group the inputs are the annual edition, seed, category and
number of recorded years. The laboratory calls the earlier unlabelled
annual selector `ring-voice/1`. No ordinary choice uses the new salt.

The number is an index into a succession of small permutations. For a
family of size *n*, the seed for the permutation uses the first count
in the block, `1 + n * ((count - 1) // n)`. Consume the remainders of
the 64-bit draw modulo *n*, *n* − 1 and so on, removing each chosen
line. If the last line would match the next block's first, exchange
the final two. Every family has at least three members, so the first
is invariant under this repair. Each block contains each line once,
with no equal neighbours across a join. Only two draws are required
for an arbitrary year. Nothing is written to the plant or carried over
from the previous view. This is a rule for variation, with no claim
of a uniform distribution over strings.

Any complete passage must be true of one pale year with no scar. For
example, “The grain spreads from my centre like a ripple across still
water.” The speaker addresses no one and assigns no motives. Years,
loss and present moisture have their own factual fields. Death, the
seedling and rebirth retain their priority. The one call to
`milestone_lines` serves both ordinary and annual views. The
flowering line still needs a selected flower. A live guest can outlast
the host. The English singular now covers a one-day body, guest and
lifetime. See [the annual cases](../tests/test_lucent_years.py) and
[the ordinary voice](../tests/test_vesper_voice.py).

## Reading the same life twice

Two isolated copies of the bot made real Discord embeds locally. The
private comparison repeats the 322 observations in the Vesper voice
and transition studies with zero, one, seven and a hundred recorded
years and adds 41 journey samples. These are 1,329 paired readings of
277 distinct body digests. Crossed records exercise presentation and
are not asserted to have grown on those bodies. The lifecycle and
migration trials use the actual calendar.

* All 1,329 pairs agreed on structure, body, age, water, generation,
  traits, greeting, ordinary choice, mood, chapter, bloom, seed, guest,
  selected flower count and current milestone lines. Both had the
  same three command definitions and default intent mask.
* Of 967 wood sections, 709 had the annual voice. The 150 seedling,
  36 rebirth and 72 death cases kept their priority even with a
  record. Image and prose have different selectors. The alternative
  text describes the attached image in all 967. All 709 annual
  introductions changed. Every current milestone suffix matched.
* In the 620 other front readings, and on all 1,329 reverse sides,
  replacing the standalone “1 days” by “1 day” entirely accounted
  for the embed differences. Across all readings this affected 35
  footers per side, 18 coinciding with annual text changes.
* Of 362 readings without a record, 47 still and seven motion
  descriptions changed to state flower presence without promising a
  visible luminous centre. A chosen cup may be occluded. A living
  stem without tips need not be dead. The guest sentence has its own
  death predicate. The moving prefix describes only an opening that
  survived the optical test. Four help descriptions changed. The
  command page did not.
* 52 image keys matched the old values, all on the unchanged closed
  projection. The 310 grown and 967 ring keys changed with their
  projection. Replacing just the writing has no place in that key.

This matrix contains no dead guest, no dead host with a living guest
and no ongoing flowering season without a selected flower. Separate
edge controls follow. A reading of zero examples proves nothing about
those branches.

### Immediate echoes

The twelve fixed individuals in [the Vesper study](../scripts/vesper_voices.py)
cover all twelve signatures. Read each at counts 1 through 96, for
1,140 consecutive pairs within the same voice. A larger vocabulary
alone actually made repetition worse. Narrowing a family increases
the chance of an immediate repeat with independent draws.

| Selector | Headings | Passages | Distinct pairs | Same adjacent heading | Same adjacent passage | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vesper | 8 | 8 | 64 | 135 | 138 | 13 |
| Family, independent draws | 8 | 18 | 144 | 321 | 388 | 109 |
| Family, shuffled blocks | 8 | 18 | 144 | 0 | 0 | 0 |

These are literal equalities. The same words can recur later, and
two different passages can still express related thoughts. The
regression uses 160 separate 63-bit seeds over the same counts, reads
each backwards and checks all 48 heading and 36 passage orders across
families. It does not change ordinary Vesper selection or pretend an
unchanged year has new things to say.

### Text space

Maximum lengths in UTF-16 code units, measured from the local embed
dictionaries. The columns are independent maxima. The total includes
field names and values. The last column is separate from the embed.

| Surface | Count | Title | Body | Footer | Fields | Name | Value | Total | Description of file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Other front | 620 | 28 | 208 | 61 | 0 | 0 | 0 | 292 | 336 |
| Annual front | 709 | 30 | 171 | 61 | 3 | 10 | 74 | 356 | 336 |
| Back | 1,329 | 8 | 101 | 61 | 9 | 10 | 74 | 372 | 336 |
| Motion | 14 | 23 | 152 | 32 | 0 | 0 | 0 | 202 | 269 |
| Help | 5 | 24 | 1,247 | 81 | 0 | 0 | 0 | 1,343 | — |
| Extended front | 30 | 26 | 36 | 29 | 3 | 10 | 1,019 | 1,144 | 339 |
| Extended back | 30 | 8 | 101 | 29 | 7 | 10 | 1,019 | 1,252 | 339 |
| Offline check | — | 256 | 4,096 | 2,048 | 25 | 256 | 1,024 | 6,000 | 1,024 |

The extension crosses all, alternate and no loss marks with lengths
1, 2, 40, 41, 146, 147, 292, 293, 350 and 9,998. At 146 marked years
only five field units remain. Test the switch to the exact count and
span before changing any punctuation. Nothing here observes a screen
reader, a platform resize or the final layout on a phone.

### Whose clock is it

The eight extra controls use the real key, renderer, description and
panels, each with and without a single constructed annual band. Two
are validated legacy shapes. Six follow growth. The figures below
concern the ordinary picture. The section describes the record.

* At step 336 of seed zero, the flowering state was present without
  a single selected cup. One step later the state, title and opening
  were the same but tip 1498 carried a flower. The flower line appeared
  only then. It also appeared after the annual opening. See
  [selection and voice](../tests/test_vesper_voice.py).
* A constructed four-day dead host with a living seed at node 15
  said “My wood keeps the quiet shape of a finished life.” The
  separate line “A branch of mine is home to another plant.” and
  the instrument still reported settlement. Detaching that guest
  changed the portrait and left the constructed annual picture
  unchanged. A naturally tipless host remained alive while its
  guest reached 7,772 nodes. At that point the description had
  dropped “smaller”.
* At observed hour 2,205 of seed 42 the four-node guest was dead
  with 45 steps. After 72 more hours the living host still carried
  that dead wood. Its guest had 117 steps. “4 days old” would invite
  a false inference about a life that had already ended. The counter
  measures observed time since settlement.
  [The instrument](../presentation.py) now gives “Dead · 4 days
  recorded since settlement”. It has no death date. All sixteen
  images and keys matched the immediately preceding candidate. Only
  four reverse sides changed. [The counter test](../tests/test_lucent_age.py)
  also covers a dead guest below 24 steps. The laboratory derives
  the field independently from the guest's own hourly counter and
  rejects both the stale age and an invented lifespan.

## Domain boundaries and a first delivery

The semantic image key answers whether to request image bytes.
The file digest answers whether a confirmed attachment still has
the same contents. The description belongs to that attachment.
The panel has its own identity. These four decisions need not
agree. The distinction matters both when the writer changes but the
eye sees no difference, and when the only correction is in a sentence.

| Domain on the Vesper merge | Lucent domain | Frozen inputs or evidence | Effect on delivery |
| --- | --- | --- | --- |
| `nord/85070cc` archive | Unchanged | Persisted baseline or final portrait at succession, original capture parameters, body and PNG | Read existing evidence. Never replace a recorded picture with a newer rendering. Neither kind establishes the time of death. |
| Historical `rings/1` | Archived path | Original seed and ordered annual tuples | Historical validation and replay use `render_rings_legacy`. No migration of old annual records. |
| `firstlight/2` | Unchanged | Same seed and exact water, no spread, wind, time or body beyond germ status | Same key, encoder and pixels. An unaffected attachment is reusable. |
| `aureole/1` | `aureole/2` | Same host and optional guest, body digest, exact water, **derived** spread, wind, UTC quarter | New material, camera, pool and encoder. Compare the new PNG digest and alt before upload. |
| Current `rings/1` | `rings/2` | Same seed and ordered (year, vitality, scar) tuples | New contour, surface and codec. No atmosphere clock, ambient moisture or present-day anatomy. New description of the same annual facts. |
| `vesper/animation/1` | Unchanged | Event kind, **current** still key, GIF, dimensions, nominal durations, three palette samples and `shared/1` | A different grown source changes the media key. No replay on a recipe change, on restart or under a new sky. No media cache. |
| `vesper-voice/1` | Unchanged | Same condition, chapter, three inherited axes, seed and current milestones | Exact old choices, including the shared annual tail. Whole-day grammar belongs to the panel. |
| Historic annual voice | `ring-voice/2` | Seed and count of finished years, same current milestones, same panel priority | A changed title or passage changes the embed key. This alone needs no new image bytes. |
| `panel/v1` and alt digest | Unchanged functions | Embed dictionary and filename for the former, the exact description for the latter | Text in a panel can be edited in place. A description change can require uploading even a byte-identical file. A selected flower is named without promising visible nectar. |

Every current image domain still includes the existing tuple
`(clearwater/1, Pillow version, width, height)`. The grown and
annual writers also include Python implementation, the complete
`sys.version_info` and **Python's runtime zlib**. Pillow's own
reported zlib represented the previous grown writer. The two
libraries can differ. The two new domains have separate slots for
their runtime identities. No digest is a promise of identical
transcendental functions, palette quantisation or file bytes on
all platforms. The laboratory records the actual environment.

The public [selection](../render.py) checks for an annual record
before a closed seed, and a closed seed before a grown exposure.
[Hashing and painting](../flow.py) call that same selector.
A quarter change affects only a grown key. Distinct voice
readings with the same root spread yield the same grown key. Neither
changes biology. The optional [clip](../vesper/media.py) is keyed by
its still *after* this choice.

A valid confirmed receipt can bypass the cache altogether. On a
cache miss the image key can join an existing job. On an image-key
change, compare returned data and description with the previous
receipt before dispatching a file. On a description change, compute
the still (or obtain it from cache) even if the image key matches.
A panel-only change keeps the known file. Unknown post ownership,
an unexpected remote description, an unverifiable file or an
interrupted edit do not qualify for that optimisation. Confirmation
requires checking the returned destination, panel, one attachment,
filename, description and any reported media type and new size.
The service cannot infer a remote byte-for-byte match from a URL.
The stored hash describes what was sent. The platform and its
clients are still an independent acceptance step.

This records the original Lucent gate. The
[delivery hotfix](STATUS.md#lucent-delivery-reconciliation) also checks
embedded originals when the response has no separate attachment.

### Upgrade with existing attachments

This is a display change on a commissioned site. For the Nord
database transition see Passage below. In [one offline
transition](../lab/batches.py), a real Vesper interpreter saved
16 receipts then exited. A new process read that database with
the same temporary key and the same locally simulated endpoints.
The [accountant](../lab/receipts.py) checks body, all drawing
inputs, all four identities and actual counts. A third process
repeated the lookup after closing Lucent.

| At this first transition | Input changes | Required work | Observed |
| --- | --- | --- | --- |
| Four closed seeds | No image or alt changes. One dry seed has reached 24 hours | Edit only its text | One edit retained its file, three no-ops |
| Ten grown | Ten new picture keys, ten different PNGs. One panel also changed | Ten replacements | Ten renders and ten uploads |
| Two annual | Two new keys, two changed pictures, both alt texts and panels changed | Replace both | Two renders and two uploads |
| Clean restart | None | Verify all existing targets | 16 fetches, no render, edit, creation or upload |

Vesper's first 16 files contained 3,318,925 bytes. The first
Lucent pass (`624f995`) made 16 checks, 13 edits and 12 uploads
totalling 3,087,238 bytes. No new post or GIF. Local publish
times were 2,891 ms for Vesper from empty, 2,472 ms for the
transition and 118 ms on restart. The jobs differ. These single
observations are for accounting, not comparative performance.

The two annual records are a useful check on equality. They share
a seed and previous UTC year, with 959 and 2,687 observations of
0.7. Repeating the actual additions in SQLite then dividing gives
`0.7000000000000047` and `0.7000000000000309`. Recomputing both
key schemas from these numbers reproduces all four recorded
keys. Lucent's differ (`7db6f52b…`, `74c82194…`). Its two files
are each 265,081 bytes with **the same** digest (`f25afb1789d6…`).
The different inputs quantise to the same visible pixels on this
example. These are separate destinations and both required
a new version. There is no general equality proof for two close
means. No rounding was introduced to merge such keys.

At each step three visits per guild must happen. For the new writer
this is checked with 16 primed entries in the same quarter, with
monotonic time past the last entry's 900 s lifetime, after actual
eviction by 32 other seeds, with a new empty cache, and on restart.
Each condition avoided 48/48 repeated calculations and 48/48
repeated uploads. The test verifies **no** additional cache hits,
misses or joined jobs in those visits. Receipt checks may still
make a read. Cache priming, the 32 displacing images and the first
version transition are real work outside the skip counts.

### Independent repeat of the transition

A second sequence with `9094660` used the same sixteen serialized
Vesper witnesses and simulated attachment contents as the first.
Initial publish took 2,849.86 ms (16 posts, 3,318,925 PNG bytes).
The change of version took 2,000.85 ms with 16 fetches, 13 edits,
12 replacement PNGs (3,087,238 bytes) and one retained attachment.
Restart took 151.39 ms for 16 fetches. Each timing is one complete
batch, with no network. The five 48/48 results above all repeated.
The alt changes on entries 13 and 14 affected two already changing
files, so did not add uploads. The four Firstlight images needed
none. A one-day correction on entry 1 kept the attachment and
required a panel edit. The one on entry 8 accompanied a replacement.
The two annual posts changed file, panel and description together.

### Proving the reasons for the text changes

Replay the twelve hours and the separate upgrade again against
the last executable source. Recover the live reading for each
entry, including its body, presentation time and annual rows,
using the ordinary local writer and message path. Require the
actual image key, panel key and description digest to match
the retained evidence. For an ordinary reading, reverse **only**
the two flower-description edits, and on a separate copy of the
panel reverse **only** the singular day. Hash again in the
original domains and require the precise Vesper values. Never
write these control copies to a message or the store.

Across the initial reading and twelve hours, 208 records matched.
175 grown readings changed projection, key and encoded content.
The same two flowering plants at every reading account for
26 changed descriptions. Ten panels each had one singular
day correction. The other panel and description digests are
unchanged. A second 16-record set from the upgrade adds two
flower descriptions and two such day corrections. Its two annual
views are counted separately, with changes to all six fields.
The new readings account for every difference in these two
ledgers. They do not measure changes in the private instrument.

## Reading the review

Start with [four lives](../assets/reviews/lucent/lives.jpg).
Each row follows one actual synthetic observation sequence. The
stages were selected across histories. No single line was made to
perform them all. [The sample list](../assets/reviews/lucent/lives.csv)
also records the observations omitted from the print. In particular
a tipless body, an observed death, a final portrait and a successor
are different things.

| Question | Native output or comparison |
| --- | --- |
| What did the next life inherit? | [Reed, successor](../assets/reviews/lucent/reed-successor.png) |
| What is still visible after loss? | [Fern, scarred](../assets/reviews/lucent/fern-scarred.png) |
| What did a flowering hour look like? | [Haze, flowering](../assets/reviews/lucent/haze-flowering.png) |
| Which years could be shown, and who lived on this body later? | [Tide, section](../assets/reviews/lucent/tide-rings.png) · [later portrait](../assets/reviews/lucent/tide-last.png) |
| Which words and descriptions belong with the readings? | [English passages and attachment descriptions](../assets/reviews/lucent/readings.md) |
| Where did the 160 membranes go? | Dense crown [before](../assets/reviews/lucent/dense-vesper.png) and [after](../assets/reviews/lucent/dense-lucent.png) |
| Can the guest still be seen? | Old host [before](../assets/reviews/lucent/giant-vesper.png) and [after](../assets/reviews/lucent/giant-lucent.png) |
| What happens to veins, overlaps, wood, old cuts and the guest? | [Five matched crops](../assets/reviews/lucent/surface.png) at three times size by repeating pixels. Coordinates are in the 480 × 600 source |
| Does the body meet the pool? | [Eight pairs](../assets/reviews/lucent/water.jpg), starting with one shoot under three root readings |
| Does a tiny portrait still work? | [48, 96, 120 and 240 px](../assets/reviews/lucent/sizes.png) · [all 72 pairs at 48 px](../assets/reviews/lucent/small.png) |
| Does the cut show a particular history? | [Ten sections](../assets/reviews/lucent/sections.jpg). The first is Tide at observed hour 913. The other nine are constructed optical probes of the annual renderer |
| Does the movement return to stillness? | [Elapsed samples](../assets/reviews/lucent/openings.jpg) at 0, 870, 1,550, 2,060 and 3,000 ms beside a **separate** PNG |
| Can I identify these inputs and check the files? | [Study rows](../assets/reviews/lucent/studies.csv) · [file and study digests](../assets/reviews/lucent/manifest.json) |

### Separating the changes

Compare rows A to D **within one column of one line**. In each
[set of three](../assets/reviews/lucent/crowns-1.jpg), the six columns
change only display moisture. Continue through lines
[4–6](../assets/reviews/lucent/crowns-2.jpg),
[7–9](../assets/reviews/lucent/crowns-3.jpg) and
[10–12](../assets/reviews/lucent/crowns-4.jpg). A dry reading
is a controlled display input here. It adds no drought or tissue
loss to history.

| Row | Source | Interpretation |
| --- | --- | --- |
| A · Vesper | `d0a5eb0` | Actual baseline |
| B · Exact | `1468ee3` | Earlier algebra and reuse. Independent full reports, including the PNG bytes by digest, must still agree |
| C · Detail | `23e6a68` | Adaptive materials under the earlier camera |
| D · Lucent | Reviewed Python set | Final camera, body placement, light and encoding. The separate annual projection changes here |

Smaller contact prints are for matching the eye to the case. Lossy
prints cannot prove equality. The independent full plates and
[correspondence checks](../lab/folio.py) use the underlying
observations before any reduction. For tiny comparisons inspect the
PNG at native scale. Browser zoom, display density, resampling and
client surfaces change what reaches the eye.

### Original single-pass GIF files

These are real local outputs. Download for inspection by elapsed
time if the viewer ignores GIF playback settings. The last visible
image in the public service should eventually be a full PNG from a
current reading.

| Study | Vesper | Lucent |
| --- | --- | --- |
| First extension | [Before](../assets/reviews/lucent/stem-vesper.gif) | [After](../assets/reviews/lucent/stem-lucent.gif) |
| One flower | [Before](../assets/reviews/lucent/single-vesper.gif) | [After](../assets/reviews/lucent/single-lucent.gif) |
| A flowering | [Before](../assets/reviews/lucent/cups-vesper.gif) | [After](../assets/reviews/lucent/cups-lucent.gif) |

## Verification record

### Separating exact changes from revised pictures

The private study contains the earlier diagnostic images, pixel
inventories and instructions for independent local checks. The
review assets linked above are the small travelling set. Neither
set includes the supplied private originals.

| Compared again | Requirement and observed outcome |
| --- | --- |
| Vesper to the geometry checkpoint | Identical ledger from both trees and the original experiment. 483 body states and 775,865 cross sections |
| Optical studies | Re-read 4,341 PNGs. For each of the two exact changes require the same deposit ledger, all six optical planes and the PNGs on all 85 inputs |
| Foot and previews | Recompute both 85-entry photometric records from the actual images with their corresponding trees. Both match byte for byte |
| Development record | Recheck 1,137 PNGs and 140 GIFs with 2,376 displayed frames, including frame duration and decoded colour |
| Independent regeneration of selected studies | Match all 503 files. Both camera series (115 and 136), three palette series with their comparison stills (30, 78 and 68), and the chosen annual studies (76). Match their objective measurements apart from process costs |

These groups overlap. The functional checks ran partly alongside
the test suite with reduced scheduling priority. Timing that work
would conflate the cost of the paint with the cost of the other
checks. Only the separate paired experiments inform the budgets.

### Full tests and source checks

Use a fresh checkout without a local `.env`, data or secrets,
an external activated environment and an empty disposable home.
The non-interactive check sets `TZ=UTC`, `PYTHONHASHSEED=37577`,
`PYTHONNOUSERSITE=1` and `PYTHONDONTWRITEBYTECODE=1`, its own
temporary cache locations and no application variables. Run Git
with no lazy fetch or transport. Give `evidence` an absolute path
to an empty directory outside the tree.

```bash
base=d0a5eb0c495932c2fd0f464338ab13b962d8e6d5
git merge-base --is-ancestor "$base" HEAD
git diff --check "$base"...HEAD
git ls-tree -r HEAD > "$evidence/tree.tsv"
git ls-files -z | xargs -0 sha256sum > "$evidence/tracked.sha256"
git fsck --strict --no-dangling
uv --no-config --offline pip check --python "$(command -v python)"
python -m mypy
ruff check .
ruff format --check .
python -c 'import bot,os;assert not any(k.startswith("EPIPHYTE_") for k in os.environ); print(bot.__file__)'
python -m pytest -q -ra --junitxml="$evidence/results.xml" -o cache_dir="$HOME/pytest"
sha256sum --quiet -c "$evidence/tracked.sha256"
git diff --exit-code HEAD
git status --porcelain --untracked-files=all
```

On the frozen program tree `9094660` the 27 installed packages
passed the offline compatibility check. Mypy passed on 118 sources
and Ruff passed lint and format. The formatter included 252 Python
files and 18 Markdown documents. Bot import passed without secrets.
All **2,396 tests passed** in 779.22 s, 0 failures, 0 errors, 0
skips. These include 549 in 72 Lucent-specific test modules.
The same single `audioop` warning was visible on Vesper's 1,840
passing tests. The fully configured Mypy run is separate from the
failed recursive discovery experiment [explained above](#hygiene-and-reproducibility).
Every tracked file still agreed with its pre-test hash. Only ignored
bytecode directories appeared in the working tree.

### An error beyond the passing suite

The inherited gallery on `9094660` stopped at the first full
root fan in the optical triptych. The [exposure
audit](../scripts/aureole_diagnostics.py) clipped the input to
the waterline before shrinking the diffuse field. Vesper's
production reflection sets the **sampling box** to end at that
line. Its bilinear kernel sees the full light field. A physical
crop renormalises the edge weights even if the excluded rows
happen to contain zeroes. This discrepancy had been invisible
to the earlier two-node positive and dark tests.

Reproduce with seed 1, `grow` for 36 steps at moisture 1, the
remaining drivers 0.8, 0.5, 0.5 and 0.5, full moisture and voice
for viewing, no wind, quarter zero. At line `l` use `h` projected
rows, step `s = l/h` and centre `c = l − s/2`. Give the input
pixel at row `j` weight `max(0, 1 − |j + 0.5 − c|/s)`. Normalise
over the actual raster and round each weight to a multiple of
`2⁻²²` for the installed Pillow's 8-bit path. Round each channel
sum once with the positive half increment. For `l = 518` and
`h = 82`, the support reaches row 520, including three rows at
or below water. In the Vesper control `l = 508` and `h = 90`,
with two remaining padding rows in the 92-row band.

The [independent calculation](../tests/test_lucent_camera.py)
agreed with the observed light strip before refraction. Clipping
first changed seven reflected and seven final pixels in this
control. The old diagnostic rejected the correct reconstruction.
Change only its treatment of the input boundary and add the
test. It still rejects a single altered channel before the
displacement and attenuation. All 54 targeted camera, review,
water and motion cases passed in 33.79 s. The shipped projection,
still, GIF and all performance comparisons remain as recorded.


### Reconcile the historical galleries

After the repair all three historical generators completed, as did
the separate per-file comparison. Compare **1,452 paths** in each
tree. The 308 identical files include the entire 86-file Firstlight
directory, 208 frames in the wider collection and 14 other files
among its supporting tables, montages and movie controls. The 1,144
changes include generated summaries and multiple views of a single
state. Use the actual 988 source frames for a picture count.

| Frames | Count | Result |
| --- | ---: | --- |
| Firstlight | 172 | Same keys, recorded fields, PNGs and pixels |
| Lumenflow | 36 | Same keys, recorded fields, PNGs and pixels |
| Grown | 762 | All change version, key, encoded bytes and RGB. 104,418 to 194,171 changed positions per 480 × 600 frame |
| Vellum and Undertow | 9 + 9 | Revised optical studies, no delivery keys |

All morphology and input fields agree. Where separate layers
were recorded, the drawing has the same number of patches.
In 680 of 714 both the material and visible light digests move.
In 32 only the material digest moves. In two neither moves.
All 714 still change camera, water and final output. No layer
attribution is made for the 48 other delivered samples.

The work surface clears its edge by at least 71 working pixels
(previously 40). Median clearance grows from 78 to 103. Coverage
bounds change in 653, the diffuse digest in 681 and the wave map
and both reflected digests in all 714. A different band height
affects a hash even for an empty band. Presence or absence of
direct, diffuse and reflected light is preserved, tested by the
peaks rather than their hashes.

For the 36 neutral controls compare the material drawn directly
with the same deposits composed back onto the neutral Lumenflow
background. Worst absolute channel error is three in both sets.
The highest mean error per image goes from 0.06109 to 0.06213
on the 8-bit scale. This is a within-version recomposition test.
The independent historical Lumenflow renders above match exactly.


### How often the reflection check matters

The separate edge replay regenerated the entire 52-file Aureole
selection and all 988 source frames from each tree. All match the
corresponding files from the ordinary runs. The analytic first
row agreed with the live light plate in every one of the 714
diagnostic exposures on each side.

Force the old physical crop in an extra calculation, holding the
rest of that very same room fixed. No Vesper picture changes. The
following counts are for Lucent. They measure sensitivity to the
deliberate error, separately from any Vesper to Lucent change.

| Stage | Affected frames | Pixel positions summed | Most in one frame | Peak channel difference |
| --- | ---: | ---: | ---: | ---: |
| Raw scatter | 202 | 6,594 | 52 | 1 |
| Light source | 179 | 4,438 | 45 | 1 |
| After refraction | 80 | 193 | 7 | 1 |
| Complete picture | 80 | 193 | 7 | 1 |

In 136 cases the diffuse raster still contains light at or below
row 518. Of the 80 changed final pictures, 79 have such light.
In `corner-004.png` everything at and below the line is zero.
The crop still changes two final pixels through renormalisation
alone. This is why a guard based on the last nonzero row is
insufficient.


### Two failures with other local work running

The complete check on `3e94cbd` once reported **2,395 passes and
two failures** in 1,449.75 s. The suite, a separate gallery, profile
generation, a browser test and local container work shared the same
four-CPU quota. Keep this result with the repeats.

- [Sixteen routes](../tests/test_vesper_passive.py) timed out in
  the test helper's ten-second wait for the **initial** delivery.
  The subsequent 48 no-change checks had not run. The ordinary
  service does not wait on this test join.
- The [failed lookup after a display](../tests/test_vesper_recovery.py)
  expected a GIF for its precondition and saw a PNG. It did not
  reach the intended lookup failure. The event clock in that test
  is synthetic, but the three-second work clock and the loop's
  timeout use actual elapsed time.

After the browser and engine work ended, run the same sixteen
routes, both recovery variants and all 20 [budget tests](../tests/test_lucent_deadline.py).
All 23 passed in 23.64 s. The same code, thresholds and assertions
were used. These are sensitive tests. Avoid competing builds, other
suites and browser jobs for a repeat. The original runs have no
per-worker trace at the point of failure, so an elapsed budget is
a plausible explanation for the PNG, not a proven attribution.

#### Force the exact boundaries

In a separate process hold both first painters behind a barrier.
The real test wait expired 10.02 s after entry. Three submissions
were pending with both slots occupied. Release the threads and
observe the existing outbox again, without adding requests or
refilling it by hand. At 15.73 s all 16 receipts were current.
The control took 6.21 s. Both runs drew exactly 16 initial images,
had the same ordered digest of the 16 image, alternative text and
panel keys and went on to pass the repeated skips through restart.
The delayed run used three hits on the recovered deliveries.

With the single opening, hold the real encoded GIF in its worker
until the public lane has returned to the PNG. Withdraw at
3,001.70 ms from admission, observe the static receipt at
3,249.38 ms with one slot still occupied, then release the worker.
In the control the GIF reached the destination, the planned channel
lookup failed and the message returned to its PNG. The GIF bytes
before withdrawal and final PNG bytes matched, the history stayed
equal, no retry remained and both slots were free after completion.
A further refresh did not replay the event. These controlled
interleavings check recovery. They are separate from timing samples.


### Repeat on the corrected sources

On `3e94cbd` the same full commands then finished in a new
environment with only the lower-priority lab run in progress.
No retry, timeout change, deselection or skip inside the run.
**2,397 passed** in 907.11 s, 0 failures, 0 errors and the same
single warning. Mypy passed on 118 sources and Ruff passed both
checks, including formatting on 270 files. The offline package
check, import and second inventory of all 439 files also passed.

I collected both suites in separate processes and compared the
full test identifiers, including parametrisation, with the
executed cases. Of 1,840 Vesper identifiers, 1,831 stayed the
same, two functions changed names, and four overlaps, two cup
cases and one water case received explicit parameters or revised
labels. Each maps to a different case. The **557 additions** are
550 in 72 Lucent modules and seven in the existing tests. The
latter cover a second water grid, four overlaps, one more opening
and wind clearance on the old grid. All 2,397 collected identifiers
appear in the run. Identifiers alone say nothing about changed
assertions. The [regression ledger](#regression-ledger) records
the changes in meaning and the retained controls.

### An incomplete measurement in the older harness

I ran the older offline programs as compatibility controls. After
15 controls completed on `3e94cbd`, [bench/bench.py](../bench/bench.py)
completed its size sweep and failed before the measured tick.
The instrumented storage subclass accepted a file name only.
A commissioned fork now passes an existing-file credential to
the new connection, which must open without creation. Passing
both opening modes to the real constructor restored that contract.
The application and storage API stay unchanged.

The same harness counted context exits and explicit calls to
`commit` even after a rollback or with no active transaction. It
also accepted a command result with no picture, and left the shared
client pointing at its fixture. On `eb63a8f` the counters record
completed active transactions. `db_statements` keeps the historical
convention of counting calls other than SELECT and PRAGMA, including
an explicit BEGIN and one call for a batch. Neither value measures
physical WAL syncs. After the measured interval, require one private
defer, one private follow-up with a PNG signature, and timestamps in
order. Close the independent handles and restore the client even on
failure.

Five [regressions](../tests/test_lucent_cost.py) failed before the
correction. They cover five real guild connections sharing one
synthetic file, both no-create modes, rollbacks and empty exits,
two private snapshots and an acknowledgement without a picture.
All six cases in that module passed afterwards. The legacy command
measurement includes launching an event loop and allows warm reuse.
It is separate from the scheduled-defer and mixed-service series.


I repeated all 16 secondary controls on `eb63a8f`. They completed
and the checkout stayed clean. The original size sweep covered
236, 1,449, 4,112, 11,926, 37,762 and 71,472 nodes. As on the
Vesper meter, the commissioned hour had 80 counted calls and
16 commits for 16 guilds, with no external delivery. The single
contribution had ten calls and one commit. All 15 private snapshots
had the required two stages and the cold child reopened the
synthetic file. The lower-priority lab was still running. These are
functional checks and are excluded from the paired timing estimates.

### Test inventory after both corrections

On `eb63a8f`, run the same full commands from a new detached local
copy. **2,402 passed in 843.93 seconds**, with zero failures, errors
or skips. The one warning is the inherited `audioop` import.
The package check, token-free import, strict Git check, both Ruff
checks (271 files in the formatting pass) and Mypy on 118 sources
passed. All 469 tracked content checksums still matched after the
run. The lower-priority lab was also active.

The separately collected names and parameter IDs cover exactly
the 2,402 executed cases. The original 1,840 retain the same
one-to-one mapping. There are now 562 additions, 555 in the
72 new test modules and seven in the earlier tests. The last five
exercise the legacy meter. These counts describe files and cases.
The quality of the assertions requires a separate review.

## Reproducing a decision

Use a **trusted local** Git clone with the complete objects, an
activated locked CPython 3.11 development environment outside it
and a clean shell without application variables. Work outside
any installation. Never point these experiments at a bot database.
A copied private archive needs the same care as the original.
The command examples use Bash and new destinations. There is no
fetch step. The check programs use only local inputs.

### Start with one reproducible question

From the repository root, make a Vesper control and a Nord control.
The laboratory records the current checkout as the candidate.
Run the smallest comparison twice, once in a perturbed process.
Keep the first reference separately.

```bash
set -euo pipefail
umask 077
export GIT_ALLOW_PROTOCOL= GIT_NO_LAZY_FETCH=1
base=d0a5eb0c495932c2fd0f464338ab13b962d8e6d5
nord=85070ccca585152af330c7c134cd4a876a70c016
mkdir ../base ../nord ../proof-run
git archive "$base" | tar -xf - -C ../base
git archive "$nord" | tar -xf - -C ../nord
out=../proof-run
python -I -B scripts/lucent_lab.py smoke "$out/smoke" --vesper ../base
python -I -B scripts/lucent_lab.py check "$out/smoke"
ref=$(python -I -B -c 'import json, sys; print(json.load(open(sys.argv[1]))["reference"])' "$out/smoke/manifest.json")
python -I -B scripts/lucent_lab.py smoke "$out/smoke-p" --vesper ../base --perturb
python -I -B scripts/lucent_lab.py check "$out/smoke-p" --expect "$ref"
```

Read `matrix.csv` before considering a changed projection acceptable.
The [laboratory guide](LAB.md) explains the independent historical,
biological, media and word records, fixed experiments, artifact
budgets and exit codes. A passing inventory is not evidence that
an arbitrary earlier reference should change. Use the same command
and add `--perturb` with another fresh destination for each repeat.

```bash
for profile in standard exhaustive lifecycle stress migration
do
    args=(--vesper ../base)
    if [[ $profile == stress ]]
    then
        args=()
    elif [[ $profile == migration ]]
    then
        args+=(--nord ../nord)
    fi
    python -I -B scripts/lucent_lab.py "$profile" "$out/$profile" "${args[@]}"
    python -I -B scripts/lucent_lab.py check "$out/$profile"
done
```

### Compare costs without the monitor first

Run a single measurement at a time. The commands below show the
actual workloads and main sample counts in a new directory. Rerunning
them today measures **this** checkout. Use the indicated historical
source pins for a particular intermediate series. Decompress the
original private `.json.gz` records to inspect the paired raw rows.
A local repetition should reproduce the controls, not exact durations,
the order of wakeups or a specific peak RSS.

```bash
lucent_measure_stills() {
    local file=$1
    shift
    python -I -B bench/lucent_cost.py "$@" --base ../base >"$out/$file.json"
}
lucent_measure_events() {
    local file=$1
    shift
    python -I -B bench/lucent_events.py "$@" --base ../base >"$out/$file.json"
}
lucent_measure_stills series series --blocks 14 --repeat 8
lucent_measure_stills dense series dense --blocks 24 --repeat 12
lucent_measure_stills stage profile --blocks 4 --repeat 6
lucent_measure_stills painters parallel --blocks 6 --repeat 4
lucent_measure_stills cache cache --blocks 4 --repeat 32
lucent_measure_events ack original --blocks 48
python -I -B bench/lucent_service.py original --base ../base --blocks 16 >"$out/mixed.json"
python -I -B bench/lucent_service.py observed --base ../base --blocks 8 >"$out/twelve.json"
python -I -B bench/lucent_service.py upgrade --base ../base >"$out/upgrade.json"
for group in double hit miss dense one two single hot tick clip opening queued
do
    blocks=6
    if [[ $group == double ]]
    then
        blocks=12
    fi
    lucent_measure_events "extra-$group" "$group" --blocks "$blocks" --repeat 4
done
for group in clip opening queued
do
    for trial in stem late
    do
        lucent_measure_events "reader-$trial-$group" "$group" --blocks 6 --repeat 4 --trial "$trial"
    done
done
```

Only then add the detailed observer. Keep the two outputs distinct.

```bash
for group in double one two tick opening clip single dense hit miss hot queued
do
    blocks=2
    if [[ $group == double || $group == tick ]]
    then
        blocks=4
    fi
    lucent_measure_events "diagnosis-$group" "$group" --blocks "$blocks" --repeat 2 --trace
done
lucent_measure_events second-dense dense --blocks 24 --repeat 4
lucent_measure_events second-single single --blocks 12 --repeat 4
lucent_measure_events second-hot hot --blocks 12 --repeat 4
lucent_measure_events second-tick tick --blocks 8 --repeat 2
```

The second series uses uninstrumented separate confirmations of
`ack`, `mixed`, `twelve`, `upgrade` and the dedicated dense comparison
before the four `second-` runs. The presentation and clock experiments
do not modify production configuration. The maintained benchmark
drivers are [stills](../bench/lucent_cost.py), [interactions](../bench/lucent_events.py)
and [service](../bench/lucent_service.py). The bounded timeline,
sampler and whole-block statistics are in [lab](../lab/).

The private laboratory archive has a command index, `Messbefehle.csv`.
It maps these 43 distinct invocations to 39 first-series and nine
confirmation files. The five repeated invocations have separate rows
with their actual commit and compressed file digest. `Messbefehle.py`
checks the expanded arguments, recorded commands, digests and sample
counts without starting a new benchmark. The `trace` column identifies
the detailed event monitor only. The dedicated stage profile and memory
sampler also introduce measurement costs.

### Rebuild the visual review

Run after the six profiles above. These two intermediate controls
separate changes that preserved every file from the subsequent
change of camera. The two output directories must be new.

```bash
mkdir ../equal ../detail
git archive 1468ee3 | tar -xf - -C ../equal
git archive 23e6a68 | tar -xf - -C ../detail
python -I -B scripts/lucent_review.py ../plates --full ../originals \
    --profiles "$out" --vesper ../base --exact ../equal --detail ../detail
git diff --no-index --exit-code assets/reviews/lucent ../plates
```

For the film-by-film alternatives, independent process transport,
extra writer, lifetime and occupancy trials, the private measurement
handoff includes the experiment programs and their workbooks.
Its instructions pin the required intermediate sources. The
private gallery retains full resolution, timings, obsolete controls
and changed frames. It is separate from the compact files under
[review](../assets/reviews/lucent/). The independent reconstruction
has one patch per commit and verifies the resulting tracked files,
kinds, modes and complete tree against the offered head. The
[operator's runbook](../DEPLOY.md) is the distinct procedure for
stopped work on a site.

## Five separate decisions

| Gate | Engineering disposition | Evidence here | Decision outside this change |
| --- | --- | --- | --- |
| 1 · Engineering review | Submitted for review | The code, test record, independent reconstruction, working images, direct measurements and the exceptions above | Maintainer reviews the implementation, evidence and remaining costs. Merge requires a separate decision |
| 2 · Aureveil artistic review | Awaiting human acceptance | Paired lives, voices, annual cuts, instruments, actual GIFs, short and full views | Maintainer judges the whole edition. Acceptance of an earlier version does not decide the changed frames or words |
| 3 · Deployment readiness | **Blocked** | Synthetic stopped upgrade, interruption and recovery matrix, verification of restored state, rehearsed procedures and [runbook](../DEPLOY.md) | Maintainer decides each remaining budget exception. Operator verifies the actual image, host limits, capacity under simultaneous load, storage, backup, key custody and rollback. Authorise a window. Keep motion off |
| 4 · Live verification | Pending a separate authorisation and installation | [Static checks](../DEPLOY.md#static-acceptance) and local protocol exercises | On the actual VPS and actual clients verify first boot, permissions, observation and interruption, receipts, one public post, private navigation, accessibility, backup, restore and restart |
| 5 · Motion release | **Blocked and off** | Recipe, media, expiry, cancellation and return tests | Assess later competing public and private work on the host. Require explicit [motion review](../DEPLOY.md#motion-review) in real clients, including autoplay off, Reduced Motion, alternative text and return under interruption. Only a separate human decision can enable public motion |

### How to use the evidence

First check the base tree, the source of the historical claims and
the input ledger. Read the still, mixed and private numbers alongside
the worst rounds, the pauses on the same clock, the separate memory
limits and the cost of each diagnostic. A budget exception should
name the host, tested population and simultaneous work, measured
range, reason for acceptance, who can stop the rollout and the
condition for doing so. An unresolved history mismatch, observation
error, unbounded resource owner or unsafe recovery is a stop, never
a budget exception.

For the artistic decision, begin at the smallest size and follow one
plant into the full portrait. Find the surviving leaf on the dry side,
a scar, a guest seat, a partly hidden cup and the gap under the roots.
Then follow the same years into the section and check what the first
and last records can support. Read the front, back and alternative
description at the same instant. Check the last state before
succession against the historical evidence. A one-off re-projection
of an active view may warrant delivery. Re-reading a confirmed
unchanged view should require neither new media nor an upload.

Before a long operating pause assign a named operator and deputy.
Rehearse the stop condition with a restored copy. Watch observed
hours separately from message delivery, contribution expiry
separately from time offline, deferred interactions separately from
completed ones, disk space separately from backup success and
resident memory separately from the visible number of cached PNGs.
No raw activity identifiers or message content are needed for that
review.

The seven implemented steps of Upgrade I now fit in one review.
Their production outcome is still unobserved on the intended host.
The laboratory leaves reusable transition inputs, stable and volatile
evidence, lifetime checks and historical controls for a later research
decision. The model still cannot recover missing historical dates,
infer life from unobserved silence or give a dead organism a new
transition. Chronoseed and Everroot have not begun. Future biological
work requires a separate commission.
