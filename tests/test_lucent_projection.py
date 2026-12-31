"""Only the CPU-bound reading of very large skeletons may borrow the shared lock."""

import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest

import flow
import structure as s
from aureole import scene
from jadeweave import anatomy


def _trunk(n: int) -> s.Structure:
    nodes = tuple(
        s.Node(i, i - 1 if i else None, 0, float(i), 90.0, i, 0, s.NodeState.WOODY) for i in range(n)
    )
    p = s.Structure(nodes, n, 7)
    s.validate(p)
    return p


def test_large_reads_do_not_compete_or_block_small_bodies_and_release_after_error() -> None:
    large = _trunk(17 * anatomy.CHUNK)
    small = _trunk(2)
    g = s.genome_from_seed(7)
    started, attempted, finish = threading.Event(), threading.Event(), threading.Event()
    entered = []

    class Probe:
        def __init__(self) -> None:
            self.lock = threading.Lock()

        def __enter__(self) -> None:
            if self.lock.locked():
                attempted.set()
            assert self.lock.acquire(timeout=5)

        def __exit__(self, *_: object) -> None:
            self.lock.release()

    real = anatomy.analyse

    def read(plant, genome, pause):
        entered.append(plant)
        if len(entered) == 1:
            started.set()
            assert finish.wait(5)
            raise ValueError("synthetic read failure")
        return real(plant, genome, pause)

    guard = Probe()
    with (
        patch.object(scene, "_LARGE_READ", guard),
        patch.object(anatomy, "analyse", read),
        ThreadPoolExecutor(max_workers=2) as workers,
    ):
        first = workers.submit(scene._bodies, large, g, None)
        assert started.wait(5)
        second = workers.submit(scene._bodies, large, g, None)
        try:
            assert attempted.wait(5) and entered == [large]
            assert scene._bodies(small, g, None)[0].plant is small
        finally:
            finish.set()
        with pytest.raises(ValueError, match="synthetic"):
            first.result(timeout=5)
        assert second.result(timeout=5)[0].plant is large
        assert entered == [large, small, large] and not guard.lock.locked()


def test_large_analyses_still_project_concurrently_with_distinct_winds() -> None:
    large = _trunk(17 * anatomy.CHUNK)
    expected = [flow.paint(large, 0.8, 0.0, (), wind) for wind in (False, True)]
    assert expected[0] != expected[1]
    meet = threading.Barrier(2, timeout=10)
    project = anatomy.project

    def aligned(*args, **kwargs):
        meet.wait()
        return project(*args, **kwargs)

    with patch.object(anatomy, "project", aligned), ThreadPoolExecutor(max_workers=2) as workers:
        actual = [workers.submit(flow.paint, large, 0.8, 0.0, (), wind) for wind in (False, True)]
        assert [f.result(timeout=10) for f in actual] == expected


def test_still_buffers_are_borrowed_only_after_a_complete_plan() -> None:
    """A failed geometry pass cannot pay for, or pin, three full-size planes."""
    plant = _trunk(17 * anatomy.CHUNK)
    orders = []
    allocate = scene.Plate.__init__
    arrange = scene.portrait.arrange

    def request(self, size):
        orders.append("plate")
        allocate(self, size)

    def visit(*args, **kwargs):
        marks = arrange(*args, **kwargs)
        orders.append("ready")
        return marks

    with patch.object(scene.Plate, "__init__", request):
        with (
            patch.object(scene.portrait, "arrange", side_effect=ValueError("incomplete")),
            pytest.raises(ValueError, match="incomplete"),
        ):
            flow.paint(plant, 0.75, 0, (), True)
        assert not orders
        with patch.object(scene.portrait, "arrange", visit):
            assert flow.paint(plant, 0.75, 0, (), True).startswith(b"\x89PNG")
    assert orders == ["ready", "plate"]


