"""Cross-process reproducibility, version boundaries and truthful descriptions."""

import hashlib
import math
import os
import random
import subprocess
import sys
from dataclasses import astuple, replace
from pathlib import Path

import pytest
from PIL import Image

import aureole
import firstlight
import flow
import jadeweave
import presentation
import render
import structure as s
from scripts.lumenflow_diagnostics import replay
from test_persistence import _live, _pixel_digest

RINGS = (s.Ring(2025, 0.61, True),)
SEED = 0x5A5A1234ABCD0F0F


def key(p, m=0.81, v=0, rings=(), w=False):
    return flow.fingerprint(p, m, v, rings, w)


def test_archive_witnesses_are_additive():
    # Exact c87b8cb rasters, replayable via scripts/lumenflow_baseline.py.
    # Keep all three historical assertions in addition to the current ones.
    path = Path(__file__).resolve().parents[1] / "assets/reviews/lumenflow/jadeweave-archive.png"
    with Image.open(path) as old:
        assert old.mode == "RGB" and old.size == (1440, 600)
        assert [
            hashlib.sha256(old.crop((x, 0, x + 480, 600)).tobytes()).hexdigest() for x in (0, 480, 960)
        ] == [
            "2d1ee59222b58ba0d823468880e14d577da5968bb45223231e35bb50dd186243",
            "ceb6fad2a8a279a006a224a9d53ad6525df017ab05da7fba7c4e0e1d192be7fd",
            "5c534231e43e435d107aa637fb0bffe5a1ce93a55a3c58cf8514e18123ea5da4",
        ]
    p = _live(0x5A5A1234)
    # Preserve the three Lumenflow witnesses in their original neutral room.
    assert _pixel_digest(replay(p, 0.8)) == (
        "e10bd5a3ed8587730f8e54aecbf79591df9871c6a8de7a5ed28c420932c68ee7"
    )
    assert _pixel_digest(replay(p, 0.1, 1.0, True)) == (
        "2c11e21a2a1079a6488c18769235fc394b77755eaab96c02385052f47765f5c3"
    )
    g = s.genome_from_seed(SEED)
    flowers = s.grow(s.germinate(SEED), g, 0.7, 360, 0.8, 0.5, 1)
    assert _pixel_digest(replay(flowers, 0.86)) == (
        "a2a70fb82ce72fe55caa6e3a6f60813a24ef7ce34fadbdd8752df443f9067a41"
    )


def test_different_hash_salts_global_rng_and_restart_same_body_same_png():
    before = random.getstate()
    p = s.grow(s.germinate(SEED), s.genome_from_seed(SEED), 0.7, 504, 0.8, 0.5, 0.9)
    image = flow.paint(p, 0.83, 0.89, (), True)
    assert random.getstate() == before
    script = """
import sys, random
random.seed(int(sys.argv[1]))
import structure as s
import flow
seed = 0x5A5A1234ABCD0F0F
g = s.genome_from_seed(seed)
p = s.grow(s.germinate(seed),g,0.7,232,0.8,0.5,0.9)
p = s.grow(s.deserialize(s.serialize(p)),g,0.7,272,0.8,0.5,0.9)
sys.stdout.buffer.write(flow.paint(p,0.83,0.89,(),True))
"""
    for salt in ("13", "98483315"):
        env = {**os.environ, "PYTHONHASHSEED": salt}
        assert subprocess.check_output([sys.executable, "-c", script, salt], env=env) == image


