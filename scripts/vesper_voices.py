"""Reproduce the literary review. All observations and lineages are synthetic.

python scripts/vesper_voices.py NEW_DIRECTORY
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import fields
from pathlib import Path
from typing import NotRequired, TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jadeweave_study import SEEDS, STANDARD, Life, start

import presentation
import structure as s
import voice
from jadeweave import leaves

# Fixed individuals. Four combinations of cadence and register per image.
INDIVIDUALS = (
    42,
    SEEDS[15],
    0x21C9_34FF_DBBA_83AA,
    SEEDS[3],
    SEEDS[10],
    SEEDS[4],
    SEEDS[18],
    SEEDS[14],
    SEEDS[7],
    SEEDS[8],
    STANDARD,
    2**63 - 1,
)

# One observed mutation per field plus within-band changes on the three axes.
PARENTS = (
    0x3E63_1722_091A_E96B,
    SEEDS[4],
    SEEDS[0],
    0x1786_85B5_E234_70A5,
    42,
    STANDARD,
    0x21C9_34FF_DBBA_83AA,
    SEEDS[9],
    SEEDS[5],
    SEEDS[8],
    SEEDS[11],
    SEEDS[25],
)

AXES = ("motif", "cadence", "register")


class Reading(TypedDict):
    """The eight literary inputs (seed in the enclosing record) plus evidence and outputs."""

    source: str
    step: int
    generation: int
    nodes: int
    dead: int
    tips: int
    water: float
    mood: str
    chapter: str
    blooming: bool
    vivid_bloom: bool
    flowers: int
    seeded: bool
    heads: int
    hosting: bool
    title: str
    passage: str
    milestones: list[str]


class Speaker(TypedDict):
    """One exact seed, three scaled biological coordinates and their literary image."""

    seed: str
    coordinates: list[float]
    traits: list[str]
    greeting: str | None
    reading: Reading


class Pair(TypedDict):
    """A comparison with both origin and mutation evidence."""

    synthetic_edit: bool
    gene: str
    alleles: list[int]
    changed: list[str]
    before: Speaker
    after: Speaker
    dead: NotRequired[Reading]
    newborn: NotRequired[Reading]


def _read(life: Life, water: float) -> Reading:
    p = life.plant
    s.validate(p)
    state = voice.read_state(p, water)
    flowers = sum(leaves.flower(p, water, i) for i in p.active_tips)
    passage = voice.passage(state)
    milestones = voice.milestone_lines(state, has_flower=bool(flowers))
    printed = presentation.compose(p, water, 3600)
    assert printed.body == passage + ("\n\n" + "\n".join(milestones) if milestones else "")
    assert printed.title == voice.title(state)
    return Reading(
        source=life.source,
        step=p.step_count,
        generation=state.generation,
        nodes=len(p.nodes),
        dead=s.dead_node_count(p),
        tips=len(p.active_tips),
        water=water,
        mood=state.mood.value,
        chapter=state.chapter.value,
        blooming=state.blooming,
        vivid_bloom=state.vivid_bloom,
        flowers=flowers,
        seeded=state.seeded,
        heads=sum(leaves.fruit(p, i) for i in p.active_tips),
        hosting=state.hosting,
        title=printed.title,
        passage=passage,
        milestones=milestones,
    )


def middle(life: Life) -> Life:
    """Hold the input history, size class and later display reading fixed."""
    return life.advance(65, 1.0, 0.5, 0.5, 0.75)


def _speaker(life: Life) -> Speaker:
    seed = life.plant.seed
    g, v = s.genome_from_seed(seed), voice.signature(seed)
    line = _read(life, 0.48)
    assert (line["chapter"], line["mood"]) == ("established", "steady")
    return Speaker(
        seed=f"{seed:016x}",
        coordinates=[g.bloom_hue, g.internode_length, g.branch_angle],
        traits=[v.motif.name.lower(), v.cadence.name.lower(), v.register.name.lower()],
        greeting=voice.germination_greeting(seed) if life.plant.generation == 1 else None,
        reading=line,
    )


def observations(seed: int) -> dict[str, Reading]:
    """Real growth. Split water, scarring and death are independent branches of a study."""
    origin = start(seed)

    def crossing(nodes: int) -> Life:
        for step in range(1, 65):
            plant = origin.advance(step, 1.0, 0.5, 0.5, 0.75)
            if len(plant.plant.nodes) >= nodes:
                return plant
        raise ValueError(f"{seed} did not reach {nodes} nodes before the comparison")

    first, sprout, young = crossing(2), crossing(8), crossing(40)
    mid = middle(origin)
    mature = mid.advance(96, 1.0, 0.5, 0.5, 0.75)
    old = mature.advance(174, 1.0, 0.5, 0.5, 0.75)
    vivid = old.advance(1, 1.0, 0.5, 0.5, 0.75)
    modest = old.advance(1, 1.0, 0.5, 0.5, 0.0)
    for _ in range(24):
        if any(leaves.flower(modest.plant, 1.0, i) for i in modest.plant.active_tips):
            break
        modest = modest.advance(1, 1.0, 0.5, 0.5, 0.0)
    seeded = vivid.advance(167, 1.0, 0.5, 0.5, 0.75)
    guest = seeded.advance(1677, 1.0, 0.5, 0.5, 0.75)
    rows = {
        "closed": _read(origin, 0.0),
        "dormant": _read(origin.advance(720, 0.0), 0.0),
        "first": _read(first, 1.0),
        "sprout": _read(sprout, 0.48),
        "young": _read(young, 0.48),
        "steady": _read(mid, 0.48),
        "lush": _read(mid, 1.0),
        "dry": _read(mid, 0.23),
        "withered": _read(mid, 0.12),
        "parched": _read(mid, 0.0),
        "mature": _read(mature, 0.48),
        "old": _read(old, 0.48),
        "modest": _read(modest, 0.95),
        "vivid": _read(vivid, 0.95),
        "seeded": _read(seeded, 0.9),
        "guest": _read(guest, 0.48),
        "scar": _read(mid.advance(1, 0.0), 0.03),
        "bare": _read(mid.advance(16, 0.0), 0.6),
        "dead": _read(mid.advance(200, 0.0), 0.0),
    }
    assert rows["first"]["nodes"] > 1 and rows["modest"]["flowers"] and rows["vivid"]["flowers"]
    assert rows["seeded"]["heads"] and rows["guest"]["hosting"]
    assert rows["scar"]["tips"] > 0 and rows["scar"]["dead"] > 0
    assert rows["bare"]["tips"] == 0 and rows["bare"]["mood"] == "steady"
    assert rows["dead"]["mood"] == "dead"
    return rows


def _pair(parent: Life, child: Life, edit: bool) -> Pair:
    x, y = parent.plant.seed, child.plant.seed
    p, q = _speaker(parent), _speaker(child)
    differences = [i for i in range(9) if ((x ^ y) >> (7 * i)) & 127]
    (i,) = differences
    changes = [k for k, a, b in zip(AXES, p["traits"], q["traits"], strict=True) if a != b]
    assert len(changes) <= 1
    return Pair(
        synthetic_edit=edit,
        gene=fields(s.Genome)[i].name,
        alleles=[(seed >> (7 * i)) & 127 for seed in (x, y)],
        changed=changes,
        before=p,
        after=q,
    )


def successions() -> list[Pair]:
    """Follow actual death, mutation and the successor's own growth."""
    result = []
    for seed in PARENTS:
        parent = middle(start(seed))
        dead = parent.advance(200, 0.0)
        child = dead.successor()
        assert child.plant.seed == s.mutate(seed) and child.plant.parent_seed == seed
        pair = _pair(parent, middle(child), False)
        pair["dead"] = _read(dead, 0.0)
        pair["newborn"] = _read(child, 0.0)
        result.append(pair)
    return result


