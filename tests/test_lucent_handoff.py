"""The last point where the local writer still owns an unsent request."""

import asyncio
import hashlib
import threading
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from test_bot import _make_channel, _make_interaction
from test_clearwater import Time, client_at, message, visible_guild
from test_clearwater_flow import channel

import bot
import flow
import ledger


@asynccontextmanager
async def _fixture(tmp_path, monkeypatch, *, existing=True):
    clock = Time()
    client = client_at(tmp_path / "handoff.db", clock, monkeypatch)
    del client.refresh_channel_message
    endpoint = channel()
    client._text_channel = AsyncMock(return_value=endpoint)
    client._connection.user = SimpleNamespace(id=99)
    client._connection._guilds[1] = visible_guild()
    monkeypatch.setattr(flow, "paint", lambda plant, water, *args: water.hex().encode())
    try:
        if existing:
            assert await client.germinate_plant(1, 100, clock.wall)
        yield client, endpoint
    finally:
        await client.close()


def _confirmed(client, attachment):
    state = client.state(1)
    assert state == client._storage.load_all()[1]
    expected = state.moisture.hex().encode()
    assert attachment.fp.getvalue() == expected
    receipt = client._receipts[1]
    assert receipt == client._storage.receipts()[1]
    assert receipt.status == "sent" and receipt.content == hashlib.sha256(expected).digest()
    assert not client._retries and not client._dirty


def test_cancelled_public_descriptions_cannot_fill_the_executor(tmp_path, monkeypatch):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            loop = asyncio.get_running_loop()
            started = asyncio.Queue()
            resolved, leave = asyncio.Event(), threading.Event()
            describe, submit = bot._describe, loop.run_in_executor
            submitted = 0

            def hold(reading):
                loop.call_soon_threadsafe(started.put_nowait, True)
                assert leave.wait(20)
                return describe(reading)

            def count(executor, fn, *args):
                nonlocal submitted
                submitted += 1
                return submit(executor, fn, *args)

            async def ready(channel):
                resolved.set()
                return endpoint

            monkeypatch.setattr(bot, "_describe", hold)
            monkeypatch.setattr(loop, "run_in_executor", count)
            monkeypatch.setattr(client, "_text_channel", ready)
            # Private viewers already own their eight independent places.
            for _ in range(flow.PENDING):
                await client._descriptions.acquire()
            final = None
            try:
                for _ in range(flow.DELIVERIES):
                    request = asyncio.create_task(client.refresh_channel_message(1))
                    await asyncio.wait_for(started.get(), 5)
                    request.cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await request
                assert submitted == flow.DELIVERIES
                resolved.clear()
                final = asyncio.create_task(client.refresh_channel_message(1))
                # The lane is available. The next reader must yield before
                # submitting, even though its predecessors no longer wait.
                await asyncio.wait_for(resolved.wait(), 5)
                endpoint.send.assert_not_awaited()
                assert submitted == flow.DELIVERIES
            finally:
                leave.set()
                for _ in range(flow.PENDING):
                    client._descriptions.release()
                if final:
                    await asyncio.wait_for(final, 5)
            endpoint.send.assert_awaited_once()
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


@pytest.mark.parametrize("existing", [False, True])
def test_binding_confirmation_crosses_a_disconnect_before_direct_refresh(tmp_path, monkeypatch, existing):
    async def run():
        async with _fixture(tmp_path, monkeypatch, existing=existing) as (client, endpoint):
            monkeypatch.setattr(bot, "client", client)
            interaction = _make_interaction()
            home = _make_channel(200)
            confirmed = []

            async def accepted(*args, **kwargs):
                assert client.state(1).channel_id == 200 and client.state(1).message_id is None
                assert client._storage.load_all()[1] == client.state(1)
                confirmed.append(client.state(1))
                await client.on_disconnect()

            if existing:
                interaction.followup.send.side_effect = accepted
                await bot.epiphyte_channel.callback(interaction, home)
                interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
            else:
                view = bot.ConfirmGerminationView(1, home, interaction.user.id)
                interaction.edit_original_response.side_effect = accepted
                await view.confirm.callback(interaction)
                interaction.response.defer.assert_awaited_once_with()
            assert len(confirmed) == 1
            assert 1 not in client._boundaries
            endpoint.send.assert_not_awaited()
            assert not client._cache.misses
            assert client._storage.receipts().get(1) in (None, ledger.Receipt("missing"))
            await client.on_resumed()
            await asyncio.wait_for(client._outbox.join(), 5)
            assert client.state(1).clock == confirmed[0].clock
            assert client.state(1).structure is confirmed[0].structure
            endpoint.send.assert_awaited_once()
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


