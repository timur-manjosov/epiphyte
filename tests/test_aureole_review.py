"""Reproducible, offline review of the same pixels delivered by the bot."""

import hashlib
from pathlib import Path

import pytest

import flow
import structure as s
from scripts import aureole_baseline, aureole_study, lumenflow_baseline


def test_comparison_refuses_a_mixed_tree_before_starting_any_painter(tmp_path):
    assert aureole_baseline.BASE == "67d4e7eceb01ef2ad87b01fcdf558f7028679e6f"
    assert aureole_baseline.SOURCE != lumenflow_baseline.SOURCE
    for root in (tmp_path, Path(__file__).resolve().parents[1]):
        with pytest.raises(ValueError, match=aureole_baseline.BASE):
            aureole_baseline.verify(root)


def test_timing_probes_replay_the_production_painter_and_count_one_body(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    import aureole_cost

    row = aureole_cost.profile("first", 2)
    assert row["inputs"]["nodes"] == 2
    calls = row["calls"]
    for stage in (
        "anatomy",
        "projection",
        "marks_and_sort",
        "optical_graph",
        "scattering",
        "transfer",
        "atmosphere",
        "halo_geometry",
        "halo_raster",
        "particles",
        "reflection",
        "ripples",
        "scene",
        "png",
        "identity",
    ):
        assert calls[stage] == 1
        assert row["stages"][stage]["n"] == 2
    assert calls["coverage"] == calls["occlusion"] == calls["visibility_deposits"] == 6
    assert calls["surface_paste"] == calls["visible_paste"] > calls["visibility_deposits"]
    assert 0 < calls["blended_pixels"] < calls["tile_pixels"]
    assert calls["vein_sources"] == calls["leaf_radiance"] == 5
    assert calls["wood_radiance"] == 1
    case, voice = aureole_cost.fixture("first")
    png = flow.paint(case.p, case.water, voice, (), False)
    assert row["png_sha256"] == hashlib.sha256(png).hexdigest()


def test_offline_treatments_change_the_room_but_leave_no_style_switch_or_body_change():
    body = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 2)
    before = s.serialize(body)
    args = body, 0.85, 1, (), True, 0
    original = flow.paint(*args)
    designs = {}
    for name in aureole_study.VARIANTS:
        with aureole_study.study(name):
            designs[name] = flow.paint(*args)
            assert designs[name] == flow.paint(*args)
        assert s.serialize(body) == before
    assert len(set(designs.values())) == 3
    assert flow.paint(*args) == original == designs["aureole"]
    with pytest.raises(ValueError), aureole_study.study("unknown"):
        pass


def test_measured_planes_reconstruct_the_actual_portrait_and_never_count_the_sky(monkeypatch):
    import io
    from dataclasses import replace

    from PIL import Image, ImageChops

    from aureole import atmosphere, halo, scene, water

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_diagnostics as audit

    p = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 2)
    for m in (0, 1):
        expected = flow.paint(p, m, 1, (), True, 2)
        original = scene.focus, water.reflect, water._refract, halo.paint
        trace = audit.expose(p, m, 1, True, 2)
        assert original == (scene.focus, water.reflect, water._refract, halo.paint)
        assert expected == trace.png
        assert trace.subject.source.material.getbbox()
        assert bool(trace.plate.visible.getbbox()) == bool(m)
        assert bool(trace.mirror.light.getbbox()) == bool(m)
        assert trace.compressed.getbbox() and trace.compressed.size == trace.mirror.light.size
        assert not trace.compressed.crop((0, 0, 77, trace.compressed.height)).getbbox()
        assert trace.plane(trace.plate.coverage).size == (480, 600)
        assert trace.shifted() != trace.compressed
        table = trace.metrics()
        assert table["coverage_box"]
        assert (table["direct_peak"] > 0) == bool(m)
        with Image.open(io.BytesIO(expected)) as image:
            trace.verify(image, p.seed, 2)
            # A one-byte addition at the zero-gain edge is invisible in
            # the final portrait, but would still falsify the source.
            false_source = trace.material.copy()
            false_source.putpixel((0, false_source.height - 1), (1, 0, 0))
            with pytest.raises(ValueError, match="source"):
                replace(trace, material=false_source).verify(image, p.seed, 2)
            changed = image.copy()
            changed.putpixel((20, 20), (0, 0, 0))
            with pytest.raises(ValueError, match="portrait"):
                trace.verify(changed, p.seed, 2)
            delta = ImageChops.difference(atmosphere.room(2), image)
            assert delta.getbbox()


