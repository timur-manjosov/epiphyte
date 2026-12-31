"""Reconstructible presentation work. Nothing here owns or advances a plant."""

from __future__ import annotations

import asyncio
import hashlib
import json
import math
import struct
import sys
import threading
import time
import zlib
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from concurrent.futures import Future
from contextvars import copy_context
from dataclasses import astuple
from functools import partial
from typing import TypeVar

import PIL

import aureole
import render
import snapshot
import structure
from jadeweave import portrait

VERSION = ("clearwater/1", PIL.__version__, render.WIDTH, render.HEIGHT)
# Both new projections call Python's compressobj. The Pillow wheel can
# carry a different codec. Keep the two contracts independently versionable.
GROWN_RUNTIME = (sys.implementation.name, tuple(sys.version_info), zlib.ZLIB_RUNTIME_VERSION)
RINGS_RUNTIME = GROWN_RUNTIME
MAX_CACHE = 32
MAX_BYTES = 8 * 1024 * 1024
MAX_ENTRY = 1024 * 1024
TTL = 900
RENDERS = 2
PENDING = 8
DELIVERIES = 3
QUEUE = 64
VERIFY_INTERVAL = 86400
_Result = TypeVar("_Result")


def digest(value: object) -> bytes:
    return hashlib.sha256(
        json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    ).digest()


_NODE = struct.Struct(">cqqddddqq5s")
_TAGS = {state: state.value.encode("ascii") for state in structure.NodeState}
_HANDOFF = 512


def _check_record(plant: structure.Structure) -> None:
    """Only retain results for closed, frozen records containing built-in values.

    Storage owns graph validation. This smaller check also covers snapshots
    supplied directly to the renderer. A frozen dataclass alone does not
    freeze a list or a mutable subclass hidden inside it.
    """
    stats = plant.stats
    guest = plant.epiphyte
    if (
        type(plant) is not structure.Structure
        or type(plant.nodes) is not tuple
        or type(plant.active_tips) is not tuple
        or type(stats) is not structure.LifeStats
        or type(stats.in_bloom) is not bool
        or type(stats.bloom_intensity) not in (int, float)
        or (
            guest is not None
            and (type(guest) is not structure.Epiphyte or type(guest.host_node_id) is not int)
        )
        or (plant.parent_seed is not None and type(plant.parent_seed) is not int)
        or any(
            type(x) is not int
            for x in (
                plant.seed,
                plant.step_count,
                plant.generation,
                plant.lineage_blooms,
                stats.healthy_steps,
                stats.bloom_steps,
                stats.bloom_count,
            )
        )
    ):
        raise ValueError("Expected an immutable body")


def _body(plant: structure.Structure) -> bytes:
    """Uncached wire digest, including when replaying earlier receipts."""
    return _scan(plant).digest


def _scan(plant: structure.Structure) -> snapshot.Facts:
    """Stream complete model fields, without another copy of a multi-MB JSON tree."""
    _check_record(plant)
    passenger = plant.epiphyte
    header = (
        plant.seed,
        plant.step_count,
        plant.generation,
        plant.parent_seed,
        plant.lineage_blooms,
        astuple(plant.stats),
        len(plant.nodes),
        passenger.host_node_id if passenger else None,
    )
    checksum = hashlib.sha256(digest(header))
    pack = _NODE.pack
    node, tip, dead = structure.Node, structure.NodeState.TIP, structure.NodeState.DEAD
    lost = 0
    tips = iter(plant.active_tips)
    for n in plant.nodes:
        if (
            type(n) is not node
            or type(n.id) is not int
            or (n.parent_id is not None and type(n.parent_id) is not int)
            or type(n.birth_step) is not int
            or type(n.order) is not int
            or type(n.state) is not structure.NodeState
        ):
            raise ValueError("Expected an immutable node")
        # This derived index is deliberately absent from the wire digest.
        if n.state is tip:
            owner = next(tips, None)
            if type(owner) is not int or owner != n.id:
                raise ValueError("Inconsistent active tips")
        elif n.state is dead:
            lost += 1
        # These small updates hold the GIL. Give the loop a turn even
        # when several different old bodies are being read together.
        if n.id and n.id % _HANDOFF == 0:
            time.sleep(0)
        if (
            type(n.x) is float
            and type(n.y) is float
            and type(n.angle) is float
            and type(n.axis_angle) is float
        ):
            checksum.update(
                pack(
                    b"F",
                    n.id,
                    -1 if n.parent_id is None else n.parent_id,
                    n.x,
                    n.y,
                    n.angle,
                    n.axis_angle,
                    n.birth_step,
                    n.order,
                    _TAGS[n.state],
                )
            )
        else:
            # Preserve exact integer-valued legacy coordinates, even outside binary64 precision.
            if any(type(x) not in (int, float) for x in (n.x, n.y, n.angle, n.axis_angle)):
                raise ValueError("Expected immutable coordinates")
            checksum.update(
                b"J"
                + digest(
                    (n.id, n.parent_id, n.x, n.y, n.angle, n.axis_angle, n.birth_step, n.order, n.state.value)
                )
            )
    if any(True for _ in tips):
        raise ValueError("Inconsistent active tips")
    if passenger:
        checksum.update(_body(passenger.structure))
    return snapshot.Facts(checksum.digest(), lost)


