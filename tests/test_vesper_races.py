"""Use explicit gates on the real worker, observation owner and Discord lane."""

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock

import pytest
from test_clearwater import message, person
from test_clearwater_flow import channel
from test_vesper_capacity import until
from test_vesper_delivery import drained, window
from test_vesper_recovery import confirm_png

import bot
import flow
import ledger
import structure as s
import vesper
from test_persistence import prime


@pytest.mark.parametrize("cut", ["current", "deadline", "reconcile"])
def test_the_executor_may_only_begin_a_current_movie(tmp_path, monkeypatch, cut):
    async def run():
        loop = asyncio.get_running_loop()
        loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            movie = Mock(wraps=bot._animate)
            monkeypatch.setattr(bot, "_animate", movie)
            await client.advance_life(1, clock.wall)
            # The offer has returned but the outbox cannot have run yet.
            # Occupy the physical thread before the outbox submits its work.
            release = threading.Event()
            prior = loop.run_in_executor(None, release.wait, 10)
            try:
                await until(lambda: client._cache.animating)
                assert client._openings[1].moment.stage is vesper.Stage.RENDERING
                assert not movie.called
                if cut == "deadline":
                    # The time limit holds even before the loop fires its timer.
                    clock.add(vesper.LIFETIME)
                elif cut == "reconcile":
                    client._request(1, reconcile=True)
                    assert not client._openings
            finally:
                release.set()
            assert await prior
            await drained(client)
            assert not client._cache.animating
            if cut == "current":
                movie.assert_called_once()
                assert dest.names == ["plant.gif"]
                clock.add(vesper.DISPLAY)
                client._expire_openings()
                await drained(client)
            else:
                movie.assert_not_called()
            assert dest.names == (["plant.gif", "plant.png"] if cut == "current" else ["plant.png"])
            confirm_png(client, clock, dest)

    asyncio.run(run())


@pytest.mark.parametrize("reason", ["water", "deadline", "removed", "new_body", "cancelled"])
def test_a_superseded_worker_cannot_block_a_current_delivery(tmp_path, monkeypatch, reason):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            begun, release = threading.Event(), threading.Event()

            def held(*args):
                begun.set()
                assert release.wait(10)
                raise OSError("old worker finished after supersession")

            monkeypatch.setattr(bot, "_animate", held)
            try:
                await client.advance_life(1, clock.wall)
                await until(begun.is_set)
                moment = client._openings[1].moment
                assert moment.stage is vesper.Stage.RENDERING
                clock.add(1)
                if reason == "new_body":
                    clock.add(3599)
                    prime(client, 1, clock.wall)
                    await asyncio.wait_for(client.advance_life(1, clock.wall), 5)
                    assert client.state(1).clock.ticks == 2
                elif reason == "deadline":
                    clock.add(89)
                    client._expire_openings()
                elif reason == "water":
                    await asyncio.wait_for(client.on_message(message()), 5)
                    assert client.state(1).moisture == 1
                elif reason == "cancelled":
                    (worker,) = client._outbox.tasks
                    worker.cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await worker
                else:
                    await client.on_raw_message_delete(NS(guild_id=1, channel_id=100, message_id=55))
                assert moment.stage is vesper.Stage.DISCARDED
                await drained(client)
                assert client._cache.animating and not release.is_set()
                if reason == "removed":
                    assert not dest.names
                    dest.channel.send.assert_awaited_once()
                    assert dest.channel.send.call_args.kwargs["file"].filename == "plant.png"
                else:
                    assert dest.names == ["plant.png"]
                    confirm_png(client, clock, dest)
            finally:
                release.set()
                await until(lambda: not client._cache.animating)
            await drained(client)
            assert "plant.gif" not in dest.names

    asyncio.run(run())


