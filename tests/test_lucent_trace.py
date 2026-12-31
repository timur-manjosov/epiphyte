"""The offline probe observes synthetic scheduling. It must not turn into a log of inputs."""

import asyncio
import gc
import itertools
import json
import operator
import threading
import time

import pytest

from lab.trace import Edge, Phase, Timeline


def test_record_limit_and_closed_diagnostic_vocabulary() -> None:
    trace = Timeline(3)
    with pytest.raises(ValueError):
        Timeline(0)
    with pytest.raises(ValueError):
        Timeline(1_000_000)
    with pytest.raises(ValueError), trace.bind(1 << 60):
        pytest.fail()
    with pytest.raises(ValueError):
        trace.point(Phase.OUTBOX, 1 << 60)
    with pytest.raises(TypeError):
        operator.methodcaller("point", "untrusted")(trace)
    for i in range(7):
        trace.point(Phase.OUTBOX, i)
    assert [row.value for row in trace.rows()] == [0, 1, 2]
    assert trace.dropped == 4
    data = trace.export()
    assert data["dropped"] == 4 and len(data["rows"]) == 3
    assert "untrusted" not in json.dumps(data).lower()


def test_recording_preserves_worker_context_and_sanitises_exceptions() -> None:
    trace = Timeline(128)

    def sample() -> int:
        with trace.span(Phase.WORKER):
            return threading.get_ident()

    async def run() -> int:
        with trace.bind(7), trace.span(Phase.READING):
            worker = await asyncio.to_thread(sample)
        with pytest.raises(ValueError), trace.span(Phase.SQL_WRITE):
            raise ValueError("unwanted statement parameters")
        with pytest.raises(asyncio.CancelledError), trace.span(Phase.RENDER):
            raise asyncio.CancelledError
        return worker

    worker = asyncio.run(run())
    rows = list(trace.rows())
    assert [s.edge for s in rows] == [
        Edge.BEGIN,
        Edge.BEGIN,
        Edge.END,
        Edge.END,
        Edge.BEGIN,
        Edge.ERROR,
        Edge.BEGIN,
        Edge.CANCEL,
    ]
    assert [s.lane for s in rows] == [0, 1, 1, 0, 0, 0, 0, 0]
    assert [s.group for s in rows] == [7] * 4 + [0] * 4
    assert all(0 <= a.ns <= b.ns and a.cpu <= b.cpu for a, b in itertools.pairwise(rows))
    assert 0 <= rows[1].thread_cpu <= rows[2].thread_cpu
    assert worker != threading.get_ident()
    text = json.dumps(trace.export())
    assert "unwanted" not in text and "statement parameters" not in text
    assert str(worker) not in text and str(threading.get_ident()) not in text


def test_gc_hooks_have_a_lifetime_and_share_the_wake_clock() -> None:
    trace = Timeline(1024)
    previous = list(gc.callbacks)
    original = gc.get_threshold()
    enabled = gc.isenabled()
    target = time.perf_counter_ns()
    with pytest.raises(RuntimeError), trace.collections():
        gc.collect(0)
        trace.wake(target)
        raise RuntimeError
    assert gc.callbacks == previous
    assert gc.isenabled() == enabled and gc.get_threshold() == original
    rows = list(trace.rows())
    event = next(s for s in rows if s.phase is Phase.WAKE)
    runs = [s for s in rows if s.phase is Phase.COLLECTION and s.value == 0]
    assert len(runs) >= 2 and runs[-2].edge is Edge.BEGIN and runs[-1].edge is Edge.END
    assert event.due <= runs[-2].ns <= runs[-1].ns <= event.ns
    assert trace.dropped == 0
