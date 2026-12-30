"""Reproduce the Vesper review with ordinary synthetic lives and actual encoded files.

    python scripts/vesper_review.py OUT [--full ALL_MEDIA]

Use fresh directories. The larger archive adds the two PNGs, optical samples
and comparison files for each study. Only the public renderer can make a still.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import textwrap
from dataclasses import asdict, dataclass
from itertools import pairwise
from pathlib import Path
from statistics import mean

import PIL
from PIL import Image, ImageChops, ImageDraw, ImageSequence, ImageStat, features

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import vesper_study as study
import vesper_voices as voices
from jadeweave_review import GOLD, INK, IVORY, JADE, MUTED, label, resize
from jadeweave_study import Life, start
from vesper_study import Trial

import flow
import presentation
import render
import structure as s
import vesper
import voice
from jadeweave import SIZE, leaves
from vesper import media

SAMPLES = (0, 3, 6, 9, 12, 16)
PAD, HEAD, GAP = 44, 166, 12


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _changed(earlier: Image.Image, later: Image.Image) -> Image.Image:
    r, g, b = ImageChops.difference(earlier, later).split()
    return ImageChops.lighter(r, ImageChops.lighter(g, b)).point([0] + [255] * 255)


@dataclass
class Print:
    """The actual decoded control at the scheduled times, including merged holds."""

    samples: dict[int, Image.Image]
    movement: Image.Image
    spill: Image.Image
    metrics: dict[str, object]


def inspect_movie(name: str, data: bytes, reference: list[Image.Image]) -> Print:
    """Check playback, image errors and temporal changes outside the RGB movement."""
    decoded = []
    holds = []
    with Image.open(io.BytesIO(data)) as reader:
        fmt = reader.format
        loops = reader.info.get("loop")
        assert reader.size == SIZE and fmt in ("GIF", "PNG", "WEBP")
        assert loops == (None if fmt == "GIF" else 1)
        for pic in ImageSequence.Iterator(reader):
            pic.load()
            assert pic.convert("RGBA").getchannel("A").getextrema() == (255, 255)
            holds.append(int(pic.info["duration"]))
            decoded.append(pic.convert("RGB"))
    assert sum(holds) == sum(media.DURATIONS) and all(t > 0 for t in holds)
    assert 1 < len(holds) <= len(reference) == len(media.DURATIONS)

    # Align on actual presentation time. Two equal frames may have one
    # combined delay, even though their original RGB sources differed.
    samples = []
    elapsed = 0
    i = 0
    for target in media.DURATIONS:
        samples.append(decoded[i])
        elapsed += target
        if elapsed == holds[i]:
            i += 1
            elapsed = 0
        else:
            assert elapsed < holds[i]
    assert i == len(holds)
    movement = Image.new("L", SIZE)
    spill = Image.new("L", SIZE)
    changed = extra = 0
    for (a, b), (x, y) in zip(pairwise(samples), pairwise(reference), strict=True):
        delta = _changed(a, b)
        unexpected = ImageChops.subtract(delta, _changed(x, y))
        movement = ImageChops.lighter(movement, delta)
        spill = ImageChops.lighter(spill, unexpected)
        changed += delta.histogram()[255]
        extra += unexpected.histogram()[255]
    errors = [
        ImageStat.Stat(ImageChops.difference(copy, ref)) for copy, ref in zip(samples, reference, strict=True)
    ]
    peak = max(high for error in errors for _, high in error.extrema)
    if name in ("apng", "webp"):
        assert not peak
    if name in ("resonance", "unfolding"):
        assert not extra and len(data) <= media.MAX_BYTES
    record: dict[str, object] = dict(
        study=name,
        format="APNG" if fmt == "PNG" else fmt,
        size=list(SIZE),
        frames=len(decoded),
        holds_ms=holds,
        duration_ms=sum(holds),
        loop=loops,
        sha256=_sha(data),
        bytes=len(data),
        decoded_sha256=[_sha(d.tobytes()) for d in decoded],
        rgb_sha256=[_sha(r.tobytes()) for r in reference],
        mean_absolute_error=round(mean(mean(e.mean) for e in errors), 5),
        maximum_error=peak,
        temporal_changes=changed,
        temporal_spill=extra,
        unintended_positions=spill.histogram()[255],
        first_error=round(mean(errors[0].mean), 5),
        last_error=round(mean(errors[-1].mean), 5),
    )
    keep = SAMPLES if name in ("resonance", "unfolding") else (6,)
    return Print({i: samples[i] for i in keep}, movement, spill, record)


class Book:
    """Keep provenance, never private references, clocks or environment paths."""

    def __init__(self, folder: Path, full: Path | None) -> None:
        self.folder = folder
        self.full = full
        self.events: list[dict[str, object]] = []
        self.pictures: dict[str, list[Image.Image]] = {}
        self.controls: dict[str, dict[str, Print]] = {}
        self.stills: list[dict[str, object]] = []

    def write(self, name: str, data: bytes, keep: bool = False) -> None:
        """Store identical originals in the selected editions. Refuse collisions."""
        for root in (self.folder if keep else None, self.full):
            if root is not None:
                with (root / name).open("xb") as target:
                    target.write(data)

    def body(self, trial: Trial, life: Life, suffix: str) -> tuple[Image.Image, dict[str, object]]:
        """Record one actual biological endpoint and its ordinary production PNG."""
        p = life.plant
        s.validate(p)
        args = trial.inputs(p)
        png = flow.paint(*args)
        path = f"{trial.name}-{suffix}.png"
        self.write(path, png)
        with Image.open(io.BytesIO(png)) as image:
            photo = image.convert("RGB")
        return photo, dict(
            file=path,
            source=life.source,
            step=p.step_count,
            nodes=len(p.nodes),
            tips=len(p.active_tips),
            dead=s.dead_node_count(p),
            stats=asdict(p.stats),
            guest=p.epiphyte is not None,
            seeds=s.has_seeded(p),
            germ=s.is_germ(p),
            flowers=sum(leaves.flower(p, trial.water, i) for i in p.active_tips),
            blooming=s.is_blooming(p, trial.water),
            renderer=render.projection(p),
            body_sha256=flow._body(p).hex(),
            fingerprint=flow.fingerprint(*args).hex(),
            png_sha256=_sha(png),
        )

    def event(self, trial: Trial, keep: bool = False) -> dict[str, object]:
        """Verify and record a whole transition, its display and control files."""
        before, after = trial.transition()
        previous, old = self.body(trial, before, "before")
        still, new = self.body(trial, after, "after")
        p = after.plant
        take = trial.expose(p)
        rgb = study.frames(take)
        assert rgb[0].tobytes() == rgb[-1].tobytes() == still.tobytes()
        data = media.encode(take)
        assert data
        reports = []
        controls: dict[str, Print] = {}

        def review(name: str, blob: bytes, source: list[Image.Image], selected: bool = False) -> Print:
            output = inspect_movie(name, blob, source)
            ext = {"apng": "png", "webp": "webp", "lossy": "webp"}.get(name, "gif")
            path = f"{trial.name}-{name}.{ext}"
            self.write(path, blob, selected)
            output.metrics.update(file=path, retained=selected)
            reports.append(output.metrics)
            if trial.name in study.STUDIES:
                controls[name] = output
            return output

        public = review("resonance", data, rgb, keep)
        self.pictures[trial.name] = [previous, *[public.samples[i] for i in SAMPLES], still]
        if self.full:
            for k, frame in enumerate(rgb):
                frame.save(self.full / f"{trial.name}-rgb-{k:02}.png")
        if trial.name in study.STUDIES:
            second = study.unfolding(trial, p)
            alt = media.encode(second)
            assert alt and second.frame(1).tobytes() == still.tobytes()
            review("unfolding", alt, study.frames(second))
            for variant in study.CONTROLS:
                review(variant, study.alternate(variant, take, rgb), rgb)
            mask = Image.new("L", SIZE)
            for x, y in pairwise(rgb):
                mask = ImageChops.lighter(mask, _changed(x, y))
            controls["original"] = Print({6: rgb[6]}, mask, Image.new("L", SIZE), {})
            self.controls[trial.name] = controls
        assert flow._body(p).hex() == new["body_sha256"]
        result: dict[str, object] = {
            "name": trial.name,
            "seed": f"{p.seed:016x}",
            "generation": p.generation,
            "event": trial.kind,
            "from": old,
            "to": new,
            "water": trial.water,
            "voice": trial.voice,
            "spread": s.root_spread(trial.voice),
            "wind": trial.wind,
            "phase": trial.phase,
            "hue": s.genome_from_seed(p.seed).bloom_hue,
            "animation": vesper.VERSION,
            "fingerprint": media.fingerprint(flow.fingerprint(*trial.inputs(p)), trial.kind).hex(),
            "media": reports,
        }
        self.events.append(result)
        return result

    def save(self) -> None:
        """Only deterministic measurements belong to this versioned index."""
        manifest = dict(
            origin="Synthetic germination and ordered grow calls. All intermediate frames are optical.",
            runtime=dict(
                python=sys.version.split()[0],
                pillow=PIL.__version__,
                zlib=features.version_codec("zlib"),
                webp=features.version("webp"),
            ),
            frame_times=[i / (len(media.DURATIONS) - 1) for i in range(len(media.DURATIONS))],
            events=self.events,
            static_controls=self.stills,
        )
        with (self.folder / "manifest.json").open("x", encoding="utf-8") as file:
            json.dump(manifest, file, ensure_ascii=False, allow_nan=False, indent=2)
            file.write("\n")


def sheet(section: str, title: str, guide: str, width: int, height: int) -> Image.Image:
    """Use the Aureole review type and palette. Never set labels on the portraits."""
    page = Image.new("RGB", (2 * PAD + width, HEAD + height + PAD), INK)
    label(page, PAD, 33, "E P I P H Y T E     /     V E S P E R    1.6", 16, GOLD, 270)
    pen = ImageDraw.Draw(page)
    pen.line((PAD + 287, 41, width + PAD - 214, 41), "#2b4854", 2)
    pen.line((PAD + 287, 41, PAD + 377, 41), GOLD, 2)
    label(page, width + PAD - 190, 33, section.upper(), 16, JADE, 190)
    label(page, PAD, 70, title, 36, IVORY, width)
    label(page, PAD, 119, guide, 19, MUTED, width)
    return page


_NAMES = {
    "original": "Original RGB",
    "resonance": "Shared GIF",
    "webp": "Lossless WebP",
    "apng": "APNG",
    "lossy": "WebP at 88",
    "ordered": "Ordered GIF",
    "diffusion": "Repeated diffusion",
    "plain": "No dithering",
    "local": "Local palettes",
    "median": "Unweighted palette",
}


def details(name: str, controls: dict[str, Print]) -> Image.Image:
    """Compare five exact crops plus a map over all sixteen temporal differences."""
    growth = name == "stem"
    boxes = [
        (6, 7),
        (134, 37),
        (160, 120) if growth else (284, 141),
        (193, 215) if growth else (164, 107),
        (171, 495),
    ]
    titles = [
        "Dark sky",
        "Gold foil",
        "Jade" if growth else "Jade and stem",
        "Leaf bases" if growth else "Petals",
        "Pool",
        "All changes",
    ]
    width, height = 242 + 6 * 248, 43 + len(controls) * 226
    page = sheet(
        "Colour  /  " + name,
        "Light on the membrane" if growth else "Light in the cup",
        "Frame 06 at 3x. The map shows every position that changed. "
        "Coral marks movement where the source RGB held still.",
        width,
        height,
    )
    for i, heading in enumerate(titles):
        label(page, PAD + 242 + 248 * i, HEAD, heading, 18, GOLD, 236)
    for row, (variant, view) in enumerate(controls.items()):
        y = HEAD + 36 + 226 * row
        label(page, PAD, y + 12, _NAMES[variant], 23, JADE if variant == "resonance" else IVORY, 220)
        m = view.metrics
        if m:
            label(page, PAD, y + 53, f"{m['bytes']:,} bytes", 17, MUTED)
            label(page, PAD, y + 93, f"Mean error   {m['mean_absolute_error']}", 16, MUTED)
            label(page, PAD, y + 121, f"Peak error   {m['maximum_error']}", 16, MUTED)
            label(page, PAD, y + 164, f"Off-source   {m['temporal_spill']:,}", 17, GOLD)
        else:
            label(page, PAD, y + 54, "Unencoded reference", 17, MUTED)
        for col, (x, top) in enumerate(boxes):
            crop = view.samples[6].crop((x, top, x + 78, top + 68))
            page.paste(crop.resize((234, 204), Image.Resampling.NEAREST), (PAD + 242 + 248 * col, y))
        # A map of all pixels that ever changed. Compare each adjacent
        # pair to that same pair in the uncompressed control.
        diagram = Image.new("RGB", SIZE, "#102433")
        diagram.paste("#96d9c6", (0, 0, *SIZE), view.movement)
        diagram.paste("#ff8c70", (0, 0, *SIZE), view.spill)
        page.paste(resize(diagram, 164), (PAD + 242 + 248 * 5, y))
    return page


def transitions(book: Book, trials: tuple[Trial, ...], title: str, width: int = 240) -> Image.Image:
    """Read from a real earlier PNG through six decoded moments to the final PNG."""
    step = width + GAP
    pitch = width * 5 // 4 + 66
    page = sheet(
        "Film   /   " + trials[0].name,
        title,
        "Two biological states. The six middle columns show light on the second state, sampled from the GIF.",
        8 * step - GAP,
        pitch * len(trials) + 40,
    )
    for j, key in enumerate(
        (
            "Before PNG",
            "00    Rest",
            "03    Rise",
            "06    Focus",
            "09    Spread",
            "12    Fade",
            "16    Rest",
            "After PNG",
        )
    ):
        label(page, PAD + j * step, HEAD, key, 18, GOLD if j in (0, 7) else JADE, width)
    for i, trial in enumerate(trials):
        info = next(e["to"] for e in book.events if e["name"] == trial.name)
        assert isinstance(info, dict)
        y = HEAD + 39 + i * pitch
        label(
            page,
            PAD,
            y,
            f"{i + 1:02}     {trial.name.upper()}     /     {trial.seed:016x}",
            17,
            IVORY,
            2 * step - 10,
        )
        tips = "flower tip" if info["flowers"] == 1 else "flower tips"
        values = (
            f"step {info['step'] - 1:,} to {info['step']:,}      /      {info['nodes']:,} nodes      /      "
            f"{info['flowers']} {tips}      /      water {trial.water}      /      phase {trial.phase}"
        )
        label(page, PAD + 2 * step, y, values, 17, MUTED, 6 * step - GAP)
        for j, photo in enumerate(book.pictures[trial.name]):
            page.paste(resize(photo, width), (PAD + j * step, y + 32))
    return page


def treatments(book: Book) -> Image.Image:
    """Compare the two actual animated treatments at the same six times."""
    w = 288
    pitch = w * 5 // 4 + 76
    page = sheet(
        "Study   /   A + B",
        "Two ways of seeing an opening",
        "A reveals existing direct light. B carries scattered light along veins or out of real flower cups. "
        "Each row has one body.",
        6 * (w + GAP) - GAP,
        4 * pitch + 36,
    )
    for i, k in enumerate(SAMPLES):
        label(page, PAD + i * (w + GAP), HEAD, f"{sum(media.DURATIONS[:k]) / 1000:.2f} s", 18, GOLD)
    for index, name in enumerate(study.STUDIES):
        for row, (variant, text) in enumerate(
            (("unfolding", "A    Unfolding"), ("resonance", "B    Resonance"))
        ):
            output = book.controls[name][variant]
            y = HEAD + 39 + (2 * index + row) * pitch
            label(page, PAD, y, text, 20, JADE if row else IVORY)
            label(
                page,
                PAD + w + GAP,
                y + 2,
                f"{name.upper()}    /    {output.metrics['frames']} frames    /    "
                f"{output.metrics['bytes']:,} bytes    /    {sum(media.DURATIONS) / 1000:.2f} s",
                17,
                MUTED,
            )
            for i, k in enumerate(SAMPLES):
                page.paste(resize(output.samples[k], w), (PAD + i * (w + GAP), y + 36))
    return page


def miniatures(book: Book) -> Image.Image:
    """Decode first, then downsample at the four review widths without enlarging."""
    widths = 240, 120, 96, 48
    span = sum(w * 2 + 30 for w in widths)
    page = sheet(
        "Scale   /   01",
        "At the size of a conversation",
        "Each pair shows the first image and frame 06. "
        "View at native scale to compare the edges of the leaves, the foil and the water.",
        span * 2 + 32,
        6 * 368 + 30,
    )
    for side in range(2):
        x0 = PAD + side * (span + 32)
        x = x0
        for w in widths:
            label(page, x, HEAD, f"{w} px", 17, JADE, w * 2 + 6)
            x += w * 2 + 30
        for row, trial in enumerate(study.TRIALS[6 * side : 6 * side + 6]):
            y = HEAD + 38 + row * 368
            label(page, x0, y, trial.name.upper(), 17, GOLD)
            x = x0
            for w in widths:
                for k in (1, 3):
                    page.paste(resize(book.pictures[trial.name][k], w), (x, y + 32 + (300 - w * 5 // 4) // 2))
                    x += w + 6
                x += 18
    return page


def negatives(book: Book) -> Image.Image:
    """Static witnesses. The adapter tests exercise the delivery conditions separately."""
    page = sheet(
        "Controls   /   01",
        "When the portrait stays still",
        "Ordinary renderer outputs. The captions name the exclusion. "
        "Delivery, capacity and recovery are exercised in the adapter tests.",
        4 * 328 - GAP,
        3 * 490,
    )
    seed = start(43)
    young = start(42).advance(100, 0.7, 0.5)
    dormant = young.advance(6, 0)
    dead = young.advance(250, 0)
    assert not dormant.plant.active_tips and not s.is_dead(dormant.plant) and s.is_dead(dead.plant)
    _, bloom = study.TRIALS[9].transition()
    _, first = study.TRIALS[0].transition()
    rings = (s.Ring(2022, 0.6, False), s.Ring(2023, 0.4, True), s.Ring(2024, 0.84, False))
    rows = (
        ("Full water", "Still a closed seed", seed, 1.0, 0, ()),
        ("Dormancy", "720 steps without growth", seed.advance(720, 0), 0.0, 0, ()),
        ("Living crown", "Ordinary later step", young, 0.7, 1, ()),
        ("Open cups", "Already flowering", bloom.advance(1, 0.83), 0.83, 3, ()),
        ("After restart", "No replay of a journal entry", bloom, 0.83, 3, ()),
        ("No water", "No biological light", young, 0.0, 1, ()),
        ("Silver wood", "The body has died", dead, 0.0, 2, ()),
        ("Surviving wood", "No active tips", dormant, 0.6, 2, ()),
        ("Year rings", "Cross-section takes priority", young, 0.7, 0, rings),
        ("Another quarter", "Only the room changed", young, 0.7, 2, ()),
        ("Private view", "Always a still", first, 1.0, 0, ()),
        ("Busy worker", "The optional moment passes", bloom, 0.83, 3, ()),
    )
    for k, (title, reason, life, w, q, years) in enumerate(rows):
        draw = study.Inputs(life.plant, w, 0.0, years, False, q)
        data = flow.paint(*draw)
        path = f"still-{k + 1:02}.png"
        book.write(path, data)
        book.stills.append(
            dict(
                file=path,
                case=title,
                reason=reason,
                source=life.source,
                water=w,
                phase=q,
                wind=False,
                voice=0.0,
                rings=[asdict(r) for r in years],
                renderer=render.projection(life.plant, years),
                fingerprint=flow.fingerprint(*draw).hex(),
                sha256=_sha(data),
            )
        )
        x, y = PAD + k % 4 * 328, HEAD + k // 4 * 490
        with Image.open(io.BytesIO(data)) as original:
            page.paste(resize(original, 316), (x, y))
        label(page, x, y + 408, title, 22, JADE, 316)
        label(page, x, y + 440, reason, 18, MUTED, 316)
    return page


def readings() -> Image.Image:
    """Twelve portraits and unabridged passages at one shared literary reading."""
    pitch, stride = 254, 636
    page = sheet(
        "Voice   /   01",
        "Twelve voices in the same conditions",
        "Step 65, water 0.48. Read across for changes of motif and down for changes of rhythm and register. "
        "Full titles with mood marks in voices.md.",
        stride * 3 - 32,
        pitch * 4,
    )
    for i, seed in enumerate(voices.INDIVIDUALS):
        x, y = PAD + i // 4 * stride, HEAD + i % 4 * pitch
        traits = voice.signature(seed)
        p = voices.middle(start(seed)).plant
        panel = presentation.compose(p, 0.48, 3600)
        band = f"{traits.motif.name}    /    {traits.cadence.name}    /    {traits.register.name}"
        label(page, x, y + 9, band, 16, GOLD)
        label(page, x + 399, y + 9, f"{seed:016x}", 16, MUTED)
        ImageDraw.Draw(page).line((x, y + 35, x + stride - 51, y + 35), "#2b4854", 2)
        with Image.open(io.BytesIO(flow.paint(p, 0.48, 0.0, (), False, 0))) as portrait:
            page.paste(resize(portrait.convert("RGB"), 136), (x, y + 52))
        label(page, x + 159, y + 59, panel.title.split(" ", 1)[1], 24, JADE, 418)
        lines = textwrap.wrap(panel.body, width=39)
        assert len(lines) <= 4
        for j, line in enumerate(lines):
            label(page, x + 159, y + 106 + 30 * j, line, 22, IVORY, 424)
    return page


def generate(folder: Path, full: Path | None = None) -> None:
    """Write compact plates and optional unaltered sources into new directories."""
    if folder.exists() or (full and (full.exists() or full.resolve() == folder.resolve())):
        raise FileExistsError("Use separate new output directories")
    folder.mkdir(parents=True)
    if full:
        full.mkdir(parents=True)
    book = Book(folder, full)
    for trial in study.TRIALS:
        book.event(trial, keep=trial.name in ("stem", "fold", "single", "cups"))
    for name, trials, title in (
        ("growth", study.TRIALS[:6], "The first extension"),
        ("flowers", study.TRIALS[6:12], "The first recorded opening"),
        ("limits", study.TRIALS[12:], "A bare stem and a late flowering"),
    ):
        transitions(book, trials, title).save(folder / f"{name}.jpg", quality=95, subsampling=0)
    treatments(book).save(folder / "treatments.jpg", quality=95, subsampling=0)
    miniatures(book).save(folder / "scale.png", optimize=True)
    readings().save(folder / "voices.png", optimize=True)
    negatives(book).save(folder / "stillness.jpg", quality=95, subsampling=0)
    order = (
        "original",
        "resonance",
        "apng",
        "webp",
        "lossy",
        "plain",
        "median",
        "ordered",
        "diffusion",
        "local",
    )
    for subject, controls in book.controls.items():
        sequence = {key: controls[key] for key in order if key in controls}
        details(subject, sequence).save(folder / f"colour-{subject}.png", optimize=True)
    book.save()
    voices.publish(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--full", type=Path)
    parsed = parser.parse_args()
    generate(parsed.folder, parsed.full)
