"""One bounded GIF attempt, preserving the room across a single play.

This module runs on the render worker. It owns neither a playback clock nor
a cache. A caller can always return to an ordinary full colour portrait.
"""

from __future__ import annotations

import io
import math
from collections.abc import Callable, Iterator

from PIL import GifImagePlugin, Image, ImageChops

import flow
import vesper
from jadeweave import SIZE
from structure import Structure
from vesper import motion

FILENAME = "plant.gif"
MIME = "image/gif"
MAX_BYTES = 1 << 20
DURATIONS = (360,) + (170,) * 15 + (690,)  # milliseconds, whole GIF centiseconds
_SAMPLES = (0, 6, 9)
_CLEAR = 255


def fingerprint(static: bytes, kind: str) -> bytes:
    """Bind the complete static key (including runtime) to a versioned recipe."""
    return flow.digest((vesper.VERSION, kind, static.hex(), "GIF", SIZE, DURATIONS, _SAMPLES, "shared/1"))


def _palette(samples: dict[int, Image.Image]) -> Image.Image:
    # Preserve some of the rare vein, foil and petal colours against the
    # dominant deep blue. Sample actual pixels, including two lit views.
    w, h = SIZE[0] // 2, SIZE[1] // 2
    swatch = Image.new("RGB", (w, h * len(samples)))
    for i, index in enumerate(_SAMPLES):
        swatch.paste(samples[index].resize((w, h), Image.Resampling.NEAREST), (0, h * i))
    # Centre each of Pillow's six-bit cells. Weight by sqrt(population)
    # plus a floor for the finest accents before refining the median cut.
    cells = swatch.point([4 * (i // 4) + 2 for i in range(256)] * 3)
    counts = cells.getcolors(64**3)
    assert counts is not None
    data = b"".join(bytes(rgb) * (1 + math.isqrt(n)) for n, rgb in counts if isinstance(rgb, tuple))
    strip = Image.frombytes("RGB", (len(data) // 3, 1), data)
    return strip.quantize(colors=_CLEAR, method=Image.Quantize.MEDIANCUT, kmeans=1)


def _threshold() -> Image.Image:
    # A stationary 2x2 Bayer threshold. Its 0..3 offset also compensates
    # for the lower-corner lookup when mapping 8-bit RGB to a fixed palette.
    w, h = SIZE
    rows = bytes((128, 130)) * (w // 2) + bytes((131, 129)) * (w // 2)
    tile = Image.frombytes("L", SIZE, rows * (h // 2))
    return Image.merge("RGB", (tile, tile, tile))


def _moving(exposure: motion.Exposure) -> Image.Image:
    # An upper bound, independent of how any one frame rounds.
    peak = ImageChops.lighter(exposure.heart, ImageChops.lighter(exposure.fold, exposure.edge))
    r, g, b = peak.split()
    return ImageChops.lighter(r, ImageChops.lighter(g, b)).point([0] + [255] * 255)


def _indexed(
    exposure: motion.Exposure, check: Callable[[], None] = vesper.no_deadline
) -> Iterator[Image.Image]:
    steps = len(DURATIONS) - 1
    samples = {i: exposure.frame(i / steps) for i in _SAMPLES}
    check()
    palette = _palette(samples)
    check()
    # Error diffusion on the resting portrait once. Repeating it would
    # propagate changes downstream into entirely stationary water and sky.
    sky = samples[0].quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)
    check()
    moving = _moving(exposure)
    box = moving.getbbox()
    if box is None:
        for _ in DURATIONS:
            yield sky
        return

    # Only pointwise operations remain. Keep the global Bayer phase even
    # when the smallest box around the light and its reflection starts odd.
    mask = moving.crop(box)
    threshold = _threshold().crop(box)
    region = type(exposure)(
        exposure.rest.crop(box),
        exposure.heart.crop(box),
        exposure.fold.crop(box),
        exposure.edge.crop(box),
    )
    for i in range(steps + 1):
        check()
        rgb = samples.pop(i).crop(box) if i in samples else region.frame(i / steps)
        view = ImageChops.add(rgb, threshold, offset=-128)
        indexed = view.quantize(palette=palette, dither=Image.Dither.NONE)
        frame = sky.copy()
        frame.paste(indexed, box, mask)
        yield frame


def _write(frames: list[Image.Image], times: list[int]) -> bytes:
    # Include the spare index in the *target* table too. A short global
    # table can silently remap a transparent change back to index zero.
    palette = frames[0].getpalette()
    if palette is None or len(palette) != 3 * _CLEAR:
        raise ValueError("Unexpected Vesper palette")
    out = io.BytesIO()
    frames[0].save(
        out,
        "GIF",
        save_all=True,
        append_images=frames[1:],
        palette=[*palette, 0, 0, 0],
        optimize=False,
        duration=times,
        disposal=1,  # Keep the previous composite under the sparse changes.
        transparency=_CLEAR,
        # No Netscape loop extension. In particular, loop=0 would repeat forever.
    )
    return out.getvalue()


def _changes(indexed: Iterator[Image.Image]) -> tuple[list[Image.Image], list[int]]:
    frames: list[Image.Image] = []
    times: list[int] = []
    previous = None
    for image, delay in zip(indexed, DURATIONS, strict=True):
        if previous is None:
            frames.append(image)
        else:
            change = ImageChops.subtract_modulo(image, previous)
            if not change.getbbox():
                times[-1] += delay
                continue
            sparse = image.copy()
            sparse.paste(_CLEAR, (0, 0, *SIZE), change.point([255] + [0] * 255, "L"))
            frames.append(sparse)
        previous = image
        times.append(delay)
    return frames, times


def encode(exposure: motion.Exposure, check: Callable[[], None] = vesper.no_deadline) -> bytes | None:
    """Quantize one sequence. Pillow retains a second bounded list during save."""
    check()
    frames, times = _changes(_indexed(exposure, check))
    if len(frames) < 12:
        return None
    # A native encoder call cannot be preempted safely. Check both edges.
    check()
    data = _write(frames, times)
    check()
    if len(data) > MAX_BYTES:
        return None
    with Image.open(io.BytesIO(data), formats=["GIF"]) as gif:
        assert isinstance(gif, GifImagePlugin.GifImageFile)
        if gif.size != SIZE or "loop" in gif.info or gif.n_frames != len(frames):
            return None
    return data


def animate(
    plant: Structure,
    moisture: float,
    voice: float,
    wind: bool,
    phase: int,
    kind: str,
    check: Callable[[], None] = vesper.no_deadline,
) -> bytes | None:
    """Prepare and encode one eligible portrait. No retries or alternate formats."""
    exposure = motion.prepare(plant, moisture, voice, wind, phase, kind, check)
    return encode(exposure, check) if exposure else None
