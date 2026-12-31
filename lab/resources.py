"""Observe the current offline worker without changing Python's collection policy.

Take censuses between blocks only. The GC sees tracked Python objects,
not all native storage. Linux high-water RSS is a process-lifetime value.
No object, callback, pointer, file name or thread identifier is exported.
"""

from __future__ import annotations

import asyncio
import gc
import threading
import weakref
from collections import Counter
from collections.abc import Callable, Iterator
from concurrent.futures import Executor
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from types import FunctionType
from typing import TypeVar
from unittest.mock import patch

from PIL import Image

import bot
import flow
import snapshot
import structure
from jadeweave import anatomy, composition, portrait
from lab.control import Report
from lab.system import _values

_T = TypeVar("_T")


class Witnesses:
    """Hold only weak references. Refuse silent truncation between disposal checks."""

    def __init__(self, limit: int = 4096) -> None:
        if not 1 <= limit <= 65_536:
            raise ValueError("Invalid reference budget")
        self.limit = limit
        self._lock = threading.Lock()
        self.observations: Counter[str] = Counter()
        self._watched: list[tuple[str, weakref.ReferenceType[object]]] = []

    def add(self, label: str, obj: object) -> None:
        """Watch the actual object, independent of equality or address reuse."""
        with self._lock:
            if len(self._watched) >= self.limit:
                raise ValueError("Split the retention experiment into shorter blocks")
            self._watched.append((label, weakref.ref(obj)))
            self.observations[label] += 1

    def living(self) -> dict[str, int]:
        """Count pending observations by role. A role can include repeated observations."""
        counts: Counter[str] = Counter()
        for key, ref in self._watched:
            counts[key] += int(ref() is not None)
        return dict(counts)

    async def handoff(self, timeout: float = 5) -> dict[str, int]:
        """Record and await any last releases after a block has drained.

        A worker signals its future *before* dropping the work item and
        its arguments. The loop can therefore finish the join first. Use
        the actual weakref notifications across threads, with a hard stop
        for any surviving owner. No collection or scheduling guess.
        """
        initial = self.living()
        if not any(initial.values()):
            return initial
        loop = asyncio.get_running_loop()
        signals: list[asyncio.Event] = []
        watches = []

        def watch(obj: object) -> weakref.ReferenceType[object]:
            released = asyncio.Event()
            signals.append(released)
            return weakref.ref(obj, lambda _: loop.call_soon_threadsafe(released.set))

        for _, ref in self._watched:
            obj = ref()
            if obj is not None:
                watches.append(watch(obj))
            del obj
        async with asyncio.timeout(timeout):
            for signal in signals:
                await signal.wait()
        return initial

    def require_release(self) -> None:
        """Clear a block only after every watched object has gone away."""
        if any(self.living().values()):
            raise ValueError("An observed object is still reachable")
        self._watched.clear()


@contextmanager
def workers(tracker: Witnesses) -> Iterator[None]:
    """Observe actual executor futures, including submissions via asyncio.to_thread."""
    loop = asyncio.get_running_loop()
    submit = loop.run_in_executor

    def watch(executor: Executor | None, fn: Callable[..., _T], *args: object) -> asyncio.Future[_T]:
        # A context.run call may carry the submitted closure in args.
        for item in (fn, *args):
            if isinstance(item, FunctionType | partial):
                tracker.add("closure", item)
                break
        future = submit(executor, fn, *args)
        tracker.add("future", future)
        return future

    with patch.object(loop, "run_in_executor", watch):
        yield


async def drain() -> None:
    """After joins, give already scheduled completion callbacks their loop turns."""
    loop = asyncio.get_running_loop()
    for _ in range(2):
        barrier = loop.create_future()
        loop.call_soon(barrier.set_result, None)
        await barrier


def _census() -> Report:
    relevant: dict[type, str] = {
        structure.Structure: "bodies",
        structure.Node: "nodes",
        anatomy.Body: "geometry",
        anatomy.Layer: "layers",
        anatomy.Section: "sections",
        composition.Plate: "plates",
        portrait.Mark: "marks",
        Image.Image: "images",
        asyncio.Future: "futures",
        asyncio.Task: "tasks",
        bot.PlantSnapshotView: "views",
        bot.EpiphyteClient: "clients",
    }
    counts = dict.fromkeys(relevant.values(), 0)
    all_objects = gc.get_objects()
    for obj in all_objects:
        if label := relevant.get(type(obj)):
            counts[label] += 1
    return dict(tracked=len(all_objects), types=counts, gc_count=gc.get_count(), gc_stats=gc.get_stats())


def _files() -> int | None:
    try:
        # Count only descriptors still present after reading the directory.
        return sum(entry.is_symlink() for entry in Path("/proc/self/fd").iterdir())
    except OSError:
        return None


def sample(client: bot.EpiphyteClient | None = None) -> Report:
    """Record both process pressure and the specific owners of outstanding work."""
    status = _values(Path("/proc/self/status"), "VmRSS", "VmHWM", "Threads")
    report = dict(
        resident_kib=status.get("VmRSS"),
        peak_kib=status.get("VmHWM"),
        kernel_threads=status.get("Threads"),
        threads=threading.active_count(),
        live_tasks=len(asyncio.all_tasks()),
        descriptors=_files(),
        facts=len(snapshot._recent),
        facts_alive=sum(1 for ref, _ in snapshot._recent.values() if ref() is not None),
        **_census(),
    )
    if client:
        cache, box = client._cache, client._outbox
        store = client._storage
        report.update(
            stores=len(client._guild_storages) + int(store is not None),
            indexed=len(store._verified) if store else 0,
            cache=len(cache.entries),
            cached_bytes=cache.size,
            pending=len(cache.pending),
            peak_keys=cache.peak,
            hits=cache.hits,
            shared=cache.shared,
            misses=cache.misses,
            queue=len(box.queue),
            peak_queue=box.peak,
            jobs=len(box.active),
            dirty=len(client._dirty),
            retry=len(client._retries),
            motion=len(client._openings),
        )
    return report


def idle(client: bot.EpiphyteClient) -> None:
    """Check all ordinary budgets after draining a successful workload."""
    cache, box = client._cache, client._outbox
    if (
        box.active
        or box.tasks
        or box.queue
        or client._dirty
        or client._retries
        or client._openings
        or client._return_timer
        or cache.animating
        or cache.pending
        or cache._submitted
        or cache.peak > flow.PENDING
        or box.peak > flow.QUEUE
        or len(snapshot._recent) > snapshot.LIMIT
        or len(cache.entries) > flow.MAX_CACHE
        or cache.size != sum(len(data) for _, data in cache.entries.values())
        or cache.size > flow.MAX_BYTES
        or any(len(data) > flow.MAX_ENTRY for _, data in cache.entries.values())
        or cache.capacity._value != client._descriptions._value
        or cache.capacity._value != flow.PENDING
        or cache.workers._value != flow.RENDERS
        or client._slots._value != flow.DELIVERIES
        or client._public_reads._value != flow.DELIVERIES
    ):
        raise ValueError("Unfinished work or incorrect resource accounting")
