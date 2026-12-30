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