@pytest.mark.parametrize("reason", ["wind", "roots", "rings", "quarter", "body", "verify", "aged", "latest"])
def test_final_check_rejects_a_changed_presentation_before_the_edit(tmp_path, monkeypatch, reason):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            prior = client._receipts[1]
            if reason == "aged":
                await client._route(
                    client.state(1), replace(prior, confirmed=clock.wall - flow.VERIFY_INTERVAL + 1)
                )
            begun, release = threading.Event(), threading.Event()
            actual = bot._animate

            def held(*args):
                begun.set()
                assert release.wait(10)
                return actual(*args)

            monkeypatch.setattr(bot, "_animate", held)
            try:
                await client.advance_life(1, clock.wall)
                await until(begun.is_set)
                clock.add(1)
                if reason == "wind":
                    await client.on_typing(NS(guild=NS(id=1)), person(), None)
                elif reason == "roots":
                    monkeypatch.setattr(client, "_voice_activity", lambda *_: 1.0)
                elif reason == "rings":
                    monkeypatch.setattr(client, "_cross_section", lambda *_: (s.Ring(2025, 0.6, True),))
                elif reason == "quarter":
                    q = client._openings[1].moment.phase
                    monkeypatch.setattr(bot, "_quarter", lambda _: (q + 1) % 4)
                elif reason == "body":
                    state = client.state(1)
                    client._states[1] = replace(state, structure=replace(state.structure))
                elif reason == "verify":
                    client._request(1, reconcile=True)
                elif reason == "latest":
                    await asyncio.wait_for(client.refresh_channel_message(1), 5)
                    assert dest.names == ["plant.png"]
            finally:
                release.set()
            await drained(client)
            assert dest.names == ["plant.png"]
            confirm_png(client, clock, dest)
            assert not dest.channel.send.await_count
            if reason in ("aged", "verify"):
                dest.channel.fetch_message.assert_awaited_once()

    asyncio.run(run())


@pytest.mark.parametrize("at_limit", [False, True])
def test_dispatch_counts_the_time_spent_rechecking_the_picture(tmp_path, monkeypatch, at_limit):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            budget = 1 / 1024
            deadline = clock.mono + vesper.LIFETIME
            drawing = client._drawing
            observed = []

            def last_read(*args):
                result = drawing(*args)
                clock.add(budget if at_limit else budget / 2)
                observed.append(clock.mono)
                return result

            async def submit(*, embed, attachments):
                if attachments[0].filename == "plant.gif":
                    # The library got its rate-limit permit just before the deadline.
                    assert client._openings[1].moment.stage is vesper.Stage.PUBLISHING
                    clock.add(deadline - clock.mono - budget)
                    with monkeypatch.context() as local:
                        local.setattr(client, "_drawing", last_read)
                        return await dest.receive(embed=embed, attachments=attachments)
                return await dest.receive(embed=embed, attachments=attachments)

            dest.edit.side_effect = submit
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert observed == [deadline if at_limit else deadline - budget / 2]
            if not at_limit:
                assert dest.names == ["plant.gif"]
                clock.add(vesper.DISPLAY)
                client._expire_openings()
                await drained(client)
            assert dest.names == (["plant.png"] if at_limit else ["plant.gif", "plant.png"])
            confirm_png(client, clock, dest)

    asyncio.run(run())


@pytest.mark.parametrize("source", ["water", "rebind", "reanchor", "removed", "pulse_gap", "disconnect"])
def test_interrupted_display_does_not_wait_or_replay(tmp_path, monkeypatch, source):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert dest.names == ["plant.gif"]
            old = client._openings[1].moment
            timer = client._return_timer
            clock.add(1)
            if source == "water":
                await client.on_message(message())
            elif source == "rebind":
                new = channel()
                client._text_channel = AsyncMock(side_effect=lambda cid: dest.channel if cid == 100 else new)
                await client.set_channel(1, 200, clean_up=True)
                assert client.state(1).message_id is None
                assert old.stage is vesper.Stage.DISCARDED
                await client.refresh_channel_message(1)
                assert new.send.call_args.kwargs["file"].filename == "plant.png"
                dest.channel.get_partial_message.return_value.delete.assert_awaited_once()
            elif source == "reanchor":
                await client.reanchor_channel_message(1)
                dest.channel.get_partial_message.return_value.delete.assert_awaited_once()
            elif source == "removed":
                await client.on_raw_bulk_message_delete(NS(guild_id=1, channel_id=100, message_ids={55, 121}))
            elif source == "pulse_gap":
                clock.wall -= 6
                await client.advance_life(1, clock.wall)
            elif source == "disconnect":
                await client.on_disconnect()
            await drained(client)
            assert timer.cancelled() and client._return_timer is None
            assert old.stage is vesper.Stage.DISCARDED
            if source in ("water", "pulse_gap"):
                assert dest.names == ["plant.gif", "plant.png"]
                confirm_png(client, clock, dest)
            else:
                assert dest.names == ["plant.gif"]
                if source in ("reanchor", "removed"):
                    dest.channel.send.assert_awaited_once()
                    assert dest.channel.send.call_args.kwargs["file"].filename == "plant.png"
            assert client.state(1) == client._storage.load_all()[1]

    asyncio.run(run())


