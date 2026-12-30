"""Receipt-time observation must belong to a single continuous session."""

import asyncio
from types import SimpleNamespace

import pytest
from test_clearwater import USER, Time, advance, client_at, message, person, visible_guild


@pytest.mark.parametrize("gap", [2, 9])
@pytest.mark.parametrize("stage", ["timeline", "expiry"])
def test_pulse_waiting_through_resume_cannot_move_the_new_boundary(tmp_path, monkeypatch, gap, stage):
    async def run():
        clock = Time()
        client = client_at(tmp_path / "clock.db", clock, monkeypatch)
        client._connection._guilds[1] = visible_guild()
        entered, release = asyncio.Event(), asyncio.Event()
        expire = client._expire

        async def hold_expiry(guild, now):
            await expire(guild, now)
            entered.set()
            await release.wait()

        async def pulse():
            if stage == "timeline":
                entered.set()
            await client.advance_life(1, clock.wall)

        async def interrupt():
            pending = asyncio.create_task(pulse())
            try:
                await asyncio.wait_for(entered.wait(), 5)
                await client.on_disconnect()
                clock.add(gap)
                await client.on_resumed()
            finally:
                release.set()
            return pending

        try:
            assert await client.germinate_plant(1, 100, clock.wall)
            if stage == "timeline":
                async with client._serial(1):
                    pending = await interrupt()
            else:
                monkeypatch.setattr(client, "_expire", hold_expiry)
                pending = await interrupt()
            await asyncio.wait_for(pending, 5)
            await asyncio.wait_for(client._outbox.join(), 5)
            # A short gap must not be added as observed time. A longer one
            # must not turn the first valid minute into an invalid interval.
            clock.add(60)
            await client.advance_life(1, clock.wall)
            state = client.state(1)
            assert state.clock.elapsed == 60
            assert state.clock.wall == clock.wall
            assert client._storage.load_all()[1] == state
        finally:
            await client.close()

    asyncio.run(run())


@pytest.mark.parametrize("event", ["message", "pulse", "departure"])
def test_real_wait_does_not_change_the_time_of_an_eligible_boundary(tmp_path, monkeypatch, event):
    async def run():
        clock = Time()
        client = client_at(tmp_path / "receipt.db", clock, monkeypatch)
        outside = SimpleNamespace(channel=None)
        room = SimpleNamespace(
            channel=SimpleNamespace(id=50), mute=False, self_mute=False, deaf=False, self_deaf=False
        )
        arrived = asyncio.Event()

        async def receive():
            arrived.set()
            if event == "message":
                await client.on_message(message())
            elif event == "pulse":
                await client.advance_life(1, clock.wall)
            else:
                await client.on_voice_state_update(person(), room, outside)

        try:
            assert await client.germinate_plant(1, 100, clock.wall)
            if event == "departure":
                await client.on_voice_state_update(person(), outside, room)
                await client.on_voice_state_update(person(USER + 1), outside, room)
            await advance(client, clock, 840)
            clock.add(54)
            at = clock.wall
            async with client._serial(1):
                waiting = asyncio.create_task(receive())
                await asyncio.wait_for(arrived.wait(), 5)
                clock.add(7)
            await asyncio.wait_for(waiting, 5)
            # 894 seconds in the room. A local wait must not complete
            # the 900 seconds needed to award a voice credit.
            assert not client._voice_windows
            state = client.state(1)
            assert state.clock.elapsed == 894
            assert state.clock.wall == at
            if event == "message":
                assert state.moisture == 0.05
            clock.add(60)
            await client.advance_life(1, clock.wall)
            state = client.state(1)
            assert state.clock.elapsed == 961
            assert not client._voice_windows
            assert client._storage.load_all()[1] == state
        finally:
            await client.close()

    asyncio.run(run())
