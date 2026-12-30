"""Material and visible biological light in the same back-to-front order.

Each draw deposits an RGBA surface and a separate, unassociated source.
An opaque surface without a source erases all direct light behind it.
Only visible sources enter the two bounded diffusion passes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from jadeweave import SIZE, light
from jadeweave.leaves import Blade
from jadeweave.material import SAMPLE, Colour, mix, ramp

Origin = tuple[int, int]
Box = tuple[int, int, int, int]
Organ = Blade | Literal["wood", "flower"]


def _lamp(colour: Colour) -> bytes:
    """A turquoise penumbra, with more ivory as vessels fill with light."""
    lower = (round(0.34 * colour[0]), round(0.62 * colour[1]), round(0.66 * colour[2]))
    return bytes(c for rgb in ramp((0, (0, 0, 0)), (132, lower), (255, colour)) for c in rgb)


@dataclass(frozen=True, slots=True)
class Ink:
    """The host and guest have independent potentials and optical pigments."""

    field: light.Field
    wood: bytes
    leaf: bytes


def pigments(field: light.Field) -> Ink:
    """Keep the passenger cool even when it shares its host's water."""
    wood = (109, 211, 243) if field.passenger else mix((170, 255, 215), (255, 248, 154), field.warmth)
    leaf = (115, 228, 253) if field.passenger else mix((211, 255, 202), (255, 255, 138), field.warmth)
    return Ink(field, _lamp(wood), _lamp(leaf))


def radiance(mask: Image.Image, table: bytes) -> Image.Image:
    """Consume only an explicit source mask. Reflectance never enters the table."""
    mask.putpalette(table)
    return mask.convert("RGB")


def _shoulder(gain: float, limit: float) -> list[int]:
    """x → gain x / (1 + gain x / limit), in byte units."""
    return [round(gain * v / (1 + gain * v / limit)) for v in range(256)] * 3


_NEAR = _shoulder(2.7, 108)
_FAR = _shoulder(4.25, 68)


def _falloff() -> Image.Image:
    # The existing camera reserves a quiet border. Only scattered light
    # approaches it on extreme folds. Ease that light away over 16 pixels.
    w, h = SIZE[0] // 2, SIZE[1] // 2
    mask = Image.new("L", (w, h))
    brush = ImageDraw.Draw(mask)
    for i in range(1, 9):
        t = i / 8
        edge = 2 + i
        brush.rectangle((edge, edge, w - 1 - edge, h - 1 - edge), round(255 * t * t * (3 - 2 * t)))
    return ImageChops.invert(mask)


_WINDOW = _falloff()


def scatter(visible: Image.Image, size: tuple[int, int] = SIZE) -> Image.Image:
    """A narrow penumbra and a slower falloff, both at bounded raster cost."""
    small = visible.reduce(SAMPLE * 2)
    bounds = small.getbbox()
    if not bounds:
        return Image.new("RGB", size)
    # Pillow's three extended box passes for sigma 6.25 each reach at
    # most seven samples. Clip only at the original boundary, where
    # extending the edge pixel is exactly the uncropped operation.
    x, y, u, v = bounds
    pad = 3 * 7
    box = max(0, x - pad), max(0, y - pad), min(small.width, u + pad), min(small.height, v + pad)
    sources = small.crop(box)
    near = sources.filter(ImageFilter.GaussianBlur(1.16)).point(_NEAR)
    far = sources.filter(ImageFilter.GaussianBlur(6.25)).point(_FAR)
    diffuse = Image.new("RGB", small.size)
    diffuse.paste(ImageChops.screen(near, far), box)
    diffuse.paste(Image.new("RGB", small.size), (0, 0), _WINDOW)
    return diffuse.resize(size, Image.Resampling.BILINEAR)


