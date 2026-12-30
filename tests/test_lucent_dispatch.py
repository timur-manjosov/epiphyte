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
