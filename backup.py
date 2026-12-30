"""Consistent online backup of Epiphyte's SQLite database (ops tool, stdlib only).

The live database runs in WAL mode: committed transactions sit in
``epiphyte.db-wal`` until a checkpoint folds them into ``epiphyte.db``. Copying
those files one by one while the bot runs, as a file-level backup tool does,
can capture the two at different instants, and the copy is then inconsistent
or missing its newest commits. This module instead uses SQLite's online backup
API (:meth:`sqlite3.Connection.backup`). The API reads one consistent snapshot
of the committed state, WAL frames included, while the bot keeps writing.

The copy is written to a temporary file in the destination directory, switched
to the rollback journal (so it is one self-contained file with no ``-wal``
sidecar), checked with ``PRAGMA integrity_check``, flushed to disk and only
then renamed over the previous backup. A crash at any point therefore leaves
either the old backup or the new one in place, never a half-written file.

Usage (inside the container, from ``/app/data``)::

    python /app/backup.py                     # epiphyte.db -> backup/epiphyte.db
    python /app/backup.py SOURCE DEST
    python /app/backup.py --verify FILE       # integrity-check an existing copy

Exit status is non-zero on any failure. Output names files and sizes only.
"""

from __future__ import annotations

import os
import re
import sqlite3
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path

#: Live database, relative to the working directory exactly like ``storage.DEFAULT_DB_PATH``.
DEFAULT_SOURCE = "epiphyte.db"
#: Where the consistent copy goes. The restic job backs up this directory only.
DEFAULT_DEST = os.path.join("backup", "epiphyte.db")
#: Age after which a leftover temporary copy is treated as abandoned. Far longer
#: than any backup of this database takes, so a run still in progress is never
#: touched; a killed run's leftover goes on the next run an hour later.
STALE_TEMP_SECONDS = 60 * 60
#: Suffix of every temporary copy; the random part before it comes from
#: :func:`tempfile.mkstemp`.
TEMP_SUFFIX = ".tmp"
#: Names this script's temporary copies, and the SQLite sidecars of one, can
#: have: ``.<destination name>.<8 mkstemp characters>.tmp`` optionally followed
#: by ``-journal``, ``-wal`` or ``-shm``, for any destination name (a pre-deploy
#: copy has its own). Nothing else in the directory is ever matched.
_TEMP_NAME = re.compile(r"\..+\.[a-z0-9_]{8}\.tmp(?:-journal|-wal|-shm)?")
#: Printed on a malformed command line.
USAGE = """usage: python backup.py [SOURCE DEST]
       python backup.py --verify FILE"""


class BackupError(RuntimeError):
    """The copy could not be made, verified or put in place.

    Nothing was replaced, unless the message says the copy is already in place.
    """


def read_only_uri(path: str | os.PathLike[str]) -> str:
    """A SQLite URI that opens ``path`` read-only, whatever characters it contains.

    ``Path.as_uri`` percent-encodes ``?``, ``#``, ``%`` and spaces, which a bare
    ``f"file:{path}"`` would hand to SQLite's URI parser as syntax.
    """
    return Path(path).resolve().as_uri() + "?mode=ro"


def _remove_stale_temps(directory: Path) -> None:
    """Delete temporary copies, and their SQLite sidecars, that a killed run left behind.

    Matches only this script's own temporary names (:data:`_TEMP_NAME`), for any
    destination name, and removes only files older than
    :data:`STALE_TEMP_SECONDS`, so the files of a backup running concurrently
    are never removed under it. The names are matched with a regular expression
    on the directory listing rather than built into a glob pattern, so a ``[``,
    ``*`` or ``?`` in a destination name cannot act as a wildcard. A file that
    cannot be removed (e.g. ``PermissionError``) is reported on stderr and
    skipped; it never aborts the backup.
    """
    cutoff = time.time() - STALE_TEMP_SECONDS
    for leftover in directory.glob(".*" + TEMP_SUFFIX + "*"):
        if not _TEMP_NAME.fullmatch(leftover.name):
            continue
        try:
            if leftover.stat().st_mtime < cutoff:
                leftover.unlink()
        except FileNotFoundError:
            pass  # another run cleaned it up first
        except OSError as error:
            print(f"warning: could not remove stale {leftover.name}: {error}", file=sys.stderr)


def _require_pages(db: sqlite3.Connection) -> None:
    # SQLite accepts a zero-byte reservation as a pristine empty database.
    # A backup of it can even initialise a new header on the destination.
    # Check the logical source first, including its committed WAL frames.
    if db.execute("PRAGMA page_count").fetchone()[0] < 1:
        raise BackupError("No SQLite database pages")


