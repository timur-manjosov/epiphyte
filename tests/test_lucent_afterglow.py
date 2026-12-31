"""A restored animated edit must return to the current still with the original history."""

import asyncio
import copy

import pytest

from lab import afterglow


def test_restoring_an_old_opening_is_not_a_second_observation(tmp_path):
    async def restart():
        prior = await afterglow.display(tmp_path, "first_growth")
        assert prior["remote"][0]["filename"] == "plant.gif"
        assert prior["calls"]["png"] == prior["calls"]["gif"] == prior["calls"]["posts"] == 1
        tampered = copy.deepcopy(prior)
        tampered["remote"][0]["content"] = "00" * 32
        with pytest.raises(ValueError, match="delivery"):
            await afterglow.reopen(tmp_path, tampered)
        result = await afterglow.reopen(tmp_path, prior)
        assert result["skips"] == 3
        assert result["calls"]["edits"] == result["calls"]["png"] == 1
        assert "gif" not in result["calls"] and "posts" not in result["calls"]
        assert result["event"] == "first_growth"
        assert result["ticks"] == 1 and result["attempts"] == 0
        assert result["body"] == prior["body"]

    asyncio.run(restart())
