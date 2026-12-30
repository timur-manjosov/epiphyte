"""Independent correspondence checks. A checksum alone cannot associate a picture with a trial."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import asdict
from pathlib import Path

import flow
import structure as s
from lab import control, genetics, lifetimes, nord, runner, specimens, stress
from lab.control import Report
from vesper import media

_SMOKE = {"closed", "first", "day", "annual"}
_OPENINGS = {"stem", "cups", "single"}
_STANDARD = (
    _SMOKE
    | _OPENINGS
    | {f"habit-{i:02}" for i in range(1, 13)}
    | {"dense", "tipless", "death", "child", "host", "year"}
)
_MEASURES = {"fingerprint_ms", "fingerprint_cpu_ms", "paint_ms", "paint_cpu_ms"}
_MOTION = {"motion_ms", "motion_cpu_ms"}


def _hex(value: str, length: int = 64) -> bool:
    return bool(re.fullmatch(r"[a-f0-9]+", value)) and len(value) == length


def _section(record: Report, domain: str) -> None:
    old, new = record.get("historical_section"), record.get("section")
    if not isinstance(old, dict) or not isinstance(new, dict):
        raise ValueError("Missing annual outline")
    for row, name in ((old, "rings/1"), (new, domain)):
        if (
            row.get("domain") != name
            or type(row.get("seed")) is not int
            or row["seed"] != record["seed"]
            or not isinstance(row.get("sha256"), str)
            or not _hex(row["sha256"])
        ):
            raise ValueError("Invalid annual outline")
    if old.get("vertices") != 240:
        raise ValueError("Incomplete historical annual outline")
    if domain == "rings/1" and old == new:
        return
    low, high = new.get("minimum_slope"), new.get("maximum_slope")
    if not (
        domain == "rings/2"
        and type(new.get("cells")) is int
        and new["cells"] > 0
        and type(low) is float
        and type(high) is float
        and 0 < low <= high < math.inf
    ):
        raise ValueError("Incomplete annual mesh")


def _cases(profile: str, trials: Report, samples: Report, edition: Report) -> None:
    jobs: set[str] = set()
    names: set[str] = set()
    if profile in ("smoke", "standard"):
        names = _SMOKE if profile == "smoke" else _STANDARD
    if profile == "lifecycle":
        for plan in lifetimes.FAMILIES:
            job = "life-" + plan.name
            jobs.add(job)
            line = trials.get(job, {})
            if line.get("inputs") != plan.inputs() or not line.get("views"):
                raise ValueError(f"{job} missing or changed recipe")
            for key, view in line["views"].items():
                name = plan.name + "-" + key.replace("_", "-")
                names.add(name)
                sample = samples.get(name)
                if not sample or view["body"] != sample["biology"]["canonical"]:
                    raise ValueError(f"{name} does not match the stored view")
                source = json.loads(sample["inputs"]["recipe"])
                if source != dict(plan=plan.inputs(), landmark=key, hour=view["hour"], time=view["at"]):
                    raise ValueError(f"{name} wrong lifetime provenance")
    if profile == "exhaustive":
        design = genetics.plan()
        jobs = set(design) | {"lineage"}
        if any(trials.get(k, {}).get("seed") != v for k, v in design.items()):
            raise ValueError("Incomplete genotype design")
        for key in design:
            _section(trials[key], edition["annual"])
    if profile == "migration":
        jobs = {profile}
        if trials.get(profile, {}).get("source", {}).get("commit") != nord.COMMIT:
            raise ValueError("Wrong migration control")
    if profile == "stress":
        jobs = set(stress.CASES)
    if profile not in runner.PROFILES or set(samples) != names or set(trials) != jobs:
        raise ValueError(f"Unexpected or missing cases in {profile}")
    opened = {k for k, q in samples.items() if q["motion"] is not None}
    if opened != (_OPENINGS if profile == "standard" else set()):
        raise ValueError("Incorrect opening coverage")


def _key(edition: Report, sample: Report) -> str:
    p, inputs = sample["biology"], sample["inputs"]
    seed, water = inputs["seed"], inputs["water"]
    if (
        p["seed"] != seed
        or p["genome"] != asdict(s.genome_from_seed(seed))
        or not _hex(p["body"])
        or not _hex(p["canonical"])
    ):
        raise ValueError("Wrong biological identity")
    version = [edition["flow"], edition["pillow"], 480, 600]
    if inputs["rings"]:
        domain = edition["annual"]
        years = [[r["year"], r["vitality"], r["scarred"]] for r in inputs["rings"]]
        if domain == "rings/1":
            key = flow.digest((version, domain, seed, years))
        elif domain == "rings/2" and edition.get("annual_runtime"):
            runtime = edition["annual_runtime"]
            if runtime[-1] != edition["python_zlib"]:
                raise ValueError("Wrong annual codec")
            key = flow.digest((version, domain, runtime, seed, years))
        else:
            raise ValueError("Unknown or incomplete annual projection")
    elif p["nodes"] == 1 and p["tips"] == [0]:
        domain = edition["seed"]
        key = flow.digest((version, domain, seed, water))
    else:
        domain = edition["grown"]
        spread = s.root_spread(inputs["voice"])
        key = flow.digest(
            (version, domain, edition["runtime"], p["body"], water, spread, inputs["wind"], inputs["phase"])
        )
    if domain != sample["image"]["projection"]:
        raise ValueError("Wrong projection for input domain")
    return key.hex()


def read(path: Path, limit: int) -> bytes:
    """Never follow a substituted media link or read an unbounded payload."""
    if path.is_symlink() or not path.is_file() or not 1 <= path.stat().st_size <= limit:
        raise ValueError(f"Missing, linked or oversized {path.name}")
    return path.read_bytes()


def _media(root: Path, name: str, sample: Report, edition: Report) -> set[str]:
    key = _key(edition, sample)
    annual = bool(sample["inputs"]["rings"])
    needed = {"nord/85070cc"} | ({"rings/1"} if annual else set())
    if (
        sample["history"].keys() != needed
        or not all(_hex(v) for v in sample["history"].values())
        or not sample["inputs"]["recipe"]
        or not sample["words"]["alt"]
    ):
        raise ValueError(f"{name} incomplete readings")
    files = set()
    for moving, row in ((False, sample["image"]), (True, sample["motion"])):
        if moving:
            if row is None:
                continue
            edge = sample["inputs"]["event"]
            if annual or not edge or not sample["inputs"]["before"] or row["version"] != edition["media"]:
                raise ValueError(f"{name} lacks an eligible motion input")
            if not row["alt"].endswith(sample["words"]["alt"]):
                raise ValueError(f"{name} mismatched description")
            key = flow.digest(
                (edition["media"], edge, key, "GIF", (480, 600), media.DURATIONS, media._SAMPLES, "shared/1")
            ).hex()
        file = name + (".gif" if moving else ".png")
        files.add(file)
        data = read(root / file, 1 << 20)
        if (
            row["file"] != file
            or row["key"] != key
            or row["sha256"] != hashlib.sha256(data).hexdigest()
            or row["bytes"] != len(data)
        ):
            raise ValueError(f"Wrong media or key for {root.name}/{file}")
        actual = specimens.inspect(data, moving, annual)
        if any(row[k] != v for k, v in actual.items()):
            raise ValueError(f"Wrong decoded frame for {root.name}/{file}")
        if row.get("projection") == "rings/1" and sample["history"]["rings/1"] != row["sha256"]:
            raise ValueError(f"Wrong historical annual content for {name}")
    return files


def arm(root: Path, profile: str, evidence: Report, clock: Report) -> set[str]:
    """Bind the selected tree, complete plan, observed jobs, pixels, keys and metadata."""
    edition = evidence["edition"]
    if not root.is_dir() or root.is_symlink() or edition["role"] != root.name:
        raise ValueError("Incorrect candidate or baseline")
    if (
        not _hex(edition["commit"], 40)
        or not _hex(edition["sources"])
        or (
            root.name == "vesper"
            and (edition["commit"] != control.VESPER or edition["sources"] != control._SOURCE)
        )
        or (root.name == "candidate" and edition["commit"] == control.VESPER)
    ):
        raise ValueError("Incorrect source reference")
    samples = evidence["samples"]
    _cases(profile, evidence["trials"], samples, edition)
    if set(clock) != (set(stress.CASES) if profile == "stress" else {profile}):
        raise ValueError("Missing or repeated observation")
    files = set()
    expected = clock.get(profile, {}).get("metrics", {})
    if set(samples) != set(expected):
        raise ValueError("Different timed cases")
    for name, q in sorted(samples.items()):
        required = _MEASURES | (_MOTION if q["motion"] else set())
        if set(expected[name]) != required:
            raise ValueError(f"Missing measurement for {name}")
        files.update(_media(root, name, q, edition))
    for path in root.iterdir():
        if path.name not in files:
            raise ValueError(f"Unexpected artifact {root.name}/{path.name}")
    return {f"{root.name}/{name}" for name in files}