_hashing: dict[int, Future[bytes]] = {}
_body_lock = threading.Lock()


def _shared_body(plant: structure.Structure) -> bytes:
    """Share one in-progress traversal of the same frozen body across workers.

    The owner holds the object through publication. For bodies of at least
    one streaming block, retain a weak witness, 32 bytes and a tissue count.
    Never hash the graph as a Python key, trust an address alone or keep
    the owner's Future (which could carry a failure and traceback).
    """
    address = id(plant)
    guest = plant.epiphyte
    substantial = len(plant.nodes) + (len(guest.structure.nodes) if guest else 0) >= _HANDOFF
    with _body_lock:
        if substantial and (cached := snapshot.recall(plant)):
            return cached.digest
        first = _hashing.get(address)
        if first is None:
            work: Future[bytes] = Future()
            _hashing[address] = work
    if first is not None:
        return first.result()
    # Read inline on the owning worker, outside the lock. No other job or
    # permit is needed to finish this traversal, including its passenger.
    try:
        if substantial:
            facts = _scan(plant)
            snapshot.remember(plant, facts)
            result = facts.digest
        else:
            result = _body(plant)
    except BaseException as error:
        work.set_exception(error)
        raise
    else:
        work.set_result(result)
        return result
    finally:
        with _body_lock:
            del _hashing[address]


def fingerprint(
    plant: structure.Structure,
    water: float,
    voice: float,
    rings: tuple[structure.Ring, ...],
    wind: bool,
    phase: int = 0,
) -> bytes:
    """Version each projection separately. A grown body includes both genome seeds."""
    domain = render.projection(plant, rings)
    if domain == render.RINGS:
        return digest((VERSION, domain, RINGS_RUNTIME, plant.seed, [astuple(r) for r in rings]))
    if domain == render.FIRSTLIGHT:
        return digest((VERSION, domain, plant.seed, water))
    aureole.check_phase(phase)
    water, spread = portrait.readings(water, voice)
    return digest((VERSION, domain, GROWN_RUNTIME, _shared_body(plant).hex(), water, spread, wind, phase))


def paint(
    plant: structure.Structure,
    water: float,
    voice: float,
    rings: tuple[structure.Ring, ...],
    wind: bool,
    phase: int = 0,
) -> bytes:
    """Render the very same inputs as the semantic key, including queued jobs."""
    if render.projection(plant, rings) == render.RINGS:
        return render.render_rings(rings, plant.seed).getvalue()
    return render.render(plant, water, structure.genome_from_seed(plant.seed), voice, wind, phase).getvalue()


class _Withdrawn(Exception):
    """A cooperative worker exit, not an encoder failure."""


