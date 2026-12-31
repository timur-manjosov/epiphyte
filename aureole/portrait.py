"""Assemble the current grown portrait. The caller supplies the complete reading."""

from __future__ import annotations

import io
import struct
import zlib

from PIL import Image, ImageChops, PngImagePlugin

import firstlight
from aureole import atmosphere, check_phase, halo, scene, water
from jadeweave.material import Colour
from structure import Genome, Structure


def background(frame: scene.Frame, seed: int, phase: int) -> Image.Image:
    """Paint the static room once, up to but excluding the reflection."""
    room = atmosphere.room(phase)
    atmosphere.particles(room, seed)
    halo.paint(room, frame, halo.signature(firstlight.identity(seed)), seed)
    water.ripples(room, frame, seed)
    return room


def paint(subject: scene.Subject, seed: int, phase: int) -> Image.Image:
    """Compose the room and its water behind the single illuminated exposure."""
    room = background(subject.frame, seed, phase)
    water.reflect(subject, seed).paint(room)
    return subject.over(room)


def encode(image: Image.Image) -> io.BytesIO:
    """Write an 8-bit RGB room using PNG's Up and Sub filters and zlib RLE."""
    if image.mode != "RGB":
        raise ValueError("Expected an RGB room")
    w, h = image.size
    # Predict from above in the slow gradient of the air and from the
    # left along the water. In both regions the missing neighbour is
    # black. The split affects compression only. Never change a sample.
    cut = 3 * h // 4
    previous = Image.new("RGB", image.size)
    previous.paste(image, (0, 1))
    previous.paste((0, 0, 0), (0, cut, 1, h))
    previous.paste(image.crop((0, cut, w, h)), (1, cut))
    delta = ImageChops.subtract_modulo(image, previous)
    # Reserve one byte per row in the raw packer. Shift by one byte so
    # that the padding between rows becomes the next filter selector.
    stride = 3 * w + 1
    rows = bytearray(stride * h)
    rows[1:] = memoryview(delta.tobytes("raw", "RGB", stride))[:-1]
    rows[::stride] = b"\x02" * cut + b"\x01" * (h - cut)
    codec = zlib.compressobj(1, memLevel=9, strategy=zlib.Z_RLE)
    result = io.BytesIO()
    result.write(b"\x89PNG\r\n\x1a\n")
    PngImagePlugin.putchunk(result, b"IHDR", struct.pack(">2I5B", w, h, 8, 2, 0, 0, 0))
    PngImagePlugin.putchunk(result, b"IDAT", codec.compress(rows), codec.flush())
    PngImagePlugin.putchunk(result, b"IEND")
    result.seek(0)
    return result


def portrait(
    plant: Structure, moisture: float, genome: Genome, voice: float, wind: bool, bloom: Colour, phase: int
) -> io.BytesIO:
    """Project a validated grown plant without reading a clock or changing the body."""
    check_phase(phase)
    subject = scene.capture(plant, moisture, genome, voice, wind, bloom)
    return encode(paint(subject, plant.seed, phase))
