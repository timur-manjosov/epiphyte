# Deploying Epiphyte

**Release hold.** The current production installation predates Firstlight.
Do not start a new writer until the maintainer approves artistic continuity
and deployment. These are instructions for a later maintenance window.

Keep `EPIPHYTE_VESPER_GIF` unset through Lucent and real client review.
The [motion release check](docs/VESPER.md#client-review) is separate from
database activation. With motion off the bot still restores the current
PNG after a previously confirmed or interrupted GIF edit. Vesper adds no
schema step to the cumulative window below.

Epiphyte runs as a single isolated container, one per project, matching the
rest of the server's infrastructure. The container uses outbound Gateway
and REST connections. There are no ports to publish.

## 1. Get the code onto the server

```bash
git clone https://github.com/timur-manjosov/epiphyte.git ~/projects/epiphyte
cd ~/projects/epiphyte
```

## 2. Create `.env`

Not committed to git — create it directly on the server:

```bash
cat > .env <<'EOF'
EPIPHYTE_TOKEN=your-bot-token
EOF
```

An optional `EPIPHYTE_GUILD_ID` clears old guild-specific command copies.
Use global registration. Keep the token out of every offline container.

### Provision the activity key

Once per installation, separately from the token, create a private directory
and generate **32 random binary bytes** using a trusted local interpreter.
The exclusive create below refuses to overwrite an existing secret. For a
Clearwater restore install the saved key instead. Keep a recoverable encrypted
copy separate from database backups. Run the ownership change with sufficient
host privileges. The example assumes an ordinary Linux bind mount and UID 1000.

```bash
set -e
umask 077
mkdir -p secrets
chmod 700 secrets
python3 - <<'PYKEY'
import os
import secrets
with os.fdopen(os.open("secrets/epiphyte.key", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as stream:
    stream.write(secrets.token_bytes(32))
    stream.flush()
    os.fsync(stream.fileno())
PYKEY
chown 1000:1000 secrets/epiphyte.key
```

Compose mounts this file as `/run/secrets/epiphyte_key`. Preserve the source
permissions. For local Python under the owning account set
`export EPIPHYTE_KEY_FILE="$PWD/secrets/epiphyte.key"`. A missing, unreadable,
group/world-accessible, uniform, wrong-length or mismatched key stops activation.
Test UID mapping on the actual deployment platform. Do not put key bytes in
environment variables, command arguments, a build layer, Git or logs. Never
generate a replacement to get past a failed startup. See [key recovery](docs/CLEARWATER.md#identity-and-retention).

## 3. Bring the container up

For **any existing installation** complete the [upgrade](#firstlight-upgrade)
or verify the restored Clearwater file first. Confirm the intended volume
actually contains the expected file. An empty mount creates a fresh database.
Only a genuinely new installation can start directly with the new key.
It commissions the empty schema and waits for a confirmed first binding.

The bot runs as a non-root user (uid 1000) inside the container, so the
bind-mounted data directory needs to be writable by that uid:

```bash
mkdir -p data
chown 1000:1000 data
```

```bash
docker compose build
docker compose up -d
```

The plant's SQLite state (`epiphyte.db` plus its `-wal`/`-shm` sidecars) lives
in `./data/`, bind-mounted into the container, so it survives rebuilds and
restarts. Back it up as described in "Backups" below, never by copying those
live files directly.

## 4. Check it came up

```bash
docker compose logs -f
```

Look for discord.py logging in as ready. `Ctrl-C` to stop following (the
container keeps running).

## Backups

The database runs in WAL mode, so the newest commits live in
`epiphyte.db-wal` until SQLite folds them into `epiphyte.db`. A file-level
copy of those live files (which is what restic does) can capture them at two
different instants and restore into an inconsistent or incomplete database.
Always back up a copy made by `backup.py` instead. It uses SQLite's online
backup API, verifies the copy with `PRAGMA integrity_check`, and atomically
replaces `./data/backup/epiphyte.db`. It runs inside the container, so the
host never opens the live database:

```bash
docker compose exec -T epiphyte python /app/backup.py
```

Point restic at the copy only. Run the command above as the job's pre-hook,
back up `./data/backup/`, and exclude the live files:

```bash
restic backup ~/projects/epiphyte/data/backup \
    --exclude '*/data/epiphyte.db' --exclude '*/data/epiphyte.db-wal' \
    --exclude '*/data/epiphyte.db-shm' --exclude '*.tmp*'
```

`*.tmp*` keeps a half-written copy, and the `-journal`/`-wal`/`-shm` files
SQLite may create next to it, out of the snapshot: `backup.py` writes to a
temporary file next to the copy and only renames it into place once it has
been verified. A killed run's leftovers, of any destination name, are removed
by a later run once they are an hour old.

If the pre-hook fails (non-zero exit status), the job should fail too rather
than back up a stale copy.

## Firstlight upgrade

### One cumulative window through Clearwater

Use one writer and one matching secret. Rehearse on an isolated **copy**
and compare counts and space with the expected population. Inventory the
installed commit, image ID, mount, ownership and previous configuration.
Preserve the previous image. Keep automatic restarts, backup jobs and any
second writer out of this window. Budget space for the original, WAL,
backups, an extra body and PNG per missing origin and the larger indexes.
Review [Firstlight](docs/FIRSTLIGHT.md) and [Clearwater](docs/CLEARWATER.md).
[Jadeweave](docs/JADEWEAVE.md) needs no additional schema step, key or
asset mount. Keep the cumulative window below. On a rehearsal copy allow
for a new attachment at the first required delivery of each grown portrait.
Check the host's memory headroom with two renders and confirm the appearance
in a maintainer-controlled test guild before approving a rollout.

1. Provision and escrow the key. Compare the installed image with the
   deployment record. Check out the approved revision for the new build.
   Check the source database exists, stop the **old** writer and check
   the stopped state including any non-Compose services. Preserve sidecars.

```bash
set -e
docker compose images epiphyte
git rev-parse HEAD
test -s data/epiphyte.db
docker compose stop epiphyte
docker compose ps -a
docker build -t epiphyte-clearwater .
```

2. On the stopped database run the **single** cumulative tool below.
   It reserves a new path and creates a verified SQLite backup before
   opening the original for changes. It completes the Firstlight additive
   schema, captures missing Nord baselines, then verifies them read-only.
   An already captured Firstlight database follows the same path and
   preserves each existing portrait. The next transaction converts the
   identities, initializes zero observed time at the authentic stored
   moisture sample, installs guards and records format 1. It checkpoints
   the WAL and reopens for verification. No token, Gateway or REST is needed.

```bash
set -e
snapshot="backup/pre-clearwater-$(date -u +%Y%m%dT%H%M%SZ).db"
offline_epiphyte() {
    local script="$1"
    shift
    docker run --rm --network none \
        -v "$PWD/data:/app/data" \
        -v "$PWD/secrets/epiphyte.key:/run/secrets/epiphyte_key:ro" \
        epiphyte-clearwater python "/app/$script" "$@"
}
offline_epiphyte clearwater.py epiphyte.db --backup "$snapshot"
offline_epiphyte backup.py --verify "$snapshot"
offline_epiphyte clearwater.py epiphyte.db --verify
offline_epiphyte baseline.py epiphyte.db --verify
```

With a prepared local interpreter and the same owning account, the equivalent
commands from the project root are below. Choose **one** procedure.

```bash
set -e
export EPIPHYTE_KEY_FILE="$PWD/secrets/epiphyte.key"
snapshot="data/backup/pre-clearwater-$(date -u +%Y%m%dT%H%M%SZ).db"
python clearwater.py data/epiphyte.db --backup "$snapshot"
python backup.py --verify "$snapshot"
python clearwater.py data/epiphyte.db --verify
python baseline.py data/epiphyte.db --verify
```

3. Check all exits, original backup, healthy counts, origins, verifier,
   guards, sample and observation rows against the rehearsal. Require
   zero unresolved quarantines. `clearwater.py --verify` reports both
   counts and exits nonzero on any quarantine. The separate Firstlight
   check covers origins for readable bodies only. Verify a fresh post-upgrade
   backup and restoration on isolated storage with the same key.
4. Only after explicit authorization, build and start Compose at the same
   revision as in section 3. Check login, observation scheduling, quarantine
   and message reconciliation. Observation starts on availability and
   readiness. The time between the old sample and this boundary earns nothing.
   Check a real observed hour, private snapshot, both button faces, attachment
   retention, delete recovery and channel permissions in a prepared test guild.
   Take another verified backup after reactivation.

### Interrupted jobs and release holds

Preserve the first valid rollback copy. A reservation can be empty after an
interruption. A transaction can leave an additive schema or a complete
Firstlight intermediate. Confirm which stage is durable with the read-only
checks. For an uncommissioned file retry the cumulative command with a
**new** backup name. A commissioned file takes the verify-only path even
with `--backup`, which creates no additional snapshot. Use `backup.py` for
subsequent copies. After a busy or interrupted checkpoint isolate the file,
ensure no other connections remain and confirm WAL recovery and a successful
TRUNCATE checkpoint on a stopped writable copy before proceeding.

Wrong key, mixed identities, conflicts, broken guards, orphan rows or a
damaged archive require investigation. Keep the writer stopped. Restore the
correct secret or a verified matching copy. Preserve the affected data for
private diagnosis. Compare quarantined rows against trusted backups, including
the original body, annual rows, observations and all predecessor witnesses.
Do any reviewed repair on an isolated copy. If an origin or initial clock
is missing, prefer a verified pre-upgrade original and repeat commissioning.
Never recreate a life, drop a guard or invent history to clear a check.

## Restoring

Use a verified stand-alone copy and the matching code. Preserve the displaced
database and its own sidecars together for diagnosis. Run from the project
directory with permission to set UID 1000. Stop at any error.

```bash
set -e
docker compose stop epiphyte
python3 backup.py --verify restored-copy.db
hold="data/recovery-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -m 700 "$hold"
for part in data/epiphyte.db data/epiphyte.db-wal data/epiphyte.db-shm data/epiphyte.db-journal; do
    if test -e "$part"; then mv "$part" "$hold/"; fi
done
install -m 600 -o 1000 -g 1000 restored-copy.db data/epiphyte.db
```

For a Clearwater copy recover its own key and rerun both read-only checks
above. For pre-Firstlight and Firstlight copies use the cumulative window.
For all restores reconcile erasures requested since the snapshot and check
the expected population before any writer is permitted. Cold delivery checks
the stored destination again. Never infer observations over the gap.

For a rollback before live traffic, restore the verified **pre-upgrade**
copy with the exact previous image and configuration. Some older readers
can open the SQLite file. Their understanding of identity, time and history
is incomplete. Clearwater rejects writes from older bots through triggers.
Never point an older writer at either migration stage. Once activity has resumed, first preserve
and verify the current database, then prefer a forward repair. Reverting to
the pre-upgrade copy discards all later activity and history. That loss
requires an explicit maintainer decision. Never mix sidecars between files.

Protect snapshots, recovery directories and backups as private server data.
Include both history tables in any authorized guild erasure and account for
retained backups when restoring. Never publish real archives for review.

### Retention and deletion

Restrict recovery directories and backups to authorized operators. Encrypt
off-site copies. Legacy copies, temporary files, sidecars and filesystem
snapshots may still contain raw IDs. Give rollback copies a short explicit
expiry, for example 30 days or earlier when required. Apply it to every
replica, including off-site retention and old test restores. Preserve any
required hold under separate access controls. SQLite secure deletion and
checkpointing cannot guarantee physical erasure on storage or earlier media.
Follow the [administrative deletion procedure](docs/CLEARWATER.md#administrative-deletion)
and reapply deletions before a restore returns to service.

## Restarting / updating

Use these routine steps only after [Clearwater commissioning](#firstlight-upgrade)
or for a fresh database.

Take a backup first, so a bad deploy can be rolled back to the exact state it
started from:

```bash
docker compose exec -T epiphyte python /app/backup.py \
    epiphyte.db backup/pre-deploy-$(date -u +%Y%m%dT%H%M%SZ).db
# Select and verify the approved revision before rebuilding.
docker compose build
docker compose up -d
```

`restart: unless-stopped` means the container also comes back on its own if
it crashes or the host reboots.
