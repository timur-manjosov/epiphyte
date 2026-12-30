"""A short, one-way opportunity to illuminate a freshly committed opening.

Neither an Event nor an eligible portrait grants permission. Only the writer
hands over a Moment. The bot owns it on the event loop, never in the worker.
"""

from __future__ import annotations

import math
import weakref
from dataclasses import dataclass
from enum import Enum, auto

import structure
from jadeweave import leaves

VERSION = "vesper/animation/1"
LIFETIME = 90.0  # seconds from the observed boundary, no later than commit
DISPLAY = 20.0  # seconds from a positive edit response
WORK_SECONDS = 3.0  # elapsed time from admission, including executor wait
# Render admission only. Leave room for a large concurrent still and
# bound the tip checks even on an unusually dense crown (see VESPER.md).
MAX_NODES = 16_000
MAX_TIPS = 32
# A single opening can repeat the synchronous root reading seven times.
# Limit only these extra scans. Never truncate an ordinary reading.
MAX_RECHECK_ROWS = 2_048


def no_deadline() -> None:
    """Keep offline optical work deterministic and independent of a clock."""


def affordable(plant: structure.Structure) -> bool:
    """Bound the combined optical workload before visiting even one tip."""
    nodes, tips = len(plant.nodes), len(plant.active_tips)
    if plant.epiphyte is not None:
        guest = plant.epiphyte.structure
        nodes += len(guest.nodes)
        tips += len(guest.active_tips)
    return nodes <= MAX_NODES and tips <= MAX_TIPS


def visible(kind: str, plant: structure.Structure, water: float) -> bool:
    """Check the concrete reading too, independently of the journal witness."""
    if not 0 < water <= 1 or not plant.active_tips:
        return False
    if kind == "first_growth":
        # The old tip at index zero was the entire organism. Node 1
        # records the actual first extension, even on a branching step.
        return len(plant.nodes) > 1 and plant.nodes[1].birth_step == plant.step_count - 1
    return (
        kind == "flowering"
        and plant.stats.in_bloom
        and structure.is_blooming(plant, water)
        and any(leaves.flower(plant, water, i) for i in plant.active_tips)
    )


@dataclass(frozen=True, slots=True)
class Event:
    """Technical identity. Only the kind and the portrait influence the art."""

    guild: int
    generation: int
    seed: int
    step: int
    kind: str
    version: str = VERSION


class Stage(Enum):
    """Absence is idle. After discard, ordinary delivery owns any recovery."""

    CANDIDATE = auto()
    RENDERING = auto()
    PUBLISHING = auto()
    DISPLAYED = auto()
    DISCARDED = auto()


class Moment:
    """Bind the witness to its exact body, observation epoch and destination."""

    def __init__(
        self,
        guild: int,
        plant: structure.Structure,
        kind: str,
        channel: int,
        message: int,
        epoch: object,
        previous: object,
        phase: int,
        start: float,
    ) -> None:
        self.event = Event(guild, plant.generation, plant.seed, plant.step_count, kind)
        self.body = weakref.ref(plant)
        self.channel = channel
        self.message = message
        self.epoch = epoch
        self.previous = previous
        self.phase = phase
        self.stage = Stage.CANDIDATE
        self.start = start
        self.deadline = start + LIFETIME

    def matches(
        self, plant: structure.Structure, channel: int | None, message: int | None, epoch: object, phase: int
    ) -> bool:
        """Frozen object identity covers generation, seed, step and all tissue."""
        return (
            self.body() is plant
            and self.channel == channel
            and self.message == message
            and self.epoch is epoch
            and self.phase == phase
        )

    def fresh(self, now: float) -> bool:
        """Until the half-open cutoff, an unsent opportunity may still be used."""
        return self.stage in (Stage.CANDIDATE, Stage.RENDERING) and self.start <= now < self.deadline

    def claim(self, now: float) -> bool:
        """Only one outbox dispatch can take the candidate."""
        if self.stage is not Stage.CANDIDATE or not self.fresh(now):
            return False
        self.stage = Stage.RENDERING
        return True

    def publish(self, now: float) -> bool:
        """Consume the right to edit, even if the request outcome is unknown."""
        if self.stage is not Stage.RENDERING or not self.fresh(now):
            return False
        self.stage = Stage.PUBLISHING
        return True

    def confirm(self, now: float) -> bool:
        """Start the independent display interval exactly once, even on a late reply."""
        if self.stage is not Stage.PUBLISHING or not math.isfinite(now) or now < self.start:
            return False
        self.stage = Stage.DISPLAYED
        self.start = now
        self.deadline = now + DISPLAY
        return True

    def displayed(self, now: float) -> bool:
        """Whether the attachment can still stay on the original message."""
        return self.stage is Stage.DISPLAYED and self.start <= now < self.deadline

    def discard(self) -> None:
        """Invalidate the same object a slow waiter might still be holding."""
        self.stage = Stage.DISCARDED
