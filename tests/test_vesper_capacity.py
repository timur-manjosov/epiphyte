"""Motion can borrow one idle slot. The running thread owns its return."""

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

import flow


async def until(check):
    async with asyncio.timeout(5):
        while not check():
            await asyncio.sleep(0)


def test_one_physical_motion_job_counts_towards_both_limits_after_cancellation():
    async def run():
        cache = flow.RenderCache()
        assert await cache.get(b"warm", lambda: b"png") == b"png"
        on_loop = threading.get_ident()
        entered, still = threading.Event(), threading.Event()
        end, release = threading.Event(), threading.Event()
        busy = []

        def hold_animation():
            assert threading.get_ident() != on_loop
            entered.set()
            assert end.wait(10)
            return b"gif"

        def hold_portrait():
            busy.append(threading.get_ident())
            still.set()
            assert release.wait(10)
            return b"still"

        def rejected():
            pytest.fail("unexpected animation job")

        try:
            a = asyncio.create_task(cache.try_animation(hold_animation))
            await until(entered.is_set)
            a.cancel()
            with pytest.raises(asyncio.CancelledError):
                await a
            assert cache.animating and not cache.pending
            assert await cache.try_animation(rejected) is None
            assert await cache.get(b"warm", rejected) == b"png"
            jobs = [asyncio.create_task(cache.get(bytes([i]), hold_portrait)) for i in range(10)]
            jobs.append(asyncio.create_task(cache.get(b"\x00", rejected)))
            await until(lambda: still.is_set() and cache.capacity.locked() and cache.shared)
            assert cache.peak == flow.PENDING == 8
            assert len(cache.pending) == 7
            assert len(busy) == 1 and on_loop not in busy and cache.workers.locked()
            assert cache.size == 3 and list(cache.entries) == [b"warm"]
            end.set()
            await until(lambda: not cache.animating and len(busy) == 2 and len(cache.pending) == 8)
            assert await cache.try_animation(rejected) is None
        finally:
            release.set()
            end.set()
        assert await asyncio.gather(*jobs) == [b"still"] * 11
        assert len(busy) == 10 and cache.shared == cache.hits == 1
        before = cache.entries.copy()
        assert await cache.try_animation(lambda: b"new") == b"new"
        assert cache.entries == before and not cache.animating
        assert cache.size == 3 + 10 * 5 and cache.misses == 11

    asyncio.run(run())


def test_idle_admission_declines_even_one_existing_still_and_recovers_from_failure(monkeypatch):
    async def run():
        cache = flow.RenderCache()
        end, entered = threading.Event(), threading.Event()

        def run_still():
            entered.set()
            assert end.wait(10)
            return b"still"

        def broken():
            raise ValueError("encoder")

        task = asyncio.create_task(cache.get(b"key", run_still))
        try:
            await until(entered.is_set)
            assert not cache.workers.locked() and await cache.try_animation(broken) is None
        finally:
            end.set()
        assert await task == b"still"
        with pytest.raises(ValueError, match="encoder"):
            await cache.try_animation(broken)
        with monkeypatch.context() as patch:
            patch.setattr(asyncio.get_running_loop(), "run_in_executor", lambda *_: broken())
            with pytest.raises(ValueError, match="encoder"):
                await cache.try_animation(broken)
        assert not cache.animating and not cache.workers.locked()
        async with cache.workers:
            assert not cache.workers.locked()
        async with cache.capacity:
            assert not cache.capacity.locked()
        assert await cache.try_animation(lambda: b"valid") == b"valid"
        assert cache.entries[b"key"][1] == b"still"

    asyncio.run(run())


def test_shutdown_leaves_running_motion_counted_and_never_uses_its_result():
    async def run():
        cache = flow.RenderCache()
        end, entered = threading.Event(), threading.Event()

        def abandoned():
            entered.set()
            assert end.wait(10)
            raise ValueError("late failure")

        try:
            waiting = asyncio.create_task(cache.try_animation(abandoned))
            await until(entered.is_set)
            cache.stop()
            waiting.cancel()
            with pytest.raises(asyncio.CancelledError):
                await waiting
            async with cache.workers:
                assert cache.animating and cache.workers.locked()
        finally:
            end.set()
        await until(lambda: not cache.animating)
        assert cache.closed and not cache.entries
        assert await cache.try_animation(abandoned) is None
        async with cache.workers:
            assert not cache.workers.locked()

    asyncio.run(run())


@pytest.mark.parametrize("cut", ["shutdown", "cancel"])
def test_abandoned_motion_does_not_start_after_an_unrelated_executor_job(cut):
    async def run():
        loop = asyncio.get_running_loop()
        loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
        cache = flow.RenderCache()
        release = threading.Event()
        drawn = []
        prior = loop.run_in_executor(None, release.wait, 10)
        waiting = asyncio.create_task(cache.try_animation(lambda: drawn.append(True)))
        try:
            await until(lambda: cache.animating)
            if cut == "shutdown":
                cache.stop()
            else:
                waiting.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await waiting
            # No early permit return, even while the executor is busy elsewhere.
            async with cache.workers:
                assert cache.animating and cache.workers.locked()
        finally:
            release.set()
        assert await prior
        if cut == "shutdown":
            assert await waiting is None
        await until(lambda: not cache.animating)
        assert not drawn
        async with cache.workers:
            assert not cache.workers.locked()
        assert await cache.try_animation(lambda: b"another") == (None if cache.closed else b"another")

    asyncio.run(run())


def test_outbox_join_observes_the_scheduled_refill_even_after_the_last_drain_left():
    """An immediate decline can hand an ordinary replacement to call_soon."""

    async def run():
        seen = []

        async def send(guild):
            if not seen:
                asyncio.get_running_loop().call_soon(box.offer, guild)
            seen.append(guild)

        box = flow.Outbox(send)
        box.offer(1)
        await asyncio.sleep(0)
        assert not box.tasks and seen == [1]
        await box.join()
        assert seen == [1, 1] and not box.tasks and not box.queue

    asyncio.run(run())


@pytest.mark.parametrize("closing", [True, False])
def test_accepted_returns_survive_loss_of_every_unstarted_worker_unless_closed(closing):
    async def run():
        seen = []

        async def send(guild):
            assert len(box.tasks) <= flow.DELIVERIES
            seen.append(guild)

        box = flow.Outbox(send)
        offers = list(range(1, flow.QUEUE + 1))
        for g in offers:
            assert box.offer(g)
        assert len(box.tasks) == flow.DELIVERIES
        workers = tuple(box.tasks)
        for task in workers:
            task.cancel()
        if closing:
            box.stop()
        await asyncio.gather(*workers, return_exceptions=True)
        await box.join()
        assert seen == ([] if closing else offers)
        assert not box.tasks and not box.queue and not box.active

    asyncio.run(run())
