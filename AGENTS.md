# Epiphyte development constitution

## 1. Project identity and non-negotiable principles

**One community. One living memory.** Epiphyte is free, non-commercial, international
generative art on Discord. Each configured guild has one authoritative main organism.
Its epiphyte belongs to that system. Ancestors and portraits are historical records.
There is no victory, ideal size or final form. Give a dormant seed, a small asymmetric
crown, old wood, drought and death the same artistic care as abundant bloom.

Only eligible community signals and biological time shape growth. Viewing is passive.
Commands, buttons, cameras, music and navigation must never grant growth. Never add
scores, rankings, XP, currencies, achievements, tasks, streaks, retention mechanics,
automatic mentions or guilt-driven appeals. Never judge a community by its volume.

## 2. Required reading and source of truth

Start every task with this file (durable rules), [ROADMAP](docs/ROADMAP.md)
(approved future goals) and [STATUS](docs/STATUS.md) (evidence and handoff).
Check applicable nested instructions, then read [CLAUDE.md](CLAUDE.md) for architectural
decisions, history, persona and presentation, [README](README.md), [CONTRIBUTING](CONTRIBUTING.md)
and relevant design, operations and implementation files. Check actual code, tests and
Git history for present behavior and merge state. Approval of a goal proves no implementation.

Record conflicts, the affected contract and the basis for resolution. Preserve unaffected
rules. Seek a maintainer decision before acting on unresolved conflicts. Local instructions
cannot waive core principles. Use English for committed artifacts and German with the maintainer.

## 3. Mathematical and logical rigor

Before changing a model, define its state space, inputs, transition, valid ranges,
preconditions, postconditions and invariants. Explain how the model improves biology,
engineering or perception. Retain justified models unless evidence supports a change.
Name parameters and document meaning, units and calibration against simulations. Avoid
magic numbers and ad hoc exceptions. Check boundaries, absorbing states, invalid inputs,
finite arithmetic, rounding, exponential underflow and very long intervals. State time
and space complexity for nontrivial algorithms, including accumulated body size.

## 4. Determinism and biological invariants

- Specify complete inputs and compatible versions separately for genetic inheritance,
  simulation, visual geometry and raster output. Test each layer. Limit image identity
  claims to tested environments. Pass time, vitality, environmental history and animation
  phase explicitly. Atmospheric motion is temporary and must leave biology untouched.
- Use stable ordering and local seeded streams keyed to the decision. No global RNG,
  salted hashes, unordered traversal dependencies or implicit clocks in pure logic.
  Isolate one-time founder seed generation and secure secret generation at the boundary.
- Preserve chunk invariance where contracted. For fixed drivers, advancing by a then b
  steps must equal advancing by a+b, including milestones and the epiphyte. Check across
  serialization. Preserve old coordinates, parent links, node identity and chronology.
  Death is irreversible. Regeneration may add tissue only from surviving tissue.
  A fully dead organism stays dead. A mutated successor is a different individual.
- Preserve bounded individual contributions and distinct signal effects. The display
  channel is a window onto guild-wide activity. Rings record history and wind is transient.
  Evaluate any proposed signal against the admission criteria in CLAUDE.md before approval.

## 5. Architecture and state ownership

Keep moisture and structure pure. Pass events and elapsed time through the bot adapter.
Keep literary choices in voice, panel design and alt text in presentation, image projection
in render, SQLite in storage and backup operations in backup. Pure functions must run
without Discord, Pillow, a database or network. Renderers, private snapshots and the
future Activity read the same organism. Never run a competing simulation.

Identify the writer, durable record, derived values, rebuildable caches and transient UI
for each change. Specify transaction boundaries, stale reads, failure, cancellation and
restart behavior. Respect the lock order in bot.py (tick → message → rebirth → guild DB,
skipping unneeded locks, shared DB outside guild locks). Keep expensive work off the
event loop and test interleavings. Choose the simplest complete design after comparing
credible alternatives. Use focused, typed Python with public docstrings. Add dependencies
only for a present, approved need.

## 6. Artistic direction and generative art standards