def test_gallery_tracks_unedited_pixels_phase_sources_and_ancestry(monkeypatch, tmp_path):
    import csv

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_book as album
    import jadeweave_review as jade

    output, full = tmp_path / "plates", tmp_path / "all"
    output.mkdir()
    full.mkdir()
    book = album.Book(tmp_path, output, full)
    with pytest.raises(ValueError, match="empty"):
        book.finish()
    life = jade.start(1).advance(2, 1)
    item = jade.Case(life, 0.75, "First extension")
    frame, exposure = book.observe("test", item, voice=0.51, phase=3, keep=True)
    data = flow.paint(life.plant, 0.75, 0.51, (), False, 3)
    assert data == (full / "test.png").read_bytes() == (output / "test.png").read_bytes()
    assert data == exposure.png and frame.image.size == (480, 600)
    key = flow.fingerprint(life.plant, 0.75, 0.51, (), False, 3)
    book.frame("sleep", jade.Case(jade.start(1), 0.0, "Dormant"), phase=1)
    book.frame("study", item, method="vellum")
    book.frame("undertow", item, method="undertow")
    book.finish()
    with (output / "manifest.csv").open() as source:
        grown, seed, study, alternative = csv.DictReader(source)
    assert grown["renderer"] == "aureole/2" and grown["phase"] == "3"
    assert grown["fingerprint"] == key.hex() and grown["origin"] == "simulation"
    assert grown["png_sha256"] == hashlib.sha256(data).hexdigest()
    assert grown["halo_sha256"] and not seed["halo_sha256"] and not study["halo_sha256"]
    assert seed["renderer"] == "firstlight/2" and not seed["phase"]
    assert study["renderer"] == "study/vellum-2" and not study["fingerprint"]
    assert alternative["renderer"] == "study/undertow-2" and not alternative["fingerprint"]
    assert len({row["body_digest"] for row in (grown, study, alternative)}) == 1
    assert len({row["png_sha256"] for row in (grown, study, alternative)}) == 3
    with (output / "diagnostics.csv").open() as source:
        (row,) = csv.DictReader(source)
    assert row["file"] == grown["file"] and int(row["direct_peak"]) > 0
    assert (full / "study.png").exists() and not (output / "study.png").exists()


