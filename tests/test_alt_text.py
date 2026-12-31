"""Tests for the picture's alt text (``presentation.alt_text``).

The image is the only part of the living message without words of its own, so
a screen reader needs a plain description of it. The properties that matter:
it describes what is visible and nothing hidden, it carries no measurements,
it stays within Discord's limit, and it changes only when the plant's coarse
state does, like everything else on the message.
"""

from __future__ import annotations

import asyncio
import dataclasses
import io
import re
import time
from functools import partial
from unittest.mock import AsyncMock, MagicMock

import pytest
from test_bot import _post

import bot
import presentation
import render
import storage
import structure
import voice


def _grown(steps: int, seed: int = 11, moisture_value: float = 0.8) -> structure.Structure:
    return structure.grow(structure.germinate(seed), structure.genome_from_seed(seed), moisture_value, steps)


@pytest.mark.parametrize("chapter", list(voice.Chapter))
@pytest.mark.parametrize("mood", list(voice.Mood))
def test_every_size_and_condition_has_a_description(chapter, mood) -> None:
    assert presentation._ALT_BODY[chapter] and presentation._ALT_CONDITION[mood]


@pytest.mark.parametrize("steps", [0, 30, 120, 400, 900])
@pytest.mark.parametrize("moisture_value", [0.0, 0.05, 0.3, 0.6, 0.9])
def test_alt_text_is_plain_bounded_and_number_free(steps, moisture_value) -> None:
    text = presentation.alt_text(_grown(steps), moisture_value)
    assert 0 < len(text) <= presentation.ALT_TEXT_LIMIT
    assert not re.search(r"\d", text)
    assert "root" not in text.lower() and "wind" not in text.lower()


def test_alt_text_only_changes_with_the_coarse_state() -> None:
    plant = _grown(400)
    assert presentation.alt_text(plant, 0.50) == presentation.alt_text(plant, 0.55)
    assert presentation.alt_text(plant, 0.50) != presentation.alt_text(plant, 0.05)


def test_alt_text_mentions_what_the_picture_shows() -> None:
    plant = _grown(400)
    scarred = dataclasses.replace(
        plant,
        nodes=(*plant.nodes[:-1], dataclasses.replace(plant.nodes[-1], state=structure.NodeState.DEAD)),
    )
    assert "dead wood" in presentation.alt_text(scarred, 0.6)
    assert "dead wood" not in presentation.alt_text(plant, 0.6)

    host = _grown(60)
    limb = next(node for node in host.nodes if node.order >= 1)
    hosting = dataclasses.replace(host, epiphyte=structure.Epiphyte(limb.id, structure.germinate(3)))
    assert "second, smaller plant" in presentation.alt_text(hosting, 0.6)


def test_a_dry_sprout_is_described_as_dry() -> None:
    assert "dry" in presentation.alt_text(structure.germinate(1), 0.0)
    assert "fresh and green" in presentation.alt_text(structure.germinate(1), 0.6)


def test_the_cross_section_is_described_with_its_ring_count() -> None:
    rings = (structure.Ring(2025, 0.7, False), structure.Ring(2026, 0.2, True))
    text = presentation.alt_text(_grown(10), 0.5, rings)
    assert text.startswith("A cross-section")
    assert "2 growth rings" in text and "One silver ring marks wood lost to drought." in text
    assert "The other ring is jade." in text


def test_the_living_message_attaches_the_alt_text(monkeypatch) -> None:
    client = bot.EpiphyteClient()
    plant = _grown(120)
    client._states[1] = storage.GuildState(1, plant, 0.6, time.time(), 100, None)
    channel = MagicMock()
    client._connection.user = MagicMock(id=99)
    channel.send = AsyncMock(side_effect=partial(_post, 7))
    client._text_channel = AsyncMock(return_value=channel)  # type: ignore[method-assign]
    monkeypatch.setattr(render, "render", lambda *args, **kwargs: io.BytesIO(b"fake-png"))

    asyncio.run(client.refresh_channel_message(1))

    attached = channel.send.call_args.kwargs["file"]
    assert attached.description == presentation.alt_text(plant, 0.6)
    assert client._states[1].message_id == 7
