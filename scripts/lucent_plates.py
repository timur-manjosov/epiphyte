"""Contact prints from the review and laboratory receipts. All labels stay outside the art."""

from __future__ import annotations

import hashlib
import io
import json
from dataclasses import dataclass
from pathlib import Path

from aureole_book import GAP, HEAD, PAD, sheet
from jadeweave_review import GOLD, IVORY, JADE, MUTED, label, resize
from lucent_prints import STAGES
from PIL import Image, ImageSequence

from lab import folio, validation
from lab.control import Report

PAIRS = ("vesper", "candidate")
TITLES = ("A    Vesper", "B    Exact", "C    Detail", "D    Lucent")
ENDS = ("Vesper", "Lucent")
LIVES = {
    "reed": ("dormant", "wet", "first-growth", "scarred", "death", "successor"),
    "fern": ("wet", "young", "drought", "tissue-loss", "tipless", "last"),
    "haze": ("first-growth", "young", "mature", "flowering", "seed-formation", "last"),
    "tide": ("dormant", "mature", "rings", "settlement", "guest", "last"),
}
EVENTS = ("stem", "single", "cups")
WIDTHS = (48, 96, 120, 240)


def verified(path: Path, rgb: str) -> Image.Image:
    """Check decoded RGB again at the point of use."""
    with Image.open(io.BytesIO(validation.read(path, 1 << 20)), formats=["PNG"]) as source:
        frame = source.convert("RGB")
    if hashlib.sha256(frame.tobytes()).hexdigest() != rgb:
        raise ValueError(f"{path.name} changed after validation")
    return frame


def playback(path: Path, times: tuple[int, ...]) -> list[Image.Image]:
    """Decode by presentation time in milliseconds, including merged intervals."""
    seen: list[Image.Image] = []
    end = 0
    with Image.open(io.BytesIO(validation.read(path, 1 << 20)), formats=["GIF"]) as source:
        for pic in ImageSequence.Iterator(source):
            start = end
            end += pic.info["duration"]
            seen.extend(pic.convert("RGB") for t in times if start <= t < end)
    if end != 3600 or len(seen) != len(times) or sorted(set(times)) != list(times):
        raise ValueError("Invalid one-pass GIF or sample time")
    return seen


@dataclass(frozen=True)
class Book:
    """The four arms and two checked laboratory profiles remain separate."""

    folder: Path
    studies: Path
    arms: Report
    profiles: Path
    evidence: Report

    def read(self, name: str, stage: str = "candidate", profile: str = "") -> Report:
        """Locate the original input, words and unaltered media records."""
        table = self.evidence[profile] if profile else self.arms
        row: Report = table[stage]["samples"][name]
        return row

    def image(self, name: str, stage: str = "candidate", profile: str = "") -> Image.Image:
        """Return the full decoded original, including the square format for a section."""
        parent = self.profiles / profile if profile else self.studies
        record = self.read(name, stage, profile)["image"]
        return verified(parent / stage / record["file"], record["rgb"])

    def native(self, name: str, stage: str, profile: str, key: str, dest: str) -> None:
        """Preserve the exact still or one-pass file, without re-encoding."""
        parent = self.profiles / profile if profile else self.studies
        record = self.read(name, stage, profile)[key]
        data = validation.read(parent / stage / record["file"], 1 << 20)
        if hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"{name} bytes changed after validation")
        with (self.folder / dest).open("xb") as file:
            file.write(data)

    def save(self, page: Image.Image, name: str) -> None:
        """Lossless for small samples and magnified details. Labelled panels use 4:4:4."""
        with (self.folder / name).open("xb") as out:
            if name.endswith(".png"):
                page.save(out, format="PNG", compress_level=7)
            else:
                page.save(out, format="JPEG", quality=92, subsampling=0, optimize=True)


