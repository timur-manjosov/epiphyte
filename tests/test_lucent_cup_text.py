"""A selected flower need not expose its nectar through the overlapping leaves."""

import history
import presentation
import structure as s
from jadeweave import leaves
from vesper import motion


def test_a_hidden_cup_is_named_without_promising_visible_light():
    seed = 0x00FF_FFF8_001F_C07F
    g = s.genome_from_seed(seed)
    rates = 0.45, 0.45, 0.0, 1.0
    initial = s.grow(s.germinate(seed), g, 0.12, 3, *rates)
    before = s.grow(initial, g, 0.88, 335, *rates)
    p = s.grow(before, g, 0.88, 1, *rates)
    assert history.transitions(before, p, 0) == ["flowering"]
    assert [i for i in p.active_tips if leaves.flower(p, 0.88, i)] == [2250]
    assert motion.prepare(p, 0.88, 0.0, False, 1, "flowering") is None
    alt = presentation.alt_text(p, 0.88)
    assert alt.endswith("The plant bears one flower.")
    assert "glow" not in alt and "centre" not in alt
    assert "flower" not in presentation.alt_text(before, 0.88)


def test_an_emitting_group_is_described_without_claiming_unobscured_centres():
    seed = 0x5A5A1234ABCD0F0F
    p = s.grow(s.germinate(seed), s.genome_from_seed(seed), 0.7, 504, 0.8, 0.5, 0.9)
    assert sum(leaves.flower(p, 0.72, i) for i in p.active_tips) == 9
    alt = presentation.alt_text(p, 0.72)
    assert "The plant bears flowers." in alt and "glowing centres" not in alt
    assert "seed heads" in alt
    exposure = motion.prepare(p, 0.72, 0, False, 1, "flowering")
    assert exposure is not None and exposure.heart.getbbox()
