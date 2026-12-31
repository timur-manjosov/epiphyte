"""Observe a single synthetic exposure without adding a mode to the painter."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from unittest.mock import patch

from aureole_witness import deposits
from PIL import Image, ImageChops, ImageFilter, ImageStat

import firstlight
import flow
import render
from aureole import atmosphere, halo, scene, water
from jadeweave import SIZE, composition, material
from structure import Structure, genome_from_seed


def unseparated(plant: Structure, m: float, voice: float, wind: bool) -> Image.Image:
    """Paint the current material directly on the neutral 1.4 background."""
    genome = genome_from_seed(plant.seed)
    canvas = composition.Canvas(material.backdrop())
    scene.expose(canvas, plant, m, genome, voice, wind, render.bloom_dye(genome, m))
    return canvas.finish()


def peak(plane: Image.Image) -> int:
    """Maximum source byte, independent of the apparent brightness of the room."""
    return max(pair[1] for pair in plane.getextrema() if isinstance(pair, tuple))


def digest(plane: Image.Image) -> str:
    """Hash pixel samples, independently of any review encoding."""
    return hashlib.sha256(plane.tobytes()).hexdigest()


@dataclass(frozen=True)
class Exposure:
    """True work surfaces and the two inputs and outputs of the water filter."""

    png: bytes
    plate: composition.Plate
    subject: scene.Subject
    material: Image.Image
    light: Image.Image
    drift: list[int]
    gains: Image.Image
    mirror: water.Reflection
    witness: dict[str, object]

    def neutral(self, previous: Image.Image) -> tuple[Image.Image, dict[str, object]]:
        """Put the separated exposure back into 1.4's room and original camera."""
        lit = self.plate.transfer().over(material.backdrop())
        direct = lit.resize(SIZE, Image.Resampling.LANCZOS)
        replay = ImageChops.screen(direct, composition.scatter(self.plate.visible))
        delta = ImageChops.difference(previous, replay)
        r, g, b = delta.split()
        same = ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
        mean = sum(ImageStat.Stat(delta).mean) / 3
        worst = peak(delta)
        if worst > 8 or mean > 0.25:
            raise ValueError("Unexpected change on the neutral 1.4 background")
        return replay, dict(
            neutral_sha256=digest(replay),
            peak_error=worst,
            mean_error=mean,
            changed_pixels=delta.width * delta.height - same,
        )

    @property
    def compressed(self) -> Image.Image:
        """Direct source plus scatter at the entry to the row displacement."""
        return ImageChops.add(self.material, self.light)

    def shifted(self, source: Image.Image | None = None) -> Image.Image:
        """Reconstruct the geometric step independently from the observed offsets."""
        tile = self.compressed if source is None else source
        displaced = Image.new("RGB", tile.size)
        for i, dx in enumerate(self.drift):
            displaced.paste(tile.crop((0, i, tile.width, i + 1)), (dx, i))
        return displaced

    def plane(self, raster: Image.Image) -> Image.Image:
        """Apply the direct view's camera to a complete twofold plate on black."""
        box = self.subject.frame.box
        size = box[2] - box[0], box[3] - box[1]
        plane = Image.new("RGB", SIZE)
        plane.paste(raster.convert("RGB").resize(size, Image.Resampling.HAMMING), box)
        return plane

    def pool(self, seed: int, phase: int) -> Image.Image:
        """The water below the reference line, including the actual reflection."""
        background = atmosphere.room(phase)
        water.ripples(background, self.subject.frame, seed)
        self.mirror.paint(background)
        return background.crop((0, self.mirror.top, *SIZE))

    def verify(self, expected: Image.Image, seed: int, phase: int) -> None:
        """Reject a wrong transform, additional source, altered room or wrong portrait."""
        body = self.subject
        f = body.frame
        whole = self.plate.transfer()
        material = water._project(whole.material, f.box, f)
        direct = water._project(whole.lit, f.box, f)
        # The waterline sets the sampling interval, not a hard edge of the
        # light field. A physical crop would renormalise the last bilinear
        # kernel where the glow of a long root can cross the surface.
        scatter = body.diffuse.resize(
            (SIZE[0], round(f.water_y * 3 / f.cell)),
            Image.Resampling.BILINEAR,
            box=(0, 0, SIZE[0], f.water_y),
        )
        spill = Image.new("RGB", material.size)
        spill.paste(scatter.transpose(Image.Transpose.FLIP_TOP_BOTTOM).point(lambda i: round(i * 0.4)))
        light = ImageChops.subtract(ImageChops.screen(direct, spill), material)
        if self.material != material or self.light != light:
            raise ValueError("Mismatched reflection source")
        for source, output in ((self.material, self.mirror.material), (self.light, self.mirror.light)):
            blurred = self.shifted(source).filter(ImageFilter.BoxBlur((2.25, 0.66)))
            if ImageChops.multiply(blurred, self.gains) != output:
                raise ValueError("Mismatched reflection filter")
        density = self.plate.coverage.getbbox()
        if not density or body.frame.crop(density)[1] != body.box:
            raise ValueError("Bad body crop")
        if not self.plate.visible.getbbox() and (
            self.light.getbbox() or self.mirror.light.getbbox() or body.diffuse.getbbox()
        ):
            raise ValueError("Unlit exposure produced light")
        # Recompose from the *whole* plate. No diagnostic ever enters flow.paint.
        room = atmosphere.room(phase)
        atmosphere.particles(room, seed)
        halo.paint(room, body.frame, halo.signature(firstlight.identity(seed)), seed)
        water.ripples(room, body.frame, seed)
        self.mirror.paint(room)
        box = body.frame.box
        room.paste(whole.over(room.crop(box)), box)
        observed = ImageChops.screen(room, body.diffuse)
        if expected.mode != "RGB" or expected.size != SIZE or expected.tobytes() != observed.tobytes():
            raise ValueError("Diagnostic does not match the production portrait")

    def metrics(self) -> dict[str, int | float | str]:
        """Trace source identity and placement without interpreting final brightness."""
        mask = self.plate.coverage
        bounds = mask.getbbox()
        assert bounds
        frame = self.subject.frame
        return dict(
            halo_x=frame.centre[0],
            halo_y=frame.centre[1],
            radius=frame.radius,
            pool_x=frame.water_x,
            pool_y=frame.water_y,
            coverage_box=" ".join(map(str, bounds)),
            edge_margin=min(bounds[0], bounds[1], mask.width - bounds[2], mask.height - bounds[3]),
            material_sha256=digest(self.plate.surface),
            coverage_sha256=digest(mask),
            direct_sha256=digest(self.plate.visible),
            diffuse_sha256=digest(self.subject.diffuse),
            direct_peak=peak(self.plate.visible),
            diffuse_peak=peak(self.subject.diffuse),
            reflected_material_peak=peak(self.mirror.material),
            reflected_light_peak=peak(self.mirror.light),
            reflected_material_sha256=digest(self.mirror.material),
            reflected_light_sha256=digest(self.mirror.light),
        )


