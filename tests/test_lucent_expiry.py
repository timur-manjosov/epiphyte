"""Receipt-time prices across the UTC maintenance boundary."""

import asyncio
import sqlite3
import threading
from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest
from test_clearwater import USER, Time, client_at, message, person, reaction, visible_guild

import moisture
import structure


@asynccontextmanager
async def _garden(tmp_path, monkeypatch):
    clock = Time()
    client = client_at(tmp_path / "hours.db", clock, monkeypatch)
    client._connection._guilds[1] = visible_guild()
    try:
        assert await client.germinate_plant(1, 100, clock.wall)
        yield client, clock
    finally:
        await client.close()


@pytest.mark.parametrize("domain", ["water", "reaction"])
def test_maintenance_cannot_reprice_an_input_already_waiting(tmp_path, monkeypatch, domain):
    async def run(client, clock):
        issue = client.on_message if domain == "water" else client.on_raw_reaction_add
        event = message if domain == "water" else reaction
        windows, accounts = client._accounts(domain)
        start = clock.wall
        await issue(event(11))
        original = next(iter(accounts[1].values()))
        assert original == (0.05, start)
        clock.add(moisture.WATERING_WINDOW_SECONDS - 1)
        received = clock.wall
        serial = client._serial
        arrivals = asyncio.Queue()

        @asynccontextmanager
        async def watch(guild):
            arrivals.put_nowait(guild)
            async with serial(guild):
                yield

        with monkeypatch.context() as observe:
            observe.setattr(client, "_serial", watch)
            async with serial(1):
                earlier = asyncio.create_task(issue(event(12)))
                assert await asyncio.wait_for(arrivals.get(), 5) == 1
                clock.add(1)
                pulse = asyncio.create_task(client.metabolic_tick())
                assert await asyncio.wait_for(arrivals.get(), 5) == 1
            await asyncio.wait_for(asyncio.gather(earlier, pulse), 10)

        second = structure.credit_presence(original, 0.025, received)
        assert list(accounts[1].values()) == [second]
        assert not windows and not client._storage.contributions()
        assert client.state(1).clock.elapsed == 1
        await issue(event(12))  # The newer replay token still exists.
        assert not windows and list(accounts[1].values()) == [second]
        await issue(event(13))
        assert list(accounts[1].values()) == [structure.credit_presence(second, 0.05, clock.wall)]
        assert [row[-2:] for row in client._storage.contributions()] == [(clock.wall, 1)]
        assert [w.count for w in windows.values()] == [1]
        assert client._storage.load_all()[1] == client.state(1)

    async def check():
        async with _garden(tmp_path, monkeypatch) as pair:
            await run(*pair)

    asyncio.run(check())


@pytest.mark.parametrize("outcome", ["not_due", "failed", "committed"])
def test_utc_regression_after_an_offline_pulse_follows_the_durable_window(tmp_path, monkeypatch, outcome):
    async def run():
        async with _garden(tmp_path, monkeypatch) as (client, clock):
            start = clock.wall
            await client.on_message(message(71))
            await client.on_disconnect()
            clock.add(moisture.WATERING_WINDOW_SECONDS - 60)
            if outcome == "not_due":
                await client.metabolic_tick()
            db = client._guild_storage(1)._connection
            if outcome == "failed":
                db.execute(
                    "CREATE TEMP TRIGGER stop_expiry BEFORE DELETE ON contribution "
                    "BEGIN SELECT RAISE(ABORT,'expiry interrupted'); END"
                )
            clock.add(61)
            if outcome == "failed":
                with pytest.raises(sqlite3.IntegrityError, match="expiry interrupted"):
                    await client.advance_life(1, clock.wall)
                # The scheduler isolates a second maintenance failure.
                await client.metabolic_tick()
                db.execute("DROP TRIGGER stop_expiry")
            else:
                await client.metabolic_tick()
            expired = outcome == "committed"
            assert bool(client._storage.contributions()) is not expired
            clock.wall -= 2
            await client.on_resumed()
            await client.on_message(message(72))
            count, begin = (1, clock.wall) if expired else (2, start)
            assert [row[-2:] for row in client._storage.contributions()] == [(begin, count)]
            assert [w.count for w in client._windows.values()] == [count]
            assert client.state(1).moisture == pytest.approx(0.10 if expired else 0.075)
            assert client._storage.load_all()[1] == client.state(1)
            assert not client.state(1).clock.elapsed

    asyncio.run(run())