def test_only_overlapping_views_of_the_exact_verified_graph_can_borrow_geometry(monkeypatch):
    import weakref
    from dataclasses import FrozenInstanceError, replace

    import snapshot

    g = s.genome_from_seed(7)
    large = _trunk(17 * anatomy.CHUNK)
    first = scene._bodies(large, g, None)
    # A direct reader has no prior proof of primitive immutability.
    assert snapshot.recall(large) is None
    assert scene._bodies(large, g, None)[0] is not first[0]
    flow.fingerprint(large, 0.8, 0.0, (), True)
    main = scene._bodies(large, g, None)
    same = scene._bodies(large, g, None)
    assert same is not main and same[0] is main[0]
    assert not hasattr(main[0].genome, "__dict__")
    # Neither an eviction nor an equal value of a different runtime type
    # provides the witness needed for sharing. Both views still render.
    with monkeypatch.context() as fresh:
        fresh.setattr(snapshot, "recall", lambda _: None)
        assert scene._bodies(large, g, None)[0] is not main[0]
    changed = replace(g, bloom_hue=0)
    assert changed == g
    assert scene._bodies(large, changed, None)[0] is not main[0]
    assert scene._bodies(large, g, None)[0] is main[0]
    for plane in ("x", "y", "ends", "protected", "continuation"):
        with pytest.raises(TypeError):
            getattr(main[0], plane)[1] = 0
    with pytest.raises(FrozenInstanceError):
        main[0].plant = _trunk(2)
    same.clear()
    assert len(main) == 1
    witness = weakref.ref(main[0])
    del main
    assert witness() is None

    guest = s.Epiphyte(7, s.germinate(s._epiphyte_seed(7)))
    family = replace(large, epiphyte=guest)
    s.validate(family)
    for p in (family, large):
        flow.fingerprint(p, 0.8, 0.0, (), False)
    group = scene._bodies(family, g, None)
    borrowed = scene._bodies(family, g, None)
    assert len(group) == 2 and all(a is b for a, b in zip(group, borrowed, strict=True))
    assert not hasattr(group[1].genome, "__dict__")
    assert scene._bodies(family, s.genome_from_seed(8), None)[0] is not group[0]
    duplicate = replace(family)
    flow.fingerprint(duplicate, 0.8, 0.0, (), False)
    other = scene._bodies(duplicate, g, None)
    assert all(a is not b for a, b in zip(group, other, strict=True))
    assert other[0].plant is duplicate
    # A partial plan cannot be attached to a later request.
    del other[1]
    assert scene._bodies(duplicate, g, None)[0] is not other[0]
    assert scene._bodies(large, g, None)[0].plant is large


def test_overlapping_winds_borrow_the_plan_once_and_keep_separate_projected_positions():
    from collections import Counter

    large = _trunk(17 * anatomy.CHUNK)
    keys = [flow.fingerprint(large, 0.8, 0.0, (), w) for w in (False, True)]
    assert keys[0] != keys[1]
    started = threading.Barrier(2, timeout=10)
    calls = Counter()
    seen = []
    original = anatomy.analyse
    arrange = scene.portrait.arrange

    def analyse(*args):
        calls["analyse"] += 1
        return original(*args)

    def visit(layers, *args):
        seen.append(layers[0])
        started.wait()
        return arrange(layers, *args)

    with (
        patch.object(anatomy, "analyse", analyse),
        patch.object(scene.portrait, "arrange", visit),
        ThreadPoolExecutor(max_workers=2) as workers,
    ):
        jobs = [workers.submit(flow.paint, large, 0.8, 0.0, (), wind) for wind in (False, True)]
        cold, windy = (f.result(timeout=12) for f in jobs)
    assert cold != windy
    assert calls == {"analyse": 1}
    a, b = seen
    assert a.body is b.body and a is not b
    assert a.x is not b.x and a.y is not b.y and a.distal is not b.distal
    assert cold == flow.paint(large, 0.8, 0.0, (), False)
    assert windy == flow.paint(large, 0.8, 0.0, (), True)