def test_portrait_domains_change_independently_and_replace_only_the_revised_receipts(monkeypatch):
    seed = s.germinate(1)
    p = s.grow(seed, s.genome_from_seed(1), 1, 2)
    assert render.projection(seed) == "firstlight/2" and render.projection(p) == "aureole/2"
    assert render.projection(seed, RINGS) == render.projection(p, RINGS) == "rings/2"
    assert flow.paint(seed, 0.81, 1, (), True) == firstlight.portrait(1, 0.81).getvalue()
    assert flow.paint(p, 0.81, 1, RINGS, True) == render.render_rings(RINGS, 1).getvalue()
    expected_seed = flow.digest((flow.VERSION, "firstlight/2", 1, 0.81))
    assert expected_seed != flow.digest((flow.VERSION, "firstlight/1", 1, 0.81))
    expected_rings = flow.digest(
        (flow.VERSION, "rings/2", flow.RINGS_RUNTIME, 1, [astuple(r) for r in RINGS])
    )
    assert expected_rings != flow.digest((flow.VERSION, "rings/1", 1, [astuple(r) for r in RINGS]))
    nord = flow.digest((flow.VERSION, "nord/1", flow._body(p).hex(), 0.81, s.root_spread(0.0), False))
    current = key(p)
    grown = flow.GROWN_RUNTIME, flow._body(p).hex(), 0.81, s.root_spread(0.0), False
    assert current == flow.digest((flow.VERSION, "aureole/2", *grown, 0))
    assert current != flow.digest((flow.VERSION, "aureole/1", *grown, 0))
    assert jadeweave.VERSION == "lumenflow/1"
    assert current != flow.digest((flow.VERSION, jadeweave.VERSION, *grown))
    assert current != nord and current != flow.digest((flow.VERSION, "jadeweave/1", *grown))
    assert key(seed) == expected_seed and key(p, rings=RINGS) == expected_rings
    with monkeypatch.context() as change:
        change.setattr(render, "FIRSTLIGHT", "firstlight/next")
        assert key(seed) != expected_seed and key(p) == current and key(seed, rings=RINGS) == expected_rings
    monkeypatch.setattr(aureole, "VERSION", "aureole/later")
    assert key(seed) == expected_seed and key(p, rings=RINGS) == expected_rings
    assert key(p) != current
    another = key(p)
    monkeypatch.setattr(flow, "GROWN_RUNTIME", ("other",))
    assert key(p) != another and key(seed) == expected_seed and key(seed, rings=RINGS) == expected_rings


def test_fingerprint_distinguishes_full_precision_body_and_passenger():
    p = s.grow(s.germinate(SEED), s.genome_from_seed(SEED), 0.7, 2688, 0.8, 0.5, 0.5)
    guest = p.epiphyte
    assert guest
    changed = s.grow(guest.structure, s.epiphyte_genome(SEED), 0.7, 1)

    def update(point, **fields):
        nodes = list(p.nodes)
        nodes[point] = replace(nodes[point], **fields)
        return replace(p, nodes=tuple(nodes))

    variants = [
        p,
        replace(p, step_count=p.step_count + 1),
        replace(p, stats=replace(p.stats, bloom_intensity=0.181)),
        replace(p, stats=replace(p.stats, in_bloom=True, healthy_steps=350)),
        update(8, angle=31),
        update(2, x=math.nextafter(p.nodes[2].x, math.inf)),
        update(1, state=s.NodeState.DEAD),
        update(10, x=2**59),
        update(10, x=2**59 + 1),
        replace(p, epiphyte=None),
        replace(p, epiphyte=replace(guest, host_node_id=guest.host_node_id + 1)),
        replace(p, epiphyte=replace(guest, structure=changed)),
    ]
    for body in variants:
        s.validate(body)
    assert len({key(v) for v in variants}) == len(variants)
    assert key(p) == key(s.deserialize(s.serialize(p)), v=0.5)
    assert (
        len({key(p), key(p, w=True), key(p, v=0.82), key(p, v=0.83), key(p, m=math.nextafter(0.81, 0))}) == 5
    )


def test_no_fallback_to_nord_on_a_painting_error(monkeypatch):
    def fail(*args):
        raise RuntimeError("paint failed")

    monkeypatch.setattr(render.portrait, "portrait", fail)
    p = s.grow(s.germinate(1), s.genome_from_seed(1), 1, 2)
    with pytest.raises(RuntimeError, match="paint failed"):
        flow.paint(p, 0.3, 1, (), False)


def test_description_tracks_only_visible_organs_and_living_tips():
    g = s.genome_from_seed(SEED)
    p = s.grow(s.germinate(SEED), g, 0.7, 504, 0.8, 0.5, 0.9)
    assert s.has_seeded(p)
    full = presentation.alt_text(p, 0.72)
    assert all(word in full for word in ("folded", "flower", "seed head"))
    assert "Fine veins shine" in full and "The plant bears flowers." in full
    assert not any(word in full for word in ("soil", "wind", "root"))
    dry = presentation.alt_text(p, 0)
    assert "leafless" in dry and "seed head" in dry and "flower" not in dry
    none = replace(p, stats=replace(p.stats, bloom_intensity=0))
    assert s.is_blooming(none, 1)
    assert "flower" not in presentation.alt_text(none, 1)
    bare = s.grow(p, g, 0, 10)
    assert not bare.active_tips and not s.is_dead(bare)
    thin = presentation.alt_text(bare, 1)
    assert "dead wood" in thin and "no growing tips" in thin
    assert not any(word in thin for word in ("flower", "seed head", "leaves", "crown"))
    dead = s.grow(bare, g, 0, 600)
    assert s.is_dead(dead)
    assert "entirely pale dead wood" in presentation.alt_text(dead, 1)
    assert "silver" in presentation.alt_text(dead, 1)
