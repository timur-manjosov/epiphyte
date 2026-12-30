"""Parametric leaves and the existing, tip-local organ selection rules."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import structure
from jadeweave.anatomy import Layer, Point
from structure import Genome, Structure


def count(genome: Genome, water: float) -> int:
    """Keep the original cluster abundance, including round-to-even boundaries."""
    return round(genome.leaf_density * 7 * math.pow(water, 1.2))


def flower(plant: Structure, water: float, node: int) -> bool:
    """Preserve Nord's first intensity draw. Called only on the main body's tips."""
    return (
        structure.is_blooming(plant, water)
        and random.Random(f"bloom:{node}").random() < plant.stats.bloom_intensity
    )


def fruit(plant: Structure, node: int) -> bool:
    """The same seeded subset of main-body tips continues to carry seed heads."""
    return structure.has_seeded(plant) and random.Random(f"seed:{node}").random() <= 0.55


@dataclass(frozen=True, slots=True)
class Blade:
    """A membrane in a local unit square, from attachment (0) to apex (1)."""

    origin: Point
    angle: float
    length: float
    breadth: float
    fullness: float
    bow: float
    hook: float
    twist: float
    face: int
    depth: float
    grain: float

    def section(self, t: float) -> tuple[float, float, float]:
        """Signed lateral drift, half-width and normalized rib displacement."""
        if t <= 0.0 or t >= 1.0:
            return 0.0, 0.0, 0.0
        wave = math.sin(math.pi * t)
        ripple = 0.046 * math.sin(math.tau * t + self.grain) * self.face
        centre = wave * (self.bow + self.hook * (t - 0.5) + ripple)
        width = self.breadth * wave ** (self.fullness + 0.11 * t) * (0.71 + 0.53 * t + 0.03 * wave)
        fold = self.twist * math.sin(math.tau * (t - 0.17)) + self.face * 0.11
        return centre, width, fold

    def offset(self, t: float, u: float) -> float:
        """Across the folded lamina, u runs from -1 through the midrib to +1."""
        centre, width, fold = self.section(t)
        return self.length * (centre + width * (u + fold * (1 - abs(u))))

    def point(self, t: float, u: float) -> Point:
        """Project one surface sample with a monotone longitudinal coordinate."""
        x, y = self.origin
        c, s = math.cos(self.angle), math.sin(self.angle)
        a, b = self.offset(t, u), self.length * t
        return x + c * a + s * b, y + s * a - c * b


# Unfurl in pairs. A change of moisture selects a prefix, never a new arrangement.
# Rows give azimuth, relative length and relief above the branch plane.
FAN = (
    (0.42, 0.97, -0.15),
    (-0.39, 1.00, -0.11),
    (1.01, 0.90, -0.07),
    (-1.02, 0.88, -0.04),
    (-0.03, 0.72, 0.02),
    (1.55, 0.59, 0.04),
    (-1.51, 0.57, 0.06),
    (0.59, 0.71, 0.14),
    (-0.57, 0.72, 0.16),
    (-0.08, 0.46, 0.20),
)


@dataclass(frozen=True, slots=True)
class Pose:
    """The four shared parameters of one fan on one projected tip."""

    lean: float
    spread: float
    yaw: float
    reach: float


def posture(layer: Layer, node: int) -> Pose:
    """Read the three tip-local draws in their original order, independent of leaf count."""
    body = layer.body
    pose = body.stream("pose", node)
    lean = math.radians(math.remainder(90 - body.plant.nodes[node].angle, 360)) * 0.79
    spread = (1 + (body.genome.branch_angle - 38) / 81) * pose.uniform(0.74, 1.09)
    return Pose(max(-0.94, min(0.94, lean)), spread, pose.uniform(-0.14, 0.14), pose.uniform(0.86, 1.0))


def blade(layer: Layer, node: int, slot: int, water: float, depth: float, pose: Pose | None = None) -> Blade:
    """Open one genetically shaped sheet on a real tip, with local variation."""
    body = layer.body
    g = body.genome
    local = body.stream(f"blade:{slot}", node)
    if pose is None:
        pose = posture(layer, node)
    azimuth, reach, relief = FAN[slot]
    # One attitude per fan. Opening and curl inherit the same two alleles
    # as the seed's lean and hook, even on an entirely different skeleton.
    angle = pose.lean + azimuth * pose.spread + pose.yaw
    angle = max(-1.96, min(1.96, angle + local.uniform(-0.089, 0.089)))
    side = 1 if azimuth > 0 else -1
    length = layer.length * reach * pose.reach * local.uniform(0.87, 1.0) * (0.55 + 0.45 * water)
    return Blade(
        layer.at(node),
        angle,
        length,
        (0.223 + 0.080 * (g.leaf_size - 0.8)) * local.uniform(0.79, 1.08),
        0.68 + 3.2 * (g.gravitropism - 0.04),
        side * local.uniform(-0.04, 0.10),
        (g.angle_jitter - 6.5) * 0.088 + side * local.uniform(0.18, 0.38),
        3.8 * (g.branch_probability - 0.26) + local.uniform(-0.12, 0.12),
        -side if slot not in (2, 3) else side,
        depth + relief + local.uniform(-0.028, 0.028),
        local.uniform(-1.6, 1.6),
    )
