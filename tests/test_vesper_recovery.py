"""Faults at each boundary may lose the light, never the committed step."""

import asyncio
import sqlite3
import threading
from dataclasses import replace
from types import SimpleNamespace as NS
from unittest.mock import Mock

import discord
import pytest
from test_bot import _forbidden
from test_clearwater import archives, message, visible_guild
from test_vesper_capacity import until
from test_vesper_delivery import drained, record, reopen, window

import bot
import flow
import ledger
import vesper
from test_persistence import prime
from vesper import media


def confirm_png(client, clock, dest):
    receipt = client._receipts[1]
    assert receipt.status == "sent" and receipt == client._storage.receipts()[1]
    assert receipt.image == flow.fingerprint(*client._drawing(client.state(1), clock.wall))
    assert dest.remote.attachments[0].filename == "plant.png"
    assert not client._openings and client._return_timer is None
    assert client.state(1) == client._storage.load_all()[1]


async def resume(client):
    await client.on_disconnect()
    client._connection._guilds = {1: visible_guild()}
    await client.on_resumed()
    await drained(client)


@pytest.mark.parametrize("cut", ["queued", "reanchor", "return", "delivered"])
def test_cancel_after_display_cannot_lose_the_only_request_for_a_still(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert dest.names == ["plant.gif"]
            original_event = record(client)
            interrupted = asyncio.Event()

            async def block_once():
                interrupted.set()
                await asyncio.Future()

            async def channel(number):
                if cut == "reanchor" and not interrupted.is_set():
                    # The private caller has taken the display window but
                    # hasn't touched the old message or obtained a channel.
                    await block_once()
                return dest.channel

            async def edit(**kwargs):
                if not interrupted.is_set() and cut == "return":
                    await block_once()
                return await dest.receive(**kwargs)

            route = client._route

            async def store(state, receipt):
                await route(state, receipt)
                if receipt.status == "sent" and cut == "delivered" and not interrupted.is_set():
                    await block_once()

            monkeypatch.setattr(client, "_text_channel", channel)
            monkeypatch.setattr(client, "_route", store)
            dest.edit.side_effect = edit
            if cut == "reanchor":
                task = asyncio.create_task(client.reanchor_channel_message(1))
            else:
                clock.add(vesper.DISPLAY)
                client._expire_openings()
                (task,) = client._outbox.tasks
            if cut != "queued":
                await asyncio.wait_for(interrupted.wait(), 10)
            assert not client._openings and not client._return_timer
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            await drained(client)
            assert dest.names == ["plant.gif", "plant.png"]
            assert not dest.channel.send.called and not client._retries
            confirm_png(client, clock, dest)
            assert record(client) == original_event

    asyncio.run(run())


@pytest.mark.parametrize("cut", ["boundary", "water", "refresh"])
def test_failed_optical_evidence_cannot_drop_an_input_or_block_a_still(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            if cut != "boundary":
                await client.advance_life(1, clock.wall)
                await drained(client)
                assert dest.names == ["plant.gif"]
                clock.add(1)
            broken = Mock(side_effect=RuntimeError("optional evidence unavailable"))
            monkeypatch.setattr(vesper, "visible", broken)
            if cut == "refresh":
                await client.refresh_channel_message(1)
            else:
                await client.on_message(message())
                assert client.state(1).moisture == 1 and client._windows
            await drained(client)
            broken.assert_called_once()
            assert dest.names == (["plant.png"] if cut == "boundary" else ["plant.gif", "plant.png"])
            assert client.state(1).clock.ticks == client.state(1).structure.step_count == 1
            confirm_png(client, clock, dest)

    asyncio.run(run())


@pytest.mark.parametrize(
    "reply",
    ["signed", "proxy", "different", "missing", "text", "author", "footer", "fields", "colour", "extra"],
)
def test_only_the_edited_panel_and_its_own_attachment_can_confirm_a_display(tmp_path, monkeypatch, reply):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):

            async def echo(**kwargs):
                posted = await dest.receive(**kwargs)
                item = posted.attachments[0]
                if item.filename != "plant.gif":
                    return posted
                panel = posted.embeds[0]
                if reply == "signed":
                    data = panel.to_dict()
                    data["image"].update(
                        url=item.url.split("?")[0] + "?signature=two",
                        proxy_url=item.proxy_url,
                        width=480,
                        height=600,
                    )
                    posted.embeds = [discord.Embed.from_dict(data)]
                elif reply == "proxy":
                    panel.set_image(url=item.proxy_url)
                elif reply == "different":
                    panel.set_image(url="https://example.invalid/attachments/old/plant.gif")
                elif reply == "missing":
                    posted.embeds.clear()
                elif reply == "text":
                    panel.description = "A stale reading."
                elif reply == "footer":
                    panel.set_footer(text="A different generation")
                elif reply == "fields":
                    panel.add_field(name="Extra", value="Outdated")
                elif reply == "colour":
                    panel.colour = 0
                elif reply == "extra":
                    posted.embeds.append(panel)
                elif reply == "author":
                    return NS(id=posted.id, embeds=[panel], author=NS(id=88), attachments=[item])
                return posted

            dest.edit.side_effect = echo
            await client.advance_life(1, clock.wall)
            await drained(client)
            if reply in ("signed", "proxy"):
                assert dest.names == ["plant.gif"]
                assert client._openings[1].moment.displayed(clock.mono)
                clock.add(vesper.DISPLAY)
                client._expire_openings()
                await drained(client)
            assert dest.names == ["plant.gif", "plant.png"]
            confirm_png(client, clock, dest)
            assert not dest.channel.send.called and not client._retries

    asyncio.run(run())


@pytest.mark.parametrize(
    "cut", ["encoder", "size", "timeout", "lost", "mismatch", "intent", "ack", "not_found"]
)
def test_failed_optional_edit_yields_to_one_safe_static_attempt(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            store = client._guild_storage(1)
            attempts = []
            route = store.route
            original = bot._animate

            def clip(*args):
                attempts.append("gif")
                if cut == "encoder":
                    raise RuntimeError("no encoder")
                return original(*args)

            def write(state, receipt):
                marker = "editing" if cut == "intent" else "sent"
                if cut in ("intent", "ack") and receipt.status == marker and "rejected" not in attempts:
                    attempts.append("rejected")
                    raise sqlite3.OperationalError("transient")
                route(state, receipt)

            async def fail(**kwargs):
                upload = kwargs["attachments"][0]
                if upload.filename == "plant.gif":
                    attempts.append("edit")
                    assert client._storage.receipts()[1].status == "editing"
                    if cut == "timeout":
                        raise TimeoutError
                    if cut == "not_found":
                        raise discord.NotFound(NS(status=404, reason="gone"), "gone")
                    posted = await dest.receive(**kwargs)
                    if cut == "lost":
                        raise OSError("no reply")
                    if cut == "mismatch":
                        posted.attachments[0].content_type = "image/png"
                    return posted
                return await dest.receive(**kwargs)

            dest.edit.side_effect = fail
            monkeypatch.setattr(bot, "_animate", clip)
            monkeypatch.setattr(store, "route", write)
            if cut == "size":
                monkeypatch.setattr(media, "MAX_BYTES", 1)
            await client.advance_life(1, clock.wall)
            saves = archives(path)
            await drained(client)
            assert attempts.count("gif") == 1
            assert attempts.count("edit") == int(cut not in ("encoder", "size", "intent"))
            assert not client._retries and not client._openings and not client._return_timer
            if cut == "not_found":
                assert not dest.names
                dest.channel.send.assert_awaited_once()
                assert dest.channel.send.call_args.kwargs["file"].filename == "plant.png"
            else:
                dest.channel.send.assert_not_awaited()
                expected = ["plant.gif"] if cut in ("lost", "mismatch", "ack") else []
                assert dest.names == [*expected, "plant.png"]
                confirm_png(client, clock, dest)
            before = list(attempts)
            await client.refresh_channel_message(1)
            assert attempts == before and not client._openings
            assert client.state(1).structure.step_count == 1 and saves == archives(path)

    asyncio.run(run())


@pytest.mark.parametrize("cut", ["permission", "missing_channel", "lost", "delivery"])
def test_backoff_after_failed_repair_then_permission_or_monotone_retry(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            if cut == "delivery":
                dest.edit.side_effect = _forbidden()
            await client.advance_life(1, clock.wall)
            await drained(client)
            saved = archives(path)
            if cut != "delivery":
                assert dest.names == ["plant.gif"]
                if cut == "missing_channel":
                    client._text_channel.return_value = None
                else:
                    dest.edit.side_effect = _forbidden() if cut == "permission" else OSError("lost")
                clock.add(20)
                client._expire_openings()
                await drained(client)
            assert not client._openings
            assert client._retries[1] == (clock.mono + 900, 1)
            assert client._receipts[1].status == ("editing" if cut == "lost" else "failed")
            assert (client.state(1).channel_unreachable_since is None) is (cut == "lost")
            client._text_channel.return_value = dest.channel
            dest.edit.side_effect = dest.receive
            prior = dest.edit.await_count
            client._request(1)
            client._retry_due()
            await drained(client)
            assert dest.edit.await_count == prior
            if cut == "lost":
                clock.add(900)
                client._retry_due()
            else:
                await client.on_guild_channel_update(None, NS(id=100, guild=visible_guild()))
            await drained(client)
            confirm_png(client, clock, dest)
            assert dest.names == (["plant.png"] if cut == "delivery" else ["plant.gif", "plant.png"])
            assert not client._retries and client.state(1).channel_unreachable_since is None
            assert saved == archives(path) and not dest.channel.send.await_count

    asyncio.run(run())


@pytest.mark.parametrize(
    "cut", ["before", "missed", "render", "sent", "restoring", "restored", "between_pulses", "disconnect"]
)
def test_restart_or_resume_recovers_the_actual_message_without_replaying(tmp_path, monkeypatch, cut):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            began, finish = threading.Event(), threading.Event()
            blocked = asyncio.Event()
            normal = bot._animate

            def held(*args):
                began.set()
                assert finish.wait(10)
                return normal(*args)

            async def restore(**kwargs):
                blocked.set()
                await asyncio.Future()

            if cut == "render":
                monkeypatch.setattr(bot, "_animate", held)
            elif cut == "missed":
                monkeypatch.setattr(bot, "_animate", lambda *_: None)
            try:
                if cut != "before":
                    await client.advance_life(1, clock.wall)
                    if cut == "render":
                        await until(began.is_set)
                    else:
                        await drained(client)
                    if cut in ("restored", "restoring", "between_pulses"):
                        if cut == "restoring":
                            dest.edit.side_effect = restore
                        clock.add(20)
                        if cut == "restored":
                            await client.advance_life(1, clock.wall)
                        earlier = client._drawing(client.state(1), clock.wall)
                        client._expire_openings()
                        if cut == "restoring":
                            await asyncio.wait_for(blocked.wait(), 5)
                            assert client._storage.receipts()[1].status == "editing"
                        else:
                            await drained(client)
                saved, history = record(client), archives(path)
                known = client._receipts[1]
                if cut == "disconnect":
                    await client.on_disconnect()
                    retry = client
                else:
                    await client.close()
                    retry = reopen(path, dest)
                assert not client._openings and client._return_timer is None
                assert not retry._openings and retry._receipts[1] == known
                if cut == "render":
                    assert client._cache.animating and client._cache.closed
                dest.edit.side_effect = dest.receive
                forbidden = Mock(side_effect=AssertionError("journal replay"))
                monkeypatch.setattr(bot, "_animate", forbidden)
                try:
                    await resume(retry)
                    await resume(retry)
                    forbidden.assert_not_called()
                    assert saved == record(retry) and history == archives(path)
                    if cut == "before":
                        # The last edit predates the 3,599 observed seconds.
                        assert retry.state(1).clock.elapsed == 3599
                        assert dest.names == ["plant.png"]
                        confirm_png(retry, clock, dest)
                        monkeypatch.setattr(bot, "_animate", normal)
                        prime(retry, 1, clock.wall)
                        await retry.advance_life(1, clock.wall)
                        await drained(retry)
                        assert dest.names == ["plant.png", "plant.gif"]
                    else:
                        confirm_png(retry, clock, dest)
                        expected = (
                            ["plant.png"] if cut in ("render", "missed") else ["plant.gif", "plant.png"]
                        )
                        if cut in ("restored", "between_pulses"):
                            # Reconnect retains only checkpointed time. The
                            # unrecorded tail can legitimately change a PNG.
                            latest = retry._drawing(retry.state(1), clock.wall)
                            assert (earlier.water == latest.water) is (cut == "restored")
                            assert dest.seen[1].fp.getvalue() == flow.paint(*earlier)
                            assert dest.seen[-1].fp.getvalue() == flow.paint(*latest)
                            if cut == "between_pulses":
                                assert dest.seen[1].fp.getvalue() != dest.seen[-1].fp.getvalue()
                                expected.append("plant.png")
                        assert dest.names == expected
                        assert retry.state(1).clock.ticks == 1 and not dest.channel.send.await_count
                finally:
                    await retry.close()
            finally:
                finish.set()
                if cut == "render":
                    await until(lambda: not client._cache.animating)
                    assert dest.names == ["plant.png"]

    asyncio.run(run())


@pytest.mark.parametrize("reason", ["missing", "unknown", "backoff", "too_old", "aborted", "no_target"])
def test_no_trusted_target_or_aborted_input_handoff_stays_static(tmp_path, monkeypatch, reason):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            forbidden = Mock(side_effect=AssertionError("no permission"))
            monkeypatch.setattr(bot, "_animate", forbidden)
            state = client.state(1)
            if reason == "missing":
                await client._route(replace(state, message_id=None), ledger.Receipt("missing"))
            if reason == "unknown":
                await client._route(replace(state, message_id=None), ledger.Receipt("creating"))

                async def empty(**kwargs):
                    if False:
                        yield

                dest.channel.history = empty
            if reason == "no_target":
                await client._route(
                    replace(state, channel_id=None, message_id=None), ledger.Receipt("missing")
                )
            if reason == "backoff":
                client._backoff(1)
            if reason == "too_old":
                prior = replace(client._receipts[1], confirmed=clock.wall - flow.VERIFY_INTERVAL)
                await client._route(state, prior)
            if reason == "aborted":

                async def cancel(*args):
                    raise asyncio.CancelledError

                monkeypatch.setattr(client, "_commit_input", cancel)
                with pytest.raises(asyncio.CancelledError):
                    await client.on_message(message())
            else:
                await client.advance_life(1, clock.wall)
            await drained(client)
            assert client._storage.load_all()[1].clock.ticks == 1
            assert len(archives(path)[1]) == 2 and not client._openings
            forbidden.assert_not_called()
            assert dest.channel.send.await_count == int(reason == "missing")
            if reason == "unknown":
                assert client._receipts[1].status == "creating"
            if reason == "too_old":
                dest.channel.fetch_message.assert_awaited_once()
            assert dest.names == (["plant.png"] if reason in ("aborted", "too_old") else [])

    asyncio.run(run())


@pytest.mark.parametrize("reason", ["member_gone", "no_files", "lost_after_preflight"])
def test_known_loss_of_permissions_never_starts_an_animation_upload(tmp_path, monkeypatch, reason):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, _):
            dest.channel.guild.me = None if reason == "member_gone" else NS(id=99)
            permissions = discord.Permissions.all()
            permissions.attach_files = reason != "no_files"
            dest.channel.permissions_for.return_value = permissions
            store = client._guild_storage(1)
            route = store.route

            def write(state, receipt):
                route(state, receipt)
                if reason == "lost_after_preflight" and receipt.status == "editing":
                    permissions.embed_links = False

            monkeypatch.setattr(store, "route", write)
            dest.edit.side_effect = _forbidden()
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert [call.kwargs["attachments"][0].filename for call in dest.edit.await_args_list] == [
                "plant.png"
            ]
            assert client._receipts[1].status == "failed"
            assert client.state(1).structure.step_count == 1
            assert not client._openings and 1 in client._retries

    asyncio.run(run())


@pytest.mark.parametrize("release", [None, "0", "true", "1 "])
def test_gif_requires_release_at_startup_and_misses_are_final(tmp_path, monkeypatch, release):
    async def run():
        async with window(tmp_path, monkeypatch, release=release) as (client, clock, dest, path):
            monkeypatch.setenv("EPIPHYTE_VESPER_GIF", "1")
            animate = Mock(wraps=bot._animate)
            monkeypatch.setattr(bot, "_animate", animate)
            await client.advance_life(1, clock.wall)
            await drained(client)
            animate.assert_not_called()
            confirm_png(client, clock, dest)
            before = record(client)
            assert client.state(1).structure.step_count == 1
            assert "first_growth" in {row[3] for row in before["life_event"]}
            await client.close()
            restarted = reopen(path, dest)
            try:
                await restarted.advance_life(1, clock.wall)
                await restarted.refresh_channel_message(1)
                await drained(restarted)
                animate.assert_not_called()
                assert record(restarted) == before
                assert dest.names == ["plant.png"]
                confirm_png(restarted, clock, dest)
            finally:
                await restarted.close()

    asyncio.run(run())


def test_disabled_process_can_repair_a_previous_gif(tmp_path, monkeypatch):
    async def run():
        async with window(tmp_path, monkeypatch) as (client, clock, dest, path):
            monkeypatch.delenv("EPIPHYTE_VESPER_GIF")
            await client.advance_life(1, clock.wall)
            await drained(client)
            assert dest.names == ["plant.gif"]
            before = record(client)
            await client.close()
            restarted = reopen(path, dest)
            try:
                restarted._request(1, reconcile=True)
                await drained(restarted)
                assert dest.names == ["plant.gif", "plant.png"]
                assert record(restarted) == before
                confirm_png(restarted, clock, dest)
            finally:
                await restarted.close()

    asyncio.run(run())
