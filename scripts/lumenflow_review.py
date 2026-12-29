"""Build the offline Lumenflow review from actual PNGs and analytical layers.

    python scripts/lumenflow_review.py OUT --base ../base [--full RAW]

Use new directories and a trusted export of the Jadeweave merge. No plate,
label, diagnostic or alternate treatment is part of production rendering.
"""

from __future__ import annotations

import argparse
import hashlib
import random
import sys
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import jadeweave_review as jade
import lumenflow_baseline as baseline
import lumenflow_diagnostics as diagnostics
from jadeweave_review import GOLD, INK, IVORY, JADE, MOISTURE, MUTED, Case, Frame, label, resize
from jadeweave_study import SEEDS, Life, scarred, standard, start
from lumenflow_study import VARIANTS, study

import flow
import jadeweave
import render
import structure as s
from jadeweave import SIZE, anatomy, leaves, material

PAD, HEAD, GAP = 40, 134, 12


def sheet(title: str, note: str, width: int, height: int) -> Image.Image:
    """Size the paper around the images, with all labels outside the pictures."""
    page = Image.new("RGB", (width + 2 * PAD, HEAD + height + PAD), INK)
    label(page, PAD, 33, title, 37, IVORY, width - 300)
    label(page, PAD + width - 242, 44, "EPIPHYTE    /    LUMENFLOW   1.4", 16, GOLD, 242)
    label(page, PAD, 83, note, 19, MUTED, width)
    pen = ImageDraw.Draw(page)
    pen.line((PAD, 114, PAD + width, 114), "#274451", 2)
    pen.line((PAD, 114, PAD + 106, 114), GOLD, 2)
    return page


