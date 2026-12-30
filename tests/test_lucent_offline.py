"""The offline controls must not consume application configuration or inherited imports."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from lab import offline


def test_private_working_area_has_its_own_environment_and_removes_only_itself(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("EPIPHYTE_VESPER_GIF", "not-a-test-setting")
    monkeypatch.setenv("LUCENT_UNUSED_VARIABLE", "parent only")
    sentinel = tmp_path / "present"
    sentinel.write_bytes(b"untouched")
    with offline.work(tmp_path) as root:
        assert root.parent == tmp_path
        child = subprocess.check_output(
            [sys.executable, "-I", "-B", "-c", "import os,json;print(json.dumps(dict(os.environ)))"],
            cwd=root,
            env=offline.environment(root),
        )
        env = json.loads(child)
        assert not any(key.startswith("EPIPHYTE_") for key in env)
        assert "LUCENT_UNUSED_VARIABLE" not in env
        assert env["HOME"] == env["TMPDIR"] == str(root)
        assert os.environ["EPIPHYTE_VESPER_GIF"] == "not-a-test-setting"
        (root / "temporary").write_text("only here")
    assert list(tmp_path.iterdir()) == [sentinel] and sentinel.read_bytes() == b"untouched"


def test_network_guard_allows_the_asyncio_local_wakeup_pair(tmp_path: Path) -> None:
    code = """
import asyncio, socket, sys
sys.path.insert(0,sys.argv[1])
from lab import offline
offline.isolate()
asyncio.run(asyncio.sleep(0))
for family in (socket.AF_INET, socket.AF_INET6):
    try:
        # Construct only. This test never connects, even without the guard.
        with socket.socket(family):
            pass
    except PermissionError:
        continue
    raise AssertionError("Expected offline worker")
"""
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", code, str(offline.ROOT)],
        cwd=tmp_path,
        env=offline.environment(tmp_path),
        check=True,
    )


def test_trusted_worker_requires_an_isolated_process_and_checks_the_actual_imports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "dont_write_bytecode", False)
    with pytest.raises(RuntimeError, match="isolated"):
        offline.isolate()
    with pytest.raises(ValueError, match="wrong tree"):
        offline.check_imports(tmp_path, ("structure",))
    offline.check_imports(offline.ROOT, ("structure", "bot", "jadeweave", "aureole", "vesper"))


def test_synthetic_key_cannot_replace_an_existing_file(tmp_path: Path) -> None:
    path = offline.key_file(tmp_path)
    assert path.parent == tmp_path and path.stat().st_mode & 0o077 == 0
    assert path.stat().st_size == 32
    before = path.stat()
    with pytest.raises(FileExistsError):
        offline.key_file(tmp_path)
    assert path.stat() == before
