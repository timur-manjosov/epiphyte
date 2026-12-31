"""A single growing tip has a single inherited attitude, even in a dense fan."""

import hashlib
import struct
from collections import Counter

import pytest

import structure as s
from jadeweave import anatomy, leaves, portrait


def _blade(mark: portrait.Mark) -> bytes:
    leaf = mark.shape
    assert isinstance(leaf, leaves.Blade)
    return struct.pack(
        ">III12d",
        mark.layer.body.passenger,
        mark.node,
        mark.slot,
        *leaf.origin,
        leaf.angle,
        leaf.length,
        leaf.breadth,
        leaf.fullness,
        leaf.bow,
        leaf.hook,
        leaf.twist,
        leaf.face,
        leaf.depth,
        leaf.grain,
    )


# Ordered binary64 geometry from the unmodified d0a5eb0 client, independent of raster recipe.
@pytest.mark.parametrize(
    "water, wind, slots, expected",
    [
        (1.0, False, 10, "91333bc2b391ae53d65fc38d8abd747373e5631bf7a6683f224c8a1ac0bb932a"),
        (0.6, True, 6, "657e3070f891521107767987e9f483fe5b408836458060ce509f756eea4251d6"),
        (0.0, False, 0, hashlib.sha256(b"").hexdigest()),
    ],
)
def test_pose_stream_opens_once_per_nonempty_fan(monkeypatch, water, wind, slots, expected):
    seed = 2**63 - 1
    genome = s.genome_from_seed(seed)
    plant = s.grow(s.germinate(seed), genome, 1, 45, 0.8, 0.5, 0.5, 0.5)
    assert len(plant.nodes) == 218 and len(plant.active_tips) == 16
    layers = anatomy.project(anatomy.analyse(plant, genome), water, wind)
    opened = Counter()
    stream = anatomy.Body.stream

    def trace(self, domain, i):
        if domain == "pose" or domain.startswith("blade:"):
            opened[(domain, i)] += 1
        return stream(self, domain, i)

    monkeypatch.setattr(anatomy.Body, "stream", trace)
    marks = portrait.arrange(layers, water)
    bunch = [a for a in marks if isinstance(a.shape, leaves.Blade)]
    assert len(bunch) == 16 * slots
    assert hashlib.sha256(b"".join(map(_blade, bunch))).hexdigest() == expected
    domains = ["pose", *(f"blade:{k}" for k in range(slots))] if slots else []
    assert opened == Counter((domain, i) for i in plant.active_tips for domain in domains)