class Book(jade.Gallery):
    """Reuse the Jadeweave evidence writer and pin each image to its source."""

    def __init__(self, base: Path, folder: Path, full: Path | None) -> None:
        super().__init__(folder, full)
        self.base = base
        self.comparisons: list[dict[str, object]] = []
        self.lights: list[dict[str, object]] = []

    def frame(
        self,
        key: str,
        case: Case,
        *,
        voice: float = 0,
        wind: bool = False,
        method: str = "lumenflow",
        keep: bool = False,
    ) -> Frame:
        """Save the unedited output, independently validating the body on both sides."""
        life, m = case.life, case.amount
        p = life.plant
        s.validate(p)
        before = flow._body(p)
        if method == "before":
            version = "firstlight/1" if s.is_germ(p) else "jadeweave/1"
            data = baseline.earlier(self.base, p, m, voice, wind)
        else:
            assert method in VARIANTS
            if s.is_germ(p):
                assert method == "lumenflow"
                version = render.FIRSTLIGHT
                data = flow.paint(p, m, voice, (), wind)
            else:
                # The public renderer has since moved to Aureole. These
                # controls and their archived witnesses use the 1.4 room.
                version = jadeweave.VERSION if method == "lumenflow" else f"study/{method}-1"
                with study(method):
                    data = diagnostics.replay(p, m, voice, wind).getvalue()
        assert before == flow._body(p)
        assert not keep or method == "lumenflow"
        out = self.record(key, life, m, case.subject, voice, wind, version, data, keep)
        guest = p.epiphyte
        luma = out.image.convert("L").histogram()
        self.frames[-1].update(
            subject=case.subject,
            origin="constructed" if life.source.startswith("constructed") else "simulation",
            guest_dead=s.dead_node_count(guest.structure) if guest else 0,
            luma_248=sum(luma[248:]),
            luma_254=sum(luma[254:]),
            retained_png=int(keep),
        )
        return out

    def layout(
        self, name: str, title: str, note: str, frames: list[Frame], cols: int, width: int, group: int = 0
    ) -> None:
        """Make a grid with optional visual gaps between related sets."""
        rows, rem = divmod(len(frames), cols)
        assert not rem and width % 4 == 0
        height = width * 5 // 4

        def at(i: int) -> int:
            return i * (width + GAP) + (18 * (i // group) if group else 0)

        page = sheet(title, note, at(cols - 1) + width, rows * (height + 80) - 21)
        for j, frame in enumerate(frames):
            x, y = PAD + at(j % cols), HEAD + (j // cols) * (height + 80)
            page.paste(resize(frame.image, width), (x, y))
            label(page, x + 1, y + height + 11, frame.title, 19, JADE, width - 2)
            label(page, x + 1, y + height + 38, frame.caption, 16, MUTED, width - 2)
        self.save(name + ".jpg", page)

    def finish(self) -> None:
        """Write both original evidence and derived-plate indices."""
        self.index()
        jade._csv(self.folder / "firstlight.csv", self.comparisons)
        jade._csv(self.folder / "diagnostics.csv", self.lights)


def matrix(book: Book, cases: list[Case]) -> None:
    """Exactly twelve fixed simulated bodies at six exposures each."""
    width, height, left = 252, 315, 201
    for part in range(2):
        page = sheet(
            f"Water and tissue     /     {part + 1} of 2",
            "Within a row only water changes. All twelve bodies have zero root spread.",
            left + 6 * (width + GAP) - GAP,
            6 * (height + GAP) + 40 - GAP,
        )
        for j, m in enumerate(MOISTURE):
            label(page, PAD + left + j * (width + GAP), HEAD + 1, f"Water   {m:.2f}", 20, GOLD)
        for i in range(6):
            row = part * 6 + i
            case = cases[row]
            p = case.life.plant
            y = HEAD + 40 + i * (height + GAP)
            label(page, PAD, y + 71, f"{row + 1:02d}", 25, GOLD)
            label(page, PAD, y + 111, case.subject, 18, IVORY, left - 12)
            label(page, PAD, y + 146, f"{p.seed:016x}", 17, JADE, left - 12)
            label(page, PAD, y + 176, f"{len(p.nodes):,} nodes", 17, MUTED)
            label(page, PAD, y + 204, f"Step {p.step_count:,}", 17, MUTED)
            for j, m in enumerate(MOISTURE):
                im = book.frame(f"matrix-{row + 1:02}-{j + 1}", replace(case, amount=m)).image
                page.paste(resize(im, width), (PAD + left + j * (width + GAP), y))
        book.save(f"matrix-{part + 1}.jpg", page)


def corners(book: Book) -> None:
    """Render every combination of nine endpoint alleles at the dense age."""
    page = sheet(
        "Nine genes at their limits",
        "Index = row + column. Each seed grew for 45 steps at full water. Full roots, wind on, 48 x 60 px.",
        60 + 32 * 54 - 6,
        40 + 16 * 66 - 6,
    )
    blank = material.backdrop().resize(SIZE, Image.Resampling.LANCZOS)
    for col in range(32):
        label(page, PAD + 72 + col * 54, HEAD, f"{col:02}", 16, GOLD)
    for index in range(512):
        row, col = divmod(index, 32)
        x, y = PAD + 60 + col * 54, HEAD + 40 + row * 66
        if not col:
            label(page, PAD, y + 20, f"{index:03}", 18, JADE)
        seed = sum(127 << (7 * i) for i in range(9) if index & (1 << i))
        case = Case(start(seed).advance(45, 1), 1.0, "Allele extremes")
        assert not s.is_germ(case.life.plant)
        item = book.frame(f"corner-{index:03}", case, voice=1.0, wind=True)
        box = ImageChops.difference(blank, item.image).getbbox()
        assert box and 0 < box[0] < box[2] < SIZE[0] and 0 < box[1] < box[3] < SIZE[1]
        page.paste(resize(item.image, 48), (x, y))
    book.save("corners.png", page)


def _young() -> Life:
    return start(42).advance(100)


def _dense() -> Life:
    return start((1 << 63) - 1).advance(45, 1)


def _dead_host() -> Life:
    # Construct only this edge case. The real guest and its true anchor
    # already exist in the source life. Do not advance it after the edit.
    life = standard(2688)
    body = life.plant
    p = replace(body, nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in body.nodes), active_tips=())
    s.validate(p)
    assert p.epiphyte and not s.is_dead(p.epiphyte.structure) and s.is_dead(p)
    return Life(p, f"constructed / {life.source} / set all host nodes dead and clear host tips / keep guest")


def _pairs(book: Book, key: str, cases: list[tuple[Case, float]]) -> list[Frame]:
    frames = []
    for i, (case, v) in enumerate(cases, 1):
        p = case.life.plant
        for method, version in (("before", "1.3"), ("lumenflow", "1.4")):
            item = book.frame(f"{key}-{i:02}-{method}", case, method=method, voice=v)
            info = f"{len(p.nodes):,} nodes    /    m {case.amount:.2f}    /    v {v:.2f}"
            frames.append(Frame(item.image, f"{version}    {case.subject}", info))
        a, b = book.frames[-2:]
        assert a["body_digest"] == b["body_digest"] and a["png_sha256"] != b["png_sha256"]
    return frames


def comparisons(book: Book, rows: list[Case]) -> None:
    """The same model and display inputs on either side of the upgrade."""
    cases = [
        (rows[0], 0.0),
        (rows[1], 1.0),
        (Case(_dense(), 1.0, "Dense canopy"), 0.0),
        (rows[7], 0.0),
        (rows[8], 0.9),
        (rows[5], 0.0),
        (Case(_young().advance(6, 0), 0.83, "No active tips"), 0.0),
        (rows[9], 1.0),
        (replace(rows[10], amount=0.21), 0.0),
        (rows[11], 0.9),
        (Case(standard(17520), 0.70, "Old host and guest"), 1.0),
        (Case(_young().advance(250, 0), 0.66, "Dead wood"), 1.0),
    ]
    frames = _pairs(book, "pair", cases)
    for k in range(2):
        book.layout(
            f"paired-{k + 1}",
            f"Jadeweave and Lumenflow     /     {k + 1} of 2",
            "Each pair holds the body, water m and voice input v fixed. Jadeweave is on the left.",
            frames[12 * k : 12 * (k + 1)],
            4,
            388,
            2,
        )


def scars(book: Book, rows: list[Case]) -> None:
    """Compare true droughts and one explicitly constructed edge case."""
    young = _young()
    cases = [
        (Case(young.advance(1, 0), 0.94, "Dead tips"), 0.0),
        (Case(young.advance(2, 0), 0.65, "Partial loss"), 0.0),
        (rows[5], 1.0),
        (Case(young.advance(6, 0), 0.92, "Living, no tips"), 0.0),
        (replace(rows[6], amount=0.0, subject="Dry scars"), 0.0),
        (replace(rows[6], amount=1.0, subject="Wet scars"), 0.0),
        (Case(young.advance(250, 0), 1.0, "Complete loss"), 1.0),
        (Case(_dead_host(), 0.83, "Live guest on dead host *"), 0.0),
    ]
    assert all(s.dead_node_count(case.life.plant) for case, _ in cases)
    frames = _pairs(book, "silver", cases)
    book.layout(
        "silver",
        "Mineral surfaces",
        "1.3 at left, 1.4 at right. Only the last pair (*) has a constructed dead host.",
        frames,
        4,
        392,
        2,
    )


def roots(book: Book, rows: list[Case]) -> None:
    """Hold the camera fixed and show the actual lower frame at native resolution."""
    cases = [
        rows[0],
        Case(_dense(), 1.0, "Dense canopy"),
        rows[8],
        rows[5],
        Case(standard(700), 0.75, "Mature host"),
        Case(standard(700), 0.08, "Same host, dry"),
        Case(_young().advance(250, 0), 0.91, "Dead host"),
        Case(_young().advance(250, 0), 0.0, "Same host, dry"),
    ]
    values = (0.0, 0.5, 0.51, 2 / 3, 5 / 6, 1.0)
    width, height, left = 244, 209, 187
    page = sheet(
        "Aerial roots",
        "Voice v controls spread r. The first two columns are identical. Crops at native scale.",
        left + len(values) * (width + GAP) - GAP,
        8 * (height + GAP) + 66 - GAP,
    )
    for j, v in enumerate(values):
        x = PAD + left + j * (width + GAP)
        label(page, x, HEAD + 2, f"v   {v:.4f}", 20, GOLD)
        label(page, x, HEAD + 31, f"r   {s.root_spread(v):.4f}", 16, JADE)
    for i, case in enumerate(cases):
        p = case.life.plant
        wind = i in (2, 4, 5)
        layer = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), case.amount, wind)[0]
        u, b = layer.at(0)
        x = max(0, min(SIZE[0] - width, round(u - width / 2)))
        y = max(0, min(SIZE[1] - height, round(b - 69)))
        top = HEAD + 66 + i * (height + GAP)
        label(page, PAD, top + 36, case.subject, 18, IVORY, left - 8)
        label(page, PAD, top + 71, f"m   {case.amount:.2f}", 17, JADE)
        label(page, PAD, top + 102, "Wind" if wind else "Still", 16, MUTED)
        label(page, PAD, top + 133, f"Base  ({u:.0f}, {b:.0f})", 16, MUTED, left - 7)
        for j, v in enumerate(values):
            image = book.frame(f"root-{i + 1}-{j + 1}", case, voice=v, wind=wind).image
            if j == 1:
                assert book.frames[-2]["png_sha256"] == book.frames[-1]["png_sha256"]
            page.paste(image.crop((x, y, x + width, y + height)), (PAD + left + j * (width + GAP), top))
    book.save("roots.png", page)


