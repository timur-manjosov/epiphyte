"""Restart probes must distinguish committed and still in-flight changes."""

from contextlib import closing

import pytest

import storage
from lab import cuts, nord


@pytest.fixture
def stopped(tmp_path):
    path = tmp_path / "synthetic-before.db"
    with closing(storage.Storage(str(path))) as store:
        for i, recipe in nord.cohort(True):
            p, _ = nord.grow(recipe)
            store.save(
                storage.GuildState(i, p, recipe.moisture, nord.UPDATED, 90 + i, None, recipe.dead_ticks)
            )
    return path


def test_reject_other_requests_before_opening_a_test_volume(tmp_path):
    with pytest.raises(ValueError, match="cut"):
        cuts.rehearse(tmp_path / "absent", "not-an-interruption")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "point,baselines,commissioned,elapsed,action",
    [
        ("capturing", 0, False, None, "fresh-target"),
        ("commissioning", 3, False, None, "fresh-target"),
        ("before-checkpoint", 3, True, 0, "verify-and-checkpoint"),
        ("archiving", 3, True, 3599, "observe-last-second"),
        ("tick-committed", 3, True, 3600, "no-replay"),
    ],
)
def test_a_real_child_exit_recovers_only_the_committed_prefix(
    stopped, point, baselines, commissioned, elapsed, action
):
    state = stopped.read_bytes()
    result = cuts.rehearse(stopped, point)
    assert result["at_exit"]["baseline"] == baselines
    assert result["at_exit"]["commissioned"] == commissioned
    assert result["at_exit"]["elapsed"] == elapsed
    assert result["action"] == action
    assert result["previous"] == "verified"
    assert result["after"]["healthy"] == 3
    assert result["after"]["elapsed"] == (3600 if elapsed else 0)
    assert result["after"]["final"] == int(point == "archiving")
    assert stopped.read_bytes() == state
