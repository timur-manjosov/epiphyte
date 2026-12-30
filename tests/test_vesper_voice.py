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


def families():
    """Semantic layout independent of the runtime selector."""
    for pool in voice._TITLES.values():
        yield pool, "title", 2
    for pool in voice._MOODS.values():
        yield pool, "mood", 6
    for pool in voice._CHAPTERS.values():
        yield pool, "chapter", 4
    yield voice._BLOOM_MODEST, "bloom", 4
    yield voice._BLOOM_VIVID, "bloom", 4
    yield voice._SEEDED, "seed", 4
    yield voice._HOSTING, "epiphyte", 4
    yield voice._GERMINATION, "germination", 6


def units(text):
    return len(text.encode("utf-16-le")) // 2


def test_every_family_is_disjoint_compact_first_person_and_one_complete_breath():
    import re

    forbidden = {
        "you",
        "yours",
        "your",
        "reward",
        "rewarded",
        "win",
        "won",
        "earn",
        "earned",
        "unlock",
        "abandon",
        "abandoned",
        "neglected",
        "return",
        "back",
        "come",
        "never",
        "always",
        "soon",
        "tomorrow",
        "please",
        "give",
        "look",
        "press",
        "alone",
        "forgotten",
        "nobody",
        "failure",
        "sorry",
        "crowd",
        "speak",
        "guild",
        "people",
        "hands",
        "messages",
        "typing",
        "everyone",
        "roommates",
    }
    spoken = set()
    for pool, category, groups in families():
        width, rest = divmod(len(pool), groups)
        assert not rest and width >= 2
        for position, line in enumerate(pool):
            assert line.strip() == line and "  " not in line
            assert not re.search(r"[\d@#!?:;\n*_%<>{}]", line), line
            vocabulary = set(re.findall(r"[a-z]+", line.lower()))
            assert not vocabulary & forbidden, line
            assert line not in spoken, line
            spoken.add(line)
            if category == "title":
                assert 1 <= len(line.split()) - 1 <= 7 and units(line) <= 48
                continue
            assert {"i", "me", "my", "mine"} & vocabulary, line
            assert line.count(".") == 1 and line.endswith(".") and units(line) <= 96, line
            words = len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", line))
            if (position // width) % 2:
                assert 9 <= words <= 17, line
            else:
                assert 3 <= words <= 8, line


def test_siblings_in_one_spoken_family_are_more_than_the_same_opening_with_new_endings():
    import re

    for pool, category, groups in families():
        if category == "title":
            continue
        width = len(pool) // groups
        for start in range(0, len(pool), width):
            siblings = pool[start : start + width]
            leads = [re.findall(r"[a-z']+", line.lower())[:4] for line in siblings]
            assert len(set(map(tuple, leads))) == width, siblings


def test_every_corner_and_interior_profile_can_only_pick_from_its_own_subfamily():
    from voice import Chapter, Mood, VoiceState

    seen = set()
    for genes in product((0, 127), repeat=9):
        for hue in (genes[-1], 61):
            seed = genome_seed((*genes[:-1], hue))
            profile = voice.signature(seed)
            seen.add(profile)
            state = VoiceState(seed, Mood.STEADY, Chapter.ANCIENT, 1, True, True, True, True)
            # Derive membership directly from the component alleles.
            r = int(genes[0] > 63)
            b = int(genes[3] > 63)
            m = int(hue >= 43) + int(hue >= 85)
            for pool, category, n in families():
                group = {2: r, 4: 2 * r + b, 6: 2 * m + b}[n]
                width = len(pool) // n
                expected = pool[width * group : width * (group + 1)]
                assert voice._family(pool, profile, category) == expected
                if category == "germination":
                    assert voice.germination_greeting(seed) in expected
                else:
                    assert voice._pick(pool, state, category) in expected
            assert voice.title(state) in voice._TITLES[state.mood]
            assert voice.passage(state) == " ".join(
                (
                    voice._pick(voice._MOODS[state.mood], state, "mood"),
                    voice._pick(voice._CHAPTERS[state.chapter], state, "chapter"),
                )
            )
            assert voice.milestone_lines(state) == [
                voice._pick(voice._BLOOM_VIVID, state, "bloom"),
                voice._pick(voice._SEEDED, state, "seed"),
                voice._pick(voice._HOSTING, state, "epiphyte"),
            ]
    assert len(seen) == 12
    with pytest.raises(ValueError):
        voice._family(voice._GERMINATION[:-1], profile, "germination")
    with pytest.raises(ValueError):
        voice._family(voice._GERMINATION, profile, "unknown")


def test_one_genome_read_per_utterance_and_no_cache_across_states(monkeypatch):
    from dataclasses import replace
    from unittest.mock import Mock, call

    def say(state):
        return voice.title(state), voice.passage(state), voice.milestone_lines(state)

    seed = 42
    other = (1 << 63) - 1
    state = voice.VoiceState(seed, voice.Mood.LUSH, voice.Chapter.ANCIENT, 2, True, True, True, False)
    original = asdict(state)
    control = say(replace(state, seed=other))
    read = Mock(wraps=voice.signature)
    monkeypatch.setattr(voice, "signature", read)
    first = say(state)
    assert first != control and len(first[2]) == 3
    read.assert_called_once_with(seed)
    assert asdict(state) == original and state == replace(state)
    assert say(replace(state, seed=other)) == control
    assert say(replace(state)) == first
    assert read.call_args_list == [call(seed), call(other), call(seed)]


def test_a_branch_can_add_variants_without_perturbing_any_other_domain(monkeypatch):
    from voice import Chapter, Mood, VoiceState

    state = VoiceState(786, Mood.LUSH, Chapter.ANCIENT, 3, True, True, True, False)

    def words():
        return (
            voice.title(state),
            voice.passage(state),
            voice.germination_greeting(state.seed),
            voice.milestone_lines(state),
            voice.ring_title(state.seed, 7),
            voice.ring_passage(state.seed, 7),
        )

    title, passage, greeting, milestones, ring_title, ring_passage = words()
    changed = tuple("🌰 Extra " + str(i) for i in range(len(voice._SEEDED) + 4))
    monkeypatch.setattr(voice, "_SEEDED", changed)
    new = words()
    assert new[:3] == (title, passage, greeting)
    assert new[3][1] in changed
    assert new[3][::2] == milestones[::2]
    assert new[4:] == (ring_title, ring_passage)
    monkeypatch.setattr(voice, "VERSION", "separate test edition")
    assert words() != new
    assert words()[4:] == new[4:]


def test_coarse_state_does_not_invent_organs_or_reroll_between_actual_tip_changes():
    import presentation
    from jadeweave import leaves

    g = s.genome_from_seed(0)
    bare = s.grow(s.germinate(0), g, 1, s.BLOOM_HEALTHY_STEPS)
    opened = s.grow(bare, g, 1, 1)
    assert voice.read_state(bare, 1) == voice.read_state(opened, 1)
    assert not any(leaves.flower(bare, 1, j) for j in bare.active_tips)
    assert any(leaves.flower(opened, 1, j) for j in opened.active_tips)
    absent, present = (presentation.compose(plant, 1, 3600) for plant in (bare, opened))
    assert "🌸" not in absent.body
    assert "🌸" in present.body
    assert present.body.split("\n\n")[0] == absent.body
    assert present.title == absent.title
    assert present.event == absent.event == presentation.LifeEvent.BLOOM


def test_motifs_are_legible_and_no_condition_spends_evidence_it_does_not_have():
    import re

    # Restrict the vocabulary with which the individual describes its
    # condition. It must still be true of a dry germ or leafless stem.
    images = (
        "light|glow|shadow|sheen|shade|bright|glint|silver",
        "water|pool|reflection|drink|thirst|trickle|damp|flow|sip",
        "quiet|still|silen|sound|hush",
    )
    for pool in (*voice._MOODS.values(), voice._GERMINATION):
        for i, line in enumerate(pool):
            assert re.search(images[i * 3 // len(pool)], line, re.I), line
    for mood, pool in voice._MOODS.items():
        text = " ".join((*pool, *voice._TITLES[mood])).lower()
        assert not re.search(
            r"\b(branch\w*|limb\w*|cro[wp]\w*|leaf|leaves|tip\w*|scar(?:s|red|ring)?|bloom\w*|"
            r"petals?|flowers?|guests?|epiphyte|buds?|fruit|seeds?|roots?)\b",
            text,
        )
        if mood in (voice.Mood.SEEDLING, voice.Mood.REBORN):
            assert not re.search(r"\b(full|wet|green|open\w*|hydrated|growing|drinking)\b", text)
        if mood in (voice.Mood.DRY, voice.Mood.WITHERED, voice.Mood.PARCHED):
            assert not re.search(r"\b(full|thriving|died|dying|dead|darker|plenty)\b", text)
        if mood == voice.Mood.DEAD:
            assert not re.search(r"\b(will|again|reviv\w*|heal\w*|new|reborn|tomorrow)\b", text)
    for pool in voice._CHAPTERS.values():
        for i, sentence in enumerate(pool):
            assert not re.search(
                r"\b(dry|dead|leaves|buds?|crowns?|scar(?:s|red|ring)?|wet|drought|thirst\w*|water\w*|"
                r"flowers?|bloom\w*|epiphyte|years?|weeks?|months?|voice\w*)\b",
                sentence,
                re.I,
            ), sentence
            if i >= len(pool) // 2:
                assert re.search(
                    r"time|histor|early|earliest|begin|began|old|growth|first|past|while|life|age|remember"
                    r"|short way from seed",
                    sentence,
                    re.I,
                ), sentence
    for line in voice._SEEDED:
        assert "seed" in line.lower() and not re.search(r"heads?|tomorrow|to its end", line, re.I), line
    for line in voice._HOSTING:
        assert not re.search(r"\b(lives?|grows?|drinks?|living|growing|drinking|young)\b", line, re.I)
    for line in voice._BLOOM_MODEST + voice._BLOOM_VIVID:
        assert not re.search(r"\b(each|every|all|many|most|thick\w*|anyone)\b", line, re.I)


def test_all_reachable_pairings_have_two_sentences_and_a_bounded_paragraph():
    import re

    def phrases(sentence):
        words = re.findall(r"[a-z']+", sentence.lower())
        return set(zip(words, words[1:], words[2:], strict=False))

    longest = 0
    pairings = 0
    for hue, spacing, angle in product((0, 63, 127), (0, 127), (0, 127)):
        profile = voice.signature(genome_seed((angle, 0, 0, spacing, 0, 0, 0, 0, hue)))
        for mood, pool in voice._MOODS.items():
            first = voice._family(pool, profile, "mood")
            headings = voice._family(voice._TITLES[mood], profile, "title")
            if mood in (voice.Mood.SEEDLING, voice.Mood.REBORN, voice.Mood.DEAD):
                assert all(units(x) <= 96 and x.count(".") == 1 for x in first)
                continue
            for body in voice._CHAPTERS.values():
                for a, b in product(first, voice._family(body, profile, "chapter")):
                    paragraph = a + " " + b
                    assert paragraph.count(".") == 2 and a != b
                    assert not (phrases(a) & phrases(b)), paragraph
                    assert units(paragraph) <= 160
                    assert a[0].isupper() and b[0].isupper()
                    for title in headings:
                        plain = title.split(" ", 1)[1].lower().rstrip(".,")
                        if len(plain.split()) > 1:
                            assert not re.search(r"\b" + re.escape(plain) + r"\b", paragraph, re.I)
                    longest = max(longest, units(paragraph))
                    pairings += 1
    assert pairings == 12 * 5 * 6 * 3 * 3
    extras = [
        max(map(units, p)) for p in (voice._BLOOM_MODEST + voice._BLOOM_VIVID, voice._SEEDED, voice._HOSTING)
    ]
    assert max(longest, max(map(units, voice._RINGS))) + 4 + sum(extras) < 400


def test_genuine_milestones_no_tips_and_complete_death():
    import presentation
    from jadeweave import leaves

    germ = s.germinate(42)
    g = s.genome_from_seed(42)

    def verify(plant, amount, mood, icons):
        s.validate(plant)
        durable = s.serialize(plant)
        words = voice.read_state(plant, amount)
        assert words.mood == mood
        real = any(leaves.flower(plant, amount, i) for i in plant.active_tips)
        speak = voice.milestone_lines(words, has_flower=real)
        panel = presentation.compose(plant, amount, 3600)
        assert panel.title == voice.title(words)
        paragraph = voice.passage(words)
        assert panel.body == paragraph + ("\n\n" + "\n".join(speak) if speak else "")
        assert [line[0] for line in speak] == list(icons)
        assert ("🌸" in icons) == real and ("🌰" in icons) == s.has_seeded(plant)
        assert ("🌿" in icons) == (plant.epiphyte is not None)
        assert units(panel.body) < 400 and panel.fields == ()
        assert s.serialize(plant) == durable
        return panel

    plain = verify(germ, 0, voice.Mood.SEEDLING, "")
    old_germ = verify(s.grow(germ, g, 0, 720), 1, voice.Mood.SEEDLING, "")
    assert (plain.title, plain.body) == (old_germ.title, old_germ.body)
    live = s.grow(germ, g, 0.7, 100, breadth=0.8)
    for w, mood in (
        (0, voice.Mood.PARCHED),
        (0.08, voice.Mood.WITHERED),
        (0.15, voice.Mood.DRY),
        (0.4, voice.Mood.STEADY),
        (0.75, voice.Mood.LUSH),
    ):
        verify(live, w, mood, "")
    scar = s.grow(live, g, 0, 6)
    assert not scar.active_tips and not s.is_dead(scar)
    verify(scar, 1, voice.Mood.LUSH, "")
    dead = s.grow(live, g, 0, 250)
    verify(dead, 1, voice.Mood.DEAD, "")
    verify(s.germinate_successor(dead), 0, voice.Mood.REBORN, "")

    flower = s.grow(germ, g, 1, 336, reaction_warmth=0.82)
    assert voice.read_state(flower, 1).vivid_bloom
    assert not any(leaves.fruit(flower, i) for i in flower.active_tips)
    verify(flower, 1, voice.Mood.LUSH, "🌸")
    verify(flower, 0.25, voice.Mood.DRY, "🌸")
    verify(flower, 0.24, voice.Mood.DRY, "")
    seed = s.grow(flower, g, 1, 167)
    assert any(leaves.fruit(seed, i) for i in seed.active_tips)
    verify(seed, 1, voice.Mood.LUSH, "🌸🌰")
    verify(seed, 0.1, voice.Mood.WITHERED, "🌰")
    host = s.grow(seed, g, 1, 2180 - 503)
    verify(host, 0.5, voice.Mood.STEADY, "🌰🌿")
    bare = s.grow(host, g, 0, 25)
    assert not bare.active_tips and s.is_dead(bare.epiphyte.structure)
    assert not any(leaves.fruit(bare, i) for i in bare.active_tips)
    verify(bare, 0.9, voice.Mood.LUSH, "🌰🌿")


def test_a_guest_can_outgrow_the_host_without_changing_the_fact_of_settlement():
    import presentation

    seed = 0
    g = s.genome_from_seed(seed)
    hosted = s.grow(s.germinate(seed), g, 0.6, s.EPIPHYTE_MIN_AGE)
    assert hosted.epiphyte and s.is_germ(hosted.epiphyte.structure)
    assert "second, smaller plant" in presentation.alt_text(hosted, 0.6)
    still = s.grow(hosted, g, 0.0, 3)
    assert not still.active_tips and not s.is_dead(still)
    assert s.is_germ(still.epiphyte.structure)
    for hours in (6_000, 12_000):
        body = s.grow(still, g, 1.0, hours)
        s.validate(body)
        guest = body.epiphyte.structure
        assert body.nodes == still.nodes and guest.active_tips
        assert len(guest.nodes) >= s.EPIPHYTE_MIN_NODES
        assert (len(guest.nodes) > len(body.nodes)) == (hours == 12_000)
        assert "A second plant clings to it." in presentation.alt_text(body, 1.0)
        assert "smaller" not in presentation.compose(body, 1.0, 3600).body
    # The voice only knows hosting. It cannot safely compare these two bodies.
    assert all("smaller" not in line for line in voice._HOSTING)


def test_utf8_survives_two_unrelated_interpreters_salts_timezones_and_call_orders():
    import subprocess
    import sys
    from pathlib import Path

    program = """
import os,random,sys,time
random.seed(os.environ["PYTHONHASHSEED"])
import voice
from voice import Mood, Chapter, VoiceState
assert not any(m in sys.modules for m in ("PIL", "discord", "sqlite3", "storage"))
prior = random.getstate()
def forbidden(*args):
    raise AssertionError("implicit time")
time.time=time.time_ns=time.monotonic=time.perf_counter=forbidden
out = {}
for i in [int(c) for c in os.environ['ORDER']]:
    seed = [0,42,0x5a5a1234abcd0f0f,2**63-1][i]
    state = VoiceState(seed,Mood.LUSH,Chapter.ANCIENT,2,True,True,True,bool(i%2))
    words = [voice.VERSION, str(voice.signature(seed)), voice.germination_greeting(seed),
             voice.title(state),voice.passage(state),*voice.milestone_lines(state),
             voice.ring_title(seed,4),voice.ring_passage(seed,4)]
    out[i] = '\\n'.join(words)
assert random.getstate() == prior
sys.stdout.buffer.write('\\n'.join(out[i] for i in sorted(out)).encode("utf-8"))
"""
    results = [
        subprocess.check_output(
            [sys.executable, "-c", program],
            cwd=Path(__file__).resolve().parents[1],
            env={"PYTHONHASHSEED": key, "TZ": tz, "ORDER": ordering, "LC_ALL": "C"},
        )
        for key, tz, ordering in (("45", "UTC-11", "3012"), ("78165", "UTC+9", "2103"))
    ]
    assert results[0] == results[1]
    result = results[0].decode("utf-8")
    assert result.count(voice.VERSION) == 4
    for mark in ("🌱", "🌿", "🌸", "🌰", "🌳"):
        assert mark in result


def test_annual_retrospective_and_new_seed_note_agree_on_who_keeps_the_memory():
    import presentation

    seed = 0x2300_03A0_0ADB_004D
    n = s.RING_MIN_TICKS
    p = s.grow(s.germinate(seed), s.genome_from_seed(seed), 1.0, n + 1)
    assert s.has_seeded(p) and s.dead_node_count(p) == 0
    rings = s.rings([s.YearRecord(2040, n, float(n), 0), s.YearRecord(2041, 1, 1.0, 0)], 2041)
    assert len(rings) == 1
    ordinary = presentation.compose(p, 1.0, 3600)
    yearly = presentation.compose(p, 1.0, 3600, rings)
    assert yearly.event is presentation.LifeEvent.RINGS
    history, extras = yearly.body.split("\n\n")
    assert history == voice.ring_passage(seed, 1)
    assert history == "A fine thread of light runs along the outer edge of my wood."
    assert "🌰" in extras and ordinary.body.endswith(extras)
    assert "I remember" not in extras
