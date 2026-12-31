"""An existing installation must fail before login or schema creation on an empty mount."""

import asyncio
import sqlite3
from contextlib import closing

import pytest

import bot
import clearwater
import history
import identity
import storage
from lab import offline

OPTION = "EPIPHYTE_REQUIRE_EXISTING"


def _existing(root, monkeypatch):
    monkeypatch.chdir(root)
    key = offline.key_file(root)
    monkeypatch.setenv(identity.KEY_ENV, str(key))
    monkeypatch.setenv(OPTION, "1")
    return root / storage.DEFAULT_DB_PATH, key


@pytest.mark.parametrize("kind", ["missing", "empty", "wrong", "legacy", "bad-setting"])
def test_automatic_restarts_stop_before_the_gateway_or_a_writable_open(tmp_path, monkeypatch, kind):
    path, _ = _existing(tmp_path, monkeypatch)
    if kind == "empty":
        path.touch()
    elif kind == "wrong":
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE unrelated(n INTEGER)")
    elif kind == "legacy":
        with closing(storage.Storage(str(path))):
            pass
    elif kind == "bad-setting":
        monkeypatch.setenv(OPTION, "yes")
    previous = path.read_bytes() if path.exists() else None
    monkeypatch.setenv(bot.TOKEN_ENV, "synthetic")
    monkeypatch.setattr(bot, "_run_event_loop", lambda *_: pytest.fail("tried to log in"))
    monkeypatch.setattr(bot, "_configure_logging", lambda: None)
    with pytest.raises((history.HistoryError, identity.KeyErrorConfig, ValueError, sqlite3.Error)):
        bot.main()
    client = bot.EpiphyteClient()
    try:
        with pytest.raises((history.HistoryError, identity.KeyErrorConfig, ValueError, sqlite3.Error)):
            client._open_storage(str(path))
        assert not client._storage
    finally:
        asyncio.run(client.close())
    assert (path.read_bytes() if path.exists() else None) == previous


@pytest.mark.parametrize("empty", [False, True])
def test_an_active_writer_does_not_create_another_database_at_a_displaced_path(tmp_path, empty):
    path, other = tmp_path / "synthetic.db", tmp_path / "absent.db"
    if empty:
        other.touch()
    with closing(storage.Storage(str(path))) as root:
        root.start(offline.key_file(tmp_path).read_bytes())
        with pytest.raises((sqlite3.Error, identity.KeyErrorConfig)):
            root.fork(str(other))
    assert other.exists() == empty
    if empty:
        assert other.stat().st_size == 0


def test_a_deliberate_first_install_can_reopen_with_the_same_key_and_no_plants(tmp_path, monkeypatch):
    path, fixture = _existing(tmp_path, monkeypatch)
    monkeypatch.delenv(OPTION)
    fresh = bot.EpiphyteClient()
    fresh._open_storage(str(path))
    asyncio.run(fresh.close())
    assert clearwater.verify(path, fixture.read_bytes()) == (0, 0)
    monkeypatch.setenv(OPTION, "1")
    active = bot.EpiphyteClient()
    active._open_storage(str(path))
    assert active._states == {}
    asyncio.run(active.close())
    assert clearwater.verify(path, fixture.read_bytes()) == (0, 0)


def test_a_displaced_backup_with_another_binding_is_unchanged_even_after_preflight(tmp_path, monkeypatch):
    import backup

    _, key = _existing(tmp_path, monkeypatch)
    volume = tmp_path / "volume"
    volume.mkdir()
    path = volume / storage.DEFAULT_DB_PATH
    with closing(storage.Storage(str(path))) as root:
        root.start(key.read_bytes())
    storage.check_activation(str(path), key.read_bytes(), require_existing=True)
    # Keep the entire prior SQLite family, including reader-created sidecars.
    volume.rename(tmp_path / "stopped")
    volume.mkdir()
    other = tmp_path / "other"
    other.mkdir()
    with closing(storage.Storage(str(other / "other.db"))) as store:
        store.start(offline.key_file(other).read_bytes())
    backup.backup(other / "other.db", path)
    copy = path.read_bytes()
    client = bot.EpiphyteClient()
    try:
        with pytest.raises(identity.KeyErrorConfig):
            client._open_storage(str(path))
        assert not client._storage
    finally:
        asyncio.run(client.close())
    assert path.read_bytes() == copy
    assert not list(volume.glob("epiphyte.db-*"))
