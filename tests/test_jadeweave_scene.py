"""Biological coverage and compositing. Extreme graphs here are constructed."""

import json
import random
import sys
from dataclasses import replace
from itertools import pairwise

import pytest
from PIL import Image, ImageChops

import render
import structure as s
from jadeweave import SIZE, anatomy, composition, foliage, leaves, light, material, organs, portrait

SEED = 0x5A5A1234ABCD0F0F


def plant(steps, warmth=0.5):
    return s.grow(s.germinate(SEED), s.genome_from_seed(SEED), 0.7, steps, 0.8, 0.5, warmth, 0.5)


def scene(p, m=1, wind=False):
    layers = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), m, wind)
    return layers, portrait.arrange(layers, m)


def picture(p, m=1, v=0, w=False):
    genome = s.genome_from_seed(p.seed)
    stream = portrait.portrait(p, m, genome, v, w, render._parch(render._bloom_color(genome), m))
    assert stream.tell() == 0
    assert 0 < len(stream.getvalue()) <= 1024 * 1024
    image = Image.open(stream)
    assert (image.format, image.mode, image.size) == ("PNG", "RGB", SIZE)
    image.load()
    return image


def assert_margin(image):
    ambient = material.backdrop().resize(SIZE, Image.Resampling.LANCZOS)
    x0, y0, x1, y1 = ImageChops.difference(image, ambient).getbbox()
    assert min(x0, y0, SIZE[0] - x1, SIZE[1] - y1) >= 4
    assert x1 > x0 and y1 > y0


@pytest.mark.parametrize("duration", [1, 6, 250])
def test_partial_tipless_and_dead_have_only_real_tissue(duration):
    g = s.genome_from_seed(42)
    p = s.grow(s.grow(s.germinate(42), g, 0.7, 100), g, 0, duration)
    assert bool(p.active_tips) == (duration == 1)
    assert s.is_dead(p) == (duration == 250)
    _, marks = scene(p)
    assert any(isinstance(m.shape, anatomy.Arm) and m.shape.dead for m in marks)
    assert sum(isinstance(m.shape, leaves.Blade) for m in marks) == len(p.active_tips) * leaves.count(g, 1)
    assert not any(isinstance(m.shape, portrait.Crown) for m in marks)
    for mark in marks:
        if isinstance(mark.shape, leaves.Blade):
            assert p.nodes[mark.node].state is s.NodeState.TIP
            assert mark.shape.origin == mark.layer.at(mark.node)
    assert_margin(picture(p))
    if s.is_dead(p):
        # Moisture may still alter posture. No colour input changes the mineral surface.
        layers, marks = scene(p)
        assert (
            portrait.paint(layers, marks, 0, 0, (0, 0, 0)).tobytes()
            == portrait.paint(layers, marks, 1, 0, (255, 0, 0)).tobytes()
        )


def test_bloom_and_seeded_subsets_match_the_independent_nord_draws(monkeypatch):
    picked, seated = [], []
    flower, seed = organs.blossom, organs.head

    def trace_flower(image, layer, node, pigment, power):
        assert not layer.body.passenger
        picked.append((node, pigment, power))
        flower(image, layer, node, pigment, power)

    def trace_head(image, layer, node):
        assert not layer.body.passenger
        seated.append(node)
        seed(image, layer, node)

    monkeypatch.setattr(organs, "blossom", trace_flower)
    monkeypatch.setattr(organs, "head", trace_head)
    for p, m in (
        (plant(360, 1), 1),
        (plant(360, 0.15), 1),
        (plant(504, 0.9), 0.72),
        (plant(504, 0.9), 0),
        (plant(2688), 0.9),
    ):
        picked.clear()
        seated.clear()
        assert_margin(picture(p, m))
        pigment = render._parch(render._bloom_color(s.genome_from_seed(p.seed)), m)
        assert sorted(picked) == [
            (i, pigment, light.emission(m) * p.stats.bloom_intensity**0.5)
            for i in p.active_tips
            if s.is_blooming(p, m) and random.Random(f"bloom:{i}").random() < p.stats.bloom_intensity
        ]
        assert sorted(seated) == [
            i for i in p.active_tips if s.has_seeded(p) and random.Random(f"seed:{i}").random() <= 0.55
        ]
        if p.step_count == 360:
            assert len(picked) == (14 if p.stats.bloom_intensity == 1 else 2)
        if p.step_count == 504:
            assert len(seated) > 0 and bool(picked) == bool(m)


def test_painter_keys_are_total_even_for_shared_coordinates_and_local_ids():
    p = plant(2688)
    assert p.epiphyte
    both, marks = scene(p, 0.9, True)
    _, again = scene(s.deserialize(s.serialize(p)), 0.9, True)
    assert [m.key() for m in marks] == [m.key() for m in again]
    assert all(a.key() < b.key() for a, b in pairwise(marks))
    assert all(a.depth == b.depth for a, b in zip(marks, again, strict=True))
    assert {m.layer.body.passenger for m in marks if isinstance(m.shape, leaves.Blade)} == {False, True}
    assert both[0].at(p.epiphyte.host_node_id) == both[1].at(0)
    for mark in marks:
        if isinstance(mark.shape, leaves.Blade):
            assert mark.layer.body.plant.nodes[mark.node].state is s.NodeState.TIP


