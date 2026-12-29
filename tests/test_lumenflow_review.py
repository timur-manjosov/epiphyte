"""Check the evidence independently of the offline plate layout code."""

import csv
import hashlib
import io
from pathlib import Path

import pytest
from PIL import Image, features

import flow
import jadeweave
import structure as s
from scripts import lumenflow_diagnostics

GALLERY = Path(__file__).resolve().parents[1] / "assets/reviews/lumenflow"


def entries(name):
    with (GALLERY / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def test_dense_canopy_keeps_every_sample_with_a_smaller_lossless_stream():
    seed = (1 << 63) - 1
    body = s.grow(s.germinate(seed), s.genome_from_seed(seed), 1.0, 45, 0.8, 0.5, 0.5, 0.5)
    assert len(body.nodes) == 218 and len(body.active_tips) == 16
    data = lumenflow_diagnostics.replay(body, 1.0).getvalue()
    previous = io.BytesIO()
    with Image.open(io.BytesIO(data)) as frame:
        assert frame.mode == "RGB" and frame.size == (480, 600)
        assert hashlib.sha256(frame.tobytes()).hexdigest() == (
            "df6110a341d3dd41c90a1da9ee0ad7f7a763d937842a3f4f1b9075684389c692"
        )
        frame.save(previous, "PNG", compress_level=2)
    if features.version_codec("zlib") == "1.3.1":
        # Reconstruct the earlier Lumenflow bytes from the decoded samples.
        assert hashlib.sha256(previous.getvalue()).hexdigest() == (
            "ea165b52ddef4ea9de5ad2514decbe586109f0a6717b4e3e4b815a93570a1214"
        )
        assert len(data) < len(previous.getvalue())


def test_light_diagnostic_accepts_the_actual_png_and_rejects_one_wrong_channel():
    body = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 2)
    with Image.open(GALLERY / "hero-first.png") as original:
        trace = lumenflow_diagnostics.inspect(body, 1.0, 0.0, original)
        assert trace.visible.getbbox()
        changed = original.copy()
        wrong_size = Image.frombytes("RGB", original.size[::-1], original.tobytes())
        wrong_mode = Image.frombytes("YCbCr", original.size, original.tobytes())
    r, g, b = changed.getpixel((0, 0))
    changed.putpixel((0, 0), (r, g ^ 1, b))
    for different in (changed, wrong_size, wrong_mode):
        with pytest.raises(ValueError, match="portrait"):
            lumenflow_diagnostics.inspect(body, 1.0, 0.0, different)


def test_review_files_match_their_index_and_full_portraits_replay_from_the_recorded_lives():
    plates = entries("plates.csv")
    assert {p["image"] for p in plates} == {p.name for p in GALLERY.iterdir() if p.suffix in (".png", ".jpg")}
    for info in plates:
        path = GALLERY / info["image"]
        assert path.stat().st_size == int(info["bytes"])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"]
        with Image.open(path) as frame:
            assert frame.size == (int(info["width"]), int(info["height"]))
            frame.verify()

    portraits = [p for p in entries("manifest.csv") if int(p["retained_png"])]
    assert {p["file"] for p in portraits} == {
        p.name for p in GALLERY.iterdir() if p.name.startswith(("hero-", "large-")) and p.suffix == ".png"
    }
    assert len(portraits) >= 8
    for p in portraits:
        assert p["origin"] == "simulation"
        first, *steps = p["simulation_steps_m_breadth_rhythm_warmth_depth"].split(" / ")
        assert first == "germinate " + p["seed_hex"]
        body = s.germinate(int(p["seed_hex"], 16))
        genome = s.genome_from_seed(body.seed)
        for step in steps:
            action, n, water, breadth, rhythm, warmth, depth = step.split()
            assert action == "grow"
            drivers = map(float, (breadth, rhythm, warmth, depth))
            body = s.grow(body, genome, float(water), int(n), *drivers)
        assert flow._body(body).hex() == p["body_digest"]
        assert jadeweave.VERSION == p["renderer"] == "lumenflow/1" and not s.is_germ(body)
        assert len(body.nodes) == int(p["nodes"]) and body.step_count == int(p["step"])
        data = lumenflow_diagnostics.replay(
            body, float(p["moisture"]), float(p["voice"]), bool(int(p["wind"]))
        ).getvalue()
        path = GALLERY / p["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == p["png_sha256"]
        with Image.open(path) as image:
            assert hashlib.sha256(image.tobytes()).hexdigest() == p["rgb_sha256"]
            with Image.open(io.BytesIO(data)) as fresh:
                assert image == fresh
        if features.version_codec("zlib") == "1.3.1":
            assert data == path.read_bytes()


def test_index_pairs_share_actual_body_and_display_inputs():
    rows = entries("manifest.csv")
    frames = {p["file"]: p for p in rows}
    assert len(frames) == len(rows)
    inputs = ("body_digest", "moisture", "voice", "spread", "wind", "origin")
    for p in rows:
        name = p["file"]
        if not name.endswith("-before.png"):
            continue
        suffix = "-after.png" if name.startswith("light-") else "-lumenflow.png"
        current = frames[name.removesuffix("-before.png") + suffix]
        assert all(p[k] == current[k] for k in inputs)
        assert (p["renderer"], current["renderer"]) in {
            ("firstlight/1", "firstlight/2"),
            ("jadeweave/1", "lumenflow/1"),
        }
    checks = entries("firstlight.csv")
    assert len(checks) == 72 and sum(int(p["unchanged"]) for p in checks) == 48
    for row in checks:
        a, b = frames[row["v1"]], frames[row["v2"]]
        assert all(a[k] == b[k] for k in inputs)
        assert a["png_sha256"] == row["v1_sha256"] and b["png_sha256"] == row["v2_sha256"]
        assert (
            (a["rgb_sha256"] == b["rgb_sha256"])
            == (int(row["pixels"]) == 0)
            == (float(row["moisture"]) <= 0.4)
        )


def test_historical_review_never_labels_the_new_room_as_a_lumenflow_picture(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import lumenflow_review as review

    book = review.Book(tmp_path, tmp_path, None)
    case = review.jade.cases()[0]
    frame = book.frame("first", case)
    assert book.frames[-1]["renderer"] == "lumenflow/1"
    with Image.open(GALLERY / "hero-first.png") as original:
        assert frame.image == original.copy()
    for name in ("filaments", "opal"):
        book.frame(name, case, method=name)
        assert book.frames[-1]["renderer"] == f"study/{name}-1"
