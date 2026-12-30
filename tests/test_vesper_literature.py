"""Read the actual literary print, including the silent cases and real descent."""

import json
from dataclasses import fields
from pathlib import Path

import pytest

import structure as s
import voice


@pytest.fixture
def study(monkeypatch):
    folder = Path(__file__).resolve().parents[1] / "scripts"
    monkeypatch.syspath_prepend(str(folder))
    import vesper_voices

    return vesper_voices


def test_twelve_different_voices_are_each_heard_throughout_life(study, tmp_path):
    study.publish(tmp_path)
    index = json.loads((tmp_path / "voices.json").read_text(encoding="utf-8"))
    pages = (tmp_path / "voices.md").read_text(encoding="utf-8")
    assert index["version"] == voice.VERSION and voice.VERSION in pages
    shared = set()
    assert len(index["voices"]) == 12
    for entry in index["voices"]:
        seed = int(entry["seed"], 16)
        assert entry["seed"] in pages
        assert entry["greeting"] == voice.germination_greeting(seed)
        style = voice.signature(seed)
        assert entry["traits"] == [
            style.motif.name.lower(),
            style.cadence.name.lower(),
            style.register.name.lower(),
        ]
        g = s.genome_from_seed(seed)
        assert entry["coordinates"] == [g.bloom_hue, g.internode_length, g.branch_angle]
        shared.add(style)
        rows = entry["states"]
        assert rows["first"]["nodes"] > 1 and rows["closed"]["nodes"] == 1
        assert rows["dormant"]["step"] == 720 and rows["dormant"]["nodes"] == 1
        assert rows["scar"]["dead"] > 0 and rows["bare"]["tips"] == 0
        assert rows["dead"]["nodes"] == rows["dead"]["dead"]
        assert rows["vivid"]["flowers"] and rows["vivid"]["vivid_bloom"]
        assert rows["modest"]["flowers"] and not rows["modest"]["vivid_bloom"]
        assert rows["seeded"]["heads"] and rows["seeded"]["seeded"]
        assert rows["guest"]["hosting"]
        assert {r["chapter"] for r in rows.values()} == {c.value for c in voice.Chapter}
        assert {r["mood"] for r in rows.values()} == {
            m.value for m in voice.Mood if m is not voice.Mood.REBORN
        }
        assert rows["steady"]["passage"] in pages
        for line in rows.values():
            state = voice.VoiceState(
                seed,
                voice.Mood(line["mood"]),
                voice.Chapter(line["chapter"]),
                line["generation"],
                line["blooming"],
                line["seeded"],
                line["hosting"],
                line["vivid_bloom"],
            )
            assert line["source"].startswith(f"germinate {seed:016x}")
            assert line["title"] == voice.title(state)
            assert line["passage"] == voice.passage(state)
            assert line["milestones"] == voice.milestone_lines(state, has_flower=bool(line["flowers"]))
    assert len(shared) == 12
    with pytest.raises(FileExistsError):
        study.publish(tmp_path)


def test_all_nine_genes_in_successions_and_in_separate_controls(study):
    for direct, cases in ((True, study.controls()), (False, study.successions())):
        seen = set()
        axes = set()
        for pair in cases:
            a, b = pair["before"], pair["after"]
            assert pair["synthetic_edit"] is direct
            x, y = (int(r["seed"], 16) for r in (a, b))
            first, next_ = s.genome_from_seed(x), s.genome_from_seed(y)
            assert [f.name for f in fields(s.Genome) if getattr(first, f.name) != getattr(next_, f.name)] == [
                pair["gene"]
            ]
            seen.add(pair["gene"])
            if direct:
                assert a["reading"]["generation"] == b["reading"]["generation"] == 1
                assert "successor" not in b["reading"]["source"]
            else:
                assert y == s.mutate(x)
                assert b["reading"]["generation"] == 2
                assert b["greeting"] is None
                assert pair["dead"]["dead"] == pair["dead"]["nodes"]
                assert pair["newborn"]["mood"] == "reborn"
                assert pair["dead"]["source"] + " / germinate_successor" == pair["newborn"]["source"]
            assert a["reading"]["mood"] == b["reading"]["mood"] == "steady"
            assert a["reading"]["chapter"] == b["reading"]["chapter"] == "established"
            changed = [
                name
                for name, old, new in zip(
                    ("motif", "cadence", "register"), a["traits"], b["traits"], strict=True
                )
                if old != new
            ]
            assert changed == pair["changed"] and len(changed) <= 1
            axes.update(changed)
        assert seen == {f.name for f in fields(s.Genome)}
        assert axes == {"motif", "cadence", "register"}


def test_literary_plate_pairs_the_exact_body_with_the_printed_heading_and_passage(study, monkeypatch):
    from io import BytesIO

    import vesper_review as plates
    from jadeweave_study import start

    import flow
    import presentation

    captions = []

    def typeset(image, x, y, text, *args):
        captions.append(text)

    monkeypatch.setattr(plates, "label", typeset)
    monkeypatch.setattr(study, "INDIVIDUALS", (42,))
    page = plates.readings()
    plant = study.middle(start(42)).plant
    panel = presentation.compose(plant, 0.48, 3600)
    assert panel.title.split(" ", 1)[1] in captions
    assert panel.body in " ".join(captions)
    from PIL import Image

    with Image.open(BytesIO(flow.paint(plant, 0.48, 0.0, (), False, 0))) as original:
        thumb = plates.resize(original.convert("RGB"), 136)
    x, y = plates.PAD, plates.HEAD + 52
    assert page.crop((x, y, x + thumb.width, y + thumb.height)) == thumb
