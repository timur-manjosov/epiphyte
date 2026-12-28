"""Firstlight v2. A closed, suspended seed over a dark reflecting plane.

All coordinates are in final pixels unless scaled for a detail mask. The
compositor uses display-referred (sRGB byte) ramps, never a biological RNG.
"""

from __future__ import annotations

import io
import math
import random
from collections.abc import Callable
from dataclasses import dataclass
from itertools import pairwise
from math import cos, exp, pi, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from structure import genome_from_seed

SIZE = (480, 600)
CX, CY = 240, 252
WATER = 490
S = 3  # supersampling of the line work
Color = tuple[int, int, int]
Point = tuple[float, float]
Curve = Callable[[float], Point]


def _stream(seed: int, name: str) -> random.Random:
    return random.Random(f"firstlight:1:{seed}:{name}")


@dataclass(frozen=True)
class Identity:
    """The membrane and halo inherit their large-scale parameters independently."""

    seed: int
    height: float
    radius: float
    lean: float
    hook: float
    fullness: float
    spiral: float
    angle: float
    gap: float
    tint: float

    def section(self, t: float) -> tuple[float, float]:
        """Horizontal centre and half-width, tip (0) to hilum (1)."""
        wave = sin(pi * t) if 0 < t < 1 else 0.0
        centre = self.lean * (t - 0.53) + self.hook * (0.6 - t) * wave + 0.08 * self.lean * sin(tau * t)
        radius = self.radius * (wave ** (self.fullness + 0.32 - 0.48 * t)) * (0.39 + 0.97 * t + 0.13 * wave)
        return centre, radius

    def point(self, t: float, side: float) -> Point:
        """Map a section and signed fraction of its radius to canvas coordinates."""
        centre, radius = self.section(t)
        return CX + centre + radius * side, CY + (t - 0.5) * self.height


def identity(seed: int) -> Identity:
    """Project the existing nine genes into bounded portrait traits, in pixels and radians."""
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("Expected a 63-bit plant seed")
    g = genome_from_seed(seed)
    return Identity(
        seed,
        228 + 11 * (g.internode_length - 8),
        63 + 53 * (g.leaf_size - 0.8),
        (g.branch_angle - 38) * 7,
        (g.angle_jitter - 6.5) * 52,
        0.55 + 3.2 * (g.gravitropism - 0.04),
        (g.branch_probability - 0.26) * 7.3,
        (g.vigor - 0.8) * tau * 2,
        4 + 8 * (g.leaf_density - 0.7),
        g.bloom_hue,
    )


# Keep v1's evaluation order for every background, reflection and low-water seed.
def emission(moisture: float) -> float:
    """A normalized saturating response. No emission at zero, no thresholds."""
    if not math.isfinite(moisture):
        raise ValueError("Expected finite moisture")
    m = min(1.0, max(0.0, moisture))
    return 1.6 * m / (0.6 + m)


# The radial table reaches 255 only at its corners. Stop inside the
# inscribed circle (mid-edge value 181) to keep even wide fields seamless.
_SPOT = Image.radial_gradient("L").point([round(255 * max(0, 1 - (i / 178) ** 2) ** 3) for i in range(256)])


def _field(size: tuple[int, int], x: float, y: float, rx: float, ry: float) -> Image.Image:
    """Soft elliptical light field. Cubic falloff in squared radius to zero at the boundary."""
    field = Image.new("L", size)
    field.paste(
        _SPOT.resize((round(2 * rx), round(2 * ry)), Image.Resampling.BILINEAR),
        (round(x - rx), round(y - ry)),
    )
    return field


def _light(image: Image.Image, mask: Image.Image, color: Color, strength: float = 1.0) -> None:
    """Screen a coloured light into RGB, preserving highlight headroom."""
    if strength <= 0:
        return
    bounds = mask.getbbox()
    if not bounds:
        return
    ramp = [round(i * c * strength / 255) for c in color for i in range(256)]
    x, y, right, bottom = bounds
    # Screen is the identity wherever the source is black.
    if (right - x) * (bottom - y) * 2 < image.width * image.height:
        lamp = mask.crop(bounds).point(ramp, "RGB")
        image.paste(ImageChops.screen(image.crop(bounds), lamp), bounds)
    else:
        image.paste(ImageChops.screen(image, mask.point(ramp, "RGB")))


