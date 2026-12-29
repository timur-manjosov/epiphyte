"""What is inherited, what may vary, and what the body can truthfully say."""

from dataclasses import FrozenInstanceError, asdict, fields
from itertools import product

import pytest

import structure as s
import voice


def genome_seed(values):
    """Build controls from the existing nine independent seven-bit alleles."""
    return sum(value << (7 * i) for i, value in enumerate(values))


def test_exact_signature_for_every_single_gene_and_the_512_extremes():
    assert voice.VERSION == "vesper-voice/1"
    seen = set()
    for genes in product((0, 127), repeat=9):
        seed = genome_seed(genes)
        before = s.genome_from_seed(seed)
        sig = voice.signature(seed)
        assert s.genome_from_seed(seed) == before
        assert sig == voice.signature(seed)
        assert sig.motif.name == ("LIGHT" if not genes[8] else "QUIET")
        assert sig.cadence.name == ("BRIEF" if not genes[3] else "FLOWING")
        assert sig.register.name == ("FORM" if not genes[0] else "TIME")
        seen.add(sig)
    assert len(seen) == 8

    for column in range(9):
        for value in range(128):
            genes = [74] * 9
            genes[column] = value
            sig = voice.signature(genome_seed(genes))
            hue = genes[8]
            assert sig.motif.name == ("LIGHT" if hue <= 42 else "WATER" if hue <= 84 else "QUIET")
            assert sig.cadence.name == ("BRIEF" if genes[3] < 64 else "FLOWING")
            assert sig.register.name == ("FORM" if genes[0] < 64 else "TIME")

    for hue, spacing, angle in product((33, 75, 96), (63, 64), (63, 64)):
        seen.add(voice.signature(genome_seed((angle, 3, 5, spacing, 4, 6, 8, 9, hue))))
    assert len(seen) == len(voice.Motif) * len(voice.Cadence) * len(voice.Register) == 12
    with pytest.raises(FrozenInstanceError):
        sig.motif = voice.Motif.WATER


def test_a_real_mutation_can_change_only_its_own_primary_trait():
    allowed = {"branch_angle": "register", "internode_length": "cadence", "bloom_hue": "motif"}
    witnessed = set()
    for i in range(512):
        seed = i * 0x6A21_07B6_0308_F879 % (1 << 63)
        child = s.mutate(seed)
        g1, g2 = (asdict(s.genome_from_seed(n)) for n in (seed, child))
        (gene,) = [k for k in g1 if g1[k] != g2[k]]
        p, q = (asdict(voice.signature(n)) for n in (seed, child))
        changed = {k for k in p if p[k] != q[k]}
        assert changed <= {allowed.get(gene)}
        witnessed.add((gene, bool(changed)))
    assert witnessed == {(f.name, False) for f in fields(s.Genome)} | {(k, True) for k in allowed}