def verify(path: str | os.PathLike[str]) -> None:
    """Raise :class:`BackupError` unless ``path`` is an intact SQLite database.

    A structural check on a nonempty file. A successful result alone
    proves neither the intended population nor its history or key binding.
    """
    try:
        connection = sqlite3.connect(read_only_uri(path), uri=True)
    except sqlite3.Error as error:
        raise BackupError(f"cannot open {path}: {error}") from error
    try:
        _require_pages(connection)
        result = connection.execute("PRAGMA integrity_check").fetchall()
    except sqlite3.Error as error:
        raise BackupError(f"cannot check {path}: {error}") from error
    finally:
        connection.close()
    if result != [("ok",)]:
        raise BackupError(f"integrity check failed for {path}: {result[:5]}")


def _fsync_directory(directory: Path) -> None:
    """Flush a directory entry so a completed rename survives a power loss."""
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _check_destination(source: Path, target: Path) -> None:
    """Keep the replacement separate from both SQLite file families."""
    origin = source.resolve()
    suffixes = ("-wal", "-shm", "-journal")
    if target.resolve() in (origin, *(Path(str(origin) + s) for s in suffixes)) or (
        target.exists() and target.samefile(origin)
    ):
        raise BackupError("Choose a backup outside the source database and its sidecars")
    if any(os.path.lexists(str(target) + s) for s in suffixes):
        raise BackupError("Choose a backup name without existing SQLite sidecars")


def backup(source: str | os.PathLike[str], dest: str | os.PathLike[str]) -> Path:
    """Copy the live database at ``source`` to ``dest`` consistently and atomically.

    Parameters
    ----------
    source
        The live database file. It is opened read-only and never modified.
    dest
        The file the verified copy replaces. Its directory is created if needed.

    Returns
    -------
    Path
        The destination path.

    Raises
    ------
    BackupError
        If the source cannot be read or the copy fails ``integrity_check``. The
        previous ``dest`` is then left exactly as it was.

    Notes
    -----
    One backup step copies every page under a single read snapshot, so the
    copy reflects the last committed transaction at that instant; a write
    transaction still open in another connection is not included. Time and
    extra disk space are both O(database size).
    """
    source_path = Path(source)
    dest_path = Path(dest)
    if not source_path.is_file():
        raise BackupError(f"source {source_path} does not exist")
    _check_destination(source_path, dest_path)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    _remove_stale_temps(dest_path.parent)
    descriptor, temp_name = tempfile.mkstemp(
        prefix=f".{dest_path.name}.", suffix=TEMP_SUFFIX, dir=dest_path.parent
    )
    os.close(descriptor)
    temp_path = Path(temp_name)
    try:
        try:
            # Entered in order: if opening the target fails, the source is
            # already registered and still gets closed.
            with (
                closing(sqlite3.connect(read_only_uri(source_path), uri=True)) as reader,
                closing(sqlite3.connect(temp_path)) as writer,
            ):
                _require_pages(reader)
                reader.backup(writer)
                # The copied header still says WAL; a backup file must stand alone.
                writer.execute("PRAGMA journal_mode=DELETE")
                writer.commit()
        except sqlite3.Error as error:
            raise BackupError(f"backup of {source_path} failed: {error}") from error
        verify(temp_path)
        try:
            with open(temp_path, "rb+") as handle:
                os.fsync(handle.fileno())
            _check_destination(source_path, dest_path)
            os.replace(temp_path, dest_path)
        except OSError as error:
            raise BackupError(f"could not move the verified copy to {dest_path}: {error}") from error
        try:
            _fsync_directory(dest_path.parent)
        except OSError as error:
            raise BackupError(
                f"the copy is in place at {dest_path}, but its directory could not be synced: {error}"
            ) from error
    finally:
        temp_path.unlink(missing_ok=True)
    return dest_path


def main(argv: list[str]) -> int:
    """Command-line entry point; returns the process exit status."""
    try:
        if argv[:1] == ["--verify"] and len(argv) == 2:
            verify(argv[1])
            print(f"ok: {argv[1]}")
            return 0
        if len(argv) not in (0, 2):
            print(USAGE, file=sys.stderr)
            return 2
        source, dest = (argv[0], argv[1]) if argv else (DEFAULT_SOURCE, DEFAULT_DEST)
        written = backup(source, dest)
        print(f"ok: {source} -> {written} ({written.stat().st_size} bytes)")
        return 0
    except BackupError as error:
        print(f"backup failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