def nectar(book: Book, rows: list[Case]) -> None:
    """Use only the existing simulated bloom decisions, including wet loss and seed retention."""
    cases = [
        Case(standard(240, 1), 0.93, "Before flowering"),
        Case(standard(360, 0.15), 0.86, "Low intensity"),
        Case(standard(360, 1), 0.86, "High intensity"),
        Case(standard(360, 1), 1.0, "High water"),
        replace(rows[9], amount=1.0, subject="Second lineage"),
        replace(rows[9], amount=0.56, subject="Lower water"),
        Case(standard(504, 0.9), 0.72, "Flowers and seed heads"),
        Case(standard(504, 0.9), 0.21, "Seed heads only"),
    ]
    for j in (2, 9, 4, 44):
        cases.append(
            Case(start(SEEDS[j]).advance(370, 0.82, 0.8, 0.52, 0.93, 0.64), 0.93, f"Seed {SEEDS[j]:016x}")
        )
    frames = []
    counts = []
    for i, case in enumerate(cases, 1):
        p = case.life.plant
        count = sum(leaves.flower(p, case.amount, k) for k in p.active_tips)
        heads = sum(leaves.fruit(p, k) for k in p.active_tips)
        counts.append((count, heads))
        item = book.frame(f"nectar-{i:02}", case)
        note = (
            f"m {case.amount:.2f}   /   i {p.stats.bloom_intensity:.2f}   /   {count} flowers, {heads} heads"
        )
        frames.append(replace(item, caption=note))
    assert counts[0][0] == counts[7][0] == 0 and 0 < counts[1][0] < counts[2][0]
    assert counts[5][0] > 0 and counts[7][1] > 0 and all(n for n, _ in counts[8:])
    book.layout(
        "nectar",
        "Light in the flower",
        "Moisture m and intensity i. The bottom row compares four more lineages.",
        frames,
        4,
        404,
    )


