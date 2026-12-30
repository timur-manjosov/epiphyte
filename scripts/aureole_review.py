"""Build the Aureole review using unedited production PNGs and a pinned 1.4 export.

    python scripts/aureole_review.py OUT --base ../base [--full ALL_PNGS]

Use fresh directories. All labels, crops, channel views, treatment studies
and magnifications belong to this single-threaded review process only.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import aureole_baseline as baseline
import aureole_diagnostics as audit
import aureole_lineage as lineage
import jadeweave_review as jade
from aureole_book import GAP, HEAD, PAD, Book, sheet
from aureole_study import ROOTED, VARIANTS
from jadeweave_review import GOLD, IVORY, JADE, MOISTURE, MUTED, Case, Frame, label, resize
from jadeweave_study import Life, scarred, standard, start
from lumenflow_review import _dead_host, _dense, _young

import structure as s
from jadeweave import SIZE, anatomy

Shots = list[tuple[Case, float]]


def phases(book: Book, examples: Shots) -> None:
    """Hold all tissue, water, particles and geometry steady as the sky changes."""
    frames = []
    for i, (case, voice) in enumerate(examples, 1):
        for q in range(4):
            shot, _ = book.observe(f"sky-{i}-{q}", case, voice=voice, phase=q)
            title = f"Phase {q}    /    {case.subject}"
            frames.append(Frame(shot.image, title, f"Water {case.amount:.2f}     /     voice {voice:.2f}"))
        for key in ("png_sha256", "fingerprint"):
            assert len({r[key] for r in book.frames[-4:]}) == 4
        for key in ("halo_sha256", "body_digest"):
            assert len({r[key] for r in book.frames[-4:]}) == 1
        for key in book.diagnostics[-1].keys() - {"file"}:
            assert len({r[key] for r in book.diagnostics[-4:]}) == 1, key
    book.layout(
        "phases",
        "Light across the year",
        "UTC quarters in order. Each row has identical material, direct light and reflection.",
        frames,
        4,
        360,
    )


def matrix(book: Book, cases: list[Case]) -> None:
    """Verify camera, orbit and water invariants in 72 full-production exposures."""
    width, height, left = 280, 350, 206
    for part in range(2):
        page = sheet(
            f"Water and habit     /     {part + 1} of 2",
            "Every row holds the body fixed. Only display moisture changes. Phase 0, still air, no roots.",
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
            label(page, PAD, y + 232, f"{s.dead_node_count(p):,} dead", 17, MUTED)
            for j, m in enumerate(MOISTURE):
                shot, trace = book.observe(f"matrix-{row + 1:02}-{j + 1}", replace(case, amount=m))
                if not m:
                    assert not trace.plate.visible.getbbox() and not trace.mirror.light.getbbox()
                page.paste(resize(shot.image, width), (PAD + left + j * (width + GAP), y))
            for key in ("body_digest", "halo_sha256"):
                assert len({r[key] for r in book.frames[-6:]}) == 1
            for key in ("halo_x", "halo_y", "radius", "wave_sha256"):
                assert len({r[key] for r in book.diagnostics[-6:]}) == 1
        book.save(f"matrix-{part + 1}.jpg", page)


def comparisons(book: Book, rows: list[Case], old: Life) -> None:
    """Repeat Lumenflow's twelve paired snapshots, including the dry seed heads."""
    examples: Shots = [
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
        (Case(old, 0.70, "Old host and guest"), 1.0),
        (Case(_young().advance(250, 0), 0.66, "Dead wood"), 1.0),
    ]
    frames = []
    controls = sheet(
        "Return to the old room",
        "Matched 240 x 170 crops at 2x. The same 1.4 background, lens and scatter isolate 8-bit rounding.",
        3 * 498 - 18,
        4 * 410 + 14,
    )
    for i, heading in enumerate(("1.7    /    direct", "1.7    /    separated", "Absolute error x64")):
        label(controls, PAD + i * 498, HEAD, heading, 21, GOLD)
    crops = {3: (133, 87), 8: (120, 67), 11: (135, 287), 12: (121, 186)}
    for i, (case, v) in enumerate(examples, 1):
        n = len(case.life.plant.nodes)
        note = f"{n:,} nodes    /    m {case.amount:.2f}    /    v {v:.2f}"
        a, b, neutral = lineage.pair(book, f"pair-{i:02}", case, v)
        for tag, shot in zip(("1.4", "1.7"), (a, b), strict=True):
            frames.append(Frame(shot.image, f"{tag}    {case.subject}", note))
        if i in crops:
            assert neutral is not None
            x, y = crops[i]
            row = HEAD + 44 + 410 * list(crops).index(i)
            direct = audit.unseparated(case.life.plant, case.amount, v, False)
            assert audit.digest(direct) == book.neutral[-1]["unseparated_sha256"]
            delta = ImageChops.difference(direct, neutral)
            for col, image in enumerate((direct, neutral, _boost(delta, 64))):
                crop = image.crop((x, y, x + 240, y + 170))
                controls.paste(crop.resize((480, 340), Image.Resampling.NEAREST), (PAD + col * 498, row))
            label(controls, PAD, row + 355, f"{i:02}    {case.subject}    /    ({x}, {y})", 19, JADE, 480)
            label(controls, PAD + 498, row + 355, note, 18, MUTED, 480)
            label(
                controls, PAD + 996, row + 355, f"Whole portrait peak    {audit.peak(delta)} / 255", 18, MUTED
            )
    book.save("neutral.png", controls)
    for k in range(2):
        book.layout(
            f"paired-{k + 1}",
            f"Lumenflow and Aureole     /     {k + 1} of 2",
            "Left in each pair is 1.4. The complete body, moisture m and voice input v match.",
            frames[12 * k : 12 * (k + 1)],
            4,
            396,
            2,
        )
    small_pairs(book, frames)


