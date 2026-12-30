"""Independent measurements of inheritance, framing and Firstlight continuity."""

from __future__ import annotations

import csv
import math
import random
from dataclasses import astuple, fields
from pathlib import Path

import aureole_diagnostics as audit
import lumenflow_diagnostics as legacy
from aureole_book import GAP, HEAD, PAD, Book, sheet
from aureole_witness import deposits
from jadeweave_review import GOLD, IVORY, JADE, MOISTURE, MUTED, Case, Frame, label, resize
from jadeweave_study import SEEDS, start
from PIL import Image

import firstlight
import structure as s
from aureole import halo, scene
from jadeweave import SIZE

_PARENTS = (44, 1, 0, 36, 39, 35, 2, 38, 12)
_TRAITS = tuple(field.name for field in fields(halo.Signature))
_GENES = tuple(field.name for field in fields(s.Genome))
# Fixed 1.5 comparison jig for the foil alone. No body or water is painted.
_STANDARD = scene.Frame(17, 2, (240, 240), 176, 240, 508)


def normal(seed: int, *, foil: int | None = None) -> Image.Image:
    """Hold placement and background fixed. In controls also lock the patina."""
    image = Image.new("RGB", SIZE, "#102738")
    sig = halo.signature(firstlight.identity(seed))
    halo.paint(image, _STANDARD, sig, seed if foil is None else foil)
    return image.crop((0, 0, 480, 480))


def compare(book: Book, a: int, b: int, i: int, *, control: bool) -> dict[str, object]:
    """One seven-bit field, eight unchanged traits. Compare all four sets of rays."""
    assert b == (a ^ (127 << (7 * i)) if control else s.mutate(a))
    left, right = book.signature(a), book.signature(b)
    genomes = [astuple(s.genome_from_seed(seed)) for seed in (a, b)]
    assert [j for j, (u, v) in enumerate(zip(*genomes, strict=True)) if u != v] == [i]
    assert [j for j, name in enumerate(_TRAITS) if left[name] != right[name]] == [i]
    p, q = (halo.signature(firstlight.identity(seed)).contours() for seed in (a, b))
    deltas = [
        _STANDARD.radius * math.dist(u, v)
        for old, new in zip(p, q, strict=True)
        for u, v in zip(old[:-1], new[:-1], strict=True)
    ]
    assert len(deltas) == 4 * 384
    assert (max(deltas) == 0) == (_TRAITS[i] in ("tint", "weight"))
    row: dict[str, object] = dict(
        origin="constructed" if control else "successor",
        seed_a=left["seed_hex"],
        seed_b=right["seed_hex"],
        gene=_GENES[i],
        allele_a=(a >> (i * 7)) & 127,
        allele_b=(b >> (i * 7)) & 127,
        gene_a=genomes[0][i],
        gene_b=genomes[1][i],
        trait=_TRAITS[i],
        trait_a=left[_TRAITS[i]],
        trait_b=right[_TRAITS[i]],
        retained=" ".join(name for name in _TRAITS if name != _TRAITS[i]),
        rms_px=math.sqrt(sum(d * d for d in deltas) / len(deltas)),
        max_px=max(deltas),
        foil_a=left["seed_hex"],
        foil_b=(left if control else right)["seed_hex"],
        nominal_radius=_STANDARD.radius,
    )
    book.lineage.append(row)
    return row


