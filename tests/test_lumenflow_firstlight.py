"""Firstlight's approved high-water exposure change, isolated from the rest of the scene."""

import hashlib
import io
import math
import random
from itertools import pairwise
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat, features

import firstlight as art
import render
import structure

# SHA-256 of concatenated files and decoded rasters, in firstlight_review order.
# Both historical groups were independently rendered at c87b8cb, before v2.
LOW = (
    "05b55829fe5ac154c9f359db55528b0cc59d4e120e67ba5f81bf9fb9f1d7766d",
    "e908419fcff024ad5f75f4ff8b9ceadbaeea8ba05df4d71662030ccda18c936d",
)
HIGH_V1 = (
    "924007550d4685595d13c60d74c0f53f326498b14652965351aa8706bd90095d",
    "ad9eb2ddfcd57e614925bffa8b63a307440d703312b35dce892497cb99bf9db3",
)
HIGH_V2 = (
    "1161fe12679d084068205d341c411854868b1edd6120453b3265a9de239e5589",
    "af31ca7a4ac7ec4483246d0bff1644ea686155c84d87bfe007390cf563a23b1c",
)


def test_local_shoulder_is_bounded_monotone_and_smooth_at_the_join():
    knee = art.emission(0.60)
    assert knee == 0.8
    for i in range(1001):
        p = art.emission(i / 1000)
        q = art._exposure(p)
        assert 0 <= q <= p <= 1 and math.isfinite(q)
        if i <= 600:
            assert q == p
        else:
            assert knee < q < min(p, knee + 1 / 24)
    assert all(a < b for a, b in pairwise(art._exposure(i / 10000) for i in range(10001)))
    for h in (-1e-7, 1e-7):
        assert (art._exposure(knee + h) - knee) / h == pytest.approx(1, abs=3e-6)


def test_both_versions_of_the_twelve_seed_matrix():
    rng = random.Random("firstlight:review:1")
    hashes = {key: (hashlib.sha256(), hashlib.sha256()) for key in (LOW, HIGH_V1, HIGH_V2)}

    def remember(key, png):
        image = Image.open(io.BytesIO(png))
        assert image.size == art.SIZE and image.mode == "RGB"
        binary, rgb = hashes[key]
        binary.update(png)
        rgb.update(image.tobytes())
        return image

    for _ in range(12):
        seed = rng.getrandbits(63)
        plant = structure.germinate(seed)
        assert render.projection(plant) == "firstlight/2"
        bright = []
        for m in (0, 0.08, 0.15, 0.40, 0.75, 1):
            png = render.render(plant, m, structure.genome_from_seed(seed), 1, True).getvalue()
            if m <= 0.4:
                remember(LOW, png)
                continue
            current = remember(HIGH_V2, png)
            assert art.portrait(seed, m).getvalue() == png
            # Disable just the shoulder. Require even these recomputed v1
            # frames to match their original, independent reference digests.
            with patch.object(art, "_exposure", lambda power: power):
                old = remember(HIGH_V1, art.portrait(seed, m).getvalue())
            box = ImageChops.difference(old, current).getbbox()
            assert box is not None
            x, y, right, bottom = box
            assert 190 < x < right < 290 and 195 < y < bottom < 304
            assert right - x <= 64 and bottom - y <= 110
            core = (210, 192, 270, 258)
            region = current.crop(core).convert("L")
            bright.append(ImageStat.Stat(region).mean[0])
            assert sum(region.histogram()[248:]) < sum(old.crop(core).convert("L").histogram()[248:])
        assert bright[0] < bright[1]

    for key, (binary, rgb) in hashes.items():
        assert rgb.hexdigest() == key[1]
        if features.version_codec("zlib") == "1.3.1":
            assert binary.hexdigest() == key[0]


def test_sparse_dust_matches_whole_frame_filters_and_original_screen_colours():
    raw = random.Random("screen").randbytes(art.SIZE[0] * art.SIZE[1] * 3)
    backdrop = Image.frombytes("RGB", art.SIZE, raw)
    for seed in (*range(18), 2**63 - 1):
        a, b = backdrop.copy(), backdrop.copy()
        shape = art.identity(seed)
        art._dust(a, shape)
        # Reconstruct the original full-size mask, including close neighbours
        # and the edge where the convolution extends the nearest sample.
        for layer, count in enumerate([24, 73, 32]):
            rng = art._stream(seed, f"dust:{layer}")
            mask = Image.new("L", art.SIZE)
            draw = ImageDraw.Draw(mask)
            for _ in range(count):
                x = rng.uniform(5, 475)
                y = rng.uniform(28, 476)
                r = rng.uniform(0.2, 1.2) * (2 if not layer else 0.7)
                draw.ellipse((x - r, y - r, x + r, y + r), rng.randrange(52, 220))
            if layer < 2:
                mask = mask.filter(ImageFilter.GaussianBlur(2.4 if not layer else 0.7))
            art._light(b, mask, (255, 226, 159), [0.20, 0.48, 0.77][layer])
            haze = mask.reduce(2).filter(ImageFilter.BoxBlur(1.5))
            art._light(b, haze.resize(art.SIZE, Image.Resampling.BILINEAR), (255, 205, 132), 0.50)
        assert a.tobytes() == b.tobytes()


def test_expanded_dust_boxes_stay_disjoint_aligned_and_inside_the_original_canvas():
    boxes = []
    for x, y in ((5, 28), (475, 476), (131, 109), (171, 109), (151, 129), (151, 97), (151, 114)):
        art._dust_region(boxes, x, y, 2.4, 16)
    assert len(boxes) == 3
    for i, (a, b, c, d) in enumerate(boxes):
        assert 0 <= a < c <= art.SIZE[0] and 0 <= b < d <= art.SIZE[1]
        assert all(v % 2 == 0 for v in (a, b, c, d))
        for x, y, right, bottom in boxes[i + 1 :]:
            assert c <= x or right <= a or d <= y or bottom <= b


def test_reducing_nonempty_detail_boxes_keeps_the_two_pass_rounding_at_every_edge():
    w, h = (n * art.S for n in art.TILE)
    mask = Image.new("L", (w, h))
    assert art._detail(mask).getbbox() is None
    samples = [(0, 0), (w - 5, h - 4), (0, h - 3), (w - 4, 0)]
    samples += [(360 + x, 540 + y) for x in range(art.S) for y in range(art.S)]
    for x, y in samples:
        mask = Image.new("L", (w, h))
        draw = ImageDraw.Draw(mask)
        draw.line((x, y, x + 7, y + 13), 127, 3)
        draw.rectangle((x, y, x + 3, y + 1), 248)
        assert art._detail(mask) == mask.resize(art.TILE, Image.Resampling.BOX)
