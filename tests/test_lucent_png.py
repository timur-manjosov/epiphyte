"""The fixed PNG predictors are reversible at both the cut and the outer edges."""

import io
import zlib

import pytest
from PIL import Image

from aureole import portrait


@pytest.mark.parametrize("size", [(1, 1), (2, 1), (1, 5), (19, 17), (480, 600)])
def test_fixed_predictions_reverse_in_every_channel(size):
    w, h = size
    source = (bytes((255, 0, 7, 0, 237, 6, 254, 1, 246, 8, 205, 255, 111)) * (w * h))[: 3 * w * h]
    original = Image.frombytes("RGB", size, source)
    result = portrait.encode(original)
    assert result.tell() == 0
    data = result.read()
    assert original.tobytes() == source
    assert portrait.encode(original).getvalue() == data
    with Image.open(io.BytesIO(data), formats=["PNG"]) as check:
        check.verify()
    with Image.open(io.BytesIO(data), formats=["PNG"]) as decoded:
        assert decoded.size == size and decoded.mode == "RGB" and decoded.tobytes() == source

    # Decode the raw IDAT rows as well. A Sub row starts afresh on the
    # left edge even when a non-black Up row directly precedes it.
    assert data[37:41] == b"IDAT" and data[-8:-4] == b"IEND"
    raw = zlib.decompress(data[41:-16])
    stride = 3 * w + 1
    assert len(raw) == stride * h
    cut = h * 3 // 4
    assert raw[::stride] == bytes([2]) * cut + bytes([1]) * (h - cut)
    for row in {0, max(0, cut - 1), cut, h - 1}:
        for i in range(w * 3):
            offset = row * w * 3 + i
            prev = (
                (source[offset - 3 * w] if row else 0) if row < cut else (source[offset - 3] if i >= 3 else 0)
            )
            assert raw[row * stride + 1 + i] == (source[offset] - prev) % 256


@pytest.mark.parametrize("mode", ["L", "P", "RGBA"])
def test_room_writer_refuses_mislabelling_other_formats(mode):
    with pytest.raises(ValueError, match="RGB"):
        portrait.encode(Image.new(mode, (5, 6)))


def test_custom_writer_versions_are_local_to_the_two_current_domains(monkeypatch):
    import sys
    from dataclasses import astuple

    from PIL import features

    import flow
    import structure as s
    from vesper import media

    seed = s.germinate(42)
    stem = s.grow(seed, s.genome_from_seed(42), 1.0, 1)
    annual = (s.Ring(2022, 0.64, True),)
    # PngImagePlugin can report a different zlib from compressobj.
    codec = sys.implementation.name, tuple(sys.version_info), zlib.ZLIB_RUNTIME_VERSION
    assert flow.GROWN_RUNTIME == flow.RINGS_RUNTIME == codec

    def keys():
        closed = flow.fingerprint(seed, 1.0, 0, (), False)
        open_ = flow.fingerprint(stem, 1.0, 0, (), False)
        section = flow.fingerprint(stem, 1.0, 0, annual, False)
        return closed, open_, section, media.fingerprint(open_, "first_growth")

    closed, opened, section, gif = keys()
    assert closed == flow.digest((flow.VERSION, "firstlight/2", 42, 1.0))
    assert opened == flow.digest(
        (flow.VERSION, "aureole/2", codec, flow._body(stem).hex(), 1.0, s.root_spread(0), False, 0)
    )
    assert section == flow.digest((flow.VERSION, "rings/2", codec, 42, [astuple(r) for r in annual]))
    legacy = (*codec[:-1], features.version_codec("zlib"))
    assert opened != flow.digest(
        (flow.VERSION, "aureole/1", legacy, flow._body(stem).hex(), 1.0, s.root_spread(0), False, 0)
    )
    assert section != flow.digest((flow.VERSION, "rings/1", 42, [astuple(r) for r in annual]))
    other = (*codec[:-1], codec[-1] + "-different")
    with monkeypatch.context() as change:
        change.setattr(flow, "RINGS_RUNTIME", other)
        a, b, c, d = keys()
        assert a == closed and b == opened and c != section and d == gif
    with monkeypatch.context() as change:
        change.setattr(flow, "GROWN_RUNTIME", other)
        a, b, c, d = keys()
        assert a == closed and b != opened and c == section and d != gif
