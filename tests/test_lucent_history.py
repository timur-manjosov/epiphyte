"""Verify complete lines with real historical captures and bounded graph residence."""

import weakref
from contextlib import closing
from dataclasses import replace

import pytest

import history
import storage
import structure as s

NOW = 1_798_761_600.0


def _line(store, count, imported):
    founder = s.germinate(42)
    if imported:
        founder = s.grow(founder, s.genome_from_seed(42), 1.0, 3)
    state = storage.GuildState(1, founder, 1.0, NOW, 2, 3)
    store.save(state)
    assert store.capture_baseline(NOW) == (int(imported), 0)
    for _ in range(count):
        genome = s.genome_from_seed(state.structure.seed)
        for _ in range(120):
            old = state.structure
            m = 1.0 if len(old.nodes) < 3 else 0.0
            after = s.grow(old, genome, m, 1)
            state = replace(state, structure=after, moisture=m, last_update=state.last_update + 3600)
            store.save_tick(state, 2027, m, s.dead_node_count(after) - s.dead_node_count(old), old)
            if s.is_dead(after):
                break
        assert s.is_dead(state.structure)
        state = replace(state, structure=s.germinate_successor(state.structure))
        store.rebirth(state)
    return state.structure


@pytest.mark.parametrize("imported", [True, False])
def test_verification_does_not_accumulate_old_graphs_or_skip_a_continuity_edge(monkeypatch, imported):
    with closing(storage.Storage(":memory:")) as store:
        live = _line(store, 7, imported)
        db = store._connection
        old = list(map(tuple, db.execute("SELECT * FROM plant_portrait")))
        touched = []
        resident = []
        links = []
        load, check = s.deserialize, s.validate_continuation

        def counted(data):
            body = load(data)
            touched.append(weakref.ref(body))
            resident.append(sum(ref() is not None for ref in touched))
            return body

        def continuity(a, b):
            links.append((a.generation, a.step_count, b.generation))
            check(a, b)

        monkeypatch.setattr(s, "deserialize", counted)
        monkeypatch.setattr(s, "validate_continuation", continuity)
        assert history.check_origin(db, 1, live)
        assert len(touched) == len(old) == 7 + imported
        assert not any(ref() is not None for ref in touched)
        assert links == ([(1, 3, 1)] if imported else []) + [(g, 0, g) for g in range(2, 9)]
        assert list(map(tuple, db.execute("SELECT * FROM plant_portrait"))) == old
        # The imported baseline may coexist with its final graph. No
        # earlier complete generation belongs to subsequent checks.
        assert max(resident) <= 2


@pytest.mark.parametrize(
    "change",
    [
        "DELETE FROM plant_portrait WHERE generation=2",
        "DELETE FROM life_event WHERE generation=3 AND kind='germination'",
        "UPDATE life_event SET seed=0 WHERE generation=2 AND kind='succession'",
        "UPDATE life_event SET step=step+999999 WHERE generation=2 AND kind='tissue_loss'",
        "UPDATE plant_portrait SET png=x'00' WHERE generation=2",
        "DELETE FROM plant_portrait WHERE kind='baseline'",
    ],
)
def test_a_missing_middle_link_or_event_is_not_a_valid_line(change):
    with closing(storage.Storage(":memory:")) as store:
        live = _line(store, 4, True)
        db = store._connection
        assert history.check_origin(db, 1, live)
        with db:
            assert db.execute(change).rowcount > 0
        with pytest.raises((history.HistoryError, ValueError)):
            history.check_origin(db, 1, live)