def expose(plant: Structure, m: float, voice: float, wind: bool, phase: int) -> Exposure:
    """Observe the actual public renderer in a single-threaded review process."""
    focus, refract, reflect = scene.focus, water._refract, water.reflect
    frames: list[tuple[composition.Plate, scene.Subject]] = []
    strips: list[tuple[Image.Image, list[int], Image.Image]] = []
    mirrors: list[water.Reflection] = []

    def focus_once(plate: composition.Plate, frame: scene.Frame) -> scene.Subject:
        result = focus(plate, frame)
        frames.append((plate, result))
        return result

    def observe(tile: Image.Image, drift: list[int], gains: Image.Image) -> Image.Image:
        strips.append((tile, drift, gains))
        return refract(tile, drift, gains)

    def mirror_once(subject: scene.Subject, seed: int) -> water.Reflection:
        assert subject is frames[0][1] and seed == plant.seed
        mirror = reflect(subject, seed)
        mirrors.append(mirror)
        return mirror

    with (
        deposits() as witness,
        patch.object(scene, "focus", focus_once),
        patch.object(water, "_refract", observe),
        patch.object(water, "reflect", mirror_once),
    ):
        png = flow.paint(plant, m, voice, (), wind, phase)
    ((plate, body),) = frames
    (mirror,) = mirrors
    (material, drift, gains), (light, other, attenuation) = strips
    assert drift == other and gains is attenuation
    assert witness["visible_sha256"] == digest(plate.visible)
    return Exposure(png, plate, body, material, light, drift, gains.copy(), mirror, witness)
