# Deploying Epiphyte

Epiphyte runs as a single isolated container, one per project, matching the
rest of the server's infra. This covers bringing it up; the container is
outbound-only (it just holds a Discord gateway connection), so there is
nothing to reverse-proxy and no ports to publish.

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

`EPIPHYTE_GUILD_ID` is optional (only useful for instant command sync in a
single test server) and can be added the same way if needed.

## 3. Bring the container up

For an existing pre-Firstlight file, complete the [upgrade](#firstlight-upgrade)
before starting the new writer. A new empty installation needs no capture.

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

The maintainer performs this once, after review and merge. Rehearse on an
isolated copy first. Preserve the previous image and its configuration.
Schedule downtime and keep ordinary backup jobs from overlapping this work.
Allow space for a verified copy, the WAL, one more copy of each live body
and a PNG per readable plant. The whole batch must fit in memory.
Read the [data model and failure cases](docs/FIRSTLIGHT.md).

1. Build the approved revision. Stop the old writer and confirm it is stopped.
   Keep the file and all SQLite sidecars together. Check the bind mount and UID.
2. Run the offline tool. It takes an exclusive new backup name, makes and
   checks a SQLite backup **before migration**, captures the population in
   one transaction, then reopens the file for verification. The standalone
   container has no network and receives no bot token.
3. Check both exit codes and both counts against the rehearsal. Repeat the
   read-only verification independently. Investigate every excluded row.
   A quarantined plant remains isolated and cannot be replaced. If later
   repaired, check its history and capture any missing origin before use.

```bash
docker build -t epiphyte-firstlight .
docker compose stop epiphyte
docker compose ps -a
snapshot="backup/pre-firstlight-$(date -u +%Y%m%dT%H%M%SZ).db"
docker run --rm --network none -v "$PWD/data:/app/data" epiphyte-firstlight \
    python /app/baseline.py epiphyte.db --backup "$snapshot"
docker run --rm --network none -v "$PWD/data:/app/data" epiphyte-firstlight \
    python /app/baseline.py epiphyte.db --verify
```

With a prepared local interpreter, the equivalents from the repository root are
`python baseline.py data/epiphyte.db --backup data/backup/pre-firstlight.db`
and `python baseline.py data/epiphyte.db --verify`. Choose a fresh name per
attempt. Trust a backup only after a successful check. An interrupted attempt
can leave a reserved empty file. Never start the old writer between capture
and activation.

4. Keep the verified original copy separately. If all checks pass, run
   `docker compose build` and `docker compose up -d` at that same revision.
   Check logs for a successful login, a scheduled tick and any quarantines.
   In a prepared test guild inspect the existing message, its description,
   the private snapshot and both button states. Check the first normal tick
   and back up the activated database. The bot itself checks the recorded
   origins before command sync or scheduling. It creates no portraits on startup.

On failure keep the writer stopped. An interruption may leave the additive
schema. A complete capture is repeatable and skips verified lives. A failed
batch publishes no partial set. Correct the cause and retry with a new backup
name. A damaged history needs investigation or a known-good restore. Never
delete a row to clear the gate.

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

For a Firstlight copy, repeat `baseline.py epiphyte.db --verify` in the
offline container above before resuming the matching writer. An older copy
requires the capture procedure before Firstlight can run.

For a rollback before live traffic, restore the verified **pre-upgrade**
copy with the previous image and configuration. An older reader can open
the additive file, but an older writer can advance lives without recording
events or archiving a predecessor. Once activity has resumed, first preserve
and verify the current database, then prefer a forward repair. Reverting to
the pre-upgrade copy discards all later activity and history. That loss
requires an explicit maintainer decision. Never mix sidecars between files.

Protect snapshots, recovery directories and backups as private server data.
Include both history tables in any authorized guild erasure and account for
retained backups when restoring. Never publish real archives for review.

## Restarting / updating

Use these routine steps only after [Firstlight commissioning](#firstlight-upgrade)
or for a fresh database.

Take a backup first, so a bad deploy can be rolled back to the exact state it
started from:

```bash
docker compose exec -T epiphyte python /app/backup.py \
    epiphyte.db backup/pre-deploy-$(date -u +%Y%m%dT%H%M%SZ).db
git pull
docker compose build
docker compose up -d
```

`restart: unless-stopped` means the container also comes back on its own if
it crashes or the host reboots.
