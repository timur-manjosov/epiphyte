"""Check the real offline control boundary and fresh-worker orchestration."""

import subprocess
import sys
from pathlib import Path


def test_a_mixed_archive_cannot_start_a_worker(tmp_path):
    root = Path(__file__).resolve().parents[1]
    sentinel = tmp_path / "touched"
    driver = tmp_path / "bench" / "aureole_cost.py"
    driver.parent.mkdir()
    driver.write_text(f"open({str(sentinel)!r},'w').close()")
    run = subprocess.run(
        [
            sys.executable,
            "-I",
            str(root / "bench" / "lucent_cost.py"),
            "series",
            "dense",
            "--base",
            str(tmp_path),
            "--blocks",
            "1",
            "--repeat",
            "2",
        ],
        cwd=tmp_path,
        check=False,
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert run.returncode != 0 and not run.stdout
    assert "d0a5eb0c" in run.stderr and not sentinel.exists()
