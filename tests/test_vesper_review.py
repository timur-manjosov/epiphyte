"""The offline review must show the exact snapshots and the real file contract."""

from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops, ImageSequence, features

import flow
import history
from aureole import water
from jadeweave import anatomy
from vesper import media


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import vesper_study

    return vesper_study


@pytest.mark.parametrize("index", [0, 9])
def test_both_treatments_use_one_observed_real_poststate_and_end_at_it(study, index):
    trial = study.TRIALS[index]
    before, after = trial.transition()
    assert history.transitions(before.plant, after.plant, 0) == [trial.kind]
    args = trial.inputs(after.plant)
    expected = Image.open(BytesIO(flow.paint(*args))).convert("RGB")
    original = flow.fingerprint(*args)
    with (
        patch.object(anatomy, "analyse", wraps=anatomy.analyse) as geometry,
        patch.object(water, "reflect", wraps=water.reflect) as pool,
    ):
        a = study.unfolding(trial, after.plant)
        geometry.assert_called_once()
        assert pool.call_count == 2
    b = trial.expose(after.plant)
    assert a.frame(1) == b.frame(1) == b.frame(0) == expected
    assert a.frame(0) != a.frame(0.5) != a.frame(1)
    assert not ImageChops.subtract(a.frame(0), a.frame(0.5)).getbbox()
    assert not ImageChops.subtract(a.frame(0.5), expected).getbbox()
    assert not ImageChops.subtract(expected, b.frame(0.5)).getbbox()
    assert original == flow.fingerprint(*args)
    for treatment in (a, b):
        data = media.encode(treatment)
        assert data
        with Image.open(BytesIO(data)) as gif:
            assert 12 <= gif.n_frames <= 17
            assert sum(fr.info["duration"] for fr in ImageSequence.Iterator(gif)) == 3600


def test_comparison_uses_original_frames_and_preserves_playback_metadata(study):
    trial = study.TRIALS[0]
    _, after = trial.transition()
    take = trial.expose(after.plant)
    raw = [take.frame(i / 16) for i in range(17)]
    for name in ("apng", "webp", "lossy", "ordered", "diffusion", "plain", "local", "median"):
        if name in ("webp", "lossy") and not features.check("webp"):
            continue
        data = study.alternate(name, take, raw)
        with Image.open(BytesIO(data)) as reader:
            durations = []
            pictures = []
            for frame in ImageSequence.Iterator(reader):
                pictures.append(frame.convert("RGB").tobytes())
                durations.append(frame.info["duration"])
            assert len(pictures) == len(raw)
            assert durations == list(media.DURATIONS)
            if name in ("apng", "webp"):
                assert pictures == [im.tobytes() for im in raw]
                assert reader.info["loop"] == 1
            elif name != "lossy":
                assert reader.format == "GIF" and "loop" not in reader.info
    with pytest.raises(ValueError):
        study.alternate("accident", take, raw)
    assert [take.frame(i / 16) for i in range(17)] == raw


def test_public_archive_matches_fresh_png_animation_and_auditable_biological_inputs(study, tmp_path):
    import hashlib
    import json

    import vesper_review as review

    from vesper import media

    out = tmp_path / "plates"
    raw = tmp_path / "raw"
    out.mkdir()
    raw.mkdir()
    book = review.Book(out, raw)
    trial = study.TRIALS[7]
    before, after = trial.transition()
    record = book.event(trial, keep=True)
    book.save()
    item = json.loads((out / "manifest.json").read_text())["events"][0]
    assert item == record
    assert (item["from"]["step"], item["to"]["step"]) == (335, 336)
    assert item["to"]["flowers"] == 1 and item["from"]["flowers"] == 0
    assert item["to"]["nodes"] == len(after.plant.nodes)
    for name, p in (("from", before.plant), ("to", after.plant)):
        info = item[name]
        assert info["fingerprint"] == flow.fingerprint(*trial.inputs(p)).hex()
        assert (raw / info["file"]).read_bytes() == flow.paint(*trial.inputs(p))
    media_file = item["media"][0]
    data = (out / media_file["file"]).read_bytes()
    assert data == media.animate(after.plant, trial.water, trial.voice, trial.wind, trial.phase, trial.kind)
    assert data == (raw / media_file["file"]).read_bytes()
    assert media_file["sha256"] == hashlib.sha256(data).hexdigest()
    assert media_file["duration_ms"] == sum(media_file["holds_ms"])
    assert media_file["temporal_spill"] == 0
    assert len(media_file["decoded_sha256"]) == media_file["frames"] == 17
    assert (raw / "single-rgb-06.png").exists()


def test_offline_magnification_distinguishes_spill_without_drawing_into_portraits(study):
    import vesper_review as review

    from jadeweave import SIZE

    take = study.TRIALS[0]
    _, result = take.transition()
    exp = take.expose(result.plant)
    rgb = study.frames(exp)
    indexed = review.inspect_movie("resonance", media.encode(exp), rgb)
    noisy = review.inspect_movie("diffusion", study.alternate("diffusion", exp, rgb), rgb)
    assert indexed.metrics["temporal_spill"] == 0 and not indexed.spill.getbbox()
    assert noisy.metrics["temporal_spill"] > 0 and noisy.spill.getbbox()
    a, b = indexed.samples[6].tobytes(), noisy.samples[6].tobytes()
    board = review.details("stem", {"resonance": indexed, "diffusion": noisy})
    assert board.width > 2 * SIZE[0] and board.height >= SIZE[1]
    assert indexed.samples[6].tobytes() == a and noisy.samples[6].tobytes() == b


def test_cup_detail_keeps_a_separate_non_flowering_leaf_control(study):
    import vesper_review as review

    trial = study.TRIALS[9]
    _, result = trial.transition()
    focus = trial.expose(result.plant).frame(6 / 16)
    blank = Image.new("L", focus.size)
    board = review.details("cups", {"original": review.Print({6: focus}, blank, blank, {})})
    x, y = review.PAD + 242 + 2 * 248, review.HEAD + 36
    jade = board.crop((x, y, x + 234, y + 204))
    petals = board.crop((x + 248, y, x + 482, y + 204))
    # The green control should contain a well lit leaf, but no warm centre.
    assert 85 < jade.getchannel("R").getextrema()[1] < 210
    assert petals.getchannel("R").getextrema()[1] >= 240