The organism itself is a spiritual apparition. Follow the [visual grammar](docs/ROADMAP.md#visual-grammar)
for Ascension work. Preserve individual silhouettes, jade translucent surfaces, fine veins,
living light, inherited gold geometry, suspended roots and mineral scars. Dead tissue can
reflect light but never emit it. Flowers must correspond to real events. Keep the English
voice quiet, botanical and self-descriptive. Keep operational text factual.

For complex visual work, prototype multiple credible treatments and inspect actual
comparisons across seeds, life stages and Discord sizes. Evaluate parametric form, depth,
material, transparency, lighting, palette, composition, typography and visual hierarchy.
Check spatial and temporal continuity, restrained motion, accessible stills and audiovisual
coherence where relevant. Record what worked and why. A valid PNG alone proves little.

## 7. Data integrity, compatibility and migrations

Describe schema and serialized model changes before writing. Specify compatibility or
explicit version boundaries, defaults, validation, transactional migration, safe retry,
backup, restore and rollback. Test legacy, current, malformed and interrupted cases.
Check types, finiteness, ranges and structural invariants at trust boundaries. Preserve
unreadable records under write protection and isolate failures per guild. Never silently
replace an unreadable plant, invent missing history or confuse a re-render with an original.

## 8. Privacy and security

Never inspect or retain message content, request privileged intents, record or analyze
voice audio, profile or rank people, or correlate identities across guilds. Minimize
collection and bound retention of short-lived signals. Separate biological history from
personal activity. Honor deletion duties over indefinite retention. Authorize guild access
before showing any real biography. Keep secrets in the environment and production data
out of the repository, logs, examples and test artifacts. Use synthetic data. Report
sensitive findings privately to the maintainer only, never in public issues, PRs or status.

## 9. Testing and performance measurement

Test behavior with the change. Select unit, property, invariant, replay, regression,
round-trip, migration, failure, concurrency, mocked Discord integration, visual comparison
and long synthetic lifetime tests according to risk. Never relax references to hide a
failure. Explain each approved reference change, bound its impact and add replacement coverage.

Run the suite, token-free import, configured lint and type checks from [STATUS](docs/STATUS.md).
Inspect scripts before executing them. Use temporary databases and mocks. For growth,
rendering, persistence or hot paths, measure before and after under comparable conditions
with bench/bench.py or targeted workloads. Record versions, sizes, latency, memory and
repeats. Investigate outliers. Preserve historical results. Separate measurements, source
deductions, historical evidence, estimates and hypotheses. State skipped checks and why.

## 10. Bug handling and engineering responsibility

Trace defects, races and inconsistent states to their cause. Identify broken contracts.
Fix in-scope defects completely with regression tests and rationale. Document unrelated
findings for separate work through the appropriate disclosure channel. Flag a blocker
when proceeding would be unsafe. Never conceal a failure with a fallback or expand scope silently.

## 11. Discord platform constraints

Keep exactly three explicit commands on discord.Client with CommandTree — `/plant`,
`/epiphyte-channel` and `/help`. Any additional command needs an explicit maintainer
decision. Keep one quiet public living message. Private buttons and selects may change
a temporary view only. No persistent style settings. The approved Activity entry point
authorizes no extra domain commands. At implementation, verify current official Discord
documentation for permissions, supported mechanisms, limits and accessibility. Test
acknowledgement, delivery failures and recovery independently of biological progress.

## 12. Scope discipline and roadmap execution

Verify the previous merge and the current mandate. Implement only the commissioned step,
in order. Preserve names, dependencies and release gates. Do not prebuild later features.
Require explicit maintainer approval for material deviations. Update user documentation
for shipped behavior within scope.

## 13. Git, pull requests and maintainer approval

Inspect the starting tree and base. Preserve others' work. Use a separate branch, focused
Conventional Commits and a reviewable PR against main. No direct commits to main, force
pushes, destructive resets or changes to others' branches. Leave merge to the maintainer.
Tags, production access and deployment require separate authorization.

## 14. Definition of done

Check the diff and tree against scope. Demonstrate observable outcomes and preserved
invariants, including edge cases, persistence, performance and UI effects. Verify links
and consistency. Resolve failures or identify blockers explicitly. Require human artistic
review where relevant. Passing tests alone cannot establish correctness or artistic quality.

## 15. Required task handoff and status updates

Update [STATUS](docs/STATUS.md) after each step with scope, decisions, changed contracts,
migration needs, exact checks and results, measurements, visual review, limitations,
branch, review state and next approved step. Give the maintainer the base, commits, files,
PR link or ready-to-use description and outstanding decisions. Never predict a merge.
Verify it from history or repository metadata at the next task.
