"""Inspect the actual animated file, including its composited differences."""

import hashlib
import json
import random
import subprocess
import sys
import time
from io import BytesIO
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops, ImageSequence, ImageStat

import flow
import history
import structure as s
import vesper
from aureole import scene
from jadeweave import leaves
from vesper import media, motion


def _case(bloom=False):
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, 336 if bloom else 1)
    return p, 1.0, 0.62, False, 2, "flowering" if bloom else "first_growth"


def _changed(a, b):
    red, green, blue = ImageChops.difference(a, b).split()
    return ImageChops.lighter(red, ImageChops.lighter(green, blue)).point([0] + [255] * 255)


@pytest.mark.parametrize("bloom", [False, True])
def test_local_decoder_plays_a_registered_once_only_sequence(bloom):
    p, w, v, wind, q, kind = _case(bloom)
    still = Image.open(BytesIO(flow.paint(p, w, v, (), wind, q))).convert("RGB")
    exposure = motion.prepare(p, w, v, wind, q, kind)
    assert exposure is not None
    with patch.object(motion.Exposure, "frame", autospec=True, side_effect=motion.Exposure.frame) as draw:
        data = media.encode(exposure)
    assert sorted(c.args[1] for c in draw.call_args_list) == [i / 16 for i in range(17)]
    assert media.FILENAME == "plant.gif" and data[:6] == b"GIF89a"
    assert 0 < len(data) <= 768 * 1024 < media.MAX_BYTES == 1 << 20
    assert b"NETSCAPE2.0" not in data and b"ANIMEXTS1.0" not in data
    with Image.open(BytesIO(data)) as gif:
        assert gif.format == "GIF" and gif.is_animated and gif.size == still.size
        assert "loop" not in gif.info
        assert gif.n_frames == 17
        durations = []
        photos = []
        for fr in ImageSequence.Iterator(gif):
            assert fr.disposal_method == 1
            durations.append(fr.info["duration"])
            decoded = fr.convert("RGBA")
            assert decoded.getchannel("A").getextrema() == (255, 255)
            photos.append(decoded.convert("RGB"))
    expected = media._indexed(exposure)
    for frame, pixels in zip(expected, photos, strict=True):
        assert frame.getextrema()[1] < 255
        assert frame.convert("RGB").tobytes() == pixels.tobytes()
    assert tuple(durations) == media.DURATIONS
    assert 3000 <= sum(durations) == 3600 <= 5000 and min(durations) >= 100
    assert durations[-1] > durations[0] > durations[1]
    assert photos[0].tobytes() == photos[-1].tobytes()
    assert max(ImageStat.Stat(ImageChops.difference(still, photos[0])).mean) < 2.5
    raw = [exposure.frame(i / 16) for i in range(17)]
    for i, (before, after) in enumerate(pairwise(photos)):
        actual = _changed(before, after)
        ideal = _changed(raw[i], raw[i + 1])
        assert actual.getbbox()
        assert ImageChops.subtract(actual, ideal).getbbox() is None
        # A smooth gradient may coalesce into one palette entry but no
        # failed disposal may leave a stale or transparent rectangle.
        error = ImageChops.difference(raw[i], before)
        assert max(ImageStat.Stat(error).rms) < 4
        assert max(b for _, b in error.getextrema()) < 55
    assert _changed(photos[0], photos[6]).crop((0, scene.WATER_Y, 480, 600)).getbbox()


