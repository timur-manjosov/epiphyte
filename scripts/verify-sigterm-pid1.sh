#!/bin/sh
# Measure how a bot process running as PID 1 in python:3.11-slim reacts to
# `docker stop` (SIGTERM, then SIGKILL after 10 s), the way the production
# container is stopped on every deploy. Discord is never contacted: the
# client's start() is replaced by a stand-in that opens a copy of the
# 01ac108 fixture database, waters once and waits like the gateway would.
#
# Usage: scripts/verify-sigterm-pid1.sh [GIT_REF]   (default: the working tree)
# Prints the stop duration, the exit code (137 = SIGKILLed) and what was left
# next to the database (a leftover -wal means close() never ran).
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'docker rm -f epiphyte-sigterm-check >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
if [ $# -ge 1 ]; then
    mkdir "$work/src" && git archive "$1" | tar -x -C "$work/src"
    src="$work/src"
else
    src="$PWD"
fi
mkdir "$work/data"
python3 -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.executescript(open(sys.argv[2]).read())" \
    "$work/data/epiphyte.db" tests/fixtures/current_01ac108.sql
cat > "$work/data/child.py" <<'PY'
import asyncio, os, sys, time
sys.path.insert(0, "/src")
import bot, storage
async def fake_start(token, *, reconnect=True):
    if hasattr(bot.client, "_open_storage"):
        bot.client._open_storage("/data/epiphyte.db")
    else:  # versions before the shutdown work
        bot.client._storage_path = "/data/epiphyte.db"
        bot.client._storage = storage.Storage("/data/epiphyte.db")
        bot.client._states = bot.client._storage.load_all()
    await bot.client.water_plant(1001, 9_000_123, time.time())
    print("READY", flush=True)
    while not bot.client.is_closed():
        await asyncio.sleep(0.05)
bot.client.start = fake_start
os.environ[bot.TOKEN_ENV] = "not-a-real-token"
bot.main()
PY
chmod -R a+rwX "$work/data"
docker run -d --name epiphyte-sigterm-check -v "$src":/src:ro -v "$work/data":/data \
    -v epiphyte-test-pip-cache:/root/.cache/pip python:3.11-slim sh -c \
    'pip install -q --disable-pip-version-check --root-user-action=ignore -r /src/requirements.txt && exec python /data/child.py' >/dev/null
i=0
until docker logs epiphyte-sigterm-check 2>&1 | grep -q READY; do
    i=$((i + 1)); [ "$i" -gt 120 ] && { echo "bot never became ready"; exit 1; }; sleep 1
done
start=$(date +%s%N)
docker stop -t 10 epiphyte-sigterm-check >/dev/null
end=$(date +%s%N)
echo "docker stop: $(( (end - start) / 1000000 )) ms, exit code $(docker inspect -f '{{.State.ExitCode}}' epiphyte-sigterm-check)"
echo "left next to the database: $(cd "$work/data" && ls epiphyte.db* | tr '\n' ' ')"
