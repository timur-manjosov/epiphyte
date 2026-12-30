"""Observe the actual application on the far side of the lab adapter."""

from __future__ import annotations

import asyncio
import os
from contextlib import closing
from pathlib import Path

import pytest

import bot
import clearwater
import flow
import identity
import ledger
import storage
import structure as s
from lab import offline, transport


def _new(root: Path, clock: transport.Clock) -> tuple[Path, Path]:
    key = offline.key_file(root)
    path = root / "initial.db"
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, s.germinate(42), 0.6, clock.wall, 100, None))
    assert clearwater.upgrade(path, root / "original", key.read_bytes()) == (1, 0)
    return path, key


def test_confirmed_message_outlives_the_cache_and_the_process(tmp_path: Path) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        original = os.environ.get(identity.KEY_ENV)
        path, key = _new(tmp_path, clock)
        async with transport.session(path, key, clock, book) as client:
            assert not client._gif_enabled
            await transport.publish(client)
            book.confirm(client)
            assert book.calls["posts"] == book.calls["png"] == 1
            first = client._receipts[1]
            message = client._states[1].message_id
            assert client._cache.misses == 1 and message
            assert book.at(100).attachment.size > 2000
        async with transport.session(path, key, clock, book) as next_client:
            await transport.publish(next_client, verify=True)
            assert first == next_client._receipts[1]
            assert book.calls["fetches"] == 1
            assert not next_client._cache.misses and not book.calls["edits"]
            assert not next_client._cache.entries
            await next_client.reanchor_channel_message(1)
            assert next_client._states[1].message_id != message
            assert book.calls["posts"] == book.calls["png"] == 2 and book.calls["deletes"] == 1
            book.confirm(next_client)
            assert next_client._storage and next_client._states == next_client._storage.load_all()
        assert os.environ.get(identity.KEY_ENV) == original

    asyncio.run(run())


@pytest.mark.parametrize("cut", ["lost", "incomplete"])
def test_failed_response_does_not_count_as_a_confirmed_edit(tmp_path: Path, cut: str) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        path, key = _new(tmp_path, clock)
        async with transport.session(path, key, clock, book) as client:
            book.fault = cut
            await client.refresh_channel_message(1)
            assert book.calls["posts"] == 1
            marker = "creating" if cut == "lost" else "editing"
            assert client._receipts[1] == ledger.Receipt(marker)
            assert client._storage and client._receipts == client._storage.receipts()
            with pytest.raises(ValueError, match="confirmed"):
                book.confirm(client)
            await transport.publish(client, verify=True)
            assert not client._retries and book.calls["edits"] == 1 and book.calls["posts"] == 1
            book.confirm(client)
            before = client._states.copy()
            book.at(100).attachment.content = bytes(32)
            with pytest.raises(ValueError, match="confirmed"):
                book.confirm(client)
            assert client._states == before

    asyncio.run(run())


def test_each_hour_uses_all_sixty_real_pulses(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        path, key = _new(tmp_path, clock)
        async with transport.session(path, key, clock, book) as client:
            tick = client.metabolic_tick
            elapsed = []

            async def seen() -> None:
                await tick()
                c = client._states[1].clock
                assert c
                elapsed.append(c.elapsed)

            monkeypatch.setattr(client, "metabolic_tick", seen)
            await transport.publish(client)
            await transport.hour(client, clock)
            assert elapsed == list(range(60, 3601, 60))
            assert client._states[1].structure.step_count == 1
            assert client._storage and client._states == client._storage.load_all()
            book.confirm(client)
            receipt = client._receipts[1]
            assert receipt.image == flow.fingerprint(*client._drawing(client._states[1], clock.wall))
            assert not client._cache.pending
        assert bot.time is not clock

    asyncio.run(run())
