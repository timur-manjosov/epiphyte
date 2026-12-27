"""Pure clocks for a single writer. All times are supplied, in seconds."""

from __future__ import annotations

import math
from dataclasses import dataclass

STEP = 3600
PULSE = 60
MAX_INTERVAL = 180
MAX_DATE = 253402300800  # exclusive, Gregorian year 10000


def timestamp(value: float) -> None:
    if type(value) not in (int, float) or not 0 <= value < MAX_DATE:
        raise ValueError("Invalid calendar timestamp")


@dataclass(frozen=True)
class Clock:
    wall: float
    elapsed: float = 0.0
    sample: float = 0.0
    ticks: int = 0

    def __post_init__(self) -> None:
        for value in (self.wall, self.elapsed, self.sample):
            timestamp(value)
        if (
            type(self.ticks) is not int
            or self.ticks != self.elapsed // STEP
            or not self.ticks * STEP <= self.sample <= self.elapsed
        ):
            raise ValueError("Invalid observation checkpoint")

    def progress(self, wall: float, delta: float, *, watering: bool = False) -> Clock:
        timestamp(wall)
        if type(delta) not in (int, float) or not 0 <= delta <= MAX_INTERVAL:
            raise ValueError("Unobserved interval")
        elapsed = self.elapsed + delta
        ticks = int(elapsed // STEP)
        sample = elapsed if watering or ticks > self.ticks else self.sample
        return Clock(max(self.wall, wall), elapsed, sample, ticks)


@dataclass(frozen=True)
class Boundary:
    wall: float
    mono: float

    def __post_init__(self) -> None:
        timestamp(self.wall)
        if type(self.mono) not in (int, float) or not math.isfinite(self.mono):
            raise ValueError("Invalid process time")

    def interval(self, end: Boundary) -> float | None:
        elapsed = end.mono - self.mono
        civil = end.wall - self.wall
        if not 0 <= elapsed <= MAX_INTERVAL or not 0 <= civil <= MAX_INTERVAL or abs(civil - elapsed) > 5:
            return None
        return civil
