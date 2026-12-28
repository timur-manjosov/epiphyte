"""Generate review plates from synthetic trajectories. Use a new directory.

Run the archived 1.3 edition at c87b8cb for the historical labels and art.
The Lumenflow study reuses the synthetic cases and evidence writer below.

    python scripts/jadeweave_review.py DEST [--full RAW_PNG_DIR]

All labels, crops, overlays and JPEGs are confined to this offline review.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import sys
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))

import jadeweave_study as study
from jadeweave_study import SEEDS, Life, scarred, standard, start

import flow
import render
import structure as s
from jadeweave import SIZE, leaves

MOISTURE = (0.0, 0.08, 0.15, 0.40, 0.75, 1.0)
INK, GOLD, JADE, IVORY, MUTED = "#081623", "#edce94", "#96d9c6", "#f0f3e8", "#9abac1"
PAD, HEAD, GAP = 36, 124, 10


@lru_cache(maxsize=24)
def _font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    return ImageFont.load_default(size=size)


def label(
    page: Image.Image, x: int, y: int, text: str, size: int = 18, tone: str = IVORY, limit: int = 0
) -> None:
    """Typeset outside the art. Check long captions against their column width."""
    draw = ImageDraw.Draw(page)
    while limit and draw.textlength(text, font=_font(size)) > limit and size > 13:
        size -= 1
    assert draw.textlength(text, font=_font(size)) <= (limit or page.width - x)
    draw.text((x, y), text, fill=tone, font=_font(size), anchor="lt")


def plate(title: str, note: str, width: int, height: int) -> Image.Image:
    """An ink border, a scale rule and an unambiguous reading key."""
    page = Image.new("RGB", (width + 2 * PAD, height + HEAD + PAD), INK)
    label(page, PAD, 30, title, 36, IVORY, width - 290)
    label(page, PAD + width - 237, 42, "EPIPHYTE    /    LUMENFLOW   1.4", 16, GOLD, 237)
    label(page, PAD, 78, note, 19, MUTED, width)
    draw = ImageDraw.Draw(page)
    draw.line((PAD, 108, width + PAD, 108), "#26444b", 2)
    draw.line((PAD, 108, PAD + 76, 108), GOLD, 2)
    return page


def resize(frame: Image.Image, width: int) -> Image.Image:
    """Uniform reduction of an actual production portrait."""
    return frame.resize((width, width * 5 // 4), Image.Resampling.LANCZOS)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("x", encoding="utf-8", newline="") as sink:
        writer = csv.DictWriter(sink, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@dataclass(frozen=True)
class Frame:
    """A decoded full-size frame and its two lines of review metadata."""

    image: Image.Image
    title: str
    caption: str


class Gallery:
    """Only save unaltered production bytes as individual portraits."""

    def __init__(self, folder: Path, full: Path | None) -> None:
        self.folder = folder
        self.full = full
        self.frames: list[dict[str, object]] = []
        self.keys: set[str] = set()

    def capture(
        self,
        key: str,
        life: Life,
        m: float,
        title: str = "",
        *,
        voice: float = 0.0,
        wind: bool = False,
        method: str = "public",
        keep: bool = False,
    ) -> Frame:
        """Draw a fresh PNG, recording both its biological and display inputs."""
        p = life.plant
        s.validate(p)
        g = s.genome_from_seed(p.seed)
        version = render.projection(p)
        if method == "nord":
            version = "nord/1"
            data = render.render_legacy(p, m, g, voice, wind).getvalue()
        elif method == "flat":
            version = "study/flat-2"
            data = study.flat(p, m, voice, wind)
        elif method == "native":
            assert not (voice or wind)
            version = "study/native-2"
            data = study.native(p, m)
        else:
            assert method == "public"
            data = render.render(p, m, g, voice, wind).getvalue()
        assert not keep or method == "public"
        return self.record(key, life, m, title, voice, wind, version, data, keep)

    def record(
        self,
        key: str,
        life: Life,
        m: float,
        title: str,
        voice: float,
        wind: bool,
        version: str,
        data: bytes,
        keep: bool,
    ) -> Frame:
        """Index a rendered PNG, including an independently replayed comparison."""
        p = life.plant
        g = s.genome_from_seed(p.seed)
        with Image.open(io.BytesIO(data)) as png:
            assert png.format == "PNG" and png.size == SIZE and png.mode == "RGB"
            image = png.copy()
        file = f"{key}.png"
        assert file not in self.keys
        self.keys.add(file)
        if self.full:
            (self.full / file).write_bytes(data)
        if keep:
            (self.folder / file).write_bytes(data)
        germ = s.is_germ(p)
        tip_count = len(p.active_tips)
        guest = p.epiphyte
        self.frames.append(
            {
                "file": file,
                "renderer": version,
                "seed_hex": f"{p.seed:016x}",
                "nodes": len(p.nodes),
                "step": p.step_count,
                "moisture": f"{m:.2f}",
                "voice": voice,
                "spread": s.root_spread(voice),
                "wind": int(wind),
                "tips": tip_count,
                "dead": s.dead_node_count(p),
                "leaves": 0 if germ else tip_count * leaves.count(g, m),
                "bloom_intensity": p.stats.bloom_intensity,
                "flowers": sum(leaves.flower(p, m, k) for k in p.active_tips),
                "seed_heads": sum(leaves.fruit(p, k) for k in p.active_tips),
                "guest_nodes": len(guest.structure.nodes) if guest else 0,
                "guest_seed_hex": f"{guest.structure.seed:016x}" if guest else "",
                "host_node": guest.host_node_id if guest else "",
                "generation": p.generation,
                "parent_hex": f"{p.parent_seed:016x}" if p.parent_seed is not None else "",
                "width": image.width,
                "height": image.height,
                "bytes": len(data),
                "png_sha256": _digest(data),
                "rgb_sha256": _digest(image.tobytes()),
                "body_digest": flow._body(p).hex(),
                "simulation_steps_m_breadth_rhythm_warmth_depth": life.source,
            }
        )
        return Frame(image, title or f"{p.seed:016x}", f"{len(p.nodes):,} nodes    /    water {m:.2f}")

    def save(self, file: str, image: Image.Image) -> None:
        """Lossless individual and thumbnail evidence, compact review plates."""
        if file.endswith(".png"):
            image.save(self.folder / file, compress_level=8)
        else:
            image.save(self.folder / file, quality=92, subsampling=0, optimize=True)
        print(f"{file}   {image.width} x {image.height}", flush=True)

    def index(self) -> None:
        """Record both the individual PNGs and every versioned image."""
        rows: list[dict[str, object]] = []
        for path in sorted(self.folder.iterdir()):
            with Image.open(path) as im:
                rows.append(
                    {
                        "image": path.name,
                        "width": im.width,
                        "height": im.height,
                        "bytes": path.stat().st_size,
                        "sha256": _digest(path.read_bytes()),
                    }
                )
        _csv(self.folder / "manifest.csv", self.frames)
        _csv(self.folder / "plates.csv", rows)

    def grid(
        self,
        file: str,
        title: str,
        note: str,
        frames: list[Frame],
        cols: int,
        width: int,
        paired: bool = False,
    ) -> None:
        """Lay out full portraits and optional pairs with a wider gap between pairs."""
        rows, rem = divmod(len(frames), cols)
        assert not rem and width % 4 == 0
        height = width * 5 // 4

        def offset(i: int) -> int:
            return i * (width + GAP) + (i // 2 * 18 if paired else 0)

        page = plate(title, note, offset(cols - 1) + width, rows * (height + 76) - 16)
        for i, frame in enumerate(frames):
            x = PAD + offset(i % cols)
            y = HEAD + i // cols * (height + 76)
            page.paste(resize(frame.image, width), (x, y))
            label(page, x + 2, y + height + 10, frame.title, 19, JADE, width - 4)
            label(page, x + 2, y + height + 35, frame.caption, 16, MUTED, width - 4)
        self.save(file + ".jpg", page)


@dataclass(frozen=True)
class Case:
    """One row, also a paired Nord and current portrait example."""

    life: Life
    amount: float
    subject: str


def cases() -> list[Case]:
    """Twelve distinct seeds covering size, habit and stage."""
    rows = [
        Case(start(1).advance(2, 1), 1.0, "First extension"),
        Case(start(SEEDS[43]).advance(4, 1), 0.88, "Early fork"),
        Case(start(SEEDS[24]).advance(40, 0.83, 0.82, 0.33, 0.24, 0.75), 0.95, "Slender axis"),
        Case(start(SEEDS[14]).advance(65, 0.83, 0.82, 0.21, 0.73, 0.75), 0.85, "Young canopy"),
        Case(start(SEEDS[41]).advance(118, 0.83, 0.24, 0.6, 0.73, 0.75), 0.87, "Open habit"),
        Case(scarred(15, 6), 0.81, "One surviving tip"),
        Case(scarred(32, 4), 0.81, "Old scars"),
        Case(start(SEEDS[0]).advance(144, 0.83, 0.6, 0.33, 0.24, 0.75), 0.48, "Tiered crown"),
        Case(start(SEEDS[34]).advance(260, 0.83, 0.82, 0.21, 0.91, 0.75), 0.79, "Asymmetric crown"),
        Case(start(SEEDS[35]).advance(430, 0.83, 0.6, 0.65, 0.91, 0.75), 0.92, "High bloom"),
        Case(start(SEEDS[13]).advance(782, 0.83, 0.8, 0.6, 0.73, 0.75), 0.68, "Seed heads"),
        Case(standard(2688), 0.78, "Host and guest"),
    ]
    assert len({c.life.plant.seed for c in rows}) == 12
    assert all(not s.is_germ(c.life.plant) for c in rows)
    return rows


def matrix(gallery: Gallery, rows: list[Case]) -> None:
    """Only water changes along a row. All 72 files use public dispatch."""
    width, height = 316, 395
    mobile = "Each row holds the entire body fixed. Only display moisture changes, from dry to fully wet."
    for batch in range(3):
        page = plate(
            f"Water and habit     /     {batch + 1} of 3", mobile, 6 * (width + GAP) - GAP, 4 * (height + 70)
        )
        for j, case in enumerate(rows[batch * 4 : batch * 4 + 4]):
            k = 4 * batch + j + 1
            p = case.life.plant
            y = HEAD + j * (height + 70)
            label(page, PAD, y, f"{k:02}     /     {case.subject}", 21, GOLD)
            label(page, PAD + width + GAP, y, f"Seed   {p.seed:016x}", 19, JADE)
            label(page, PAD + 2 * (width + GAP), y, f"{len(p.nodes):,} nodes     /     step {p.step_count}")
            label(
                page,
                PAD + 3 * (width + GAP),
                y,
                f"Active tips {len(p.active_tips)}     /     Dead nodes {s.dead_node_count(p)}",
                18,
                MUTED,
            )
            for i, water in enumerate(MOISTURE):
                frame = gallery.capture(f"water-{k:02}-{round(water * 100):03}", case.life, water)
                x = PAD + i * (width + GAP)
                page.paste(resize(frame.image, width), (x, y + 32))
                label(page, x + width // 2 - 18, y + 39 + height, f"{water:.2f}", 16, JADE)
        gallery.save(f"water-{batch + 1}.jpg", page)


def compare(gallery: Gallery, rows: list[Case]) -> None:
    """Run explicit historical and current calls on the very same objects."""
    for batch in range(2):
        pairs = []
        for j, case in enumerate(rows[6 * batch : 6 * batch + 6]):
            i = 6 * batch + j + 1
            for method, name in (("nord", "Nord"), ("public", "Lumenflow")):
                key = f"pair-{i:02}-{name.lower()}"
                pairs.append(
                    gallery.capture(
                        key, case.life, case.amount, f"{i:02}    {name}    /    {case.subject}", method=method
                    )
                )
        gallery.grid(
            f"comparison-{batch + 1}",
            f"Same bodies, two portraits     /     {batch + 1} of 2",
            "Nord on the left of each pair. The numbers refer to the water "
            "plates. Both renderers receive identical inputs.",
            pairs,
            4,
            392,
            True,
        )


def growth(gallery: Gallery) -> None:
    """Eight real checkpoints per seed. The last waiting step precedes the first extension."""
    lives = [
        (1, (0, 1, 2, 8, 21, 47, 96, 402)),
        (SEEDS[1], (0, 1, 2, 5, 17, 42, 73, 281)),
        (SEEDS[43], (0, 2, 3, 4, 10, 25, 55, 263)),
        (SEEDS[34], (0, 5, 6, 8, 17, 32, 74, 356)),
    ]
    names = (
        "Dormant",
        "Wet seed",
        "First growth",
        "Early stem",
        "Seedling",
        "Young",
        "Branching",
        "Maturing",
    )
    for group in range(2):
        frames = []
        for row, (seed, timeline) in enumerate(lives[2 * group : 2 * group + 2]):
            life = start(seed)
            marker = row + 2 * group + 1
            for i, step in enumerate(timeline):
                if step:
                    life = life.advance(step - life.plant.step_count, 1)
                p = life.plant
                assert s.is_germ(p) == (i < 2)
                if i == 3:
                    assert 2 <= len(p.nodes) <= 5
                im = gallery.capture(f"growth-{marker}-{i + 1}", life, 1.0 if step else 0.0).image
                caption = f"Step {step}    /    Nodes {len(p.nodes):,}    /    {seed:016x}"
                frames.append(Frame(im, f"{marker}   /   {names[i]}", caption))
        gallery.grid(
            f"growth-{group + 1}",
            f"Out of Firstlight     /     {group + 1} of 2",
            "Read two rows per life. Water is 0.00 at birth and 1.00 thereafter. "
            "The first extension switches to Lumenflow.",
            frames,
            4,
            364,
        )


def _first(life: Life) -> Life:
    for _ in range(48):
        life = life.advance(1, 0.82, 0.62, 0.49, 0.95)
        if not s.is_germ(life.plant):
            return life
    raise AssertionError("The chosen seed did not extend")


def families(gallery: Gallery) -> None:
    """Nine pairs. Grow each parent to death before deriving its actual successor."""
    changes: set[str] = set()
    for page, indices in enumerate(((2, 38, 0), (1, 39, 44), (35, 36, 12)), 1):
        frames = []
        for i in indices:
            steps = 360 if i == 12 else 104
            parent = start(SEEDS[i])
            grown = parent.advance(steps, 0.82, 0.62, 0.49, 0.95)
            child = grown.advance(550, 0).successor()
            descendant = child.advance(steps, 0.82, 0.62, 0.49, 0.95)
            genes, next_genes = (asdict(s.genome_from_seed(x.plant.seed)) for x in (grown, descendant))
            (trait,) = [k for k in genes if genes[k] != next_genes[k]]
            changes.add(trait)
            for k, life in enumerate((_first(parent), _first(child), grown, descendant)):
                p = life.plant
                value = (genes if k % 2 == 0 else next_genes)[trait]
                role = "Parent" if k % 2 == 0 else "Child"
                heading = f"{role}    /    {trait.replace('_', ' ')}    {value:.3f}"
                note = f"{p.seed:016x}    /    step {p.step_count}    /    {len(p.nodes):,} nodes"
                frame = gallery.capture(f"trait-{trait}-{k + 1}", life, 0.9)
                frames.append(Frame(frame.image, heading, note))
        gallery.grid(
            f"family-{page}",
            f"One changed gene     /     {page} of 3",
            "Left pair at first growth. Right pair after the same number of "
            "steps. Matched growth inputs and water 0.90.",
            frames,
            4,
            392,
            True,
        )
    assert changes == set(asdict(s.genome_from_seed(1)))


def lifecycle(gallery: Gallery, rows: list[Case]) -> None:
    """Real loss, survival, flowering and death, including a living axis with no tips."""
    young = start(42).advance(100)
    without = young.advance(6, 0)
    assert not without.plant.active_tips and not s.is_dead(without.plant)
    dead = young.advance(250, 0)
    after = dead.successor()
    examples = [
        (rows[1].life, 0.92, "Young fork"),
        (rows[7].life, 0.87, "Full canopy"),
        (rows[7].life, 0.09, "Same body, dry"),
        (young.advance(35, 0), 0.0, "35 dry steps"),
        (young.advance(2, 0), 0.48, "Partial loss"),
        (rows[5].life, 0.81, "Old scars, one active tip"),
        (rows[6].life, 0.87, "Scars below new growth"),
        (without, 1.0, "Living, no active tips"),
        (standard(360, 0.15), 0.86, "Low bloom"),
        (standard(360, 1), 0.86, "Full bloom"),
        (standard(504, 0.9), 0.72, "Bloom and seed heads"),
        (standard(504, 0.9), 0.0, "Seed heads persist"),
        (rows[11].life, 0.87, "A guest on the host"),
        (dead, 0.0, "Complete dieback"),
        (after, 0.72, "Next generation"),
        (after.advance(92), 0.72, "Successor in growth"),
    ]
    frames = []
    for i, (life, m, title) in enumerate(examples):
        p = life.plant
        frame = gallery.capture(f"life-{i + 1:02}", life, m, title)
        caption = f"Water {m:.2f}    /    {s.dead_node_count(p)} of {len(p.nodes):,} nodes dead"
        if 8 <= i < 12:
            flowers = sum(leaves.flower(p, m, k) for k in p.active_tips)
            heads = sum(leaves.fruit(p, k) for k in p.active_tips)
            caption = f"Water {m:.2f}    /    {flowers} flowers    /    {heads} heads"
        if i >= 14:
            caption = f"Generation {p.generation}    /    step {p.step_count}    /    water {m:.2f}"
        frames.append(Frame(frame.image, title, caption))
    gallery.grid(
        "states",
        "What survives",
        "Different histories. Silver marks dead wood. Only living tips carry "
        "foliage. The last three frames form one lineage.",
        frames,
        4,
        360,
    )


def anatomy(gallery: Gallery, rows: list[Case]) -> None:
    """Linked diagnostic views with no changes to the production path."""
    frames = []
    labels = ("Stored edges", "Retained centres", "Wood and active tips", "Public portrait")
    for i in (0, 3, 5, 11):
        case = rows[i]
        p = case.life.plant
        final = gallery.capture(f"anatomy-{i + 1:02}", case.life, case.amount)
        stages = (*study.layers(p, case.amount, False), final.image)
        for j, (image, name) in enumerate(zip(stages, labels, strict=True)):
            if gallery.full and j < 3:
                image.save(gallery.full / f"guide-{i + 1:02}-{j + 1}.png")
            note = f"Row {i + 1:02}    /    {len(p.nodes):,} nodes    /    water {case.amount:.2f}"
            frames.append(Frame(image, name, note))
    gallery.grid(
        "anatomy",
        "From graph to tissue",
        "One camera per row. Gold marks protected anchors in column two and "
        "active tips in column three. Blue marks the guest.",
        frames,
        4,
        360,
    )


def alternatives(gallery: Gallery, rows: list[Case]) -> None:
    """A controlled material comparison on a common scaffold."""
    frames = []
    for i in (0, 3, 4, 7, 9, 11):
        case = rows[i]
        for method, name in (("flat", "A     /     Two washes"), ("public", "B     /     Folded relief")):
            key = f"study-{i + 1:02}-{method}"
            frames.append(gallery.capture(key, case.life, case.amount, name, method=method))
    gallery.grid(
        "materials",
        "Two ways to unfold a leaf",
        "Pairs share graph, camera, tissue and tip selection. A spreads "
        "translucent panels. B projects relief over a curved fold.",
        frames,
        4,
        392,
        True,
    )


def sampling(gallery: Gallery, rows: list[Case]) -> None:
    """Nearest-neighbour magnification reveals the cost of dropping supersampling."""
    page = plate(
        "Reading the edges",
        "Each 200 x 120 px crop is magnified 3x without smoothing. Left at 1x, right at the production 2x.",
        1220,
        3 * 412 - 12,
    )
    for k, (i, x, y) in enumerate(((0, 140, 180), (9, 138, 90), (11, 55, 134))):
        case = rows[i]
        for j, method in enumerate(("native", "public")):
            frame = gallery.capture(f"sample-{k + 1}-{method}", case.life, case.amount, method=method)
            detail = frame.image.crop((x, y, x + 200, y + 120)).resize((600, 360), Image.Resampling.NEAREST)
            left = PAD + 620 * j
            top = HEAD + 412 * k
            page.paste(detail, (left, top))
            label(
                page, left, top + 370, f"{j + 1}x    /    {case.subject}    /    origin ({x}, {y})", 18, JADE
            )
    gallery.save("sampling.png", page)


def giants(gallery: Gallery) -> None:
    """Full PNGs and two 3x details per life stage from the decoded production images."""
    page = plate(
        "Three ages of one body",
        "Left at output size. Centre and right enlarge a crown and the host "
        "attachment by 3x. Water 0.79 throughout.",
        3 * 480 + 2 * GAP,
        3 * 668 - 14,
    )
    for k, (step, x, y, a, b) in enumerate(
        ((2688, 41, 90, 139, 234), (8760, 130, 88, 182, 232), (17520, 155, 110, 178, 232))
    ):
        life = standard(step)
        plant = life.plant
        assert plant.epiphyte
        n = len(plant.nodes)
        full = gallery.capture(f"large-{n}", life, 0.79, keep=True).image
        top = HEAD + 668 * k
        page.paste(full, (PAD, top))
        label(page, PAD, top + 610, f"{n:,} nodes    /    step {step:,}", 20, JADE)
        label(page, PAD, top + 635, f"Guest    /    {len(plant.epiphyte.structure.nodes):,} nodes", 16, MUTED)
        for i, (left, upper, title) in enumerate(((x, y, "Crown"), (a, b, "Junction")), 1):
            box = (left, upper, left + 160, upper + 200)
            patch = full.crop(box).resize(SIZE, Image.Resampling.BICUBIC)
            col = PAD + i * (480 + GAP)
            page.paste(patch, (col, top))
            label(page, col, top + 610, title, 20, JADE)
            label(page, col, top + 635, f"160 x 200 px   /   origin ({left}, {upper})", 16, MUTED)
    gallery.save("details.jpg", page)


def heroes(gallery: Gallery, rows: list[Case]) -> None:
    """Six originals, a curated overview and native-size thumbnail reductions."""
    chosen = [
        (0, "first", "First extension", 1.0),
        (4, "canopy", "Open canopy", 0.87),
        (8, "asymmetry", "Asymmetry", 0.79),
        (5, "scars", "Scars", 0.81),
        (9, "blossom", "In flower", 0.92),
        (11, "guest", "Host and guest", 0.78),
    ]
    frames = [
        gallery.capture(f"hero-{key}", rows[i].life, m, title, keep=True) for i, key, title, m in chosen
    ]
    gallery.grid(
        "selection",
        "Every life takes its own shape",
        "Six public portraits. Full-size, unaltered PNGs accompany this plate.",
        frames,
        3,
        464,
    )
    page = plate(
        "At a glance",
        "Local Lanczos reductions. View this PNG at 100% to inspect the exact pixel sizes.",
        6 * (240 + GAP) - GAP,
        814,
    )
    for i, frame in enumerate(frames):
        x = PAD + i * (240 + GAP)
        label(page, x, HEAD, frame.title, 19, JADE)
        y = HEAD + 36
        for width in (240, 120, 96, 48):
            left = x + (240 - width) // 2
            page.paste(resize(frame.image, width), (left, y))
            y += width * 5 // 4
            label(page, x + 83, y + 6, f"{width} x {width * 5 // 4}", 15, MUTED)
            y += 38
    gallery.save("small.png", page)


def posture(gallery: Gallery, rows: list[Case]) -> None:
    """Voice is independent of growth and a transient wind cannot move the base."""
    samples = []
    for i in (0, 4, 11):
        case = rows[i]
        for j, (voice, wind) in enumerate(((0.0, False), (0.65, False), (1.0, False), (1.0, True))):
            title = f"Voice {voice:.2f}     /     " + ("Wind" if wind else "Still")
            key = f"posture-{i + 1:02}-{j + 1}"
            samples.append(gallery.capture(key, case.life, case.amount, title, voice=voice, wind=wind))
    gallery.grid(
        "posture",
        "A small change of posture",
        "Read each row from left to right. The basal skirt follows voice. A gust "
        "moves the crown by up to four pixels.",
        samples,
        4,
        372,
    )


def generate(folder: Path, full: Path | None) -> None:
    """Create the review from scratch, refusing to overwrite an existing destination."""
    folder.mkdir(parents=True)
    if full:
        full.mkdir(parents=True)
    gallery = Gallery(folder, full)
    rows = cases()
    heroes(gallery, rows)
    matrix(gallery, rows)
    compare(gallery, rows)
    growth(gallery)
    anatomy(gallery, rows)
    families(gallery)
    lifecycle(gallery, rows)
    posture(gallery, rows)
    alternatives(gallery, rows)
    sampling(gallery, rows)
    giants(gallery)
    gallery.index()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--full", type=Path)
    args = parser.parse_args()
    generate(args.folder, args.full)
