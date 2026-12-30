"""Instrument real boundaries in an isolated offline runner only.

Hooks are process-wide. Always drain the loop and all submitted work before
exit. Measurements with these hooks belong to separate diagnostic trials.
"""

from __future__ import annotations

import asyncio
import itertools
import json
import sqlite3
from collections.abc import Awaitable, Callable, Coroutine, Iterable, Iterator
from concurrent.futures import Executor
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
from types import SimpleNamespace, TracebackType
from typing import TYPE_CHECKING, Any, Literal, ParamSpec, TypeVar
from unittest.mock import patch

import bot
import flow
import presentation
import storage
import structure
from aureole import portrait as room
from jadeweave import anatomy, portrait
from lab.trace import Phase, Timeline
from lab.transport import Messages
from vesper import media

if TYPE_CHECKING:
    from sqlite3 import _Parameters

_P = ParamSpec("_P")
_T = TypeVar("_T")


def _timed(trace: Timeline, phase: Phase, fn: Callable[_P, _T]) -> Callable[_P, _T]:
    def measure(*args: _P.args, **kwargs: _P.kwargs) -> _T:
        with trace.span(phase):
            return fn(*args, **kwargs)

    return measure


def _waiting(trace: Timeline, phase: Phase, fn: Callable[_P, Awaitable[_T]]) -> Callable[_P, Awaitable[_T]]:
    async def measure(*args: _P.args, **kwargs: _P.kwargs) -> _T:
        with trace.span(phase):
            return await fn(*args, **kwargs)

    return measure


def _operation(sql: str) -> Phase:
    # Never use SQLite's expanded trace callback. Inspect the verb only.
    words = sql[:64].upper().split()
    if not words:
        return Phase.SQL_READ
    if words[0] == "PRAGMA" and len(words) > 1 and words[1].startswith("WAL_CHECKPOINT"):
        return Phase.SQL_CHECKPOINT
    if words[0] in ("SELECT", "PRAGMA", "EXPLAIN"):
        return Phase.SQL_READ
    if words[0] == "BEGIN":
        return Phase.SQL_BEGIN
    if words[0] in ("COMMIT", "END"):
        return Phase.SQL_COMMIT
    if words[0] == "ROLLBACK":
        return Phase.SQL_ROLLBACK
    return Phase.SQL_WRITE


