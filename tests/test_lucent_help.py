"""The plain reference describes the evidence the adapter can actually observe."""

import asyncio
import datetime
import re
from types import SimpleNamespace

from test_clearwater import Time, client_at, person

import bot
import structure


def test_the_annual_help_describes_its_real_entry_conditions(monkeypatch):
    def assert_text():
        page = bot.build_help_pages()[3].description
        assert f"up to {bot.RING_DISPLAY_TICKS} observed steps" in page
        assert f"at least {structure.RING_MIN_TICKS} observed steps" in page
        assert "UTC" in page and "average moisture" in page and "Silver" in page
        assert "where the server was alive" not in page

    assert_text()
    monkeypatch.setattr(bot, "RING_DISPLAY_TICKS", 19)
    monkeypatch.setattr(structure, "RING_MIN_TICKS", 421)
    assert_text()
    monkeypatch.setattr(bot, "RING_DISPLAY_TICKS", 1)
    monkeypatch.setattr(structure, "RING_MIN_TICKS", 1)
    assert bot.build_help_pages()[3].description.count("1 observed step ") == 1
    assert "1 observed step." in bot.build_help_pages()[3].description


def test_plain_pages_distinguish_what_survives_from_what_expires():
    pages = bot.build_help_pages()
    for page in pages:
        assert 0 < len(page.description) <= 4096
        assert not re.search(r"[.!?][A-Z]", page.description)
    assert "observed" in pages[0].description
    assert "ignores message text" in pages[1].description
    assert "one of them can be manufactured" not in pages[1].description
    assert "recent activity records still expire" in pages[4].description
    assert "resets **nothing**" not in pages[4].description


def test_the_typing_description_dates_the_signal_not_a_keypress(tmp_path, monkeypatch):
    async def run():
        clock = Time()
        client = client_at(tmp_path / "wind.db", clock, monkeypatch)
        try:
            assert await client.germinate_plant(1, 100, clock.wall)
            channel = SimpleNamespace(guild=SimpleNamespace(id=1))
            original = client._storage.load_all()
            # Neither keypresses nor text are part of this callback.
            await client.on_typing(channel, person(), datetime.datetime.fromtimestamp(0, datetime.UTC))
            assert client._typing == {1: clock.wall}
            assert client._wind(1, clock.wall + 90)
            assert not client._wind(1, clock.wall + 91)
            await client.on_disconnect()
            assert not client._typing
            assert client._storage.load_all() == original
        finally:
            await client.close()

    asyncio.run(run())
    page = bot.build_help_pages()[3].description
    assert "last typing signal" in page
    assert "last keystroke" not in page
