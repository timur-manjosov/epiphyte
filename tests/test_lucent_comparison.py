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


@pytest.mark.parametrize(
    ("steps", "previous", "record"),
    [(14, "newly settled", "less than a day"), (45, "1 days old", "1 day"), (117, "4 days old", "4 days")],
)
def test_dead_guest_rewrite_accepts_only_the_measured_duration(steps, previous, record):
    run = pair()
    before, after = (arm["samples"]["seed"] for arm in run.values())
    for row in (before, after):
        row["biology"]["guest"] = dict(dead=True, step=steps)
        row["words"]["back"] = dict(fields=[dict(name="Epiphyte", value=previous)])
    current = after["words"]["back"]["fields"][0]
    current["value"] = f"Dead · {record} recorded since settlement"
    assert matrix(run)["wording"].finding == "expected"
    for row in (before, after):
        row["biology"]["guest"]["dead"] = False
    assert matrix(run)["wording"].finding == "unexpected"
    for row in (before, after):
        row["biology"]["guest"]["dead"] = True
    current["value"] = previous.replace("1 days", "1 day")
    assert matrix(run)["wording"].finding == "unexpected"
    current["value"] = f"Dead · lived {record}"
    assert matrix(run)["wording"].finding == "unexpected"
    current["value"] = f"Dead · {record} recorded since settlement"
    before["words"]["back"]["fields"][0]["value"] = "Unconfirmed"
    assert matrix(run)["wording"].finding == "unexpected"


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


def _annual():
    import presentation
    import structure
    import voice

    run = pair()
    for arm, edition in zip(run.values(), ("ring-voice/1", "ring-voice/2"), strict=True):
        arm["edition"]["annual_voice"] = edition
        row = arm["samples"]["seed"]
        row["inputs"]["rings"] = [dict(year=2025, vitality=0.1, scarred=False)]
        row["words"]["back"] = dict(title="Readings", fields=[{"name": "Rings", "value": "1 year"}])
    old = run["vesper"]["samples"]["seed"]["words"]
    new = run["candidate"]["samples"]["seed"]["words"]
    tail = "\n\n🌰 A seed."
    old["alt"] = "A cross-section of the plant's trunk showing one growth ring, one for each finished year."
    old["face"].update(title="🌳 The grain, laid bare", description="The record." + tail)
    new["alt"] = presentation.annual_alt((structure.Ring(2025, 0.1, False),))
    new["face"].update(title=voice.ring_title(42, 1), description=voice.ring_passage(42, 1) + tail)
    return run


def test_new_record_is_checked_independently_of_the_live_milestones():
    run = _annual()
    row = matrix(run)["wording"]
    assert row.finding == "expected" and row.before == "ring-voice/1" and row.after == "ring-voice/2"
    assert matrix(pair())["wording"].after == "vesper-voice/1"


@pytest.mark.parametrize("field", ["title", "description", "tail", "alt", "back", "traits", "version"])
def test_scoped_record_change_is_no_amnesty_for_other_edits(field):
    run = _annual()
    new = run["candidate"]["samples"]["seed"]["words"]
    if field in ("title", "description"):
        new["face"][field] = "Unrelated"
    elif field == "tail":
        new["face"]["description"] += "\nA flower."
    elif field == "back":
        new["back"]["fields"][0]["value"] = "2 years"
    elif field == "version":
        run["candidate"]["edition"]["annual_voice"] = "ring-voice/3"
    else:
        new[field] = "Unrelated"
    assert matrix(run)["wording"].finding == "unexpected"


def test_a_declared_record_upgrade_requires_the_new_description_even_when_unedited():
    run = _annual()
    run["candidate"]["samples"]["seed"]["words"] = deepcopy(run["vesper"]["samples"]["seed"]["words"])
    assert matrix(run)["wording"].finding == "unexpected"


@pytest.mark.parametrize(
    ("tips", "original", "actual"),
    [
        ([2250], "A flower glows at its centre.", "The plant bears one flower."),
        ([2, 4], "The flowers have glowing centres.", "The plant bears flowers."),
    ],
)
def test_a_flower_correction_is_narrow_and_carries_through_to_the_clip(tips, original, actual):
    run = pair()
    for arm, text, key in zip(run.values(), (original, actual), ("11", "12"), strict=True):
        sample = arm["samples"]["seed"]
        sample["biology"]["flower_tips"] = tips
        sample["words"]["alt"] = "Fine veins. " + text
        sample["motion"] = dict(
            file="seed.gif",
            version="vesper/animation/1",
            alt="Light briefly highlights the plant in flower. " + sample["words"]["alt"],
            key=key,
        )
    expected = matrix(run)
    assert expected["wording"].finding == expected["opening"].finding == "expected"
    stale = deepcopy(run)
    for record in ("words", "motion"):
        stale["candidate"]["samples"]["seed"][record]["alt"] = run["vesper"]["samples"]["seed"][record]["alt"]
    assert matrix(stale)["wording"].finding == matrix(stale)["opening"].finding == "unexpected"
    wrong = deepcopy(run)
    wrong["candidate"]["samples"]["seed"]["motion"]["alt"] = "A replay. Fine veins. " + actual
    assert matrix(wrong)["opening"].finding == "unexpected"
    wrong = deepcopy(run)
    for arm in wrong.values():
        arm["samples"]["seed"]["biology"]["flower_tips"] = []
    assert matrix(wrong)["wording"].finding == matrix(wrong)["opening"].finding == "unexpected"
    run["candidate"]["samples"]["seed"]["words"]["alt"] += " Extra light."
    assert matrix(run)["wording"].finding == "unexpected"
