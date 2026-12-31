"""Reproduce the compact review and the four complete sets of study prints.

Use fresh sibling output directories. Provide trusted Git exports of the
three controls and the folder containing the two paired laboratory profiles.
See docs/LUCENT.md for the exact commands and interpretation.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / q) for q in ("", "scripts", "bench")]

import lucent_plates as plates
import lucent_prints as prints

from lab import comparison, offline, runner
from lab.control import Report


def destination(out: Path, trees: dict[str, Path]) -> Path:
    """Reserve only new outputs outside the selected source or laboratory inputs."""
    if out.is_symlink() or out.exists() or not out.parent.is_dir():
        raise ValueError(f"{out} must be a new directory")
    folder = out.resolve()
    if any(folder.is_relative_to(root.resolve()) for root in trees.values()):
        raise ValueError("Keep output separate from all inputs")
    return folder


def _stamp(path: Path) -> Report:
    if path.is_symlink() or not path.is_file() or path.suffix not in (".png", ".jpg", ".gif", ".md", ".csv"):
        raise ValueError("Unexpected review file")
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def index(folder: Path, arms: Report, profiles: Report) -> Report:
    """Identify reproducible evidence by source content, independently of Git replay IDs."""
    editions, studies = {}, {}
    for name, arm in arms.items():
        editions[name] = {k: v for k, v in arm["edition"].items() if k != "commit"}
        studies[name] = comparison.digest(arm["samples"])
    examples = {
        key: {
            name: dict(
                samples=comparison.digest(record["samples"]), trials=comparison.digest(record["trials"])
            )
            for name, record in report.items()
            if name in plates.PAIRS
        }
        for key, report in profiles.items()
    }
    files = {path.name: _stamp(path) for path in sorted(folder.iterdir()) if path.name != "manifest.json"}
    return dict(format="lucent-review/1", editions=editions, studies=studies, profiles=examples, files=files)


def _table(book: plates.Book) -> None:
    with (book.folder / "studies.csv").open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "study",
                "source",
                "seed_hex",
                "generation",
                "step",
                "nodes",
                "lost",
                "guest",
                "moisture",
                "voice",
                "wind",
                "phase",
                "years",
                "body",
                "serialized",
                "nord",
                "recipe",
                *(stage + "_" + k for stage in prints.STAGES for k in ("key", "sha256", "rgb", "bytes")),
            ]
        )
        for name in sorted(book.arms["candidate"]["samples"]):
            current = book.read(name)
            data, state = current["inputs"], current["biology"]
            guest = state["guest"]
            writer.writerow(
                [
                    name,
                    data["kind"],
                    f"{state['seed']:016x}",
                    state["generation"],
                    state["step"],
                    state["nodes"],
                    state["lost"],
                    guest["nodes"] if guest else 0,
                    data["water"],
                    data["voice"],
                    data["wind"],
                    data["phase"],
                    len(data["rings"]),
                    state["body"],
                    state["canonical"],
                    current["history"]["nord/85070cc"],
                    data["recipe"],
                    *(
                        book.read(name, stage)["image"][k]
                        for stage in prints.STAGES
                        for k in ("key", "sha256", "rgb", "bytes")
                    ),
                ]
            )
    with (book.folder / "lives.csv").open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "view",
                "hour",
                "utc_epoch_s",
                "generation",
                "step",
                "nodes",
                "lost",
                "guest",
                "water",
                "voice",
                "flowers",
                "seed_heads",
                "years",
                "body",
                "vesper_sha256",
                "lucent_sha256",
            ]
        )
        items = book.evidence["lifecycle"]["candidate"]["samples"]
        for name, row in sorted(items.items()):
            data, state = row["inputs"], row["biology"]
            path = json.loads(data["recipe"])
            guest = state["guest"]
            writer.writerow(
                [
                    name,
                    path["hour"],
                    path["time"],
                    state["generation"],
                    state["step"],
                    state["nodes"],
                    state["lost"],
                    guest["nodes"] if guest else 0,
                    data["water"],
                    data["voice"],
                    len(state["flower_tips"]),
                    len(state["fruit_tips"]),
                    len(data["rings"]),
                    state["body"],
                    *(book.read(name, stage, "lifecycle")["image"]["sha256"] for stage in plates.PAIRS),
                ]
            )


def _voices(book: plates.Book) -> None:
    text = [
        "# What the years say",
        "",
        "The first reading is from the recorded Tide lifetime. The other",
        "three use constructed sections. Each pair quotes the title,",
        "description and alternative text exactly, including paragraph breaks.",
        "The archive includes both complete panels. In the new text the",
        "plant recalls the past without interpreting the disposition of a",
        "community or assigning a cause to the losses.",
        "",
    ]
    for name, title in (
        ("tide-rings", "Tide, observed hour 913"),
        ("years-scar", "Eight years with a scar"),
        ("years-jade", "Another lineage over seven years"),
        ("years-many", "A long record of 350 years"),
    ):
        text.extend((f"## {title}", ""))
        for stage, label in zip(plates.PAIRS, plates.ENDS, strict=True):
            row = book.read(name, stage, "lifecycle" if name == "tide-rings" else "")
            w = row["words"]
            text.extend(
                (
                    f"### {label}",
                    "",
                    "```text",
                    w["face"]["title"],
                    "",
                    w["face"]["description"],
                    "```",
                    "",
                    "Image description",
                    "",
                    "```text",
                    w["alt"],
                    "```",
                    "",
                )
            )
    (book.folder / "readings.md").write_text("\n".join(text), encoding="utf-8")


def generate(out: Path, full: Path, profiles: Path, trees: dict[str, Path]) -> None:
    """Stage both collections. Finish with the compact manifest after all checks pass."""
    base = runner.checkout()
    if not base["clean"]:
        raise ValueError("Commit the reviewed Python sources before taking the prints")
    if set(trees) != set(prints.STAGES):
        raise ValueError("Supply all four source trees")
    selected = {k: prints.source(k, path) for k, path in trees.items()}
    roots = dict(selected, profiles=profiles)
    out, full = destination(out, roots), destination(full, roots)
    if full == out or full.parent != out.parent:
        raise ValueError("Choose two new sibling directories")
    evidence = prints.profiles(profiles, base["sources"])
    with offline.work(full.parent) as studies, offline.work(out.parent) as compact:
        arms = prints.capture(studies, selected)
        if arms["candidate"]["edition"]["sources"] != base["sources"]:
            raise ValueError("Mismatched study sources")
        book = plates.Book(compact, studies, arms, profiles, evidence)
        plates.generate(book)
        _table(book)
        _voices(book)
        manifest = comparison.canonical(index(compact, arms, evidence))
        (compact / "manifest.json").write_bytes(manifest)
        if base != runner.checkout():
            raise ValueError("Candidate changed during the study")
        # No writes to any earlier collection, even an empty directory.
        full.mkdir(mode=0o700)
        out.mkdir(mode=0o700)
        for folder, target in ((studies, full), (compact, out)):
            for path in sorted(folder.iterdir(), key=lambda p: p.name == "manifest.json"):
                path.rename(target / path.name)
        if comparison.canonical(index(out, arms, evidence)) != manifest:
            raise ValueError("Incomplete publication")
        print(hashlib.sha256(manifest).hexdigest(), "manifest.json")


def main() -> None:
    """Rebuild the four print studies and contact sheets in a token-free local process."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("out", type=Path)
    for name in ("full", "profiles", "vesper", "exact", "detail"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    offline.isolate()
    os.umask(0o077)
    trees = dict(vesper=args.vesper, exact=args.exact, detail=args.detail, candidate=offline.ROOT)
    generate(args.out, args.full, args.profiles, trees)


if __name__ == "__main__":
    main()
