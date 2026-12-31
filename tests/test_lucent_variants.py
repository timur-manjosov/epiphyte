"""Fault fixtures are synthetic copies. Never reconstruct a missing half of an origin."""

from contextlib import closing

import pytest

import storage
from lab import nord, variants


@pytest.fixture
def stopped(tmp_path):
    path = tmp_path / "synthetic.db"
    with closing(storage.Storage(str(path))) as store:
        for i, recipe in nord.cohort(True):
            p, _ = nord.grow(recipe)
            store.save(
                storage.GuildState(i, p, recipe.moisture, nord.UPDATED, 90 + i, None, recipe.dead_ticks)
            )
            with store._connection as db:
                db.execute("INSERT INTO author_presence VALUES(?,?,0.6,?)", (i, i * 10, nord.UPDATED))
    return path


def test_a_partial_population_preserves_the_prior_witness_and_only_adds_missing_lives(stopped):
    original = stopped.read_bytes()
    result = variants.captures(stopped, "partial")
    assert result["retained"] == 1
    assert result["added"] == 2
    assert result["retry"] == "verified"
    assert stopped.read_bytes() == original


@pytest.mark.parametrize("kind", ["missing-event", "lost-portrait", "marker-only"])
def test_a_partial_pair_or_lonely_marker_requires_a_hold(stopped, kind):
    result = variants.hold(stopped, kind)
    assert result["status"] == "hold"
    assert result["backup"] == (kind != "marker-only")


@pytest.mark.parametrize("kind", ["unreadable", "lost-clock", "damaged-portrait"])
def test_quarantine_survives_reopen_in_both_writer_connections(stopped, kind):
    row = variants.quarantine(stopped, kind)
    assert row["cli"] == "hold"
    assert row["healthy"] == 2 and row["isolated"] == 1
    assert (
        row["baseline"]
        == {
            "unreadable": (2, 1),
            "lost-clock": (3, 0),
            "damaged-portrait": None,
        }[kind]
    )
    assert row["healthy_elapsed"] == 60 and row["write_refusals"] == 4


def test_new_install_and_misdirected_existing_install_are_distinct():
    assert variants.mounts() == dict(missing="hold", blank="hold", unrelated="hold", new="empty")
