"""Static life after commissioning, including a real handover and two discontinuities."""

import asyncio
from contextlib import closing

import pytest

import clearwater
import flow
import render
import storage
from lab import commission, nord, offline, preservation, resumption


def _setup(root):
    path = root / nord.NAME
    key = offline.key_file(root)
    cases = nord.recipes()
    proofs = []
    with closing(storage.Storage(str(path))) as store:
        for i, recipe in enumerate((cases[1], cases[-1]), 1):
            p, years = nord.grow(recipe)
            assert years
            store.save(storage.GuildState(i, p, 0.0, nord.UPDATED, 90 + i, None, recipe.dead_ticks))
            proofs.append(dict(body=flow._body(p).hex(), step=p.step_count, generation=p.generation))
    commission.observe(path, root / "saved.db", key, 2, nord.CAPTURE)
    with preservation.read(path) as db:
        for proof, (digest,) in zip(
            proofs, db.execute("SELECT digest FROM plant_portrait ORDER BY guild_id"), strict=True
        ):
            proof["digest"] = digest
    return path, key, dict(origins=proofs)


def test_two_observed_hours_across_a_year_and_a_typed_restore(tmp_path):
    path, key, result = _setup(tmp_path)
    run = asyncio.run(resumption.exercise(path, key, result))
    assert run["restarts"] == 2
    assert run["private"] == 4
    assert run["projection"] == {render.FIRSTLIGHT: 1, render.aureole.VERSION: 1}
    assert run["ticks"] == [2, 2]
    assert run["years"] == [2, 1]
    assert run["events"]["succession"] == 1
    assert run["events"]["germination"] == 1
    assert run["events"]["baseline"] == 2
    assert run["calls"]["posts"] == 2 and "gif" not in run["calls"]
    assert run["skips"] == [6, 6, 6]
    assert run["recovery"]["rows"]["plant_portrait"] == 3
    assert clearwater.verify(path, key.read_bytes()) == (2, 0)


def test_resumption_cannot_ignore_a_mismatched_import(tmp_path):
    path, key, result = _setup(tmp_path)
    result["origins"][0]["body"] = result["origins"][1]["body"]
    with pytest.raises(ValueError, match="origin"):
        asyncio.run(resumption.exercise(path, key, result))
    with preservation.read(path) as db:
        assert db.execute("SELECT SUM(ticks) FROM observation").fetchone()[0] == 0
