"""Bound the native JSON calls for a validated living body.

A record retains the same current organism as the storage writer, its
existing byte digest and at most 1,024 pairs of offsets. No JSON survives
in that record. An old document is usable only for this one write, after
reading the actual predecessor row and verifying its complete text.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import structure

# One C encoder call used to cover tens of thousands of records without
# yielding the GIL. 128 nodes normally produce about 25 KiB of ASCII.
BLOCK = 128
MAX_BLOCKS = 1024
_Spans = tuple[tuple[int, int], ...]


def _digest(text: str) -> bytes:
    # Preserve the SHA-256 of UTF-8, without allocating a second full row.
    digest = hashlib.sha256()
    stride = 256 * 1024
    for start in range(0, len(text), stride):
        digest.update(text[start : start + stride].encode())
    return digest.digest()


@dataclass(frozen=True, slots=True)
class Record:
    """A verified current state. Only the writer's own encoder adds spans."""

    body: structure.Structure
    digest: bytes
    host: _Spans = ()
    guest: _Spans = ()

    @classmethod
    def loaded(cls, body: structure.Structure, raw: str) -> Record:
        """Accept a validated read without assuming any spelling or whitespace."""
        return cls(body, _digest(raw))

    def read(self, previous: structure.Structure | None, raw: str) -> _Source | None:
        """Require the very same generation snapshot and the exact database text."""
        return _Source(self, raw) if self.body is previous and self.digest == _digest(raw) else None


@dataclass(frozen=True, slots=True)
class _Source:
    record: Record
    text: str


def encode(plant: structure.Structure, source: _Source | None = None) -> tuple[str, Record]:
    """Encode a validated proposal with the exact separators of json.dumps.

    Only full blocks whose frozen nodes are all shared in the same positions
    can be copied. Equality would also match 1.0 and 1, or 0.0 and -0.0.
    Offsets are independent for the two bodies even when a guest has just
    settled or grown. All headers and partial blocks are always new.
    """
    if len(plant.nodes) < BLOCK and plant.epiphyte is None:
        text = json.dumps(structure.serialize(plant), allow_nan=False)
        return text, Record.loaded(plant, text)

    parts: list[str] = []
    position = 0
    remaining = MAX_BLOCKS

    def append(part: str) -> None:
        nonlocal position
        parts.append(part)
        position += len(part)

    def geometry(body: structure.Structure, old: structure.Structure | None, spans: _Spans) -> _Spans:
        nonlocal remaining
        append(', "nodes": [')
        index: list[tuple[int, int]] = []
        for i, start in enumerate(range(0, len(body.nodes), BLOCK)):
            if start:
                append(", ")
            offset = position
            block = body.nodes[start : start + BLOCK]
            if (
                source is not None
                and old is not None
                and i < len(spans)
                and len(block) == BLOCK
                and all(a is b for a, b in zip(block, old.nodes[start : start + BLOCK], strict=True))
            ):
                lo, hi = spans[i]
                append(source.text[lo:hi])
            else:
                # The outer list brackets are shared by all batches.
                append(json.dumps(structure.serialize_nodes(block), allow_nan=False)[1:-1])
            if remaining and len(block) == BLOCK:
                index.append((offset, position))
                remaining -= 1
        append("]}")
        return tuple(index)

    def header(body: structure.Structure) -> None:
        # Keep every number and any string in the standard library codec.
        append(json.dumps(structure.body_fields(body), allow_nan=False)[:-1])
        append(', "epiphyte": ')

    previous = source.record if source else None
    header(plant)
    guest: _Spans = ()
    if plant.epiphyte is None:
        append("null")
    else:
        passenger = plant.epiphyte
        prior = previous.body.epiphyte if previous else None
        append(json.dumps({"host_node_id": passenger.host_node_id}, allow_nan=False)[:-1])
        append(', "structure": ')
        header(passenger.structure)
        append("null")
        guest = geometry(
            passenger.structure, prior.structure if prior else None, previous.guest if previous else ()
        )
        append("}")
    host = geometry(plant, previous.body if previous else None, previous.host if previous else ())
    text = "".join(parts)
    return text, Record(plant, _digest(text), host, guest)
