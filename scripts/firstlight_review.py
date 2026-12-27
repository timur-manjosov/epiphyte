"""Generate a synthetic Firstlight gallery. Run from the root with a new output directory."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import random
import sys
from dataclasses import asdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))

import firstlight
import render
import structure

MOISTURE = (0.0, 0.08, 0.15, 0.40, 0.75, 1.0)
INK, GOLD, JADE, IVORY = "#081623", "#ebd19a", "#97d9c5", "#e7f2ef"
Frame = tuple[Image.Image, str]


def label(page: Image.Image, xy: tuple[int, int], text: str, size: int, color: str = IVORY) -> None:
    ImageDraw.Draw(page).text(xy, text, font=ImageFont.load_default(size=size), fill=color)


def contact(path: Path, title: str, subtitle: str, frames: list[Frame], cols: int, width: int) -> None:
    """Captions and headings are outside the actual images."""
    h = width * 5 // 4
    page = Image.new("RGB", (cols * (width + 12) + 52, (len(frames) // cols) * (h + 50) + 126), INK)
    label(page, (32, 18), "FIRSTLIGHT     /     " + title, 26, GOLD)
    label(page, (32, 59), subtitle, 17, JADE)
    for i, (frame, caption) in enumerate(frames):
        x, y = 32 + (i % cols) * (width + 12), 106 + (i // cols) * (h + 50)
        page.paste(frame.resize((width, h), Image.Resampling.LANCZOS), (x, y))
        label(page, (x, y + h + 8), caption, 15)
    page.save(path)


def decode(png: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(png))
    image.load()
    return image


def portrait(plant: structure.Structure, m: float, legacy: bool = False) -> bytes:
    draw = render.render_legacy if legacy else render.render
    return draw(plant, m, structure.genome_from_seed(plant.seed)).getvalue()


def matrix(folder: Path, seeds: list[int]) -> None:
    (folder / "matrix").mkdir()
    page = Image.new("RGB", (1550, 12 * 285 + 155), INK)
    label(page, (32, 23), "FIRSTLIGHT     /     Twelve seeds in still water", 32, GOLD)
    label(page, (32, 73), "Rows hold identity fixed. Reading across increases moisture only.", 20, JADE)
    label(page, (32, 117), "Seed  /  hex", 16, GOLD)
    for col, m in enumerate(MOISTURE):
        label(page, (232 + 216 * col, 113), f"{chr(65 + col)}     {m:.2f}", 20, GOLD)
    with (folder / "matrix.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "file",
                "seed_hex",
                "moisture",
                "emission",
                "bytes",
                "width",
                "height",
                "sha256",
                *list(asdict(firstlight.identity(0)))[1:],
            ]
        )
        for i, seed in enumerate(seeds):
            y = 153 + i * 285
            label(page, (32, y + 100), f"{i + 1:02d}", 18, JADE)
            label(page, (32, y + 127), f"{seed:016x}", 18)
            for col, m in enumerate(MOISTURE):
                data = portrait(structure.germinate(seed), m)
                name = f"matrix/{seed:016x}-{m:.2f}.png"
                (folder / name).write_bytes(data)
                im = decode(data)
                page.paste(im.resize((208, 260), Image.Resampling.LANCZOS), (232 + 216 * col, y))
                writer.writerow(
                    [
                        name,
                        f"{seed:016x}",
                        m,
                        firstlight.emission(m),
                        len(data),
                        *im.size,
                        hashlib.sha256(data).hexdigest(),
                        *list(asdict(firstlight.identity(seed)).values())[1:],
                    ]
                )
    page.save(folder / "matrix.png")


def selection(folder: Path, seeds: list[int]) -> None:
    (folder / "heroes").mkdir()
    heroes = []
    for i, m in enumerate(MOISTURE):
        seed = seeds[(7, 0, 10, 4, 2, 11)[i]]
        name = f"{seed:016x}-{m:.2f}.png"
        data = (folder / "matrix" / name).read_bytes()
        (folder / "heroes" / name).write_bytes(data)
        heroes.append((decode(data), f"{seed:016x}     /     {m:.2f}"))
    contact(
        folder / "heroes.png",
        "Stillness to first light",
        "Six different seeds, one for each moisture level. Each portrait stays closed.",
        heroes,
        3,
        368,
    )
    page = Image.new("RGB", (812, 356), INK)
    label(page, (32, 22), "FIRSTLIGHT     /     Small previews", 24, GOLD)
    for i, (frame, _) in enumerate(heroes):
        x = 32 + 126 * i
        page.paste(frame.resize((96, 120), Image.Resampling.LANCZOS), (x, 81))
        page.paste(frame.resize((48, 60), Image.Resampling.LANCZOS), (x + 24, 222))
        label(page, (x + 29, 300), f"{MOISTURE[i]:.2f}", 16, JADE)
    page.save(folder / "small.png")


def lineage(folder: Path, seeds: list[int]) -> None:
    frames = []
    # Spread the comparison across six distinct inherited traits.
    for i in [5, 7, 9, 10, 0, 8]:
        parent = structure.germinate(seeds[i])
        child = structure.germinate_successor(parent)
        g1, g2 = (asdict(structure.genome_from_seed(p.seed)) for p in (parent, child))
        (gene,) = [k for k in g1 if g1[k] != g2[k]]
        frames.extend(
            [
                (decode(portrait(parent, 0.4)), f"{gene}    /    {parent.seed:016x}"),
                (decode(portrait(child, 0.4)), f"Child    /    {child.seed:016x}"),
            ]
        )
    contact(
        folder / "lineage.png",
        "Family resemblances",
        "Parent on the left, its successor on the right. One changed gene per pair, moisture held at 0.40.",
        frames,
        4,
        284,
    )


def comparisons(folder: Path, seed: int) -> None:
    plant = structure.germinate(seed)
    frames = [
        (decode(portrait(plant, m, old)), f"{'Nord' if old else 'Firstlight'}    /    {m:.2f}")
        for m in (0.0, 0.75)
        for old in (True, False)
    ]
    contact(
        folder / "comparison.png",
        "One life, two portraits",
        f"Seed {seed:016x}    /    Step 0, still air, no voice activity. The same body in each frame.",
        frames,
        4,
        296,
    )
    p = structure.germinate(1)
    g = structure.genome_from_seed(1)
    frames = []
    for _ in range(3):
        n = len(p.nodes)
        # This is the historical 1.1 contact sheet, including its Nord endpoint.
        frame = decode(portrait(p, 1, legacy=not structure.is_germ(p)))
        frames.append(
            (frame, f"Step {p.step_count}    /    {n} {'nodes' if n > 1 else 'node'}")
        )
        p = structure.grow(p, g, 1, 1)
    contact(
        folder / "growth.png",
        "The first extension",
        "Seed 1    /    Moisture 1.00 throughout. The first new node switches the portrait to Nord.",
        frames,
        3,
        336,
    )

    ancient = structure.grow(structure.germinate(1), g, 0, 10_000)
    assert structure.is_germ(ancient)
    frames = [
        (decode(portrait(structure.germinate(s), m)), f"{s:016x}    /    {m:.3f}")
        for s, m in [
            (0, 0.0),
            (1, 1.0),
            (2**63 - 1, 1.0),
            (2**63 - 1, 0.0),
            (0x7FFFFFF80FFFC07F, 0.149),
            (0x7FFFFFF80FFFFF80, 0.150),
            (seed, 0.399),
            (seed, 0.4),
            (seed, 0.749),
            (seed, 0.75),
        ]
    ]
    frames.extend(
        (decode(portrait(ancient, m)), f"Seed 1    /    Step 10000    /    {m:.2f}") for m in (0.0, 1.0)
    )
    contact(
        folder / "limits.png",
        "Boundary studies",
        "Extremes, opposing bends, moisture thresholds and a body that stayed closed for 10,000 dry steps.",
        frames,
        4,
        248,
    )


def generate(folder: Path) -> None:
    rng = random.Random("firstlight:review:1")
    seeds = [rng.getrandbits(63) for _ in range(12)]
    folder.mkdir(parents=True, exist_ok=False)
    matrix(folder, seeds)
    selection(folder, seeds)
    lineage(folder, seeds)
    comparisons(folder, seeds[5])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    generate(parser.parse_args().folder)
