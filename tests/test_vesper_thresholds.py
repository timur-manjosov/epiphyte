"""A new row can be witnessed once. A state or an old row never suffices."""

import asyncio
import gc
import sqlite3
import threading
import weakref
from contextlib import closing
from dataclasses import replace

import pytest

import bot
import history
import storage
import structure as s
import vesper
from test_persistence import commission, prime

NOW = 1_798_761_600.0
YEAR = s.calendar_year(NOW)


def _body(seed=42, steps=0):
    return s.grow(s.germinate(seed), s.genome_from_seed(seed), 1.0, steps)


def _start(store, plant):
    state = storage.GuildState(1, plant, 1.0, NOW, 2, 3)
    store.save(state)
    store.capture_baseline(NOW)
    return state


def _next(state, water=1.0):
    plant = state.structure
    grown = s.grow(plant, s.genome_from_seed(plant.seed), water, 1)
    return replace(state, structure=grown, moisture=water, last_update=state.last_update + 3600)


def _step(store, state, water=1.0):
    after = _next(state, water)
    lost = s.dead_node_count(after.structure) - s.dead_node_count(state.structure)
    witness = store.save_tick(after, YEAR, water, lost, state.structure)
    return after, witness


@pytest.mark.parametrize(
    ("seed", "steps", "expected", "edges"),
    [
        (43, 0, None, []),  # Maximum moisture alone. Still a closed germ.
        (42, 0, "first_growth", ["first_growth"]),
        (43, 4, "first_growth", ["first_growth"]),
        (42, 1, None, []),
        (42, 335, "flowering", ["flowering"]),
        (0, 335, "flowering", ["flowering"]),  # No selected organ. A journal edge only.
        (42, 336, None, []),
        (42, 502, None, ["seed_formation"]),
        (42, 2159, None, ["settlement"]),
    ],
)
def test_witness_only_on_a_newly_recorded_opening(tmp_path, seed, steps, expected, edges):
    path = str(tmp_path / "life.db")
    plant = _body(seed, steps)
    with closing(storage.Storage(path)) as store:
        state = _start(store, plant)
        after, witness = _step(store, state)
        assert history.transitions(plant, after.structure, 0) == edges
        assert witness == expected
        assert store.load_all()[1] == after
        assert not store._connection.in_transaction
        recorded = store._connection.execute(
            "SELECT kind FROM life_event WHERE guild_id=1 AND generation=1 AND step=?", (steps + 1,)
        ).fetchall()
        assert [row[0] for row in recorded] == edges
        assert store.save_tick(after, YEAR, 1.0, 0) is None
    with closing(storage.Storage(path)) as store:
        store.require_history(store.load_all())
        assert store.save_tick(after, YEAR, 1.0, 0) is None
        assert store.load_all_yearly_rings()[1][YEAR].ticks == 1


def test_a_missed_or_invisible_recorded_opening_consumes_the_opportunity(tmp_path):
    path = str(tmp_path / "history.db")
    # Use the real opening at 336 and break its latch by dropping the moisture.
    with closing(storage.Storage(path)) as store:
        state = _start(store, _body(0, 335))
        state, witness = _step(store, state)
        assert witness == "flowering"
        state, witness = _step(store, state, 0.24)
        assert not state.structure.stats.in_bloom and witness is None
    with closing(storage.Storage(path)) as store:
        state = store.load_all()[1]
        assert history.check_origin(store._connection, 1, state.structure)
        for _ in range(5):
            state, witness = _step(store, state)
            assert witness is None
            if state.structure.stats.in_bloom:
                break
        assert state.structure.stats.bloom_count == 2
        assert (
            store._connection.execute("SELECT COUNT(*) FROM life_event WHERE kind='flowering'").fetchone()[0]
            == 2
        )


def test_imported_history_starts_with_a_baseline_not_an_inferred_opening():
    with closing(storage.Storage(":memory:")) as store:
        plant = _body(42, 1005)
        assert plant.stats.bloom_count == 1 and not plant.stats.in_bloom
        state = _start(store, plant)
        state, witness = _step(store, state)
        assert witness == "flowering"
        assert state.structure.stats.bloom_count == 2
        rows = store._connection.execute("SELECT step,kind FROM life_event ORDER BY step")
        assert list(map(tuple, rows)) == [
            (1005, "baseline"),
            (1006, "flowering"),
        ]