def chronicle(book: Book) -> None:
    """One row per line. Use only post-commit portraits from the lifetime trials."""
    w, h = 264, 330
    left, pitch = 164, h + 100
    page = sheet(
        "Four lives in observed time",
        "Each row follows one lineage. Hours count only observed time. "
        "The square section shows a recorded year.",
        left + 6 * (w + GAP) - GAP,
        len(LIVES) * pitch - 32,
    )
    for row, (name, moments) in enumerate(LIVES.items()):
        y = HEAD + row * pitch
        plan = book.evidence["lifecycle"]["candidate"]["trials"]["life-" + name]
        label(page, PAD, y + 88, name.title(), 28, GOLD)
        label(page, PAD, y + 133, f"{len(plan['series']):,} hours", 18, IVORY)
        label(page, PAD, y + 160, f"{len(plan['events']):,} records", 17, MUTED)
        for col, moment in enumerate(moments):
            x = PAD + left + col * (w + GAP)
            key = name + "-" + moment
            sample = book.read(key, profile="lifecycle")
            hour = json.loads(sample["inputs"]["recipe"])["hour"]
            original = book.image(key, profile="lifecycle")
            original.thumbnail((w, h), Image.Resampling.LANCZOS)
            page.paste(original, (x, y + (h - original.height) // 2))
            label(page, x, y + h + 14, moment.replace("-", " ").capitalize(), 20, JADE, w)
            state = sample["biology"]
            text = f"{hour:,} h    /    generation {state['generation']}"
            label(page, x, y + h + 44, text, 17, MUTED, w)
    book.save(page, "lives.jpg")
    for key in ("reed-successor", "fern-scarred", "haze-flowering", "tide-rings", "tide-last"):
        book.native(key, "candidate", "lifecycle", "image", key + ".png")


def habits(book: Book) -> None:
    """Never infer equality of the first two rows from the reduced JPEGs."""
    w, h, left = 200, 250, 161
    pitch = h + GAP
    block = 4 * pitch + 68
    for part in range(4):
        page = sheet(
            f"Twelve crowns    /    {part + 1} of 4",
            "A and B are byte-identical. C changes the relief. D brings the plant closer. "
            "Columns vary display moisture only.",
            left + 6 * (w + GAP) - GAP,
            3 * block - 42,
        )
        for j in range(3):
            i = part * 3 + j + 1
            base = f"line-{i:02}-"
            body = book.read(base + "000")["biology"]
            y = HEAD + j * block
            label(page, PAD, y, f"Line   {i:02}", 23, GOLD)
            for col, step in enumerate(folio.WATER):
                x = PAD + left + col * (w + GAP)
                label(page, x, y, f"Water   {step / 100:.2f}", 18, JADE, w)
            for row, (stage, title) in enumerate(zip(STAGES, TITLES, strict=True)):
                top = y + 36 + row * pitch
                label(page, PAD, top + 84, title, 20, IVORY, left - GAP)
                label(page, PAD, top + 118, f"{body['nodes']:,} nodes", 16, MUTED)
                label(page, PAD, top + 143, f"{body['seed']:016x}", 14, MUTED, left - GAP)
                for col, level in enumerate(folio.WATER):
                    x = PAD + left + col * (w + GAP)
                    page.paste(resize(book.image(base + f"{level:03}", stage), w), (x, top))
        book.save(page, f"crowns-{part + 1}.jpg")


def stills(book: Book) -> None:
    """Hold the entire field, including the pools, on a common display grid."""
    pairs = (
        ("first", "First growth   /   no roots"),
        ("short", "Same body   /   voice 0.61"),
        ("full", "Same body   /   voice 1.00"),
        ("line-04-095", "Line 04   /   uneven crown"),
        ("line-12-000", "Line 12   /   dry fork"),
        ("dead", "Dead wood   /   voice 1.00"),
        ("wind", "Wind   /   11,926 + 266"),
        ("giant", "Still air   /   71,472 + 8,260"),
    )
    w, h = 416, 520
    col, row = 2 * w + GAP + 36, h + 72
    page = sheet(
        "The distance to the water",
        "Vesper on the left of each pair. Lucent on the right. "
        "The two voices above the threshold extend the roots without moving the first shoot.",
        2 * col - 36,
        4 * row - 28,
    )
    for i, (name, caption) in enumerate(pairs):
        x, y = PAD + (i % 2) * col, HEAD + i // 2 * row
        label(page, x, y, caption, 20, JADE, 2 * w)
        for j, stage in enumerate(PAIRS):
            page.paste(resize(book.image(name, stage), w), (x + j * (w + GAP), y + 36))
    book.save(page, "water.jpg")
    for case in ("dense", "giant"):
        for stage, title in zip(PAIRS, ENDS, strict=True):
            book.native(case, stage, "", "image", f"{case}-{title.lower()}.png")


def close(book: Book) -> None:
    """Pixel repeats from exact rectangles in the delivered portraits, with no sharpening."""
    cuts = (
        ("dense", "Membrane", (140, 69), (133, 80)),
        ("dense", "Overlap", (248, 107), (258, 124)),
        ("dense", "Wood", (153, 202), (143, 231)),
        ("scar", "Old cuts", (189, 202), (191, 227)),
        ("giant", "Guest", (182, 237), (183, 266)),
    )
    w, h, z = 152, 113, 3
    left, pitch = 166, h * z + 18
    page = sheet(
        "Reading the surface",
        "Each sample is 152 by 113 source pixels at three times size. "
        "Coordinates mark the upper left in the 480 by 600 still.",
        left + 3 * (w * z + GAP) - GAP,
        5 * pitch + 32,
    )
    for j, title in enumerate(("A and B    /    original", "C    /    new relief", "D    /    new camera")):
        label(page, PAD + left + j * (w * z + GAP), HEAD, title, 20, JADE)
    for i, (name, what, a, d) in enumerate(cuts):
        y = HEAD + 42 + i * pitch
        label(page, PAD, y + 87, what, 21, GOLD, left - GAP)
        label(page, PAD, y + 124, name.capitalize(), 18, IVORY)
        for row, (caption, xy) in enumerate((("A to C", a), ("D", d))):
            label(page, PAD, y + 170 + row * 24, f"{caption}    {xy[0]}, {xy[1]}", 16, MUTED, left - GAP)
        for j, stage in enumerate(("vesper", "detail", "candidate")):
            x0, y0 = d if j == 2 else a
            sample = book.image(name, stage).crop((x0, y0, x0 + w, y0 + h))
            page.paste(
                sample.resize((w * z, h * z), Image.Resampling.NEAREST), (PAD + left + j * (w * z + GAP), y)
            )
    book.save(page, "surface.png")


def miniatures(book: Book) -> None:
    """Lossless local reductions, including the faintest dry forks."""
    names = ("first", "young", "dense", "line-07-000", "line-11-000", "dead", "single", "giant")
    left = 183
    row = 300 + 18
    pitch = sum(2 * w + GAP + 32 for w in WIDTHS)
    page = sheet(
        "At reading distance",
        "Each pair shows Vesper then Lucent. Inspect at 100%. "
        "These local Lanczos reductions do not predict a particular client.",
        left + pitch - 32,
        48 + len(names) * row - 18,
    )
    x = PAD + left
    for w in WIDTHS:
        label(page, x, HEAD, f"{w} px", 20, GOLD)
        x += 2 * w + GAP + 32
    for i, name in enumerate(names):
        x, y = PAD + left, HEAD + 48 + row * i
        subject = {
            "line-07-000": "Dry line 07",
            "line-11-000": "Dry line 11",
            "single": "One flower",
            "giant": "Old host",
            "first": "First growth",
        }.get(name, name.capitalize())
        label(page, PAD, y + 115, subject, 20, IVORY, left - GAP)
        label(page, PAD, y + 148, "Vesper   /   Lucent", 16, MUTED, left - GAP)
        for w in WIDTHS:
            for j, stage in enumerate(PAIRS):
                frame = book.image(name, stage, "standard" if name == "single" else "")
                sample = resize(frame, w)
                page.paste(sample, (x + j * (w + GAP), y + (300 - sample.height) // 2))
            x += 2 * w + GAP + 32
    book.save(page, "sizes.png")

    # Show every 48 px pair in line order, including ties and losses.
    page = sheet(
        "Every line at 48 pixels",
        "Each pair reads Vesper, then Lucent. Only display moisture varies across a row.",
        115 + 6 * 142,
        12 * 77 + 28,
    )
    for col, level in enumerate(folio.WATER):
        x = PAD + 115 + 142 * col
        label(page, x, HEAD, f"{level / 100:.2f}", 17, GOLD)
        for i in range(12):
            y = HEAD + 40 + i * 77
            if col == 0:
                label(page, PAD, y + 22, f"Line   {i + 1:02}", 17, JADE)
            name = f"line-{i + 1:02}-{level:03}"
            for j, stage in enumerate(PAIRS):
                page.paste(resize(book.image(name, stage), 48), (x + 54 * j, y))
    book.save(page, "small.png")


def sections(book: Book) -> None:
    """The first cut is observed. All remaining sections are optical controls."""
    examples = (
        ("tide-rings", "Tide   /   observed hour 913"),
        ("years-morning", "One year   /   vitality 0.71"),
        ("years-opening", "Two years   /   0.05 and 0.95"),
        ("years-jade", "Seven years   /   one scar"),
        ("years-low", "Eight years   /   all 0.05"),
        ("years-high", "Same seed   /   all 0.94"),
        ("years-scar", "All 0.94   /   one scar"),
        ("years-other", "All 0.94   /   another seed"),
        ("years-long", "52 years   /   periodic loss"),
        ("years-many", "350 years   /   no loss"),
    )
    w = 370
    col, row = 2 * w + GAP + 40, w + 78
    page = sheet(
        "A record in the grain",
        "Original section on the left of each pair. Lucent on the right. "
        "Tide is a recorded year. The other nine inputs are constructed controls.",
        2 * col - 40,
        5 * row - 28,
    )
    for i, (name, caption) in enumerate(examples):
        x, y = PAD + (i % 2) * col, HEAD + i // 2 * row
        label(page, x, y, caption, 20, JADE, 2 * w)
        for j, stage in enumerate(PAIRS):
            original = book.image(name, stage, "lifecycle" if i == 0 else "")
            view = original.resize((w, w), Image.Resampling.LANCZOS)
            page.paste(view, (x + j * (w + GAP), y + 38))
    book.save(page, "sections.jpg")


def openings(book: Book) -> None:
    """Copy both unedited GIFs and print actual samples beside each final PNG."""
    w, h, left = 244, 305, 174
    times = (0, 870, 1550, 2060, 3000)
    step = h + GAP
    page = sheet(
        "The brief opening",
        "Decoded GIF samples by elapsed time. The last column is the separate static PNG. "
        "These local studies grant no publication permission.",
        left + 6 * (w + GAP) - GAP,
        6 * step + 2 * 22 + 40,
    )
    for j, title in enumerate([*(f"{t:,} ms" for t in times), "Static"]):
        label(page, PAD + left + j * (w + GAP), HEAD, title, 20, JADE)
    for i, name in enumerate(EVENTS):
        for j, (stage, title) in enumerate(zip(PAIRS, ENDS, strict=True)):
            y = HEAD + 46 + (2 * i + j) * step + i * 22
            label(page, PAD, y + 102, ("First growth", "One flower", "A flowering")[i], 20, GOLD, left - GAP)
            label(page, PAD, y + 142, title, 17, MUTED)
            dest = name + "-" + title.lower() + ".gif"
            book.native(name, stage, "standard", "motion", dest)
            frames = playback(book.folder / dest, times)
            frames.append(book.image(name, stage, "standard"))
            for k, frame in enumerate(frames):
                page.paste(resize(frame, w), (PAD + left + k * (w + GAP), y))
    book.save(page, "openings.jpg")


def generate(book: Book) -> None:
    """Produce the compact visual selection without changing any source file."""
    for make in (chronicle, habits, stills, close, miniatures, sections, openings):
        make(book)