class Canvas:
    """A disposable ambient surface and its visible light, in working pixels."""

    def __init__(self, surface: Image.Image) -> None:
        self.surface = surface
        self.visible = Image.new("RGB", surface.size)

    def organ(self, role: Organ, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        """Let an observing plate distinguish the organ at the moment of deposition."""
        self.deposit(patch, at, source)

    def deposit(self, patch: Image.Image, at: Origin, source: Image.Image | None = None) -> None:
        """Use exactly the same material alpha for both visibility decisions."""
        self._blend(patch, at, source)

    def _blend(self, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        self.surface.paste(patch, at, patch)
        if source is None:
            x, y = at
            self.visible.paste((0, 0, 0), (x, y, x + patch.width, y + patch.height), patch)
        else:
            self.visible.paste(source, at, patch)

    def finish(self) -> Image.Image:
        """Screen remaining headroom once for direct and once for diffuse light."""
        if self.visible.getbbox() is None:
            return self.surface.resize(SIZE, Image.Resampling.LANCZOS)
        lit = ImageChops.screen(self.surface, self.visible)
        direct = lit.resize(SIZE, Image.Resampling.LANCZOS)
        return ImageChops.screen(direct, scatter(self.visible))


@dataclass(frozen=True, slots=True)
class Transfer:
    """The lit body on black and its per-channel extinction of the room."""

    material: Image.Image
    lit: Image.Image
    extinction: Image.Image

    def over(self, room: Image.Image) -> Image.Image:
        """Add the transmitted background. The foreground already carries alpha."""
        lit, extinction = self.lit, self.extinction
        if room.size != lit.size:
            # Use the same non-negative kernel on both premultiplied terms.
            # A negative lobe can brighten an opaque silver edge on black.
            lit = lit.resize(room.size, Image.Resampling.HAMMING)
            extinction = extinction.resize(room.size, Image.Resampling.HAMMING)
        return ImageChops.add(lit, ImageChops.multiply(room, ImageChops.invert(extinction)))


# Splitting a small patch costs more than three uninterrupted blends.
# Above this area use disjoint horizontal strips, especially for the
# long diagonals of wood. All distances are in working pixels.
_SPLIT_AREA = 18_000
_BAND = 52


class Plate(Canvas):
    """Isolate a single exposure into premultiplied material, light and coverage."""

    def __init__(self, size: tuple[int, int]) -> None:
        super().__init__(Image.new("RGB", size))
        self.coverage = Image.new("L", size)

    def _blend(self, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        # Observers still see one whole organ and its unassociated light.
        # Only the pointwise operations below can skip transparent samples.
        w, h = patch.size
        if w * h < _SPLIT_AREA or min(w, h) <= 66:
            self._planes(patch, at, source)
            return
        alpha = patch.getchannel("A")
        for row in range(0, h, _BAND):
            box = alpha.crop((0, row, w, min(h, row + _BAND))).getbbox()
            if box:
                x, y, u, v = box
                strip = x, y + row, u, v + row
                at_strip = at[0] + x, at[1] + y + row
                light = source.crop(strip) if source is not None else None
                self._planes(patch.crop(strip), at_strip, light)

    def _planes(self, patch: Image.Image, at: Origin, source: Image.Image | None) -> None:
        super()._blend(patch, at, source)
        x, y = at
        self.coverage.paste(255, (x, y, x + patch.width, y + patch.height), patch)

    def transfer(self, box: Box | None = None) -> Transfer:
        """Factor Lumenflow's direct light before resampling or adding the room.

        For material M, coverage A, visible emission V and background B,
        screen(M + (1-A)B, V) = screen(M,V) + (1-A)(1-V)B, per channel.
        The visible source has already been attenuated by all nearer surfaces.
        """
        material = self.surface.crop(box)
        extinction = self.visible.crop(box)
        lit = ImageChops.screen(material, extinction)
        # A cropped constant image uses Pillow's image-to-image blending
        # path, with the same byte rounding as a masked solid fill.
        extinction.paste(Image.new("RGB", lit.size, "white"), (0, 0), self.coverage.crop(box))
        return Transfer(material, lit, extinction)
