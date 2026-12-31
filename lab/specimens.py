"""Reproducible specimens and their actual readings, from body through delivered bytes.

The selected tree supplies both the application and its old study recipes.
The caller puts that tree and its scripts directory first on sys.path.
No image, digest or text comes from a previous laboratory result.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, replace
from typing import Literal, TypeVar

from PIL import Image, ImageSequence

import bot
import flow
import history
import render
import structure as s
import vesper
import voice
from jadeweave import SIZE, leaves
from lab import lifetimes, nord
from lab.control import Report
from vesper import media

T = TypeVar("T")
MAX_SAMPLES = 128
Kind = Literal["fixed", "optical", "constructed-annual", "writer"]


@dataclass(frozen=True)
class Sample:
    """One exact drawing and its origin. Opening controls need a real preceding body."""

    name: str
    kind: Kind
    recipe: str
    drawing: bot._Drawing
    event: str | None = None
    before: s.Structure | None = None
    animate: bool = False


def _reading(value: float) -> bool:
    return type(value) in (float, int) and 0 <= value <= 1


def validate(samples: Sequence[Sample]) -> None:
    """Keep local paths, phases, annual records and transition claims unambiguous."""
    if not 1 <= len(samples) <= MAX_SAMPLES or len({q.name for q in samples}) != len(samples):
        raise ValueError("Expected a bounded set of distinct specimens")
    for item in samples:
        p, w, v, rings, wind, phase = item.drawing
        if (
            not re.fullmatch("[a-z][a-z0-9-]{0,62}", item.name)
            or not 1 <= len(item.recipe) <= 8192
            or item.kind not in ("fixed", "optical", "constructed-annual", "writer")
            or not _reading(w)
            or not _reading(v)
            or type(phase) is not int
            or not 0 <= phase <= 3
            or type(wind) is not bool
            or type(item.animate) is not bool
            or (item.kind == "constructed-annual" and not rings)
            or len(rings) > 512
        ):
            raise ValueError("Invalid specimen or optical input")
        previous = 0
        for ring in rings:
            if (
                type(ring.year) is not int
                or not previous < ring.year <= 9999
                or type(ring.scarred) is not bool
                or not _reading(ring.vitality)
            ):
                raise ValueError("Invalid annual reading")
            previous = ring.year
        s.validate(p)
        if item.event is not None:
            if item.before is None or rings or not vesper.visible(item.event, p, w):
                raise ValueError("Opening without an applicable edge")
            s.validate(item.before)
            s.validate_step(item.before, p)
            lost = s.dead_node_count(p) - s.dead_node_count(item.before)
            if history.transitions(item.before, p, lost) != [item.event]:
                raise ValueError("Incorrect opening edge")
        elif item.before is not None or item.animate:
            raise ValueError("Missing opening edge")


def openings(names: tuple[str, ...] = ("stem", "single", "cups")) -> list[Sample]:
    """The Vesper opening controls, on identical one-step paths in each edition."""
    from vesper_study import TRIALS

    result = []
    for name in names:
        trial = next(t for t in TRIALS if t.name == name)
        before, after = trial.transition()
        drawing = bot._Drawing(*trial.inputs(after.plant))
        result.append(Sample(name, "fixed", after.source, drawing, trial.kind, before.plant, True))
    return result


def smoke() -> list[Sample]:
    """Four fast readings, including all three projection domains and one journal edge."""
    from jadeweave_study import start

    closed = start(42)
    day = closed.advance(24, 1.0)
    first = replace(openings(("stem",))[0], name="first", animate=False)
    records = [
        s.YearRecord(2022 + i, 720, w * 720, lost)
        for i, (w, lost) in enumerate(((0.72, 0), (0.18, 12), (0.85, 0)))
    ]
    drawing = bot._Drawing(day.plant, 1.0, 0.62, (), True, 2)
    annual = json.dumps(
        dict(path=day.source, records=list(map(asdict, records)), current=2026), sort_keys=True
    )
    return [
        Sample("closed", "fixed", closed.source, bot._Drawing(closed.plant, 1.0, 0.0, (), False, 0)),
        first,
        Sample("day", "fixed", day.source, drawing),
        Sample("annual", "constructed-annual", annual, drawing._replace(rings=s.rings(records, 2026))),
    ]


def standard() -> list[Sample]:
    """Twelve Jadeweave paths, the dense control and real special states, with three GIFs."""
    from jadeweave_review import cases
    from jadeweave_study import start

    samples = smoke()
    for i, case in enumerate(cases(), 1):
        reading = bot._Drawing(case.life.plant, case.amount, 0.62, (), False, 0)
        samples.append(Sample(f"habit-{i:02}", "optical", case.life.source, reading))
    death = start(42).advance(6, 1.0).advance(10, 0.0)
    for name, life, water in (
        ("dense", start(2**63 - 1).advance(45, 1.0), 1.0),
        ("tipless", start(42).advance(100).advance(6, 0.0), 0.0),
        ("death", death, 0.0),
        ("child", death.successor(), 0.0),
    ):
        reading = bot._Drawing(life.plant, water, 0.75, (), True, 1)
        samples.append(Sample(name, "fixed", life.source, reading))
    spec = next(q for q in nord.recipes() if q.label == "year")
    plant, records = nord.grow(spec)
    rings = s.rings(records.values(), s.calendar_year(nord.UPDATED))
    path = json.dumps(dict(path=asdict(spec), updated=nord.UPDATED), sort_keys=True)
    ordinary = bot._Drawing(plant, spec.moisture, 0.78, (), False, 3)
    samples.append(Sample("host", "fixed", path, ordinary))
    samples.append(Sample("year", "fixed", path, ordinary._replace(rings=rings)))
    return samples + openings()


def writer(plan: lifetimes.Plan, view: lifetimes.View) -> Sample:
    """Bind the selected committed hour to its precise input history."""
    path = dict(plan=plan.inputs(), landmark=view.name, hour=view.hour, time=view.at)
    name = plan.name + "-" + view.name.replace("_", "-")
    return Sample(name, "writer", json.dumps(path, sort_keys=True), view.drawing)


def _body(plant: s.Structure) -> Report:
    return dict(
        seed=plant.seed,
        nodes=len(plant.nodes),
        tips=list(plant.active_tips),
        step=plant.step_count,
        generation=plant.generation,
        parent=plant.parent_seed,
        lineage_blooms=plant.lineage_blooms,
        stats=asdict(plant.stats),
        dead=s.is_dead(plant),
        lost=s.dead_node_count(plant),
        seeded=s.has_seeded(plant),
        body=flow._body(plant).hex(),
        canonical=lifetimes.roundtrip(plant),
    )


def _identity(d: bot._Drawing) -> Report:
    p, w = d.plant, d.water
    guest = None
    if p.epiphyte:
        guest = dict(anchor=p.epiphyte.host_node_id, **_body(p.epiphyte.structure))
    return dict(
        **_body(p),
        genome=asdict(s.genome_from_seed(p.seed)),
        guest=guest,
        flower_tips=[i for i in p.active_tips if leaves.flower(p, w, i)],
        fruit_tips=[i for i in p.active_tips if leaves.fruit(p, i)],
    )


def _history(d: bot._Drawing) -> Report:
    p = d.plant
    legacy = render.render_legacy(p, d.water, s.genome_from_seed(p.seed), d.voice, d.wind)
    result: Report = {"nord/85070cc": hashlib.sha256(legacy.getvalue()).hexdigest()}
    if d.rings:
        rings = getattr(render, "render_rings_legacy", render.render_rings)
        result["rings/1"] = hashlib.sha256(rings(d.rings, p.seed).getvalue()).hexdigest()
    return result


def _record(file: str, data: bytes, key: bytes) -> Report:
    return dict(file=file, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), key=key.hex())


def inspect(data: bytes, animated: bool, annual: bool) -> Report:
    """Independently decode every composited frame, including its dwell time."""
    expected = (render.RING_SIZE,) * 2 if annual else SIZE
    with Image.open(io.BytesIO(data), formats=["GIF" if animated else "PNG"]) as image:
        if image.size != expected or "loop" in image.info:
            raise ValueError("Unexpected media contract")
        if not animated:
            if getattr(image, "n_frames", 1) != 1 or image.mode != "RGB":
                raise ValueError("Expected one RGB still")
            return dict(size=list(image.size), rgb=hashlib.sha256(image.tobytes()).hexdigest())
        frames, delays = [], []
        for frame in ImageSequence.Iterator(image):
            frames.append(hashlib.sha256(frame.convert("RGB").tobytes()).hexdigest())
            delays.append(int(frame.info["duration"]))
        if (
            len(data) > media.MAX_BYTES
            or not 12 <= len(frames) <= 17
            or sum(delays) != 3600
            or min(delays) <= 0
        ):
            raise ValueError("Unexpected GIF coverage")
        return dict(
            size=list(image.size), frames=len(frames), rgb=frames, delays=delays, duration_ms=sum(delays)
        )


def _timed(metrics: dict[str, float], name: str, work: Callable[[], T]) -> T:
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    result = work()
    metrics[name + "_ms"] = (time.perf_counter_ns() - start) / 1e6
    metrics[name + "_cpu_ms"] = (time.process_time_ns() - cpu) / 1e6
    return result


def examine(item: Sample, repeat: bool = False) -> tuple[Report, dict[str, float], dict[str, bytes]]:
    """One direct projection, its two panels, historical readings and optional complete GIF."""
    validate([item])
    d, name = item.drawing, item.name
    p, event = d.plant, item.event
    metrics: dict[str, float] = {}
    key = _timed(metrics, "fingerprint", lambda: flow.fingerprint(*d))
    data = _timed(metrics, "paint", lambda: flow.paint(*d))
    static, embed, alt = bot._describe(d)
    if static != key:
        raise ValueError(f"{name} key and panel disagree")
    state, traits = voice.read_state(p, d.water), voice.signature(p.seed)
    words = dict(
        face=embed.to_dict(),
        back=bot.build_instrument_embed(d.water, p, d.rings).to_dict(),
        alt=alt,
        mood=state.mood.name,
        chapter=state.chapter.name,
        timbre=[traits.motif.name, traits.cadence.name, traits.register.name],
    )
    files = {name + ".png": data}
    image = dict(
        **_record(name + ".png", data, key),
        **inspect(data, False, bool(d.rings)),
        projection=render.projection(p, d.rings),
    )
    motion = None
    if event and item.animate:
        clip = _timed(metrics, "motion", lambda: bot._animate(d, event))
        if (
            not clip
            or clip.image != media.fingerprint(key, event)
            or clip.content != hashlib.sha256(clip.data).digest()
            or not clip.description.endswith(alt)
        ):
            raise ValueError(f"{name} opening failed correspondence")
        files[name + ".gif"] = clip.data
        motion = dict(
            **_record(name + ".gif", clip.data, clip.image),
            **inspect(clip.data, True, False),
            alt=clip.description,
            version=vesper.VERSION,
        )
    inputs = dict(
        kind=item.kind,
        seed=p.seed,
        recipe=item.recipe,
        water=d.water,
        voice=d.voice,
        wind=d.wind,
        phase=d.phase,
        rings=list(map(asdict, d.rings)),
        event=event,
        before=flow._body(item.before).hex() if item.before else None,
    )
    row = dict(
        inputs=inputs, biology=_identity(d), history=_history(d), words=words, image=image, motion=motion
    )
    if repeat:
        copy = d._replace(plant=s.deserialize(s.serialize(p)))
        other = examine(replace(item, drawing=copy))
        if row != other[0] or files != other[2]:
            raise ValueError(f"{name} differed after a serialization boundary")
    return row, metrics, files