def orbits(book: Book, cases: list[Case]) -> None:
    """Pair a real portrait with its actual signature, at a constant radius."""
    side, width, row = 435, 348, 516
    cell = side + GAP + width
    for part in range(2):
        page = sheet(
            f"An individual orbit     /     {part + 1} of 2",
            "The same seed in each pair. The right view holds the centre and 176 px radius fixed.",
            2 * cell + 36,
            3 * row - 22,
        )
        for j in range(6):
            index = part * 6 + j
            case = cases[index]
            seed = case.life.plant.seed
            frame, trace = book.observe(f"orbit-{index + 1:02d}", case)
            x, y = PAD + (j % 2) * (cell + 36), HEAD + (j // 2) * row
            page.paste(resize(frame.image, width), (x, y))
            gold = normal(seed)
            book.signature(seed)["normalized_rgb_sha256"] = audit.digest(gold)
            page.paste(gold.resize((side, side), Image.Resampling.LANCZOS), (x + width + GAP, y))
            trait = halo.signature(firstlight.identity(seed))
            info = f"{index + 1:02}    {case.subject}    /    {seed:016x}"
            label(page, x, y + side + 10, info, 21, JADE)
            details = (
                f"Fitted radius {trace.subject.frame.radius:.1f} px     /     "
                f"Pitch {trait.gap * 176:.2f} px at 176     /     "
                f"Stroke {trait.weight:.2f} px     /     Tint {trait.tint:.2f}"
            )
            label(page, x, y + side + 39, details, 17, MUTED, cell)
        book.save(f"orbits-{part + 1}.jpg", page)


def families(book: Book) -> None:
    """Simulate dieback and succession for one parent per gene, then isolate that gene."""
    controls = sheet(
        "Isolating a single field",
        "Constructed controls. Right complements one field. Centre, radius and foil match.",
        3 * 590 - 28,
        3 * 366 - 16,
    )
    for part in range(3):
        page = sheet(
            f"What passes to the next seed     /     {part + 1} of 3",
            "Real succession. The inner squares normalize the radius to 176 px. Eight other traits persist.",
            2 * 352 + 2 * 440 + 3 * GAP,
            3 * 576 - 24,
        )
        headers = ("Parent", "Parent orbit", "Child orbit", "Child")
        for x, name in zip((0, 364, 816, 1268), headers, strict=True):
            label(page, PAD + x, HEAD, name, 19, GOLD)
        for j in range(3):
            i = part * 3 + j
            seed = SEEDS[_PARENTS[i]]
            t = 360 if i == 8 else 104
            parent = start(seed).advance(t, 0.82, 0.62, 0.49, 0.95)
            child = parent.advance(550, 0).successor().advance(t, 0.82, 0.62, 0.49, 0.95)
            successor = child.plant.seed
            assert child.plant.parent_seed == seed
            info = compare(book, seed, successor, i, control=False)
            top = HEAD + 36 + j * 560
            for k, life in enumerate((parent, child)):
                role = "child" if k else "parent"
                portrait = book.frame(f"family-{i + 1}-{role}", Case(life, 0.82, role))
                page.paste(resize(portrait.image, 352), (PAD + k * 1268, top))
                disc = normal(life.plant.seed).resize((440, 440), Image.Resampling.LANCZOS)
                page.paste(disc, (PAD + 364 + k * 452, top))
                n = len(life.plant.nodes)
                label(page, PAD + k * 1268, top + 463, f"{life.plant.seed:016x}", 19, IVORY)
                label(page, PAD + k * 1268, top + 494, f"Step {t}    /    {n:,} nodes", 17, MUTED)
            title = f"{i + 1:02}     {_GENES[i]}    /    {info['allele_a']} to {info['allele_b']}"
            label(page, PAD + 364, top + 463, title, 21, JADE)
            details = (
                f"{_TRAITS[i]}    {info['trait_a']:.5f} to {info['trait_b']:.5f}"
                f"      /      Contour RMS    {info['rms_px']:.3f} px"
            )
            label(page, PAD + 364, top + 496, details, 18, MUTED)
            edited = seed ^ (127 << (7 * i))
            info = compare(book, seed, edited, i, control=True)
            x, y = PAD + j * 590, HEAD + part * 366
            for k, value in enumerate((seed, edited)):
                gold = normal(value, foil=seed).resize((276, 276), Image.Resampling.LANCZOS)
                controls.paste(gold, (x + k * 286, y))
            label(controls, x, y + 291, f"{i + 1:02}    {_GENES[i]}    /    {_TRAITS[i]}", 20, JADE)
            label(controls, x, y + 322, f"Contour RMS    {info['rms_px']:.3f} px", 17, MUTED)
        book.save(f"family-{part + 1}.jpg", page)
    book.save("controls.jpg", controls)


def _match(book: Book, germ: bool) -> None:
    old, new = book.frames[-2:]
    for field in ("body_digest", "moisture", "voice", "spread", "wind"):
        assert old[field] == new[field], field
    assert old["patches"] == new["patches"]
    for field in ("patches", "tiles_sha256", "visible_sha256"):
        assert bool(old[field]) == bool(new[field]) != germ, (old["file"], field)
    for field in ("png_sha256", "rgb_sha256", "fingerprint", "renderer"):
        assert (old[field] == new[field]) == germ, (old["file"], field)


def pair(
    book: Book, key: str, case: Case, voice: float = 0.0, *, keep: bool = False
) -> tuple[Frame, Frame, Image.Image | None]:
    """Run both editions on one snapshot. Isolate byte rounding from the new camera."""
    left = book.frame(key + "-before", case, voice=voice, method="before")
    if s.is_germ(case.life.plant):
        right = book.frame(key + "-aureole", case, voice=voice, keep=keep)
        neutral = None
    else:
        right, trace = book.observe(key + "-aureole", case, voice=voice, keep=keep)
        # With different membranes the two editions no longer share tiles.
        # Check each ordered sequence against its own unseparated rendering.
        plant = case.life.plant
        with deposits() as earlier:
            original = legacy.replay(plant, case.amount, voice)
        with Image.open(original) as old:
            assert old.convert("RGB") == left.image.convert("RGB")
        with deposits() as current:
            direct = audit.unseparated(plant, case.amount, voice, False)
        for info, row in zip((earlier, current), book.frames[-2:], strict=True):
            for name in ("patches", "tiles_sha256", "visible_sha256"):
                assert info[name] == row[name], (row["file"], name)
        neutral, errors = trace.neutral(direct)
        book.neutral.append(
            dict(
                file=book.frames[-1]["file"],
                reference=book.frames[-2]["file"],
                unseparated_sha256=audit.digest(direct),
                **errors,
            )
        )
    _match(book, s.is_germ(case.life.plant))
    return left, right, neutral


def growth(book: Book) -> None:
    """The same real checkpoints as in Lumenflow, now with the four possible rooms."""
    runs = [
        (1, (0, 1, 2, 8, 47, 190, 402, 517)),
        (SEEDS[1], (0, 1, 2, 5, 42, 128, 358, 510)),
        (SEEDS[43], (0, 2, 3, 4, 25, 178, 370, 504)),
        (SEEDS[34], (0, 5, 6, 8, 32, 175, 356, 512)),
    ]
    stages = ("Dormant", "Wet seed", "First extension", "Seedling", "Young", "Branching", "Mature", "Late")
    transitions = []
    for run, (seed, timeline) in enumerate(runs, 1):
        frames = []
        life = start(seed)
        for j, t in enumerate(timeline):
            water = 1.0 if t else 0.0
            if t:
                life = life.advance(t - life.plant.step_count, water)
            plant = life.plant
            assert s.is_germ(plant) == (j < 2)
            assert j != 2 or t == timeline[1] + 1
            name = "Seed heads" if j == 7 and s.has_seeded(plant) else stages[j]
            case = Case(life, water, name)
            key = f"life-{run}-{j + 1}"
            # Keep two frames beside hero-first for the README. Together
            # they show one continuous life at steps 1, 2 and 402.
            old, new, _ = pair(book, key, case, keep=run == 1 and j in (1, 6))
            n = len(plant.nodes)
            note = f"Step {t:,}    /    {n:,} {'node' if n == 1 else 'nodes'}"
            frames.append(Frame(old.image, "1.4    " + name, note))
            frames.append(Frame(new.image, "1.7    " + name, note))
            if j in (1, 2):
                copies = [new] + [book.frame(f"{key}-q{q}", case, phase=q) for q in range(1, 4)]
                for field in ("png_sha256", "fingerprint"):
                    assert len({r[field] for r in book.frames[-4:]}) == (1 if j == 1 else 4)
                caption = f"{seed:016x}    /    step {t}"
                if j == 1:
                    transitions.append(Frame(new.image, "Firstlight    /    all phases", caption))
                else:
                    for q, shot in enumerate(copies):
                        transitions.append(Frame(shot.image, f"Aureole    /    phase {q}", caption))
        book.layout(
            f"life-{run}",
            f"A world beyond the seed     /     {run} of 4",
            f"Seed {seed:016x}. Follow the pairs across, then down. Dry at birth, then full water.",
            frames,
            4,
            364,
            2,
        )
    book.layout(
        "transition",
        "The first extension",
        "Each row spans a single growth step. The four versions on the right differ only in sky colour.",
        transitions,
        5,
        320,
    )


def regression(book: Book) -> None:
    """Cross-check two live renders and keys against both historical editions' PNG hashes."""
    archive = Path(__file__).resolve().parents[1] / "assets/reviews/lumenflow/firstlight.csv"
    with archive.open(encoding="utf-8") as source:
        previous = list(csv.DictReader(source))
    assert len(previous) == 72
    stream = random.Random("firstlight:review:1")
    for row in range(12):
        seed = stream.getrandbits(63)
        for j, m in enumerate(MOISTURE):
            archived = previous[row * 6 + j]
            assert archived["seed_hex"] == f"{seed:016x}" and float(archived["moisture"]) == m
            case = Case(start(seed), m, "Closed seed")
            key = f"seed-{row + 1:02}-{j + 1}"
            book.frame(key + "-before", case, method="before")
            book.frame(key + "-current", case, phase=(row + j) % 4)
            _match(book, True)
            old, current = book.frames[-2:]
            assert current["png_sha256"] == archived["v2_sha256"]
            same = current["png_sha256"] == archived["v1_sha256"]
            assert same == (m <= 0.40)
            book.seeds.append(
                dict(
                    seed_hex=archived["seed_hex"],
                    moisture=m,
                    before=old["file"],
                    current=current["file"],
                    v1_sha256=archived["v1_sha256"],
                    v2_sha256=archived["v2_sha256"],
                    current_sha256=current["png_sha256"],
                    matches_v1=int(same),
                    fingerprint=current["fingerprint"],
                )
            )