@contextmanager
def connections(trace: Timeline) -> Iterator[None]:
    """Time connection calls including real context-manager commits.

    Count calls, not rows, trigger programs or fetches of remaining results.
    A BEGIN IMMEDIATE interval includes any busy wait. No busy handler,
    isolation mode, timeout or synchronous pragma is changed here.
    """
    original = sqlite3.connect

    class Measured(sqlite3.Connection):
        def execute(self, sql: str, parameters: _Parameters = (), /) -> sqlite3.Cursor:
            with trace.span(_operation(sql)):
                return super().execute(sql, parameters)

        def executemany(self, sql: str, parameters: Iterable[_Parameters], /) -> sqlite3.Cursor:
            with trace.span(_operation(sql)):
                return super().executemany(sql, parameters)

        def __exit__(
            self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None, /
        ) -> Literal[False]:
            if not self.in_transaction:
                return super().__exit__(kind, exc, tb)
            with trace.span(Phase.SQL_ROLLBACK if kind else Phase.SQL_COMMIT):
                return super().__exit__(kind, exc, tb)

        commit = _timed(trace, Phase.SQL_COMMIT, sqlite3.Connection.commit)
        rollback = _timed(trace, Phase.SQL_ROLLBACK, sqlite3.Connection.rollback)
        backup = _timed(trace, Phase.BACKUP, sqlite3.Connection.backup)

    def connect(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        return original(*args, factory=Measured, **kwargs)

    with patch.object(sqlite3, "connect", connect):
        yield


def _workers(trace: Timeline, hooks: ExitStack) -> None:
    loop = asyncio.get_running_loop()
    submit = loop.run_in_executor
    numbers = itertools.count(1)
    animation = ContextVar("animation", default=False)
    read = bot.EpiphyteClient._read_portrait
    render = flow.RenderCache._render
    optional = flow.RenderCache.try_animation

    def dispatch(executor: Executor | None, fn: Callable[..., _T], *args: object) -> asyncio.Future[_T]:
        job, group = next(numbers), trace.ordinal

        def run() -> _T:
            with trace.bind(group), trace.span(Phase.WORKER, job):
                return fn(*args)

        if animation.get():
            trace.point(Phase.ADMIT, 1)
        trace.point(Phase.SUBMIT, job)
        return submit(executor, run)

    async def reader(client: bot.EpiphyteClient, fn: Callable[[], _T]) -> _T:
        return await read(client, _timed(trace, Phase.READING, fn))

    def painter(cache: flow.RenderCache, key: bytes, fn: Callable[[], bytes]) -> Coroutine[Any, Any, bytes]:
        # Called synchronously after a cache miss reserves its key.
        trace.point(Phase.ADMIT)
        return render(cache, key, _timed(trace, Phase.RENDER, fn))

    async def animate(
        cache: flow.RenderCache, fn: Callable[[], _T], *, guard: flow.AnimationGuard | None = None
    ) -> _T | None:
        token = animation.set(True)
        try:
            with trace.span(Phase.ANIMATION):
                return await optional(cache, fn, guard=guard)
        finally:
            animation.reset(token)

    hooks.enter_context(patch.object(loop, "run_in_executor", dispatch))
    hooks.enter_context(patch.object(bot.EpiphyteClient, "_read_portrait", reader))
    hooks.enter_context(patch.object(flow.RenderCache, "_render", painter))
    hooks.enter_context(patch.object(flow.RenderCache, "try_animation", animate))


@contextmanager
def observe(trace: Timeline) -> Iterator[None]:
    """Observe one disposable event loop, its SQLite connections and worker threads."""
    cls = bot.EpiphyteClient
    offer = flow.Outbox.offer
    deliver = cls._deliver
    visits = itertools.count(30_001)
    lock_for = cls._guild_db_lock
    acquire = asyncio.Lock.acquire
    tracked: set[asyncio.Lock] = set()

    def db_lock(client: bot.EpiphyteClient, guild: int) -> asyncio.Lock:
        lock = lock_for(client, guild)
        tracked.add(lock)
        return lock

    async def lock_wait(lock: asyncio.Lock) -> bool:
        if lock not in tracked:
            return await acquire(lock)
        with trace.span(Phase.DB_WAIT):
            return await acquire(lock)

    def request(box: flow.Outbox, guild: int) -> bool:
        accepted = offer(box, guild)
        trace.point(Phase.QUEUE, len(box.queue))
        return accepted

    async def delivery(client: bot.EpiphyteClient, guild: int) -> None:
        trace.point(Phase.QUEUE, len(client._outbox.queue))
        with trace.bind(next(visits)), trace.span(Phase.OUTBOX, len(client._outbox.active)):
            await deliver(client, guild)

    def sync(owner: object, name: str, phase: Phase) -> None:
        hooks.enter_context(patch.object(owner, name, _timed(trace, phase, getattr(owner, name))))

    with ExitStack() as hooks:
        _workers(trace, hooks)
        hooks.enter_context(connections(trace))
        hooks.enter_context(patch.object(cls, "_guild_db_lock", db_lock))
        hooks.enter_context(patch.object(asyncio.Lock, "acquire", lock_wait))
        hooks.enter_context(patch.object(flow.Outbox, "offer", request))
        hooks.enter_context(patch.object(cls, "_deliver", delivery))
        hooks.enter_context(
            patch.object(cls, "_render_bytes", _waiting(trace, Phase.MEDIA, cls._render_bytes))
        )
        hooks.enter_context(
            patch.object(cls, "metabolic_tick", _waiting(trace, Phase.TICK, cls.metabolic_tick))
        )
        hooks.enter_context(
            patch.object(cls, "_store_tick", _waiting(trace, Phase.STORE_TICK, cls._store_tick))
        )
        sync(Messages, "wrote", Phase.MOCK)
        sync(storage.Storage, "save_tick", Phase.SAVE)
        sync(storage.Storage, "_guard", Phase.GUARD)
        sync(storage.Storage, "_decode", Phase.DECODE)
        sync(cls, "_drawing", Phase.SNAPSHOT)
        sync(cls, "_fold_year", Phase.PUBLISH)
        sync(structure, "grow", Phase.ADVANCE)
        sync(structure, "validate", Phase.VALIDATE)
        sync(structure, "validate_step", Phase.VALIDATE)
        sync(structure, "serialize", Phase.SERIALISE)
        if hasattr(storage, "body_json"):
            sync(storage.body_json, "encode", Phase.SERIALISE)
        codec = SimpleNamespace(loads=json.loads, dumps=_timed(trace, Phase.SERIALISE, json.dumps))
        hooks.enter_context(patch.object(storage, "json", codec))
        sync(flow, "fingerprint", Phase.KEY)
        sync(bot, "build_plant_embed", Phase.LITERATURE)
        sync(bot, "build_instrument_embed", Phase.INSTRUMENT)
        sync(presentation, "alt_text", Phase.ALT)
        sync(anatomy, "analyse", Phase.ANALYSE)
        sync(anatomy, "project", Phase.PROJECT)
        sync(portrait, "arrange", Phase.ARRANGE)
        sync(portrait, "expose", Phase.RASTER)
        sync(room, "paint", Phase.COMPOSE)
        sync(room, "encode", Phase.PNG)
        sync(media, "encode", Phase.GIF)
        hooks.enter_context(trace.collections())
        yield
