"""Public laboratory entry point and offline readback in clean child processes."""

import json
import subprocess
import sys

import pytest

from lab import offline

SCRIPT = offline.ROOT / "scripts" / "lucent_lab.py"


def call(root, *args, extra=None):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(SCRIPT), *map(str, args)],
        cwd=root,
        text=True,
        capture_output=True,
        timeout=120,
        env={**offline.environment(root), **(extra or {})},
    )


def test_different_hash_timezone_order_and_rng_same_evidence(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    original = call(tmp_path, "smoke", a)
    assert original.returncode == 0, original.stderr
    altered = call(tmp_path, "smoke", b, "--perturb")
    assert altered.returncode == 0, altered.stderr
    x, y = [json.loads((p / "manifest.json").read_text()) for p in (a, b)]
    assert x["reference"] == y["reference"] and x["stable"] == y["stable"]
    assert x["variable"] != y["variable"]
    assert x["checks"]["observed"] > 0
    assert y["reference"] in altered.stdout
    assert {q.name for q in tmp_path.iterdir()} == {"a", "b"}
    meta = [
        json.loads((p / "observations.json").read_text())["candidate"]["smoke"]["settings"] for p in (a, b)
    ]
    for key in ("timezone", "zone_offset_s", "hash_seed", "order", "rng"):
        assert meta[0][key] != meta[1][key]
    assert call(tmp_path, "check", b, "--expect", x["reference"]).returncode == 0
    assert call(tmp_path, "check", b, "--expect", "a" * 64).returncode != 0
    assert call(tmp_path, "smoke", a).returncode != 0
    (a / "candidate" / "first.png").unlink()
    broken = call(tmp_path, "check", a)
    assert broken.returncode != 0 and "first.png" in broken.stderr


@pytest.mark.parametrize(
    "args",
    [
        ("smoke", "occupied"),
        ("smoke", "bad", "--vesper", "control"),
        ("migration", "bad"),
        ("lifecycle", "bad", "--nord", "control"),
        ("invalid", "bad"),
        ("smoke", "link"),
        ("stress", "bad", "--vesper", "control"),
    ],
)
def test_bad_calls_never_modify_existing_folders(tmp_path, args):
    control = tmp_path / "control"
    control.mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "absent")
    (tmp_path / "occupied").mkdir()
    present = control / "member.txt"
    present.write_text("unchanged")
    before = set(tmp_path.rglob("*"))
    result = call(tmp_path, *args)
    assert result.returncode == 2 and "Traceback" not in result.stderr
    assert before == set(tmp_path.rglob("*")) and present.read_text() == "unchanged"


def test_reject_inherited_settings_without_echo_or_output(tmp_path):
    result = call(tmp_path, "smoke", "never", extra={"EPIPHYTE_VESPER_GIF": "synthetic-invalid"})
    assert result.returncode == 2 and "settings" in result.stderr
    assert "synthetic-invalid" not in result.stderr + result.stdout
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("filename", ["evidence.json", "observations.json"])
@pytest.mark.parametrize("fragment", ["[]", '{"unfinished":'])
def test_check_names_an_incomplete_record_instead_of_crashing(tmp_path, filename, fragment):
    root = tmp_path / "partial"
    root.mkdir()
    files = {"evidence.json": '{"profile":"smoke","candidate":{}}', "observations.json": "{}"}
    files[filename] = fragment
    for name, value in files.items():
        (root / name).write_text(value)
    result = call(tmp_path, "check", root)
    assert result.returncode == 2, result.stderr
    assert filename in result.stderr and "Traceback" not in result.stderr
    assert {p.name: p.read_text() for p in root.iterdir()} == files