def controls() -> list[Pair]:
    """Move a single allele to the far side of the midpoint. Both plants are founders."""
    origin = middle(start(STANDARD))
    result = []
    for i in range(9):
        old = (STANDARD >> (i * 7)) & 127
        opposite = 1 if old >= 64 else 126
        seed = STANDARD ^ ((opposite ^ old) << (7 * i))
        result.append(_pair(origin, middle(start(seed)), True))
    return result


def _wording(row: Reading) -> str:
    return f"**{row['title']}**<br>" + "<br>".join((row["passage"], *row["milestones"]))


def _identity(p: Speaker) -> str:
    return f"`{p['seed']}`<br>" + " · ".join(p["traits"])


def _lineage(rows: list[Pair], title: str, guide: str) -> list[str]:
    book = [
        f"## {title}",
        "",
        guide,
        "",
        "All readings below share step 65, the established chapter, the steady mood and water 0.48. "
        "Alleles run from 0 to 127. Only the named trait changed. A dash means all traits survived.",
        "",
        "| Gene and alleles | First voice | Second voice |",
        "| --- | --- | --- |",
    ]
    for pair in rows:
        a, b = pair["alleles"]
        key = f"`{pair['gene']}`<br>{a} → {b}<br>**{', '.join(pair['changed']) or '—'}**"
        one, two = (f"{_identity(p)}<br>{_wording(p['reading'])}" for p in (pair["before"], pair["after"]))
        book.append(f"| {key} | {one} | {two} |")
    return book