def test_normalized_lineage_distinguishes_patina_from_inherited_geometry(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_book as album
    import aureole_lineage as family
    from jadeweave_study import SEEDS

    book = album.Book(tmp_path, tmp_path, None)
    a = SEEDS[44]
    b = s.mutate(a)
    report = family.compare(book, a, b, 0, control=False)
    assert report["gene"] == "branch_angle" and report["trait"] == "lean"
    assert report["origin"] == "successor" and report["rms_px"] > 0
    assert len(report["retained"].split()) == 8
    hue = a ^ (127 << (7 * 8))
    edited = family.compare(book, a, hue, 8, control=True)
    assert edited["trait"] == "tint" and edited["rms_px"] == 0
    assert edited["origin"] == "constructed"
    assert book.signature(a)["contours_sha256"] == book.signature(hue)["contours_sha256"]
    assert family.normal(a) != family.normal(a, foil=b)
    assert family.normal(a) == family.normal(a, foil=a)
    with pytest.raises(AssertionError):
        family.compare(book, a, hue, 8, control=False)


def test_quarter_plate_preserves_every_measured_plane_and_has_no_raw_overlays(monkeypatch, tmp_path):
    import csv

    from PIL import Image

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_review as review
    import jadeweave_review as jade

    output, full = tmp_path / "plate", tmp_path / "all"
    output.mkdir()
    full.mkdir()
    book = review.Book(tmp_path, output, full)
    item = jade.Case(jade.start(1).advance(2, 1), 0.75, "Young plant")
    review.phases(book, [(item, 1.0)])
    book.finish()
    with (output / "manifest.csv").open() as source:
        exposures = list(csv.DictReader(source))
    with (output / "diagnostics.csv").open() as source:
        measurements = list(csv.DictReader(source))
    assert len(exposures) == len(measurements) == 4
    assert len({r["png_sha256"] for r in exposures}) == 4
    assert len({r["halo_sha256"] for r in exposures}) == 1
    assert len({r["fingerprint"] for r in exposures}) == 4
    assert len({tuple((k, v) for k, v in r.items() if k != "file") for r in measurements}) == 1
    for q, r in enumerate(exposures):
        assert (full / r["file"]).read_bytes() == flow.paint(item.life.plant, 0.75, 1.0, (), False, q)
    with Image.open(output / "phases.jpg") as sheet:
        assert sheet.size[0] > 4 * 320 and sheet.height >= 550
    with pytest.raises(ValueError):
        review.generate(tmp_path / "should-not-exist", tmp_path, None)
    assert not (tmp_path / "should-not-exist").exists()


def test_small_pairs_show_the_two_distinct_inputs_at_exact_scale(monkeypatch, tmp_path):
    from PIL import Image

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_review as review
    import jadeweave_review as jade

    book = review.Book(tmp_path, tmp_path, None)
    a = Image.linear_gradient("L").resize((480, 600)).convert("RGB")
    b = a.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    frames = [jade.Frame(image, "Growth", "case") for image in (a, b)]
    review.small_pairs(book, frames * 12)
    with Image.open(tmp_path / "paired-small.png") as page:
        x = review.PAD
        for width in (120, 96, 48):
            height = width * 5 // 4
            y = review.HEAD + (150 - height) // 2
            for image in (a, b):
                assert page.crop((x, y, x + width, y + height)) == jade.resize(image, width)
                x += width + 6
            x += 12


def test_neutral_control_compares_ordered_material_and_source_tiles_to_the_old_room(monkeypatch):
    from PIL import Image, ImageChops

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_diagnostics as audit
    from aureole_witness import deposits
    from lumenflow_diagnostics import replay

    plant = s.grow(s.germinate(1), s.genome_from_seed(1), 1.0, 2)
    sample = audit.expose(plant, 1, 0, False, 2)
    with deposits() as earlier:
        replay(plant, 1)
    with deposits() as witness:
        original = audit.unseparated(plant, 1, 0, False)
    assert earlier["patches"] == witness["patches"]
    assert earlier["tiles_sha256"] != witness["tiles_sha256"]
    assert earlier["visible_sha256"] != witness["visible_sha256"]
    assert sample.witness == witness and witness["patches"] == 6
    assert witness["visible_sha256"] == audit.digest(sample.plate.visible)
    with original as old:
        neutral, record = sample.neutral(old)
        assert record["peak_error"] == audit.peak(ImageChops.difference(neutral, old))
        assert record["neutral_sha256"] == audit.digest(neutral)
        assert 0 < record["mean_error"] < 0.1
        assert record["changed_pixels"] < 480 * 600 // 5
        with pytest.raises(ValueError, match="neutral"):
            sample.neutral(Image.new("RGB", old.size))
    spread = audit.expose(plant, 1, 1, False, 2)
    assert spread.witness["tiles_sha256"] != witness["tiles_sha256"]
    assert spread.witness["visible_sha256"] != witness["visible_sha256"]


def test_comparison_rejects_mismatched_deposits_even_for_correct_final_pixels(monkeypatch, tmp_path):
    import csv

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_review as review
    import jadeweave_review as jade
    from aureole_witness import deposits
    from lumenflow_diagnostics import replay

    case = jade.Case(jade.start(1).advance(2, 1), 0.75, "Young plant")
    book = review.Book(tmp_path, tmp_path, None)
    with deposits() as witness:
        old = replay(case.life.plant, case.amount).getvalue()
    monkeypatch.setattr(review.baseline, "earlier", lambda *_: (bytes(32), old, witness))
    a, _, control = review.lineage.pair(book, "first", case)
    assert control and control.size == a.image.size
    with deposits() as current:
        review.audit.unseparated(case.life.plant, case.amount, 0.0, False)
    assert book.frames[-2]["tiles_sha256"] == witness["tiles_sha256"]
    assert book.frames[-1]["tiles_sha256"] == current["tiles_sha256"] != witness["tiles_sha256"]
    assert book.frames[-1]["patches"] == book.frames[-2]["patches"] == witness["patches"]
    book.save("control.png", control)
    book.finish()
    with (tmp_path / "neutral.csv").open() as source:
        (row,) = csv.DictReader(source)
    assert row["file"] == "first-aureole.png" and row["reference"] == "first-before.png"
    witness["tiles_sha256"] = "0" * 64
    with pytest.raises(AssertionError, match="tiles_sha256"):
        review.lineage.pair(book, "other", case)


def test_selected_life_pairs_keep_the_actual_current_png_on_each_side_of_growth(monkeypatch, tmp_path):
    from unittest.mock import Mock

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import aureole_review as review
    import jadeweave_review as jade
    from aureole_witness import deposits
    from lumenflow_diagnostics import replay

    book = review.Book(tmp_path, tmp_path, None)
    for step in (1, 2):
        case = jade.Case(jade.start(1).advance(step, 1), 1.0, "Opening")
        args = (case.life.plant, case.amount, 0.0, (), False)
        if step == 1:
            previous = flow.fingerprint(*args), flow.paint(*args), {}
        else:
            with deposits() as witness:
                portrait = replay(*args[:2]).getvalue()
            previous = bytes(32), portrait, witness
        monkeypatch.setattr(review.baseline, "earlier", Mock(return_value=previous))
        review.lineage.pair(book, str(step), case, keep=True)
        assert (tmp_path / f"{step}-aureole.png").read_bytes() == flow.paint(*args)
        assert not (tmp_path / f"{step}-before.png").exists()
        assert [r["retained_png"] for r in book.frames[-2:]] == [0, 1]


def test_jadeweave_native_control_uses_one_sampling_grid_through_the_mirror(monkeypatch):
    from aureole import scene
    from scripts import jadeweave_study

    body = jadeweave_study.start(1).advance(2, 1).plant
    original = scene.focus
    seen = []

    def observe(plate, placement):
        bounds = 0, 0, *plate.surface.size
        seen.append(plate.surface.size)
        assert placement.crop(bounds) == (bounds, placement.box)
        return original(plate, placement)

    monkeypatch.setattr(scene, "focus", observe)
    normal = flow.paint(body, 1.0, 0, (), False)
    native = jadeweave_study.native(body, 1.0)
    assert native != normal and native == jadeweave_study.native(body, 1.0)
    assert flow.paint(body, 1.0, 0, (), False) == normal
    assert seen == [(960, 1200), (480, 600), (480, 600), (960, 1200)]


def test_cold_jadeweave_probe_also_releases_the_new_four_room_table(monkeypatch):
    from aureole import atmosphere

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    import jadeweave_cost

    for q in range(4):
        atmosphere.room(q)
    assert atmosphere._sky.cache_info().currsize == 4
    jadeweave_cost.reset()
    assert atmosphere._sky.cache_info().currsize == 0


def test_previous_stage_probe_still_attributes_the_current_room_and_composition(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "bench"))
    import jadeweave_cost

    case = jadeweave_cost.scenario("first")
    expected = case.draw("jadeweave")()
    actual = jadeweave_cost._stages(case, "jadeweave", expected)
    assert {"analysis", "projection_and_setup", "composition", "room", "resample", "png"} <= set(actual)