def growth(book: Book) -> None:
    """Pair each real checkpoint at the switch and through a later event."""
    runs = [
        (1, (0, 1, 2, 8, 47, 190, 402, 517)),
        (SEEDS[1], (0, 1, 2, 5, 42, 128, 358, 510)),
        (SEEDS[43], (0, 2, 3, 4, 25, 178, 370, 504)),
        (SEEDS[34], (0, 5, 6, 8, 32, 175, 356, 512)),
    ]
    labels = (
        "Dormant",
        "Wet seed",
        "First extension",
        "Seedling",
        "Young",
        "Branching",
        "Mature",
        "Later growth",
    )
    for run, (seed, timeline) in enumerate(runs, 1):
        frames = []
        life = start(seed)
        for j, t in enumerate(timeline):
            water = 1.0 if t else 0.0
            if t:
                life = life.advance(t - life.plant.step_count, water)
            plant = life.plant
            assert s.is_germ(plant) == (j < 2)
            if j == 2:
                assert t == timeline[1] + 1
            name = "Seed heads" if j == 7 and s.has_seeded(plant) else labels[j]
            case = Case(life, water, name)
            for method, version in (("before", "1.3"), ("lumenflow", "1.4")):
                im = book.frame(f"life-{run}-{j + 1}-{method}", case, method=method)
                n = len(plant.nodes)
                note = f"Step {t:,}    /    {n:,} {'node' if n == 1 else 'nodes'}"
                frames.append(Frame(im.image, f"{version}    {name}", note))
        book.layout(
            f"life-{run}",
            f"Out of the seed     /     {run} of 4",
            f"Seed {seed:016x}. Follow pairs across, then down. Dry at birth, then full water.",
            frames,
            4,
            352,
            2,
        )