def test_tissue_loss_on_a_living_plant_is_recorded_but_never_an_opening():
    with closing(storage.Storage(":memory:")) as store:
        state = _start(store, _body(42, 120))
        for _ in range(24):
            state, witness = _step(store, state, 0.0)
            assert witness is None
            if s.dead_node_count(state.structure):
                break
        plant = state.structure
        assert s.dead_node_count(plant) > 0 and not s.is_dead(plant)
        (row,) = store._connection.execute("SELECT step,lost FROM life_event WHERE kind='tissue_loss'")
        assert tuple(row) == (plant.step_count, s.dead_node_count(plant))
        assert store.load_all()[1] == state


def test_death_and_succession_are_still_and_only_the_child_can_cross_again():
    with closing(storage.Storage(":memory:")) as store:
        state, witness = _step(store, _start(store, _body()))
        assert witness == "first_growth"
        for _ in range(200):
            state, witness = _step(store, state, 0.0)
            assert witness is None
            if s.is_dead(state.structure):
                break
        assert s.is_dead(state.structure)
        heir = replace(state, structure=s.germinate_successor(state.structure))
        assert store.rebirth(heir) is None
        assert s.is_germ(heir.structure)
        for _ in range(50):
            heir, witness = _step(store, heir)
            if witness is not None:
                break
        assert witness == "first_growth"
        rows = store._connection.execute(
            "SELECT generation FROM life_event WHERE kind='first_growth' ORDER BY generation"
        )
        assert [row[0] for row in rows] == [1, 2]


@pytest.mark.parametrize("failure", ["RAISE(IGNORE)", "RAISE(ABORT,'journal')"])
def test_failed_journal_never_publishes_a_witness_or_partial_year(failure):
    with closing(storage.Storage(":memory:")) as store:
        state = _start(store, _body())
        store._connection.execute(
            f"CREATE TRIGGER refused BEFORE INSERT ON life_event BEGIN SELECT {failure}; END"
        )
        with pytest.raises((history.HistoryError, sqlite3.IntegrityError)):
            _step(store, state)
        assert store.load_all()[1] == state
        assert not store.load_all_yearly_rings()
        store._connection.execute("DROP TRIGGER refused")
        assert _step(store, state)[1] == "first_growth"


def test_failed_optional_witness_read_does_not_hide_the_committed_tick():
    with closing(storage.Storage(":memory:")) as store:
        state = _start(store, _body())
        denied = []

        def authorise(action, table, column, db, trigger):
            if (action, table) == (sqlite3.SQLITE_READ, "life_event"):
                denied.append(store._connection.in_transaction)
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        store._connection.set_authorizer(authorise)
        after, witness = _step(store, state)
        assert denied == [False] and witness is None
        store._connection.set_authorizer(None)
        assert store.load_all()[1] == after
        assert store.load_all_yearly_rings()[1][YEAR].ticks == 1
        assert store.save_tick(after, YEAR, 1.0, 0) is None


def test_latch_alone_and_a_seed_head_are_not_visible_bloom():
    closed = _body(42, 0)
    first = _body(42, 1)
    flowering = _body(42, 336)
    no_flower = _body(0, 336)
    assert not vesper.visible("first_growth", closed, 1.0)
    assert vesper.visible("first_growth", first, 1.0)
    assert not vesper.visible("first_growth", _body(42, 2), 1.0)
    assert not vesper.visible("first_growth", flowering, 1.0)
    assert s.is_blooming(no_flower, 1.0) and no_flower.stats.in_bloom
    assert not vesper.visible("flowering", no_flower, 1.0)
    assert vesper.visible("flowering", flowering, 1.0)
    assert not vesper.visible("flowering", flowering, s.BLOOM_WILT_VITALITY - 0.001)
    assert not vesper.visible("flowering", first, 1.0)
    head = _body(42, 675)
    assert s.has_seeded(head) and not head.stats.in_bloom
    assert not vesper.visible("flowering", head, 1.0)
    bare = replace(
        flowering, nodes=tuple(replace(n, state=s.NodeState.WOODY) for n in flowering.nodes), active_tips=()
    )
    dead = replace(bare, nodes=tuple(replace(n, state=s.NodeState.DEAD) for n in bare.nodes))
    for plant in (bare, dead, s.germinate_successor(dead)):
        assert not vesper.visible("flowering", plant, 1.0)
    for water in (0, -1.0, float("nan"), float("inf"), 1.1):
        assert not vesper.visible("first_growth", first, water)
        assert not vesper.visible("flowering", flowering, water)
    for kind in ("seed_formation", "tissue_loss", "death", "settlement", "quarter", "rings", "BLOOM"):
        assert not vesper.visible(kind, flowering, 1.0)


