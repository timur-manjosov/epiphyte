"""A change in a projection is no permission to change a reference, body or word."""

from copy import deepcopy

import pytest

from lab import comparison


def pair():
    sample = dict(
        inputs=dict(recipe="germinate 000000000000002a", water=1.0, rings=[], seed=42),
        biology=dict(body="00", nodes=4),
        history={"nord/85070cc": "00"},
        image=dict(projection="aureole/1", file="seed.png", sha256="01", key="02"),
        motion=None,
        words=dict(face={"footer": {"text": "first generation · 1 days"}}, alt="Fine veins."),
    )
    old = dict(edition=dict(voice="vesper-voice/1", grown="aureole/1"), samples=dict(seed=sample), trials={})
    new = deepcopy(old)
    new["edition"]["grown"] = "aureole/2"
    new["samples"]["seed"]["image"].update(projection="aureole/2", sha256="03", key="04")
    new["samples"]["seed"]["words"]["face"]["footer"]["text"] = "first generation · 1 day"
    return dict(vesper=old, candidate=new)


def matrix(run):
    rows = comparison.matrix(run)
    assert len({(r.trial, r.contract) for r in rows}) == len(rows)
    return {r.contract: r for r in rows}


def test_paired_results_separate_expected_changes_from_protected_records():
    rows = matrix(pair())
    assert rows["biology"].finding == rows["nord/85070cc"].finding == "same"
    for contract in ("wording", "still"):
        r = rows[contract]
        assert r.inputs == "same" and r.finding == "expected" and r.trial == "seed"
    assert rows["still"].before == "aureole/1" and rows["still"].after == "aureole/2"
    assert rows["still"].reference == "vesper/seed.png" and rows["still"].current == "candidate/seed.png"
    assert not comparison.holds(list(rows.values()))
    current = matrix({"candidate": pair()["candidate"]})
    assert {q.finding for q in current.values()} == {"observed"}


@pytest.mark.parametrize(
    ("key", "value", "contract"),
    [
        ("biology", {"body": "00", "nodes": 5}, "biology"),
        ("history", {"nord/85070cc": "05"}, "nord/85070cc"),
        ("words", {"alt": "New words."}, "wording"),
        ("image", {"projection": "aureole/2", "file": "seed.png", "sha256": "03", "key": "02"}, "still"),
    ],
)
def test_internal_regressions_survive_a_changed_label(key, value, contract):
    run = pair()
    run["candidate"]["samples"]["seed"][key] = value
    rows = matrix(run)
    assert rows[contract].finding == "unexpected"
    assert comparison.holds(list(rows.values()))


def test_new_input_cannot_be_passed_off_as_a_versioned_projection():
    run = pair()
    run["candidate"]["samples"]["seed"]["inputs"]["water"] = 0.95
    rows = matrix(run)
    assert rows["inputs"].finding == "unexpected"
    assert rows["still"].finding == "review" and rows["still"].inputs == "changed"
    run["candidate"]["samples"].clear()
    with pytest.raises(ValueError, match="cases"):
        matrix(run)


def test_same_domain_is_exact_and_unknown_edition_is_held():
    run = pair()
    run["candidate"]["samples"]["seed"]["image"]["projection"] = "aureole/1"
    assert matrix(run)["still"].finding == "unexpected"
    run["candidate"]["samples"]["seed"]["image"]["projection"] = "aureole/3"
    assert matrix(run)["still"].finding == "review"
    run["candidate"]["samples"]["seed"]["image"]["projection"] = "firstlight/2"
    assert matrix(run)["still"].finding == "unexpected"


def test_genetic_and_lifetime_evidence_has_independent_rows():
    run = pair()
    for arm in run.values():
        arm["trials"] = {
            "corner-000": {"history": [1, 2], "optics": {"rows": [12, 26]}},
            "life-plant": {"series": [dict(step=1)]},
        }
    run["candidate"]["trials"]["corner-000"]["optics"]["rows"] = [8, 18]
    run["candidate"]["trials"]["life-plant"]["series"][0]["step"] = 2
    table = {(r.trial, r.contract): r.finding for r in comparison.matrix(run)}
    assert table["corner-000", "genetics"] == "same"
    assert table["corner-000", "optics"] == "expected"
    assert table["life-plant", "lifetime"] == "unexpected"


def test_approval_is_conditional_on_the_same_body_and_changed_projection_key():
    run = pair()
    run["candidate"]["samples"]["seed"]["biology"]["body"] = "33"
    assert matrix(run)["still"].finding == "review"
    run = pair()
    for arm in run.values():
        arm["samples"]["seed"]["motion"] = dict(
            file="seed.gif", version="vesper/animation/1", alt="Fine veins.", key="11"
        )
    assert matrix(run)["opening"].finding == "unexpected"
    run["candidate"]["samples"]["seed"]["motion"]["key"] = "12"
    assert matrix(run)["opening"].finding == "expected"
