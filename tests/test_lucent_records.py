"""Verify correspondence separately from any recorded checksum or file order."""

import json
import shutil
from copy import deepcopy

import pytest

from lab import comparison, control, records, runner


@pytest.fixture(scope="module")
def observed(tmp_path_factory):
    base = tmp_path_factory.mktemp("observed")
    arm = base / "candidate"
    arm.mkdir()
    report = runner.launch("smoke", arm, False)
    evidence = dict(profile="smoke", candidate=dict(edition=report["edition"], **report["evidence"]))
    observations = dict(candidate=dict(smoke=report["observations"]))
    return base, evidence, observations


@pytest.fixture
def capture(observed, tmp_path):
    base, evidence, observations = observed
    return shutil.copytree(base, tmp_path / "copy"), deepcopy(evidence), deepcopy(observations)


def test_manifest_rebuild_and_independent_digest(capture):
    root, evidence, observations = capture
    saved = records.write(root, evidence, observations)
    assert saved["profile"] == "smoke"
    assert not saved["hold"]
    assert saved["arms"]["candidate"]["commit"] == evidence["candidate"]["edition"]["commit"]
    assert saved["stable"]["candidate/first.png"]["bytes"] == (root / "candidate/first.png").stat().st_size
    assert set(saved["variable"]) == {"observations.json", "measurements.csv"}
    assert saved == records.check(root) == records.check(root, saved["reference"])
    assert "observed" in (root / "matrix.csv").read_text()
    assert "paint_ms" in (root / "measurements.csv").read_text()
    with pytest.raises(ValueError, match="reference"):
        records.check(root, "0" * 64)


@pytest.mark.parametrize("filename", ["evidence.json", "observations.json"])
def test_incomplete_nested_record_is_a_readback_error(capture, filename):
    root, evidence, observations = capture
    records.write(root, evidence, observations)
    target = root / filename
    data = json.loads(target.read_bytes())
    if filename == "evidence.json":
        data["candidate"]["samples"]["first"]["history"] = None
    else:
        data["candidate"]["smoke"] = None
    broken = json.dumps(data).encode()
    target.write_bytes(broken)
    with pytest.raises(ValueError, match=filename):
        records.check(root)
    assert target.read_bytes() == broken


def test_altered_reference_missing_unknown_or_replaced_files_are_refused(capture):
    root, evidence, observations = capture
    records.write(root, evidence, observations)
    image = root / "candidate" / "first.png"
    data = image.read_bytes()
    image.unlink()
    with pytest.raises(ValueError, match=r"first\.png"):
        records.check(root)
    image.write_bytes((root / "candidate" / "closed.png").read_bytes())
    with pytest.raises(ValueError, match=r"first\.png"):
        records.check(root)
    image.write_bytes(data)
    spare = root / "candidate" / "spare.png"
    spare.symlink_to(image)
    with pytest.raises(ValueError, match="spare"):
        records.check(root)
    spare.unlink()
    with (root / "observations.json").open("ab") as file:
        file.write(b"\n")
    with pytest.raises(ValueError, match=r"observations\.json"):
        records.check(root)


@pytest.mark.parametrize(
    "damage",
    [
        "missing-case",
        "wrong-ref",
        "swapped-image",
        "missing-image",
        "body",
        "file",
        "size",
        "seed",
        "measurement",
        "key",
    ],
)
def test_damage_cannot_be_sealed_by_generating_fresh_manifests(capture, damage):
    root, evidence, observations = capture
    side = evidence["candidate"]
    sample = side["samples"]["first"]
    if damage == "missing-case":
        del side["samples"]["annual"]
    elif damage == "wrong-ref":
        side["edition"]["role"] = "vesper"
        side["edition"]["commit"] = control.VESPER
    elif damage == "swapped-image":
        sample["image"] = side["samples"]["closed"]["image"]
    elif damage == "missing-image":
        (root / "candidate" / "first.png").unlink()
    elif damage == "body":
        sample["biology"]["body"] = "2" * 64
    elif damage == "file":
        sample["image"]["file"] = "../first.png"
    elif damage == "size":
        sample["image"]["size"] = [1, 1]
    elif damage == "seed":
        sample["inputs"]["seed"] += 1
    elif damage == "key":
        sample["image"]["key"] = "8" * 64
    else:
        observations["candidate"]["smoke"]["metrics"]["day"].pop("fingerprint_cpu_ms")
    with pytest.raises(ValueError):
        records.write(root, evidence, observations)


def test_digest_does_not_conflate_integer_seeds_floats_or_different_word_bytes():
    assert comparison.digest({"seed": 42}) != comparison.digest({"seed": 42.0})
    assert comparison.digest("ë") != comparison.digest("e\u0308")


def test_outside_bound_short_circuits_before_attempting_to_read_sparse_file(capture):
    root, evidence, observations = capture
    with (root / "candidate" / "first.png").open("ab") as file:
        file.truncate(1 << 32)
    with pytest.raises(ValueError, match=r"first\.png"):
        records.write(root, evidence, observations)
