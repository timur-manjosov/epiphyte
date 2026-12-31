"""Transitions between a waiter, a queued painter and work on a real executor."""

import asyncio
import threading
from collections.abc import Callable
from concurrent.futures import Executor, ThreadPoolExecutor
from unittest.mock import patch

import pytest

import flow


def _available(cache: flow.RenderCache, used: int) -> None:
    assert cache.capacity._value == flow.PENDING - used
    assert cache.workers._value == flow.RENDERS - used
    assert len(cache.pending) == used
    assert not cache.entries and cache.size == 0


def test_stop_before_the_admitted_task_can_enter() -> None:
    async def run() -> None:
        cache = flow.RenderCache()
        task = asyncio.create_task(cache.get(b"frame", lambda: pytest.fail("stopped job ran")))
        # On this turn get acquires capacity and schedules the painter.
        # This callback is already ahead of that painter in the FIFO.
        asyncio.get_running_loop().call_soon(cache.stop)
        with pytest.raises(asyncio.CancelledError):
            await task
        _available(cache, 0)
        assert cache.misses == 1

    asyncio.run(run())


def test_stop_with_both_workers_busy_and_the_admission_queue_full() -> None:
    async def run() -> None:
        loop = asyncio.get_running_loop()
        cache = flow.RenderCache()
        live = 0
        ready = asyncio.Event()
        leave = threading.Event()

        def entered() -> None:
            nonlocal live
            live += 1
            if live == flow.RENDERS:
                ready.set()

        def paint() -> bytes:
            loop.call_soon_threadsafe(entered)
            assert leave.wait(timeout=10)
            return b"too late"

        tasks = [asyncio.create_task(cache.get(bytes([i]), paint)) for i in range(flow.PENDING + 1)]
        try:
            await asyncio.wait_for(ready.wait(), 4)
            assert len(cache.pending) == flow.PENDING
            cache.stop()
            cache.stop()
            for waiter in tasks:
                with pytest.raises(asyncio.CancelledError):
                    await asyncio.wait_for(waiter, 3)
            _available(cache, flow.RENDERS)
            assert cache.workers.locked()
        finally:
            leave.set()
            await loop.shutdown_default_executor()
        # Viewers abandoned at shutdown cannot put a late PNG in the cache.
        assert live == flow.RENDERS
        _available(cache, 0)

    asyncio.run(run())


def test_stop_inside_the_executor_queue_withdraws_work_before_it_starts() -> None:
    async def run() -> None:
        cache = flow.RenderCache()
        loop = asyncio.get_running_loop()
        pool = ThreadPoolExecutor(max_workers=1)
        loop.set_default_executor(pool)
        release = threading.Event()
        started = asyncio.Event()
        calls: list[int] = []

        def hold() -> None:
            loop.call_soon_threadsafe(started.set)
            assert release.wait(10)

        def paint() -> bytes:
            calls.append(1)
            return b"superseded"

        original = loop.run_in_executor
        occupied = original(None, hold)
        await asyncio.wait_for(started.wait(), 3)
        submitted = asyncio.Event()

        def submit_observed(
            executor: Executor | None, fn: Callable[..., bytes], *args: object
        ) -> asyncio.Future[bytes]:
            result = original(executor, fn, *args)
            submitted.set()
            return result

        try:
            with patch.object(loop, "run_in_executor", submit_observed):
                waiter = asyncio.create_task(cache.get(b"one", paint))
                await asyncio.wait_for(submitted.wait(), 3)
                cache.stop()
                with pytest.raises(asyncio.CancelledError):
                    await waiter
        finally:
            release.set()
            await occupied
            await loop.shutdown_default_executor()
        assert calls == []
        _available(cache, 0)

    asyncio.run(run())


def test_failed_executor_submission_restores_both_slots() -> None:
    async def run() -> None:
        cache = flow.RenderCache()
        loop = asyncio.get_running_loop()
        with (
            patch.object(loop, "run_in_executor", side_effect=RuntimeError("unavailable")),
            pytest.raises(RuntimeError, match="unavailable"),
        ):
            await cache.get(b"one", lambda: b"bad")
        _available(cache, 0)
        assert await cache.get(b"one", lambda: b"good") == b"good"
        cache.stop()
        _available(cache, 0)

    asyncio.run(run())


def test_a_refused_task_frees_the_image_admission_before_any_paint():
    async def run():
        cache = flow.RenderCache()
        rejected = []

        def refuse(coro):
            rejected.append(coro)
            raise RuntimeError("no tasks accepted")

        with (
            patch.object(asyncio, "create_task", refuse),
            pytest.raises(RuntimeError, match="no tasks accepted"),
        ):
            await cache.get(b"first", lambda: pytest.fail("unadmitted paint"))
        try:
            _available(cache, 0)
            assert rejected[0].cr_frame is None
        finally:
            rejected[0].close()
        assert await cache.get(b"first", lambda: b"ok") == b"ok"

    asyncio.run(run())


def test_a_refused_outbox_task_gives_the_dirty_bit_back_to_the_caller():
    async def run():
        sent = []
        rejected = []

        async def send(guild):
            sent.append(guild)

        def refuse(coro):
            rejected.append(coro)
            raise RuntimeError("no tasks accepted")

        box = flow.Outbox(send)
        try:
            with patch.object(asyncio, "create_task", refuse):
                assert not box.offer(1)
            assert not box.queue and not box.tasks and rejected[0].cr_frame is None
        finally:
            rejected[0].close()
        assert box.offer(1)
        await box.join()
        assert sent == [1]

    asyncio.run(run())


def test_all_failed_workers_leave_the_rest_of_the_fifo_runnable():
    async def run():
        seen = []
        gate = asyncio.Event()
        full = asyncio.Event()

        async def send(guild):
            seen.append(guild)
            if len(seen) == flow.DELIVERIES:
                full.set()
            await gate.wait()
            if guild <= flow.DELIVERIES:
                raise RuntimeError("failed destination")

        box = flow.Outbox(send)
        for guild in range(1, 21):
            assert box.offer(guild)
        await asyncio.wait_for(full.wait(), 2)
        original = tuple(box.tasks)
        gate.set()
        failures = await asyncio.gather(*original, return_exceptions=True)
        assert len(failures) == flow.DELIVERIES and all(isinstance(e, RuntimeError) for e in failures)
        await asyncio.wait_for(box.join(), 2)
        assert seen == list(range(1, 21))
        assert not box.active and not box.queue and not box.tasks

    asyncio.run(run())


def test_a_full_fifo_can_recover_if_replacing_a_cancelled_worker_was_refused():
    async def run():
        seen = []

        async def send(guild):
            seen.append(guild)

        box = flow.Outbox(send)
        for guild in range(flow.QUEUE):
            assert box.offer(guild)
        with patch.object(asyncio, "create_task", side_effect=RuntimeError("busy")):
            workers = list(box.tasks)
            for task in workers:
                task.cancel()
            await asyncio.gather(*workers, return_exceptions=True)
            assert not box.tasks and len(box.queue) == flow.QUEUE
        box.resume()
        await box.join()
        assert seen == list(range(flow.QUEUE))
        assert not box.queue and not box.tasks and not box.active

    asyncio.run(run())
