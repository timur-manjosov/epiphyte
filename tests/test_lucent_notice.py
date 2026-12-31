"""First binding and rebind. The private reply cannot own a committed public display."""

import asyncio
import threading
from unittest.mock import AsyncMock

import pytest
from test_bot import _make_channel, _make_interaction
from test_lucent_handoff import _confirmed, _fixture

import bot


def request(existing):
    """Provide the original ephemeral edit and both independent acknowledgements."""
    invocation = _make_interaction()
    invocation.edit_original_response = AsyncMock()
    home = _make_channel(200)
    if existing:
        return invocation, bot.epiphyte_channel.callback(invocation, home)
    view = bot.ConfirmGerminationView(1, home, invocation.user.id)
    return invocation, view.confirm.callback(invocation)


@pytest.mark.parametrize(("existing", "retry"), [(False, False), (True, False), (True, True)])
def test_cancel_after_durable_binding_preserves_publication(tmp_path, monkeypatch, existing, retry):
    async def run():
        async with _fixture(tmp_path, monkeypatch, existing=existing) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            await client._connect(1)
            store = client._guild_storage(1)
            if retry:
                # The old, unreachable route has an outstanding backoff.
                client._backoff(1)
                assert 1 in client._retries
            method = "route" if existing else "save"
            write = getattr(store, method)
            loop = asyncio.get_running_loop()
            committed, release = asyncio.Event(), threading.Event()

            def blocked(*args):
                write(*args)
                if not release.is_set():
                    loop.call_soon_threadsafe(committed.set)
                    assert release.wait(5)

            monkeypatch.setattr(store, method, blocked)
            invocation, command = request(existing)
            task = asyncio.create_task(command)
            try:
                await asyncio.wait_for(committed.wait(), 5)
                saved = client._storage.load_all()[1]
                assert saved.channel_id == 200 and saved.message_id is None
                endpoint.send.assert_not_awaited()
                task.cancel()
            finally:
                release.set()
            with pytest.raises(asyncio.CancelledError):
                await task
            await asyncio.wait_for(client._outbox.join(), 5)
            assert 1 not in client._retries
            endpoint.send.assert_awaited_once()
            assert client.state(1).structure == saved.structure
            _confirmed(client, endpoint.send.await_args.kwargs["file"])
            invocation.response.defer.assert_awaited_once()
            invocation.edit_original_response.assert_not_awaited()
            invocation.followup.send.assert_not_awaited()

    asyncio.run(run())


@pytest.mark.parametrize("existing", [False, True])
def test_confirmation_loss_does_not_hide_the_committed_plant(tmp_path, monkeypatch, existing):
    async def run():
        async with _fixture(tmp_path, monkeypatch, existing=existing) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            invocation, command = request(existing)
            replies = []

            async def no_reply(*args, **kwargs):
                assert client._storage.load_all()[1] == client.state(1)
                replies.append(client.state(1).channel_id)
                raise OSError("Unconfirmed private acknowledgement")

            for edit in (
                invocation.edit_original_response,
                invocation.followup.send,
                invocation.response.edit_message,
                invocation.response.send_message,
            ):
                edit.side_effect = no_reply
            await command
            await asyncio.wait_for(client._outbox.join(), 5)
            assert replies == [200]
            invocation.response.defer.assert_awaited_once()
            endpoint.send.assert_awaited_once()
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


def test_each_confirmation_can_submit_only_once_and_only_after_ack(tmp_path, monkeypatch):
    async def run():
        async with _fixture(tmp_path, monkeypatch, existing=False) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            entered, release = asyncio.Event(), asyncio.Event()
            founder = client.germinate_plant
            stored = []

            async def delayed(*args):
                stored.append(first.response.defer.await_count)
                entered.set()
                await release.wait()
                return await founder(*args)

            monkeypatch.setattr(client, "germinate_plant", delayed)
            first, second = _make_interaction(), _make_interaction()
            first.edit_original_response = AsyncMock()
            second.edit_original_response = AsyncMock()
            view = bot.ConfirmGerminationView(1, _make_channel(200), first.user.id)
            view.message = AsyncMock()
            task = asyncio.create_task(view.confirm.callback(first))
            await asyncio.wait_for(entered.wait(), 5)
            try:
                await asyncio.wait_for(view.confirm.callback(second), 1)
            finally:
                release.set()
                await task
            assert stored == [1]
            first.response.defer.assert_awaited_once_with()
            second.response.defer.assert_awaited_once_with()
            first.edit_original_response.assert_awaited_once()
            second.edit_original_response.assert_not_called()
            await view.on_timeout()
            view.message.edit.assert_not_called()
            endpoint.send.assert_awaited_once()
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


@pytest.mark.parametrize("existing", [False, True])
def test_failed_initial_ack_leaves_a_persistent_binding_untouched(tmp_path, monkeypatch, existing):
    async def run():
        async with _fixture(tmp_path, monkeypatch, existing=existing) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            before = client._storage.load_all()
            invocation, command = request(existing)
            invocation.response.defer.side_effect = OSError("No acknowledgement")
            with pytest.raises(OSError, match="No acknowledgement"):
                await command
            assert before == client._storage.load_all() == client._states
            endpoint.send.assert_not_awaited()
            assert not client._outbox.queue

    asyncio.run(run())


def test_slow_cleanup_cannot_confirm_a_channel_that_has_already_changed(tmp_path, monkeypatch):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            await client.refresh_channel_message(1)
            assert client.state(1).message_id is not None
            entered, release = asyncio.Event(), asyncio.Event()

            async def delay(channel, message):
                assert channel == 100
                entered.set()
                await release.wait()

            monkeypatch.setattr(client, "_remove_stale_message", delay)
            invocation = _make_interaction()
            home = _make_channel(200)
            home.mention = "The first choice"
            command = asyncio.create_task(bot.epiphyte_channel.callback(invocation, home))
            await asyncio.wait_for(entered.wait(), 5)
            try:
                await client.set_channel(1, 300)
            finally:
                release.set()
                await command
            assert client.state(1).channel_id == 300
            assert endpoint.send.await_count == 2
            _confirmed(client, endpoint.send.await_args.kwargs["file"])
            invocation.followup.send.assert_awaited_once()
            response = invocation.followup.send.await_args
            assert response.kwargs["ephemeral"] is True
            assert home.mention not in response.args[0]
            assert "changed again" in response.args[0]

    asyncio.run(run())


def test_unsaved_route_keeps_the_old_channel_and_its_retry(tmp_path, monkeypatch):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            await client._connect(1)
            store = client._guild_storage(1)
            client._backoff(1)
            retry = client._retries[1]
            old = client.state(1)

            def decline(*args):
                raise OSError("Unwritten route")

            monkeypatch.setattr(store, "route", decline)
            invocation, command = request(True)
            with pytest.raises(OSError, match="Unwritten route"):
                await command
            assert client._retries[1] == retry
            assert client.state(1) == old == client._storage.load_all()[1]
            invocation.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
            invocation.followup.send.assert_not_awaited()
            assert not client._outbox.queue
            endpoint.send.assert_not_awaited()

    asyncio.run(run())