def giants(book: Book) -> Frame:
    """Full archival PNGs and two indicated enlargements at each size."""
    page = sheet(
        "Three ages of a host",
        "Water 0.79, full spread. Native size on the left and two 3x details on the right.",
        3 * 480 + 2 * GAP,
        3 * 680 - 24,
    )
    old: Frame | None = None
    for i, (step, x, y, a, b) in enumerate(
        ((2688, 41, 90, 139, 234), (8760, 130, 88, 182, 232), (17520, 155, 110, 178, 232))
    ):
        life = standard(step)
        plant = life.plant
        if i == 0:
            _old_scars(book, life)
        assert plant.epiphyte
        n = len(plant.nodes)
        assert n == (11926, 37762, 71472)[i]
        case = Case(life, 0.79, "Old host and guest")
        old = book.frame(f"large-{n}", case, voice=1.0, keep=True)
        im = old.image
        top = HEAD + i * 680
        page.paste(im, (PAD, top))
        label(page, PAD, top + 610, f"{n:,} nodes    /    step {step:,}", 20, JADE)
        label(page, PAD, top + 638, f"Guest    /    {len(plant.epiphyte.structure.nodes):,} nodes", 17, MUTED)
        for j, (u, v, name) in enumerate(((x, y, "Crown"), (a, b, "Junction")), 1):
            left = PAD + j * (480 + GAP)
            crop = im.crop((u, v, u + 160, v + 200)).resize(SIZE, Image.Resampling.BICUBIC)
            page.paste(crop, (left, top))
            label(page, left, top + 610, name, 20, JADE)
            label(page, left, top + 638, f"3x    /    origin ({u}, {v})", 17, MUTED)
    assert old is not None
    book.save("large-details.jpg", page)
    return old


def _old_scars(book: Book, life: Life) -> None:
    """Keep the original large case and also follow its real dieback frontier."""
    frames = []
    n = len(life.plant.nodes)
    for dry in (0, 24, 144):
        body = life.advance(dry, 0) if dry else life
        p = body.plant
        count = s.dead_node_count(p)
        assert len(p.nodes) == n and bool(count) == bool(dry)
        case = Case(body, 0.79, "Drought on an old host")
        for method, name in (("before", "Jadeweave"), ("lumenflow", "Lumenflow")):
            frame = book.frame(f"dieback-{dry}-{method}", case, method=method, voice=1.0)
            note = f"{dry} dry steps    /    {count:,} dead host nodes"
            frames.append(Frame(frame.image, name, note))
        detail = frame.image.crop((41, 90, 201, 290))
        frames.append(Frame(detail, "Lumenflow detail", f"3x    /    {len(p.active_tips)} active host tips"))
    book.layout(
        "large-scars",
        "Death at the edge of a large crown",
        "Simulated drought on 11,926 nodes. Fixed display m 0.79, full spread, detail at (41, 90).",
        frames,
        3,
        480,
    )


