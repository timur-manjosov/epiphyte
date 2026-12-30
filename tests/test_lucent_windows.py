"""Clock boundaries, non-additive overlaps and sample completeness in event work."""

import asyncio
import gc
import threading
import time

import pytest

from lab import windows
from lab.trace import Edge, Phase, Stamp, Timeline


def _mark(ms, phase, edge, *, lane=0, due=0, group=0, value=0):
    t = int(ms * 1e6)
    return Stamp(t, t, t, lane, group, phase, edge, value, int(due * 1e6))


def test_an_event_pause_can_intersect_both_painters_a_collection_and_a_transaction():
    marks = [
        _mark(1, Phase.RENDER, Edge.BEGIN, lane=1),
        _mark(2, Phase.RENDER, Edge.BEGIN, lane=2),
        _mark(3, Phase.SQL_COMMIT, Edge.BEGIN, lane=3),
        _mark(17, Phase.COLLECTION, Edge.BEGIN, lane=2, value=2),
        _mark(29, Phase.COLLECTION, Edge.END, lane=2, value=2),
        _mark(30, Phase.SQL_COMMIT, Edge.END, lane=3),
        _mark(31, Phase.RENDER, Edge.END, lane=2),
        _mark(45, Phase.WAKE, Edge.POINT, due=5),
        _mark(52, Phase.RENDER, Edge.END, lane=1),
        _mark(53, Phase.WAKE, Edge.POINT, due=52),
    ]
    report = windows.correlate(marks, [])
    assert report["durations_ms"]["RENDER"] == [29, 51]
    assert report["durations_ms"]["COLLECTION_2"] == [12]
    assert len(report["pauses"]) == 1
    pause = report["pauses"][0]
    assert pause["delay_ms"] == 40
    assert pause["duration_in_jobs_ms"] == {"SQL_COMMIT": 25, "COLLECTION_2": 12, "RENDER": 66}
    assert pause["counters"] is None
    with pytest.raises(ValueError):
        windows.correlate(marks[:-2], [])
    with pytest.raises(ValueError):
        windows.correlate(marks[1:], [])


def test_an_executor_wait_needs_both_matching_boundaries():
    marks = [
        _mark(0, Phase.SUBMIT, Edge.POINT, group=7, value=4),
        _mark(10, Phase.WORKER, Edge.BEGIN, group=7, value=4, lane=1),
        _mark(35, Phase.WORKER, Edge.ERROR, group=7, value=4, lane=1),
    ]
    report = windows.correlate(marks, [])
    assert report["durations_ms"]["WORKER"] == [25]
    assert report["durations_ms"]["EXECUTOR_WAIT"] == [10]
    for cut in (marks[1:], marks[:1], marks[:2], list(reversed(marks))):
        with pytest.raises(ValueError):
            windows.correlate(cut, [])


def test_no_trailing_application_assertions_or_unbounded_gc_callbacks_in_the_measured_window():
    async def run():
        original, cfg = gc.callbacks.copy(), gc.get_threshold()
        for diagnostics in (False, True):
            with windows.record(diagnostics) as trace:
                assert isinstance(trace, Timeline) == diagnostics
                async with windows.measure(trace) as result:
                    # Hold a real worker across a complete loop turn.
                    gate = threading.Event()
                    try:
                        asyncio.get_running_loop().call_later(0.030, gate.set)
                        assert await asyncio.to_thread(gate.wait, 3)
                    finally:
                        gate.set()
                before = result.copy()
                if trace is not None:
                    trace.point(Phase.PUBLISH)
            assert result["wall_ms"] > 0 and result["cpu_ms"] >= 0
            assert len(result["wakes_ms"]) == result["lag"]["n"] > 0
            assert result == before
            assert original == gc.callbacks and cfg == gc.get_threshold()
            if diagnostics:
                assert trace
                stamps = list(trace.rows())
                assert stamps[-1].phase == Phase.PUBLISH
                assert len(result["wakes_ms"]) == sum(s.phase == Phase.WAKE for s in stamps)
                assert all(s.ns <= time.perf_counter_ns() for s in stamps)
            else:
                assert "counters" not in result

    asyncio.run(run())
