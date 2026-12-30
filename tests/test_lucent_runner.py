"""Reproducible, bounded work in temporary processes, even under a different Python hash seed."""

import json
import os
import subprocess
import sys

import pytest

from lab import control, offline, runner


def test_source_boundaries_are_recorded_and_local():
    source = runner.checkout()
    assert len(source["commit"]) == 40
    assert len(source["sources"]) == 64
    assert type(source["clean"]) is bool and source["commit"] != control.VESPER
    assert runner.checkout() == source


def test_isolated_worker_rejects_extra_environment_and_inet(tmp_path):
    code = """
import sys, socket
sys.path.insert(0,sys.argv[1])
from lab import offline
offline.replay()
try:
    socket.socket(socket.AF_INET)
except PermissionError:
    sys.exit(0)
sys.exit(1)
"""
    with offline.work(tmp_path) as root:
        base = dict(offline.environment(root), PYTHONHASHSEED="3")
        for extra in ({}, {"EPIPHYTE_VESPER_GIF": "1"}, {"UNEXPECTED": "extra"}):
            result = subprocess.run(
                [sys.executable, "-P", "-s", "-B", "-c", code, str(offline.ROOT)],
                cwd=root,
                env={**base, **extra},
                capture_output=True,
            )
            assert (result.returncode != 0) == bool(extra)
            if extra:
                assert b"unexpected environment" in result.stderr.lower()


def test_no_worker_can_choose_a_third_tree_or_arbitrary_work(tmp_path):
    with pytest.raises(ValueError, match="separate clean"):
        runner.launch("smoke", tmp_path, False, tmp_path)
    with pytest.raises(ValueError, match="Unknown"):
        runner.launch("../owners", tmp_path, False)
    assert not list(tmp_path.iterdir())


def test_no_application_settings_cross_a_controlled_process(tmp_path, monkeypatch):
    prior = dict(os.environ)
    monkeypatch.setenv("EPIPHYTE_VESPER_GIF", "not-a-setting")
    report = runner.launch("smoke", tmp_path, False)
    assert os.environ["EPIPHYTE_VESPER_GIF"] == "not-a-setting"
    assert prior["PATH"] == os.environ["PATH"]
    assert report["edition"]["role"] == "candidate" and len(report["edition"]["commit"]) == 40
    assert set(report["evidence"]["samples"]) == {"closed", "first", "day", "annual"}
    assert report["evidence"]["trials"] == {}
    assert report["observations"]["settings"]["timezone"] == "UTC"
    assert "not-a-setting" not in json.dumps(report)
    assert {q.name for q in tmp_path.iterdir()} == {k + ".png" for k in report["evidence"]["samples"]}


def test_annual_evidence_follows_the_writer_of_its_own_edition(tmp_path):
    import zlib

    import flow
    from lab import validation

    report = runner.launch("smoke", tmp_path, False)
    edition = report["edition"]
    sample = report["evidence"]["samples"]["annual"]
    assert edition["annual_runtime"][-1] == edition["python_zlib"] == zlib.ZLIB_RUNTIME_VERSION
    assert validation._key(edition, sample) == sample["image"]["key"]
    wrong = dict(edition, annual_runtime=None)
    with pytest.raises(ValueError, match="annual"):
        validation._key(wrong, sample)
    with pytest.raises(ValueError, match="annual codec"):
        validation._key(dict(edition, python_zlib="wrong"), sample)
    old = dict(edition, annual="rings/1")
    old.pop("annual_runtime")
    sample["image"]["projection"] = "rings/1"
    seed = sample["inputs"]["seed"]
    years = [(r["year"], r["vitality"], r["scarred"]) for r in sample["inputs"]["rings"]]
    assert validation._key(old, sample) == flow.digest((flow.VERSION, "rings/1", seed, years)).hex()
    sample["image"]["projection"] = "rings/3"
    with pytest.raises(ValueError, match="annual"):
        validation._key(dict(edition, annual="rings/3"), sample)
