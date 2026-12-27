"""The only conversion from Discord person IDs to stored activity keys."""

from __future__ import annotations

import hmac
import os
import stat
import struct
from pathlib import Path

KEY_ENV = "EPIPHYTE_KEY_FILE"
PREFIX = b"epiphyte/v1/"
DOMAINS = ("water", "reaction", "voice", "thread")


class KeyErrorConfig(RuntimeError):
    """Stop before starting the writer. Never include secret material in diagnostics."""


def read_key() -> bytes:
    try:
        path = Path(os.environ.get(KEY_ENV, "/run/secrets/epiphyte_key"))
        mode = path.stat().st_mode
        if stat.S_ISREG(mode) and not mode & 0o077:
            with path.open("rb") as stream:
                return checked(stream.read(33))
    except OSError:
        pass
    raise KeyErrorConfig("A private, readable 32-byte Epiphyte key file is required")


def checked(key: bytes) -> bytes:
    if not isinstance(key, bytes) or len(key) != 32 or len(set(key)) == 1:
        raise KeyErrorConfig("Invalid Epiphyte key")
    return key


def verifier(key: bytes) -> bytes:
    return hmac.digest(checked(key), PREFIX + b"database", "sha256")


def snowflake(value: int) -> bool:
    return type(value) is int and 0 < value < 2**63


def pseudonym(key: bytes, domain: str, guild: int, user: int) -> bytes:
    if domain not in DOMAINS or not snowflake(guild) or not snowflake(user):
        raise ValueError("Invalid identity")
    message = PREFIX + domain.encode("ascii") + b"\0" + struct.pack(">QQ", guild, user)
    return hmac.digest(checked(key), message, "sha256")


def replay(key: bytes, guild: int, message: int, actor: bytes = b"") -> bytes:
    """One message, or one reaction credit per reactor and message, independent of emoji."""
    if not snowflake(guild) or not snowflake(message) or len(actor) not in (0, 32):
        raise ValueError("Invalid event")
    return hmac.digest(
        checked(key), PREFIX + b"event\0" + struct.pack(">QQ", guild, message) + actor, "sha256"
    )