def test_only_palette_samples_need_the_whole_frame_and_thresholds_stay_globally_registered():
    # Independent full-canvas oracle. The three responses use different
    # channels. Their bounding box starts odd, has holes and touches the edge.
    size = media.SIZE
    x = Image.linear_gradient("L").resize(size)
    y = x.transpose(Image.Transpose.ROTATE_90).resize(size)
    base = Image.merge("RGB", (x, y, ImageChops.screen(x, y)))
    heart, fold, edge = (Image.new("RGB", size) for _ in range(3))
    heart.paste((0, 0, 68), (171, 235, 315, 296))
    fold.paste((0, 83, 0), (219, 340, 349, 440))
    edge.putpixel((377, 599), (74, 0, 0))
    exposure = motion.Exposure(base, heart, fold, edge)
    bound = (378 - 171, 600 - 235)

    reference = motion.Exposure.frame
    steps = [i / 16 for i in range(17)]
    samples = {i: reference(exposure, steps[i]) for i in (0, 6, 9)}
    palette = media._palette(samples)
    sky = base.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)
    threshold = media._threshold()
    fixed = Image.new("L", size, 255)
    fixed.paste(0, (171, 235, 315, 296))
    fixed.paste(0, (219, 340, 349, 440))
    fixed.putpixel((377, 599), 0)
    with patch.object(motion.Exposure, "frame", autospec=True, side_effect=reference) as draw:
        for u, actual in zip(steps, media._indexed(exposure), strict=True):
            full = ImageChops.add(reference(exposure, u), threshold, offset=-128)
            expected = full.quantize(palette=palette, dither=Image.Dither.NONE)
            expected.paste(sky, (0, 0), fixed)
            assert actual.getpalette() == expected.getpalette() and actual.tobytes() == expected.tobytes()
    assert sorted(c.args[1] for c in draw.call_args_list) == steps
    for (view, u), _ in draw.call_args_list:
        required = size if u * 16 in samples else bound
        assert {layer.size for layer in (view.rest, view.heart, view.fold, view.edge)} == {required}


def test_the_animated_recipe_is_separate_from_both_event_and_content(monkeypatch):
    p, w, v, wind, q, kind = _case()
    static = flow.fingerprint(p, w, v, (), wind, q)
    key = media.fingerprint(static, kind)
    assert key != static and len(key) == 32
    assert media.fingerprint(static, "flowering") != key
    for args in [
        (p, w - 0.01, v, (), wind, q),
        (p, w, v, (), not wind, q),
        (p, w, v, (), wind, 1),
        (p, w, 0.0, (), wind, q),
        (_case(True)[0], w, v, (), wind, q),
    ]:
        assert media.fingerprint(flow.fingerprint(*args), kind) != key
    with monkeypatch.context() as m:
        m.setattr(vesper, "VERSION", "future")
        assert media.fingerprint(static, kind) != key
    with monkeypatch.context() as m:
        m.setattr(media, "DURATIONS", tuple(reversed(media.DURATIONS)))
        assert media.fingerprint(static, kind) != key
    assert media.fingerprint(static, kind) == key
    assert hashlib.sha256(media.animate(*_case())).digest() != key


def test_at_most_one_attempt_and_no_attachment_on_hidden_unchanging_or_invalid_results():
    args = _case()
    with patch.object(media, "encode", side_effect=AssertionError):
        assert media.animate(*args[:-1], "flowering") is None
    exp = motion.prepare(*args)
    assert exp
    dark = Image.new("RGB", (480, 600))
    assert media.encode(motion.Exposure(exp.rest, dark, dark, dark)) is None
    with patch.object(media, "_write", return_value=b"GIF89a" + bytes(1 << 20)) as write:
        assert media.encode(exp) is None
        write.assert_called_once()
    with patch.object(media, "_write", return_value=b"GIF89a" + bytes(300)) as write:
        with pytest.raises(OSError):
            media.encode(exp)
        write.assert_called_once()
    with (
        patch.object(media, "_write", side_effect=OSError("test encoder failure")) as write,
        pytest.raises(OSError),
    ):
        media.animate(*args)
    write.assert_called_once()


@pytest.mark.parametrize(
    ("seed", "initial", "steps", "water", "breadth", "depth", "voice", "phase", "count"),
    [
        (0x00FF_FFF8_001F_C07F, 0.12, 3, 0.88, 0.45, 1.0, 0.0, 1, 0),
        (0x00FF_FC00_001F_FF80, 0.08, 37, 1.0, 0.72, 0.855, 0.5, 2, 8),
        (0x00FF_FC00_001F_FF80, 0.08, 37, 1.0, 0.72, 0.45, 0.5, 2, 12),
    ],
)
def test_one_real_cup_can_be_hidden_or_leave_too_few_changes(
    seed, initial, steps, water, breadth, depth, voice, phase, count
):
    """Keep both old openings. The second just reaches the threshold at 19/20."""
    genome = s.genome_from_seed(seed)
    drivers = breadth, 0.45, 0.0, depth
    sprout = s.grow(s.germinate(seed), genome, initial, steps, *drivers)
    before = s.grow(sprout, genome, water, 335, *drivers)
    after = s.grow(before, genome, water, 1, *drivers)
    assert history.transitions(before, after, 0) == ["flowering"]
    assert after.stats.bloom_count == 1 and vesper.visible("flowering", after, water)
    assert sum(leaves.flower(after, water, tip) for tip in after.active_tips) == 1

    exposure = motion.prepare(after, water, voice, False, phase, "flowering")
    if not count:
        assert exposure is None
    else:
        assert exposure is not None
        frames, delays = media._changes(media._indexed(exposure))
        assert 1 < len(frames) == count and sum(delays) == 3600
        if count == 12:
            data = media.animate(after, water, voice, False, phase, "flowering")
            assert data
            with Image.open(BytesIO(data)) as gif:
                assert gif.n_frames == 12
                assert tuple(frame.info["duration"] for frame in ImageSequence.Iterator(gif)) == tuple(delays)
            return
        assert len(frames) < 12
    with patch.object(media, "_write", side_effect=AssertionError("Unnecessary GIF")):
        assert media.animate(after, water, voice, False, phase, "flowering") is None


