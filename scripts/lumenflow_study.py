"""Two offline controls for the same anatomy, painter and occlusion model.

The review and cost probes use these in single-threaded, disposable processes.
No production module reads the study names or changes its drawing functions.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from unittest.mock import patch

from PIL import Image, ImageChops, ImageFilter

from jadeweave import SIZE, composition, foliage, light, material, wood

VARIANTS = ("filaments", "opal", "lumenflow")


def _tone(table: bytes, gain: float, opacity: float) -> bytes:
    """Scale RGB and alpha independently in the material lookup tables."""
    return bytes(min(255, round(v * (opacity if i % 4 == 3 else gain))) for i, v in enumerate(table))


def _narrow(visible: Image.Image) -> Image.Image:
    # Single sharp penumbra, low gain and a low ceiling.
    small = visible.reduce(material.SAMPLE)
    return small.filter(ImageFilter.GaussianBlur(1.6)).point(composition._shoulder(1.3, 80))


def _broad(visible: Image.Image) -> Image.Image:
    # Resolve the near field at output size and send a second, coarser
    # field much further into the room. Keep the same screen blend.
    small = visible.reduce(material.SAMPLE)
    near = small.filter(ImageFilter.GaussianBlur(2.6)).point(composition._shoulder(3.35, 122))
    far = small.reduce(4).filter(ImageFilter.GaussianBlur(3.7)).point(composition._shoulder(6.7, 85))
    return ImageChops.screen(near, far.resize(SIZE, Image.Resampling.BILINEAR))


@contextmanager
def study(name: str) -> Iterator[None]:
    """Replay two contrasting treatments without adding runtime settings."""
    if name not in VARIANTS:
        raise ValueError(f"Unknown control {name}")
    if name == "lumenflow":
        yield
        return
    narrow = name == "filaments"
    dye, bark, veins = foliage.membranes, wood.pigments, composition.pigments
    exponent = 1.4 if narrow else 0.6
    gain, opacity = (0.85, 1.06) if narrow else (1.11, 0.84)

    def membranes(hue: float, water: float, passenger: bool) -> list[bytes]:
        return [_tone(t, gain, opacity) for t in dye(hue, water, passenger)]

    def surface(water: float, passenger: bool) -> bytes:
        return _tone(bark(water, passenger), gain, 1)

    def ink(field: light.Field) -> composition.Ink:
        values = tuple(s**exponent for s in field.support)
        base = veins(replace(field, support=values))
        intensity = 0.60 if narrow else 1.38
        curve = bytes(min(255, round(v * intensity)) for v in range(256))
        return replace(base, wood=base.wood.translate(curve), leaf=base.leaf.translate(curve))

    with (
        patch.object(foliage, "membranes", membranes),
        patch.object(wood, "pigments", surface),
        patch.object(composition, "pigments", ink),
        patch.object(composition, "scatter", _narrow if narrow else _broad),
    ):
        yield
