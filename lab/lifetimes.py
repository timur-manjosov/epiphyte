"""Real synthetic lifetimes. One disposable writer per line, one clock per writer.

Drive the ordinary moisture, presence, growth, annual and history paths.
Only the founder draw, external inputs, time and the delivery sink are
supplied. Save selected states after commit, never a private transcript.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict, dataclass
from types import SimpleNamespace
from unittest.mock import patch

import bot
import clearwater
import flow
import history
import moisture
import observation
import storage
import structure as s
from lab import offline, transport
from lab.control import Report

_MAX_HOURS = 3072
_MAX_VIEWS = 24


@dataclass(frozen=True)
class Plan:
    """One explicit founder and an upper bound. End earlier on real succession."""

    name: str
    seed: int
    initial: int
    wet: int
    hours: int
    room: int
    pause: int = 0
    gap: int = 0

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z]{2,16}", self.name)
            or any(type(v) is not int for k, v in asdict(self).items() if k != "name")
            or not 0 <= self.seed < 2**63
            or not 1 <= self.initial <= 20
            or not 1 <= self.wet <= self.hours <= _MAX_HOURS
            or self.room not in (0, 2, 4, 5, 6)
            or not 0 <= self.pause < self.hours
            or not 0 <= self.gap <= 365 * 86400
            or bool(self.pause) != bool(self.gap)
        ):
            raise ValueError("Invalid lifetime recipe")

    @property
    def start(self) -> float:
        """For paused lives the first post-gap hour ends at the UTC New Year."""
        return transport.EPOCH - (self.pause + 1) * observation.STEP - self.gap

    def inputs(self) -> Report:
        """The deterministic driver, including observations, credits and observation gap."""
        return dict(
            plan=asdict(self),
            seed=self.seed,
            start=self.start,
            pulse=observation.PULSE,
            step=observation.STEP,
            initial="distinct first water credits on a new zero-moisture founder",
            rain="one first credit before each remaining wet hour, cycling over 24 sources",
            reaction="one different reactor per wet hour, cycling over 24 sources",
            voice="one shared hour per 24 wet hours, constant room size",
            wind=False,
            gap="seconds without observation after the pause hour",
            delivery="one request per hour counted, selected committed views rendered separately",
            stop="first successor or hour cap",
        )


FAMILIES = (
    Plan("tide", 0x5A5A_1234_ABCD_0F0F, 20, 2304, 2304, 6, 912, 5 * 86400),
    Plan("haze", 0x21C9_34FF_DBBA_83AA, 13, 540, 840, 4),
    Plan("fern", 0x1786_85B5_E234_70A5, 17, 74, 288, 0, 35, 86400),
    Plan("reed", 38, 2, 1, 80, 0),
)


@dataclass(frozen=True)
class View:
    """One public drawing read from a still-committed synthetic state."""

    name: str
    hour: int
    at: float
    drawing: bot._Drawing


def roundtrip(plant: s.Structure) -> str:
    """Revalidate graph including the passenger and the complete serialized representation."""
    raw = json.dumps(s.serialize(plant), allow_nan=False, separators=(",", ":"), sort_keys=True)
    copy = storage.decode_structure(raw)
    if plant != copy or s.serialize(copy) != s.serialize(plant) or flow._body(copy) != flow._body(plant):
        raise ValueError("Anatomy changed in the codec")
    return hashlib.sha256(raw.encode()).hexdigest()


def _frame(
    client: bot.EpiphyteClient,
    clock: transport.Clock,
    hour: int,
    names: list[str],
    viewed: Report,
    save: Callable[[View], None],
) -> None:
    for name in names:
        if name in viewed:
            continue
        if len(viewed) >= _MAX_VIEWS:
            raise ValueError("Unexpected number of landmarks")
        state = client._states[1]
        drawing = client._drawing(state, clock.wall)
        viewed[name] = dict(hour=hour, at=clock.wall, body=roundtrip(drawing.plant))
        store = client._storage
        if not store or store.load_all() != client._states:
            raise ValueError("The sampled body and the durable state differ")
        save(View(name, hour, clock.wall, drawing))


async def _hour(
    client: bot.EpiphyteClient, clock: transport.Clock, plan: Plan, hour: int
) -> tuple[Report, list[str]]:
    old = client._states[1]
    if plan.pause and hour == plan.pause + 1:
        client._pause(1)
        clock.advance(plan.gap)
        await client.water_plant(1, 999, clock.wall, message=900_000)
        if client._states[1] != old:
            raise ValueError("Unobserved activity leaked across the pause")
        client._resume(1)
    wet = hour <= plan.wet
    meeting = wet and (hour - 1) % 24 == 0 and plan.room > 0
    expected = old.moisture
    if wet:
        source = (hour - 1) % 24
        if hour > 1:
            await client.water_plant(1, 100 + source, clock.wall, message=10_000 + hour)
            expected = moisture.water(expected)
        await client._receive(1, 200 + source, clock.wall, "reaction", 20_000 + hour)
        if meeting:
            occupants = {client._person("voice", 1, 300 + i) for i in range(plan.room)}
            client._voice_sessions[1] = {1: bot.VoiceSession(occupants, (hour - 1) * observation.STEP)}
    for _ in range(0, observation.STEP, observation.PULSE):
        clock.advance(observation.PULSE)
        await client.advance_life(1, clock.wall)
    credits = 0
    if meeting:
        client._voice_sessions.pop(1, None)
        credits = sum(w.count for w in client._voice_windows.values())
        if credits != plan.room * (observation.STEP // s.VOICE_CREDIT_SECONDS):
            raise ValueError("Shared voice credits did not settle")
    state = client._states[1]
    p, before = state.structure, old.structure
    if not state.clock or (
        state.clock.ticks != hour
        or state.clock.wall != clock.wall
        or state.clock.elapsed != hour * observation.STEP
        or state.clock.elapsed != state.clock.sample
        or state.moisture != moisture.decay(expected, observation.STEP)
    ):
        raise ValueError("Observed clock or moisture mismatch")
    changed = p.generation != before.generation
    dead = s.dead_node_count(p)
    lost = 0 if changed else dead - s.dead_node_count(before)
    if changed:
        if (
            old.dead_ticks + 1 != bot.DEAD_PHASE_TICKS
            or not s.is_dead(before)
            or p != s.germinate_successor(before)
            or 1 in client._yearly
        ):
            raise ValueError("Premature or incorrect succession")
        edges = ["succession", "germination"]
    elif p.step_count == before.step_count:
        if not s.is_dead(p) or p != before or state.dead_ticks != old.dead_ticks + 1:
            raise ValueError("Unexpected countdown state")
        edges = []
    else:
        if lost < 0 or p.step_count != before.step_count + 1:
            raise ValueError("Invalid growth boundary")
        edges = history.transitions(before, p, lost)
    names = ["successor"] if changed else list(edges)
    if not changed and not s.is_germ(p) and not s.is_dead(p):
        if hour == 24:
            names.append("young")
        if len(p.nodes) >= s.BLOOM_MIN_NODES:
            names.append("mature")
        if p.epiphyte and len(p.epiphyte.structure.nodes) >= 12:
            names.append("guest")
        if state.moisture < moisture.WITHERED_MAX:
            names.append("drought")
        if dead * 5 >= len(p.nodes):
            names.append("scarred")
        if not p.active_tips:
            names.append("tipless")
    rings = client._cross_section(1, clock.wall)
    if rings:
        names.append("rings")
    if hour == plan.hours and not changed:
        names.append("last")
    row = dict(
        hour=hour,
        at=clock.wall,
        elapsed=state.clock.elapsed,
        generation=p.generation,
        step=p.step_count,
        moisture=state.moisture,
        voice=client._voice_activity(1, clock.wall),
        voice_credits=credits,
        dead_ticks=state.dead_ticks,
        nodes=len(p.nodes),
        tips=len(p.active_tips),
        dead=dead,
        guest=len(p.epiphyte.structure.nodes) if p.epiphyte else 0,
        lost=lost,
        rings=len(rings),
        edges=edges,
        stats=asdict(p.stats),
    )
    return row, names


def _journal(client: bot.EpiphyteClient, series: list[Report], plan: Plan) -> Report:
    store = client._storage
    if not store or store.load_all() != client._states or store.load_all_yearly_rings() != client._yearly:
        raise ValueError("Unexpected final stored population")
    db = store._connection
    events = [
        dict(r)
        for r in db.execute(
            "SELECT generation,step,kind,seed,observed_at,lost,version FROM life_event ORDER BY rowid"
        )
    ]
    expected = [("germination", plan.start, None)]
    for row in series:
        expected.extend(
            (kind, row["at"], row["lost"] if kind == "tissue_loss" else None) for kind in row["edges"]
        )
    if expected != [(r["kind"], r["observed_at"], r["lost"]) for r in events]:
        raise ValueError("Stored journal differs from the observed transitions")
    finals = [
        dict(
            generation=g,
            digest=d,
            png=hashlib.sha256(image).hexdigest(),
            body=hashlib.sha256(raw.encode()).hexdigest(),
            parameters=json.loads(params),
        )
        for g, d, image, raw, params in db.execute(
            "SELECT generation,digest,png,structure,parameters FROM plant_portrait "
            "WHERE kind='final' ORDER BY generation"
        )
    ]
    if len(finals) != client._states[1].structure.generation - 1:
        raise ValueError("Incomplete predecessor chain")
    years = [asdict(y) for _, y in sorted(client._yearly.get(1, {}).items())]
    return dict(events=events, finals=finals, years=years)


async def follow(plan: Plan, save: Callable[[View], None]) -> Report:
    """Visit every real observation and verify the stopped file before discarding it."""
    clock = transport.Clock(plan.start)
    viewed: Report = {}
    series: list[Report] = []
    requests: list[int] = []
    with offline.work() as root:
        path, key = root / "life.db", offline.key_file(root)
        with closing(storage.Storage(str(path))) as empty:
            if empty.start(key.read_bytes()) != ({}, {}):
                raise ValueError("Expected new synthetic storage")
        async with transport.session(path, key, clock, transport.Messages()) as client:
            with patch.object(bot, "random", SimpleNamespace(getrandbits=lambda bits: plan.seed)):
                if not await client.germinate_plant(1, 1001, clock.wall):
                    raise ValueError("No germination")
            if client._states[1].structure != s.germinate(plan.seed):
                raise ValueError("Wrong founder")
            _frame(client, clock, 0, ["dormant"], viewed, save)
            water = 0.0
            for i in range(plan.initial):
                await client.water_plant(1, 10 + i, clock.wall, message=1000 + i)
                water = moisture.water(water)
            if client._states[1].moisture != water:
                raise ValueError("Unexpected initial credits")
            _frame(client, clock, 0, ["wet"], viewed, save)
            with patch.object(client, "_request", requests.append):
                for hour in range(1, plan.hours + 1):
                    row, names = await _hour(client, clock, plan, hour)
                    series.append(row)
                    _frame(client, clock, hour, names, viewed, save)
                    if row["generation"] != 1:
                        break
            if requests != [1] * len(series):
                raise ValueError("Expected one ordinary delivery request per observed hour")
            data = _journal(client, series, plan)
        if clearwater.verify(path, key.read_bytes()) != (1, 0):
            raise ValueError("Unverified synthetic lifetime")
    return dict(inputs=plan.inputs(), requests=len(requests), views=viewed, series=series, **data)