@pytest.mark.parametrize("intent", ("creating", "editing"))
def test_a_water_commit_while_waiting_to_write_intent_invalidates_the_frame(tmp_path, monkeypatch, intent):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            if intent == "editing":
                await client.refresh_channel_message(1)
                await client.on_message(message(1))
            entered, release = asyncio.Event(), asyncio.Event()
            route = client._route

            async def waiting(state, receipt):
                if receipt.status == intent and not entered.is_set():
                    entered.set()
                    await release.wait()
                await route(state, receipt)

            monkeypatch.setattr(client, "_route", waiting)
            client._request(1)
            await asyncio.wait_for(entered.wait(), 5)
            await client.on_message(message(2))
            release.set()
            await asyncio.wait_for(client._outbox.join(), 5)
            edit = endpoint.get_partial_message.return_value.edit
            assert endpoint.send.await_count == 1
            if intent == "editing":
                assert edit.await_count == 1
                (upload,) = edit.await_args.kwargs["attachments"]
            else:
                edit.assert_not_awaited()
                upload = endpoint.send.await_args.kwargs["file"]
            _confirmed(client, upload)

    asyncio.run(run())


@pytest.mark.parametrize("cut", ("queued", "lane", "render", "creating"))
def test_pause_revokes_unsent_work_and_ready_repairs_once(tmp_path, monkeypatch, cut):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            entered, release = asyncio.Event(), asyncio.Event()
            render, route = client._render_bytes, client._route

            async def wait():
                entered.set()
                await release.wait()

            async def paint(*args, **kwargs):
                png = await render(*args, **kwargs)
                if cut == "render":
                    await wait()
                return png

            async def store(state, receipt):
                await route(state, receipt)
                if cut == receipt.status:
                    await wait()

            monkeypatch.setattr(client, "_render_bytes", paint)
            monkeypatch.setattr(client, "_route", store)
            lane = asyncio.Lock()

            class Held:
                async def __aenter__(self):
                    if cut == "lane":
                        await wait()
                    await lane.acquire()

                async def __aexit__(self, *_):
                    lane.release()

            monkeypatch.setattr(client, "_lane", lambda _: Held())
            client._request(1)
            if cut != "queued":
                await asyncio.wait_for(entered.wait(), 5)
            await client.on_disconnect()
            release.set()
            await asyncio.wait_for(client._outbox.join(), 5)
            endpoint.send.assert_not_awaited()
            assert client._storage.receipts().get(1) in (None, ledger.Receipt("missing"))
            saved = client.state(1)
            await client.on_resumed()
            await asyncio.wait_for(client._outbox.join(), 5)
            assert client.state(1).structure is saved.structure
            assert client.state(1).clock == saved.clock
            assert endpoint.send.await_count == 1
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


def test_cancel_after_durable_create_intent_before_post_is_unambiguous(tmp_path, monkeypatch):
    async def run():
        async with _fixture(tmp_path, monkeypatch) as (client, endpoint):
            loop = asyncio.get_running_loop()
            entered, release = asyncio.Event(), threading.Event()
            store = client._guild_storage(1)
            route = store.route

            def blocked(state, receipt):
                route(state, receipt)
                if receipt.status == "creating":
                    loop.call_soon_threadsafe(entered.set)
                    assert release.wait(5)

            monkeypatch.setattr(store, "route", blocked)
            task = asyncio.create_task(client.refresh_channel_message(1))
            try:
                await asyncio.wait_for(entered.wait(), 5)
                assert client._storage.receipts()[1] == ledger.Receipt("creating")
                task.cancel()
            finally:
                release.set()
            with pytest.raises(asyncio.CancelledError):
                await task
            endpoint.send.assert_not_awaited()
            assert client._storage.receipts()[1] == client._receipts[1] == ledger.Receipt("missing")
            await client.refresh_channel_message(1)
            assert endpoint.send.await_count == 1
            _confirmed(client, endpoint.send.await_args.kwargs["file"])

    asyncio.run(run())


@pytest.mark.parametrize("resume_during_step", (True, False))
def test_ready_may_reconcile_before_the_last_observed_hour_commits(tmp_path, monkeypatch, resume_during_step):
    """The hour remains real. Only its eventual current static portrait can be sent."""
    from test_vesper_delivery import drained, window

    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            entered, release = asyncio.Event(), asyncio.Event()
            tick = client._store_tick

            async def waiting(*args):
                entered.set()
                await release.wait()
                return await tick(*args)

            client._connection._guilds[1] = visible_guild()
            monkeypatch.setattr(client, "_store_tick", waiting)
            task = asyncio.create_task(client.advance_life(1, clock.wall))
            await asyncio.wait_for(entered.wait(), 5)
            await client.on_disconnect()
            if resume_during_step:
                await client.on_resumed()
                await drained(client)
            assert client.state(1).structure.step_count == 0
            assert "plant.gif" not in dest.names
            dest.seen.clear()
            release.set()
            await task
            await drained(client)
            if not resume_during_step:
                assert not dest.seen
                await client.on_resumed()
                await drained(client)
            state = client.state(1)
            assert state.structure.step_count == state.clock.ticks == 1
            assert state == client._storage.load_all()[1]
            assert dest.names == ["plant.png"]
            assert not client._openings
            assert flow.paint(*client._drawing(state, clock.wall)) == dest.seen[0].fp.getvalue()

    asyncio.run(run())
