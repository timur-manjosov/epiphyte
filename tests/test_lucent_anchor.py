"""A private snapshot outlives its public destination. Only the snapshot may travel."""

import asyncio
from functools import partial
from types import SimpleNamespace as NS

import pytest
from test_bot import _make_interaction, _post
from test_clearwater import visible_guild
from test_clearwater_flow import channel
from test_vesper_delivery import drained, record, window

import bot


@pytest.mark.parametrize("cut", ["offline", "returned", "moved", "deferred"])
def test_private_reply_cannot_move_a_new_public_destination(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, _, dest, _):
            client._connection._guilds[1] = visible_guild()
            monkeypatch.setattr(bot, "client", client)
            monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: True)
            interaction = _make_interaction()
            entered, release = asyncio.Event(), asyncio.Event()

            async def waiting(**kwargs):
                entered.set()
                await release.wait()

            where = interaction.response.defer if cut == "deferred" else interaction.followup.send
            where.side_effect = waiting
            task = asyncio.create_task(bot.plant.callback(interaction))
            await asyncio.wait_for(entered.wait(), 5)
            target = dest.channel
            if cut == "moved":
                await client.set_channel(1, 200)
                target = channel(56)
                client._text_channel.return_value = target
                await client.refresh_channel_message(1)
                assert client.state(1).message_id == 56
            else:
                await client.on_disconnect()
                if cut != "offline":
                    await client.on_resumed()
                    await drained(client)
            before = record(client)
            receipt = client._receipts[1]
            sends = target.send.await_count
            release.set()
            await asyncio.wait_for(task, 5)
            interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
            result = interaction.followup.send.await_args.kwargs
            result["view"].stop()
            assert result["ephemeral"] and result["file"].filename == "plant.png"
            target.get_partial_message.return_value.delete.assert_not_awaited()
            assert target.send.await_count == sends and client._receipts[1] is receipt
            assert record(client) == before

    asyncio.run(run())


def test_overlapping_private_viewers_move_the_same_post_once(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, _, dest, _):
            monkeypatch.setattr(bot, "client", client)
            monkeypatch.setattr(client, "living_message_needs_reanchor", lambda _: True)
            viewers = [_make_interaction(user_id=n) for n in (10, 11)]
            waiting = asyncio.Event()
            entered = 0

            async def meet(**kwargs):
                nonlocal entered
                entered += 1
                if entered == len(viewers):
                    waiting.set()
                await waiting.wait()

            for viewer in viewers:
                viewer.followup.send.side_effect = meet
            dest.channel.send.side_effect = partial(_post, 56)
            tasks = [bot.plant.callback(viewer) for viewer in viewers]
            await asyncio.wait_for(asyncio.gather(*tasks), 5)
            for viewer in viewers:
                viewer.followup.send.assert_awaited_once()
                viewer.followup.send.await_args.kwargs["view"].stop()
            assert client.state(1).message_id == 56
            dest.channel.send.assert_awaited_once()
            dest.channel.get_partial_message.return_value.delete.assert_awaited_once()

    asyncio.run(run())


@pytest.mark.parametrize("event", ["delete", "channel"])
def test_late_gateway_event_waits_for_observation_to_resume(tmp_path, monkeypatch, event):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, _, dest, _):
            client._connection._guilds[1] = guild = visible_guild()
            await client.on_disconnect()
            if event == "delete":
                dest.channel.send.side_effect = partial(_post, 56)
                await client.on_raw_message_delete(NS(guild_id=1, channel_id=100, message_id=55))
            else:
                await client.on_guild_channel_update(None, NS(id=100, guild=guild))
            await drained(client)
            dest.channel.send.assert_not_awaited()
            dest.channel.fetch_message.assert_not_awaited()
            await client.on_resumed()
            await drained(client)
            if event == "delete":
                dest.channel.send.assert_awaited_once()
                assert client.state(1).message_id == 56
            else:
                dest.channel.fetch_message.assert_awaited_once_with(55)
            assert client._receipts[1].status == "sent"

    asyncio.run(run())
