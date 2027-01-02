# Operating Epiphyte

**Release hold.** The expected first upgrade is from a pre-Firstlight
Nord installation. This manual authorizes no changes. Record the human
technical and visual decisions, verified merge on `main`, approved
revision, host budget and separate maintenance authorization before the
window. Record a separate decision to start the writer. Keep
`EPIPHYTE_VESPER_GIF` unset or `0`. [Motion review](#motion-review)
has its own gate after a successful static release.

| Situation | Path |
| --- | --- |
| Existing Nord or known Firstlight | [Inventory](#inventory), stop, preserve, [rehearse](#firstlight-upgrade), commission once, prove restore, hold for approval |
| Already Clearwater | Inventory, stop, preserve, [verify the current format](#existing-clearwater), prove restore |
| Unexpectedly absent, empty or different data | Stop and establish the correct mount and provenance. Never initialize |
| Interrupted or uncertain | [Recovery decisions](#interrupted-jobs-and-release-holds) before any retry |
| Explicitly new installation with no predecessor | [Fresh installation](#fresh-installation) only |
| Activated | [Static checks](#static-acceptance), [backups](#backups), [operator watch](#operator-watch) |

The commands use one private Bash session on a trusted Linux Docker host
with Compose v2, GNU tools, Git and Python 3.11. The ordinary bind-mount
example uses one owner, host and container UID/GID 1000, and a private
local filesystem supporting SQLite locks, atomic rename, fsync and WAL.
Use equivalent mapped ownership under rootless Docker or user namespaces.
Verify both sides first. Do not relax permissions to fix a mapping.
Use physical absolute paths without commas or newlines. Run blocks
individually in order, never as an unattended script. Stop on any
nonzero exit, surprising count, change of path, ownership or image.
On a new shell restore the recorded values and repeat the safety checks
without recreating files. Never skip a failed step.

## Inventory

Start in the actual installed project directory. Examples assume the
standard one-service Compose project and no override. Compare with the
service manager and the previous deployment record first. Adapt the
project name, files and paths consistently if they differ. Check the
Docker context is the intended host. Use a private console with tracing
off. Never print environment dumps, full Docker inspect or expanded
Compose configuration. These may expose the token.

Supply the **full approved merge SHA** and the **independently expected
positive plant count**, including any known quarantine. Reconcile guild
identities and channels against your private inventory. A count alone
cannot identify the right file. Have the reviewed commit and trusted
updated `origin/main` available locally before stopping.

```bash
set +x
set -euo pipefail
umask 077
cd -P .
ROOT=$PWD
DATA="$ROOT/data"
DB="$DATA/epiphyte.db"
RUN=$(date -u +%Y%m%dT%H%M%SZ)
read -r -p 'Approved merge SHA: ' TARGET
read -r -p 'Expected plant count: ' EXPECTED
[[ "$TARGET" =~ ^[0-9a-f]{40}$ && "$EXPECTED" =~ ^[1-9][0-9]*$ ]]
test "$(git rev-parse --verify "$TARGET^{commit}")" = "$TARGET"
git merge-base --is-ancestor "$TARGET" refs/remotes/origin/main
test "$(git rev-parse --show-toplevel)" = "$ROOT"
test -z "$(git status --porcelain)"
PREVIOUS=$(git rev-parse HEAD)
docker context show
docker compose version
docker compose ps -a
OLD=$(docker compose ps -q epiphyte)
test -n "$OLD"
PROJECT=$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}}' "$OLD")
test -n "$PROJECT"
OLD_IMAGE=$(docker inspect -f '{{.Image}}' "$OLD")
docker image inspect -f '{{.Id}} {{.Config.User}} {{.Config.WorkingDir}}' "$OLD_IMAGE"
printf '%s\n' "$PREVIOUS" "$OLD_IMAGE" "$PROJECT" "$TARGET" "$RUN"
docker inspect -f '{{.State.Status}} {{.RestartCount}} {{.HostConfig.RestartPolicy.Name}} {{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}' "$OLD"
docker inspect -f '{{range .Mounts}}{{println .Type .Source .Destination .RW}}{{end}}' "$OLD"
MOUNT=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/app/data"}}{{.Source}}{{end}}{{end}}' "$OLD")
test -d "$DATA" && test ! -L "$DATA" || exit 1
test "$MOUNT" = "$(realpath -e "$DATA")"
test -f "$DB" && test ! -L "$DB" && test -s "$DB" || exit 1
test -f .env && test ! -L .env && test "$(stat -c %a .env)" = 600 || exit 1
id
stat -c '%u:%g %a %s %n' .env "$DATA" "$DB"
find "$DATA" -maxdepth 2 -type f -printf '%u:%g %m %s %TY-%Tm-%Td %f\n'
nproc
free -h
df -h "$DATA" "$HOME"
df -i "$DATA" "$HOME"
docker system df
docker stats --no-stream "$OLD"
docker ps -a --format '{{.Names}} {{.Image}} {{.Status}}'
ps -eo pid,uid,comm
```

Compare the deployment record, actual image ID, running source and
checkout. This fingerprint covers the flat runtime, renderer packages and
lockfile. Resolve any discrepancy, image without a trusted record or
unrecorded override first. `nord/85070cc` identifies the historical
projection. The installation's actual revision must be established
independently. A dependency snapshot comment does not identify it either.

```bash
SOURCE_CHECK=$(cat <<'PY'
from pathlib import Path
import hashlib
names = [Path("requirements.lock")]
for folder in (".", "aureole", "jadeweave", "vesper"):
    names.extend(Path(folder).glob("*.py"))
digest = hashlib.sha256()
for path in sorted(names):
    digest.update(str(path).encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
print(digest.hexdigest())
PY
)
LOCAL=$(python3 -I -B -c "$SOURCE_CHECK")
RUNNING=$(docker exec -w /app "$OLD" python -I -B -c "$SOURCE_CHECK")
test "$LOCAL" = "$RUNNING"
test "$(docker run --rm --pull=never --network none -w /app "$OLD_IMAGE" python -I -B -c "$SOURCE_CHECK")" = "$LOCAL"
```

- Confirm one intended bind, one writer, no unexpected ports or
  database tools. Review scheduled jobs, user and system timers, cron,
  backup hooks, container supervisors and other services privately.
  Check last successful encrypted backup, restore record, escrow and
  available space on **each** destination. Verify the last standalone
  copy. Investigate stale snapshots or a failing hook before maintenance.
- Check quotas and competing services as well as total memory. Use the
  [host budget](#host-budget). Allow for container builds, WAL growth,
  temp files, one origin body and PNG per missing witness, indexes,
  stopped originals, rehearsal, post-upgrade snapshots and test restores.
  Retain space for a failed attempt and a new backup. Recheck at each
  boundary. An almost full disk is a hold.
- Check [key provisioning](#activity-key) and the approved environment
  before the window. Keep a recoverable, protected copy of the exact old
  configuration, launch arguments and credentials separately. Never add
  them to Git, a review archive or a data backup.

## Activity key

The token stays in the server's owner-only `.env`, edited privately without
shell history or backup files. Use `EPIPHYTE_TOKEN` for the token.
`EPIPHYTE_GUILD_ID` is optional cleanup of legacy guild command copies.
Keep motion off. Do not source `.env`. The maintenance commands never
pass it to a container. Keep unrelated variables out of that file.

Use a protected directory **outside** the checkout and build context.
Export only the host path for Compose. Preserve it for future Compose
operations. Existing installations may already have the protected
`./secrets/epiphyte.key` path excluded by `.dockerignore`. Use the same
original bytes from escrow if moving. Never issue a new key for an
existing Clearwater file or a retry.

```bash
OPS="$HOME/.epiphyte-ops"
export EPIPHYTE_KEY_SOURCE="$OPS/epiphyte.key"
```

**One-time state change for an installation that has never had a key.**
Skip the entire next block for a restore or an already provisioned key.
Confirm the location is outside the tree, accessible to the Docker
daemon and privately owned. Use the mapped owner.

```bash
mkdir -p -m 700 -- "$OPS"
test ! -L "$OPS" && test "$(stat -c '%u:%a' "$OPS")" = "$(id -u):700" || exit 1
python3 -I -B - "$EPIPHYTE_KEY_SOURCE" <<'PY'
import os, secrets, sys
from pathlib import Path
path = Path(sys.argv[1])
fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
with os.fdopen(fd, "wb") as stream:
    stream.write(secrets.token_bytes(32))
    stream.flush()
    os.fsync(stream.fileno())
directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
try:
    os.fsync(directory)
finally:
    os.close(directory)
PY
```

An existing path causes failure. Keep the original and investigate.
Escrow and independently recover this **exact** binary secret using
separate encrypted storage. No newline, hex, text or key material in
arguments, environment, database, build layers or logs. `identity.read_key`
requires a readable regular file with no group or world permissions,
exactly 32 bytes and more than one distinct byte. The check cannot
certify entropy. Commissioning binds a verifier to the database.
Compose mounts the source read-only at `/run/secrets/epiphyte_key`.
Check owner and mapping explicitly, even when the file mode looks
right. See [identity and retention](docs/CLEARWATER.md#identity-and-retention).

## Stop and preserve

**Service interruption and local state changes.** Pause backup jobs and
all automatic deployment or restart mechanisms outside Compose. Wait for
existing copies and readers. Pin the old image locally and record the
rollback reference, image ID, previous revision, project and restart
policy somewhere durable and private. Use a protected recovery directory.
In this example `OPS` is outside the checkout on protected storage.
A local second directory alone cannot survive loss of the host.

```bash
test ! -L "$EPIPHYTE_KEY_SOURCE" && test -f "$EPIPHYTE_KEY_SOURCE" || exit 1
stat -c '%u:%g %a %s %n' "$OPS" "$EPIPHYTE_KEY_SOURCE"
test "$(stat -c '%a:%s' "$EPIPHYTE_KEY_SOURCE")" = 600:32
WINDOW="$OPS/$RUN"
mkdir -m 700 -- "$WINDOW"
ROLLBACK_IMAGE="epiphyte-local:before-$RUN"
if docker image inspect "$ROLLBACK_IMAGE" >/dev/null 2>&1; then exit 1; fi
docker image tag "$OLD_IMAGE" "$ROLLBACK_IMAGE"
test "$(docker image inspect -f '{{.Id}}' "$ROLLBACK_IMAGE")" = "$OLD_IMAGE"
docker update --restart=no "$OLD"
docker compose stop --timeout 10 epiphyte
docker compose ps -a
test "$(docker inspect -f '{{.State.Running}} {{.State.OOMKilled}} {{.State.ExitCode}} {{.HostConfig.RestartPolicy.Name}}' "$OLD")" = 'false false 0 no'
```

Check the shutdown log privately for closed connections and the WAL
result. A busy checkpoint can exit zero with committed pages still
in WAL. Check for open files with sufficient host access, for example
`sudo lsof +D "$DATA"` where installed. No matching handles should
remain. Distinguish no matches from errors. Recheck timers, other
containers and processes. A forced kill, busy reader or unexplained
exit needs [recovery review](#interrupted-jobs-and-release-holds).
Leave automatic restarts disabled through every hold.

**Protect the stopped family before any open.** Keep the original in
place. The tar is an additional private forensic record of one fully
stopped state. All operational copies below use SQLite's backup API.

```bash
test -s "$DB"
parts=()
for suffix in '' -wal -shm -journal; do
    part="epiphyte.db$suffix"
    test ! -L "$DATA/$part"
    if test -e "$DATA/$part"; then
        test -f "$DATA/$part"
        parts+=("$part")
        stat -c '%u:%g %a %s %n' "$DATA/$part"
    fi
done
tar -cf "$WINDOW/stopped.tar" -C "$DATA" -- "${parts[@]}"
tar -df "$WINDOW/stopped.tar" -C "$DATA" -- "${parts[@]}"
chmod 700 "$DATA"
for part in "${parts[@]}"; do chmod 600 "$DATA/$part"; done
```

## Target image

**Change the checkout and build the approved code.** This step needs a
reviewed upstream base and pinned packages available to the builder.
Keep the build environment separate from every data operation. A mutable
`python:3.11-slim` tag alone cannot identify a tested interpreter or
native libraries. Record the approved base digest, package sources and
actual image ID. Build from a clean Git export without mounts, secrets
or local working files. The explicit allowlist in `.dockerignore` also
excludes private state and development tools. An operator must prove
the unmodified Dockerfile and image on the target architecture. The
Cloud test substituted a local offline runtime for the unavailable base,
dependency install and user creation.

```bash
test -z "$(git status --porcelain)"
git switch --detach "$TARGET"
test "$(git rev-parse HEAD)" = "$TARGET"
mkdir -m 700 -- "$WINDOW/source"
git archive --format=tar "$TARGET" | tar -xf - -C "$WINDOW/source"
compose_epiphyte() {
    docker compose -p "$PROJECT" --project-directory "$ROOT" -f "$ROOT/docker-compose.yml" "$@"
}
compose_epiphyte config --quiet
test "$(compose_epiphyte config --services)" = epiphyte
TAG=$(compose_epiphyte config --images)
test -n "$TAG"
docker build --label "org.opencontainers.image.revision=$TARGET" --tag "$TAG" "$WINDOW/source"
IMAGE=$(docker image inspect -f '{{.Id}}' "$TAG")
test "$(docker image inspect -f '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$IMAGE")" = "$TARGET"
docker image inspect -f '{{.Id}} {{.Config.User}} {{.Config.WorkingDir}} {{.Config.Cmd}}' "$IMAGE"
test "$(docker run --rm --pull=never --network none -w /app "$IMAGE" python -I -B -c "$SOURCE_CHECK")" = "$(cd "$WINDOW/source" && python3 -I -B -c "$SOURCE_CHECK")"
docker run --rm --pull=never --network none "$IMAGE" python -I -B -c '
import sys, sqlite3, PIL, discord
print(sys.version, sqlite3.sqlite_version, PIL.__version__, discord.__version__)
'
docker run --rm --pull=never --network none "$IMAGE" python -m pip check
```

Expect `appuser`, `/app/data`, `python /app/bot.py`, one service,
matching source and lock, approved versions and no broken requirements.
Use `IMAGE` by ID for each offline call. If Docker cannot supply those
prerequisites, stop. The direct Python alternative below requires a
separately approved, equivalent environment.

### Offline tools

Set up one short-lived **network-isolated** container per operation.
These calls do not use Compose `env_file`, Gateway, REST, the live token
or an orchestrated restart. `--mount` requires an existing path. The
image's working directory resolves every relative database path inside
the mounted directory.

```bash
offline_epiphyte() {
    local volume=$1
    shift
    docker run --rm -i --pull=never --network none \
        --mount "type=bind,src=$volume,dst=/app/data" \
        --mount "type=bind,src=$EPIPHYTE_KEY_SOURCE,dst=/run/secrets/epiphyte_key,readonly" \
        "$IMAGE" python "$@"
}
check_mount() {
    offline_epiphyte "$1" -I -B -c '
import os, stat, sys
from pathlib import Path
sys.path.insert(0, "/app")
import identity
key = Path("/run/secrets/epiphyte_key")
root = Path.cwd()
assert root == Path("/app/data") and os.geteuid() == os.getegid() == 1000
assert not os.getenv("EPIPHYTE_TOKEN") and os.getenv("EPIPHYTE_REQUIRE_EXISTING") == "1"
assert key.stat().st_uid == 1000 and not os.access(key, os.W_OK)
assert stat.S_IMODE(key.stat().st_mode) == 0o600 and len(identity.read_key()) == 32
assert root.stat().st_uid == 1000 and stat.S_IMODE(root.stat().st_mode) == 0o700
assert os.access(root, os.W_OK | os.X_OK)
print("Private key readable, data writable, UID and GID 1000")
'
}
verify_installation() {
    local volume=$1 file=$2
    offline_epiphyte "$volume" /app/backup.py --verify "$file" || return 1
    offline_epiphyte "$volume" /app/clearwater.py "$file" --verify --expect-plants "$EXPECTED" || return 1
    offline_epiphyte "$volume" /app/baseline.py "$file" --verify
}
check_mount "$DATA"
```

Expect the one mount confirmation. Resolve file labels and ownership
on the host if necessary. Check both the bind and Compose secret on
that platform with a token-free staging configuration. The private
database directory must allow creation of sidecars. Keep the application
code read-only to the service.

## Firstlight upgrade

### One cumulative window through Clearwater

Use this route only for an existing uncommissioned population. For
Clearwater use [existing Clearwater](#existing-clearwater) instead.
No second migration or separate `baseline.py --backup` is needed.
Read [Firstlight](docs/FIRSTLIGHT.md) and [Clearwater](docs/CLEARWATER.md).
The later display editions add no schema, key or asset mount.

**State changes on separate copies.** Create a unique private window on the
verified data mount. Use a fresh name for each run. Keep the original copy
and the automatic rollback backup separate. These checks assume `EXPECTED`,
`RUN`, `DATA` and the tools above in the same shell.

```bash
HOLD="window-$RUN"
mkdir -m 700 -- "$DATA/$HOLD"
ORIGINAL="$HOLD/original.db"
TRIAL="$HOLD/trial/epiphyte.db"
BEFORE="$HOLD/pre-upgrade.db"
offline_epiphyte "$DATA" /app/backup.py --verify epiphyte.db
offline_epiphyte "$DATA" /app/backup.py epiphyte.db "$ORIGINAL"
offline_epiphyte "$DATA" /app/backup.py --verify "$ORIGINAL"
offline_epiphyte "$DATA" /app/backup.py "$ORIGINAL" "$TRIAL"
offline_epiphyte "$DATA" /app/backup.py --verify "$TRIAL"
```

Verify the trusted previous standalone copy with the same `backup.py
--verify` invocation using its relative filename. Keep a verified,
encrypted copy of `ORIGINAL` on separate protected storage before any
upgrade. Test recovery from that storage. Confirm the original population
and the actual previous image on **another** isolated copy. The following
uses the `85070cc` Nord storage API. Confirm the installed version has
this API. For a different prior version use its reviewed offline loader.
Never mount a migrated file under the old writer.

```bash
offline_epiphyte "$DATA" /app/backup.py "$ORIGINAL" "$HOLD/old-reader/epiphyte.db"
docker run --rm --pull=never --network none \
    --mount "type=bind,src=$DATA/$HOLD/old-reader,dst=/app/data" \
    "$OLD_IMAGE" python -I -B -c '
import sys
from contextlib import closing
sys.path.insert(0, "/app")
import storage
with closing(storage.Storage("epiphyte.db")) as store:
    healthy, blocked = store.load_all_states()
    store.load_all_yearly_rings()
    print("Readable", len(healthy), "blocked", len(blocked))
    if blocked or len(healthy) != int(sys.argv[1]):
        raise SystemExit(1)
' "$EXPECTED"
```

Require the expected number of readable lives and zero blocked.
A quarantined life stays protected. A discrepancy goes to the maintainer.
Run the entire cumulative path and a verified restoration on the trial.

```bash
offline_epiphyte "$DATA" /app/clearwater.py "$TRIAL" \
    --backup "$HOLD/trial-before.db" --expect-plants "$EXPECTED"
offline_epiphyte "$DATA" /app/backup.py --verify "$HOLD/trial-before.db"
verify_installation "$DATA" "$TRIAL"
offline_epiphyte "$DATA" /app/backup.py "$TRIAL" "$HOLD/trial-after.db"
offline_epiphyte "$DATA" /app/backup.py "$HOLD/trial-after.db" "$HOLD/trial-restore/epiphyte.db"
verify_installation "$DATA" "$HOLD/trial-restore/epiphyte.db"
du -sh "$DATA/$HOLD"
df -h "$DATA"
```

Require `ok`, `Clearwater v1 verified N plants. Quarantined 0.` and
`Verified N readable plants. Quarantined and excluded 0.` for the
independently expected N. Check disk and memory reserves again. The
rehearsal has its own wall-clock capture time. Never promote its portrait
batch by copying it over the original.

**Write to the stopped original.** Require the same untouched source,
exclusive access, verified recovery points and explicit go-ahead for
this step. This is the single cumulative command.

```bash
offline_epiphyte "$DATA" /app/clearwater.py epiphyte.db \
    --backup "$BEFORE" --expect-plants "$EXPECTED"
offline_epiphyte "$DATA" /app/backup.py --verify "$BEFORE"
verify_installation "$DATA" epiphyte.db
```

The count guard runs before the requested action and against its result.
For a recognized uncommissioned database the tool reserves the new name
exclusively, makes and verifies a standalone backup, adds Firstlight
tables, captures missing baselines as a batch and independently verifies
the readable history. It then commissions format 1 in one transaction
including identity conversion, clock initialization and guards. TRUNCATE
and an independent reopen follow. Preserve both originals. Do not retry
with the same name. The old moisture sample survives. The Nord portrait
uses legacy decay at capture time. The interval to activation earns zero
observed seconds. No missing history can be inferred from that gap.

Use the same healthy and blocked count checks as on the rehearsal.
`baseline.py --verify` excludes unreadable bodies and can exit zero
with exclusions. `clearwater.py --verify` exits nonzero on any quarantine.
Compare intact guilds, stored bodies and completed years with the trusted
original, then [prove restoration](#prove-restoration).

For the reviewed Nord schema run this additional read-only comparison
**before activity resumes**. It compares all original rows in memory,
including guild bindings and yearly records, checks the converted columns
and starting clocks and prints no row data. A different schema needs
explicit reconciliation. Do not waive missing or unexplained extra rows.

```bash
offline_epiphyte "$DATA" -I -B - "$ORIGINAL" "$BEFORE" <<'PY'
from contextlib import closing
import sqlite3, sys
sys.path.insert(0, "/app")
import backup, identity, ledger
def read(name):
    return closing(sqlite3.connect(backup.read_only_uri(name), uri=True))
key = identity.read_key()
with read(sys.argv[1]) as source, read(sys.argv[2]) as saved, read("epiphyte.db") as current:
    people = {t: (domain, name) for domain, (t, name) in ledger.PEOPLE.items()}
    for table in ("plant_state", "yearly_ring", "daily_activity", "guild_command_cleanup", *people):
        query = f"SELECT * FROM {table} ORDER BY rowid"
        rows = source.execute(query)
        columns = [c[0] for c in rows.description]
        for row, copy, new in zip(rows, saved.execute(query), current.execute(query), strict=True):
            if row != copy:
                raise SystemExit("Different original")
            expected = list(row)
            if table in people:
                domain, name = people[table]
                index = columns.index(name)
                guild = row[columns.index("guild_id")]
                expected[index] = identity.pseudonym(key, domain, guild, row[index])
            if tuple(expected) != new:
                raise SystemExit("Unexplained legacy difference")
    for guild, last in current.execute("SELECT guild_id,last_update FROM plant_state"):
        c = ledger.clock(current, guild)
        if (c.wall, c.elapsed, c.sample, c.ticks) != (last, 0, 0, 0):
            raise SystemExit("Unexpected observation boundary")
print("Checked original rows, conversions and initial clocks")
PY
```

On Firstlight inputs also compare every pre-existing `plant_portrait`
and `life_event` row with the original by guild, generation and kind
including event step and captured bytes. Only previously missing, valid
baseline pairs may be added. Protect every earlier witness.

### Existing Clearwater

**Alternate entry for an already commissioned file.** Use the same
inventory, stop, preservation and verified target. Use the original key.
Set `HOLD="window-$RUN"` and create that new private directory once
as above. Verify first. A repeated `--backup` on recognized format 1
only verifies, creates no new backup and does not complete a missed
checkpoint. Use the explicit recovery step below if one is needed.

```bash
verify_installation "$DATA" epiphyte.db
offline_epiphyte "$DATA" /app/backup.py epiphyte.db "$HOLD/pre-deploy.db"
verify_installation "$DATA" "$HOLD/pre-deploy.db"
```

### Prove restoration

**Write separate copies only.** Check the new snapshot, restore to a
clean directory and verify both layers on the restored file. Keep one
encrypted copy off-host. Repeat from the off-host copy and separately
recovered key before accepting recoverability. Test the actual storage
and escrow process, including any erasures after the snapshot.

```bash
POST="$HOLD/current.db"
RESTORED="$HOLD/restored/epiphyte.db"
test ! -e "$DATA/$POST" && test ! -e "$DATA/$RESTORED" || exit 1
offline_epiphyte "$DATA" /app/backup.py epiphyte.db "$POST"
verify_installation "$DATA" "$POST"
offline_epiphyte "$DATA" /app/backup.py "$POST" "$RESTORED"
verify_installation "$DATA" "$RESTORED"
offline_epiphyte "$DATA" -I -B - "$POST" "$RESTORED" <<'PY'
import sqlite3, sys
from contextlib import closing
sys.path.insert(0, "/app")
import backup, ledger
def read(name):
    return closing(sqlite3.connect(backup.read_only_uri(name), uri=True))
with read("epiphyte.db") as main, read(sys.argv[1]) as saved, read(sys.argv[2]) as restored:
    for name in (*ledger.PROTECTED, "clearwater", "guild_command_cleanup"):
        sql = f"SELECT rowid,* FROM {name} ORDER BY rowid"
        for a,b,c in zip(main.execute(sql), saved.execute(sql), restored.execute(sql), strict=True):
            if not (a == b == c):
                raise SystemExit("Different restore")
print("Current, saved and restored rows agree")
PY
```

Expect equal rows, the expected readable count and zero unresolved
quarantines. SQLite may change page headers when backing up. Compare
logical contents. Check the original backups still verify. Stop here
until the [writer release](#writer-release) is separately authorized.

### Direct Python maintenance

Choose one environment. For a prepared local installation use the same
stopped source, release checkout, pinned interpreter, secret, counts,
protection, trial, retry rules and restore requirements. Use network
isolation at the host level and unset the bot token. From the approved
checkout this is the equivalent Nord command sequence after preserving
the original and verifying the previous reader. `DATA` is the absolute
data directory. Never run this after the Docker sequence.

```bash
unset EPIPHYTE_TOKEN EPIPHYTE_VESPER_GIF
export EPIPHYTE_KEY_FILE="$EPIPHYTE_KEY_SOURCE"
export EPIPHYTE_REQUIRE_EXISTING=1
DIR="$DATA/window-$RUN"
mkdir -m 700 -- "$DIR"
check_python_copy() {
    python backup.py --verify "$1" || return 1
    python clearwater.py "$1" --verify --expect-plants "$EXPECTED" || return 1
    python baseline.py "$1" --verify
}
python backup.py --verify "$DB"
python backup.py "$DB" "$DIR/original.db"
python backup.py --verify "$DIR/original.db"
python backup.py "$DIR/original.db" "$DIR/trial/epiphyte.db"
python clearwater.py "$DIR/trial/epiphyte.db" --backup "$DIR/trial-before.db" --expect-plants "$EXPECTED"
python backup.py --verify "$DIR/trial-before.db"
check_python_copy "$DIR/trial/epiphyte.db"
python backup.py "$DIR/trial/epiphyte.db" "$DIR/trial-restore/epiphyte.db"
check_python_copy "$DIR/trial-restore/epiphyte.db"
```

**State change on the original only after approval of the rehearsal.**

```bash
python clearwater.py "$DB" --backup "$DIR/pre-upgrade.db" --expect-plants "$EXPECTED"
python backup.py --verify "$DIR/pre-upgrade.db"
check_python_copy "$DB"
python backup.py "$DB" "$DIR/current.db"
check_python_copy "$DIR/current.db"
python backup.py "$DIR/current.db" "$DIR/restored/epiphyte.db"
check_python_copy "$DIR/restored/epiphyte.db"
```

Run the same read-only row comparisons above from `DATA` with the absolute
checkout path in place of `/app` and the corresponding relative files.
Check the installed local writer starts in the intended data directory
with `EPIPHYTE_REQUIRE_EXISTING=1`. Keep it stopped pending approval.

## Interrupted jobs and release holds

Preserve the **first valid rollback copy**, even if a later attempt makes
another. Stop writers and keep each database with its own sidecars. Keep
the matching code, key and records. Determine the durable prefix from
the independent checks and a private copy. Tables alone prove little.
Use `backup.py --verify` for nonempty pages and SQLite integrity.
`clearwater.py --verify --expect-plants N` checks the key, ledger and
loadable states. `baseline.py --verify` checks readable history. Treat
any unexplained disagreement as a hold.

| Last known boundary | Durable authority and permitted next step |
| --- | --- |
| Before backup or exclusive reservation only | Original family. A zero-byte reservation has no pages. Never use it to restore. Verify the untouched source and start with a fresh name. |
| During online backup | Preserve the original and any previous good copy. Ignore temp files and incomplete reservations. Verify independently before considering any named copy. |
| Verified original, before capture | Preserve that rollback point. Confirm an uncommissioned source and use a new name. |
| Interrupted schema or Firstlight batch | Additive schema may remain. An interrupted batch rolls back as a unit. Compare every pre-existing pair with the preserved source. Only supported missing pairs can be filled by the cumulative retry. |
| Firstlight committed, before Clearwater | Require intact origins and unconverted identity columns. Retry cumulatively with a fresh path. Preserve the earlier, genuinely pre-upgrade backup. |
| During conversion or guard installation | The transaction rolls back or exists in full. Resolve which on a copy. An uncommissioned, consistent intermediate permits a fresh retry. A mixed state stays stopped. |
| Commit before checkpoint, busy checkpoint, or failed final reopen | Current main **and committed WAL** are authoritative. Remove readers, verify key, counts and history. Rehearse the explicit checkpoint below on an isolated copy of that stopped family. No repeated conversion. |
| Startup or cold handle failure | Preserve the committed database. Fix mount, ownership, key or resource problem and verify it. No implicit initialization. |
| Historical transfer or first later step | Reopen with matching code. Compare the entire old or new generation, origins, final witness, clock and sample. Keep the last complete transaction. Never replay a committed step or synthesize the missing interval. |
| Disk full, I/O error, forced kill, missing evidence | Stop. Preserve all families. Restore headroom, inspect on a copy and identify the durable stage before a stage-specific retry. A failed directory sync needs independent verification even if a file is visible. |
| Wrong key, mixed identity types, conflict, damaged witness, orphan, broken guard or unexpected quarantine | Remain stopped. Recover the exact secret or compare against a verified matching copy. Never regenerate history, replace a life with a seed or remove guards. |

**Explicit stopped recovery only.** Once format 1 has been established
and all readers and writers are gone, test first on a separate writable
restore of the whole matching family. Set `VOLUME` to its absolute
directory. After a successful rehearsal and approval repeat on `DATA`.
For Python use `python clearwater.py "$DB" --checkpoint --expect-plants "$EXPECTED"`
under the same conditions.

```bash
verify_installation "$VOLUME" epiphyte.db
offline_epiphyte "$VOLUME" /app/clearwater.py epiphyte.db --checkpoint --expect-plants "$EXPECTED"
verify_installation "$VOLUME" epiphyte.db
```

Require zero blocked, completed WAL truncation and independent verification.
For a known **uncommissioned** interrupted case only, use a unique new
`--backup` name, preserve earlier attempts and repeat every check including
the test restore. A missing marker on an otherwise converted ledger is
an inconsistency. Never infer that a failed verification means Nord.

Quarantine protects the exact stored record from normal writes. Check
healthy and quarantined counts separately. Compare the body, clock,
samples, annual rows, identity consistency, origin/final witnesses and
predecessors against trusted backups. Test a reviewed recovery on a copy.
Missing origin or clock evidence may require a verified earlier original.
An exception to the zero-unresolved rule belongs to the maintainer alone.
Record scope and risks privately before any activation.

## Fresh installation

**Only for an independently confirmed new installation, with no old
data, key, mounts or backups.** A lost volume, empty directory after a
restart, or a zero-byte SQLite file requires investigation. Compose
refuses to create a missing data bind. Its installed writer requires an
existing authenticated database even on a restart. An empty commissioned
installation still needs the correct mount and inventory.

After the same approvals, obtain a clean checkout with verified
`origin/main`. Work as the mapped owner. Set `ROOT`, `DATA`, `DB`, `RUN`,
`TARGET` and validate the target using the inventory block. Skip the
old-service, old-image and population commands. Set `EXPECTED=0` and
`PROJECT=epiphyte` only after ruling out a project or container name
conflict. Set `SOURCE_CHECK` using the definition in the inventory.
Check out the approved SHA, create the private `.env` with an editor
and mode 0600, provision and escrow the fresh key, then create the
following new directories. Existing paths are a hold.

```bash
WINDOW="$OPS/$RUN"
mkdir -m 700 -- "$WINDOW" "$DATA"
```

Complete [target image](#target-image) and [offline tools](#offline-tools)
first. Commission the new empty schema offline through the same
`Storage.start` operation used on a first local boot. This creates no
guild or plant and has no access to the bot token.

```bash
offline_epiphyte "$DATA" -I -B -c '
import os, sys
from contextlib import closing
from pathlib import Path
sys.path.insert(0, "/app")
import identity, storage
path = Path("epiphyte.db")
if any(Path.cwd().iterdir()):
    raise SystemExit("Expected a new empty volume")
key = identity.read_key()
os.umask(0o077)
path.touch(mode=0o600, exist_ok=False)
with closing(storage.Storage(str(path))) as store:
    healthy, blocked = store.start(key)
    if healthy or blocked:
        raise SystemExit("Unexpected population")
'
verify_installation "$DATA" epiphyte.db
HOLD="window-$RUN"
mkdir -m 700 -- "$DATA/$HOLD"
```

Require zero plants and zero blocked. [Prove restoration](#prove-restoration)
and wait for [writer release](#writer-release). An administrator must
confirm the first binding after activation. Never repeat the empty boot.

## Restoring

**Before any new production activity** a rollback can return to the
verified original with the **exact prior** image, code and configuration.
Use `ORIGINAL` or the first verified true pre-upgrade backup. A later
intermediate may already be Firstlight. Never run the old writer against
a partially upgraded or commissioned file. Even a reader that seems to
work does not establish writer compatibility.

**After activation** assume there may be newer life. Stop, preserve
the entire current family, make and verify a current independent backup
first. Keep the matching key. Prefer a compatible forward repair on a
copy. If verification fails, keep all current bytes, WAL and recovery
points for private investigation. Do not silently restore an older
generation. Any loss of later history, deliveries or activity requires
an explicit, informed maintainer decision. Reconcile requests for
erasure and any public posts created since the chosen snapshot.

### Controlled replacement

**Destructive cutover.** Require a specific approval, stopped writers
and automation, the isolation checks above, a verified source, a tested
restore on separate storage and a recorded recovery plan. Keep the
displaced state and each set of sidecars together. Use a new private
directory on the **same filesystem** as `DATA`. The sample below restores
a closed, verified standalone snapshot from a protected subdirectory
of the mounted volume. Use a reviewed, ordinary file within that
directory with no symlinks or sidecars. No overlapping operations.
Reapply authorized erasures before service. Set `COPY` to the approved
relative path, for example `COPY="$HOLD/current.db"` for a Clearwater
copy. Verify the number expected **at that recovery point**.

```bash
test -s "$DATA/$COPY" && test ! -L "$DATA/$COPY" || exit 1
test "$(realpath -e "$DATA/$COPY")" = "$DATA/$COPY"
test "$COPY" != epiphyte.db
for suffix in -wal -shm -journal; do
    test ! -e "$DATA/$COPY$suffix" && test ! -L "$DATA/$COPY$suffix" || exit 1
done
RECOVERY="restore-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -m 700 -- "$DATA/$RECOVERY"
mkdir -m 700 -- "$DATA/$RECOVERY/displaced"
offline_epiphyte "$DATA" /app/backup.py --verify "$COPY"
offline_epiphyte "$DATA" /app/backup.py "$COPY" "$RECOVERY/verified.db"
offline_epiphyte "$DATA" /app/backup.py --verify "$RECOVERY/verified.db"
```

For Clearwater require `verify_installation "$DATA" "$RECOVERY/verified.db"`
with the matching escrowed key and both count checks. For Nord use the
prior image's isolated readback above on a copy of the proposed file.
Confirm the expected plants, body and year data. Rehearse this cutover
on a disposable copy. On interruption leave everything stopped, locate
each part, complete preservation and account for both states first.
Never attach a displaced WAL to the staged file.

```bash
for suffix in '' -wal -shm -journal; do
    part="epiphyte.db$suffix"
    test ! -L "$DATA/$part"
    if test -e "$DATA/$part"; then
        mv -- "$DATA/$part" "$DATA/$RECOVERY/displaced/$part"
    fi
done
test ! -e "$DB"
mv -- "$DATA/$RECOVERY/verified.db" "$DB"
chmod 600 "$DB"
sync -f "$DATA"
offline_epiphyte "$DATA" /app/backup.py --verify epiphyte.db
```

For Clearwater verify the installed file again with its own key, both
verifiers and the current expected population. Reconcile uncertain posts
and load the latest PNG even when motion has been disabled. A pre-Clearwater
restore going forward requires the complete cumulative window.

For an approved Nord rollback **before** the new writer has run, if the
old stopped container still exists unchanged, verify its ID, image,
mount, configuration, source and sole access again. Restore the original
checkout and environment. The following assumes the recorded original
restart policy was `unless-stopped`. The last line **starts the old
writer** and needs separate authorization. If the original container
no longer exists, re-create it only from the retained image ID and
recorded deployment configuration after a separate review.

```bash
test "$(docker inspect -f '{{.State.Running}} {{.Image}}' "$OLD")" = "false $OLD_IMAGE"
test "$(docker image inspect -f '{{.Id}}' "$ROLLBACK_IMAGE")" = "$OLD_IMAGE"
git switch --detach "$PREVIOUS"
test "$(git rev-parse HEAD)" = "$PREVIOUS"
test "$(python3 -I -B -c "$SOURCE_CHECK")" = "$LOCAL"
docker update --restart=unless-stopped "$OLD"
docker start "$OLD"
```

Check login, old configuration, expected population, messages and the
next verified backup. Record the rollback. No automatic fallback.

### Retention and deletion

Restrict all recovery directories, backups and logs to authorized
operators. Encrypt off-host copies. Legacy files, temp copies, sidecars
and snapshots may contain raw IDs. Apply a short explicit expiry,
for example 30 days or earlier where required, to every replica,
including failed rehearsals and off-site retention. Preserve required
holds separately. Secure deletion and checkpointing cannot guarantee
physical erasure on storage or earlier media. Include the two history
tables in any authorized guild erasure. Follow the
[administrative deletion procedure](docs/CLEARWATER.md#administrative-deletion)
and reapply deletions before a restore returns to service.

## Host budget

Determine the population and resource envelope **before** accepting a
limit. There is no measurement of the actual VPS. Local Lucent engineering
runs used four CPU equivalents of quota and 16 GiB on a shared Linux
host. Treat the following process RSS peaks as sizing evidence for
specific synthetic workloads. They include Python, native allocations
and fixtures. They omit the host, other containers, much of the page
cache and real platform traffic. They are neither minimum RAM nor
guaranteed maxima.

| Workload in an independent interpreter | Earlier trial, MiB | Confirmation pair, MiB | Six profile runs, MiB |
| --- | ---: | ---: | ---: |
| 16 / 64 / 256 routes, mostly closed seeds, restarts, repairs, motion off and on | 127 / 181 / 291 | 137 / 205 / 309 | 151 / 205 / 309 |
| 16 mixed plants over 12 observed hours | 179 | 222 | 230 |
| Readers with alternating large and dense hosts and two PNG jobs | 222 | 227 | 235 |
| Cumulative migration, synthetic service and restore | 481 | 511 | 540 |
| Multiple private load cases including two large resident bodies, a writing step, two paints and optional GIF | 611 | 631 | 631 |

High-water marks are rounded up to whole MiB. The last column takes
the largest of [six runs](docs/LUCENT.md#sizing-across-six-laboratory-runs)
including the pair at `9094660`. Migration here covers one worker.
The [full process tree](docs/LUCENT.md#memory-and-disk-during-a-stopped-rehearsal)
also needs room for checks and interrupted children. Check settled RSS
after each block and after closing. A flat peak can hide a rising floor.

The last row is a sequence of different cases in one interpreter.
The animation shares one of the two painter slots. Two GIFs never run
together. The 256-route cohort is deliberately young. Guild count is a
poor proxy for memory. All usable bodies, epiphytes, clocks and activity
maps stay resident. Long histories affect startup and verification.
Additional peaks include SQLite connections and page caches, a new body
while the previous one is still referenced, up to eight private reads,
two native painters, up to eight pending media keys, the 8 MiB PNG
cache, encoded attachments, collection and allocator retention.
Plan disk for the WAL, backup and restore together. A 17.21 MiB
original led to 266 MiB in files including an extra copy for a fault
test. Measure each volume. Freeing a Python object may leave RSS high.

Check file descriptor headroom as well. In all six population runs
the settled local client had 17 / 65 / 257 SQLite connections and
41 / 137 / 521 open descriptors with 16 / 64 / 256 routes respectively.
Each stop left zero database handles and six process descriptors.
These are samples with a local transport. Allow for actual network
sockets, logs, transient readers, journals and backup files. Check the
soft and hard `Max open files` entries in `/proc/<pid>/limits` for the
service process and count `/proc/<pid>/fd` entries during rehearsal
without collecting their targets. A limit at or below the observed
need, or too little room for bursts, requires a new sizing decision.

Use **four available CPU equivalents and 2 GiB available to the service**
as a starting rehearsal envelope for a population no heavier than the
measured mixes. Rehearse all concurrent maintenance as well.
Allow additional host RAM for the OS, Docker and other jobs. A 2 GiB
machine with other services cannot promise that envelope. Measure larger
or denser populations separately. A smaller host or a two-CPU quota
needs its own successful pressure, latency, backup and restart rehearsal
before approval. More cores cannot by themselves remove Python or
SQLite serialization.

1. Rehearse on isolated storage with the approved runtime, matching CPU
   quota and representative body distribution. Include startup, a busy
   observed hour, private bursts, two cold images, backups, restore,
   checkpoint and shutdown. Test motion separately. Record peak
   **cgroup usage**, per-process RSS, WAL growth and free space under
   competing host load. Check throttled time, memory events and p95,
   p99 where supported, worst pauses and completed work.
2. As a conservative planning rule choose at least twice the measured
   combined high-water mark with room for growth and the next largest
   simultaneous allocation. Revise upward if that exceeds the trial
   envelope. Recheck under the proposed limit. Keep the bot stopped if
   the measured need plus host reserve cannot be met. No unmeasured hard
   limit is shipped.
3. **Optional operator change**, after approving concrete values.
   Use the same Compose files and environment for every later operation.
   Example for a host able to supply the above envelope. Record
   the override with the project configuration. Do not copy these values
   to a smaller host.

```bash
LIMITS="$WINDOW/limits.yml"
( set -C; cat > "$LIMITS" <<'YAML'
services:
  epiphyte:
    cpus: 4.0
    mem_limit: 2g
YAML
)
compose_epiphyte() {
    docker compose -p "$PROJECT" --project-directory "$ROOT" \
        -f "$ROOT/docker-compose.yml" -f "$LIMITS" "$@"
}
compose_epiphyte config --quiet
test "$(compose_epiphyte config --images)" = "$TAG"
```

Verify the applied Docker fields and effective cgroup limits after
startup. The example corresponds to 4000000000 NanoCPUs and 2147483648
bytes. On cgroup v2 check `cpu.max` (quota divided by period),
`memory.max`, `memory.current`, `memory.peak` where available and
`memory.events` in the actual service cgroup and parent constraints.
Confirm controller delegation on rootless hosts. Check the engine with
`docker info --format '{{.CgroupDriver}} {{.CgroupVersion}} {{.CPUCfsQuota}} {{.MemoryLimit}}'`.
In the offline restart trial Docker stored both requested limits,
but the engine reported `none 2 false false`. The process saw the
shared 16 GiB parent and its four-CPU quota. This did not test a
2 GiB service limit. If enforcement is missing or the process sees
an unexpected group, resolve it and repeat the sizing trial before
relying on a cap. Offline `docker run` tools do not inherit service
limits. Budget and test those separately.

## Writer release

**Human hold before any Gateway connection.** Require evidence of the
approved merge, offline engineering and human artistic decisions,
actual image build, matching mount, escrow recovery, quarantine verdict,
host budget, rollback plan, successful restore and explicit operator
authorization. Record approver, time, revision, image IDs, expected
population, checks and decisions privately. Keep `EPIPHYTE_VESPER_GIF`
disabled for the entire static gate. Confirm current Discord requirements
for command registration, attachments, limits, rate handling, permissions
and accessibility against the official documentation.

Check the prospective service without showing resolved secrets. The pipe
below is local and must never be logged or sent to a file. Use the same
project, optional override and private environment as for the build.

```bash
test "$(git rev-parse HEAD)" = "$TARGET"
test -z "$(git status --porcelain)"
test "$(docker image inspect -f '{{.Id}}' "$TAG")" = "$IMAGE"
test "$(compose_epiphyte config --images)" = "$TAG"
compose_epiphyte config --format json | python3 -I -B -c '
import json, sys
doc = json.load(sys.stdin)
assert set(doc["services"]) == {"epiphyte"}
s = doc["services"]["epiphyte"]
env = s["environment"]
assert env.get("EPIPHYTE_TOKEN") and env.get("EPIPHYTE_VESPER_GIF", "") in ("", "0")
assert env["EPIPHYTE_REQUIRE_EXISTING"] == "1"
assert env["EPIPHYTE_KEY_FILE"] == "/run/secrets/epiphyte_key"
assert doc["secrets"]["epiphyte_key"]["file"] == sys.argv[2]
assert s["secrets"][0]["source"] == "epiphyte_key"
v, = s["volumes"]
assert v["type"] == "bind" and v["source"] == sys.argv[1] and v["target"] == "/app/data"
assert not v.get("bind", {}).get("create_host_path", False)
assert not s.get("ports") and s["restart"] == "unless-stopped"
assert s["stop_signal"] == "SIGTERM" and s["stop_grace_period"] == "10s"
assert s["logging"] == dict(driver="json-file", options={"max-size":"10m","max-file":"3"})
print("Static configuration checked")
' "$DATA" "$EPIPHYTE_KEY_SOURCE"
check_mount "$DATA"
verify_installation "$DATA" epiphyte.db
```

Expect the confirmation and the previously agreed healthy counts.
Only the live service needs outbound DNS, TLS to Discord REST and
secure Gateway WebSocket connectivity. Allow the required Discord
endpoints, including HTTPS reads of original portraits from
`cdn.discordapp.com` for delivery verification. No
published port, inbound service, voice connection or secondary bot.
Use a reliable UTC clock. Keep all other writers disabled.

**Authorized activation only.** This replaces the stopped container
and enables automatic restarts. Confirm once more that the old writer
is stopped and isolated and no one has changed the image reference.
Do not rebuild or pull between the checks and this start.

```bash
compose_epiphyte up -d --no-build --pull never --force-recreate epiphyte
LIVE=$(compose_epiphyte ps -q epiphyte)
test -n "$LIVE"
test "$(docker inspect -f '{{.Image}}' "$LIVE")" = "$IMAGE"
docker inspect -f '{{.Config.User}} {{.State.Status}} {{.RestartCount}} {{.HostConfig.RestartPolicy.Name}} {{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}' "$LIVE"
docker inspect -f '{{range .Mounts}}{{println .Type .Source .Destination .RW}}{{end}}' "$LIVE"
docker stats --no-stream "$LIVE"
compose_epiphyte logs --tail 60 epiphyte
```

Expect the approved image, `appuser`, running once with the approved
limits, data writable, secret read-only, no restart loop and
`Observation scheduled every 60 seconds.` Check actual readiness
and messages. A process in the running state alone is insufficient.
On a wrong mount, image, missing lives or repeated unexplained failure,
disable retries, stop and preserve the current state.

```bash
docker update --restart=no "$LIVE"
compose_epiphyte stop --timeout 10 epiphyte
docker inspect -f '{{.State.Running}} {{.State.ExitCode}} {{.State.OOMKilled}}' "$LIVE"
```

Use that last block **only to stop**. Confirm closure and checkpoint,
including the busy warning. The six-second application shutdown budget
leaves nominal margin before Docker's ten seconds. Disk or native code
stalls can still overrun a budget. A failed close or checkpoint error is
a release hold. Check persistent WAL even after exit zero.

## Static acceptance

Use the approved real installation and a maintainer-controlled test
guild for destructive or disruptive checks. Record operator, versions,
dates, results, unresolved cases and redacted evidence locally.
No participant records or Gateway payloads. Treat an untested item as
open.

- [ ] Login, Ready, expected guild population, existing bodies and
  destinations agree with the inventory. No invented seed, new
  generation, quarantine or observation during the maintenance gap.
- [ ] Check exactly `/plant`, `/epiphyte-channel` and `/help` globally
  after propagation. No old guild duplicates. Default intents only.
  Message Content, Server Members and Presence remain disabled.
- [ ] Check View Channel, Send Messages, Embed Links and Attach Files.
  Verify binding permissions and the private warning on permission
  loss. Restore access and verify recovery. Do not grant extra
  permissions to force a pass.
- [ ] Check **one** correct living message in each configured channel.
  Expect a first refresh of changed projections. Check filename, PNG,
  embed, description, no mention, no duplicate and correct alt text.
  Confirm the actual attachment is retained on an embed-only change.
  Check the unchanged case and cold reconciliation after reconnect.
- [ ] Before releasing the delivery fix, use an isolated test guild.
  Compare the bot's POST, PATCH and subsequent GET separately. Record
  only redacted verdicts. Never retain signed URLs, tokens or payloads.
  Check both a single attachment and an empty attachment list with one
  embedded PNG. Compare the full file digest and actual alt text. Confirm
  screen-reader access and file retention after an embed-only edit.
- [ ] Check existing `editing` rows through normal Ready reconciliation.
  With readable history, expect a read of the known post. Matching media
  and panel should yield `sent` on that ID without another upload.
  A panel repair should omit the files. A changed picture or description
  can require a replacement on that post. Verify a second restart and
  unchanged refresh. Keep public motion off.
  If both responses omit the embedded description, expect
  `_MissingPortraitDescription` and backoff for identical bytes.
  Hold acceptance and review the accessible delivery format. Never
  rewrite a receipt or rebind a channel to make the check pass.
- [ ] Confirm `/plant` is promptly deferred, ephemeral, static and
  biologically passive. Check face, readings, return, timeout,
  accessibility and caller-only controls. If re-anchoring is required
  confirm a single current post and no growth from the view.
- [ ] In the test guild only, remove the bot's living post with
  authorization. Confirm one controlled replacement. With an uncertain
  create, inspect before any rebind. A matching unique recent bot post
  can be adopted. Zero or ambiguous matches stay pending. Without
  readable history a known target may be probed by an edit. Do not
  repeat an uncertain POST blindly.
- [ ] Observe a genuine eligible biological hour across scheduler
  pulses. Confirm one step, the correct still and readings, durable
  annual information and no advancement during a controlled outage.
  Verify a clean stop, successful ordinary restart, correct first
  observation boundary and no replayed step. Distinguish a display
  change of UTC quarter from elapsed biological time.
- [ ] Verify and restore a **new** post-activation backup, check
  escrow, re-enable reviewed backup jobs and resolve holds before
  declaring static acceptance. Check again after one full job cycle.

## Motion review

Only after static acceptance and separate human authorization in an
**isolated test installation**. The switch is process-wide. Use a
separate test application and data, no shared production guilds or
credentials. The live installation stays off. Follow the
[Vesper client protocol](docs/VESPER.md#client-review). An unplayed
fixture in the local atlas cannot complete this review.

First rehearse **later arrivals** offline with synthetic data at the
intended limits. The private measurement bundle includes this probe.
Repeat the static control and the optional path on the same host.
Schedule two other public stills and eight private readings for
75 ms or 650 ms after the first job starts. Keep both series,
including trials where the first job has already finished.
Compare delivery for **each** other community, acknowledgement from
scheduled arrival, complete reply and recovery of the original still.
Include declined openings and waits for physical worker release.
In the first 24 local pairs with arrivals at 75 ms, the median wait
until both new stills arrived rose from 1.489 to 2.464 s with motion.
The three-second limit on optional work cannot protect these other
deadlines on its own. Leave motion off if it consistently delays
necessary work or the result is unclear. Never load-test Discord.

1. With `EPIPHYTE_VESPER_GIF=1` in the authorized test process only,
   observe a genuinely eligible first shoot and a genuinely eligible
   bloom from normal life. Never manipulate production bodies, invent
   a transition or stage a false event for a community. Keep ineligible
   or declined opportunities static. Wait for a real eligible one.
2. For **each** event check current desktop, web and representative
   mobile clients. Record platform, app version and display sizes.
   Test autoplay on and off and Reduced Motion on and off in combination
   where available. Record settings that cannot be exercised. Inspect
   playback, the representative frozen first frame, motion perception,
   color, banding, quantization, timing and screen-reader access to
   the actual attachment description. `/plant` remains static.
3. Confirm one approved animation attempt by edit, no extra public post
   and no second play request from the bot. Distinguish possible client
   replays from a bot edit. Check the local return request **20 seconds
   after the positive edit reply**, then independently observe the
   actual return to the **current** PNG. Delivery, rate limits, caches,
   connection loss or client settings can delay visibility.
4. Test disconnect during the window, resume, controlled restart with a
   pending or confirmed GIF, restart with the switch disabled and static
   recovery without replay. Recheck attachment, alt text and current life.
   Record failures and missed frames. Return the isolated switch to off.

Until a successful client review and separate public authorization,
leave the live switch unset or `0`. Static acceptance confers no motion
release.

## Backups

An operating SQLite database can have its newest commits in WAL. Never
take a live file copy. Use one serialized `backup.py` job with its
online API, structural check, fsync and atomic replacement. A failed
job must fail the backup pipeline before it can upload a stale file.
The default destination is `data/backup/epiphyte.db`. Keep it separate
from rollback copies. Run as the container user from the approved Compose
project using the same functions, path variables and limits as above.

```bash
compose_epiphyte exec -T epiphyte python /app/backup.py
compose_epiphyte exec -T epiphyte python /app/backup.py --verify backup/epiphyte.db
stat -c '%s %y %a' "$DATA/backup/epiphyte.db"
```

Require success and a fresh timestamp. Back up **only** the verified,
closed file using the site's protected backup service. For example,
with an already configured encrypted restic repository and private
credential provider, the next operator step is
`restic backup "$DATA/backup/epiphyte.db"`. Exclude live files, sidecars,
rehearsals, secrets and temporary destinations from ordinary filesystem
jobs. The backup tool cleans its own abandoned temp names after an
hour. Do not overlap jobs. A failed directory sync needs investigation
even if a copy is visible.

Run periodic offline restore tests on a **separate directory** with
the correct key and the verified image. Verify integrity, both logical
checks and the expected healthy count. Keep the key separately escrowed.
Track completion of the encrypted off-site backup and its restore as
well as the local snapshot. Apply [retention](#retention-and-deletion).

## Operator watch

Use private local logs and host counters only. No payload debug logging,
external telemetry or personal activity tracking. During the first
hour watch continuously, then check daily through the first week,
weekly while stable and immediately on a failed job or restart. Keep
the daily backup check in the job itself. Set a named operator and
alternate before the development pause. Shorten intervals after a change.

```bash
docker stats --no-stream "$LIVE"
docker inspect -f '{{.State.Status}} {{.State.OOMKilled}} {{.RestartCount}} {{.State.StartedAt}}' "$LIVE"
compose_epiphyte exec -T epiphyte python -I -B -c '
from pathlib import Path
for line in Path("/proc/1/status").read_text().splitlines():
    if line.startswith(("VmRSS:", "VmHWM:", "Threads:")):
        print(line)
'
compose_epiphyte logs --since 1h --tail 200 epiphyte
df -h "$DATA"
```

Docker rotates local JSON logs at 10 MB with three files. Restrict
access. Existing error records can identify a guild. Do not export
them. Inspect cgroup counters as above, including the delta in
`cpu.stat` throttling and memory events. Check actual static images
and reconciliation in the authorized test channel.

For optional aggregate diagnostics set `EPIPHYTE_HEALTH_LOG=1` before
an approved start. It adds one local timer, seven maxima and one
`Service maxima` line per five-minute window. No per-person, per-guild
or per-request records. Zero timing can mean no successful operation.
`lag_ms` samples one-second timer lateness. `queue` is waiting outbox
entries, `waiting` deferred guilds and `media` admitted keys including
an active animation. These are sampled highs. Shorter spikes can be
missed. `png_ms` times successful PNG retrieval including queueing,
shared renders and hits. `ack_ms` and `reply_ms` run from `/plant`
callback entry through successful defer and private reply respectively,
including network waits. They omit pre-callback scheduling delay.
Check failures separately. Use the offline laboratory for isolated
painter time and scheduled-to-defer tails. The summary is off by default.

| Warning for the operator | Response |
| --- | --- |
| Sustained quota saturation or rising throttled time across three windows, memory above 75% of the approved limit or rising after drain | Check jobs, allocator high water, body sizes, free disk and WAL. Rehearse more headroom. Above 90%, any OOM, rapid file growth or a threatened disk reserve warrants an immediate supervised hold. |
| `lag_ms` above 100 repeatedly, repeated defer above 1 s, missed acknowledgements, or replies or PNGs taking over twice the rehearsed high range | Check CPU and I/O competition, service errors and platform availability. Compare synthetic workloads. Keep motion off, investigate outliers and do not weaken observation checks. |
| Growing backlog through three windows, repeated 64-entry FIFO or eight-key saturation, no successful visible updates when due | Inspect retries, permissions, uncertain posts, stale receipts and connectivity. Verify a known destination. Check again after drain. An unchanged plant can legitimately need no edit. |
| Repeated delivery, observation or shutdown errors, unexpected restart or new quarantine | Inspect locally at once. Stop a loop, preserve state and verify before resumption. Never plant over an unreadable life. |
| Failed backup, snapshot older than one scheduled interval, broken integrity check or failed recovery drill | Treat the window as failed, keep the last good copy, check space, key, storage and WAL, repair the job and prove a new restore. A damaged authority or unresolved loss of recovery requires a stop and maintainer review. |

Use the same stopped procedure for subsequent updates. Recheck the
actual image, state, limits and recovery points each time. Do not start
further development or widen access as an operational workaround.