def test_cancel_after_expiry_commit_still_forgets_the_same_windows(tmp_path, monkeypatch):
    async def run():
        async with _garden(tmp_path, monkeypatch) as (client, clock):
            await client.on_message(message(11))
            await client.on_raw_reaction_add(reaction(12))
            clock.add(30)
            await client.on_message(message(13, person(USER + 1)))
            await client.on_disconnect()
            clock.add(moisture.WATERING_WINDOW_SECONDS - 30)
            store = client._guild_storage(1)
            expire = store.expire
            loop = asyncio.get_running_loop()
            confirmed, release = asyncio.Event(), threading.Event()

            def wait(guild, now):
                result = expire(guild, now)
                loop.call_soon_threadsafe(confirmed.set)
                assert release.wait(5)
                return result

            monkeypatch.setattr(store, "expire", wait)
            pulse = asyncio.create_task(client.advance_life(1, clock.wall))
            try:
                await asyncio.wait_for(confirmed.wait(), 5)
                pulse.cancel()
                assert len(client._windows) == 2 and client._reaction_windows
            finally:
                release.set()
            with pytest.raises(asyncio.CancelledError):
                await pulse
            assert not client._reaction_windows and len(client._windows) == 1
            [(guild, domain, remaining, start, count)] = client._storage.contributions()
            assert (guild, domain, count) == (1, "water", 1)
            assert client._windows[guild, remaining].window_start == start

    asyncio.run(run())


@pytest.mark.parametrize("age", [-1, 0, 1])
def test_voice_fragment_uses_the_receiving_boundary(tmp_path, monkeypatch, age):
    async def run():
        async with _garden(tmp_path, monkeypatch) as (client, clock):
            outside = SimpleNamespace(channel=None)
            room = SimpleNamespace(
                channel=SimpleNamespace(id=50), mute=False, self_mute=False, deaf=False, self_deaf=False
            )
            for user in (USER, USER + 1):
                await client.on_voice_state_update(person(user), outside, room)
                # Synthetic existing fragment. Another shared minute can complete it.
                key = 1, client._person("voice", 1, user)
                client._voice_seconds[key] = 840
                client._fragment_at[key] = clock.wall + 60 - moisture.WATERING_WINDOW_SECONDS - age
            clock.add(60)
            waiting = asyncio.Event()

            async def leave():
                waiting.set()
                await client.on_voice_state_update(person(), room, outside)

            async def tick():
                waiting.set()
                await client.metabolic_tick()

            if age < 0:
                async with client._serial(1):
                    departure = asyncio.create_task(leave())
                    await asyncio.wait_for(waiting.wait(), 5)
                    clock.add(1)
                    waiting.clear()
                    pulse = asyncio.create_task(tick())
                    await asyncio.wait_for(waiting.wait(), 5)
                await asyncio.wait_for(asyncio.gather(departure, pulse), 10)
                assert [v.count for v in client._voice_windows.values()] == [1, 1]
                assert {r[1] for r in client._storage.contributions()} == {"voice"}
                assert not any(client._voice_seconds.values())
            else:
                # The scheduler has not yet run. An expired balance cannot earn a credit.
                await leave()
                assert not client._voice_windows and not client._storage.contributions()
                assert list(client._voice_seconds.values()) == [60, 60]
            assert client._storage.load_all()[1] == client.state(1)

    asyncio.run(run())
