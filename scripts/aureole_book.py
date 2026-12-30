"""Provenance and page layout for the synthetic Aureole review."""

from __future__ import annotations

from dataclasses import asdict, astuple
from pathlib import Path

import aureole_baseline as baseline
import aureole_diagnostics as audit
import jadeweave_review as jade
from aureole_study import VARIANTS, study
from jadeweave_review import GOLD, INK, IVORY, JADE, MUTED, Case, Frame, label, resize
from PIL import Image, ImageDraw

import aureole
import firstlight
import flow
import render
import structure as s
from aureole import halo, water

PAD, HEAD, GAP = 40, 154, 12


def sheet(title: str, note: str, width: int, height: int) -> Image.Image:
    """A fixed palette and reading order, always outside the portraits."""
    page = Image.new("RGB", (width + 2 * PAD, HEAD + height + PAD), INK)
    pen = ImageDraw.Draw(page)
    pen.line((PAD + 254, 40, PAD + width, 40), "#2c4856", 2)
    pen.line((PAD + 254, 40, PAD + 329, 40), GOLD, 2)
    label(page, PAD, 32, "E P I P H Y T E     /     LUCENT    1.7", 16, GOLD, 237)
    label(page, PAD, 67, title, 36, IVORY, width)
    label(page, PAD, 111, note, 19, MUTED, width)
    return page


class Book(jade.Gallery):
    """Archive actual PNG bytes separately from labelled plates and crops."""

    def __init__(self, base: Path, folder: Path, full: Path | None) -> None:
        super().__init__(folder, full)
        self.base = base
        self.signatures: dict[int, dict[str, object]] = {}
        self.diagnostics: list[dict[str, object]] = []
        self.lineage: list[dict[str, object]] = []
        self.seeds: list[dict[str, object]] = []
        self.neutral: list[dict[str, object]] = []

    def signature(self, seed: int) -> dict[str, object]:
        """Normalized geometry and the two other traits, independent of placement."""
        if seed not in self.signatures:
            trait = halo.signature(firstlight.identity(seed))
            self.signatures[seed] = dict(
                seed_hex=f"{seed:016x}",
                **asdict(trait),
                halo_sha256=flow.digest(astuple(trait)).hex(),
                contours_sha256=flow.digest(trait.contours()).hex(),
                normalized_rgb_sha256="",
            )
        return self.signatures[seed]

    def frame(
        self,
        key: str,
        case: Case,
        *,
        voice: float = 0.0,
        wind: bool = False,
        phase: int = 0,
        method: str = "aureole",
        keep: bool = False,
        exposure: audit.Exposure | None = None,
    ) -> Frame:
        """Verify and index each exposure with the actual projection and key."""
        life, m = case.life, case.amount
        assert float(f"{m:.2f}") == m
        p = life.plant
        s.validate(p)
        before = flow._body(p)
        assert not keep or method == "aureole"
        assert not exposure or method == "aureole"
        witness = exposure.witness if exposure else {}
        if method == "before":
            version = render.FIRSTLIGHT if s.is_germ(p) else "lumenflow/1"
            stamp, png, witness = baseline.earlier(self.base, p, m, voice, wind)
        elif method == "aureole":
            version = render.projection(p)
            stamp = flow.fingerprint(p, m, voice, (), wind, phase)
            png = exposure.png if exposure else flow.paint(p, m, voice, (), wind, phase)
        else:
            assert method in VARIANTS and not s.is_germ(p) and phase == 0
            # These alternative rooms also receive Lucent's new leaf plate.
            # Neither one is a display mode or has a delivery receipt.
            version, stamp = f"study/{method}-2", b""
            with study(method):
                png = flow.paint(p, m, voice, (), wind, phase)
        assert before == flow._body(p)
        out = self.record(key, life, m, case.subject, voice, wind, version, png, keep)
        guest = p.epiphyte
        current = version == aureole.VERSION
        self.frames[-1].update(
            subject=case.subject,
            origin="constructed" if life.source.startswith("constructed") else "simulation",
            guest_dead=s.dead_node_count(guest.structure) if guest else 0,
            blooming=int(s.is_blooming(p, m)),
            has_seeded=int(s.has_seeded(p)),
            edition=method,
            phase=phase if current else "",
            fingerprint=stamp.hex(),
            halo_sha256=self.signature(p.seed)["halo_sha256"] if current else "",
            retained_png=int(keep),
            patches=witness.get("patches", ""),
            tiles_sha256=witness.get("tiles_sha256", ""),
            visible_sha256=witness.get("visible_sha256", ""),
        )
        return out

    def observe(
        self,
        key: str,
        case: Case,
        *,
        voice: float = 0.0,
        wind: bool = False,
        phase: int = 0,
        keep: bool = False,
    ) -> tuple[Frame, audit.Exposure]:
        """Observe one real exposure and verify it against the complete uncut sources."""
        plant = case.life.plant
        original = flow._body(plant)
        measured = audit.expose(plant, case.amount, voice, wind, phase)
        assert original == flow._body(plant)
        frame = self.frame(key, case, voice=voice, wind=wind, phase=phase, keep=keep, exposure=measured)
        measured.verify(frame.image, plant.seed, phase)
        orbits = water.waves(measured.subject.frame, plant.seed)
        record: dict[str, object] = dict(
            file=key + ".png",
            wave_sha256=flow.digest([astuple(wave) for wave in orbits]).hex(),
            **measured.metrics(),
        )
        self.diagnostics.append(record)
        return frame, measured

    def layout(
        self, name: str, title: str, note: str, frames: list[Frame], cols: int, width: int, group: int = 0
    ) -> None:
        """One or more groups of full portraits per row."""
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
        """The inherited index covers originals and plates. Other tables join by file or seed."""
        if not self.frames or not any(self.folder.iterdir()):
            raise ValueError("Cannot index an empty gallery")
        self.index()
        for name, rows in (
            ("diagnostics", self.diagnostics),
            ("neutral", self.neutral),
            ("signatures", list(self.signatures.values())),
            ("lineage", self.lineage),
            ("firstlight", self.seeds),
        ):
            if rows:
                jade._csv(self.folder / f"{name}.csv", rows)
