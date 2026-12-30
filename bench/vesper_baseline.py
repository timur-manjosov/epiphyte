"""Replay the static Aureole experiments in both complete revisions.

    python bench/vesper_baseline.py series --base ../aureole
    python bench/vesper_baseline.py parallel --base ../aureole
    python bench/vesper_baseline.py cache --base ../aureole
    python bench/vesper_baseline.py profile --base ../aureole

Use a trusted git archive of the 1.5 merge for --base. Each tree runs its own
identical Aureole worker, with the same phase support, including on the left.
No cross-revision import, no network and no changes to historical experiments.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

from PIL import Image, features

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aureole_cost as ac
import lumenflow_cost as lumen
from lumenflow_cost import Report

CURRENT = Path(__file__).resolve().parents[1]
BASE = "93d62540a2b79cbedd05a560f7669a6f6be5d757"


def verify(root: Path) -> Path:
    """Reject missing, stale or mixed project sources before launching a child."""
    root = root.resolve()
    patterns = ("*.py", "jadeweave/*.py", "aureole/*.py", "bench/*.py", "scripts/*.py", "vesper/*.py")
    checksum = hashlib.sha256()
    for path in sorted(p for pattern in patterns for p in root.glob(pattern)):
        checksum.update(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes())
    if checksum.hexdigest() != "3d3379a06525939d716fba5f8e5b289f32a2b6082215e46bcfcff8e1d5db41e1":
        raise ValueError(f"Expected a clean export of {BASE}")
    return root


def _driver(root: Path) -> str:
    return str(root / "bench" / "aureole_cost.py")


def _series(base: Path, tag: str, n: int, reverse: bool) -> Report:
    """Balance cold AB/BA per draw and warm block order across cases."""
    with (
        lumen.peer(base, "series", tag, n, "before", driver=_driver(base)) as a,
        lumen.peer(CURRENT, "series", tag, n, "after", driver=_driver(CURRENT)) as b,
    ):
        assert a.row["inputs"] == b.row["inputs"]
        order = (b, a) if reverse else (a, b)
        for proc in order:
            proc.send("go")
            assert proc.receive() == "ready"
        for i in range(n):
            for proc in order if i % 2 == 0 else reversed(order):
                proc.send("draw")
                assert proc.receive() == "done"
        for proc in order:
            proc.send("warm")
            proc.finish()
        return dict(before=a.row, after=b.row)


def compare(base: Path, task: str, tag: str, n: int, jobs: int, reverse: bool) -> Report:
    """Check all common inputs and outputs, including geometry counts for profiles."""
    if task == "series":
        pair = _series(base, tag, n, reverse)
    else:
        trees = (("before", base), ("after", CURRENT))
        pair = {
            name: lumen.isolated(root, task, tag, n, name, jobs, driver=_driver(root))
            for name, root in (reversed(trees) if reverse else trees)
        }
    a, b = pair["before"], pair["after"]
    fields = {
        "series": ("fingerprint", "png_sha256", "png_bytes"),
        "profile": ("calls", "png_sha256", "png_bytes"),
        "parallel": ("png_sha256", "png_bytes"),
        "cache": ("calls", "misses", "hits", "shared", "size", "full_bytes", "full_entries"),
    }
    for field in ("inputs", "projection", "phase", "jobs", *fields[task]):
        assert a[field] == b[field], (tag, field, a[field], b[field])
    return dict(tag=tag, jobs=jobs, starts="after" if reverse else "before", **pair)


def run() -> None:
    """Print raw timings as JSON, emitting one progress line on stderr per pair."""
    if not __debug__:
        raise RuntimeError("Keep worker synchronization and parity checks enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("series", "parallel", "cache", "profile"))
    parser.add_argument("tags", nargs="*")
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--repeat", type=int)
    parser.add_argument("--reverse", action="store_true", help="Start with the candidate")
    args = parser.parse_args()
    base = verify(args.base)
    task = args.task
    defaults, count = ac.BATCHES[task]
    n = args.repeat if args.repeat is not None else count
    if n < 1:
        parser.error("Use a positive repeat count")
    if task != "series" and any(tag in ac.PHASES for tag in args.tags):
        parser.error("Use series for explicit phase comparisons")
    rows = []
    for i, tag in enumerate(args.tags or defaults):
        for jobs in (1, 2) if task == "parallel" else (1,):
            reverse = args.reverse != bool((i + jobs - 1) % 2)
            row = compare(base, task, tag, n, jobs, reverse)
            rows.append(row)
            field = "warm_ms" if task == "cache" else "wall_ms"
            values = [row[name].get(field, {}).get("median", "profile") for name in ("before", "after")]
            print(tag, jobs, *values, file=sys.stderr, flush=True)
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                platform=platform.platform(),
                pillow=Image.__version__,
                zlib=features.version_codec("zlib"),
                baseline=BASE,
                task=task,
                repeat=n,
                cases=rows,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