def _luminance(image: Image.Image) -> dict[str, object]:
    # The same central window as test_firstlight, with a small-scale
    # contrast proxy. Any interpretation still requires looking at the art.
    core = image.crop((210, 192, 270, 258)).convert("L")
    residual = ImageChops.difference(core, core.filter(ImageFilter.GaussianBlur(1.35)))
    return {
        "mean": round(ImageStat.Stat(core).mean[0], 5),
        "luma248": sum(core.histogram()[248:]),
        "luma254": sum(core.histogram()[254:]),
        "detail": round(ImageStat.Stat(residual).mean[0], 5),
    }


def _shift(before: Image.Image, after: Image.Image) -> tuple[Image.Image, int]:
    diff = ImageChops.difference(before, after)
    a, b, c = diff.split()
    count = sum(ImageChops.lighter(a, ImageChops.lighter(b, c)).histogram()[1:])
    return diff, count


def firstlight(book: Book) -> None:
    """Compare every original review input, retaining all 144 hashes."""
    rng = random.Random("firstlight:review:1")
    width, height, left = 264, 334, 185
    for part in range(2):
        page = sheet(
            f"Inside the closed seed     /     {part + 1} of 2",
            "Crops at 2x. Each triplet shows v1, v2 and five times the absolute RGB difference.",
            left + 6 * (width + GAP) - GAP + 20,
            6 * (height + GAP) - GAP + 44,
        )
        for col, heading in enumerate(("v1", "v2", "Difference x5") * 2):
            x = PAD + left + col * (width + GAP) + 20 * (col // 3)
            m = 0.75 if col < 3 else 1.0
            label(page, x, HEAD + 2, f"{m:.2f}    /    {heading}", 19, GOLD)
        for i in range(6):
            row = part * 6 + i + 1
            seed = rng.getrandbits(63)
            name = f"{seed:016x}"
            y = HEAD + 44 + i * (height + GAP)
            label(page, PAD, y + 88, f"{row:02}", 25, GOLD)
            label(page, PAD, y + 132, name, 17, IVORY, left - 10)
            label(page, PAD, y + 181, "Changed pixels", 16, MUTED)
            for j, m in enumerate(MOISTURE):
                case = Case(start(seed), m, "Closed seed")
                old = book.frame(f"seed-{row:02}-{j + 1}-v1", case, method="before").image
                new = book.frame(f"seed-{row:02}-{j + 1}-v2", case).image
                a, b = book.frames[-2:]
                assert a["body_digest"] == b["body_digest"]
                diff, count = _shift(old, new)
                box = diff.getbbox()
                assert (a["png_sha256"] == b["png_sha256"]) == (m <= 0.4) == (box is None)
                record: dict[str, object] = dict(
                    seed_hex=name,
                    moisture=m,
                    unchanged=int(box is None),
                    pixels=count,
                    box_ltrb=" ".join(map(str, box)) if box else "",
                    v1=a["file"],
                    v2=b["file"],
                    v1_bytes=a["bytes"],
                    v2_bytes=b["bytes"],
                    v1_sha256=a["png_sha256"],
                    v2_sha256=b["png_sha256"],
                )
                for v, im in (("v1", old), ("v2", new)):
                    record.update({v + "_" + k: value for k, value in _luminance(im).items()})
                book.comparisons.append(record)
                if box is None:
                    continue
                assert box[0] >= 190 and box[1] >= 195 and box[2] <= 290 and box[3] <= 304
                enhanced = diff.point([min(255, i * 5) for i in range(256)] * 3)
                label(page, PAD, y + 210 + 28 * (j - 4), f"{m:.2f}    /    {count:,}", 17, JADE)
                for k, frame in enumerate((old, new, enhanced)):
                    x = PAD + left + ((j - 4) * 3 + k) * (width + GAP) + (j - 4) * 20
                    roi = frame.crop((174, 158, 306, 325))
                    page.paste(roi.resize((width, height), Image.Resampling.BICUBIC), (x, y))
                if row == 2 and m == 1:
                    book.layout(
                        "firstlight-scene",
                        "The limit of the correction",
                        "At full water the outer shell, orbit and water remain unchanged.",
                        [
                            Frame(old, "Firstlight v1", name),
                            Frame(new, "Firstlight v2", name),
                            Frame(enhanced, "Absolute difference x5", f"{count:,} changed pixels"),
                        ],
                        3,
                        480,
                    )
        book.save(f"firstlight-{part + 1}.jpg", page)


def _amplify(image: Image.Image, gain: int) -> Image.Image:
    return image.point([min(255, i * gain) for i in range(256)] * 3)


def diagnostics_pages(book: Book, rows: list[Case]) -> None:
    """Show direct emission and its losses before revealing any scattered light."""
    cases = (
        ("crown", Case(_dense(), 1.0, "Overlapping membranes"), 0.0),
        ("scars", replace(rows[5], subject="Scars and a surviving tip"), 1.0),
        ("guest", Case(_dead_host(), 0.89, "Constructed dead host and live guest"), 0.0),
    )
    details = []
    for name, case, voice in cases:
        key = f"light-{name}"
        old = book.frame(key + "-before", case, method="before", voice=voice)
        final = book.frame(key + "-after", case, voice=voice)
        trace = diagnostics.inspect(case.life.plant, case.amount, voice, final.image)
        if name != "crown":
            assert trace.mineral_marks and trace.silver.getbbox()
        assert trace.blocked.getbbox() and trace.visible.getbbox()
        record: dict[str, object] = dict(
            case=name, source=key + "-after.png", mineral_marks=trace.mineral_marks, mineral_sources=0
        )
        views = [
            ("guide", trace.guide, "Graph potential", "Jade to ivory, guest in blue, scars in slate", 1),
            ("material", trace.material, "Reflected material", "Ambient surface before direct light", 1),
            ("silver", trace.silver, "Dead wood", "Visible mineral material only", 1),
            ("raw", trace.raw, "Local sources", "Peak incoming light after local alpha", 2),
            ("blocked", trace.blocked, "Occluded light", "Peak direct light displaced by a later mark", 3),
            ("visible", trace.visible, "Visible sources", "Direct light after all occlusion", 2),
            ("diffuse", trace.diffuse, "Scattered light", "Both scales after their shoulders", 3),
        ]
        frames = [replace(old, title="Jadeweave", caption="Same body and camera inputs")]
        for code, im, title, note, gain in views:
            if book.full:
                im.save(book.full / f"{key}-{code}.png")
            record[code + "_pixels"] = sum(im.convert("L").histogram()[1:])
            record[code + "_rgb_sha256"] = hashlib.sha256(im.tobytes()).hexdigest()
            frames.append(
                Frame(
                    _amplify(im, gain) if gain > 1 else im, title + (f"    x{gain}" if gain > 1 else ""), note
                )
            )
        frames.append(replace(final, title="Lumenflow", caption="Unmodified production image"))
        book.lights.append(record)
        book.layout(
            key,
            case.subject,
            f"m {case.amount:.2f}, v {voice:.2f}. Wider strokes show support. Gains aid inspection.",
            frames,
            3,
            436,
        )
        # Common coordinates across all four observations in a row.
        x, y = {"crown": (146, 123), "scars": (104, 187), "guest": (126, 206)}[name]
        for im, title, gain in (
            (trace.raw, "Incoming", 2),
            (trace.blocked, "Blocked", 3),
            (trace.visible, "Visible", 2),
            (final.image, "Result", 1),
        ):
            region = im.crop((x, y, x + 160, y + 200))
            if gain > 1:
                region = _amplify(region, gain)
            details.append(
                Frame(
                    region, title + (f"    x{gain}" if gain > 1 else ""), f"{name.title()}    /    ({x}, {y})"
                )
            )
    book.layout(
        "light-detail",
        "Layers at a crossing",
        "Each row compares a 160 x 200 px region. Blocked shows light lost to later marks.",
        details,
        4,
        400,
    )


def alternatives(book: Book, rows: list[Case]) -> None:
    """Compare two distinct optical controls with the chosen treatment."""
    flowers = standard(360, 1)
    cases = (
        rows[0],
        Case(_dense(), 1.0, "Dense canopy"),
        Case(scarred(6, 7), 0.81, "Scarred crown"),
        Case(flowers, 0.86, "Full bloom"),
        Case(_young().advance(6, 0), 0.80, "Living, no tips"),
        Case(_young().advance(250, 0), 0.80, "Dead wood"),
        Case(standard(360), 0.0, "Dry stem"),
        replace(rows[11], amount=0.70),
        *(Case(flowers, water, "One flowering body") for water in (0.08, 0.15, 0.40, 0.86)),
    )
    for k in range(3):
        frames = []
        for i, case in enumerate(cases[k * 4 : k * 4 + 4]):
            v = 1.0 if k == 2 or case.subject in ("Living, no tips", "Dead wood") else 0.0
            for trial in VARIANTS:
                frame = book.frame(f"study-{k * 4 + i + 1}-{trial}", case, method=trial, voice=v)
                info = f"{case.subject}    /    m {case.amount:.2f}"
                frames.append(Frame(frame.image, trial.title(), info))
            if s.is_dead(case.life.plant):
                assert frames[-1].image == frames[-2].image == frames[-3].image
        book.layout(
            f"studies-{k + 1}",
            f"How far light travels     /     {k + 1} of 3",
            "Same body and full root spread throughout. Only the displayed water level changes."
            if k == 2
            else "Narrow filaments, broad light on opalescent membranes and the selected treatment.",
            frames,
            3,
            408,
        )


def heroes(book: Book, rows: list[Case], old: Frame) -> None:
    """Eight unaltered portraits and reductions at common viewing sizes."""
    stars = [
        ("first", rows[0], 0.0),
        ("vital", rows[4], 0.0),
        ("scars", rows[5], 0.0),
        ("roots", replace(rows[8], amount=0.78), 1.0),
        ("bloom", rows[9], 0.8),
        ("drought", replace(rows[7], amount=0.12, subject="Low water"), 0.84),
        ("silver", Case(_young().advance(250, 0), 0.40, "Dead wood"), 1.0),
    ]
    frames = [book.frame("hero-" + name, case, voice=v, keep=True) for name, case, v in stars] + [old]
    book.layout(
        "selection",
        "Eight portraits",
        "Full-size PNGs accompany these portraits. The final image is large-71472.png.",
        frames,
        4,
        392,
    )
    sizes = (240, 120, 96, 48)
    page = sheet(
        "Small windows",
        "Local previews at native scale. Widths are 240, 120, 96 and 48 px.",
        2 * 615 + 40,
        4 * 372 - 14,
    )
    for i, frame in enumerate(frames):
        y = HEAD + (i // 2) * 372
        x = PAD + (i % 2) * 655
        label(page, x, y + 321, frame.title, 19, JADE, 239)
        label(page, x + 260, y + 321, frame.caption, 16, MUTED, 345)
        for width in sizes:
            height = width * 5 // 4
            page.paste(resize(frame.image, width), (x, y + (300 - height) // 2))
            x += width + 24
    book.save("previews.png", page)


def generate(folder: Path, base: Path, full: Path | None) -> None:
    """Rebuild all plates, comparisons and evidence in clean destinations."""
    if not __debug__:
        raise RuntimeError("The review requires its input and pixel checks")
    root = baseline.verify(base)
    folder.mkdir(parents=True, exist_ok=False)
    if full:
        full.mkdir(parents=True, exist_ok=False)
    rows = jade.cases()
    book = Book(root, folder, full)
    baseline.archive(root, folder)
    matrix(book, rows)
    comparisons(book, rows)
    roots(book, rows)
    scars(book, rows)
    nectar(book, rows)
    diagnostics_pages(book, rows)
    alternatives(book, rows)
    growth(book)
    firstlight(book)
    heroes(book, rows, giants(book))
    corners(book)
    book.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--full", type=Path)
    args = parser.parse_args()
    generate(args.folder, args.base, args.full)
