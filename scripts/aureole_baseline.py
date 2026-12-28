"""Read the trusted Lumenflow merge in isolation for comparisons with Aureole."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import flow
import structure as s

BASE = "67d4e7eceb01ef2ad87b01fcdf558f7028679e6f"
SOURCE = "9760944e3252da226e725394dad42524bffe8f9e73416ae49fec75f55ceea9ff"


def verify(root: Path) -> Path:
    """Catch stale or mixed source trees before importing them in a worker."""
    root = root.resolve()
    patterns = ("*.py", "jadeweave/*.py", "aureole/*.py", "bench/*.py", "scripts/*.py")
    checksum = hashlib.sha256()
    for path in sorted(p for pattern in patterns for p in root.glob(pattern)):
        name = path.relative_to(root).as_posix().encode()
        checksum.update(name + b"\0" + path.read_bytes())
    if checksum.hexdigest() != SOURCE:
        raise ValueError(f"Expected a clean export of {BASE}")
    return root


_REPLAY = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import flow, render, structure
sys.path.append(sys.argv[2])
from aureole_witness import deposits

record, digest, water, voice, wind = json.load(sys.stdin)
plant = structure.deserialize(record)
assert flow._body(plant).hex() == digest
assert render.projection(plant) == ('firstlight/2' if structure.is_germ(plant) else 'lumenflow/1')
with deposits() as witness:
    png = flow.paint(plant, water, voice, (), wind)
sys.stdout.buffer.write(json.dumps(witness).encode() + b"\n")
sys.stdout.buffer.write(flow.fingerprint(plant, water, voice, (), wind))
sys.stdout.buffer.write(png)
"""


def earlier(
    root: Path, plant: s.Structure, water: float, voice: float, wind: bool
) -> tuple[bytes, bytes, dict[str, object]]:
    """Return key, PNG and deposit measurements from the verified export."""
    request = s.serialize(plant), flow._body(plant).hex(), water, voice, wind
    result = subprocess.check_output(
        [sys.executable, "-I", "-c", _REPLAY, str(root), str(Path(__file__).resolve().parent)],
        input=json.dumps(request, allow_nan=False).encode(),
    )
    summary, _, data = result.partition(b"\n")
    return data[:32], data[32:], json.loads(summary)
