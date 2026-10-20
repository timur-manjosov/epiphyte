"""Tests for per-guild quarantine of stored plants that cannot be loaded.

The property that matters: one unreadable row must neither stop every other
guild from starting nor be overwritten by anything — not the tick, not a
watering, not ``/epiphyte-channel`` germinating a "new" plant over a guild that
only looks plant-less because its real plant could not be read.
"""

from __future__ import annotations

import asyncio
import sqlite3
import sys
import time
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

import bot
import storage
import structure
from test_persistence import _restore

#: The corrupt fixture's guilds, by the reason each one cannot be loaded.
HEALTHY = 2001
UNREADABLE = {
    2002: "JSONDecodeError",  # truncated JSON
    2003: "ValueError",  # a node that is its own parent
    2004: "ValueError",  # an unknown node state
    2005: "KeyError",  # no nodes at all
}


def _rows(path: str) -> dict[int, tuple]:
    """Every plant_state row, exactly as stored."""
    connection = sqlite3.connect(path)
    try:
        return {row[0]: row for row in connection.execute("SELECT * FROM plant_state")}
    finally:
        connection.close()


def _booted(tmp_path, monkeypatch) -> tuple[bot.EpiphyteClient, str, list[tuple]]:
    """A client that has loaded the corrupt fixture the way ``setup_hook`` does."""
    path = _restore("corrupt_guilds.sql", tmp_path)
    logged: list[tuple] = []
    monkeypatch.setattr(bot._log, "error", lambda *args, **kwargs: logged.append(args))
    client = bot.EpiphyteClient()
    client._open_storage(path)
    monkeypatch.setattr(bot, "client", client)
    return client, path, logged


def _close(client: bot.EpiphyteClient) -> None:
    for guild_storage in client._guild_storages.values():
        guild_storage.close()
    if client._storage is not None:
        client._storage.close()


def _interaction(guild_id: int) -> MagicMock:
    interaction = MagicMock()
    interaction.guild_id = guild_id
    interaction.user.id = 42
    interaction.permissions = discord.Permissions.all()
    interaction.response.send_message = AsyncMock()
    interaction.original_response = AsyncMock(return_value=MagicMock())
    return interaction


# --- storage --------------------------------------------------------------------------


def test_storage_sets_unreadable_guilds_aside_and_loads_the_rest(tmp_path) -> None:
    store = storage.Storage(_restore("corrupt_guilds.sql", tmp_path))
    try:
        states, unreadable = store.load_all_states()
    finally:
        store.close()
    assert set(states) == {HEALTHY}
    assert unreadable == UNREADABLE


def test_strict_load_refuses_rather_than_hide_an_unreadable_guild(tmp_path) -> None:
    store = storage.Storage(_restore("corrupt_guilds.sql", tmp_path))
    try:
        with pytest.raises(storage.UnreadableBodyError):
            store.load_all()
    finally:
        store.close()


@pytest.mark.parametrize(
    "text",
    ["", "[]", "null", '{"nodes": "x"}', '{"seed": 1, "step_count": 0, "nodes": []}'],
)
def test_decode_rejects_malformed_bodies_with_a_typed_error(text: str) -> None:
    with pytest.raises(storage.UnreadableBodyError):
        storage.decode_structure(text)


def test_validate_accepts_every_grown_body() -> None:
    seed = 99
    plant = structure.grow(structure.germinate(seed), structure.genome_from_seed(seed), 0.8, 120)
    structure.validate(plant)  # must not raise


# --- the bot ----------------------------------------------------------------------------


def test_startup_quarantines_unreadable_guilds_and_logs_ids_only(tmp_path, monkeypatch) -> None:
    client, _, logged = _booted(tmp_path, monkeypatch)
    try:
        assert set(client._states) == {HEALTHY}
        assert client._quarantined == UNREADABLE
        assert sorted(args[1] for args in logged) == sorted(UNREADABLE)
        for args in logged:
            assert all(not isinstance(value, str) or "{" not in value for value in args[1:])
    finally:
        _close(client)


