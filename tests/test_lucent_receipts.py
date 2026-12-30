"""Distinguish semantic keys, verified content, panel and attachment text."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from pathlib import Path

import pytest

import bot
import flow
import presentation
import structure as s
from lab import receipts, transport


def test_a_panel_can_move_without_the_attachment_but_the_alt_cannot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        path, key = receipts.prepare(tmp_path, [(s.germinate(42), 0.6)], clock)
        async with transport.session(path, key, clock, book) as client:
            await transport.publish(client)
            old = receipts.views(client, book, clock)
            client._cache = flow.RenderCache()
            face, alt = bot.build_plant_embed, presentation.alt_text

            def changed(*args):
                panel = face(*args)
                panel.title = "Fixture"
                return panel

            calls = book.calls.copy()
            monkeypatch.setattr(bot, "build_plant_embed", changed)
            await transport.publish(client, verify=True)
            after = receipts.views(client, book, clock)
            receipts.account(old, after, book.calls - calls, client._cache.misses)
            assert not client._cache.entries
            assert old[0].panel != after[0].panel and old[0].content == after[0].content
            assert book.calls["retained"] == 1

            calls = book.calls.copy()
            monkeypatch.setattr(presentation, "alt_text", lambda *args: alt(*args) + " Fixture.")
            await transport.publish(client, verify=True)
            fresh = receipts.views(client, book, clock)
            receipts.account(after, fresh, book.calls - calls, client._cache.misses)
            assert after[0].content == fresh[0].content and after[0].alt != fresh[0].alt
            assert book.calls["png"] == 2 and book.calls["retained"] == 1
            with pytest.raises(ValueError):
                receipts.account(old, after, book.calls - calls, 0)
            with pytest.raises(ValueError):
                receipts.account(after, fresh, book.calls - calls, 0)
            with pytest.raises(ValueError):
                receipts.account(after, [replace(fresh[0], body="changed")], book.calls - calls, 1)
            assert await receipts.stable(client, book, verify=True) == 3

    asyncio.run(run())


def test_lost_and_replaced_attachments_are_detected_by_the_fixture_round_trip(tmp_path: Path) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        path, key = receipts.prepare(tmp_path, [(s.germinate(42), 0.5)], clock)
        async with transport.session(path, key, clock, book) as client:
            await transport.publish(client)
            packet = receipts.record_remote(client, book)
            restored = receipts.restore_remote(client, packet)
            restored.confirm(client)
            assert restored.at(1001).panel.to_dict() == book.at(1001).panel.to_dict()
            with pytest.raises(ValueError):
                receipts.restore_remote(client, [])
            with pytest.raises(ValueError):
                receipts.restore_remote(client, [dict(packet[0], size=0)])

    asyncio.run(run())


def test_repeated_delivery_detects_even_a_warm_unnecessary_cache_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def run() -> None:
        clock, book = transport.Clock(), transport.Messages()
        path, key = receipts.prepare(tmp_path, [(s.germinate(42), 0.6)], clock)
        async with transport.session(path, key, clock, book) as client:
            await transport.publish(client)
            original = client.refresh_channel_message

            async def extra(guild):
                await client._render_bytes(*client._drawing(client._states[guild], clock.wall))
                await original(guild)

            monkeypatch.setattr(client, "refresh_channel_message", extra)
            with pytest.raises(ValueError, match="redundant"):
                await receipts.stable(client, book)

    asyncio.run(run())


def test_annual_delivery_fixture_matches_the_database_fold_without_loading_the_tree_per_hour(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from contextlib import closing

    import storage

    body = s.grow(s.germinate(42), s.genome_from_seed(42), 0.7, s.RING_MIN_TICKS + 1)
    count, load = 0, storage.decode_structure

    def counted(raw):
        nonlocal count
        count += 1
        return load(raw)

    clock = transport.Clock()
    monkeypatch.setattr(storage, "decode_structure", counted)
    path, key = receipts.prepare(tmp_path, [(body, 0.7)], clock, annual=1)
    assert count < s.RING_MIN_TICKS
    with closing(storage.Storage(str(path))) as store:
        states, blocked = store.start(key.read_bytes())
        assert not blocked and states[1].structure == body
        records = store.load_all_yearly_rings()[1]
        assert records[2027] == s.YearRecord(2027, 1, 0.7, 0)
        # Compare with the production addition in SQLite, including rounding.
        with store._connection:
            for _ in range(s.RING_MIN_TICKS):
                store._add_year_tick(1, 2025, 0.7, 0)
        expected = store.load_all_yearly_rings()[1][2025]
        assert records[2026] == replace(expected, year=2026)
