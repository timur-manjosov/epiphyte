"""Transient biological sources, before projection, reflection or visibility.

A bounded union of tip contributions travels only along living edges.
Each living section also has its own resting component. It stays local
so subdividing a limb cannot increase the signal reaching the trunk.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from jadeweave.anatomy import CHUNK, Body, Checkpoint
from structure import NodeState, Structure

REST = 0.26  # living wood without a connected active tip, at full water
TIP_SHARE = 0.46  # fraction of remaining optical headroom per connected tip


def emission(moisture: float) -> float:
    """Firstlight's normalized saturating response. No emission at zero."""
    if not math.isfinite(moisture):
        raise ValueError("Expected finite moisture")
    m = min(1.0, max(0.0, moisture))
    # Round E(m) only once. Separate floating products and sums can
    # reverse adjacent readings. For m = p/q the exact curve is 8p/(3q+5p).
    p, q = m.as_integer_ratio()
    return (8 * p) / (3 * q + 5 * p)


def support(plant: Structure, pause: Checkpoint = None) -> tuple[float, ...]:
    """Return one normalized potential per original node of this body alone.

    Before visiting i, values[i] holds the share left by its children.
    After visiting i it includes local light and is never read by a parent
    again. A material break cuts the union even in a mixed legacy span.
    """
    values = [1.0] * len(plant.nodes)
    dead, tip = NodeState.DEAD, NodeState.TIP
    tip_remaining = 1 - TIP_SHARE
    headroom = 1 - REST
    for node in reversed(plant.nodes):
        i = node.id
        if pause and i and i % CHUNK == 0:
            pause()
        if node.state is dead:
            values[i] = 0.0
            continue
        remaining = tip_remaining if node.state is tip else values[i]
        parent = node.parent_id
        if parent is not None:
            values[parent] *= remaining
        values[i] = 1 - headroom * remaining
    return tuple(values)


@dataclass(frozen=True, slots=True)
class Field:
    """One local index space. Organ selection still belongs to the anatomy."""

    support: tuple[float, ...]
    power: float
    warmth: float
    passenger: bool
    intensity: float

    def wood(self, node: int) -> float:
        """Source on the section owned by this node, before surface shading."""
        return self.power * self.support[node]

    def leaf(self, node: int, depth: float, grain: float) -> float:
        """A fan's existing pose and grain give each rib a stable exposure."""
        near = max(0.0, min(1.0, 0.48 + 0.86 * depth))
        return (
            self.power
            * min(1.0, self.support[node] / (REST + TIP_SHARE * (1 - REST)))
            * (0.56 + 0.30 * near + 0.14 * math.cos(2.4 * grain))
        )

    def root(self) -> float:
        """Aerial fibres draw only from the host's actual basal tissue."""
        return 0.0 if self.passenger else self.wood(0)

    def blossom(self, node: int) -> float:
        """Only for an already selected flower. A seed head never calls this."""
        if self.passenger or not self.support[node]:
            return 0.0
        return self.power * math.sqrt(self.intensity)


def field(body: Body, moisture: float, pause: Checkpoint = None) -> Field:
    """Read the complete graph, including centres omitted by screen simplification."""
    power = emission(moisture)
    plant = body.plant
    warmth = 0.0 if body.passenger else 0.24 + 0.70 * body.genome.bloom_hue
    return Field(support(plant, pause), power, warmth, body.passenger, plant.stats.bloom_intensity)
