"""An opening has a limited computation, a separate dispatch window and no replay."""

import asyncio
import math
import threading
from unittest.mock import Mock, patch

import pytest
from test_clearwater import archives
from test_vesper_attachment import drawing
from test_vesper_delivery import drained, window

import bot
import flow
import vesper
from vesper import media, motion


@pytest.mark.parametrize("invalid", [0.0, -1.0, math.nan, math.inf, True])
def test_the_optional_budget_must_be_positive_and_finite(invalid):
    async def run():
        with pytest.raises(ValueError):
            flow.AnimationGuard(work_seconds=invalid)

    asyncio.run(run())


@pytest.mark.parametrize("elapsed", [-1.0, 0.0, math.nextafter(3.0, 0.0), 3.0, 4.0])
def test_the_work_clock_starts_at_admission_and_checks_a_completed_result(elapsed):
    async def run():
        cache = flow.RenderCache()
        local = [-30.0]
        gate = flow.AnimationGuard((100, 190), lambda: 102.0, work_seconds=3.0, work_clock=lambda: local[0])
        calls = []

        def render():
            calls.append(1)
            local[0] = elapsed
            return b"complete"

        local[0] = 0.0
        result = await cache.try_animation(render, guard=gate)
        assert result == (b"complete" if 0 <= elapsed < 3 else None)
        assert not cache.animating and cache.can_animate()
        assert await cache.try_animation(render, guard=gate) is None
        assert calls == [1]

    asyncio.run(run())


def test_withdraw_the_waiter_at_the_local_deadline_but_lend_only_one_remaining_worker():
    async def run():
        cache = flow.RenderCache()
        loop = asyncio.get_running_loop()
        gate = flow.AnimationGuard(work_seconds=0.5)
        entered = asyncio.Event()
        leave = threading.Event()
        after = []

        def held():
            loop.call_soon_threadsafe(entered.set)
            assert leave.wait(timeout=8)
            gate.checkpoint()
            after.append(1)
            return b"late"

        waiting = asyncio.create_task(cache.try_animation(held, guard=gate))
        try:
            await asyncio.wait_for(entered.wait(), 2)
            assert await asyncio.wait_for(waiting, 3) is None
            assert gate.notice.done() and cache.animating
            assert cache.capacity._value == flow.PENDING - 1
            assert cache.workers._value == 1
            assert await cache.get(b"first", lambda: b"required") == b"required"
            assert await cache.try_animation(lambda: pytest.fail("second animation")) is None
        finally:
            leave.set()
            await loop.shutdown_default_executor()
        assert not after and cache.can_animate() and cache.workers._value == flow.RENDERS
        assert cache.capacity._value == flow.PENDING

    asyncio.run(run())


@pytest.mark.parametrize(
    ("target", "following"),
    [
        ("start", "prepare"),
        ("expose", "focus"),
        ("focus", "background"),
        ("background", "_scatter"),
        ("_scatter", "encode"),
        ("_palette", "_moving"),
        ("_moving", "_write"),
        ("_write", "_describe"),
    ],
)
def test_expiry_between_real_phases_cannot_cross_into_the_next_phase(target, following):
    async def run():
        cache = flow.RenderCache()
        work = [0.0]
        guard = flow.AnimationGuard(work_seconds=3.0, work_clock=lambda: work[0])
        places = {
            "prepare": motion,
            "expose": motion.scene,
            "focus": motion.scene,
            "background": motion.portrait,
            "_scatter": motion,
            "encode": media,
            "_palette": media,
            "_moving": media,
            "_write": media,
            "_describe": bot,
        }
        seen = []
        reading = drawing()

        def run():
            if target == "start":
                seen.append(1)
                work[0] += 3
            return bot._animate(reading, "first_growth", guard.checkpoint)

        def stop(*args, **kwargs):
            result = original(*args, **kwargs)
            seen.append(1)
            work[0] += 3
            return result

        with patch.object(places[following], following, side_effect=AssertionError("too late")):
            if target == "start":
                assert await cache.try_animation(run, guard=guard) is None
            else:
                original = getattr(places[target], target)
                with patch.object(places[target], target, stop):
                    assert await cache.try_animation(run, guard=guard) is None
        assert seen == [1] and cache.can_animate()

    asyncio.run(run())


def test_late_gif_bytes_on_a_real_commit_never_reach_the_edit_or_run_again(tmp_path, monkeypatch):
    async def run():
        assert vesper.WORK_SECONDS == 3.0
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            work = [0.0]
            actual = media._write

            def late(*args):
                data = actual(*args)
                assert data.startswith(b"GIF")
                work[0] += vesper.WORK_SECONDS
                return data

            encoder = Mock(side_effect=late)
            monkeypatch.setattr(media, "_write", encoder)
            await client.advance_life(1, clock.wall)
            saved = archives(path)
            assert [row[3] for row in saved[1]].count("first_growth") == 1
            gate = client._openings[1].guard
            monkeypatch.setattr(gate, "_work_clock", lambda: work[0])
            await drained(client)
            assert dest.names == ["plant.png"] and not client._openings
            assert client.state(1).structure.step_count == 1
            assert client.state(1) == client._storage.load_all()[1]
            await client.refresh_channel_message(1)
            await drained(client)
            encoder.assert_called_once()
            assert archives(path) == saved
            assert dest.names == ["plant.png"]
            assert not client._return_timer and client._cache.can_animate()

    asyncio.run(run())