def test_no_implicit_clock_or_rng_and_no_cross_talk_between_foreign_encodings(monkeypatch):
    original = random.getstate()
    first = media.animate(*_case())
    assert first

    def forbidden(*args, **kwargs):
        raise AssertionError("Implicit time in the optical path")

    with monkeypatch.context() as m:
        for clock in ("time", "time_ns", "monotonic", "monotonic_ns", "perf_counter", "perf_counter_ns"):
            m.setattr(time, clock, forbidden)
        bloom = media.animate(*_case(True))
        assert bloom and bloom != first
        assert first == media.animate(*_case())
    assert random.getstate() == original


def test_cross_process_preparation_rgb_indexed_composites_and_encoded_bytes():
    script = """
import sys,hashlib,random,os,json
random.seed(int(os.environ["PYTHONHASHSEED"]))
from io import BytesIO
from PIL import Image, ImageSequence
import structure as s
from vesper import media, motion
p=s.deserialize(json.load(sys.stdin))
e=motion.prepare(p,1.,.62,False,2,'flowering')
for im in [e.rest,e.heart,e.fold,e.edge,*[e.frame(i/16) for i in range(17)]]:
    sys.stdout.buffer.write(hashlib.sha256(im.tobytes()).digest())
data=media.encode(e)
with Image.open(BytesIO(data)) as f:
    for frame in ImageSequence.Iterator(f):
        sys.stdout.buffer.write(hashlib.sha256(frame.convert('RGB').tobytes()).digest())
sys.stdout.buffer.write(data)
"""
    args = _case(True)
    exposure = motion.prepare(*args)
    data = media.encode(exposure)
    assert data
    raw = [
        exposure.rest,
        exposure.heart,
        exposure.fold,
        exposure.edge,
        *[exposure.frame(i / 16) for i in range(17)],
    ]
    with Image.open(BytesIO(data)) as f:
        pictures = [im.convert("RGB") for im in ImageSequence.Iterator(f)]
    expected = b"".join(hashlib.sha256(im.tobytes()).digest() for im in [*raw, *pictures]) + data
    for salt, tz in (("235", "UTC+10"), ("115109", "UTC-7")):
        result = subprocess.check_output(
            [sys.executable, "-c", script],
            cwd=Path(__file__).resolve().parents[1],
            env={"PYTHONHASHSEED": salt, "TZ": tz},
            input=json.dumps(s.serialize(args[0])).encode(),
        )
        assert result == expected


def test_quiet_leafless_extension_preserves_duration_when_identical_frames_coalesce():
    w = 0.1001
    plant = s.grow(s.germinate(42), s.genome_from_seed(42), w, 45)
    exposure = motion.prepare(plant, w, 0.0, False, 0, "first_growth")
    assert exposure
    data = media.encode(exposure)
    assert data
    held = []
    for frame, delay in zip(media._indexed(exposure), media.DURATIONS, strict=True):
        raw = frame.convert("RGB").tobytes()
        if held and raw == held[-1][0]:
            held[-1][1] += delay
        else:
            held.append([raw, delay])
    with Image.open(BytesIO(data)) as gif:
        assert 12 <= gif.n_frames == len(held) < 17
        assert sum(d for _, d in held) == sum(media.DURATIONS)
        for actual, (pixels, ms) in zip(ImageSequence.Iterator(gif), held, strict=True):
            assert actual.info["duration"] == ms
            assert actual.convert("RGB").tobytes() == pixels
