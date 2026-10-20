#!/bin/sh
# Run the test suite under the production interpreter (python:3.11-slim) with
# the production dependency lock, in a throwaway container. The repository is
# mounted read-only and copied in without .venv, .git and data/, so nothing on
# the host is touched. Extra arguments are passed to pytest.
set -eu
cd "$(dirname "$0")/.."
exec docker run --rm \
    -v "$PWD":/src:ro \
    -v epiphyte-test-pip-cache:/root/.cache/pip \
    python:3.11-slim sh -c '
        set -e
        mkdir /w
        tar -C /src --exclude=./.venv --exclude=./.git --exclude=./data \
            --exclude=./__pycache__ --exclude=./.pytest_cache -cf - . | tar -C /w -xf -
        cd /w
        pip install -q --disable-pip-version-check --root-user-action=ignore \
            -r requirements.lock -r requirements-dev.txt
        python --version
        python -m pytest -q -p no:cacheprovider "$@"
    ' sh "$@"
