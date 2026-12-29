"""Observe one renderer in its own interpreter, with no second drawing."""

from __future__ import annotations

import hashlib
import struct
from collections.abc import Iterator
from contextlib import contextmanager
from unittest.mock import patch

from PIL import Image

from jadeweave.composition import Canvas, Origin


@contextmanager
def deposits() -> Iterator[dict[str, object]]:
    """Hash every ordered input and the actual light after all occlusion."""
    digest = hashlib.sha256()
    original = Canvas.deposit
    active: list[Image.Image] = []
    count = 0

    def observe(canvas: Canvas, tile: Image.Image, at: Origin, source: Image.Image | None = None) -> None:
        nonlocal count
        if not active:
            active.append(canvas.visible)
        assert active[0] is canvas.visible and tile.mode == "RGBA"
        count += 1
        digest.update(struct.pack(">iiII?", *at, *tile.size, source is not None))
        digest.update(tile.tobytes())
        if source is not None:
            assert source.mode == "RGB" and source.size == tile.size
            digest.update(source.tobytes())
        original(canvas, tile, at, source)

    record: dict[str, object] = {}
    with patch.object(Canvas, "deposit", observe):
        yield record
    if active:
        record.update(
            patches=count,
            tiles_sha256=digest.hexdigest(),
            visible_sha256=hashlib.sha256(active[0].tobytes()).hexdigest(),
        )