def _wash(image: Image.Image, mask: Image.Image, color: Color, alpha: float = 1.0) -> None:
    bounds = mask.getbbox()
    if bounds:
        image.paste(color, bounds, mask.crop(bounds).point([round(i * alpha) for i in range(256)]))


def _blur(mask: Image.Image, radius: float) -> Image.Image:
    # The halo and ripples are broad enough to diffuse at half resolution.
    scale = 2 if radius >= 2.5 else 1
    small = mask.reduce(scale) if scale > 1 else mask
    blurred = small.filter(ImageFilter.BoxBlur(radius / scale))
    if scale > 1:
        blurred = blurred.resize(mask.size, Image.Resampling.BILINEAR)
    return blurred


def _haze(image: Image.Image, mask: Image.Image, color: Color, radius: float, alpha: float) -> None:
    _light(image, _blur(mask, radius), color, alpha)


def _line(
    draw: ImageDraw.ImageDraw, curve: Curve, width: float, value: int, n: int = 72, taper: float = 0.0
) -> None:
    """Draw a tapered filament on a supersampled luminance mask."""
    prev = curve(0)
    for i in range(1, n + 1):
        p = curve(i / n)
        fade = 1.0 - taper + taper * sin(pi * (i - 0.5) / n)
        draw.line((prev, p), fill=round(value * fade**0.55), width=max(1, round(width * S * fade)))
        prev = p


