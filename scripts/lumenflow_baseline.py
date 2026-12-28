"""Replay a trusted, unpacked c87b8cb tree in its own Python interpreter.

Run from the root with an empty scratch directory outside the checkout.
The Lumenflow review and benchmark share the same source check.
"""

from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import flow
import structure as s

BASE = "c87b8cb6fa48c45d0a54cf82208c45dd19946e0b"
SOURCE = "d3b35a2fbe1fc6df8e3b6c82e180668a349116bec7e9493b6737eac2b83e56ec"


def verify(root: Path) -> Path:
    """Catch a stale export or a mixed painter before starting a comparison."""
    root = root.resolve()
    paths = [p.relative_to(root) for p in (root / "jadeweave").glob("*.py")]
    paths.extend(
        Path(p)
        for p in (
            "flow.py",
            "render.py",
            "structure.py",
            "firstlight.py",
            "scripts/jadeweave_study.py",
            "bench/jadeweave_cost.py",
        )
    )
    checksum = hashlib.sha256()
    for path in sorted(paths):
        checksum.update(path.as_posix().encode() + b"\0" + (root / path).read_bytes())
    if checksum.hexdigest() != SOURCE:
        raise ValueError(f"Expected a clean export of {BASE}")
    return root


# Only the old checkout appears on the child import path, even if the
# launching process already imported every current module. No pickle.
_REPLAY = """
import json, sys
sys.path.insert(0, sys.argv[1])
import flow, jadeweave, render, structure as s

record, digest, water, voice, wind = json.load(sys.stdin)
plant = s.deserialize(record)
assert flow._body(plant).hex() == digest
assert render.FIRSTLIGHT == 'firstlight/1' and jadeweave.VERSION == 'jadeweave/1'
sys.stdout.buffer.write(flow.paint(plant, water, voice, (), wind))
"""


def earlier(root: Path, plant: s.Structure, water: float, voice: float = 0.0, wind: bool = False) -> bytes:
    """Render the identical validated body in the previously verified archive."""
    request = s.serialize(plant), flow._body(plant).hex(), water, voice, wind
    return subprocess.check_output(
        [sys.executable, "-I", "-c", _REPLAY, str(root)],
        input=json.dumps(request, allow_nan=False).encode(),
    )


def witnesses() -> list[tuple[s.Structure, float, float, bool]]:
    """Historical pixel witnesses from test_jadeweave_contract, in original order."""
    seed = 0x5A5A1234
    p, g = s.germinate(seed), s.genome_from_seed(seed)
    for water, steps, breadth, rhythm, warmth, depth in (
        (0.75, 200, 0.8, 0.6, 0.3, 0.7),
        (0.30, 120, 0.4, 0.5, 0.0, 0.5),
        (0.03, 60, 0.5, 0.5, 0.0, 0.5),
        (0.65, 150, 0.9, 0.9, 0.9, 0.9),
    ):
        p = s.grow(p, g, water, steps, breadth, rhythm, warmth, depth)
    seed = 0x5A5A1234ABCD0F0F
    flowers = s.grow(s.germinate(seed), s.genome_from_seed(seed), 0.7, 360, 0.8, 0.5, 1)
    return [(p, 0.8, 0.0, False), (p, 0.1, 1.0, True), (flowers, 0.86, 0.0, False)]


def archive(root: Path, folder: Path) -> None:
    """Retain the three original RGB rasters in a single lossless strip."""
    sheet = Image.new("RGB", (1440, 600))
    for j, args in enumerate(witnesses()):
        with Image.open(io.BytesIO(earlier(root, *args))) as frame:
            assert frame.size == (480, 600) and frame.mode == "RGB"
            sheet.paste(frame, (j * 480, 0))
    sheet.save(folder / "jadeweave-archive.png", compress_level=9)


if __name__ == "__main__":
    archive(verify(Path(sys.argv[1])), Path(sys.argv[2]))