def publish(folder: Path) -> None:
    """Write a screen-readable edition and the complete machine-readable manifest."""
    if any((folder / f"voices.{suffix}").exists() for suffix in ("md", "json")):
        raise FileExistsError("Use a fresh destination")
    book = [
        "# Inherited voice",
        "",
        f"`{voice.VERSION}` · [Exact inputs and complete texts](voices.json)",
        "",
        "These are readings of synthetic plants. The profile labels exist only here. "
        "Each passage is printed as spoken. The same milestone lines also accompany the annual "
        "cross-section when these states coincide.",
        "",
        "## Twelve individuals",
        "",
        "Read across for one plant and down for the same condition. The first reading holds body class "
        "and water fixed. The second keeps the very same body and changes only the water. "
        "The third follows growth to real flowering.",
        "",
        "| Seed · image · cadence · register | Steady, 0.48 | Dry, 0.23 | In flower, 0.95 |",
        "| --- | --- | --- | --- |",
    ]
    individuals = []
    chapters = []
    for index, seed in enumerate(INDIVIDUALS):
        speaker = _speaker(middle(start(seed)))
        states = observations(seed)
        assert speaker["reading"] == states["steady"]
        individuals.append({**speaker, "states": states})
        samples = " | ".join(_wording(states[k]) for k in ("steady", "dry", "vivid"))
        book.append(f"| {_identity(speaker)} | {samples} |")
        if index in (0, 7, 9):
            chapters.extend(
                [
                    "",
                    f"### `{seed:016x}` · " + " · ".join(speaker["traits"]),
                    "",
                    "Founder greeting",
                    "",
                    f"> {speaker['greeting']}",
                    "",
                    "| Observation | Step | Nodes | Water | Voice |",
                    "| --- | ---: | ---: | ---: | --- |",
                ]
            )
            for name, row in states.items():
                chapters.append(
                    f"| {name.capitalize()} | {row['step']:,} | {row['nodes']:,} | {row['water']} "
                    f"| {_wording(row)} |"
                )
    pairs, edits = successions(), controls()
    book.extend(
        [
            "",
            "## The same voice in different conditions",
            "",
            "The columns below sample independent growth paths. Dormancy starts at germination. "
            "The drought series branches at step 65. Modest and vivid openings share a body up to step 335. "
            "The seed line records the act of setting seed. The guest line records a second body. "
            "The final three observations follow the earlier, smaller plant into drought.",
            "",
            "The same wording at germination and the first extension is intentional. Both belong "
            "to the seedling chapter. An opening on screen has no power to change the words.",
            *chapters,
            "",
            *_lineage(
                pairs,
                "Twelve actual successions",
                "Each parent grew for 65 steps and then spent 200 steps without water. After complete death, "
                "`germinate_successor` produced a second generation. The final three mutations "
                "move a relevant coordinate within its original band.",
            ),
            "",
            *_lineage(
                edits,
                "Nine single-field controls",
                "These are independent founders. We changed one field in the seed directly "
                "and grew both organisms. These pairs make no genealogical claim.",
            ),
            "",
        ]
    )
    record = dict(
        version=voice.VERSION,
        axes=AXES,
        genes=["bloom_hue", "internode_length", "branch_angle"],
        voices=individuals,
        successions=pairs,
        controls=edits,
    )
    with (folder / "voices.json").open("x", encoding="utf-8") as file:
        json.dump(record, file, ensure_ascii=False, allow_nan=False, indent=2)
        file.write("\n")
    with (folder / "voices.md").open("x", encoding="utf-8") as page:
        page.write("\n".join(book))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    target = parser.parse_args().folder
    target.mkdir(parents=True)
    publish(target)
