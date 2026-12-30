"""Small versioned laboratory packages. Rebuild the tables and manifest during verification."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import astuple, fields
from pathlib import Path

from lab import comparison, runner, validation
from lab.comparison import Difference, canonical
from lab.control import Report

FORMAT = "lucent-lab/1"
LIMIT = 32 << 20
_VARIABLE = {"observations.json", "measurements.csv"}


def _matrix(rows: Sequence[Difference]) -> bytes:
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow([f.name for f in fields(Difference)])
    table.writerows(map(astuple, rows))
    return stream.getvalue().encode()


def _measurements(observed: Report) -> bytes:
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(("job", "specimen", "measure", "vesper", "candidate", "difference"))
    columns: dict[tuple[str, str, str], dict[str, float]] = {}
    for role, arm in observed.items():
        for job, record in arm.items():
            timings = {"all": dict(wall_ms=record["wall_ms"], cpu_ms=record["cpu_ms"]), **record["metrics"]}
            for name, metrics in timings.items():
                for measure, value in metrics.items():
                    if type(value) not in (int, float) or not 0 < value < math.inf:
                        raise ValueError(f"{name} invalid {measure}")
                    columns.setdefault((job, name, measure), {})[role] = value
    for keys, cols in sorted(columns.items()):
        if cols.keys() != observed.keys():
            raise ValueError(f"Unpaired measurements for {keys}")
        x, y = cols.get("vesper"), cols["candidate"]
        table.writerow((*keys, x, y, y - x if x is not None else ""))
    return stream.getvalue().encode()


def _summary(profile: str, arms: Report, rows: list[Difference]) -> bytes:
    counts = Counter(r.finding for r in rows)
    status = "Investigation required" if comparison.holds(rows) else "Recorded checks passed"
    lines = [f"# Epiphyte | {profile}", "", "**" + status + "**", ""]
    for role, data in sorted(arms.items()):
        label = "clean" if data["clean"] else "local source changes"
        lines.append(f"- {role} `{data['commit']}` ({label})")
    lines.extend(["", "| Result | Contracts |", "|---|---:|"])
    lines.extend(f"| {k} | {n} |" for k, n in sorted(counts.items()))
    lines.extend(
        [
            "",
            "`observed` records a single arm. `same` requires exact canonical equality. "
            "`expected` classifies a scoped change. `review` and `unexpected` hold the comparison.",
            "",
            "Use `matrix.csv` for case-level contracts and artifact paths. "
            "`evidence.json` contains the inputs and verified results. "
            "`measurements.csv` contains individual observations in milliseconds. "
            "Differences subtract Vesper from the candidate. "
            "`observations.json` includes the raw process settings and detailed measurements.",
            "",
            "Synthetic offline observations provide no live capacity or release approval."
            " Use the paired performance studies for latency estimates.",
            "",
        ]
    )
    return "\n".join(lines).encode()


def _stamp(data: bytes) -> Report:
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def _records(root: Path, evidence: Report, observations: Report) -> tuple[Report, dict[str, bytes]]:
    profile = evidence["profile"]
    arms = set(evidence) - {"profile"}
    if (arms != {"candidate"} and (arms != {"candidate", "vesper"} or profile not in runner.PAIRED)) or (
        observations.keys() != arms or root.is_symlink() or not root.is_dir()
    ):
        raise ValueError("Invalid laboratory arms")
    files = set()
    editions: Report = {}
    for role in sorted(arms):
        arm = evidence[role]
        editions[role] = arm["edition"]
        files.update(validation.arm(root / role, profile, arm, observations[role]))
    rows = comparison.matrix(evidence)
    payloads = {
        "evidence.json": canonical(evidence),
        "observations.json": canonical(observations),
        "matrix.csv": _matrix(rows),
        "measurements.csv": _measurements(observations),
        "summary.md": _summary(profile, editions, rows),
    }
    stamps = {name: _stamp(data) for name, data in payloads.items()}
    for name in sorted(files):
        stamps[name] = _stamp(validation.read(root / name, 1 << 20))
    if (
        len(stamps) > 517
        or any(m["bytes"] > LIMIT for m in stamps.values())
        or sum(m["bytes"] for m in stamps.values()) > 256 << 20
    ):
        raise ValueError("Laboratory package exceeds its file budget")
    stable = {k: v for k, v in stamps.items() if k not in _VARIABLE}
    manifest = dict(
        format=FORMAT,
        profile=profile,
        arms=editions,
        stable=stable,
        reference=comparison.digest(stable),
        variable={k: stamps[k] for k in _VARIABLE},
        checks=dict(Counter(r.finding for r in rows)),
        hold=comparison.holds(rows),
    )
    return manifest, {**payloads, "manifest.json": canonical(manifest)}


def write(root: Path, evidence: Report, observations: Report) -> Report:
    """Finish an owned staging directory, without replacing an earlier result."""
    manifest, records = _records(root, evidence, observations)
    for name, data in records.items():
        with (root / name).open("xb") as file:
            file.write(data)
    return manifest


def _record(path: Path) -> Report:
    data = validation.read(path, LIMIT)
    try:
        record = json.loads(data)
    except ValueError as error:
        raise ValueError(f"Invalid JSON in {path.name}") from error
    if not isinstance(record, dict):
        raise ValueError(f"Expected a JSON object in {path.name}")
    return record


def check(root: Path, expected: str | None = None) -> Report:
    """Reconstruct from the actual files. Optionally require an independently kept digest."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected an ordinary laboratory directory")
    evidence = _record(root / "evidence.json")
    observations = _record(root / "observations.json")
    try:
        manifest, payloads = _records(root, evidence, observations)
    except (AttributeError, IndexError, KeyError, OverflowError, TypeError) as error:
        # Only translate malformed nested data at the external read boundary.
        # Preserve internal generation errors and specific validation messages.
        raise ValueError("Invalid nested data in evidence.json or observations.json") from error
    for name, data in payloads.items():
        if validation.read(root / name, LIMIT) != data:
            raise ValueError(f"Mismatch in {name}")
    for path in root.iterdir():
        if path.name not in payloads and path.name not in manifest["arms"]:
            raise ValueError(f"Unexpected file {path.name}")
    if expected is not None and expected != manifest["reference"]:
        raise ValueError("Mismatch with independent reference")
    return manifest