@pytest.mark.parametrize("cut", ["preflight", "dispatch", "reply", "ack", "cancel", "shutdown"])
def test_slow_discord_or_receipt_never_owns_the_observed_hour(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            gate, go = asyncio.Event(), asyncio.Event()
            route = client._route

            async def delay():
                assert not client._message_lock(1).locked()
                assert not client._guild_db_lock(1).locked()
                assert client._lane(1).locked()
                gate.set()
                await go.wait()

            async def write(state, receipt):
                if cut == "ack" and receipt.status == "sent" and not gate.is_set():
                    await delay()
                await route(state, receipt)
                if cut == "preflight" and receipt.status == "editing" and not gate.is_set():
                    await delay()

            async def suspended(**kwargs):
                if kwargs["attachments"][0].filename != "plant.gif":
                    return await dest.receive(**kwargs)
                if cut == "dispatch":
                    await delay()
                posted = await dest.receive(**kwargs)
                if cut in ("reply", "cancel", "shutdown"):
                    await delay()
                return posted

            monkeypatch.setattr(client, "_route", write)
            dest.edit.side_effect = suspended
            await client.advance_life(1, clock.wall)
            moment = client._openings[1].moment
            try:
                await asyncio.wait_for(gate.wait(), 5)
                assert client._storage.receipts()[1] == ledger.Receipt("editing")
                if cut == "shutdown":
                    await client.close()
                    assert moment.stage is vesper.Stage.DISCARDED and not client._openings
                    assert dest.names == ["plant.gif"]
                    return
                if cut == "cancel":
                    (task,) = client._outbox.tasks
                    task.cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await task
                elif cut == "ack":
                    assert moment.stage is vesper.Stage.DISPLAYED
                    clock.add(20)
                    client._expire_openings()
                    assert 1 in client._dirty
                else:
                    clock.add(3600)
                    prime(client, 1, clock.wall)
                    await asyncio.wait_for(client.advance_life(1, clock.wall), 5)
                    assert client._storage.load_all()[1].clock.ticks == 2
                    assert 1 in client._dirty
                assert moment.stage is vesper.Stage.DISCARDED
            finally:
                go.set()
            await drained(client)
            confirm_png(client, clock, dest)
            actual = [] if cut in ("preflight", "dispatch") else ["plant.gif"]
            assert dest.names == [*actual, "plant.png"]

    asyncio.run(run())


def test_held_render_loses_the_route_to_rebind_and_reanchor(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            begun, release = threading.Event(), threading.Event()
            original = bot._animate
            second = channel(88)
            client._text_channel = AsyncMock(side_effect=lambda cid: dest.channel if cid == 100 else second)

            def held(*args):
                begun.set()
                assert release.wait(10)
                return original(*args)

            monkeypatch.setattr(bot, "_animate", held)
            try:
                await client.advance_life(1, clock.wall)
                await until(begun.is_set)
                await asyncio.wait_for(client.set_channel(1, 200, clean_up=True), 5)
                await asyncio.wait_for(client.reanchor_channel_message(1), 5)
                await drained(client)
                assert client._cache.animating and not client._openings
                assert client.state(1).channel_id == 200 and client.state(1).message_id == 88
            finally:
                release.set()
                await until(lambda: not client._cache.animating)
            await drained(client)
            dest.edit.assert_not_awaited()
            dest.channel.get_partial_message.return_value.delete.assert_awaited_once()
            second.send.assert_awaited_once()
            assert second.send.call_args.kwargs["file"].filename == "plant.png"
            second.get_partial_message.return_value.edit.assert_not_awaited()

    asyncio.run(run())


@pytest.mark.parametrize("reason", ["readers", "expired"])
def test_no_animation_can_start_behind_a_saturated_reader_pool_or_a_stale_deadline(
    tmp_path, monkeypatch, reason
):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            missed = Mock(side_effect=AssertionError)
            monkeypatch.setattr(bot, "_animate", missed)
            held = flow.PENDING if reason == "readers" else 0
            for _ in range(held):
                await client._descriptions.acquire()
            try:
                await client.advance_life(1, clock.wall)
                if reason == "expired":
                    clock.add(vesper.LIFETIME)
                await drained(client)
            finally:
                for _ in range(held):
                    client._descriptions.release()
            missed.assert_not_called()
            confirm_png(client, clock, dest)
            assert dest.names == ["plant.png"]

    asyncio.run(run())


def test_eight_committed_openings_lend_one_slot_and_leave_the_other_for_seven_stills(tmp_path, monkeypatch):
    from test_vesper_delivery import Destination

    async def run():
        others = [Destination() for _ in range(7)]
        async with window(tmp_path, monkeypatch, others=others) as (client, clock, dest, _):
            begun, release = threading.Event(), threading.Event()
            actual = bot._animate

            def held(*args):
                begun.set()
                assert release.wait(10)
                return actual(*args)

            one = Mock(side_effect=held)
            monkeypatch.setattr(bot, "_animate", one)
            candidates = Mock(wraps=vesper.Moment)
            monkeypatch.setattr(vesper, "Moment", candidates)
            try:
                await client.advance_life(1, clock.wall)
                await until(begun.is_set)
                await asyncio.gather(*(client.advance_life(g, clock.wall) for g in range(2, 9)))
                assert all(state.clock.ticks == 1 for state in client._storage.load_all().values())
                await until(lambda: all(d.names == ["plant.png"] for d in others))
                candidates.assert_called_once()
                assert not dest.names and client._cache.animating
                assert len(client._openings) == 1 and client._cache.peak <= flow.PENDING
            finally:
                release.set()
            await drained(client)
            assert dest.names == ["plant.gif"]
            clock.add(20)
            client._expire_openings()
            await drained(client)
            one.assert_called_once()
            assert dest.names == ["plant.gif", "plant.png"]
            assert all(d.names == ["plant.png"] for d in others)
            assert not client._openings and not client._return_timer

    asyncio.run(run())


def test_busy_still_declines_before_candidate_or_any_optional_organ_work(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch, steps=335) as (client, clock, dest, _):
            begun, release = threading.Event(), threading.Event()

            def blocked():
                begun.set()
                assert release.wait(10)
                return b"older job"

            check = Mock(wraps=vesper.visible)
            monkeypatch.setattr(vesper, "visible", check)
            prior = asyncio.create_task(client._cache.get(b"independent", blocked))
            try:
                await until(begun.is_set)
                await client.advance_life(1, clock.wall)
                await drained(client)
                assert dest.names == ["plant.png"] and not prior.done()
                assert client.state(1).structure.stats.in_bloom
                confirm_png(client, clock, dest)
                check.assert_not_called()
            finally:
                release.set()
                await prior
            await client.refresh_channel_message(1)
            assert dest.names == ["plant.png"]

    asyncio.run(run())


@pytest.mark.parametrize("qualified", [0, 6])
@pytest.mark.parametrize("cut", ["offer", "claim", "display"])
def test_window_checks_cannot_multiply_a_large_root_read(tmp_path, monkeypatch, cut, qualified):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            # Adding one stored row changes the work, never the displayed breadth.
            rows = {i.to_bytes(32, "big"): (0.9 if i < qualified else 0.14, clock.wall) for i in range(2049)}
            client._voice_presence[1] = rows.copy()
            if cut != "offer":
                client._voice_presence[1].popitem()
            sample = Mock(wraps=client._voice_activity)
            admission = Mock(wraps=vesper.Moment)
            monkeypatch.setattr(client, "_voice_activity", sample)
            monkeypatch.setattr(vesper, "Moment", admission)
            await client.advance_life(1, clock.wall)
            if cut == "display":
                await drained(client)
                assert dest.names == ["plant.gif"]
                sample.reset_mock()
            if cut != "offer":
                admission.assert_called_once()
                client._voice_presence[1].update(rows)
            if cut == "display":
                await client.refresh_channel_message(1)
            await drained(client)
            if cut == "offer":
                admission.assert_not_called()
            assert dest.names == (["plant.gif", "plant.png"] if cut == "display" else ["plant.png"])
            sample.assert_called_once_with(1, clock.wall)  # Only the required static portrait.
            assert client._voice_presence[1] == rows
            assert client._voice_activity(1, clock.wall) == qualified / 6
            assert client.state(1).clock.ticks == 1
            confirm_png(client, clock, dest)
            client._voice_presence[1].popitem()
            await client.refresh_channel_message(1)
            assert dest.names.count("plant.gif") == int(cut == "display")

    asyncio.run(run())


def test_motion_budget_counts_both_bodies_without_visiting_the_graph():
    # Lengths are available even if the remaining graph isn't materialised here.
    class Count:
        def __init__(self, value):
            self.value = value

        def __len__(self):
            return self.value

    def body(nodes, tips, guest=None):
        return NS(
            nodes=Count(nodes),
            active_tips=Count(tips),
            epiphyte=NS(structure=guest) if guest else None,
        )

    assert vesper.affordable(body(16_000, 32))
    assert not vesper.affordable(body(16_001, 1))
    assert not vesper.affordable(body(25_000, 32))
    assert not vesper.affordable(body(25_001, 1))
    assert not vesper.affordable(body(42, 33))
    assert vesper.affordable(body(13_000, 16, body(3000, 16)))
    assert not vesper.affordable(body(13_000, 16, body(3001, 1)))
    assert not vesper.affordable(body(13_000, 16, body(3000, 17)))


@pytest.mark.parametrize("prelude", [6500, 7200])
def test_delayed_first_bloom_above_budget_still_commits_and_gets_a_current_png(
    tmp_path, monkeypatch, prelude
):
    async def run():
        # A long period just below the healthy threshold leaves the first
        # chance to bloom until this body is already large.
        seed = 0x5A5A_1234_ABCD_0F0F
        g = s.genome_from_seed(seed)
        slow = s.grow(s.germinate(seed), g, 0.54, prelude, 0.5)
        initial = s.grow(slow, g, 0.95, 335, 0.5)
        assert initial.stats.bloom_count == 0
        async with window(tmp_path, monkeypatch, initial=initial) as (client, clock, dest, _):
            visible = vesper.visible
            select = Mock(wraps=visible)
            monkeypatch.setattr(vesper, "visible", select)
            await client.advance_life(1, clock.wall)
            await drained(client)
            now = client.state(1)
            assert now.structure.stats.bloom_count == 1
            if prelude == 6500:
                # The earlier 25,000-node ceiling would have admitted this flower.
                assert 24_500 < len(now.structure.nodes) <= 25_000
            else:
                assert len(initial.nodes) > 25_000
            assert visible("flowering", now.structure, now.moisture)
            db = client._storage._connection
            (row,) = db.execute("SELECT step FROM life_event WHERE kind='flowering'")
            assert row[0] == initial.step_count + 1
            assert dest.names == ["plant.png"] and not client._openings
            confirm_png(client, clock, dest)
            select.assert_not_called()
            await client.refresh_channel_message(1)
            assert dest.names == ["plant.png"] and not client._return_timer

    asyncio.run(run())


def test_midnight_bloom_goes_in_the_journal_and_stays_still_after_ring_day(tmp_path, monkeypatch):
    async def run():
        seed = 0x5A5A_1234_ABCD_0F0F
        genome = s.genome_from_seed(seed)
        banked = s.BLOOM_HEALTHY_STEPS - 1
        early = s.RING_MIN_TICKS - banked
        young = s.grow(s.germinate(seed), genome, 0.54, early, 0.5)
        old = s.grow(young, genome, 0.95, banked, 0.5)
        assert not old.stats.bloom_count and not s.dead_node_count(old)
        readings = (0.54,) * early + (0.95,) * banked
        async with window(tmp_path, monkeypatch, initial=old, prior=readings) as (client, clock, dest, _):
            year = s.calendar_year(clock.wall)
            assert (bot._quarter(clock.wall - 1), bot._quarter(clock.wall)) == (3, 0)
            animate = Mock()
            monkeypatch.setattr(bot, "_animate", animate)
            for tick in range(1, bot.RING_DISPLAY_TICKS + 2):
                if tick > 1:
                    clock.add(3600)
                    prime(client, 1, clock.wall)
                await client.advance_life(1, clock.wall)
                assert not client._openings
                await drained(client)
                if tick in (1, bot.RING_DISPLAY_TICKS + 1):
                    confirm_png(client, clock, dest)
                assert dest.remote.attachments[0].filename == "plant.png"
                state = client.state(1)
                assert state.structure.stats.bloom_count == 1
                assert vesper.visible("flowering", state.structure, state.moisture)
                assert client._yearly[1][year].ticks == tick
                rings = client._cross_section(1, clock.wall)
                if tick <= bot.RING_DISPLAY_TICKS:
                    (ring,) = rings
                    assert ring.year == year - 1 and not ring.scarred
                    assert ring.vitality == pytest.approx(sum(readings) / len(readings))
                else:
                    assert not rings
            db = client._storage._connection
            (row,) = db.execute("SELECT step FROM life_event WHERE kind='flowering'")
            assert row[0] == old.step_count + 1
            assert client._yearly == client._storage.load_all_yearly_rings()
            assert dest.names == ["plant.png", "plant.png"]
            animate.assert_not_called()

    asyncio.run(run())


def test_three_windows_share_one_earliest_deadline_and_a_fourth_is_never_queued(tmp_path, monkeypatch):
    from test_vesper_delivery import Destination

    async def run():
        others = [Destination() for _ in range(3)]
        async with window(tmp_path, monkeypatch, others=others) as (client, clock, dest, _):
            channels = [dest, *others]
            timers = []
            for guild in range(1, 5):
                if guild > 1:
                    clock.add(1)
                await client.advance_life(guild, clock.wall)
                await drained(client)
                assert len(client._openings) == min(guild, 3)
                timers.append(client._return_timer)
                assert not any(d.channel.send.called for d in channels)
            assert [d.names for d in channels] == [["plant.gif"]] * 3 + [["plant.png"]]
            assert len({t for t in timers if not t.cancelled()}) == 1
            assert len(client._openings) == flow.DELIVERIES and not client._cache.animating
            clock.add(16)
            for i in range(3):
                clock.add(1)
                client._expire_openings()
                await drained(client)
                assert len(client._openings) == 2 - i
                assert channels[i].names == ["plant.gif", "plant.png"]
            assert all(t.cancelled() for t in timers) and client._return_timer is None
            assert channels[-1].names == ["plant.png"] and client._outbox.peak <= flow.DELIVERIES

    asyncio.run(run())


@pytest.mark.parametrize("delay", [2, 10])
def test_an_attached_plant_has_its_own_fan_threshold(tmp_path, monkeypatch, delay):
    import moisture
    from jadeweave import leaves

    async def run():
        # A first journalled opening can follow several unrecorded blooms.
        # Start five seconds above a rounding boundary of the guest alone.
        seed = 42
        host = s.genome_from_seed(seed)
        guest = s.epiphyte_genome(seed)
        old = s.grow(s.germinate(seed), host, 1.0, 2345)
        assert old.epiphyte and not old.stats.in_bloom and old.stats.bloom_count >= 3
        threshold = (7.5 / (7 * guest.leaf_density)) ** (1 / 1.2)
        initial = threshold / moisture.decay(1, 3605)
        async with window(tmp_path, monkeypatch, water=initial, initial=old) as (client, clock, dest, _):
            observations = []

            async def channel(_):
                if not observations:
                    state = client.state(1)
                    observations.append(client._display(state, clock.wall))
                    clock.add(delay)
                    observations.append(client._display(state, clock.wall))
                return dest.channel

            client._text_channel.side_effect = channel
            await client.advance_life(1, clock.wall)
            await drained(client)
            p = client.state(1).structure
            assert p.epiphyte and p.epiphyte.structure.active_tips
            start, end = observations
            assert start > end
            assert moisture.stage(start) == moisture.stage(end)
            assert all(vesper.visible("flowering", p, w) for w in observations)
            assert leaves.count(host, start) == leaves.count(host, end)
            assert leaves.count(guest, start) - leaves.count(guest, end) == int(delay > 5)
            if delay < 5:
                assert dest.names == ["plant.gif"]
                clock.add(int(vesper.DISPLAY))
                client._expire_openings()
                await drained(client)
                assert dest.names == ["plant.gif", "plant.png"]
            else:
                assert dest.names == ["plant.png"]
            confirm_png(client, clock, dest)

    asyncio.run(run())