def small_pairs(book: Book, frames: list[Frame]) -> None:
    """Keep enough separation to read the old and new silhouettes in pairs."""
    assert len(frames) == 24
    page = sheet(
        "Two portraits, three scales",
        "Lumenflow on the left of each pair. Aureole on the right. Native widths 120, 96 and 48 px.",
        3 * 620 - 38,
        4 * 246 - 25,
    )
    for i in range(12):
        x, y = PAD + (i % 3) * 620, HEAD + (i // 3) * 246
        a, b = frames[2 * i : 2 * i + 2]
        name = a.title.removeprefix("1.4    ")
        label(page, x, y + 165, f"{i + 1:02}    {name}", 19, JADE, 570)
        label(page, x, y + 192, a.caption, 16, MUTED, 570)
        for width in (120, 96, 48):
            height = width * 5 // 4
            for frame in (a, b):
                page.paste(resize(frame.image, width), (x, y + (150 - height) // 2))
                x += width + 6
            x += 12
    book.save("paired-small.png", page)


def _boost(image: Image.Image, gain: int) -> Image.Image:
    return image.point([min(i * gain, 255) for i in range(256)] * 3)


def diagnostics(book: Book, examples: Shots) -> None:
    """Five work planes and the actual strips at successive stages of reflection."""
    for i, (case, v) in enumerate(examples, 1):
        p = case.life.plant
        frame, trace = book.observe(f"optics-{i}", case, voice=v)
        page = sheet(
            f"Light on water     /     {case.subject}",
            f"Seed {p.seed:016x}     /     {len(p.nodes):,} nodes     /     water {case.amount:.2f}"
            f"     /     voice {v:.2f}     /     Channels on black. Only labelled views have gain.",
            1748,
            1154,
        )
        plate = trace.plate
        direct = plate.transfer().lit
        planes = (
            ("Material", trace.plane(plate.surface)),
            ("Coverage", trace.plane(plate.coverage)),
            ("Visible emission", trace.plane(plate.visible)),
            ("Scatter x3", _boost(trace.subject.diffuse, 3)),
            ("Lit tissue", trace.plane(direct)),
        )
        for j, (name, image) in enumerate(planes):
            x = PAD + j * 352
            label(page, x, HEAD, name, 20, GOLD)
            page.paste(resize(image, 340), (x, HEAD + 33))
        top = HEAD + 495
        page.paste(frame.image, (PAD, top))
        label(page, PAD, top + 615, "Final portrait    /    480 x 600", 20, JADE)
        material, light = trace.mirror.material, trace.mirror.light
        m_peak, l_peak = audit.peak(material), audit.peak(light)
        strips = (
            ("01    Projected material", trace.material),
            ("02    Projected light increment x3", _boost(trace.light, 3)),
            ("03    Combined source", trace.compressed),
            ("04    Horizontal displacement", trace.shifted()),
            (f"05    Softened material x4    /    peak {m_peak}", _boost(material, 4)),
            (f"06    Softened light x4    /    peak {l_peak}", _boost(light, 4)),
            ("07    Attenuated reflection", ImageChops.add(material, light)),
            ("08    In the pool", trace.pool(p.seed, 0)),
        )
        for j, (title, strip) in enumerate(strips):
            x, y = PAD + 516 + (j % 2) * 626, top + (j // 2) * 164
            label(page, x, y, title, 19, JADE)
            page.paste(strip.resize((600, 115), Image.Resampling.BICUBIC), (x, y + 31))
        book.save(f"optics-{i}.jpg", page)


def special(book: Book, rows: list[Case]) -> None:
    """Expose the real signals behind nine difficult portraits, including a constructed edge."""
    young = _young()
    cases = [
        replace(rows[3], amount=0.0, subject="Dry canopy"),
        rows[5],
        Case(young.advance(6, 0), 0.92, "Living wood without tips"),
        Case(young.advance(250, 0), 1.0, "Entirely dead"),
        replace(rows[6], amount=1.0, subject="Wet scars"),
        replace(rows[6], amount=0.0, subject="Dry scars"),
        rows[9],
        replace(rows[10], amount=0.21),
        Case(_dead_host(), 0.83, "Live guest on a dead host *"),
    ]
    page = sheet(
        "Silver, scars and seeds",
        "Full spread. Strips show reflected material M and reflected light L at 4x gain. "
        "* Only the last host is constructed.",
        3 * 480 + 2 * 36,
        3 * 803 - 32,
    )
    for i, case in enumerate(cases):
        frame, trace = book.observe(f"tissue-{i + 1}", case, voice=1.0)
        x, y = PAD + (i % 3) * 516, HEAD + (i // 3) * 803
        p = case.life.plant
        title = f"{i + 1:02}    {case.subject}    /    m {case.amount:.2f}"
        label(page, x, y, title, 20, GOLD, 480)
        page.paste(resize(frame.image, 384), (x + 48, y + 33))
        material, light = trace.mirror.material, trace.mirror.light
        assert material.getbbox()
        assert bool(light.getbbox()) == bool(trace.plate.visible.getbbox()) == (i not in (0, 3, 5))
        if i == 2:
            assert not s.is_dead(p) and not p.active_tips
        if i == 6:
            assert book.frames[-1]["flowers"]
        if i == 7:
            assert book.frames[-1]["seed_heads"]
        for j, (tag, strip) in enumerate((("M", material), ("L", light))):
            h = y + 523 + 127 * j
            label(page, x, h, f"{tag}    /    peak {audit.peak(strip)}", 16, JADE)
            page.paste(_boost(strip, 4), (x, h + 24))
    book.save("tissue.jpg", page)


def roots(book: Book, rows: list[Case]) -> None:
    """Use a fixed camera within each row. Neither the pool nor the halo follows spread."""
    values = (0.0, 0.5, 0.51, 2 / 3, 5 / 6, 1.0)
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
    side, left, height = 260, 183, 316
    page = sheet(
        "The distance to the water",
        "Actual size. Voice v controls root spread r. The first two columns are byte-identical.",
        left + 6 * (side + GAP) - GAP,
        8 * (height + GAP) + 60 - GAP,
    )
    for j, v in enumerate(values):
        x = PAD + left + j * (side + GAP)
        label(page, x, HEAD, f"v    {v:.4f}", 20, GOLD)
        label(page, x, HEAD + 29, f"r    {s.root_spread(v):.4f}", 17, JADE)
    for i, case in enumerate(cases):
        top = HEAD + 60 + i * (height + GAP)
        wind = i in (2, 4, 5)
        label(page, PAD, top + 26, case.subject, 18, IVORY, left - 12)
        label(page, PAD, top + 58, f"Water {case.amount:.2f}", 17, JADE)
        label(page, PAD, top + 93, "Wind" if wind else "Still", 17, MUTED)
        bare = None
        for j, v in enumerate(values):
            frame, trace = book.observe(f"root-{i + 1}-{j + 1}", case, voice=v, wind=wind)
            pool = trace.subject.frame
            x = max(0, min(480 - side, round(pool.water_x - side / 2)))
            if bare is None:
                bare = frame.image
                label(page, PAD, top + 127, f"Pool x {pool.water_x:.1f}", 17, MUTED)
            delta = ImageChops.difference(bare, frame.image).getbbox()
            if delta:
                # The cut must include all root changes, including their
                # direct, diffuse and reflected light, for every spread.
                assert x <= delta[0] and delta[2] <= x + side and delta[1] >= 600 - height
            crop = frame.image.crop((x, 600 - height, x + side, 600))
            page.paste(crop, (PAD + left + j * (side + GAP), top))
        for key in ("wave_sha256", "halo_x", "halo_y", "radius"):
            assert len({r[key] for r in book.diagnostics[-6:]}) == 1
        for key in ("fingerprint", "png_sha256"):
            assert book.frames[-6][key] == book.frames[-5][key] != book.frames[-1][key]
    book.save("roots.png", page)


def giants(book: Book, old: Life, oldest: Life) -> None:
    """Three native portraits. Centre each guest cut on the actual attachment."""
    page = sheet(
        "From canopy to water",
        "Three ages of one seed at water 0.79 and full spread. Native portrait, two 3x details and pool.",
        3 * 480 + 360 + 3 * GAP,
        3 * 682 - 20,
    )
    for i, (life, n, guest, crown) in enumerate(
        (
            (old, 11926, 266, (61, 90)),
            (standard(8760), 37762, 3563, (134, 83)),
            (oldest, 71472, 8260, (156, 100)),
        )
    ):
        p = life.plant
        assert p.epiphyte
        assert (len(p.nodes), len(p.epiphyte.structure.nodes)) == (n, guest)
        row = Case(life, 0.79, "Host and guest")
        frame, trace = book.observe(f"large-{n}", row, voice=1.0, keep=True)
        im = frame.image
        y = HEAD + i * 682
        page.paste(im, (PAD, y))
        label(page, PAD, y + 613, f"{n:,} nodes    /    step {p.step_count:,}", 20, JADE)
        label(page, PAD, y + 642, f"Guest    /    {guest:,} nodes", 17, MUTED)
        # Review-only annotation. No second anatomical pass in the renderer.
        main = anatomy.project(anatomy.analyse(p, s.genome_from_seed(p.seed)), row.amount, False)[0]
        u, v = trace.subject.frame.point(main.at(p.epiphyte.host_node_id))
        anchor = round(u - 80), round(v - 118)
        for j, (name, (x, t)) in enumerate((("Crown", crown), ("Junction", anchor)), 1):
            assert 0 <= x <= 320 and 0 <= t <= 400
            detail = im.crop((x, t, x + 160, t + 200))
            left = PAD + j * (480 + GAP)
            page.paste(detail.resize(SIZE, Image.Resampling.BICUBIC), (left, y))
            label(page, left, y + 613, name, 20, JADE)
            label(page, left, y + 642, f"3x    /    origin ({x}, {t})", 17, MUTED)
        left = PAD + 3 * (480 + GAP)
        x = round(trace.subject.frame.water_x - 120)
        assert 0 <= x <= 240
        foot = im.crop((x, 200, x + 240, 600))
        page.paste(foot.resize((360, 600), Image.Resampling.BICUBIC), (left, y))
        label(page, left, y + 613, "Roots and reflection", 20, JADE)
        label(page, left, y + 642, f"1.5x    /    origin ({x}, 200)", 17, MUTED)
    book.save("large-details.jpg", page)

    frames = []
    for dry in (0, 24, 144):
        state = old.advance(dry, 0) if dry else old
        count = s.dead_node_count(state.plant)
        assert len(state.plant.nodes) == 11926 and bool(count) == bool(dry)
        example = Case(state, 0.79, "Drought on the mature host")
        shot, trace = book.observe(f"dieback-{dry}", example, voice=1.0)
        note = f"{count:,} dead host nodes"
        frames.append(Frame(shot.image, f"{dry} dry steps", note))
        light = _boost(trace.plane(trace.plate.visible), 3)
        for title, image in (("Tissue", shot.image), ("Direct emission x3", light)):
            detail = image.crop((61, 90, 221, 290))
            frames.append(Frame(detail, title, "3x    /    origin (61, 90)"))
    book.layout(
        "large-scars",
        "Dieback at the edge",
        "11,926 host nodes. Display moisture 0.79, full spread. Only the simulated drought varies.",
        frames,
        3,
        480,
    )


def alternatives(book: Book, old: Life, oldest: Life) -> None:
    """Compare the same nine biological cases and inputs as the treatment benchmark."""
    entries = [
        ("first", Case(start(1).advance(2, 1), 1.0, "First extension")),
        ("dense", Case(_dense(), 1.0, "Dense canopy")),
        ("bloom", Case(standard(360, 1), 0.86, "Bloom")),
        ("tipless", Case(_young().advance(6, 0), 0.8, "Wood without tips")),
        ("dry", Case(standard(360), 0.0, "Dry canopy")),
        ("dead", Case(_young().advance(250, 0), 0.8, "Dead wood")),
        ("scar", Case(scarred(6, 7), 0.81, "Scarred crown")),
        ("11926", Case(old, 0.70, "Mature host")),
        ("71472", Case(oldest, 0.70, "Old host")),
    ]
    for part in range(3):
        frames = []
        for tag, case in entries[part * 3 : (part + 1) * 3]:
            v = float(tag in ROOTED)
            note = f"{len(case.life.plant.nodes):,} nodes     /     m {case.amount:.2f}     /     v {v:.2f}"
            for style in VARIANTS:
                frame = book.frame(f"study-{tag}-{style}", case, method=style, voice=v)
                frames.append(Frame(frame.image, f"{style.title()}    /    {case.subject}", note))
            assert len({r["png_sha256"] for r in book.frames[-3:]}) == 3
        book.layout(
            f"study-{part + 1}",
            f"Three rooms for the same life     /     {part + 1} of 3",
            "The two left columns are offline studies. Only the last column ships in the bot.",
            frames,
            3,
            448,
        )


def heroes(book: Book, rows: list[Case], oldest: Life) -> None:
    """Nine full portraits and lossless thumbnails of their exact RGB pixels."""
    choices = [
        ("first", rows[0], 0.0, 0),
        ("fork", rows[1], 0.0, 2),
        ("bloom", Case(standard(360, 1), 0.86, "Full bloom"), 0.9, 0),
        ("asymmetry", rows[8], 0.90, 3),
        ("roots", rows[2], 1.0, 1),
        ("scars", Case(scarred(6, 7), 0.81, "Scarred crown"), 0.0, 2),
        ("dry", replace(rows[3], amount=0.0, subject="Dry canopy"), 0.0, 3),
        ("silver", Case(_young().advance(250, 0), 0.8, "Dead wood"), 1.0, 0),
        ("host", Case(oldest, 0.70, "Old host and guest"), 1.0, 1),
    ]
    frames = []
    for key, case, v, q in choices:
        shot = book.frame("hero-" + key, case, voice=v, phase=q, keep=True)
        n = len(case.life.plant.nodes)
        note = f"{n:,} nodes    /    m {case.amount:.2f}    /    v {v:.2f}    /    q {q}"
        frames.append(Frame(shot.image, case.subject, note))
    book.layout(
        "selection",
        "A world around a living soul",
        "Nine portraits at actual size. Moisture m, voice input v and UTC quarter q (0 to 3).",
        frames,
        3,
        480,
    )
    page = sheet(
        "Small windows",
        "Local reductions at native size. Widths 240, 120, 96 and 48 px. Client display sizes vary.",
        3 * 596 - 32,
        3 * 382 - 18,
    )
    for i, frame in enumerate(frames):
        x, y = PAD + (i % 3) * 596, HEAD + (i // 3) * 382
        label(page, x, y + 317, frame.title, 19, JADE)
        label(page, x, y + 344, frame.caption, 16, MUTED)
        for width in (240, 120, 96, 48):
            height = width * 5 // 4
            page.paste(resize(frame.image, width), (x, y + (300 - height) // 2))
            x += width + 20
    book.save("previews.png", page)


def corners(book: Book) -> None:
    """Project and audit all 512 endpoint combinations through the full painter."""
    page = sheet(
        "Nine genes at their limits",
        "Index = row + column. Each seed grew 45 steps in full water. Full roots, wind on, 48 x 60 px.",
        60 + 32 * 54 - 6,
        40 + 16 * 66 - 6,
    )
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
        shot, trace = book.observe(f"corner-{index:03}", case, voice=1.0, wind=True)
        assert trace.mirror.material.getbbox() and trace.mirror.light.getbbox()
        margin = book.diagnostics[-1]["edge_margin"]
        assert isinstance(margin, int) and margin > 0
        page.paste(resize(shot.image, 48), (x, y))
    book.save("corners.png", page)


def generate(folder: Path, base: Path, full: Path | None) -> None:
    """Make all evidence in fresh destinations, refusing unverified source trees."""
    if not __debug__:
        raise RuntimeError("The review requires its input and pixel checks")
    root = baseline.verify(base)
    folder.mkdir(parents=True, exist_ok=False)
    if full:
        full.mkdir(parents=True, exist_ok=False)
    book = Book(root, folder, full)
    rows = jade.cases()
    old, oldest = rows[-1].life, standard(17520)
    dead = Case(_young().advance(250, 0), 0.8, "Dead wood")
    heroes(book, rows, oldest)
    comparisons(book, rows, oldest)
    matrix(book, rows)
    lineage.orbits(book, rows)
    lineage.families(book)
    lineage.growth(book)
    # The first hero also serves as step two of the opening triptych.
    frames = {row["file"]: row for row in book.frames}
    for key in ("body_digest", "fingerprint", "png_sha256"):
        assert frames["hero-first.png"][key] == frames["life-1-3-aureole.png"][key]
    diagnostics(book, [(rows[2], 1.0), (dead, 1.0), (rows[11], 1.0)])
    special(book, rows)
    phases(book, [(rows[0], 0.0), (rows[5], 1.0), (rows[9], 0.90), (dead, 1.0)])
    roots(book, rows)
    giants(book, old, oldest)
    alternatives(book, old, oldest)
    lineage.regression(book)
    corners(book)
    book.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--full", type=Path)
    args = parser.parse_args()
    generate(args.folder, args.base, args.full)
