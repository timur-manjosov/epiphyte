"""Assemble the current grown portrait. The caller supplies the complete reading."""

from __future__ import annotations

import io
import zlib

from PIL import Image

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
    """Use Lumenflow's lossless run-length strategy and rewind for attachment."""
    result = io.BytesIO()
    image.save(result, format="PNG", compress_level=1, compress_type=zlib.Z_RLE)
    result.seek(0)
    return result


def portrait(
    plant: Structure, moisture: float, genome: Genome, voice: float, wind: bool, bloom: Colour, phase: int
) -> io.BytesIO:
    """Project a validated grown plant without reading a clock or changing the body."""
    check_phase(phase)
    subject = scene.capture(plant, moisture, genome, voice, wind, bloom)
    return encode(paint(subject, plant.seed, phase))
