"""Small process boundary for trusted local laboratory code, never a service.

Use the current interpreter with -I -B and a fresh work directory. The
audit hook catches accidental networking by Python, including name
resolution. It is an extra check, not a sandbox for unknown programs.
"""

from __future__ import annotations

import os
import secrets
import socket
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def environment(home: Path) -> dict[str, str]:
    """Supply only offline process settings, never the caller's application environment."""
    return dict(PATH=os.defpath, LC_ALL="C.UTF-8", TZ="UTC", HOME=str(home), TMPDIR=str(home))


@contextmanager
def work(parent: Path | None = None) -> Iterator[Path]:
    """Own one private, disposable directory and no existing files."""
    with tempfile.TemporaryDirectory(prefix="lucent-", dir=parent) as root:
        yield Path(root).resolve()


def key_file(root: Path) -> Path:
    """Generate an ephemeral fixture for one disposable database family."""
    path = root / "synthetic.key"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as file:
        file.write(secrets.token_bytes(32))
    return path


def _offline(event: str, args: tuple[object, ...]) -> None:
    if event == "socket.__new__":
        # The asyncio self-pipe uses an unnamed local socket pair.
        if args[1] != socket.AF_UNIX:
            raise PermissionError("Network sockets are unavailable in the laboratory")
    elif event.startswith(("socket.get", "socket.bind", "socket.connect", "socket.send")):
        raise PermissionError("Network operations are unavailable in the laboratory")


def isolate() -> None:
    """Install a process-lifetime guard only in a dedicated isolated child."""
    if not sys.flags.isolated or not sys.dont_write_bytecode or not __debug__:
        raise RuntimeError("Use an isolated python -I -B process with checks enabled")
    if any(key.startswith("EPIPHYTE_") for key in os.environ):
        raise RuntimeError("Expected an isolated child without application settings")
    sys.addaudithook(_offline)


def replay() -> None:
    """Guard the exact environment of a child testing Python's startup hash seed.

    Isolated mode ignores PYTHONHASHSEED. These children instead require
    -P -s -B, a clean environment and the same network guard. The public
    entry point itself still requires -I -B.
    """
    flags = sys.flags
    if (
        not flags.safe_path
        or not flags.no_user_site
        or flags.ignore_environment
        or not (flags.dont_write_bytecode and __debug__)
    ):
        raise RuntimeError("Replay requires -P -s -B and normal assertions")
    root = Path.cwd()
    wanted = environment(root)
    if (
        not root.name.startswith("lucent-")
        or os.environ.keys() != wanted.keys() | {"PYTHONHASHSEED"}
        or any(os.environ[k] != v for k, v in wanted.items() if k != "TZ")
        or os.environ["TZ"] not in ("UTC", "GMT+11")
        or not os.environ["PYTHONHASHSEED"].isdecimal()
        or not 1 <= int(os.environ["PYTHONHASHSEED"]) < 2**32
    ):
        raise RuntimeError("Unexpected environment for a local replay")
    sys.addaudithook(_offline)


def check_imports(tree: Path, modules: Sequence[str]) -> None:
    """Confirm module origins after selecting a trusted checkout in a fresh process."""
    expected = tree.resolve()
    for name in modules:
        origin = import_module(name).__file__
        if not origin or expected not in Path(origin).resolve().parents:
            raise ValueError(f"{name} loaded from the wrong tree")
