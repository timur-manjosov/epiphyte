"""Observe the existing cumulative command. Never implement migration in the laboratory."""

from __future__ import annotations

import os
import time
from collections import defaultdict
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
from typing import ParamSpec, TypeVar
from unittest.mock import patch

import backup
import baseline
import clearwater
import identity
import ledger
import storage
from lab.control import Report
from lab.transport import Clock

_P = ParamSpec("_P")
_T = TypeVar("_T")


def _call(name: str, *children: str) -> list[str]:
    return [f"+{name}", *children, f"-{name}"]


_CHECK = _call("backup.verify")
_ORDER = _call(
    "upgrade",
    *_call(
        "baseline.capture",
        *_call("backup.backup", *_CHECK),
        *_call("capture_baseline"),
    ),
    *_call("baseline.verify", *_CHECK),
    *_call("commission", *_call("ledger.migrate", *_call("ledger.verify"))),
    *_call("checkpoint"),
    *_call("clearwater.verify", *_CHECK, *_call("ledger.verify")),
)


def observe(path: Path, previous: Path, fixture: Path, count: int, at: float) -> Report:
    """Trace successful entries and exits in a disposable, uncommissioned population.

    Timings are inclusive. No argument or SQL value is logged. Only the
    Firstlight capture clock is made deterministic. The normal key reader,
    migration, backup, checkpoint and verifiers do the work.
    """
    sequence: list[str] = []
    elapsed: dict[str, list[float]] = defaultdict(list)
    result: Report = {}

    def trace(name: str, operation: Callable[_P, _T]) -> Callable[_P, _T]:
        def measured(*args: _P.args, **kwargs: _P.kwargs) -> _T:
            sequence.append(f"+{name}")
            start = time.perf_counter_ns()
            value = operation(*args, **kwargs)
            elapsed[name].append((time.perf_counter_ns() - start) / 1e6)
            sequence.append(f"-{name}")
            if isinstance(value, storage.CheckpointResult):
                result["checkpoint"] = asdict(value)
            if name == "capture_baseline":
                result["capture"] = value
            return value

        return measured

    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {identity.KEY_ENV: str(fixture)}))
        stack.enter_context(patch.object(baseline, "time", Clock(at)))
        for owner, name, label in (
            (clearwater, "upgrade", "upgrade"),
            (baseline, "capture", "baseline.capture"),
            (backup, "backup", "backup.backup"),
            (backup, "verify", "backup.verify"),
            (storage.Storage, "capture_baseline", "capture_baseline"),
            (baseline, "verify", "baseline.verify"),
            (storage.Storage, "commission", "commission"),
            (ledger, "migrate", "ledger.migrate"),
            (ledger, "verify", "ledger.verify"),
            (storage.Storage, "checkpoint", "checkpoint"),
            (clearwater, "verify", "clearwater.verify"),
        ):
            stack.enter_context(patch.object(owner, name, trace(label, getattr(owner, name))))
        if clearwater.upgrade(path, previous, identity.read_key()) != (count, 0):
            raise ValueError("Unexpected coverage")
    if sequence != _ORDER:
        raise ValueError("Unexpected cumulative commissioning order")
    if result["checkpoint"] != asdict(storage.CheckpointResult(False, 0, 0)):
        raise ValueError("Incomplete checkpoint")
    if result["capture"] != (count, 0):
        raise ValueError("Unexpected initial coverage")
    return dict(result, sequence=sequence, elapsed_ms=dict(elapsed))
