"""Small, bounded numerical traces for isolated, synthetic diagnostics.

Never install hooks in a live client. Read a trace only after the workers
have joined and the collector callback has been removed. The recorder
itself allocates one fixed block, not a new tracked object per mark.
"""

from __future__ import annotations

import asyncio
import gc
import threading
import time
from array import array
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from enum import IntEnum, auto
from typing import NamedTuple, TypedDict


class Phase(IntEnum):
    """The complete vocabulary. Tags, parameters and object names do not cross the boundary."""

    WAKE = auto()
    INTERACTION = auto()
    DEFER = auto()
    READING = auto()
    SNAPSHOT = auto()
    KEY = auto()
    LITERATURE = auto()
    INSTRUMENT = auto()
    ALT = auto()
    MEDIA = auto()
    REPLY = auto()
    ADMIT = auto()
    SUBMIT = auto()
    WORKER = auto()
    RENDER = auto()
    ANALYSE = auto()
    PROJECT = auto()
    ARRANGE = auto()
    RASTER = auto()
    COMPOSE = auto()
    PNG = auto()
    ANIMATION = auto()
    GIF = auto()
    QUEUE = auto()
    OUTBOX = auto()
    TICK = auto()
    ADVANCE = auto()
    VALIDATE = auto()
    SERIALISE = auto()
    PUBLISH = auto()
    SQL_BEGIN = auto()
    SQL_READ = auto()
    SQL_WRITE = auto()
    SQL_COMMIT = auto()
    SQL_ROLLBACK = auto()
    SQL_CHECKPOINT = auto()
    BACKUP = auto()
    COLLECTION = auto()
    SAVE = auto()
    GUARD = auto()
    DECODE = auto()
    DB_WAIT = auto()
    STORE_TICK = auto()
    MOCK = auto()


class Edge(IntEnum):
    """Span boundaries distinguish withdrawal and failure without copying exceptions."""

    POINT = 0
    BEGIN = auto()
    END = auto()
    ERROR = auto()
    CANCEL = auto()


class Stamp(NamedTuple):
    """Clocks in ns. Thread CPU is local to the lane, other clocks are relative to construction."""

    ns: int
    cpu: int
    thread_cpu: int
    lane: int
    group: int
    phase: Phase
    edge: Edge
    value: int
    due: int


class TraceData(TypedDict):
    """Self-describing export with an explicit truncation count."""

    columns: tuple[str, ...]
    phases: dict[str, int]
    edges: dict[str, int]
    rows: list[Stamp]
    dropped: int


def _count(number: int) -> None:
    if type(number) is not int or not 0 <= number <= 65_535:
        raise ValueError("Expected a small synthetic ordinal or count")


_WIDTH = len(Stamp._fields)


class Timeline:
    """One clock across loop, collector and threads. Keep the first N marks, never overwrite."""

    def __init__(self, limit: int = 16_384) -> None:
        if type(limit) is not int or not 1 <= limit <= 65_536:
            raise ValueError("Invalid trace size")
        self._data = array("q", [0]) * (limit * _WIDTH)
        self._group = ContextVar[int]("scenario", default=0)
        self._lanes = {threading.get_ident(): 0}
        self._lock = threading.RLock()
        self._size = self.dropped = 0
        self._start = time.perf_counter_ns()
        self._cpu = time.process_time_ns()

    @property
    def ordinal(self) -> int:
        """Current synthetic operation, including at the point of submission."""
        return self._group.get()

    def clock(self) -> tuple[int, int]:
        """Get wall and process CPU readings on this trace's two axes."""
        return time.perf_counter_ns() - self._start, time.process_time_ns() - self._cpu

    @contextmanager
    def bind(self, ordinal: int) -> Iterator[None]:
        """Associate this operation and its children with a synthetic scenario ordinal."""
        _count(ordinal)
        token = self._group.set(ordinal)
        try:
            yield
        finally:
            self._group.reset(token)

    def _record(self, phase: Phase, edge: Edge, value: int = 0, target: int | None = None) -> int:
        if type(phase) is not Phase:
            raise TypeError("Unknown phase")
        _count(value)
        with self._lock:
            data, i = self._data, self._size
            if i == len(data):
                self.dropped += 1
                return 0
            data[i] = time.perf_counter_ns() - self._start
            data[i + 1] = time.process_time_ns() - self._cpu
            data[i + 2] = time.thread_time_ns()
            data[i + 3] = self._lanes.setdefault(threading.get_ident(), len(self._lanes))
            data[i + 4] = self._group.get()
            data[i + 5] = phase
            data[i + 6] = edge
            data[i + 7] = value
            data[i + 8] = 0 if target is None else target - self._start
            self._size += _WIDTH
            return data[i] - data[i + 8]

    def point(self, phase: Phase, value: int = 0, *, target: int | None = None) -> None:
        """Mark a count or scheduled event. Target uses perf_counter_ns."""
        self._record(phase, Edge.POINT, value, target)

    def wake(self, target: int) -> int:
        """Return the recorded difference in ns, without taking a second reading."""
        return self._record(Phase.WAKE, Edge.POINT, target=target)

    @contextmanager
    def span(self, phase: Phase, value: int = 0) -> Iterator[None]:
        """Time a phase, preserving its result, exception or cancellation."""
        self._record(phase, Edge.BEGIN, value)
        try:
            yield
        except asyncio.CancelledError:
            self._record(phase, Edge.CANCEL, value)
            raise
        except BaseException:
            self._record(phase, Edge.ERROR, value)
            raise
        else:
            self._record(phase, Edge.END, value)

    def _gc(self, stage: str, info: dict[str, int]) -> None:
        self._record(Phase.COLLECTION, Edge.BEGIN if stage == "start" else Edge.END, info["generation"])

    @contextmanager
    def collections(self) -> Iterator[None]:
        """Observe natural collections. Do not change policy or force a collection."""
        gc.callbacks.append(self._gc)
        try:
            yield
        finally:
            gc.callbacks.remove(self._gc)

    def rows(self) -> Iterator[Stamp]:
        """Decode outside measurement. Raw thread handles never enter the array."""
        d = self._data
        for i in range(0, self._size, _WIDTH):
            yield Stamp(
                d[i],
                d[i + 1],
                d[i + 2],
                d[i + 3],
                d[i + 4],
                Phase(d[i + 5]),
                Edge(d[i + 6]),
                d[i + 7],
                d[i + 8],
            )

    def export(self) -> TraceData:
        """Describe enum values in each report, independent of later vocabulary changes."""
        return TraceData(
            columns=Stamp._fields,
            phases={v.name: int(v) for v in Phase},
            edges={e.name: int(e) for e in Edge},
            rows=list(self.rows()),
            dropped=self.dropped,
        )
