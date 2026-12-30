"""The previous row is a disposable source of exact JSON, never of new biological facts."""

import gc
import json
import math
import weakref
from contextlib import closing
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

import pytest

import body_json
import identity
import moisture
import storage
import structure as s


def _plant(n):
    seed = 0x5A5A_1234_ABCD_0F0F
    g = s.genome_from_seed(seed)
    return s.grow(s.germinate(seed), g, 0.7, n, 0.8, 0.5, 0.5, 0.5)


def _expected(plant):
    return json.dumps(s.serialize(plant), allow_nan=False)


@pytest.mark.parametrize("role", ["host", "guest", "stats", "attachment"])
def test_a_mutable_record_with_valid_numeric_values_cannot_be_a_storage_witness(role):
    plant = _plant(2688)
    guest = plant.epiphyte
    assert guest is not None

    def mutable(record):
        return SimpleNamespace(**{slot: getattr(record, slot) for slot in record.__slots__})

    if role == "host":
        plant = replace(plant, nodes=(mutable(plant.nodes[0]), *plant.nodes[1:]))
    elif role == "guest":
        body = guest.structure
        body = replace(body, nodes=(mutable(body.nodes[0]), *body.nodes[1:]))
        plant = replace(plant, epiphyte=replace(guest, structure=body))
    elif role == "stats":
        plant = replace(plant, stats=mutable(plant.stats))
    else:
        plant = replace(plant, epiphyte=mutable(guest))
    with pytest.raises(ValueError):
        s.validate(plant)


@pytest.mark.parametrize("steps", [0, 1, 96, 360, 960, 2688])
def test_byte_identity_for_every_advance_and_dieback_including_the_guest(steps):
    p = _plant(steps)
    genome = s.genome_from_seed(p.seed)
    source = None
    for m in (1.0, 0.54, 0.0, 0.0, math.nextafter(0.5, 0), 0.81):
        s.validate(p)
        raw, witness = body_json.encode(p, source)
        assert raw == _expected(p)
        assert s.deserialize(json.loads(raw)) == p
        assert witness.body is p
        source = witness.read(p, raw)
        assert source is not None
        p = s.grow(p, genome, m, 1)


def test_an_alias_is_required_even_when_ordinary_number_equality_agrees():
    plant = _plant(360)
    old = replace(plant, nodes=(replace(plant.nodes[0], x=0, y=0.0), *plant.nodes[1:]))
    after = replace(old, nodes=(replace(old.nodes[0], x=0.0, y=-0.0), *old.nodes[1:]))
    assert after == old and _expected(old) != _expected(after)
    text, record = body_json.encode(old)
    assert record.read(old, text + " ") is None
    assert record.read(replace(old), text) is None
    source = record.read(old, text)
    assert source is not None
    raw, _ = body_json.encode(after, source)
    assert raw == _expected(after)
    large = replace(after.nodes[0], x=2**56 + 1, y=-(2**55 + 1))
    other = replace(after, nodes=(large, *after.nodes[1:]))
    s.validate(other)
    assert body_json.encode(other, source)[0] == _expected(other)


def test_only_full_unchanged_sections_are_taken_from_the_verified_row():
    old = _plant(2688)
    n = body_json.BLOCK
    assert n == 128 and old.epiphyte and len(old.epiphyte.structure.nodes) > n
    guest = old.epiphyte.structure
    text, record = body_json.encode(old)
    source = record.read(old, text)
    assert source is not None
    changed = replace(old.nodes[n], angle=math.nextafter(old.nodes[n].angle, math.inf))
    after = replace(old, nodes=(*old.nodes[:n], changed, *old.nodes[n + 1 :]))
    s.validate(after)
    with patch.object(s, "serialize_nodes", wraps=s.serialize_nodes) as encoded:
        raw, _ = body_json.encode(after, source)
    assert raw == _expected(after)
    sizes = [len(call.args[0]) for call in encoded.call_args_list]
    assert sum(sizes) == n + len(old.nodes) % n + len(guest.nodes) % n
    assert max(sizes) <= n
    with patch.object(s, "serialize_nodes", wraps=s.serialize_nodes) as fresh:
        loaded = body_json.Record.loaded(old, text)
        assert body_json.encode(after, loaded.read(old, text))[0] == raw
    assert sum(len(call.args[0]) for call in fresh.call_args_list) == len(old.nodes) + len(guest.nodes)
    assert all(len(call.args[0]) <= n for call in fresh.call_args_list)


