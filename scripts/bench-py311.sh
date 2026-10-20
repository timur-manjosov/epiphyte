#!/bin/sh
# Run bench/bench.py under the production interpreter (python:3.11-slim) with
# the production dependency lock. Only bench/results/ is written back to the
# host. Usage: scripts/bench-py311.sh LABEL
set -eu
cd "$(dirname "$0")/.."
mkdir -p bench/results
exec docker run --rm \
    -v "$PWD":/src:ro \
    -v "$PWD/bench/results":/results \
    -v epiphyte-test-pip-cache:/root/.cache/pip \
    python:3.11-slim sh -c '
        set -e
        mkdir /w
        tar -C /src --exclude=./.venv --exclude=./.git --exclude=./data \
            --exclude=./__pycache__ --exclude=./bench/results -cf - . | tar -C /w -xf -
        cd /w
        pip install -q --disable-pip-version-check --root-user-action=ignore -r requirements.lock
        python bench/bench.py "$1" > /dev/null
        cp "bench/results/$1.json" /results/
    ' sh "$1"