def test_nothing_ever_writes_a_quarantined_row(tmp_path, monkeypatch) -> None:
    """Tick, watering, thread activity and both commands leave the row byte-identical."""
    client, path, _ = _booted(tmp_path, monkeypatch)
    before = _rows(path)
    channel = MagicMock()
    channel.id = 5555
    channel.mention = "<#5555>"
    try:
        client._text_channel = AsyncMock(return_value=None)  # type: ignore[method-assign]
        asyncio.run(client.metabolic_tick())
        message = MagicMock()
        message.guild.id = 2003
        message.author.id = 9_000_009
        asyncio.run(client.on_message(message))
        for guild_id in UNREADABLE:
            asyncio.run(bot.epiphyte_channel.callback(_interaction(guild_id), channel))  # type: ignore[call-arg]
            asyncio.run(bot.plant.callback(_interaction(guild_id)))  # type: ignore[call-arg]
            assert not asyncio.run(client.germinate_plant(guild_id, 5555, time.time()))
    finally:
        _close(client)
    after = _rows(path)
    for guild_id in UNREADABLE:
        assert after[guild_id] == before[guild_id]


@pytest.mark.parametrize("command", ["epiphyte_channel", "plant"])
def test_both_commands_refuse_with_the_quarantine_message(tmp_path, monkeypatch, command) -> None:
    client, _, _ = _booted(tmp_path, monkeypatch)
    interaction = _interaction(2002)
    try:
        callback = getattr(bot, command).callback
        if command == "epiphyte_channel":
            asyncio.run(callback(interaction, MagicMock()))
        else:
            asyncio.run(callback(interaction))
    finally:
        _close(client)
    interaction.response.send_message.assert_awaited_once_with(bot.QUARANTINE_MESSAGE, ephemeral=True)


def test_a_direct_write_for_a_quarantined_guild_is_refused(tmp_path, monkeypatch) -> None:
    client, _, _ = _booted(tmp_path, monkeypatch)
    try:
        state = storage.GuildState(2002, structure.germinate(1), 0.5, 0.0, 1, None)
        with pytest.raises(RuntimeError):
            asyncio.run(client._store(state))
        with pytest.raises(RuntimeError):
            asyncio.run(client._store_watering(state))
    finally:
        _close(client)


def test_the_healthy_guild_keeps_working(tmp_path, monkeypatch) -> None:
    client, path, _ = _booted(tmp_path, monkeypatch)
    now = time.time()
    try:
        asyncio.run(client.water_plant(HEALTHY, 9_000_001, now))
    finally:
        _close(client)
    reloaded = storage.Storage(path)
    try:
        states, _ = reloaded.load_all_states()
    finally:
        reloaded.close()
    assert states[HEALTHY].last_update == now
    assert states[HEALTHY].moisture >= 0.05


# --- the pre-deploy check script ------------------------------------------------------------


def test_check_script_names_exactly_the_guilds_the_bot_would_quarantine(tmp_path, capsys) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_states

    path = _restore("corrupt_guilds.sql", tmp_path)
    assert check_states.main([path]) == 1
    output = capsys.readouterr().out
    for guild_id in UNREADABLE:
        assert f"{guild_id}: QUARANTINE" in output
    assert f"{HEALTHY}: ok" in output
    assert check_states.main(["--anonymous", _restore("current_01ac108.sql", tmp_path)]) == 0
    assert "1001" not in capsys.readouterr().out


def test_check_script_handles_paths_with_uri_special_characters(tmp_path, capsys) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_states

    awkward = tmp_path / "q?mark #1"
    awkward.mkdir()
    copy = awkward / "copy.db"
    copy.write_bytes(Path(_restore("current_01ac108.sql", tmp_path)).read_bytes())
    assert check_states.main(["--anonymous", str(copy)]) == 0
    assert "4 plant(s) checked, 0 would be quarantined." in capsys.readouterr().out
