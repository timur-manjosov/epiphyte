"""Check the real offline control boundary and fresh-worker orchestration."""

import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

import bot
from bench import bench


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


def test_original_meter_observes_commissioned_guild_writes(tmp_path, monkeypatch):
    # The historic watering sample sends a message in guild five.
    monkeypatch.setattr(bench, "PRODUCTION_NODES", (1,) * 5)
    sample = bench.tick_and_message(str(tmp_path))
    tick = sample["tick"]
    assert tick["guilds"] == 5 and tick["discord_calls"] == 0
    assert tick["db_statements"] >= tick["db_commits"] >= 5
    message = sample["message"]
    assert message["db_statements"] >= message["db_commits"] >= 1


def test_original_meter_preserves_the_no_create_open_modes(tmp_path):
    missing = tmp_path / "absent.db"
    with pytest.raises(sqlite3.OperationalError):
        bench._CountingStorage(str(missing), existing_key=bytes(range(32)))
    with pytest.raises(sqlite3.OperationalError):
        bench._CountingStorage(str(missing), readonly=True)
    assert not missing.exists()


def test_original_meter_counts_neither_rollbacks_nor_empty_exits(tmp_path):
    with closing(bench._CountingStorage(str(tmp_path / "sample.db"))) as store:
        db = store._connection
        before = store.commits
        with db:
            db.execute("SELECT 1")
        db.commit()
        with pytest.raises(RuntimeError, match="abort"), db:
            db.execute("CREATE TEMP TABLE pending (value INTEGER)")
            db.execute("INSERT INTO pending VALUES (1)")
            raise RuntimeError("abort")
        assert store.commits == before
        with db:
            db.execute("INSERT INTO pending VALUES (2)")
        assert store.commits == before + 1
        assert [row[0] for row in db.execute("SELECT * FROM pending")] == [2]


def test_original_meter_restores_the_client_after_real_snapshots(tmp_path, monkeypatch):
    monkeypatch.setattr(bench, "PRODUCTION_NODES", (1,))
    original = bot.client
    result = bench.plant_command(str(tmp_path), repeat=2)
    assert result["nodes"] == 1
    assert result["ack"]["max_ms"] <= result["done"]["max_ms"]
    assert bot.client is original


def test_original_meter_rejects_an_ack_without_the_private_picture(tmp_path, monkeypatch):
    async def ack_only(interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)

    monkeypatch.setattr(bench, "PRODUCTION_NODES", (1,))
    monkeypatch.setattr(bot.plant, "_callback", ack_only)
    original = bot.client
    with pytest.raises(AssertionError):
        bench.plant_command(str(tmp_path), repeat=1)
    assert bot.client is original
