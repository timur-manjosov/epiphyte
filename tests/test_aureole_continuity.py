"""Legacy bodies at both display surfaces and at the limits of the projection."""

import asyncio
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

from test_bot import _make_interaction
from test_clearwater import KEY, Time, archives, client_at
from test_clearwater_flow import channel

import aureole
import baseline
import bot
import clearwater
import flow
import render
import structure as s
from aureole import scene, water
from jadeweave import anatomy, roots
from test_persistence import _restore, _stored_bodies


def test_pre_firstlight_bodies_after_the_cumulative_upgrade_on_both_surfaces(tmp_path, monkeypatch):
    """The actual older SQL layout includes dead wood, a live guest and a germ."""
    path = Path(_restore("current_01ac108.sql", tmp_path))
    original = _stored_bodies(str(path))
    backup = tmp_path / "before.db"
    clock = Time()
    monkeypatch.setattr(baseline, "time", clock)
    assert clearwater.upgrade(path, backup, KEY) == (4, 0)
    assert _stored_bodies(str(backup)) == _stored_bodies(str(path)) == original
    history = archives(path)
    assert all(len(table) >= 4 for table in history)
    clock.add(300 * 86_400)  # October 2027, outside any exposed ring record
    client = client_at(path, clock, monkeypatch)
    client._connection.user = SimpleNamespace(id=99)
    del client.refresh_channel_message
    monkeypatch.setattr(bot, "client", client)
    displays = {client.state(i).channel_id: channel() for i in original}
    client._text_channel = AsyncMock(side_effect=displays.__getitem__)

    async def verify():
        try:
            assert client.state(1002).structure.epiphyte
            assert s.is_dead(client.state(1003).structure)
            for guild in sorted(original):
                state = client.state(guild)
                p = state.structure
                germ = guild == 1004
                assert s.is_germ(p) == germ
                assert render.projection(p) == (render.FIRSTLIGHT if germ else aureole.VERSION)
                reading = client._drawing(state, clock.wall)
                assert not reading.rings and reading.phase == (0 if germ else 3)
                expected = flow.paint(*reading)
                key = flow.fingerprint(*reading)
                await client.refresh_channel_message(guild)
                public = displays[state.channel_id]
                public.send.assert_not_awaited()
                edit = public.get_partial_message.return_value.edit
                edit.assert_awaited_once()
                (uploaded,) = edit.await_args.kwargs["attachments"]
                assert uploaded.fp.getvalue() == expected
                confirmed = client._receipts[guild]
                assert confirmed.image == key and confirmed.content == hashlib.sha256(expected).digest()
                # Public delivery may clear the old unreachable route. Viewing may not.
                delivered = client.state(guild)
                assert delivered == replace(state, channel_unreachable_since=None)
                interaction = _make_interaction(guild)
                hits = client._cache.hits
                await bot.plant.callback(interaction)
                interaction.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
                reply = interaction.followup.send.await_args.kwargs
                reply["view"].stop()
                assert reply["ephemeral"] and reply["file"].fp.getvalue() == expected
                assert reply["file"].description == uploaded.description
                assert client._cache.hits == hits + 1
                assert client.state(guild) == delivered and client._receipts[guild] == confirmed
                edit.assert_awaited_once()
        finally:
            await client._close_storage()

    asyncio.run(verify())
    assert _stored_bodies(str(path)) == original and archives(path) == history
    assert clearwater.verify(path, KEY) == (4, 0)


def test_single_dead_cap_and_extreme_fold_have_a_real_reflection_without_mutation():
    (tip,) = s.germinate(1).nodes
    dead = s.Structure((replace(tip, state=s.NodeState.DEAD),), 1, 1)
    limit = sys.float_info.max
    points = ((0, 0), (0, 0), (limit, limit), (-limit, limit), (0, 0), (1e-310, 0))
    nodes = tuple(
        replace(
            tip,
            id=i,
            parent_id=i - 1 if i else None,
            x=x,
            y=y,
            angle=limit,
            state=s.NodeState.TIP if i == len(points) - 1 else s.NodeState.WOODY,
        )
        for i, (x, y) in enumerate(points)
    )
    folded = s.Structure(nodes, 1, 1, active_tips=(len(nodes) - 1,))
    collapsed = replace(folded, nodes=tuple(replace(n, x=0, y=0) for n in nodes))
    for p in (dead, folded, collapsed):
        s.validate(p)
        saved = json.dumps(s.serialize(p), allow_nan=False)
        assert render.projection(p) == aureole.VERSION
        g = s.genome_from_seed(p.seed)
        body = scene.capture(p, 1, g, 1, True, render._bloom_color(g))
        frame = body.frame
        assert 151 <= frame.radius < 178
        mirror = water.reflect(body, p.seed)
        assert mirror.material.getbbox()
        assert bool(mirror.light.getbbox()) == (p is not dead)
        assert frame.water_y + mirror.material.getbbox()[3] <= 600
        if p is dead:
            # Existing basal wood can widen with voice, but the lone cap
            # has neither fibres nor a high branch that can move with wind.
            layer = anatomy.project(anatomy.analyse(p, g), 1, False)[0]
            assert not roots.fibres(layer, 1)
            assert body == scene.capture(p, 1, g, 1, False, render._bloom_color(g))
            assert not body.diffuse.getbbox()
        assert json.dumps(s.serialize(p), allow_nan=False) == saved
