"""The optional service summary has fixed local state and no activity history."""

import asyncio
import time
from dataclasses import fields
from unittest.mock import patch

import bot
import observation
import storage
import structure as s
from lab import interactions, transport


def test_private_health_is_opt_in_one_timer_and_owned_by_shutdown(monkeypatch):
    async def run():
        for value in (None, "0", "yes", "1"):
            client = bot.EpiphyteClient()
            if value is None:
                monkeypatch.delenv("EPIPHYTE_HEALTH_LOG", raising=False)
            else:
                monkeypatch.setenv("EPIPHYTE_HEALTH_LOG", value)
            client._start_health()
            timer = client._health_timer
            assert bool(client._health) == bool(timer) == (value == "1")
            client._start_health()
            assert client._health_timer is timer
            await client.close()
            assert client._health_timer is client._health is None
            if timer:
                assert timer.cancelled()
            client._start_health()
            assert client._health_timer is client._health is None

    asyncio.run(run())


def test_constant_space_sampled_maxima_include_real_replies_and_expire(monkeypatch):
    async def run():
        client = bot.EpiphyteClient()
        clock = transport.Clock()
        loop = asyncio.get_running_loop()
        guild = 54321097654321
        state = storage.GuildState(
            guild, s.germinate(42), 0.6, clock.wall, 100, 55, clock=observation.Clock(clock.wall)
        )
        client._states[guild] = state
        drawing = client._drawing(state, clock.wall)
        monkeypatch.setenv("EPIPHYTE_HEALTH_LOG", "1")
        client._start_health()
        info = client._health
        try:
            assert info.png == info.ack == info.reply == 0
            with patch.object(bot, "time", clock), patch.object(bot, "client", client):
                data = await asyncio.gather(*interactions.schedule(guild, time.perf_counter_ns(), 1, None))
                interactions.verify(data, 1, drawing, data[0].png)
            assert info.reply >= info.ack > 0 and info.reply >= info.png > 0
            assert client.state(guild) is state and client._cache.misses == 1
            assert all(type(getattr(info, f.name)) in (int, float) for f in fields(info))
            client._outbox.queue[guild] = None
            client._dirty[guild] = None
            client._health_timer.cancel()
            with patch.object(bot._log, "info") as emit, patch.object(loop, "call_at") as timer:
                now = info.end - 2
                with patch.object(loop, "time", return_value=now):
                    client._sample_health(now - 0.125)
                emit.assert_not_called()
                assert timer.call_count == 1
                assert timer.call_args.args[0] == now + 1
                client._outbox.queue.clear()
                client._dirty.clear()
                with patch.object(loop, "time", return_value=info.end):
                    client._sample_health(info.end)
                assert timer.call_count == 2
                emit.assert_called_once()
                template, *arguments = emit.call_args.args
                line = template % tuple(arguments)
                assert str(guild) not in line and "guild" not in line and "seed" not in line
                assert "lag_ms=125.0" in line and "queue=1" in line and "waiting=1" in line
                assert "png_ms=" in line and "ack_ms=" in line and "reply_ms=" in line
                assert client._health.png == client._health.ack == client._health.reply == 0
                assert client._health.end == now + 2 + 300
                with patch.object(loop, "time", return_value=now + 905):
                    client._sample_health(now + 3)
                assert timer.call_count == 3 and emit.call_count == 2
                # A long stall causes one report and one new timer, never a backlog.
                assert timer.call_args.args[0] == now + 906
                assert "queue=0" in emit.call_args.args[0] % emit.call_args.args[1:]
        finally:
            await client.close()

    asyncio.run(run())
