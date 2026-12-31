"""Low-frequency counters for the current offline process and its shared CPU cgroup."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

from lab.trace import Timeline

_SELF = Path("/proc/self")
_CPU = Path("/sys/fs/cgroup/cpu.stat")


class Counters(NamedTuple):
    """Absolute kernel totals with trace-relative wall and process clocks in ns.

    main_wait_ns is Linux's scheduler run-queue delay for the main thread.
    The cgroup counters include other work and can only localise an event
    to a sampling interval. A missing counter stays unknown.
    """

    ns: int
    cpu: int
    resident_kib: int | None
    threads: int | None
    main_wait_ns: int | None
    read_bytes: int | None
    write_bytes: int | None
    nr_periods: int | None
    nr_throttled: int | None
    throttled_usec: int | None


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="ascii", errors="replace")
    except OSError:
        return ""


def _values(path: Path, *fields: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for line in _read(path).splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].rstrip(":") in fields and parts[1].isdecimal():
            result[parts[0].rstrip(":")] = int(parts[1])
    return result


def capture(trace: Timeline) -> Counters:
    """Sample numeric fields only. Time marks the start of the non-atomic sample."""
    ns, cpu = trace.clock()
    stat = _values(_SELF / "status", "VmRSS", "Threads")
    sched = _read(_SELF / "schedstat").split()
    io = _values(_SELF / "io", "read_bytes", "write_bytes")
    quota = _values(_CPU, "nr_periods", "nr_throttled", "throttled_usec")
    return Counters(
        ns,
        cpu,
        stat.get("VmRSS"),
        stat.get("Threads"),
        int(sched[1]) if len(sched) >= 2 and sched[1].isdecimal() else None,
        io.get("read_bytes"),
        io.get("write_bytes"),
        quota.get("nr_periods"),
        quota.get("nr_throttled"),
        quota.get("throttled_usec"),
    )


class Pulse:
    """A second, separately bounded channel. Only the diagnostic sampler writes it."""

    def __init__(self, trace: Timeline, limit: int = 1024) -> None:
        if not 1 <= limit <= 8192:
            raise ValueError("Invalid sample limit")
        self.trace = trace
        self.limit = limit
        self.rows: list[Counters] = []
        self.dropped = 0

    def sample(self) -> None:
        """Skip both storage and reading once full."""
        if len(self.rows) < self.limit:
            self.rows.append(capture(self.trace))
        else:
            self.dropped += 1
