"""The cross-section speaks once for this record and leaves the rest of Vesper intact."""

import re
from itertools import pairwise, product
from math import factorial
from random import Random

import pytest

import presentation
import structure as s
import voice


def test_a_single_observed_year_never_accuses_instructs_or_invents():
    # The selector has no scar, care, width, absolute date or current-organ input.
    for text in voice._RINGS + voice._RING_TITLES:
        assert not re.search(
            r"\b(you|your|anyone|they|them|done|flatter|blame|years|lines|thin|thick|"
            r"scar\w*|drought|well|cost|grey|silver|flower\w*|seed\w*|guest|bloom\w*)\b",
            text,
            re.I,
        ), text
        assert not re.search(r"^(🌳 )?(read|look|count|see|give|bring)\b", text, re.I)
        assert not re.search(r"[!?]|\d", text)


def test_the_annual_choice_has_its_own_edition_and_inherits_all_three_traits(monkeypatch):
    assert voice.VERSION == "vesper-voice/1"
    assert voice.ANNUAL_VERSION == "ring-voice/2"
    seed = 42
    traits = list(product(voice.Motif, voice.Cadence, voice.Register))
    lines, headings = {}, {}
    for motif, cadence, register in traits:
        chosen = voice.Signature(motif, cadence, register)
        monkeypatch.setattr(voice, "signature", lambda seed, fixed=chosen: fixed)
        samples = tuple(voice.ring_passage(seed, i) for i in range(1, 41))
        titles = tuple(voice.ring_title(seed, i) for i in range(1, 41))
        assert lines.setdefault((motif, cadence), samples) == samples
        assert headings.setdefault(register, titles) == titles
        assert len(set(titles)) >= 3 and len(set(samples)) >= 3
        assert all((len(line.split()) <= 8) == (cadence is voice.Cadence.BRIEF) for line in samples)
    for families, pool in ((lines, voice._RINGS), (headings, voice._RING_TITLES)):
        assert set(pool) == set().union(*families.values())
        assert sum(len(set(family)) for family in families.values()) == len(pool)


@pytest.mark.parametrize(("pick", "size", "families"), ((voice.ring_title, 4, 2), (voice.ring_passage, 3, 6)))
def test_annual_lines_range_over_the_whole_family_without_echoes(pick, size, families):
    orders = set()
    rng = Random(170)
    for _ in range(160):
        seed = rng.getrandbits(63)
        readings = [pick(seed, n) for n in range(1, 97)]
        assert all(left != right for left, right in pairwise(readings))
        family = set(readings)
        assert len(family) == size
        for start in range(0, len(readings), size):
            block = readings[start : start + size]
            assert set(block) == family
            orders.add(tuple(block))
        # A late record can be read in isolation even after a restart.
        assert [pick(seed, n) for n in range(96, 0, -1)] == readings[::-1]
    assert len(orders) == families * factorial(size)


def test_annual_version_does_not_change_biography_or_live_lines(monkeypatch):
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, 25)
    state = voice.read_state(p, 1)
    ordinary = presentation.compose(p, 1, 3600)
    greeting = voice.germination_greeting(p.seed)
    years = tuple(voice.ring_passage(42, n) for n in range(1, 41))
    monkeypatch.setattr(voice, "ANNUAL_VERSION", "an independent edition")
    assert tuple(voice.ring_passage(42, n) for n in range(1, 41)) != years
    assert greeting == voice.germination_greeting(p.seed)
    assert ordinary == presentation.compose(p, 1, 3600)
    assert state == voice.read_state(p, 1)


@pytest.mark.parametrize("marks", [(False,), (True,), (True, False), (True, True), (False, False, False)])
def test_ring_alt_names_only_observed_wood_and_real_scars(marks):
    rings = tuple(s.Ring(2000 + i * 2, 0.1, scar) for i, scar in enumerate(marks))
    alt = presentation.alt_text(s.germinate(2), 0.99, rings)
    assert "recorded year" in alt and "each finished year" not in alt
    assert ("silver" in alt.lower()) is any(marks)
    assert ("jade" in alt.lower()) is (not all(marks))
    assert ("drought" in alt.lower()) is any(marks)
    assert "1 years" not in alt and "one of them" not in alt and "1 rings" not in alt
    assert ("oldest" in alt.lower()) is (len(marks) > 1)
    assert "average vitality" in alt and "darker" in alt.lower()
    assert ("wider" in alt.lower()) is (len(marks) > 1)
    assert alt.endswith(".") and len(alt) <= presentation.ALT_TEXT_LIMIT


def test_no_annual_text_describes_an_empty_record():
    with pytest.raises(ValueError, match="recorded year"):
        presentation.annual_alt(())


def test_long_section_warning_is_a_separate_sentence():
    rings = tuple(s.Ring(i, 0.4, i % 2 == 0) for i in range(1, 9999))
    for count in (40, 41, len(rings)):
        text = presentation.annual_alt(rings[:count])
        assert text.endswith(".") and len(text) <= presentation.ALT_TEXT_LIMIT
        sentences = text[:-1].split(". ")
        assert all("." not in sentence for sentence in sentences)
        assert ("Very narrow bands may blend together" in sentences) is (count > 40)


def test_the_scar_field_never_overruns_even_for_centuries_of_nonconsecutive_years():
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 1.0, 25)
    rings = tuple(s.Ring(i, 0.4, i % 2 == 0) for i in range(1, 9999))
    for panel in (presentation.compose, presentation.compose_instruments):
        table = {field.name: field.value for field in panel(p, 0.55, 3600, rings).fields}
        assert table["Rings"] == "9998 years"
        assert len(table["Scar rings"]) <= 1024
        assert table["Scar rings"] == "4999 years · first 2 · latest 9998"
    assert presentation._scar_rings_field(rings[:6]).value == "2 · 4 · 6"
    assert presentation._scar_rings_field(rings[:1]).value == "none"