def test_growth_across_a_passenger_block_cannot_shift_the_host_index(monkeypatch):
    old = _plant(2688)
    n = body_json.BLOCK
    guest = old.epiphyte.structure
    assert len(guest.nodes) > n
    # Valid, prefix-shortened passenger. At this boundary the host has
    # completely different offsets while retaining the same node objects.
    nodes = guest.nodes[: n - 1]
    short = replace(guest, nodes=nodes, active_tips=tuple(q.id for q in nodes if q.state is s.NodeState.TIP))
    before = replace(old, epiphyte=replace(old.epiphyte, structure=short))
    s.validate(before)
    for count in (0, 1, 3, 1024):
        monkeypatch.setattr(body_json, "MAX_BLOCKS", count)
        text, first = body_json.encode(before)
        raw, second = body_json.encode(old, first.read(before, text))
        assert raw == _expected(old)
        assert len(second.host) + len(second.guest) <= count
        assert all(type(v) is int for pair in (*second.host, *second.guest) for v in pair)


def test_a_new_record_retains_neither_previous_body_nor_a_second_copy_of_its_text():
    old = _plant(960)
    genome = s.genome_from_seed(old.seed)
    current = s.grow(old, genome, 1.0, 1)
    text, before = body_json.encode(old)
    raw, after = body_json.encode(current, before.read(old, text))
    assert raw == _expected(current)
    ref = weakref.ref(old)
    del before, old, text
    gc.collect()
    assert ref() is None
    assert after.body is current and len(after.digest) == 32
    assert all(not isinstance(getattr(after, k), str) for k in after.__slots__)


NOW = 1_798_761_600.0


def _open(store, plant):
    store.save(storage.GuildState(1, plant, 0.8, NOW, 2, 3))
    store.capture_baseline(NOW)
    key = identity.read_key()
    store.commission(key)
    states, bad = store.start(key)
    assert not bad
    return states[1]


def _raw(store):
    return store._connection.execute("SELECT structure FROM plant_state WHERE guild_id=1").fetchone()[0]


def _hour(store, state):
    clock = state.clock
    for _ in range(19):
        clock = clock.progress(clock.wall + 180, 180)
        store.checkpoint_time(1, clock)
    clock = clock.progress(clock.wall + 180, 180)
    water = moisture.decay(state.moisture, clock.elapsed - state.clock.sample)
    body = state.structure
    if s.is_dead(body):
        return replace(state, moisture=water, clock=clock, last_update=clock.wall, dead_ticks=1)
    grown = s.grow(body, s.genome_from_seed(body.seed), water, 1)
    return replace(state, structure=grown, moisture=water, clock=clock, last_update=clock.wall)


def _tick(store, old, new):
    loss = s.dead_node_count(new.structure) - s.dead_node_count(old.structure)
    store.save_tick(new, s.calendar_year(new.clock.wall), new.moisture, loss, old.structure)


def test_the_writer_can_reuse_only_committed_offsets_and_forgets_them_at_restart(tmp_path):
    path = str(tmp_path / "life.db")
    with closing(storage.Storage(path)) as store:
        state = _open(store, _plant(360))
        loaded = store._verified[1]
        assert isinstance(loaded, body_json.Record) and loaded.body is state.structure
        assert not loaded.host
        first = _hour(store, state)
        _tick(store, state, first)
        record = store._verified[1]
        assert record.host and record.body is first.structure
        raw = _raw(store)
        assert raw == _expected(first.structure)
        second = _hour(store, first)
        write = store._write_state
        db = store._connection

        def fail(state, text):
            write(state, text)
            assert db.in_transaction and _raw(store) == _expected(second.structure)
            assert store._verified[1] is record
            raise RuntimeError("before commit")

        with patch.object(store, "_write_state", fail), pytest.raises(RuntimeError, match="before commit"):
            _tick(store, first, second)
        assert not db.in_transaction and _raw(store) == raw
        assert store._verified[1] is record
        with patch.object(s, "serialize_nodes", wraps=s.serialize_nodes) as fresh:
            _tick(store, first, second)
        assert sum(len(call.args[0]) for call in fresh.call_args_list) < len(second.structure.nodes)
        assert store._verified[1].body is second.structure
        assert _raw(store) == _expected(second.structure)
    with closing(storage.Storage(path)) as store:
        states, bad = store.start(identity.read_key())
        assert not bad and states[1] == second
        assert _raw(store) == _expected(second.structure)
        assert store._verified[1].host == ()
        assert store.load_all_yearly_rings()[1][s.calendar_year(NOW)].ticks == 2


@pytest.mark.parametrize("changed", [False, True])
def test_dead_wait_uses_the_verified_row_but_rechecks_changed_text(tmp_path, changed):
    with closing(storage.Storage(str(tmp_path / "life.db"))) as store:
        grown = _plant(360)
        dead = s.grow(grown, s.genome_from_seed(grown.seed), 0.0, 1000)
        assert s.is_dead(dead)
        state = _open(store, dead)
        raw = _raw(store)
        waiting = _hour(store, state)
        if changed:
            raw += " "
            with store._connection as db:
                db.execute("UPDATE plant_state SET structure=? WHERE guild_id=1", (raw,))
        with patch.object(storage, "decode_structure", wraps=storage.decode_structure) as read:
            store.save(waiting)
        assert read.call_count == int(changed)
        assert _raw(store) == raw and store.load_all()[1] == waiting
