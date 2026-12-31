"""Two clicks may be in flight on the same ephemeral reply."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import discord
import pytest

import bot


def interaction():
    """Only component response methods are available to these views."""
    return SimpleNamespace(
        response=SimpleNamespace(defer=AsyncMock(), edit_message=AsyncMock()),
        user=SimpleNamespace(id=1),
    )


def pages(kind):
    """Both the first and last pages have a unique next action."""
    one, two = discord.Embed(title="Plant"), discord.Embed(title="Readings")
    if kind == "plant":
        view = bot.PlantSnapshotView(one, two, 1)
        return view, view.toggle.callback, view.toggle.callback, one, two
    view = bot.HelpView([one, two], 1)
    return view, view.next_page.callback, view.previous_page.callback, one, two


def ignored(click):
    """A duplicate is acknowledged, without starting another message edit."""
    click.response.defer.assert_awaited_once_with()
    click.response.edit_message.assert_not_called()


@pytest.mark.parametrize("kind", ["plant", "help"])
def test_one_turn_at_a_time_per_reply(kind):
    async def run():
        view, forward, back, first, second = pages(kind)
        initial, duplicate, opposite, later = (interaction() for _ in range(4))
        entered, release = asyncio.Event(), asyncio.Event()

        async def hold(**kwargs):
            entered.set()
            await release.wait()

        initial.response.edit_message.side_effect = hold
        first_turn = asyncio.create_task(forward(initial))
        await asyncio.wait_for(entered.wait(), 2)
        try:
            # One reader's slow reply cannot block a different snapshot.
            other, advance, _, _, page = pages(kind)
            click = interaction()
            await advance(click)
            click.response.edit_message.assert_awaited_once_with(embed=page, view=other)
            await asyncio.wait_for(forward(duplicate), 2)
            await asyncio.wait_for(back(opposite), 2)
            ignored(duplicate)
            ignored(opposite)
        finally:
            release.set()
            await first_turn
        initial.response.edit_message.assert_awaited_once_with(embed=second, view=view)
        if kind == "plant":
            assert view.embed is second and view.toggle.label == bot.PLANT_LABEL
        else:
            assert view.next_page.disabled and not view.previous_page.disabled
        await back(later)
        later.response.edit_message.assert_awaited_once_with(embed=first, view=view)

    asyncio.run(run())


def test_late_click_on_a_disabled_page_never_wraps_or_indexes_past_the_end():
    async def run():
        view, forward, back, first, _ = pages("help")
        too_early, too_late, returned = interaction(), interaction(), interaction()
        await back(too_early)
        ignored(too_early)
        assert view.previous_page.disabled and not view.next_page.disabled
        await forward(interaction())
        await forward(too_late)
        ignored(too_late)
        await back(returned)
        returned.response.edit_message.assert_awaited_once_with(embed=first, view=view)

    asyncio.run(run())


@pytest.mark.parametrize("kind", ["plant", "help"])
@pytest.mark.parametrize("failure", [OSError, asyncio.CancelledError])
def test_unsuccessful_turn_does_not_consume_the_local_page_or_block_a_retry(kind, failure):
    async def run():
        view, forward, _, first, second = pages(kind)
        broken, retry = interaction(), interaction()
        broken.response.edit_message.side_effect = failure
        with pytest.raises(failure):
            await forward(broken)
        if kind == "plant":
            assert view.embed is first and view.toggle.label == bot.READINGS_LABEL
        else:
            assert view.previous_page.disabled and not view.next_page.disabled
        await forward(retry)
        retry.response.edit_message.assert_awaited_once_with(embed=second, view=view)

    asyncio.run(run())


@pytest.mark.parametrize("kind", ["plant", "help"])
def test_retirement_follows_an_edit_already_submitted(kind):
    async def run():
        view, forward, back, _, _ = pages(kind)
        click = interaction()
        sent, release, retiring = asyncio.Event(), asyncio.Event(), asyncio.Event()
        order = []

        async def hold(**kwargs):
            sent.set()
            await release.wait()
            order.append("turn")

        async def final(**kwargs):
            assert all(button.disabled for button in view.children)
            order.append("expired")

        async def expire():
            retiring.set()
            await view.on_timeout()

        view.message = SimpleNamespace(edit=AsyncMock(side_effect=final))
        click.response.edit_message.side_effect = hold
        step = asyncio.create_task(forward(click))
        await asyncio.wait_for(sent.wait(), 2)
        expiry = asyncio.create_task(expire())
        await asyncio.wait_for(retiring.wait(), 2)
        release.set()
        await asyncio.gather(step, expiry)
        assert order == ["turn", "expired"]
        late = interaction()
        await back(late)
        ignored(late)
        assert all(button.disabled for button in view.children)
        view.message.edit.assert_awaited_once_with(view=view)

    asyncio.run(run())
