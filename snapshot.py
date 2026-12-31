"""Small, reconstructible readings shared by the image and its two text views.

Only the projection worker publishes these, after verifying the frozen shape.
No entry owns a graph. A miss or eviction always permits the original exact
node scan, including on an annual view that never asks for a body digest.
"""

from __future__ import annotations

import threading
import weakref
from collections import OrderedDict
from dataclasses import dataclass

import structure

LIMIT = 32


@dataclass(frozen=True, slots=True)
class Facts:
    """Two independent products of one traversal. Counts never enter the digest."""

    digest: bytes
    dead: int


_recent: OrderedDict[int, tuple[weakref.ReferenceType[structure.Structure], Facts]] = OrderedDict()
_lock = threading.Lock()


def recall(plant: structure.Structure) -> Facts | None:
    """Require the very same live witness, including after address reuse."""
    address = id(plant)
    with _lock:
        item = _recent.get(address)
        if item is not None and item[0]() is plant:
            _recent.move_to_end(address)
            return item[1]
    return None


def remember(plant: structure.Structure, facts: Facts) -> None:
    """Publish a successful read of a verified immutable snapshot."""
    address = id(plant)
    with _lock:
        _recent[address] = weakref.ref(plant), facts
        _recent.move_to_end(address)
        while len(_recent) > LIMIT:
            _recent.popitem(last=False)


def is_dead(plant: structure.Structure) -> bool:
    """Read the exact condition without rechecking all the wood of a dead tree."""
    facts = recall(plant)
    return facts.dead == len(plant.nodes) if facts else structure.is_dead(plant)


def lost(plant: structure.Structure) -> int:
    """Read the number of dead nodes in this host alone."""
    facts = recall(plant)
    return facts.dead if facts else structure.dead_node_count(plant)


def has_scars(plant: structure.Structure) -> bool:
    """Without a prior scan even one visible scar suffices for the description."""
    facts = recall(plant)
    if facts is not None:
        return facts.dead != 0
    dead = structure.NodeState.DEAD
    return any(node.state is dead for node in plant.nodes)
