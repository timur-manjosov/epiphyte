"""Material and visible biological light in the same back-to-front order.

Each draw deposits an RGBA surface and a separate, unassociated source.
An opaque surface without a source erases all direct light behind it.
Only visible sources enter the two bounded, frame-wide diffusion passes.
"""

from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from jadeweave import SIZE, light
from jadeweave.material import SAMPLE, Colour, mix, ramp

Origin = tuple[int, int]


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


def scatter(visible: Image.Image) -> Image.Image:
    """A narrow penumbra and a slower falloff, both at bounded raster cost."""
    small = visible.reduce(SAMPLE * 2)
    near = small.filter(ImageFilter.GaussianBlur(1.16)).point(_NEAR)
    far = small.filter(ImageFilter.GaussianBlur(6.25)).point(_FAR)
    diffuse = ImageChops.screen(near, far)
    diffuse.paste((0, 0, 0), (0, 0, *diffuse.size), _WINDOW)
    return diffuse.resize(SIZE, Image.Resampling.BILINEAR)


class Canvas:
    """A disposable ambient surface and its visible light, in working pixels."""

    def __init__(self, surface: Image.Image) -> None:
        self.surface = surface
        self.visible = Image.new("RGB", surface.size)

    def deposit(self, patch: Image.Image, at: Origin, source: Image.Image | None = None) -> None:
        """Use exactly the same material alpha for both visibility decisions."""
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