def test_one_way_admission_and_monotonic_expiry_do_not_retain_a_body():
    p = _body(42, 1)
    epoch, previous = object(), object()
    m = vesper.Moment(1, p, "first_growth", 10, 11, epoch, previous, 2, 100.0)
    assert m.event == vesper.Event(1, 1, 42, 1, "first_growth", vesper.VERSION)
    assert m.matches(p, 10, 11, epoch, 2)
    assert not m.matches(replace(p), 10, 11, epoch, 2)  # equal is not the committed object
    assert not m.matches(replace(p, generation=2), 10, 11, epoch, 2)
    assert not m.matches(p, 12, 11, epoch, 2)
    assert not m.matches(p, 10, 13, epoch, 2)
    assert not m.matches(p, 10, 11, object(), 2)
    assert not m.matches(p, 10, 11, epoch, 3)
    assert m.previous is previous
    assert m.deadline == 190.0
    assert not m.fresh(99.9) and not m.fresh(float("nan"))
    assert m.fresh(100.0) and m.fresh(189.999)
    assert not m.fresh(190.0) and not m.fresh(float("inf"))
    assert not m.publish(101.0) and not m.confirm(102.0)
    assert m.claim(103.0) and not m.claim(103.0)
    assert m.publish(189.9) and not m.publish(189.9)
    # A request sent within its deadline can complete later.
    assert m.confirm(198.0) and m.deadline == 218.0
    assert not m.confirm(205.0) and not m.claim(206.0)
    assert not m.displayed(197.0) and m.displayed(217.999) and not m.displayed(218.0)
    m.discard()
    assert not m.displayed(210.0) and not m.claim(103.0)
    weak = weakref.ref(p)
    del p
    gc.collect()
    assert weak() is None


def test_a_missed_deadline_cannot_enter_render_or_publication():
    p = _body(42, 1)
    for started in (True, False):
        m = vesper.Moment(1, p, "first_growth", 10, 11, object(), object(), 1, 0.0)
        if started:
            assert m.claim(1)
        assert not m.claim(90)
        assert not m.publish(90)
        assert not m.confirm(90) and not m.displayed(90)


@pytest.mark.parametrize("cut", ["success", "before", "after", "rollback"])
def test_worker_hands_over_only_after_the_commit_and_publication(tmp_path, monkeypatch, cut):
    path = str(tmp_path / "commit.db")
    with closing(storage.Storage(path)) as initial:
        _start(initial, _body())
    client = bot.EpiphyteClient()
    client._open_storage(commission(path))
    now = NOW + 3600
    prime(client, 1, now)
    before = client.state(1)
    target = before.clock.progress(now, 1)
    store = client._guild_storage(1)
    save = store.save_tick
    paused, go = threading.Event(), threading.Event()

    def hold():
        paused.set()
        assert go.wait(5)

    def write(*args):
        if cut == "before":
            hold()
        if cut == "rollback":
            store._connection.execute(
                "CREATE TRIGGER broken AFTER INSERT ON life_event BEGIN SELECT RAISE(ROLLBACK,'no'); END"
            )
        edge = save(*args)
        if cut == "after":
            hold()
        return edge

    monkeypatch.setattr(store, "save_tick", write)

    async def run():
        try:
            t = asyncio.create_task(client._step(1, now, target))
            if cut in ("before", "after"):
                assert await asyncio.to_thread(paused.wait, 5)
                t.cancel()
                await asyncio.sleep(0)
                assert not t.done() and client._guild_db_lock(1).locked()
                assert client.state(1) is before and not client._yearly
                assert (client._storage.load_all()[1] != before) is (cut == "after")
                go.set()
                with pytest.raises(asyncio.CancelledError):
                    await t
            elif cut == "rollback":
                with pytest.raises(sqlite3.IntegrityError):
                    await t
            else:
                assert await t == "first_growth"
            current = client.state(1)
            assert current == store.load_all()[1]
            assert client._yearly == store.load_all_yearly_rings()
            assert (current.clock == target) is (cut != "rollback")
            assert (current.structure.step_count == 1) is (cut != "rollback")
            assert bool(client._yearly) is (cut != "rollback")
            assert store._connection.execute("SELECT COUNT(*) FROM life_event").fetchone()[0] == (
                1 if cut == "rollback" else 2
            )
            assert not client._outbox.tasks
        finally:
            go.set()
            await client._close_storage()

    asyncio.run(run())
