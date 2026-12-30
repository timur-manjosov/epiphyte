"""Fit one Lumenflow exposure into a stable, suspended composition."""

from __future__ import annotations

import threading
from dataclasses import dataclass

from PIL import Image, ImageChops

from jadeweave import SIZE, anatomy, composition, lamina, material, portrait, wood
from jadeweave.anatomy import Envelope, Point
from jadeweave.composition import Box, Plate, Transfer
from jadeweave.material import Colour
from structure import Genome, Structure

# Work in cells of twenty Jadeweave pixels. Each maps to an integral number
# of scene pixels. A changing damage rectangle never shifts the sample grid.
_CELL = 20
_COLS, _ROWS = SIZE[0] // _CELL, SIZE[1] // _CELL
WATER_Y = 518

# On the large concurrent portrait the first two Python traversals
# compete with arriving slash commands. Above sixteen 1,024-node blocks
# this phase alone can take tens of milliseconds. Keep this lock inside
# the two admitted painters and release it before projection.
_LARGE_READ = threading.Lock()
_READ_LIMIT = 16 * anatomy.CHUNK


@dataclass(frozen=True, slots=True)
class Frame:
    """One origin and scale for the carrier, the orbits and the water."""

    cell: int
    top: int
    centre: Point
    radius: float
    water_x: float
    water_y: int

    @property
    def box(self) -> Box:
        """Destination of the entire Jadeweave exposure."""
        x = (SIZE[0] - self.cell * _COLS) // 2
        return x, self.top, SIZE[0] - x, self.top + self.cell * _ROWS

    def point(self, xy: Point) -> Point:
        """Map Jadeweave coordinates into this room, in final pixels."""
        return self.box[0] + xy[0] * self.cell / _CELL, self.top + xy[1] * self.cell / _CELL

    @property
    def root_limit(self) -> float:
        """One output pixel of clearance, transformed back to Jadeweave units."""
        return (self.water_y - 1 - self.top) * _CELL / self.cell

    def crop(self, bounds: Box) -> tuple[Box, Box]:
        """Match a padded working rectangle to its exact destination."""
        # Two black samples on the 2 x 10 reflection grid. With only one,
        # the first bilinear tap can see tissue and a clipped kernel at once.
        # This also covers radius-one Hamming in the direct view.
        px, py = 4, 20
        a, b, c, d = bounds
        # The offline native-resolution study also changes the material grid.
        tile = _CELL * material.SAMPLE
        x = max(0, (a - px) // tile)
        y = max(0, (b - py) // tile)
        u = min(_COLS, (c + px + tile - 1) // tile)
        v = min(_ROWS, (d + py + tile - 1) // tile)
        left = self.box[0]
        return (x * tile, y * tile, u * tile, v * tile), (
            left + x * self.cell,
            self.top + y * self.cell,
            left + u * self.cell,
            self.top + v * self.cell,
        )


def frame(envelope: Envelope) -> Frame:
    """Use the wet crown reserve even for dormancy, drought and bare wood."""
    dx, dy = envelope.base[0] - anatomy.CENTRE[0], envelope.base[1] - anatomy.CENTRE[1]
    # The halo follows the full crown. The reflecting pool follows the foot
    # more closely. Neither tracks the current extent of the aerial fibres.
    centre = (240 + 0.045 * dx, 251 + 0.014 * dy)
    radius = 151 + 0.061 * (envelope.width + envelope.height) / 2
    return Frame(19, 0, centre, radius, 240 + 0.76 * dx, WATER_Y)


@dataclass(frozen=True, slots=True)
class Subject:
    """Only optical rasters survive projection. The graph is no longer needed."""

    frame: Frame
    box: Box
    source: Transfer
    diffuse: Image.Image

    def place(self, room: Image.Image) -> None:
        """Transmit the room through the lit material before adding scatter."""
        room.paste(self.source.over(room.crop(self.box)), self.box)

    def over(self, room: Image.Image) -> Image.Image:
        """Consume this rendering's private room, then add the scattered light."""
        self.place(room)
        return ImageChops.screen(room, self.diffuse)


def focus(plate: Plate, placement: Frame) -> Subject:
    """Keep the original source resolution and scatter once, after occlusion."""
    bounds = plate.coverage.getbbox()
    if not bounds:
        raise ValueError("Empty grown exposure")
    work, box = placement.crop(bounds)
    diffuse = Image.new("RGB", SIZE)
    x, y, u, v = placement.box
    diffuse.paste(composition.scatter(plate.visible, (u - x, v - y)), (x, y))
    return Subject(placement, box, plate.transfer(work), diffuse)


def _bodies(plant: Structure, genome: Genome, pause: anatomy.Checkpoint) -> list[anatomy.Body]:
    guest = plant.epiphyte
    size = len(plant.nodes) + (len(guest.structure.nodes) if guest else 0)
    if size <= _READ_LIMIT:
        return anatomy.analyse(plant, genome, pause)
    # No transport, SQLite, other worker or event-loop operation is
    # required to complete the read. Even an exception returns the turn.
    with _LARGE_READ:
        return anatomy.analyse(plant, genome, pause)


def expose(
    plate: composition.Canvas,
    plant: Structure,
    moisture: float,
    genome: Genome,
    voice: float,
    wind: bool,
    bloom: Colour,
) -> Frame:
    """Resolve the actual host, passenger and roots onto one working plate."""
    water, spread = portrait.readings(moisture, voice)
    water = max(0.0, min(1.0, water))
    pause = portrait.share_worker
    layers = anatomy.project(_bodies(plant, genome, pause), water, wind, pause)
    marks = portrait.arrange(layers, water, pause)
    placement = frame(layers[0].envelope)
    portrait.expose(
        plate, layers, marks, water, spread, bloom, lamina.paint_leaf, wood.BOUGH, placement.root_limit
    )
    return placement


def capture(
    plant: Structure, moisture: float, genome: Genome, voice: float, wind: bool, bloom: Colour
) -> Subject:
    """Prepare a single focused body for the ordinary portrait."""
    plate = Plate((SIZE[0] * material.SAMPLE, SIZE[1] * material.SAMPLE))
    placement = expose(plate, plant, moisture, genome, voice, wind, bloom)
    return focus(plate, placement)
