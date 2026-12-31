"""Four independent source trees for the Lucent plates. Use lucent_review.py.

Historical source IDs are the Python path-and-content digests used by
lab.control. This helper runs only with known, trusted synthetic studies.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import comparison, control, offline, runner
from lab.control import Report

STAGES = ("vesper", "exact", "detail", "candidate")
_INTERMEDIATE = {
    "exact": (
        "1468ee309648c8cae91de4e647e425fcc279cc79",
        "e6f9c80f6944e1cd64a59325a404dea9b59366212708d4d70eb8e58ab5778e41",
    ),
    "detail": (
        "23e6a68258d82e27e3c875a24751f1634f5886c6",
        "c3b8e0f2ee3d81f56ad6384f1d7df547be6a20be4bfcda93b85ca9acb6ab745d",
    ),
}


def source(stage: str, root: Path) -> Path:
    """Check the selected Python sources before placing any of them on the import path."""
    root = root.resolve()
    if stage == "vesper":
        return control.vesper(root)
    if stage == "candidate" and root == offline.ROOT:
        return root
    if stage not in _INTERMEDIATE or control.sources(root) != _INTERMEDIATE[stage][1]:
        raise ValueError(f"Wrong source tree for {stage}")
    return root


def require(manifest: Report, profile: str, sources: str) -> None:
    """Never exhibit an unpaired, held, uncommitted or stale experiment."""
    arms = manifest["arms"]
    if (
        manifest["profile"] != profile
        or manifest["hold"]
        or arms.keys() != {"vesper", "candidate"}
        or arms["vesper"]["commit"] != control.VESPER
        or arms["candidate"]["sources"] != sources
        or not all(a["clean"] for a in arms.values())
    ):
        raise ValueError(f"Repeat {profile} on the reviewed sources")


def _worker(stage: str, root: Path) -> None:
    root = source(stage, root)
    if (
        Path.cwd().name != stage
        or not Path.cwd().parent.name.startswith("lucent-")
        or any(Path.cwd().iterdir())
    ):
        raise ValueError("Run the review driver with a fresh temporary directory")
    sys.path[:0] = [str(root / name) for name in ("", "scripts", "bench")]
    offline.check_imports(
        root,
        (
            "structure",
            "bot",
            "flow",
            "render",
            "storage",
            "history",
            "presentation",
            "voice",
            "aureole",
            "jadeweave",
            "firstlight",
            "jadeweave_study",
            "lumenflow_cost",
        ),
    )
    from lab import folio, specimens

    edition = runner._edition(root)
    if stage in _INTERMEDIATE:
        edition.update(role=stage, commit=_INTERMEDIATE[stage][0])
    items = [*folio.habits(), *(folio.example(k) for k in folio.EXAMPLES), *folio.sections()]
    specimens.validate(items)
    samples = {}
    for item in items:
        row, _, files = specimens.examine(item)
        samples[item.name] = row
        for name, data in files.items():
            with Path(name).open("xb") as file:
                file.write(data)
    with Path("studies.json").open("xb") as file:
        file.write(comparison.canonical(dict(edition=edition, samples=samples)))


def capture(folder: Path, trees: dict[str, Path]) -> Report:
    """Regenerate the entire matrix in temporary directories, then decode every file."""
    from lab import folio, validation

    arms: Report = {}
    for stage in STAGES:
        target = folder / stage
        target.mkdir()
        root = source(stage, trees[stage])
        print(f"Exposing {stage}", file=sys.stderr, flush=True)
        subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).resolve()), stage, str(root)],
            check=True,
            timeout=1200,
            cwd=target,
            env=offline.environment(target),
        )
        arm = json.loads(validation.read(target / "studies.json", 16 << 20))
        if stage != "candidate" and arm["edition"]["sources"] != control.sources(root):
            raise ValueError(f"{stage} changed during the study")
        arms[stage] = arm
        files = {"studies.json"}
        expected = {q.name for q in (*folio.habits(), *folio.sections())}.union(folio.EXAMPLES)
        if arm["samples"].keys() != expected:
            raise ValueError(f"Missing or unexpected study in {stage}")
        for name, row in arm["samples"].items():
            files.update(validation._media(target, name, row, arm["edition"]))
        if {p.name for p in target.iterdir()} != files:
            raise ValueError(f"Incomplete {stage}")
    for name in arms["vesper"]["samples"]:
        folio.correspondence(name, *(arms[k]["samples"][name] for k in STAGES))
    return arms


def profiles(folder: Path, sources: str) -> Report:
    """Rebuild the lab manifests, then import only stable evidence from the two profiles."""
    from lab import records, validation

    result = {}
    for name in ("lifecycle", "standard"):
        root = folder / name
        require(records.check(root), name, sources)
        result[name] = json.loads(validation.read(root / "evidence.json", records.LIMIT))
    return result


if __name__ == "__main__":
    offline.isolate()
    _worker(sys.argv[1], Path(sys.argv[2]))
