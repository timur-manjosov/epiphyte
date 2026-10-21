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

## Restoring

```bash
docker compose stop epiphyte
python3 /path/to/epiphyte/backup.py --verify restored-copy.db   # optional check, any Python 3.11+
cp restored-copy.db data/epiphyte.db
rm -f data/epiphyte.db-wal data/epiphyte.db-shm   # stale sidecars of the old file
chown 1000:1000 data/epiphyte.db
docker compose start epiphyte
```

Deleting the old `-wal`/`-shm` is required: they belong to the file that was
just replaced, not to the restored one.

## Restarting / updating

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
