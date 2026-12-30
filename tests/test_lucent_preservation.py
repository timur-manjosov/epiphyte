"""Independent witnesses must detect a changed historical reference or activity value."""

import hashlib
from contextlib import closing
from unittest.mock import patch

import pytest

import baseline
import clearwater
import render
import storage
import structure as s
from lab import nord, offline, preservation, transport


@pytest.fixture
def family(tmp_path):
    key = offline.key_file(tmp_path).read_bytes()
    path = tmp_path / "synthetic.db"
    previous = tmp_path / "first.db"
    moment = transport.Clock(nord.CAPTURE)
    # A fresh founder created by today's writer already has a known
    # germination. A stepped import still requires a historical capture.
    p = s.grow(s.germinate(42), s.genome_from_seed(42), 0.0, 1)
    with closing(storage.Storage(str(path))) as store:
        store.save(storage.GuildState(1, p, 0.0, nord.UPDATED, 1001, None))
        with store._connection as db:
            db.execute("INSERT INTO author_presence VALUES(1,9,0.5,?)", (nord.UPDATED,))
            db.execute("INSERT INTO daily_activity VALUES(1,10,7)")
            raw = db.execute("SELECT structure FROM plant_state").fetchone()[0]
        png = render.render_legacy(p, 0.0, s.genome_from_seed(42), 0.0, False).getvalue()
    with patch.object(baseline, "time", moment):
        assert clearwater.upgrade(path, previous, key) == (1, 0)
    row = dict(
        recipe={"label": "sleep-1"},
        raw=hashlib.sha256(raw.encode()).hexdigest(),
        png=hashlib.sha256(png).hexdigest(),
        voice=0.0,
        moisture=0.0,
    )
    return previous, path, key, dict(plants=[row], captured_at=moment.wall)


def test_the_origin_cannot_be_substituted_by_another_valid_render(family):
    before, after, key, source = family
    result = preservation.migrated(before, after, key, source)
    assert result["identities"] == {"water": 1, "reaction": 0, "voice": 0, "thread": 0}
    assert result["origins"][0]["png"] == source["plants"][0]["png"]
    assert result["clocks"] == 1
    source["plants"][0]["png"] = "0" * 64
    with pytest.raises(ValueError, match="Nord"):
        preservation.migrated(before, after, key, source)


@pytest.mark.parametrize(
    "sql", ["UPDATE author_presence SET weight=0.7", "UPDATE daily_activity SET count=6"]
)
def test_a_valid_but_different_source_population_cannot_match_by_count(family, sql):
    import sqlite3

    before, after, key, source = family
    with closing(sqlite3.connect(before)) as db, db:
        db.execute(sql)
    with pytest.raises(ValueError):
        preservation.migrated(before, after, key, source)
    assert clearwater.verify(after, key) == (1, 0)


def test_quarantine_cannot_be_relabelled_as_an_empty_result(family):
    before, after, key, source = family
    source["plants"].clear()
    with pytest.raises(ValueError):
        preservation.migrated(before, after, key, source)
