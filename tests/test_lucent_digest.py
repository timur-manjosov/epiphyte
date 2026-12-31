"""A digest may outlive a lookup. It must never extend the lifetime of a plant."""

import gc
import math
import threading
import weakref
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace

import pytest

import aureole
import flow
import snapshot
import structure as s

SEED = 0x5A5A_1234_ABCD_0F0F


def _loaded(steps: int = 360) -> s.Structure:
    plant = s.grow(s.germinate(SEED), s.genome_from_seed(SEED), 0.7, steps, 0.8, 0.5, 0.5)
    result = s.deserialize(s.serialize(plant))
    s.validate(result)
    return result


def _key(p: s.Structure, water: float = 0.7, wind: bool = False, phase: int = 0) -> bytes:
    return flow.fingerprint(p, water, 0.0, (), wind, phase)


def test_published_graph_has_no_writable_instance_dictionaries() -> None:
    p = _loaded(2688)
    guest = p.epiphyte
    assert guest is not None
    for part in (p, p.stats, p.nodes[0], guest, guest.structure, guest.structure.nodes[0]):
        assert not hasattr(part, "__dict__")
    with pytest.raises(FrozenInstanceError):
        p.nodes[0].__setattr__("x", 1.0)
    assert type(p.nodes) is tuple and type(guest.structure.active_tips) is tuple


def test_repeated_reads_share_only_the_body_not_the_display(monkeypatch: pytest.MonkeyPatch) -> None:
    p = _loaded()
    # Recorded by the pristine Vesper process, before any changes to the record classes.
    expected = "12eec75a9f9434125f22e90d2dacc390be3fc0c6eb4d8262a28a829c6be7dd31"
    assert flow._body(p).hex() == expected
    original = flow._scan
    traversals = 0

    def counted(plant: s.Structure) -> snapshot.Facts:
        nonlocal traversals
        traversals += 1
        return original(plant)

    monkeypatch.setattr(flow, "_scan", counted)
    first = _key(p)
    assert first == flow.digest(
        (flow.VERSION, aureole.VERSION, flow.GROWN_RUNTIME, expected, 0.7, 0.0, False, 0)
    )
    assert _key(p) == first
    assert len({first, _key(p, math.nextafter(0.7, 1)), _key(p, wind=True), _key(p, phase=1)}) == 4
    assert traversals == 1
    assert _key(replace(p)) == first
    assert traversals == 2  # equal but separately owned
    q = replace(p, step_count=p.step_count + 1)
    assert _key(q) != first and traversals == 3


def test_old_snapshots_and_guests_are_collectable_even_with_cached_digests() -> None:
    p = _loaded(2688)
    assert p.epiphyte is not None
    host = weakref.ref(p)
    guest = weakref.ref(p.epiphyte.structure)
    _key(p)
    del p
    gc.collect()
    assert host() is guest() is None


def test_a_reused_address_must_not_return_a_previous_digest(monkeypatch: pytest.MonkeyPatch) -> None:
    p = _loaded()
    q = replace(p, step_count=p.step_count + 1)
    old = flow._body(p)
    # Represent address reuse directly so this test never depends on allocator behaviour.
    stale = OrderedDict({id(q): (weakref.ref(p), snapshot.Facts(old, 0))})
    monkeypatch.setattr(snapshot, "_recent", stale)
    assert flow._shared_body(q) == flow._body(q) != old
    assert stale[id(q)][0]() is q
    del p
    gc.collect()
    assert flow._shared_body(q) == flow._body(q)


def test_old_results_are_bounded_and_eviction_cannot_change_a_key(monkeypatch: pytest.MonkeyPatch) -> None:
    p = _loaded()
    family = [replace(p, step_count=p.step_count + i) for i in range(snapshot.LIMIT + 2)]
    monkeypatch.setattr(snapshot, "_recent", OrderedDict())
    keys = [_key(q) for q in family]
    assert len(set(keys)) == len(family)
    assert len(snapshot._recent) == snapshot.LIMIT
    assert id(family[0]) not in snapshot._recent
    assert _key(family[0]) == keys[0] and len(snapshot._recent) == snapshot.LIMIT


def test_only_success_is_reusable(monkeypatch: pytest.MonkeyPatch) -> None:
    p = _loaded()
    original = flow._scan
    ready = threading.Event()
    release = threading.Event()
    calls = 0

    def unstable(plant: s.Structure) -> snapshot.Facts:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise ValueError("unavailable")
        ready.set()
        assert release.wait(5)
        return original(plant)

    monkeypatch.setattr(flow, "_scan", unstable)
    with pytest.raises(ValueError, match="unavailable"):
        _key(p)
    assert not flow._hashing
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs = [pool.submit(_key, p) for _ in range(8)]
        try:
            assert ready.wait(3)
        finally:
            release.set()
        assert len({job.result(timeout=3) for job in jobs}) == 1
    assert _key(p) == jobs[0].result() and calls == 2
    assert not flow._hashing


def test_cannot_memoize_mutable_or_incoherent_records() -> None:
    p = _loaded()
    assert p.active_tips

    class Editable(float):
        pass

    def mutable(field: str) -> s.Structure:
        # Deliberately create a malformed record before the first read.
        bad = replace(p)
        object.__setattr__(bad, field, list(getattr(p, field)))
        return bad

    editable = replace(p.nodes[0], x=Editable(p.nodes[0].x))
    for malformed in (
        mutable("nodes"),
        replace(p, nodes=(editable, *p.nodes[1:])),
        replace(p, active_tips=()),
        mutable("active_tips"),
    ):
        with pytest.raises(ValueError):
            _key(malformed)
        assert not flow._hashing


@pytest.mark.parametrize("dead", [False, True])
def test_one_complete_traversal_per_host_also_serves_alt_text_and_instruments(
    monkeypatch: pytest.MonkeyPatch, dead: bool
) -> None:
    import presentation

    p = _loaded(2688)
    if dead:
        p = replace(p, nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in p.nodes), active_tips=())
    s.validate(p)

    def describe() -> tuple[str, presentation.Panel]:
        return presentation.alt_text(p, 0.7), presentation.compose_instruments(p, 0.7, 3600)

    expected = describe()
    _key(p)
    state = vars(s.Node)["state"]
    reads = 0

    def counted(node: s.Node) -> s.NodeState:
        nonlocal reads
        reads += 1
        value: s.NodeState = state.__get__(node, s.Node)
        return value

    # Count actual graph reads without relying on a wall-clock threshold.
    monkeypatch.setattr(s.Node, "state", property(counted))
    assert describe() == expected
    assert reads < 16
    assert describe() == expected
    assert reads < 32