def test_a_living_passenger_remains_itself_on_an_entirely_dead_host():
    # A legacy-shaped edge case, not a claim about a typical life.
    p = plant(96)
    p = replace(
        p,
        nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in p.nodes),
        active_tips=(),
        epiphyte=s.Epiphyte(15, s.germinate(s._epiphyte_seed(p.seed))),
    )
    s.validate(p)
    _, marks = scene(p)
    assert s.is_dead(p) and not s.is_dead(p.epiphyte.structure)
    blades = [m for m in marks if isinstance(m.shape, leaves.Blade)]
    assert blades and all(m.layer.body.passenger and m.node == 0 for m in blades)
    assert picture(p).tobytes() != picture(replace(p, epiphyte=None)).tobytes()


def test_no_mutation_even_on_a_large_body_with_a_passenger():
    p = plant(2688)
    assert p.epiphyte
    before = json.dumps(s.serialize(p))
    old = s.deserialize(json.loads(before))
    g = s.genome_from_seed(p.seed)
    a = picture(p, 0.79, 1, True)
    assert s.genome_from_seed(p.seed) == g
    assert s.validate(p) is None
    assert p == old and json.dumps(s.serialize(p)) == before
    assert picture(old, 0.79, 1, True).tobytes() == a.tobytes()


def test_a_single_dead_node_and_a_folded_chain_have_a_visible_cross_section():
    (root,) = s.germinate(1).nodes
    dead = s.Structure((replace(root, state=s.NodeState.DEAD),), 1, 1)
    s.validate(dead)
    assert_margin(picture(dead, 0))
    extreme = sys.float_info.max
    pts = [(0, 0), (0, 0), (extreme, extreme), (-extreme, extreme), (0, 0), (1e-310, 0)]
    nodes = tuple(
        replace(
            root,
            id=i,
            parent_id=i - 1 if i else None,
            x=x,
            y=y,
            angle=extreme,
            state=s.NodeState.TIP if i == len(pts) - 1 else s.NodeState.WOODY,
        )
        for i, (x, y) in enumerate(pts)
    )
    p = s.Structure(nodes, 1, 1, active_tips=(len(pts) - 1,))
    s.validate(p)
    assert_margin(picture(p, 1, 1, True))
    assert_margin(picture(replace(p, nodes=tuple(replace(n, x=0, y=0) for n in nodes)), 1, 1, True))


def test_an_old_organism_keeps_its_topology_with_bounded_projected_work():
    p = plant(17520)
    assert len(p.nodes) == 71472 and len(p.epiphyte.structure.nodes) == 8260
    layers, marks = scene(p, 0.7)
    for layer in layers:
        arms = [m.shape for m in marks if m.layer is layer and isinstance(m.shape, anatomy.Arm)]
        anchors = {i for arm in arms for i in arm.ids}
        assert len(anchors) < len(layer.body.plant.nodes) // 3
        assert all(i in anchors for i, keep in enumerate(layer.body.protected) if keep)
        assert set(layer.body.plant.active_tips) < anchors
    assert_margin(picture(p, 0.7, 1, True))


def test_worker_yields_are_outside_the_image_contract(monkeypatch):
    # The worker may hand off the GIL between chunks of geometry, without
    # taking a temporal sample or inserting a new image input.
    p = plant(360)
    assert len(p.nodes) > anatomy.CHUNK
    observed = []
    monkeypatch.setattr(portrait, "share_worker", lambda: observed.append(None))
    paused = picture(p, 0.77, 0.94, True)
    assert len(observed) >= 5
    monkeypatch.setattr(portrait, "share_worker", None)
    plain = picture(p, 0.77, 0.94, True)
    assert plain.tobytes() == paused.tobytes()


def test_packed_local_palette_is_exact_including_faint_alpha():
    # The alpha belongs to the relief sample even if adjacent colours match.
    colours = [(i, 255 - i, i // 7) for i in range(256)]
    alpha = [min(243, 7 * i) for i in range(256)]
    field = Image.frombytes("L", (16, 16), bytes(range(256)))
    packed = material.pigment(colours, alpha, 0.79)
    rgba = material.tint(field, packed)
    assert rgba.mode == "RGBA"
    assert list(rgba.get_flattened_data()) == [
        (*[round(0.79 * c) for c in dye], a) for dye, a in zip(colours, alpha, strict=True)
    ]


def test_tight_leaf_patches_keep_every_visible_sample(monkeypatch):
    p = plant(96)
    (layer,), _ = scene(p)
    fan = [leaves.blade(layer, p.active_tips[0], k, 1, 0) for k in range(len(leaves.FAN))]

    def painted():
        canvas = composition.Canvas(Image.new("RGB", (380, 380), (37, 51, 79)))
        for role in (False, True):
            ink = composition.pigments(light.field(replace(layer.body, passenger=role), 0.66))
            fields = foliage.membranes(layer.body.genome.bloom_hue, 0.66, role)
            assert all(table[3] == 0 for table in fields)  # index zero has zero alpha
            for blade in fan:
                foliage.paint_leaf(
                    canvas, replace(blade, origin=(95.75, 96.125)), fields, ink, p.active_tips[0]
                )
        return canvas.surface.tobytes(), canvas.visible.tobytes()

    tight = painted()
    monkeypatch.setattr(Image.Image, "getbbox", lambda im: (0, 0, im.width, im.height))
    assert painted() == tight
