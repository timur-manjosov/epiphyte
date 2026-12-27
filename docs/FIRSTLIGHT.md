# Firstlight design and operating contract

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