class AnimationGuard:
    """Withdraw work on the loop, including a job still waiting for a thread."""

    def __init__(
        self,
        interval: tuple[float, float] | None = None,
        clock: Callable[[], float] = time.monotonic,
        *,
        work_seconds: float | None = None,
        work_clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if work_seconds is not None and (
            type(work_seconds) not in (int, float) or not math.isfinite(work_seconds) or work_seconds <= 0
        ):
            raise ValueError("Invalid animation budget")
        self._interval = interval
        self._clock = clock
        self._work_clock = work_clock
        self._seconds = work_seconds
        self._start: float | None = None
        self._blocked = threading.Event()
        self.notice: asyncio.Future[None] = asyncio.get_running_loop().create_future()

    def admit(self) -> bool:
        """Start the one-shot local budget before submitting to the executor."""
        if self._start is not None or not self.allows_start():
            return False
        self._start = self._work_clock()
        return True

    def remaining(self) -> float | None:
        """Include executor wait. A clock reversal cannot extend permission."""
        if self._seconds is None or self._start is None:
            return None
        elapsed = self._work_clock() - self._start
        return self._seconds - elapsed if 0 <= elapsed < self._seconds else 0.0

    def stop(self) -> None:
        """Withdraw permission and wake the waiter on the owning event loop."""
        self._blocked.set()
        if not self.notice.done():
            self.notice.set_result(None)

    def allows_start(self) -> bool:
        """Check time and withdrawal without consulting any loop-owned state."""
        # A thread can start before the loop gets to dispatch the expiry timer.
        # Read only the original interval, the clock and the thread-safe flag.
        current = self._interval is None or self._interval[0] <= self._clock() < self._interval[1]
        return current and not self._blocked.is_set() and self.remaining() != 0

    def checkpoint(self) -> None:
        """Between finite phases stop work if time or permission ran out."""
        if not self.allows_start():
            raise _Withdrawn


class RenderCache:
    """Share one admitted computation per key, even when its readers leave."""

    def __init__(self) -> None:
        self.entries: OrderedDict[bytes, tuple[float, bytes]] = OrderedDict()
        self.pending: dict[bytes, asyncio.Task[bytes]] = {}
        self._submitted: dict[bytes, asyncio.Future[bytes]] = {}
        self.capacity = asyncio.Semaphore(PENDING)
        self.workers = asyncio.Semaphore(RENDERS)
        self._animation: AnimationGuard | None = None
        self.hits = self.misses = self.shared = self.size = self.peak = 0
        self._closed = threading.Event()

    @property
    def closed(self) -> bool:
        """A thread can see withdrawal immediately before entering the painter."""
        return self._closed.is_set()

    def _retire(self, key: bytes, job: asyncio.Future[bytes] | None) -> None:
        if job is not None:
            if not job.cancelled():
                job.exception()  # a late failure after stop()
            self.workers.release()
        del self.pending[key]
        self.capacity.release()

    def _finished(self, key: bytes, task: asyncio.Task[bytes]) -> None:
        if not task.cancelled():
            task.exception()  # the last viewer might already have gone away
        # A task cancelled before its first turn never executes a finally.
        # After submission even a cancelled task still owns both permits
        # until the executor returns. Never cancel that future from here.
        job = self._submitted.pop(key, None)
        if job is not None and not job.done():
            job.add_done_callback(partial(self._retire, key))
        else:
            self._retire(key, job)

    async def get(self, key: bytes, fn: Callable[[], bytes]) -> bytes:
        while not self.closed:
            cached = self.entries.get(key)
            if cached:
                if time.monotonic() - cached[0] < TTL:
                    self.hits += 1
                    self.entries.move_to_end(key)
                    return cached[1]
                self.size -= len(self.entries.pop(key)[1])
            if key in self.pending:
                self.shared += 1
                return await asyncio.shield(self.pending[key])
            await self.capacity.acquire()
            if key in self.pending or key in self.entries or self.closed:
                self.capacity.release()
                continue
            self.misses += 1
            work = self._render(key, fn)
            try:
                task = asyncio.create_task(work)
            except BaseException:
                work.close()
                self.capacity.release()
                raise
            self.pending[key] = task
            self.peak = max(self.peak, len(self.pending) + self.animating)
            task.add_done_callback(partial(self._finished, key))
            return await asyncio.shield(task)
        raise asyncio.CancelledError

    async def _render(self, key: bytes, fn: Callable[[], bytes]) -> bytes:
        def begin() -> bytes:
            if self.closed:
                raise asyncio.CancelledError
            return fn()

        await self.workers.acquire()
        try:
            job = asyncio.get_running_loop().run_in_executor(None, copy_context().run, begin)
        except BaseException:
            self.workers.release()
            raise
        self._submitted[key] = job
        png = await asyncio.shield(job)
        if not self.closed and len(png) <= min(MAX_ENTRY, MAX_BYTES) and MAX_CACHE:
            self.entries[key] = time.monotonic(), png
            self.size += len(png)
            while len(self.entries) > MAX_CACHE or self.size > MAX_BYTES:
                self.size -= len(self.entries.popitem(last=False)[1][1])
        return png

    @property
    def animating(self) -> bool:
        """Whether an executor job still holds the single animation permit."""
        return self._animation is not None

    def can_animate(self) -> bool:
        """Check idle capacity at the event and again at actual worker admission."""
        return not (
            self.closed or self.animating or self.pending or self.capacity.locked() or self.workers.locked()
        )

    async def try_animation(
        self, fn: Callable[[], _Result], *, guard: AnimationGuard | None = None
    ) -> _Result | None:
        """Lend one idle slot without queuing, caching or displacing a still."""
        if not self.can_animate():
            return None
        gate = guard or AnimationGuard()
        if not gate.admit():
            return None
        # Both acquires complete synchronously on the owning loop. The other
        # renderer stays available, including after cancellation of the viewer.
        await self.capacity.acquire()
        await self.workers.acquire()
        self._animation = gate
        self.peak = max(self.peak, 1)

        def begin() -> _Result | None:
            try:
                gate.checkpoint()
                result = fn()
                gate.checkpoint()
                return result
            except _Withdrawn:
                return None

        def release() -> None:
            self._animation = None
            self.workers.release()
            self.capacity.release()

        def finished(job: asyncio.Future[_Result | None]) -> None:
            release()
            if not job.cancelled():
                job.exception()  # observe a late failure even after shutdown

        try:
            job = asyncio.get_running_loop().run_in_executor(None, begin)
        except BaseException:
            release()
            raise
        # Neither stop() nor cancelling the outbox worker cancels this
        # executor future. Only real completion returns its two permits.
        job.add_done_callback(finished)
        try:
            # wait() never cancels its inputs. Supersession frees the delivery
            # worker immediately, even while the old CPU job winds down.
            done, _ = await asyncio.wait(
                (job, gate.notice), timeout=gate.remaining(), return_when=asyncio.FIRST_COMPLETED
            )
            if job not in done or gate.notice.done() or not gate.allows_start():
                gate.stop()
                return None
            return job.result()
        except asyncio.CancelledError:
            gate.stop()
            raise

    def stop(self) -> None:
        """Close admission and release viewers without miscounting live work."""
        self._closed.set()
        if self._animation is not None:
            self._animation.stop()
        self.size = 0
        self.entries.clear()
        for task in self.pending.values():
            task.cancel()


class Outbox:
    """FIFO guild ids only. One active delivery and at most one dirty bit per guild."""

    def __init__(self, send: Callable[[int], Awaitable[None]]) -> None:
        self.send = send
        self.queue: OrderedDict[int, None] = OrderedDict()
        self.active: set[int] = set()
        self.tasks: set[asyncio.Task[None]] = set()
        self.peak = 0
        self.closed = False

    def withdraw(self, guild: int) -> None:
        """Drop a queued request. Active calls still own their delivery slots."""
        self.queue.pop(guild, None)

    def offer(self, guild: int) -> bool:
        if self.closed:
            return False
        if guild in self.queue:
            return bool(self.tasks) or self._start()
        if len(self.queue) >= QUEUE or guild in self.active:
            return False
        self.queue[guild] = None
        self.peak = max(self.peak, len(self.queue))
        if len(self.tasks) < DELIVERIES and not self._start() and not self.tasks:
            # With no worker to service it, leave this request to the
            # caller's ordinary dirty bit. Never lose a committed hour.
            del self.queue[guild]
            return False
        return True

    def _start(self) -> bool:
        work = self._drain()
        try:
            task = asyncio.create_task(work)
        except RuntimeError:
            work.close()
            return False
        self.tasks.add(task)
        task.add_done_callback(self._departed)
        return True

    def resume(self) -> None:
        """Recover the remaining FIFO when the last owner left unexpectedly."""
        if self.queue and not self.tasks and not self.closed:
            self._start()

    def _departed(self, task: asyncio.Task[None]) -> None:
        # A worker cancelled before entry never reaches the drain's finally.
        self.tasks.discard(task)
        self.resume()

    async def _drain(self) -> None:
        try:
            while self.queue and not self.closed:
                guild, _ = self.queue.popitem(last=False)
                self.active.add(guild)
                try:
                    await self.send(guild)
                finally:
                    self.active.remove(guild)
        finally:
            task = asyncio.current_task()
            if task:
                self.tasks.discard(task)

    async def join(self) -> None:
        """Include a dirty-bit refill scheduled by the last departing worker."""
        while True:
            while self.tasks:
                await asyncio.gather(*self.tasks)
            # A synchronous decline can leave no worker between scheduling
            # call_soon(refill) and offering the replacement. Drain that turn.
            await asyncio.sleep(0)
            if not self.tasks:
                return

    def stop(self) -> None:
        self.closed = True
        self.queue.clear()
        for task in self.tasks:
            task.cancel()
