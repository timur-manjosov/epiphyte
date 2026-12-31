"""Independent 1 ms event windows and bounded, optional cause diagnostics.

Use the same relative sleep as the earlier paired controls. Each deadline
counts once. Delays are elapsed time after that deadline, never a guess at
how many timers might have been late. Stop before any post-run comparisons.
"""

from __future__ import annotations

import asyncio
import threading
import time
from bisect import bisect_left
from collections import Counter, defaultdict
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import asynccontextmanager, contextmanager
from operator import attrgetter

from lab.control import Report
from lab.probes import observe
from lab.statistics import describe
from lab.system import Counters, Pulse
from lab.trace import Edge, Phase, Stamp, Timeline

LIMITS = (15, 30, 50, 100, 200)
_TICK = 1_000_000
_MAX_WAKES = 65_536


@contextmanager
def record(diagnostics: bool) -> Iterator[Timeline | None]:
    """Attach the separately measured diagnostic treatment to a disposable process."""
    if not diagnostics:
        yield None
        return
    trace = Timeline(65_536)
    with observe(trace):
        yield trace
    if trace.dropped:
        raise ValueError("Incomplete diagnostic trace")


@contextmanager
def _sample(trace: Timeline | None, result: Report) -> Iterator[None]:
    if trace is None:
        yield
        return
    pulse = Pulse(trace, 4096)
    stop = threading.Event()

    def poll() -> None:
        while not stop.wait(0.025):
            pulse.sample()

    thread = threading.Thread(target=poll, name="lab-sample")
    pulse.sample()
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
        pulse.sample()
    if pulse.dropped:
        raise ValueError("Incomplete kernel samples")
    result.update(counters=pulse.rows, counter_names=Counters._fields)


@asynccontextmanager
async def measure(trace: Timeline | None) -> AsyncIterator[Report]:
    """Measure only the enclosed work, including any wake due before the last completion."""
    result: Report = {}
    ready = asyncio.Event()
    ticks: list[float] = []
    end = 0

    async def ticker() -> None:
        ready.set()
        while not end:
            due = time.perf_counter_ns() + _TICK
            await asyncio.sleep(_TICK / 1e9)
            if end and due > end:
                return
            delay = trace.wake(due) if trace else time.perf_counter_ns() - due
            if len(ticks) == _MAX_WAKES:
                raise ValueError("Split the workload into shorter windows")
            ticks.append(max(0.0, delay / 1e6))

    with _sample(trace, result):
        task = asyncio.create_task(ticker())
        try:
            await ready.wait()
            start, cpu = time.perf_counter_ns(), time.process_time_ns()
            if trace:
                result["begin_ns"] = trace.clock()[0]
            yield result
        finally:
            end, used = time.perf_counter_ns(), time.process_time_ns()
            if trace:
                result["end_ns"] = trace.clock()[0]
            await task
            if trace:
                result["drained_ns"] = trace.clock()[0]
    result.update(
        wall_ms=(end - start) / 1e6,
        cpu_ms=(used - cpu) / 1e6,
        wakes_ms=ticks,
        lag=describe(ticks, LIMITS) if ticks else None,
    )


def _bounds(rows: Sequence[Counters], start: int, end: int) -> Report | None:
    if not rows:
        return None
    left = bisect_left(rows, start, key=attrgetter("ns")) - 1
    right = bisect_left(rows, end, key=attrgetter("ns"))
    if left < 0 or right >= len(rows):
        return None
    a, b = rows[left], rows[right]
    delta: Report = {}
    for key in ("ns", "cpu", "main_wait_ns", "read_bytes", "write_bytes", "nr_throttled", "throttled_usec"):
        low, high = a._asdict()[key], b._asdict()[key]
        delta[key] = high - low if low is not None and high is not None else None
    return delta


def correlate(marks: Sequence[Stamp], counters: Sequence[Counters]) -> Report:
    """Pair real boundaries by phase, worker, synthetic operation and nesting.

    Overlap is a sum of job time, not exclusive wall time. The kernel
    counters bracket the interval and can include unrelated cgroup work.
    """
    durations: dict[str, list[float]] = defaultdict(list)
    cpu: dict[str, list[float]] = defaultdict(list)
    stacks: dict[tuple[Phase, int, int, int], list[Stamp]] = defaultdict(list)
    spans: list[tuple[str, int, int]] = []
    waits: dict[int, Stamp] = {}
    prior = 0
    wakes = []
    for mark in marks:
        if mark.ns < prior:
            raise ValueError("Out-of-order trace")
        prior = mark.ns
        key = mark.phase, mark.lane, mark.group, mark.value
        if mark.edge == Edge.POINT:
            if mark.phase == Phase.WAKE:
                wakes.append(mark)
            elif mark.phase == Phase.SUBMIT:
                if mark.value in waits:
                    raise ValueError("Duplicate submission")
                waits[mark.value] = mark
        elif mark.edge == Edge.BEGIN:
            if mark.phase == Phase.WORKER:
                request = waits.pop(mark.value, None)
                if not request or request.group != mark.group:
                    raise ValueError("Missing or unrelated submission")
                durations["EXECUTOR_WAIT"].append((mark.ns - request.ns) / 1e6)
                spans.append(("EXECUTOR_WAIT", request.ns, mark.ns))
            stacks[key].append(mark)
        else:
            if not stacks[key]:
                raise ValueError("Unmatched end")
            start = stacks[key].pop()
            label = mark.phase.name
            if mark.phase == Phase.COLLECTION:
                label += f"_{mark.value}"
            spans.append((label, start.ns, mark.ns))
            durations[label].append((mark.ns - start.ns) / 1e6)
            cpu[label].append((mark.thread_cpu - start.thread_cpu) / 1e6)
    if waits or any(stacks.values()):
        raise ValueError("Unfinished work in trace")
    pauses = []
    for wake in wakes:
        lag = (wake.ns - wake.due) / 1e6
        if lag <= LIMITS[0]:
            continue
        overlap: Counter[str] = Counter()
        for label, lo, hi in spans:
            amount = min(wake.ns, hi) - max(wake.due, lo)
            if amount > 0:
                overlap[label] += amount
        pauses.append(
            dict(
                target_ns=wake.due,
                delay_ms=lag,
                duration_in_jobs_ms={k: v / 1e6 for k, v in overlap.items()},
                counters=_bounds(counters, wake.due, wake.ns),
            )
        )
    return dict(durations_ms=dict(durations), thread_cpu_ms=dict(cpu), pauses=pauses)


def finish(trace: Timeline | None, result: Report) -> None:
    """Keep the measured window only. Late wakes include deadlines through the last completion."""
    if not trace:
        return
    data = trace.export()
    data["rows"] = rows = [s for s in data["rows"] if result["begin_ns"] <= s.ns <= result["drained_ns"]]
    if data["dropped"] or result["wakes_ms"] != [
        max(0.0, (s.ns - s.due) / 1e6) for s in rows if s.phase == Phase.WAKE
    ]:
        raise ValueError("Incomplete diagnostic window")
    result.update(trace=data, diagnosis=correlate(rows, result["counters"]))
