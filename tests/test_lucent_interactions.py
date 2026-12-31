"""A scheduled callback has to answer in full and with both faces of one snapshot."""

import asyncio
import time
from dataclasses import replace
from unittest.mock import patch

import pytest

import bot
import observation
import storage
import structure as s
from lab import interactions, transport, windows
from lab.trace import Edge, Phase


def test_response_has_four_local_boundaries_and_an_ordered_reading_on_the_worker():
    async def run():
        clock = transport.Clock()
        client = bot.EpiphyteClient()
        state = storage.GuildState(
            1, s.germinate(42), 0.6, clock.wall, 100, 55, clock=observation.Clock(clock.wall)
        )
        client._states[1] = state
        drawing = client._drawing(state, clock.wall)
        png = await client._render_bytes(*drawing)
        try:
            with patch.object(bot, "time", clock), patch.object(bot, "client", client):
                for observed in (False, True):
                    with windows.record(observed) as trace:
                        start = time.perf_counter_ns()
                        results = await asyncio.gather(*interactions.schedule(1, start, 8, trace))
                    data = interactions.verify(results, 8, drawing, png)
                    assert data["answers"] == 8
                    assert [p.due - start for p in results] == [i * 12_500_000 for i in range(8)]
                    for answer in results:
                        assert answer.due <= answer.entered <= answer.ack <= answer.confirmed <= answer.done
                    assert data["scheduled_ms"] == [(p.ack - p.due) / 1e6 for p in results]
                    assert data["callback_ms"] == [(p.ack - p.entered) / 1e6 for p in results]
                    assert data["done_ms"] == [(p.done - p.due) / 1e6 for p in results]
                    if trace:
                        for group in range(1, 9):
                            marks = [r for r in trace.rows() if r.group == group]
                            starts = [r.phase for r in marks if r.edge in (Edge.BEGIN, Edge.POINT)]
                            order = [
                                Phase.INTERACTION,
                                Phase.DEFER,
                                Phase.SNAPSHOT,
                                Phase.READING,
                                Phase.KEY,
                                Phase.MEDIA,
                                Phase.REPLY,
                            ]
                            assert [p for p in starts if p in order] == order
                            assert all(m.lane != 0 for m in marks if m.phase in (Phase.KEY, Phase.READING))
                            first = next(m for m in marks if m.phase == Phase.INTERACTION)
                            assert first.ns >= first.due > 0
                    assert client.state(1) is state and (client._cache.hits, client._cache.misses) == (
                        8 * (1 + observed),
                        1,
                    )

            for changes in [
                dict(png=png[:-1]),
                dict(alt=""),
                dict(front=results[0].back),
                dict(back=results[0].front),
                dict(ack=results[0].entered - 1),
                dict(done=results[0].confirmed - 1),
            ]:
                altered = [replace(results[0], **changes), *results[1:]]
                with pytest.raises(ValueError):
                    interactions.verify(altered, 8, drawing, png)
            for batch in (results[1:], [results[1], *results[1:]], results[::-1]):
                with pytest.raises(ValueError):
                    interactions.verify(batch, 8, drawing, png)
            with pytest.raises(ValueError):
                interactions.verify(results, 8, drawing._replace(water=0.1), png)
        finally:
            await client.close()

    asyncio.run(run())


def test_unanswered_callbacks_do_not_count_toward_latency(monkeypatch):
    async def silent(interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)

    async def run():
        monkeypatch.setattr(bot.plant, "_callback", silent)
        with pytest.raises(ValueError):
            await asyncio.gather(*interactions.schedule(1, time.perf_counter_ns(), 1, None))

    asyncio.run(run())