def _atmosphere(shape: Identity, power: float) -> Image.Image:
    """A graded sky, illuminated mist at the waterline and a darker foreground."""
    w, h = sky_size = (SIZE[0] // 2, SIZE[1] // 2)
    sky = Image.new("RGB", sky_size)
    draw = ImageDraw.Draw(sky)
    for y in range(h):
        u = y / h
        fog = exp(-abs((2 * y - 408) / 62))
        draw.line(
            (0, y, w, y),
            fill=(round(6 + 10 * u + 13 * fog), round(16 + 26 * u + 28 * fog), round(31 + 29 * u + 25 * fog)),
        )
    _light(sky, _field(sky_size, CX / 2, CY / 2 + 5, 174, 180), (31, 77, 78))
    _light(sky, _field(sky_size, CX / 2, CY / 2 + 2, 122, 128), (54, 84, 64), 0.29 + 0.19 * power)
    _light(sky, _field(sky_size, CX / 2, 204, 210, 29), (53, 95, 92), 0.53)
    # Large soft strata of mist. Independent from the particles and shell.
    mist = _stream(shape.seed, "mist")
    for nx, ny in [(6, 8), (17, 18), (43, 62)]:
        marks = Image.frombytes("L", (nx, ny), mist.randbytes(nx * ny))
        _light(sky, marks.resize(sky_size, Image.Resampling.BICUBIC), (2, 4, 4))
    return sky.resize(SIZE, Image.Resampling.BILINEAR)


def _halo(image: Image.Image, shape: Identity) -> None:
    """Four closed gold orbits with slow eccentricities and grazing highlights."""
    w, h = SIZE
    outline = Image.new("L", (w * S, h * S))
    draw = ImageDraw.Draw(outline)
    phase = shape.angle
    signature = _stream(shape.seed, "orbit").uniform(0, tau)
    for ring, weight in enumerate((1.84, 0.72, 0.58, 0.39)):
        last = None
        for i in range(541):
            a = tau * i / 540
            offset = ring * shape.gap + ring * (1.3 * sin(3 * a + phase) + 0.8 * cos(5 * a - phase))
            r = 176 + offset + 2.8 * sin(2 * a + phase) + 1.4 * cos(4 * a + signature)
            point = (S * (CX + r * cos(a)), S * (CY + r * sin(a)))
            glint = (0.5 + 0.5 * cos(3 * a - 0.9 * ring - 0.45 * phase + 0.19 * sin(signature))) ** 2
            intensity = (0.52 + glint * 0.48) * (1.0 if ring == 0 else 0.75)
            if last:
                draw.line(
                    (last, point),
                    round(255 * intensity),
                    width=max(1, round(weight * S * (0.64 + 0.52 * glint))),
                )
            last = point
    mask = outline.resize(SIZE, Image.Resampling.BILINEAR)
    # Imperfect leaf gold. The orbit stays the same when moisture changes.
    grain = _stream(shape.seed, "gilt")
    foil = Image.frombytes("L", SIZE, grain.randbytes(w * h)).point(lambda i: 187 + i * 0.27)
    mask = ImageChops.multiply(mask, foil)
    _haze(image, mask, (255, 202, 110), 9, 1.7)
    _haze(image, mask, (255, 203, 108), 1.7, 0.76)
    _wash(image, mask, (255, 222, 157))


_Rect = tuple[int, int, int, int]


def _dust_region(regions: list[_Rect], x: float, y: float, radius: float, pad: int) -> None:
    """Merge overlapping filter footprints before applying any screen operation."""
    # Keep the original pixel pairs for the half-size haze, including near
    # a frame edge. The ellipses have strictly positive coordinates.
    left = max(0, 2 * (int(x - radius) // 2) - pad)
    top = max(0, 2 * (int(y - radius) // 2) - pad)
    right = min(SIZE[0], 2 * (int(x + radius) // 2 + 1) + pad)
    bottom = min(SIZE[1], 2 * (int(y + radius) // 2 + 1) + pad)
    i = 0
    while i < len(regions):
        a, b, c, d = regions[i]
        if right <= a or left >= c or bottom <= b or top >= d:
            i += 1
        else:
            regions.pop(i)
            left, top = min(left, a), min(top, b)
            right, bottom = max(right, c), max(bottom, d)
            i = 0  # An enlarged box can touch an earlier one.
    regions.append((left, top, right, bottom))


def _dust_palette(color: Color, strength: float) -> bytes:
    """The same 256 colours as _light in the interleaved order of a PIL palette."""
    return bytes(round(i * c * strength / 255) for i in range(256) for c in color)


_SPECKS = tuple(_dust_palette((255, 226, 159), gain) for gain in (0.20, 0.48, 0.77))
_SHEEN = _dust_palette((255, 205, 132), 0.50)


def _dust(image: Image.Image, shape: Identity) -> None:
    """Keep the original marks and blend only their disjoint neighbourhoods."""
    for layer, count in enumerate([24, 73, 32]):
        rng = _stream(shape.seed, f"dust:{layer}")
        mask = Image.new("L", SIZE)
        draw = ImageDraw.Draw(mask)
        regions: list[_Rect] = []
        # The three box passes for the two Gaussian radii reach at most
        # 9 and 3 pixels. The half-size haze adds at most 7 more with
        # reduction and bilinear enlargement. Round out to even margins.
        pad = (16, 10, 8)[layer]
        for _ in range(count):
            x = rng.uniform(5, 475)
            y = rng.uniform(28, 476)
            r = rng.uniform(0.2, 1.2) * (2 if not layer else 0.7)
            draw.ellipse((x - r, y - r, x + r, y + r), rng.randrange(52, 220))
            _dust_region(regions, x, y, r, pad)
        for box in regions:
            specks = mask.crop(box)
            if layer < 2:
                specks = specks.filter(ImageFilter.GaussianBlur(2.4 if not layer else 0.7))
            sheen = _blur(specks, 3)
            specks.putpalette(_SPECKS[layer])
            sheen.putpalette(_SHEEN)
            lit = ImageChops.screen(image.crop(box), specks.convert("RGB"))
            image.paste(ImageChops.screen(lit, sheen.convert("RGB")), box)


def _water(image: Image.Image, shape: Identity, power: float) -> None:
    """Concentric ripples and the reflection of the image already painted."""
    w = SIZE[0]
    _light(image, _field(SIZE, CX, WATER, 263, 79), (68, 107, 100), 0.75)
    # Perspective compresses height. Short unequal horizontal displacements
    # stand for the changing local normals of the surface.
    reflection = image.crop((0, 113, w, 436)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    reflection = reflection.resize((w, 144), Image.Resampling.BILINEAR)
    # No reflected row begins before 456. Retain 36 empty rows above
    # the water, beyond the support of all three blur passes combined.
    reflected = Image.new("RGB", (w, 180))
    for row in range(reflection.height):
        dx = round(3 * sin(row * 0.37) + 7 * cos(row * 0.63) + 2 * cos(row * 1.72))
        reflected.paste(reflection.crop((0, row, w, row + 1)), (dx, 36 + row))
    reflected = reflected.filter(ImageFilter.GaussianBlur(2.6))
    image.paste(reflected, (0, 420), _field(reflected.size, CX, 114, 174, 79).point(lambda i: i * 0.40))
    _light(image, _field(SIZE, CX, WATER, 135, 32), (148, 143, 88), 0.14 + 0.6 * power)
    mask = Image.new("L", (w * S, 180 * S))
    draw = ImageDraw.Draw(mask)
    for i, radius in enumerate((29, 48, 79, 87, 124, 170, 179, 232, 315, 393)):
        ry = radius * (0.125 + 0.006 * i)
        x, y = CX * S, (WATER - 420 + 0.008 * radius) * S
        last = None
        for k in range(241):
            a = k * tau / 240
            v = (0.5 + 0.5 * sin(5 * a + 2 * i + shape.angle)) ** 2
            p = (x + radius * S * cos(a), y + ry * S * sin(a))
            if last:
                draw.line((last, p), fill=round((52 + 114 * v) * (1 - 0.073 * i)), width=2 if i % 3 else 3)
            last = p
    rings = Image.new("L", SIZE)
    rings.paste(mask.resize((w, 180), Image.Resampling.BOX), (0, 420))
    _haze(image, rings, (92, 176, 175), 3.2, 1.4)
    _wash(image, rings, (244, 216, 159), 0.79)


# Keep the expensive material passes inside a bounded detail tile.
TILE = (300, 306)
X0, Y0 = CX - TILE[0] // 2, CY - TILE[1] // 2


def _detail(mask: Image.Image) -> Image.Image:
    """Skip empty margins of the supersampled line work.

    BOX uses independent S by S areas here. Align both edges so the two
    resampling passes and their intermediate rounding stay unchanged.
    """
    out = Image.new("L", TILE)
    bounds = mask.getbbox()
    if bounds:
        x0, y0, x1, y1 = bounds
        x, y = x0 // S, y0 // S
        right, bottom = (x1 + S - 1) // S, (y1 + S - 1) // S
        box = (x * S, y * S, right * S, bottom * S)
        out.paste(mask.resize((right - x, bottom - y), Image.Resampling.BOX, box), (x, y))
    return out


def _gradient(stops: list[tuple[float, Color]]) -> Image.Image:
    """Lateral reflectance ramp sampled across a curved membrane."""
    strip = Image.new("RGB", (256, 2))
    draw = ImageDraw.Draw(strip)
    for (a, c), (b, d) in pairwise(stops):
        for i in range(round(255 * a), round(255 * b) + 1):
            t = (i - 255 * a) / (255 * (b - a))
            color = tuple(round(u * (1 - t) + v * t) for u, v in zip(c, d, strict=True))
            draw.line((i, 0, i, 1), color)
    pad = Image.new("RGB", (384, 2))
    pad.paste(strip, (64, 0))
    pad.paste(stops[0][1], (0, 0, 64, 2))
    pad.paste(stops[-1][1], (320, 0, 384, 2))
    return pad


@dataclass(frozen=True)
class Fold:
    """A membrane described by two boundaries on the outer seed envelope."""

    shape: Identity
    start: float
    end: float
    left: Callable[[float], float]
    right: Callable[[float], float]

    def at(self, v: float, u: float) -> Point:
        """Map local surface coordinates to the portrait."""
        t = self.start + (self.end - self.start) * v
        x, y = self.shape.point(t, (1 - u) * self.left(v) + u * self.right(v))
        return x - X0, y - Y0

    def paint(self, image: Image.Image, strip: Image.Image, alpha: float) -> Image.Image:
        """Inverse-map the lateral pigment ramp in thin horizontal strips."""
        mesh = []
        w, h = TILE
        top = self.at(0, 0)[1]
        height = self.at(1, 0)[1] - top
        mask = Image.new("L", (w * S, h * S))
        outline = [
            self.at(i / 160, u) for u in (0, 1) for i in (range(161) if u == 0 else range(160, -1, -1))
        ]
        ImageDraw.Draw(mask).polygon([(x * S, y * S) for x, y in outline], round(alpha * 255))
        for y in range(int(top), int(top + height) + 1):
            v = max(0.0001, min(0.9999, (y + 0.5 - top) / height))
            x1, x2 = self.at(v, 0)[0], self.at(v, 1)[0]
            slope = 255 / max(x2 - x1, 1)
            lo, hi = 64 - x1 * slope, 64 + (w - x1) * slope
            mesh.append(((0, y, w, y + 1), (lo, 0, lo, 2, hi, 2, hi, 0)))
        material = strip.transform(TILE, Image.Transform.MESH, mesh, Image.Resampling.BILINEAR)
        opacity = _detail(mask)
        image.paste(material, (0, 0), opacity)
        return opacity


def _threads(image: Image.Image, fold: Fold, side: int, index: int, glow: float) -> None:
    rng = _stream(fold.shape.seed, f"veins:{index}")
    mask = Image.new("L", (TILE[0] * S, TILE[1] * S))
    draw = ImageDraw.Draw(mask)

    def vein(v: float, u: float) -> Point:
        x, y = fold.at(v, u if side > 0 else 1 - u)
        return S * x, S * y

    def midrib(t: float) -> float:
        return 0.21 + 0.48 * t + 0.09 * sin(tau * t)

    _line(draw, lambda t: vein(t, midrib(t)), 1.88, 241, taper=0.85)
    for j in range(13):
        v0 = 0.19 + j * 0.06 + rng.uniform(-0.02, 0.02)
        length = min(v0 - 0.02, rng.uniform(0.10, 0.27))
        tip = rng.uniform(0.78, 0.99) if j % 2 else rng.uniform(0.02, 0.18)

        def branch(t: float, a: float = v0, b: float = length, dest: float = tip) -> Point:
            v = a - t * b
            return vein(v, midrib(v) + (dest - midrib(v)) * t * t * (3 - 2 * t))

        _line(draw, branch, rng.uniform(0.8, 1.5), rng.randint(125, 232), n=28, taper=0.85)
    for _ in range(5):
        edge = rng.uniform(0.06, 0.94)

        def fibre(t: float, u: float = edge) -> Point:
            return vein(t, u + 0.04 * sin(5 * t))

        _line(draw, fibre, 0.5, 80, taper=1.0)
    detail = _detail(mask)
    _haze(image, detail, (135, 254, 214), 2, 0.54)
    _light(image, detail, (187, 253, 215), 0.84 + glow * 0.3)


def _rim(image: Image.Image, fold: Fold, side: int, color: Color, strength: float) -> None:
    mask = Image.new("L", (TILE[0] * S, TILE[1] * S))
    draw = ImageDraw.Draw(mask)

    def trace(v: float) -> Point:
        x, y = fold.at(v, side)
        return x * S, y * S

    _line(draw, trace, 2.1, 255, 140, 0.59)
    edge = _detail(mask)
    _haze(image, edge, color, 3.8, 0.74 * strength)
    _wash(image, edge, color, strength)


def _heart(image: Image.Image, core: Fold, power: float) -> Image.Image:
    """A winding, nested kernel. Light travels along its curled internal fibres."""
    mask = Image.new("L", (TILE[0] * S, TILE[1] * S))
    draw = ImageDraw.Draw(mask)
    for j in range(7):

        def coil(t: float, phase: float = j / 6) -> Point:
            u = 0.5 + (phase - 0.5) * sin(pi * t) ** 0.78 + 0.105 * sin(2 * tau * t)
            x, y = core.at(t, u)
            return x * S, y * S

        _line(draw, coil, 0.9 if j % 2 else 1.5, 220, n=60, taper=0.8)
    gold = _detail(mask)
    _wash(image, gold, (248, 193, 101), 0.54)
    _haze(image, gold, (255, 208, 121), 2.2, power)
    _light(image, gold, (255, 249, 199), power)
    return gold


def _exposure(power: float) -> float:
    """Local optical response to normalized emission. Identity through m = 0.60."""
    if power <= 0.8:
        return power
    excess = power - 0.8
    return 0.8 + excess / (1 + 24 * excess)


def _transmission(power: float, peak: Image.Image, gold: Image.Image) -> Image.Image | None:
    """Compress the narrow lamp between the existing fibres, preserving their glints."""
    optical = _exposure(power)
    if optical == power:
        return None
    gaps = gold.point([max(0, 255 - round(i * 1.7)) for i in range(256)])
    veil = ImageChops.multiply(peak, gaps)
    # A mix of the original and compressed exposure. Keep more of the
    # red and green than the blue so the highlights return to warm ivory.
    loss = 1 - optical / power
    return veil.point(
        [255 - round(i * loss * weight) for weight in (0.11, 0.45, 1.0) for i in range(256)], "RGB"
    )


def _flecks(image: Image.Image, hull: Fold, power: float) -> None:
    """Specular dabs along the upper shell and minerals caught between membranes."""
    rng = _stream(hull.shape.seed, "inclusions")
    mask = Image.new("L", (TILE[0] * S, TILE[1] * S))
    draw = ImageDraw.Draw(mask)
    for _ in range(190):
        v = rng.uniform(0.14, 0.93)
        u = rng.uniform(0.08, 0.91)
        x, y = hull.at(v, u)
        r = 0.18 + 1.12 * rng.random() ** 5
        draw.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), rng.randint(42, 223))
    for u, v, span in ((0.11, 0.24, 0.10), (0.14, 0.23, 0.053), (0.91, 0.42, 0.13), (0.87, 0.49, 0.043)):

        def shine(t: float, a: float = u, b: float = v, d: float = span) -> Point:
            x, y = hull.at(b + t * d, a + 0.012 * sin(pi * t))
            return x * S, y * S

        _line(draw, shine, 4.2, 170, n=22, taper=0.95)
    mask = mask.resize(TILE, Image.Resampling.BILINEAR)
    _haze(image, mask, (193, 255, 197), 2.5, 0.8)
    _light(image, mask, (222, 255, 216), 0.81 + 0.18 * power)


def _settling_dust(image: Image.Image, shape: Identity) -> None:
    """A sparse trail of reflected points between the seal and the water."""
    rng = _stream(shape.seed, "silt")
    x, y = shape.point(1, 0)
    mask = Image.new("L", SIZE)
    draw = ImageDraw.Draw(mask)
    for _ in range(53):
        t = rng.random()
        a = x * (1 - t) + CX * t + rng.gauss(0, 11 + 14 * t)
        b = y + 3 + (WATER - y - 5) * t
        r = 0.1 + 0.92 * rng.random() ** 4
        draw.ellipse((a - r, b - r, a + r, b + r), fill=round(rng.uniform(45, 235) * (1 - 0.52 * t)))
    _haze(image, mask, (255, 216, 151), 3, 0.9)
    _light(image, mask, (251, 231, 173), 0.85)


def membrane(shape: Identity, side: int) -> Fold:
    """Two overlapping folds, sealed to the same hull at both ends."""

    def edge(t: float) -> float:
        return (
            side * (0.75 - 1.17 * t + 0.21 * sin(tau * t - 0.69))
            + 0.12 * sin(tau * t)
            + shape.spiral * sin(pi * t) * 0.46
        )

    return Fold(shape, 0, 1, edge, lambda t: 0.98) if side > 0 else Fold(shape, 0, 1, lambda t: -0.98, edge)


def _seed(canvas: Image.Image, shape: Identity, power: float) -> Image.Image | None:
    image = canvas.crop((X0, Y0, X0 + TILE[0], Y0 + TILE[1]))
    # Shadows in the jade shell are cool. The thinner edges catch skylight.
    base = _gradient(
        [
            (0, (152, 221, 202)),
            (0.025, (64, 148, 150)),
            (0.12, (79, 173, 165)),
            (0.26, (140, 206, 173)),
            (0.58, (46, 125, 118)),
            (0.86, (15, 69, 83)),
            (0.96, (22, 107, 117)),
            (1, (144, 221, 205)),
        ]
    )
    hull = Fold(shape, 0, 1, lambda t: -1, lambda t: 1)
    shell = hull.paint(image, base, 0.94)
    _threads(image, hull, 1, 0, power)
    pearl = _gradient(
        [
            (0, (50, 132, 128)),
            (0.12, (117, 193, 154)),
            (0.4, (217, 212, 159)),
            (0.59, (238, 214, 158)),
            (0.81, (164, 174, 121)),
            (1, (43, 116, 112)),
        ]
    )

    def spine(t: float) -> float:
        return 0.22 * sin(tau * t + 0.3)

    core = Fold(
        shape,
        0.16,
        0.88,
        lambda t: spine(t) - 0.47 * sin(pi * t) ** 0.86,
        lambda t: spine(t) + 0.47 * sin(pi * t) ** 0.86,
    )
    core.paint(image, pearl, 0.43 + 0.4 * power)
    x, y = core.at(0.47, 0.5)
    _light(image, _field(TILE, x, y, 66, 100), (255, 220, 117), power * 1.16)
    peak = _field(TILE, x, y, 32, 55)
    _light(image, peak, (255, 241, 188), power * 1.44)
    gold = _heart(image, core, power)
    _rim(image, core, 0, (255, 239, 177), 0.38 + 0.57 * power)
    _rim(image, core, 1, (255, 237, 182), 0.52 + 0.43 * power)
    pigment = _gradient(
        [
            (0, (178, 232, 174)),
            (0.035, (25, 81, 91)),
            (0.085, (42, 144, 148)),
            (0.128, (74, 192, 168)),
            (0.175, (45, 153, 154)),
            (0.36, (63 + round(54 * shape.tint), 167, 148)),
            (0.53, (50 + round(61 * shape.tint), 154, 109)),
            (0.79, (9, 76, 80)),
            (0.84, (26, 95, 84)),
            (0.91, (67, 137, 100)),
            (0.978, (169, 195, 122)),
            (1, (235, 224, 153)),
        ]
    )
    for i, side in enumerate((1, -1)):
        strip = pigment.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if side > 0 else pigment
        fold = membrane(shape, side)
        cover = fold.paint(image, strip, 0.81)
        peak = ImageChops.multiply(peak, ImageChops.invert(cover))
        _threads(image, fold, side, i + 1, power)
        _rim(image, fold, 0 if side > 0 else 1, (245, 235, 180), 0.87)
    for side in [0, 1]:
        _rim(image, hull, side, (169, 234, 217), 0.80)
    # Elliptical inset highlights and a shaded base where the folds converge.
    for a, b, rx, ry, col, opacity in [
        (0.78, 0.18, 88, 103, (1, 32, 55), 0.56),
        (0.32, 0.25, 41, 98, (150, 252, 238), 0.36),
        (0.46, 0.72, 31, 76, (171, 235, 204), 0.38),
        (0.58, 0.10, 23, 61, (103, 215, 210), 0.27),
    ]:
        px, py = hull.at(a, b)
        _wash(image, ImageChops.multiply(shell, _field(TILE, px, py, rx, ry)), col, opacity)
    _flecks(image, hull, power)
    canvas.paste(image, (X0, Y0))
    _light(canvas, _field(SIZE, x + X0, y + Y0, 112, 151), (255, 213, 123), power * 0.39)
    _light(canvas, _field(SIZE, x + X0, y + Y0, 220, 227), (137, 191, 133), power * 0.14)
    return _transmission(power, peak, gold)


def portrait(seed: int, moisture: float) -> io.BytesIO:
    """Return a rewound 480 by 600 RGB PNG without reading a clock or changing the organism."""
    shape = identity(seed)
    power = emission(moisture)
    image = _atmosphere(shape, power)
    _halo(image, shape)
    _dust(image, shape)
    transmission = _seed(image, shape, power)
    # Water samples v1's original radiance. Only the direct view through
    # the shell has a modified exposure. No second seed or reflection.
    _water(image, shape, power)
    if transmission is not None:
        tile = image.crop((X0, Y0, X0 + TILE[0], Y0 + TILE[1]))
        image.paste(ImageChops.multiply(tile, transmission), (X0, Y0))
    _settling_dust(image, shape)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", compress_level=2)
    buffer.seek(0)
    return buffer
