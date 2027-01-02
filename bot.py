"""Epiphyte — a Discord bot that grows a single plant per server.

One scheduler checks eligible observation intervals. Each observed hour earns
a life-step, even when public delivery is delayed. Death, the bare phase and a
mutated successor all share the same persistent timeline and living message.
A first binding starts the organism. Eligible human messages anywhere visible
in the guild water it. Private snapshots read the current projection.

Growth is gated by moisture, and moisture is subject to the per-person
diminishing returns from Phase 3, so spam cannot farm a big tree.

Phase 15 adds one more signal, reactions, but wires it in a deliberately
different shape from breadth and rhythm: ``on_raw_reaction_add`` tops up a
reactor's presence weight (the same anti-farmed, per-person diminishing-returns
shape watering itself uses — see ``_commit_input``), a self-reaction
counts for nothing, and the guild's current reaction warmth
(``_guild_reaction_warmth``, read the same way author breadth is) is handed to
``structure.grow`` every tick — but that value only ever gets *used* on the one
step a bloom already earned by Phase 9's gate begins, becoming that bloom's
fixed vividness for its whole duration. It is never a second gate on bloom
itself, and it never touches growth, branching or moisture.

Phase 16 adds a fourth: threads. ``on_message`` also records activity in any
thread it fires for, and ``on_thread_create`` records a thread's creation
instant when the owner can be verified — both standard, non-privileged events, no new intent.
``_guild_thread_depth`` aggregates that per-thread activity into how many
currently-live threads clear ``structure.thread_qualifies`` (genuinely
multi-participant, not a burst, not a monologue) and hands the resulting
``structure.thread_depth`` reading into every tick's growth step alongside
breadth and rhythm — a channel whose conversations regularly spin off into
sustained threads grows a more deeply nested branch structure than one whose
activity stays flat, at the same size and the same crown width.

Phase 17 adds a fifth, and the quietest: time spent together in voice channels.
``on_voice_state_update`` — like every event above, a standard gateway event,
and already covered by ``discord.Intents.default()``, which enables
``voice_states`` (only ``members``, ``presences`` and ``message_content`` are
privileged, and all three stay off) — tracks who is *audibly* in each voice
channel, and time only accrues while at least ``structure.VOICE_MIN_AUDIBLE``
people are audible in the same one, so idling alone earns nothing. Each
``structure.VOICE_CREDIT_SECONDS`` of that shared time becomes one credit
through the same per-person diminishing-returns window watering uses. The
resulting reading (``_voice_activity``, read the same way author breadth and
reaction warmth are) never reaches ``structure.grow`` at all: it is handed to
``render.render``, where it draws the plant's root system and thickens its trunk
base. That is what makes it independent of breadth, rhythm and thread depth by
construction rather than by calibration — it shares no term with any of them.

Phase 19 adds no signal at all, and is the first phase that does not: it adds a
second *picture*. ``advance_life`` folds each tick into its calendar year's
record (``_fold_year``) — the observed ticks, the vitality they ran at, and the
wood that tick's dieback killed — because none of the tables above reach back
further than weeks and a tree ring needs a whole finished year. Once a year, for
one day, ``_cross_section`` hands those finished years to ``render.render_rings``
and the living message shows the inside of the trunk instead of the plant. The
window needs no stored anniversary: the current year's own tick count is how long
ago that year turned. Nothing here touches growth, moisture or any signal — it is
the same data the plant already lived through, read backward.

Phase 20 adds the smallest thing in the whole project, and adds no signal
either: the wind. ``on_typing`` — the highest-frequency event here, and, like
all of the above, a standard non-privileged one — writes a single timestamp per
guild, and ``_wind`` turns it into a bool the renderer leans the crown by while
it lasts. Nothing is stored, nothing accumulates, nothing is pruned, and no
render happens that was not going to happen anyway: a gust only shows in the
heartbeat, a ``/plant`` snapshot or a re-anchor that fell inside it. It is the
plant's weather, not its life.

Everything the plant says about itself, it says in the first person: the living
message's heading and text are spoken by ``voice``, which reads them from the
body and the moisture. Where those words land — the accent colour, which
instruments stand beside them, whether the picture leads or accompanies them —
is decided by ``presentation``, from the same state. Operational replies —
permissions, an unreachable channel, the setup notice, ``/help`` — deliberately
stay plain and hold one fixed colour, so nobody has to read poetry to find out
what broke. See "Die Stimme der Pflanze" and "Präsentation" in ``CLAUDE.md``.

This module is the thin Discord adapter: client, commands, events, the scheduler
wiring and the living-message I/O. The interesting computation lives in the pure
``moisture``, ``structure``, ``voice`` and ``presentation`` modules; ``render``
isolates the Pillow drawing and ``storage`` the SQLite persistence.
"""

from __future__ import annotations

import asyncio
import contextlib
import datetime
import hashlib
import io
import logging
import math
import os
import random
import re
import secrets
import signal
import sqlite3
import threading
import time
from collections import OrderedDict
from collections.abc import AsyncIterator, Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import dataclass, replace
from functools import partial
from typing import Literal, NamedTuple, TypeVar

import aiohttp
import discord
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from discord import app_commands
from discord.ext import tasks

import aureole
import flow
import identity
import ledger
import moisture
import observation
import presentation
import render
import storage
import structure
import vesper
import voice
from jadeweave import leaves
from ledger import Person
from vesper import media

_log = logging.getLogger("epiphyte")
_Reading = TypeVar("_Reading")

#: Name of the required environment variable holding the bot token.
TOKEN_ENV = "EPIPHYTE_TOKEN"
#: Name of the optional environment variable holding the test guild id.
GUILD_ENV = "EPIPHYTE_GUILD_ID"
#: Process-wide release after client review. Only the exact value "1" enables GIFs.
GIF_ENV = "EPIPHYTE_VESPER_GIF"
#: Container restarts require a separately commissioned installation.
EXISTING_ENV = "EPIPHYTE_REQUIRE_EXISTING"
#: Optional operator log. One timer and one five-minute window, no event records.
HEALTH_ENV = "EPIPHYTE_HEALTH_LOG"
HEALTH_WINDOW = 300.0
HEALTH_SAMPLE = 1.0

#: Observed seconds per biological step, shared by the timeline and panels.
TICK_INTERVAL_SECONDS = observation.STEP

#: How many ticks a fully dead plant lingers as a bare grey body before a
#: successor germinates in its place — a short, visible dead phase.
DEAD_PHASE_TICKS = 3

#: Presence weight below which an author's recorded row is dropped as negligible.
#: Checked once per metabolic tick alongside the breadth calculation, so the
#: author_presence table (and its in-memory mirror) stays bounded to genuinely
#: still-relevant recent voices rather than growing with every person who has
#: ever posted once, long after their presence has decayed away.
AUTHOR_PRESENCE_PRUNE_FLOOR = 0.01

#: Most distinct threads one guild's ``_thread_activity`` cache (and the
#: matching rows in storage) will hold onto at once. Every other per-guild
#: cache is naturally bounded — author/reactor/voice presence by how many
#: genuine Discord accounts have shown up recently, daily_activity by a fixed
#: number of calendar-day buckets — but a thread id is free for one member to
#: mint: ``on_thread_create`` fires for every thread regardless of whether it
#: will ever clear ``structure.thread_qualifies``. Once a guild is at the
#: ceiling, a brand-new thread is simply not recorded until
#: ``_guild_thread_depth``'s once-a-tick pruning ages an old one out — the
#: same trade :data:`structure.THREAD_RECENCY_SECONDS` already makes for
#: staleness, just also bounding count. Far above
#: :data:`structure.THREAD_DEPTH_SATURATION_THREADS` (3), so no guild's
#: genuine thread habit is ever the thing that hits it.
MAX_TRACKED_THREADS_PER_GUILD = 300

#: Seconds in a whole day — the bucket size structure.day_bucket() groups
#: messages into for structure.temporal_rhythm().
DAY_SECONDS = 24 * 60 * 60

#: How many ticks after a calendar year turns the plant shows its cross-section
#: instead of itself. Twenty-four — one real day at one tick an hour.
#:
#: This constant is also the whole trigger, and it needs no stored anniversary
#: date to be one: ``yearly_ring`` counts the ticks observed in each year, so the
#: current year's count *is* how long ago that year began, and a window defined
#: as "while that count is still small" opens exactly once per year and closes by
#: itself. Nothing has to be persisted to remember whether the cross-section has
#: already been shown — the same "the state is the key" property the plant's
#: words rely on (see ``CLAUDE.md``, "Tick-Stabilität").
#:
#: A bot that was down when the year turned shows it late rather than not at all,
#: because the count starts at the first tick actually observed. That is the
#: deliberate trade: the record is worth more shown a week late than missed for a
#: year. A day is long enough that nobody who opens the server that day misses
#: it, and short enough that it never becomes the plant's normal face.
RING_DISPLAY_TICKS = 24

#: Attachment filename referenced by the embed's image.
PLANT_IMAGE_FILENAME = "plant.png"

#: Reply to any command that would act on a guild whose stored plant could not be
#: loaded (see :meth:`EpiphyteClient.is_quarantined`). Plain register: this is an
#: operational fault, and the one thing the reader needs to know is that nothing
#: was lost and nothing will be planted over it.
QUARANTINE_MESSAGE = (
    "This server's plant couldn't be loaded when the bot last started, so it has "
    "been set aside exactly as it was instead of risking it. Nothing has been "
    "changed or deleted, and no new plant will be started in its place. The "
    "problem is recorded in the bot's logs for its maintainer; there is nothing "
    "you need to do."
)

#: Reply when a command fails for a reason nobody planned for. Plain register,
#: and only what the reader can act on: it was not their fault, the plant is not
#: affected by a failed command, and where the details went.
COMMAND_FAILED_MESSAGE = (
    "Something went wrong on Epiphyte's side and this command couldn't finish. "
    "The plant isn't affected by it and keeps growing on its own. Try again in "
    "a minute; if it keeps failing, the details are in the bot's logs for its "
    "maintainer."
)

#: Key in :attr:`discord.Interaction.extras` a command sets once its real reply
#: has been delivered, so :func:`on_command_error` never follows a finished
#: answer with an error message about something that happened afterwards.
ANSWERED_EXTRA = "epiphyte_answered"

#: Channel permissions the living message needs, as ``(Permissions attribute,
#: the name Discord's own settings show)``. Viewing the channel, posting, the
#: embed itself and the attached picture — editing its own message needs nothing
#: further. Read back to moderators by those names, so they can find the toggle.
LIVING_MESSAGE_PERMISSIONS: tuple[tuple[str, str], ...] = (
    ("view_channel", "View Channel"),
    ("send_messages", "Send Messages"),
    ("embed_links", "Embed Links"),
    ("attach_files", "Attach Files"),
)

#: Nord accent used for the /help embeds. Operational surfaces hold one fixed
#: colour on purpose: unlike the living message, they are not a readout of
#: anything, and somebody reading them wants an explanation, not a mood.
HELP_EMBED_COLOR = presentation.PLAIN_ACCENT

#: Project repository, credited once in /help.
REPO_URL = "https://github.com/timur-manjosov/epiphyte"

#: How long every button view (``/help``'s pages, ``/plant``'s readings toggle,
#: the germination confirmation) stays live before greying itself out: long
#: enough to read a panel and turn it back over, far short of the fifteen
#: minutes after which Discord stops accepting edits to the response at all.
VIEW_TIMEOUT_SECONDS = 180
#: ``/plant``'s toggle timeout, under the name ``CLAUDE.md`` (Phase 21) uses for it.
PLANT_VIEW_TIMEOUT_SECONDS = VIEW_TIMEOUT_SECONDS

#: Minimum spacing between one person's ``/plant`` calls. Its most expensive path
#: (``reanchor_channel_message``: delete + render + repost + a full-state write)
#: is otherwise callable in as tight a loop as Discord's own rate limit allows,
#: with nothing else in the bot slowing it down. Keyed on the user alone, not
#: per guild: a per-guild cooldown would let one person multiply that cost by
#: round-robining the same command across every guild they share with the bot.
PLANT_COMMAND_COOLDOWN_SECONDS = 5.0

# --- the shutdown budget -------------------------------------------------------
#
# Docker sends SIGKILL ten seconds after SIGTERM. Every phase of a shutdown is a
# deadline measured from the same instant, the moment the signal handler runs
# (or the first close(), when something other than a signal ends the bot), so
# no phase can stack on top of another:
#
#   0.0 s  signal received; close() begins
#   <= 2.0 s  an in-flight tick has finished its current guild, or is left behind
#   <= 4.5 s  close() is done: database closed and checkpointed, gateway closed
#             (or abandoned; the database is closed before the gateway either way)
#   <= 5.0 s  ... except for the one wait the deadline cannot cut: the final
#             checkpoint is a synchronous call on the event loop, and begun just
#             before 4.5 s it may wait SHUTDOWN_CHECKPOINT_BUSY_SECONDS for
#             another process's reader before giving up
#   <= 5.5 s  on the abandoned path, the HTTP session is closed too
#   <= 5.5 s  the gateway task has returned, or is cancelled (its own deadline
#             has passed by then, so it is not waited for)
#   <= 6.0 s  the process has exited, even if a worker thread (a render) is still
#             busy. If a database owner has stalled instead, exit 1. SQLite
#             recovers from the last commit on the next open.
#
# No other call on the shutdown path blocks the loop on a lock: closing a guild
# connection never checkpoints (the shared connection is still open), and closing
# the shared one last checkpoints without waiting for anyone, so it costs only
# the I/O of whatever the explicit checkpoint could not fold back.
#
# 6 s worst case leaves 4 s of margin to Docker's SIGKILL.

#: Deadline (from the start of shutdown) for an in-flight metabolic tick to
#: finish its current guild. The tick stops between guilds once shutdown has
#: begun, so this only has to cover one guild's step and message edit.
SHUTDOWN_TICK_GRACE_SECONDS = 2.0
#: Deadline for the whole of :meth:`EpiphyteClient.close`. The gateway close
#: alone may otherwise wait up to discord.py's 30 s websocket close timeout.
SHUTDOWN_CLOSE_SECONDS = 4.5
#: How long the HTTP session gets to close when the deadline above cut off
#: discord.py's own close, which would have closed it.
SHUTDOWN_HTTP_CLOSE_SECONDS = 0.5
#: How long the final WAL checkpoint may wait for another connection's read
#: transaction (a backup, a pre-deploy check) before it gives up. SQLite's own
#: default is five seconds, a wait no asyncio deadline can interrupt.
SHUTDOWN_CHECKPOINT_BUSY_SECONDS = 0.5
#: Deadline for the gateway task to return after close().
SHUTDOWN_GATEWAY_SECONDS = 5.0
#: Deadline for the process to exit. Worker threads still running then are not
#: waited for (:func:`main` exits without joining them).
SHUTDOWN_BUDGET_SECONDS = 6.0
#: The signals that begin a shutdown: Docker's SIGTERM, and Ctrl-C.
SHUTDOWN_SIGNALS = (signal.SIGTERM, signal.SIGINT)
#: Name prefix of the worker threads every ``asyncio.to_thread`` call runs on,
#: so :func:`main` can tell them apart at exit.
WORKER_THREAD_PREFIX = "epiphyte-worker"

#: How often the bot's presence rotates to its next in-fiction status line.
PRESENCE_ROTATE_MINUTES = 10

#: Discord's activity type per activity kind named in :data:`voice.PRESENCE_LINES`.
#: The lines themselves live with the rest of the plant's speech in ``voice``,
#: which stays free of ``import discord``; this is the one mapping that needs both.
ACTIVITY_TYPES: dict[str, discord.ActivityType] = {
    "playing": discord.ActivityType.playing,
    "watching": discord.ActivityType.watching,
    "listening": discord.ActivityType.listening,
}


@dataclass
class WateringWindow:
    """A person's diminishing-returns window.

    ``window_start`` is when the current window began; ``count`` is how many
    times the person has contributed within it. Mirrored after the committed
    event and restored on startup.
    """

    window_start: float
    count: int


@dataclass
class VoiceSession:
    """Who is currently audible in one voice channel, and since when.

    ``audible`` holds the user ids that pass :func:`structure.voice_is_audible`
    right now; ``since`` is the moment that set last changed (or was last
    settled), so the interval between then and now is one stretch during which
    the room's headcount was constant — which is exactly what
    :func:`structure.shared_voice_seconds` needs to judge.

    Kept in memory only, like :class:`WateringWindow`. A restart therefore
    forgets any call in progress and starts counting again from the next voice
    event; against a week-long presence half-life that loses at most one
    session's fragment, and rebuilding it would mean reading the guild's voice
    channel membership on startup, which is a good deal more machinery than the
    inaccuracy is worth.
    """

    audible: set[Person]
    since: float


def missing_permissions(permissions: discord.Permissions) -> list[str]:
    """Names of the :data:`LIVING_MESSAGE_PERMISSIONS` that ``permissions`` lacks, in order."""
    return [label for attribute, label in LIVING_MESSAGE_PERMISSIONS if not getattr(permissions, attribute)]


def _bold_list(labels: list[str]) -> str:
    """``**A**``, ``**A** and **B**``, ``**A**, **B** and **C**``."""
    bold = [f"**{label}**" for label in labels]
    return bold[0] if len(bold) == 1 else ", ".join(bold[:-1]) + " and " + bold[-1]


def permission_warning(channel: discord.TextChannel) -> str | None:
    """A plain warning naming exactly what the bot cannot do in ``channel``, or ``None``.

    Read from the bot's own resolved permissions there, so it needs no API call.
    Binding still goes ahead when something is missing — the plant is a
    server-wide organism and the channel only its window (see ``CLAUDE.md``,
    "Geltungsbereich") — and the living message appears by itself on the first
    tick after the permission is granted.
    """
    me = channel.guild.me
    if me is None:
        return None
    missing = missing_permissions(channel.permissions_for(me))
    if not missing:
        return None
    return (
        f"⚠️ The bot is currently missing {_bold_list(missing)} in {channel.mention}, "
        "so the plant won't be visible there until that's fixed. Nothing else needs "
        "to be done: it appears on its own once the bot can post there."
    )


def _quarter(wall: float) -> int:
    """Map this reading's UTC date to four phases, without rounding into tomorrow."""
    observation.timestamp(wall)
    date = datetime.datetime.fromtimestamp(math.floor(wall), datetime.UTC)
    return (date.month - 1) // 3


class _Drawing(NamedTuple):
    """Everything the key and the painter need. No raw clock or viewer identity."""

    plant: structure.Structure
    water: float
    voice: float
    rings: tuple[structure.Ring, ...]
    wind: bool
    phase: int


class _Anchor(NamedTuple):
    """The observation session and exact destination seen by a private viewer."""

    epoch: object | None
    channel: int | None
    message: int | None


class _Appearance(NamedTuple):
    """Source sample and discrete features. Natural decay continues during an edit."""

    sample: tuple[float, float, float]
    spread: float
    wind: bool
    stage: moisture.Stage
    parched: bool
    fans: int
    guest_fans: int


@dataclass(slots=True)
class _Window:
    """Only small values live past the edit, never frames or a strong body reference."""

    moment: vesper.Moment
    verified: float
    guard: flow.AnimationGuard
    appearance: _Appearance | None = None


def _describe(drawing: _Drawing) -> tuple[bytes, discord.Embed, str]:
    """Read the same immutable snapshot for either surface, off the event loop."""
    return (
        flow.fingerprint(*drawing),
        build_plant_embed(drawing.water, drawing.plant, drawing.rings),
        presentation.alt_text(drawing.plant, drawing.water, drawing.rings),
    )


def _plant_file(png: bytes, description: str) -> discord.File:
    """Attach the portrait with the description from the same reading."""
    return discord.File(io.BytesIO(png), filename=PLANT_IMAGE_FILENAME, description=description)


def _attached(message: discord.Message, filename: str, mime: str | None, alt: bytes | None) -> bool:
    """Check the exact attachment metadata. A missing type needs separate PNG evidence."""
    if len(message.attachments) != 1:
        return False
    item = message.attachments[0]
    return (
        item.filename == filename
        and getattr(item, "content_type", None) == mime
        and isinstance(getattr(item, "description", None), str)
        and flow.digest(item.description) == alt
    )


def _matches_panel(reply: discord.Message, expected: discord.Embed) -> bool:
    """Check the public words and reference. The media also needs its own proof."""
    if len(getattr(reply, "embeds", ())) != 1:
        return False
    panel = reply.embeds[0]
    if (
        panel.title != expected.title
        or panel.description != expected.description
        or panel.colour != expected.colour
        or panel.footer.text != expected.footer.text
        or [(f.name, f.value, f.inline) for f in panel.fields]
        != [(f.name, f.value, f.inline) for f in expected.fields]
    ):
        return False
    url = panel.image.url
    if not reply.attachments:
        return (
            expected.image.url == "attachment://plant.png"
            and hasattr(reply, "channel")
            and _local_png(url, reply.channel.id)
        )
    if len(reply.attachments) != 1:
        return False
    if url == expected.image.url:
        return True
    # Discord can expand the URI to a signed CDN link. Only the query
    # may change. A different attachment can have exactly the same name.
    if not url or not url.startswith("https://"):
        return False
    item = reply.attachments[0]
    path = url.partition("?")[0]
    return any(path == link.partition("?")[0] for link in (item.url, item.proxy_url))


def _own_message(
    reply: discord.Message | None,
    author: discord.ClientUser | None,
    channel: int,
    expected: int | None = None,
) -> bool:
    """Only accept an identified post by this bot, at the requested ID for edits."""
    return (
        reply is not None
        and identity.snowflake(reply.id)
        and (expected is None or reply.id == expected)
        and author is not None
        and reply.author.id == author.id
        and getattr(reply, "webhook_id", None) is None
        and (not hasattr(reply, "channel") or reply.channel.id == channel)
    )


def _confirmed_portrait(
    reply: discord.Message,
    embed: discord.Embed,
    filename: str,
    mime: str,
    alt: bytes | None,
    data: bytes | None,
) -> bool:
    """Check every available field, including length when we have the file."""
    return (
        _attached(reply, filename, mime, alt)
        and (data is None or reply.attachments[0].size == len(data))
        and _matches_panel(reply, embed)
    )


# Only an original Discord upload can be read. Never follow a proxy, a
# transformed image, a different channel or an arbitrary embed URL.
_PNG_URL = re.compile(
    r"https://cdn\.discordapp\.com/attachments/([1-9][0-9]{0,18})/([1-9][0-9]{0,18})/plant\.png"
    r"(?:\?ex=[0-9a-f]{8}&is=[0-9a-f]{8}&hm=[0-9a-f]{64}&?)?"
)
# A 480 x 600 RGBA canvas is 1,152,000 bytes before PNG framing.
_PNG_LIMIT = 2 * 1024 * 1024


class _MissingPortraitDescription(OSError):
    """Distinguish a missing accessibility proof without logging any payload."""


def _local_png(url: str | None, channel: int, attachment: int | None = None) -> bool:
    match = _PNG_URL.fullmatch(url) if isinstance(url, str) else None
    return (
        match is not None
        and int(match[1]) == channel
        and identity.snowflake(int(match[2]))
        and (attachment is None or int(match[2]) == attachment)
    )


async def _read_png(url: str, channel: int, attachment: int | None) -> bytearray:
    """One bounded, credential-free read. Never propagate a signed URL in an error."""
    if not _local_png(url, channel, attachment):
        raise OSError("Untrusted portrait reference")
    try:
        async with (
            aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=4, sock_connect=2),
                cookie_jar=aiohttp.DummyCookieJar(),
                auto_decompress=False,
                trust_env=False,
            ) as session,
            session.get(url, allow_redirects=False, headers={"Accept-Encoding": "identity"}) as response,
        ):
            length = response.content_length
            if (
                response.status != 200
                or response.content_type != "image/png"
                or "Content-Range" in response.headers
                or "Content-Encoding" in response.headers
                or (length is not None and not 0 < length <= _PNG_LIMIT)
            ):
                raise OSError
            data = bytearray()
            async for part in response.content.iter_chunked(64 * 1024):
                if len(data) + len(part) > _PNG_LIMIT:
                    raise OSError
                data.extend(part)
            if not data or (length is not None and len(data) != length):
                raise OSError
            return data
    except (aiohttp.ClientError, OSError, ValueError):
        raise OSError("Incomplete portrait verification") from None


def _can_attach(channel: discord.TextChannel) -> bool:
    """Stay on the ordinary recovery path when local permissions are in doubt."""
    me = channel.guild.me
    return me is not None and not missing_permissions(channel.permissions_for(me))


def _panel(embed: discord.Embed, filename: str) -> bytes:
    return flow.digest(("panel/v1", embed.to_dict(), filename))


class _Once(discord.File):
    """Check at dispatch, after library rate-limit waits. Never rewind for a retry."""

    def __init__(self, data: bytes, description: str, valid: Callable[[], bool]) -> None:
        super().__init__(io.BytesIO(data), filename=media.FILENAME, description=description)
        self._valid: Callable[[], bool] | None = valid

    def reset(self, *, seek: int | bool = True) -> None:
        # discord.py 2.7.1 calls reset(seek=attempt) before each request.
        check, self._valid = self._valid, None
        if seek or check is None or not check():
            raise OSError("Expired or already attempted opening")


class _Opening(NamedTuple):
    """One edit, never a cache entry or a new message."""

    data: bytes
    image: bytes
    content: bytes
    embed: discord.Embed
    description: str

    def file(self, valid: Callable[[], bool]) -> discord.File:
        return _Once(self.data, self.description, valid)

    def receipt(self, wall: float) -> ledger.Receipt:
        return ledger.Receipt(
            "sent",
            self.image,
            self.content,
            _panel(self.embed, media.FILENAME),
            flow.digest(self.description),
            wall,
        )


def _animate(reading: _Drawing, kind: str, check: Callable[[], None] = vesper.no_deadline) -> _Opening | None:
    """Make the complete replacement from one immutable reading on a render worker."""
    if reading.rings:
        return None
    check()
    data = media.animate(
        reading.plant, reading.water, reading.voice, reading.wind, reading.phase, kind, check
    )
    if not data:
        return None
    check()
    static, embed, description = _describe(reading)
    embed.set_image(url=f"attachment://{media.FILENAME}")
    return _Opening(
        data,
        media.fingerprint(static, kind),
        hashlib.sha256(data).digest(),
        embed,
        presentation.motion_alt(description, kind),
    )


def _moisture_now(state: storage.GuildState, now: float) -> float:
    """The guild's moisture decayed from its last sample to ``now``, for display.

    Every surface that shows the plant renders it from this, so the living
    message (refreshed by the tick, or re-anchored by ``/plant``) and the
    ``/plant`` snapshot always show the same moment the same way. Display only:
    nothing here is written back.
    """
    return moisture.decay(state.moisture, now - state.last_update)


def _audible_channel_id(state: discord.VoiceState, afk_channel_id: int | None) -> int | None:
    """Return the voice channel this state counts as audibly present in, else ``None``.

    The whole judgement is :func:`structure.voice_is_audible`'s; this only maps
    Discord's four separate flags onto its two. Each pair is OR'd because the
    self-set and the server-set flag mean the same thing here — someone muted by
    a moderator contributes exactly as much to a conversation as someone who
    muted themselves, which is nothing.
    """
    channel = state.channel
    if channel is None:
        return None
    audible = structure.voice_is_audible(
        connected=True,
        muted=state.mute or state.self_mute or getattr(state, "suppress", False) is True,
        deafened=state.deaf or state.self_deaf,
        in_afk_channel=afk_channel_id is not None and channel.id == afk_channel_id,
    )
    return channel.id if audible else None


def _pour(panel: presentation.Panel) -> discord.Embed:
    """Turn a composed :class:`presentation.Panel` into the Discord object it describes.

    The only function in this module that knows what an embed is. Every decision
    worth making — the accent colour, which instruments appear, whether the picture
    leads or accompanies, the footer — was already made in :mod:`presentation` as a
    pure function of the plant's state, so it is testable without Discord; this is
    the pour and nothing else. Shared by both panels, which is what guarantees the
    two faces of ``/plant`` differ only in what :mod:`presentation` decided they
    differ in.
    """
    embed = discord.Embed(title=panel.title, description=panel.body, color=panel.accent)
    for field in panel.fields:
        embed.add_field(name=field.name, value=field.value, inline=True)
    if panel.image is presentation.ImagePlacement.THUMBNAIL:
        embed.set_thumbnail(url=f"attachment://{PLANT_IMAGE_FILENAME}")
    else:
        embed.set_image(url=f"attachment://{PLANT_IMAGE_FILENAME}")
    embed.set_footer(text=panel.footer)
    return embed


def build_plant_embed(
    moisture_value: float,
    plant: structure.Structure,
    rings: tuple[structure.Ring, ...] = (),
) -> discord.Embed:
    """Build the ambient embed: the full-size plant, and what it has to say.

    This is what the living channel message wears on every heartbeat, and what
    ``/plant`` opens on. It carries no instrument row — see
    :func:`presentation.compose` for why, and for the single exception (the
    once-a-year cross-section) that keeps one.

    ``rings`` is non-empty only during that window, in which the attached image is
    the plant's cross-section rather than the plant (see
    :meth:`EpiphyteClient._cross_section`); the frame that goes around it is
    :mod:`presentation`'s decision as usual, not this function's.
    """
    return _pour(presentation.compose(plant, moisture_value, TICK_INTERVAL_SECONDS, rings))


def build_instrument_embed(
    moisture_value: float,
    plant: structure.Structure,
    rings: tuple[structure.Ring, ...] = (),
) -> discord.Embed:
    """Build the readings embed: the same plant, measured rather than listened to.

    Only ever reached from the button on ``/plant``'s ephemeral response — the
    living channel message has no path to this function at all, by design. Takes
    the same arguments as :func:`build_plant_embed` and is meant to be called
    beside it, from one reading of the state, so the readings describe the same
    instant as the picture they are attached to.
    """
    return _pour(presentation.compose_instruments(plant, moisture_value, TICK_INTERVAL_SECONDS, rings))


def build_help_pages() -> list[discord.Embed]:
    """Build the /help embeds, one per page, in display order.

    Written as a short essay about the project rather than as a manual for it: the
    thesis first, then what the plant is actually reading, then the three commands,
    then the things that arrive on their own, then what is permanent. That order is
    the point — someone who stops after page one should have understood what
    Epiphyte *is*, and someone who reads to the end should know everything it does.

    The register is deliberately not the plant's. The persona bible puts ``/help``
    on the plain side of its spoken/plain line, and it stays there: a reference
    page has to be legible under a moderator's thumb, and a diary voice would bury
    the one sentence they came here for. "Crafted" here means the narrator is
    warm and specific, never that the plant is talking.

    Everything asserted below is checked against reality by
    ``tests/test_bot.py``'s help-accuracy tests: the commands and their arguments
    against the live command tree, the permission gate against the function that
    enforces it, and the promised readings against a real readings panel. The cited
    durations are computed from :mod:`moisture`'s own constants rather than restated
    as free-standing numbers, so a future recalibration keeps this text honest
    without a separate edit. The two places where prose beat derivation — "a day"
    and "half of the one before it", which no formatter turns into readable
    English — are literals whose constants are asserted directly, so a
    recalibration fails a test instead of quietly lying. :class:`HelpView` pages
    through the result.
    """
    tick_hours = TICK_INTERVAL_SECONDS // 3600
    tick_phrase = "once an hour" if tick_hours == 1 else f"once every {tick_hours} hours"
    wither_days = round(3 * moisture.DEFAULT_HALF_LIFE_SECONDS / (24 * 60 * 60))
    wither_phrase = presentation.duration(wither_days, "day")
    display = presentation.duration(RING_DISPLAY_TICKS, "observed step")
    recorded = presentation.duration(structure.RING_MIN_TICKS, "observed step")
    window_hours = round(moisture.WATERING_WINDOW_SECONDS / 3600)
    window_phrase = "a day" if window_hours == 24 else presentation.duration(window_hours, "hour")
    wind_seconds = round(structure.WIND_LINGER_SECONDS)
    wind_phrase = (
        "a minute and a half" if wind_seconds == 90 else presentation.duration(wind_seconds, "second")
    )

    overview = discord.Embed(
        title="🌱 Epiphyte",
        description=(
            "One server. One plant. One measure of how alive the place is, "
            "accumulating for as long as the server lasts.\n\n"
            "The plant takes in water when I see people post messages. "
            f"From full moisture, about {wither_phrase} of real quiet can leave it "
            "withered. Only observed time counts. Its clock pauses when I lose sight of "
            f"the server. It grows on its own roughly {tick_phrase}, but only while it "
            "has the moisture to afford the step, so a large plant is the record of "
            "weeks of genuine life rather than of one loud evening.\n\n"
            "Each new branch keeps its place. Even a dead branch leaves a scar, "
            "so a picture taken this afternoon can still show last month's weather.\n\n"
            "None of it is a score. There is no leaderboard, nothing to configure, "
            "and nothing that rewards trying to work at it. The plant is simply "
            "honest, which is occasionally uncomfortable and entirely the point."
        ),
        color=HELP_EMBED_COLOR,
    )

    signals = discord.Embed(
        title="What It Reads",
        description=(
            "One message can bring a little water. Six readings taken over time "
            "shape the plant.\n\n"
            "**Messages** water it, with steeply diminishing returns per person: "
            f"within {window_phrase}, each further message from the same person is "
            "worth half of the one before it. One message each from ten people "
            "brings more water than ten messages from one person.\n"
            "**How many different people** speak decides how broadly the crown "
            "branches. A room with one voice in it grows narrow.\n"
            "**How evenly** activity falls across the weeks decides how symmetrical "
            "it grows. Bursts make knotted wood; steadiness makes calm wood.\n"
            "**Reactions** decide how richly it flowers — counted per person, and "
            "never counted at all for reacting to yourself.\n"
            "**Threads** that genuinely hold several people for a while decide how "
            "deep the branching runs before it stops.\n"
            "**Shared voice time** — two or more people audible in a channel "
            "together — feeds the roots and thickens the base of the trunk. Sitting "
            "alone in a voice channel is worth exactly nothing.\n\n"
            "Epiphyte ignores message text, including text delivered by Discord. "
            "Voice states show shared presence. I never listen to audio. "
            "Short-lived activity records use a different pseudonym for each server and signal."
        ),
        color=HELP_EMBED_COLOR,
    )

    commands_page = discord.Embed(
        title="Commands",
        description=(
            "Three, and there will not be more. Everything else the plant does, it "
            "does by living.\n\n"
            "**`/epiphyte-channel <channel>`**\n"
            "Chooses the channel the plant is displayed in, and moves it there if it "
            "already lives somewhere else. Needs **Manage Channels** — a plant is a "
            "permanent, server-wide fixture, not something any member should be able "
            "to relocate. A server's first use asks for confirmation before anything "
            "germinates.\n\n"
            "**`/plant`**\n"
            "A private look at the plant as it stands this second, visible only to "
            "you. A button on that reply turns it over and shows every reading "
            "behind the picture — moisture, stage, age, growing tips, and whatever "
            "else this particular plant currently has to measure. Running it also "
            "nudges the living message back to the bottom of its channel if the "
            "conversation has buried it.\n\n"
            "**`/help`**\n"
            "This."
        ),
        color=HELP_EMBED_COLOR,
    )

    on_its_own_time = discord.Embed(
        title="On Its Own Time",
        description=(
            "Some of what the plant does cannot be asked for — only earned, and then "
            "waited out.\n\n"
            "It flowers once it has banked enough sustained health to afford it, sets "
            "seed if that flowering lasts, and — rarely, and only on an old and large "
            "body — comes to carry a second small plant riding on one of its limbs. "
            "That last one is what the project is named after.\n\n"
            "A deep enough drought kills wood outright. That wood is never cleared "
            "away and never comes back, so a plant that has been through a bad month "
            "goes on saying so for the rest of its life. A drought that goes on long "
            "enough takes all of it, and a successor germinates in its place carrying "
            "a mutated version of the same genome — recognisably related, and not the "
            "same individual.\n\n"
            f"For up to {display} at the turn of a UTC year, "
            "the picture can show a section through the trunk. Read it from the "
            "centre out. Each ring represents an earlier year with at least "
            f"{recorded}. Higher average moisture "
            "gives a year a wider share of the wood and a darker shade. Silver marks "
            "a year when the plant lost wood to drought.\n\n"
            "A portrait can catch a hint of wind for "
            f"{wind_phrase} after the last typing signal I receive. "
            "I keep just the time of that signal in memory. A disconnect clears it."
        ),
        color=HELP_EMBED_COLOR,
    )

    persistence = discord.Embed(
        title="Persistence & Permanence",
        description=(
            "Removing the bot leaves the saved plant in place. If you invite me back, "
            "its biological clock resumes from the last recorded observation. "
            "While I am away, recent activity records still expire. A partial interval "
            "of shared voice time can be lost.\n\n"
            "There is deliberately no delete command and no reset command. Adding one "
            "would turn kicking and re-adding the bot into a way to erase a bad "
            "month, and a record you can erase is not a record.\n\n"
            "Every server's plant is its own, grown from its own history alone. "
            "Nothing here is shared between servers, ranked against them, or "
            "compared to them."
        ),
        color=HELP_EMBED_COLOR,
    )

    pages = [overview, signals, commands_page, on_its_own_time, persistence]
    for index, page in enumerate(pages, start=1):
        page.set_footer(text=f"Page {index}/{len(pages)} · Open source, MIT licensed · {REPO_URL}")
    return pages


class _PageView(discord.ui.View):
    """Keep edits ordered within one private reply, independently of other viewers."""

    def __init__(self, pages: tuple[discord.Embed, ...], author_id: int, timeout: float) -> None:
        super().__init__(timeout=timeout)
        self._pages = pages
        self._author_id = author_id
        self._index = 0
        self._editing = asyncio.Lock()
        self._retired = False
        self.message: discord.Message | None = None

    def _update_buttons(self) -> None:
        """Reflect the local page in this view's controls."""
        raise NotImplementedError

    async def _turn(self, interaction: discord.Interaction, index: int) -> None:
        # A second component event can arrive before Discord has applied
        # the first edit. Acknowledge it without queuing an obsolete turn.
        if self._editing.locked() or self._retired or self.is_finished() or not 0 <= index < len(self._pages):
            await interaction.response.defer()
            return
        async with self._editing:
            previous = self._index
            self._index = index
            self._update_buttons()
            try:
                await interaction.response.edit_message(embed=self._pages[index], view=self)
            except BaseException:
                # The local cursor must not assume an unconfirmed edit.
                self._index = previous
                self._update_buttons()
                raise

    async def on_timeout(self) -> None:
        """Disable controls after any edit already in flight, never before it."""
        self._retired = True
        async with self._editing:
            for item in self.children:
                if isinstance(item, discord.ui.Button):
                    item.disabled = True
            if self.message is not None:
                with contextlib.suppress(discord.HTTPException):
                    await self.message.edit(view=self)


class HelpView(_PageView):
    """Previous/Next pagination for /help, usable only by the person who ran it.

    Buttons are disabled in place once the view times out, instead of being left
    clickable but silently dead.
    """

    def __init__(self, pages: list[discord.Embed], author_id: int) -> None:
        super().__init__(tuple(pages), author_id, VIEW_TIMEOUT_SECONDS)
        self._update_buttons()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Only the person who ran ``/help`` may page through it."""
        if interaction.user.id != self._author_id:
            await interaction.response.send_message(
                "Only the person who ran `/help` can page through this.", ephemeral=True
            )
            return False
        return True

    def _update_buttons(self) -> None:
        """Disable Previous/Next at the first/last page instead of wrapping."""
        self.previous_page.disabled = self._index == 0
        self.next_page.disabled = self._index == len(self._pages) - 1

    @discord.ui.button(label="◀ Previous", style=discord.ButtonStyle.secondary)
    async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        """Step back one page."""
        await self._turn(interaction, self._index - 1)

    @discord.ui.button(label="Next ▶", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        """Step forward one page."""
        await self._turn(interaction, self._index + 1)


#: Button label while the plant is on show — what pressing it will reveal.
READINGS_LABEL = "Readings"
#: Button label while the readings are on show — what pressing it will bring back.
PLANT_LABEL = "The plant"


class PlantSnapshotView(_PageView):
    """The one button in the project: turn ``/plant``'s reply over and back.

    Both faces are composed once, up front, from a single reading of the guild's
    state, and this view only chooses which of the two is currently displayed.
    That is deliberate on two counts. The readings can never disagree with the
    picture beside them, because both describe the same instant rather than the
    instant each was last asked for. And the toggle stays honest about what it is:
    a way of looking at one snapshot, not a live gauge that keeps ticking while
    somebody stares at it — for that, the plant is in its channel, growing.

    Nothing here is stored anywhere. Each ``/plant`` gets its own view object
    bound to its own ephemeral reply, so two people running the command seconds
    apart — or one person running it twice — share no state at all: neither
    invocation can move the other's message, and neither leaves anything behind
    once it times out. This is why a toggle does not count as configuration under
    the surface-minimalism rule: it changes nothing for the next viewer, nothing
    for the living channel message, and nothing for the next invocation.
    """

    def __init__(self, plant_embed: discord.Embed, readings_embed: discord.Embed, author_id: int) -> None:
        self._faces = (plant_embed, readings_embed)
        super().__init__(self._faces, author_id, PLANT_VIEW_TIMEOUT_SECONDS)
        self._update_buttons()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Only the person who ran ``/plant`` may turn this snapshot over."""
        if interaction.user.id != self._author_id:
            await interaction.response.send_message(
                "Only the person who ran `/plant` can use this button.", ephemeral=True
            )
            return False
        return True

    @property
    def embed(self) -> discord.Embed:
        """Whichever face is currently on show."""
        return self._faces[self._index]

    def _update_buttons(self) -> None:
        """Label the button with what it will show, never with what is already shown."""
        self.toggle.label = PLANT_LABEL if self._index else READINGS_LABEL

    @discord.ui.button(label=READINGS_LABEL, style=discord.ButtonStyle.secondary)
    async def toggle(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        """Swap the two faces in place.

        Edits only the embed: the rendered PNG is already attached and both faces
        reference it by the same ``attachment://`` name, so turning the message
        over costs no render and no upload — one of them just puts it in the
        thumbnail slot instead of the image slot.
        """
        await self._turn(interaction, 1 - self._index)


def _submit(work: Callable[[], _Reading]) -> asyncio.Future[_Reading]:
    """Keep actual completion out of the all-tasks cancellation sweep."""
    return asyncio.get_running_loop().run_in_executor(None, copy_context().run, work)


async def _limited_read(permits: asyncio.Semaphore, read: Callable[[], _Reading]) -> _Reading:
    """Keep the worker's place even when its caller stops waiting."""
    await permits.acquire()
    try:
        job = _submit(read)
    except BaseException:
        permits.release()
        raise

    def finished(worker: asyncio.Future[_Reading]) -> None:
        permits.release()
        if not worker.cancelled():
            worker.exception()  # A departed client may no longer be waiting.

    job.add_done_callback(finished)
    return await asyncio.shield(job)


async def _finish_owned(work: Callable[[], _Reading]) -> tuple[_Reading, bool]:
    """Keep the caller's lock through actual completion, even on repeated cancellation."""
    job = _submit(work)
    cancelled = False
    while not job.done():
        try:
            await asyncio.shield(job)
        except asyncio.CancelledError:
            cancelled = True
    return job.result(), cancelled


async def _finish_write(write: Callable[[], None]) -> bool:
    """Return pending cancellation so a successful commit can be published first."""
    _, cancelled = await _finish_owned(write)
    return cancelled


async def _prepare_step(work: Callable[[], _Reading]) -> _Reading:
    """A cancelled calculation still owns its timeline, but cannot start a write."""
    result, cancelled = await _finish_owned(work)
    if cancelled:
        raise asyncio.CancelledError
    return result


@dataclass(slots=True)
class _Health:
    """Local service maxima in seconds or slots. Only touched by the event loop."""

    end: float
    lag: float = 0.0
    png: float = 0.0
    ack: float = 0.0
    reply: float = 0.0
    queue: int = 0
    waiting: int = 0
    media: int = 0


class EpiphyteClient(discord.Client):
    """Discord client with its own command tree (slash commands only).

    Uses the default intents exclusively: the bot only needs to know *that* a
    message arrived, never *what* it said. That set already includes
    ``voice_states``, which Phase 17 needs — ``Intents.default()`` is every
    intent except the three privileged ones (``members``, ``presences``,
    ``message_content``), all of which stay off, so no phase so far has had to
    ask for a new intent and none of them is gated behind Discord's
    verification. Per-guild plant state is loaded from SQLite on startup and
    written back on every change. Committed contribution windows are mirrored in
    memory. An APScheduler job drives the metabolic tick.
    """

    def __init__(self) -> None:
        # No reply of this bot is meant to ping anyone. Nothing user-written is
        # ever echoed today, so this is defence in depth rather than a fix:
        # channel mentions still render as links, they just never notify.
        super().__init__(
            intents=discord.Intents.default(),
            max_messages=None,  # raw reaction and deletion handlers need no message cache
            allowed_mentions=discord.AllowedMentions.none(),
        )
        self.tree = app_commands.CommandTree(self)
        #: The one connection reserved for operations that are not guild-scoped:
        #: startup's ``load_all_*``, the one-time command-cleanup flag, and
        #: ``VACUUM`` (see :meth:`_reclaim_after_reseed`) — all of which either
        #: run before any guild has its own connection open, or inherently touch
        #: the whole file rather than one guild's rows. Every ordinary guild
        #: write instead goes through its own connection; see
        #: :meth:`_guild_storage`.
        self._storage: storage.Storage | None = None
        #: The on-disk path :attr:`_storage` was opened against, remembered so
        #: :meth:`_connect` can open each guild's own connection to the
        #: same file. ``None`` until :meth:`setup_hook` runs, mirroring
        #: :attr:`_storage` itself.
        self._storage_path: str | None = None
        #: Per guild: that guild's own database connection, opened lazily on
        #: first use and cached for the rest of the process's life. See
        #: :meth:`_guild_storage`.
        self._guild_storages: dict[int, storage.Storage] = {}
        self._lanes: dict[int, asyncio.Lock] = {}
        self._slots = asyncio.Semaphore(flow.DELIVERIES)
        # A delivery can time out while its description is still running.
        # Its replacement can claim the lane, but cannot add a fourth job.
        self._public_reads = asyncio.Semaphore(flow.DELIVERIES)
        self._cache = flow.RenderCache()
        self._descriptions = asyncio.Semaphore(flow.PENDING)
        self._outbox = flow.Outbox(self._deliver)
        self._removed: dict[int, int] = {}
        self._verify: set[int] = set()
        self._dirty: OrderedDict[int, None] = OrderedDict()
        self._retries: dict[int, tuple[float, int]] = {}
        self._online = False
        self._key: bytes | None = None
        self._epochs: dict[int, object] = {}
        self._timelines: dict[int, asyncio.Lock] = {}
        self._interrupted: set[int] = set()
        self._boundaries: dict[int, observation.Boundary] = {}
        self._last_sweep: dict[int, float] = {}
        self._receipts: dict[int, ledger.Receipt] = {}
        self._gif_enabled = os.getenv(GIF_ENV) == "1"
        self._health: _Health | None = None
        self._health_timer: asyncio.TimerHandle | None = None
        self._openings: dict[int, _Window] = {}
        self._return_timer: asyncio.TimerHandle | None = None
        self._states: dict[int, storage.GuildState] = {}
        #: Per guild whose stored body failed to load: the kind of failure. Such
        #: a guild is in neither ``_states`` nor anything the tick touches, and
        #: every write path refuses it (see :meth:`_ensure_writable`), so its row
        #: stays byte-for-byte what it was until a human looks at it. Filled once
        #: at startup, never afterwards.
        self._quarantined: dict[int, str] = {}
        self._windows: dict[tuple[int, Person], WateringWindow] = {}
        #: Per guild, per author: (presence weight, last_seen). Mirrors
        #: ``self._states`` so a rapid run of messages from the same author can
        #: never read stale data between one update and the next; see
        #: ``_commit_input``.
        self._author_presence: dict[int, dict[Person, tuple[float, float]]] = {}
        #: Per guild, per calendar day bucket: raw message count. Feeds
        #: ``structure.temporal_rhythm`` via ``_guild_rhythm``; see
        #: ``_commit_input``.
        self._daily_activity: dict[int, dict[int, int]] = {}
        #: Per guild, per reactor: (presence weight, last_seen). Mirrors
        #: ``self._author_presence`` exactly, but for genuine (non-self)
        #: reactions rather than messages; see ``_commit_input``.
        self._reactor_presence: dict[int, dict[Person, tuple[float, float]]] = {}
        #: Per-reactor diminishing-returns window, kept apart from
        #: ``self._windows`` (message watering) since reacting and posting are
        #: separate actions with their own anti-farming curves.
        self._reaction_windows: dict[tuple[int, Person], WateringWindow] = {}
        #: Per guild, per thread, per author: (message count, first_seen,
        #: last_seen). Feeds ``structure.thread_depth`` via
        #: ``_guild_thread_depth``; see ``_record_thread_activity``. Carries no
        #: decayed weight, unlike ``self._author_presence`` — a thread's short
        #: life is plain counts and timestamps, not a value that fades over
        #: weeks (see storage.py's module docstring). Each guild's thread count
        #: is capped at ``MAX_TRACKED_THREADS_PER_GUILD``.
        self._thread_activity: dict[int, dict[int, dict[Person, tuple[int, float, float]]]] = {}
        #: Per guild, per person: (presence weight, last_seen) earned by genuine
        #: shared voice time. Mirrors ``self._author_presence`` exactly, just fed
        #: from voice credits rather than messages; feeds ``render`` (not
        #: ``structure.grow``) via ``_voice_activity``.
        self._voice_presence: dict[int, dict[Person, tuple[float, float]]] = {}
        #: Per-person diminishing-returns window for voice credits, kept apart
        #: from the message and reaction windows for the same reason those two
        #: are kept apart from each other: talking, posting and reacting are
        #: separate actions, each with its own curve.
        self._voice_windows: dict[tuple[int, Person], WateringWindow] = {}
        #: Per guild, per voice channel: who is audible there and since when; see
        #: ``VoiceSession`` and ``_settle_voice_channel``.
        self._voice_sessions: dict[int, dict[int, VoiceSession]] = {}
        #: Per (guild, person): shared voice seconds accrued but not yet worth a
        #: whole credit, carried forward so several short calls add up the same
        #: as one long one (see ``structure.voice_credits``).
        self._fragment_at: dict[tuple[int, Person], float] = {}
        self._voice_seconds: dict[tuple[int, Person], float] = {}
        #: Per guild: when somebody in it was last typing. One float per guild
        #: with a plant, overwritten in place — the smallest piece of state in
        #: this class and the only one that is never persisted, never decayed and
        #: never read by anything but the renderer. A restart forgets it, which is
        #: the correct lifetime for weather; see ``on_typing`` and ``_wind``.
        self._typing: dict[int, float] = {}
        #: Per guild, per calendar year: that year's accumulated record. The only
        #: thing here that reaches back further than weeks, and the only reason
        #: the cross-section can exist at all; see ``_fold_year``. Never feeds
        #: growth — ``advance_life`` writes to it and never reads it.
        self._yearly: dict[int, dict[int, structure.YearRecord]] = {}
        self._message_locks: dict[int, asyncio.Lock] = {}
        self._rebirth_locks: dict[int, asyncio.Lock] = {}
        #: Per guild: the lock guarding that guild's own connection in
        #: :attr:`_guild_storages`, mirroring :attr:`_message_locks` and
        #: :attr:`_rebirth_locks`. See :meth:`_guild_db_lock`.
        self._db_locks: dict[int, asyncio.Lock] = {}
        #: Guards :attr:`_storage`, the one connection several guilds' worth of
        #: unrelated code can still reach concurrently (startup, and
        #: :meth:`_reclaim_after_reseed`'s ``VACUUM``) — a single
        #: ``sqlite3.Connection`` may only be touched by one thread at a time.
        self._db_lock = asyncio.Lock()
        self._presence_index = 0
        self._scheduler: AsyncIOScheduler | None = None
        #: Held for the whole of every metabolic tick, so :meth:`close` can wait
        #: for one that is in flight instead of closing the database under it.
        self._tick_lock = asyncio.Lock()
        #: Set once :meth:`close` has begun, so a second call does nothing and a
        #: running tick stops after its current guild.
        self._shut_down = False
        #: Guilds a write was dropped for after the database closed; see
        #: :meth:`_note_dropped_write`. Bounded by the number of guilds.
        self._dropped_writes: set[int] = set()
        #: ``time.monotonic()`` when :meth:`close` began; every shutdown phase is
        #: a deadline from this instant (see "the shutdown budget" above).
        self._shutdown_started: float | None = None
        #: How the final WAL checkpoint ended: ``"clean"`` (folded back and
        #: truncated), ``"busy"`` (another connection kept it from finishing)
        #: or ``"failed"`` (it raised). ``None`` until :meth:`_close_storage`
        #: has run, or when there was no database to close.
        self._final_checkpoint: Literal["clean", "busy", "failed"] | None = None
        #: Set once any connection refused to close at shutdown; never cleared.
        self._close_failed = False
        #: Set by :func:`_serve` when something other than the expected fallout
        #: of closing the session was raised after the shutdown signal.
        self._error_after_signal = False
        self._teardown_timed_out = False

    async def setup_hook(self) -> None:
        """Open the database, load states, sync commands, and start the tick.

        Commands are synced globally, and *only* globally — never permanently to
        any individual guild. A guild-specific registration and the global one
        are two distinct entries to Discord even when they share a name, so a
        guild that keeps a permanent guild-specific copy shows every command
        twice as soon as global propagation (which can take Discord up to an
        hour) reaches it too. If ``EPIPHYTE_GUILD_ID`` is set, this also clears
        any guild-specific commands still registered there from an older deploy
        that synced to it directly, for exactly that reason —
        ``clear_commands(guild=...)`` only drops that guild's own copy from the
        local tree and never touches the global one, so the ``sync()`` below is
        unaffected. Every other guild that picked up a permanent copy from a
        past deploy is swept once, on the first ready, by
        :meth:`_clear_guild_command_duplicates`. The metabolic tick's first beat
        is one interval away, by when the bot is ready.
        """
        async with self._db_lock:
            cancelled = await _finish_write(lambda: self._open_storage(storage.DEFAULT_DB_PATH))
        if cancelled:
            await self._close_storage()
            raise asyncio.CancelledError
        if self._shut_down:
            await self._abandon_startup()
            return

        guild_id = os.getenv(GUILD_ENV)
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            self.tree.clear_commands(guild=guild)
            await self.tree.sync(guild=guild)
        await self.tree.sync()

        if self._shut_down:
            await self._abandon_startup()
            return
        self._scheduler = AsyncIOScheduler()
        self._scheduler.add_job(
            self.metabolic_tick,
            "interval",
            seconds=observation.PULSE,
            coalesce=True,
            max_instances=1,
            id="metabolic_tick",
        )
        self._scheduler.start()
        _log.info("Observation scheduled every %s seconds.", observation.PULSE)
        self._start_health()

    def _start_health(self) -> None:
        if self._shut_down or self._health is not None or os.getenv(HEALTH_ENV) != "1":
            return
        now = asyncio.get_running_loop().time()
        self._health = _Health(now + HEALTH_WINDOW)
        self._sample_health(now)

    def _sample_health(self, due: float) -> None:
        """Sample, never catch up. Shorter spikes between timer turns can be missed."""
        peak = self._health
        if peak is None:
            return
        loop = asyncio.get_running_loop()
        now = loop.time()
        peak.lag = max(peak.lag, now - due)
        peak.queue = max(peak.queue, len(self._outbox.queue))
        peak.waiting = max(peak.waiting, len(self._dirty))
        peak.media = max(peak.media, len(self._cache.pending) + self._cache.animating)
        if now >= peak.end:
            _log.info(
                "Service maxima lag_ms=%.1f png_ms=%.1f ack_ms=%.1f reply_ms=%.1f "
                "queue=%d waiting=%d media=%d",
                peak.lag * 1000,
                peak.png * 1000,
                peak.ack * 1000,
                peak.reply * 1000,
                peak.queue,
                peak.waiting,
                peak.media,
            )
            self._health = _Health(now + HEALTH_WINDOW)
        next_due = now + HEALTH_SAMPLE
        self._health_timer = loop.call_at(next_due, self._sample_health, next_due)

    async def _abandon_startup(self) -> None:
        """Stop starting up because a shutdown has begun meanwhile.

        :meth:`close` may already have closed the database before
        :meth:`setup_hook` opened it, so it is closed here (again, if close()
        got there first: :meth:`_close_storage` is idempotent). The metabolic
        tick is not started: it would tick against a closed database.
        """
        _log.info("Shutdown began during startup; not starting the metabolic tick.")
        await self._close_storage()

    def _open_storage(self, path: str) -> None:
        """Open the database at ``path`` and load every persisted table into memory.

        A guild whose stored body cannot be read is quarantined rather than
        allowed to abort the whole startup (see :attr:`_quarantined`); it is
        logged once here, by guild id and failure kind only.
        """
        key = identity.read_key()
        if _require_existing():
            store = storage.Storage(path, existing_key=key)
        else:
            storage.check_activation(path, key)
            store = storage.Storage(path)
        try:
            states, quarantined = store.start(key)
            receipts = store.receipts()
            windows: dict[str, dict[tuple[int, Person], WateringWindow]] = {
                "water": {},
                "reaction": {},
                "voice": {},
            }
            for guild, domain, person, start, count in store.contributions():
                windows[domain][guild, person] = WateringWindow(start, count)
            authors = store.load_all_author_presence()
            days = store.load_all_daily_activity()
            reactions = store.load_all_reactor_presence()
            threads = store.load_all_thread_activity()
            voices = store.load_all_voice_presence()
            yearly = store.load_all_yearly_rings()
        except BaseException:
            store.close()
            raise
        # Publish only once every required read has succeeded. setup_hook
        # holds the shared database lock until this worker returns.
        self._key = key
        self._receipts = receipts
        self._windows = windows["water"]
        self._reaction_windows = windows["reaction"]
        self._voice_windows = windows["voice"]
        self._author_presence, self._daily_activity = authors, days
        self._reactor_presence, self._thread_activity = reactions, threads
        self._voice_presence, self._yearly = voices, yearly
        self._states, self._quarantined = states, quarantined
        self._storage = store
        self._storage_path = path
        for guild_id, failure in self._quarantined.items():
            _log.error(
                "Stored plant for guild %s could not be loaded (%s); quarantined, row left untouched.",
                guild_id,
                failure,
            )

    async def close(self) -> None:
        """Shut down cleanly, closing the database before the Discord connection.

        The order is the point:

        1. Mark shutdown and stop the presence loop and the scheduler, so no new
           tick can start and a running one stops after its current guild.
        2. Wait for that tick until :data:`SHUTDOWN_TICK_GRACE_SECONDS` after the
           start of shutdown, so its last write and message edit can finish.
        3. Detach and close the database (:meth:`_close_storage`): every guild
           connection under its own lock, then a WAL checkpoint.
        4. Close the Discord connection. This comes last because it may wait up
           to discord.py's 30 s websocket close timeout on an unresponsive
           gateway, and nothing the database needs depends on it.

        All of it must finish by :data:`SHUTDOWN_CLOSE_SECONDS`. If it does not,
        that is logged and the HTTP session discord.py's close would have closed
        is closed here instead (:meth:`_close_http`), so nothing leaks. The
        whole budget, and why it ends well inside Docker's ten
        seconds, is laid out next to the constants. Committed transactions are
        durable at any point regardless (WAL, ``synchronous=FULL``). Only the
        first call does anything; later ones return at once.
        """
        if self._shut_down:
            return
        self._shut_down = True
        self._online = False
        if self._health_timer is not None:
            self._health_timer.cancel()
            self._health_timer = self._health = None
        self._outbox.stop()
        self._cache.stop()
        self._dirty.clear()
        for guild in list(self._boundaries):
            self._pause(guild)
        self.note_shutdown_signal()  # a no-op when the signal already started the clock
        try:
            async with asyncio.timeout(self.shutdown_time_left(SHUTDOWN_CLOSE_SECONDS)):
                await self._shut_down_in_order()
        except TimeoutError:
            _log.warning("Shutdown did not finish within %s s; exiting anyway.", SHUTDOWN_CLOSE_SECONDS)
            await self._close_http()

    def note_shutdown_signal(self) -> None:
        """Start the shutdown clock now, unless it is already running.

        Called from the signal handler, so every deadline counts from the moment
        the signal reached the event loop rather than from whenever
        :meth:`close` got to run. ``time.monotonic()`` is the clock
        ``loop.time()`` reads, and unlike the loop it still works in
        :func:`main` once the loop is closed.
        """
        if self._shutdown_started is None:
            self._shutdown_started = time.monotonic()

    def shutdown_failure(self) -> str | None:
        """Why this shutdown has to exit non-zero, or ``None`` if it may exit 0.

        The rule is :func:`main`'s; this only reads what the shutdown recorded.
        """
        if not self._database_is_closed():
            return "the database was not closed"
        if self._final_checkpoint == "failed":
            return "the final WAL checkpoint failed"
        if self._error_after_signal:
            return "an unexpected error was raised after the shutdown signal"
        if self._teardown_timed_out:
            return "the event loop did not finish shutting down"
        return None

    def shutdown_time_left(self, deadline: float) -> float:
        """Seconds until ``deadline`` (measured from the start of shutdown), at least 0.

        Before shutdown has begun this is the whole ``deadline``.
        """
        if self._shutdown_started is None:
            return deadline
        return max(0.0, self._shutdown_started + deadline - time.monotonic())

    async def _close_http(self) -> None:
        """Close discord.py's HTTP session when its own close was cut off.

        :meth:`close`'s deadline cancels discord.py's close while it waits on
        the gateway, before it reaches ``self.http.close()``. Without this the
        aiohttp session and its connector stay open and are reported as
        unclosed when the interpreter exits. Bounded by
        :data:`SHUTDOWN_HTTP_CLOSE_SECONDS`, which the budget reserves for it.
        """
        try:
            await asyncio.wait_for(self.http.close(), SHUTDOWN_HTTP_CLOSE_SECONDS)
        except (TimeoutError, aiohttp.ClientError, OSError) as error:
            _log.warning("Could not close the HTTP session at shutdown (%s).", type(error).__name__)

    async def _shut_down_in_order(self) -> None:
        """Steps 1 to 4 of :meth:`close`, without the deadline around them."""
        if self._rotate_presence.is_running():
            self._rotate_presence.cancel()
        if self._scheduler is not None and self._scheduler.running:
            self._scheduler.shutdown(wait=False)
        try:
            await asyncio.wait_for(
                self._tick_lock.acquire(), self.shutdown_time_left(SHUTDOWN_TICK_GRACE_SECONDS)
            )
        except TimeoutError:
            _log.warning("Shutting down with a metabolic tick still running.")
        await self._close_storage()
        await super().close()
        if self._database_is_closed() and self._final_checkpoint in (None, "clean"):
            _log.info("Shut down cleanly.")
        else:
            _log.info("Shut down; the database's WAL was not folded back (see above).")

    async def _close_storage(self) -> None:
        """Detach the database, close every connection under its lock, checkpoint the WAL.

        From here on :meth:`_guild_storage` returns ``None``, so a straggling
        handler writes nothing rather than reopening a connection, and that is
        logged once per guild (:meth:`_note_dropped_write`). Holding each guild's
        lock while closing its connection waits out any write still running in a
        worker thread.
        """
        self._storage_path = None
        # A cold fork already owns its guild lock but has no entry in
        # _guild_storages yet. Wait for it to return and close its handle
        # before checkpointing. Detachment precludes another cold open.
        guilds = dict.fromkeys(self._guild_storages)
        guilds.update(dict.fromkeys(g for g, lock in self._db_locks.items() if lock.locked()))
        for guild_id in guilds:
            async with self._guild_db_lock(guild_id):
                # Taken under the lock, so a second, overlapping call (setup_hook
                # closing what it opened while close() does the same) finds the
                # connection already gone instead of closing it twice.
                guild_storage = self._guild_storages.pop(guild_id, None)
                if guild_storage is not None:
                    self._close_connection(guild_storage)
        async with self._db_lock:
            self._storage_path = None
            shared, self._storage = self._storage, None
            if shared is not None:
                self._final_checkpoint = self._checkpoint(shared)
                self._close_connection(shared)

    def _database_is_closed(self) -> bool:
        """Whether every connection is closed, each without error."""
        # A startup worker can own an unpublished connection.
        return (
            self._storage is None
            and not self._db_lock.locked()
            and not self._guild_storages
            and not self._close_failed
        )

    def _close_connection(self, connection: storage.Storage) -> None:
        """Close one connection; log and remember it if SQLite refuses.

        A failure here must not stop the remaining connections from closing,
        so it is logged rather than raised; :meth:`shutdown_failure` then makes
        the process exit 1.
        """
        try:
            connection.close()
        except sqlite3.Error:
            self._close_failed = True
            _log.exception("Could not close a database connection at shutdown.")

    @staticmethod
    def _checkpoint(shared: storage.Storage) -> Literal["clean", "busy", "failed"]:
        """Run the final WAL checkpoint and log anything short of success.

        After writer detachment the connection is about to close on this
        thread. :data:`SHUTDOWN_CHECKPOINT_BUSY_SECONDS` bounds SQLite's
        lock wait. It cannot bound physical I/O. Preserve the whole file
        family if the checkpoint could not finish.
        """
        try:
            result = shared.checkpoint(SHUTDOWN_CHECKPOINT_BUSY_SECONDS)
        except sqlite3.OperationalError:
            _log.exception(
                "Final WAL checkpoint failed; every commit is durable in the WAL "
                "and is folded back on the next start."
            )
            return "failed"
        if result.busy:
            _log.warning(
                "Final WAL checkpoint could not finish: another connection was still reading "
                "after %s s (%d of %d WAL frames copied back). Every commit is durable in the "
                "WAL and is folded back on the next start.",
                SHUTDOWN_CHECKPOINT_BUSY_SECONDS,
                result.checkpointed_frames,
                result.log_frames,
            )
            return "busy"
        return "clean"

    # --- state ---------------------------------------------------------------
    #
    # Lock order. Every path takes its locks in this order and never the other
    # way round, so no cycle can form:
    #
    # Biological work takes _tick_lock (scheduled pulses only), _serial,
    # _message_lock, _rebirth_lock and _guild_db_lock, skipping unneeded locks.
    # Presentation takes _lane then slots. Only routing takes _message_lock
    # then _guild_db_lock. REST calls never hold a biological lock.
    # No path takes _lane from a timeline or holds a guild lock across the
    # shared _db_lock. Close drains guild connections before the shared one.

    def _message_lock(self, guild_id: int) -> asyncio.Lock:
        """Return the guild's living-message lock, creating it on first use.

        Protects the short merge of routing fields with the latest commit.
        The independent delivery lane owns REST calls and rebinds.
        """
        lock = self._message_locks.get(guild_id)
        if lock is None:
            lock = asyncio.Lock()
            self._message_locks[guild_id] = lock
        return lock

    def _rebirth_lock(self, guild_id: int) -> asyncio.Lock:
        """Return the guild's death-to-rebirth lock, creating it on first use.

        Held inside the message lock through archive and successor commit.
        The outer guild timeline excludes new inputs for the duration.
        """
        lock = self._rebirth_locks.get(guild_id)
        if lock is None:
            lock = asyncio.Lock()
            self._rebirth_locks[guild_id] = lock
        return lock

    def _guild_storage(self, guild_id: int) -> storage.Storage | None:
        """Take this guild's handle before acquiring its database lock.

        Commissioned operations first await :meth:`_connect`. That method
        owns the lock during the cold fork in a worker and checks again
        before publishing the handle. Offline imports and fixtures can
        also open a connection directly at this synchronous boundary.

        Handles refer to the same WAL database. The locks allow unrelated
        guilds to prepare writes independently. SQLite still serializes
        writer transactions across the file. A large commit can delay
        another guild. After detachment no path may open a replacement.
        """
        if self._storage_path is None:
            if self._shut_down:
                self._note_dropped_write(guild_id)
            return None
        existing = self._guild_storages.get(guild_id)
        if existing is not None:
            return existing
        opened = (
            self._storage.fork(self._storage_path)
            if self._storage is not None
            else storage.Storage(self._storage_path)
        )
        self._guild_storages[guild_id] = opened
        return opened

    def _note_dropped_write(self, guild_id: int) -> None:
        """Log, once per guild, that a write arrived after the database was closed.

        A handler may still be in flight, or a tick may have outlived
        :data:`SHUTDOWN_TICK_GRACE_SECONDS`. The guild keeps its last commit.
        A prepared tick without a connection must also leave the published
        clock, organism and annual history at that commit.
        """
        if guild_id in self._dropped_writes:
            return
        self._dropped_writes.add(guild_id)
        _log.warning("Write for guild %s dropped: the database was already closed for shutdown.", guild_id)

    def _guild_db_lock(self, guild_id: int) -> asyncio.Lock:
        """Return the guild's own database lock, creating it on first use.

        An individual ``sqlite3.Connection`` may only be touched by one
        thread at a time. Consecutive jobs can land on different workers.
        Hold the lock through completion of :func:`_finish_write`, even if
        the waiting caller was cancelled.

        Every writer takes the connection and then this lock with no ``await``
        in between, and an ``asyncio.Lock`` serves its waiters in order. A
        writer holding a connection is therefore always queued ahead of
        :meth:`_close_storage`, which detaches the database before it queues,
        so no write can reach a connection that has already been closed.
        """
        lock = self._db_locks.get(guild_id)
        if lock is None:
            lock = asyncio.Lock()
            self._db_locks[guild_id] = lock
        return lock

    def is_quarantined(self, guild_id: int) -> bool:
        """Whether this guild's stored plant failed to load at startup."""
        return guild_id in self._quarantined

    def _ensure_writable(self, guild_id: int) -> None:
        """Refuse any write of plant state for a quarantined guild.

        No ordinary path reaches a quarantined guild — it has no entry in
        :attr:`_states`, and both commands turn it away first — so this is the
        last line of defence, not the mechanism: a write here would replace the
        only copy of a plant nobody has been able to read yet.

        Raises
        ------
        RuntimeError
            If ``guild_id`` is quarantined.
        """
        if guild_id in self._quarantined:
            raise RuntimeError(f"refusing to write plant state for quarantined guild {guild_id}")

    async def _connect(self, guild: int) -> None:
        """Cold SQLite handles are opened off-loop, before the first transaction."""
        if guild in self._guild_storages or not self._key:
            return
        async with self._guild_db_lock(guild):
            path, root = self._storage_path, self._storage
            if path is None or root is None or guild in self._guild_storages:
                return
            opened: list[storage.Storage] = []
            cancelled = await _finish_write(lambda: opened.append(root.fork(path)))
            if self._storage_path is None:
                self._close_connection(opened[0])
            else:
                self._guild_storages[guild] = opened[0]
            if cancelled:
                raise asyncio.CancelledError

    async def _store(self, state: storage.GuildState) -> None:
        """Offline fixture/import helper. Live updates use narrow operations."""
        guild = state.guild_id
        self._ensure_writable(guild)
        store = self._guild_storage(guild)
        cancelled = False
        if store is not None:
            async with self._guild_db_lock(guild):
                if self._key and state == self._states.get(guild):
                    return
                cancelled = await _finish_write(lambda: store.save(state))
        elif self._shut_down:
            return
        self._states[guild] = state
        if cancelled:
            raise asyncio.CancelledError

    def state(self, guild_id: int) -> storage.GuildState | None:
        """Return a guild's plant state, or ``None`` if it has no plant yet."""
        return self._states.get(guild_id)

    async def germinate_plant(self, guild_id: int, channel_id: int, now: float) -> bool:
        """Germinate a guild's very first plant, bound to the given channel.

        A fresh random seed makes this server's plant an individual. Only ever
        called after the user has confirmed the persistence notice shown by
        ``/epiphyte-channel`` on a guild's first use — the rebind case in
        :meth:`set_channel` never reaches here.

        Serialize competing confirmations and publish only a committed founder.
        A failed insert leaves the guild free to retry.
        """
        async with self._message_lock(guild_id):
            if guild_id in self._states or self.is_quarantined(guild_id):
                return False
            founder = storage.GuildState(
                guild_id,
                structure.germinate(random.getrandbits(63)),
                moisture.MIN_MOISTURE,
                now,
                channel_id,
                None,
                clock=observation.Clock(now) if self._key else None,
            )
            await self._connect(guild_id)
            if self._shut_down:
                return False
            store = self._guild_storage(guild_id)
            cancelled = False
            if store is not None:
                async with self._guild_db_lock(guild_id):
                    cancelled = await _finish_write(lambda: store.save(founder))
            self._states[guild_id] = founder
            self._resume(guild_id)
            if cancelled:
                raise asyncio.CancelledError
            return True

    async def set_channel(self, guild_id: int, channel_id: int, *, clean_up: bool = False) -> None:
        """Take the old target after any pending send has published its message ID."""
        async with self._lane(guild_id):
            state = self._states.get(guild_id)
            if state is None or state.channel_id == channel_id:
                return
            try:
                await self._route(
                    replace(state, channel_id=channel_id, message_id=None, channel_unreachable_since=None),
                    ledger.Receipt("missing"),
                )
            finally:
                if self._states[guild_id].channel_id != state.channel_id:
                    # _route can publish the commit and then re-raise
                    # cancellation. Retries belong to the previous route.
                    self._discard_opening(guild_id)
                    self._removed.pop(guild_id, None)
                    self._retries.pop(guild_id, None)
        if clean_up and state.channel_id and state.message_id:
            try:
                async with self._slots, asyncio.timeout(30):
                    await self._remove_stale_message(state.channel_id, state.message_id)
            except (discord.HTTPException, aiohttp.ClientError, OSError):
                _log.warning("Check the old living message in guild %s.", guild_id)

    @contextlib.asynccontextmanager
    async def _serial(self, guild: int) -> AsyncIterator[None]:
        """Release the observation owner before handing a new opening to delivery."""
        lock = self._timelines.setdefault(guild, asyncio.Lock())
        await lock.acquire()
        before = self._openings.get(guild)
        done = False
        try:
            yield
            done = True
        finally:
            lock.release()
            new = self._openings.get(guild)
            if new is not None and new is not before:
                # The input that crossed an hour, including any watering or
                # voice settlement, has now finished too. A lost handoff is static.
                if not done:
                    self._discard_opening(guild)
                self._request(guild)

    def _person(self, domain: str, guild: int, user: int) -> Person:
        if self._key is None:
            if self._storage_path:
                raise identity.KeyErrorConfig("Writer not activated")
            return user  # standalone, transient simulations without a database
        return identity.pseudonym(self._key, domain, guild, user)

    def _accounts(
        self, domain: str
    ) -> tuple[dict[tuple[int, Person], WateringWindow], dict[int, dict[Person, tuple[float, float]]]]:
        return {
            "water": (self._windows, self._author_presence),
            "reaction": (self._reaction_windows, self._reactor_presence),
            "voice": (self._voice_windows, self._voice_presence),
        }[domain]

    def _quote(
        self, guild: int, kind: str, person: Person, now: float, count: int = 1
    ) -> tuple[ledger.Credit, float]:
        windows, accounts = self._accounts(kind)
        previous = windows.get((guild, person))
        start = previous.window_start if previous else None
        n = previous.count if previous else 0
        value = accounts.get(guild, {}).get(person)
        amount = 0.0
        for _ in range(count):
            amount, start, n = moisture.next_watering(start, n, now)
            value = structure.credit_presence(value, amount, now)
        assert start is not None and value is not None
        return ledger.Credit(kind, person, start, n, *value, count), amount

    async def _commit_input(
        self,
        state: storage.GuildState,
        now: float,
        items: list[ledger.Credit],
        token: bytes | None = None,
        thread: tuple[int, Person, bool] | None = None,
        water: bool = False,
    ) -> bool:
        guild = state.guild_id
        self._ensure_writable(guild)
        accepted = True
        cancelled = False
        store = self._guild_storage(guild)
        if store is not None:

            def write() -> None:
                nonlocal accepted
                accepted = store.contribute(state, items, now, token, thread, water)

            async with self._guild_db_lock(guild):
                cancelled = await _finish_write(write)
        elif self._shut_down or state.clock:
            return False
        if accepted:
            for item in items:
                windows, accounts = self._accounts(item.domain)
                windows[guild, item.person] = WateringWindow(item.start, item.count)
                accounts.setdefault(guild, {})[item.person] = item.value, item.seen
            if thread:
                self._note_thread(guild, *thread, now)
            if water:
                days = self._daily_activity.setdefault(guild, {})
                day = structure.day_bucket(now)
                days[day] = days.get(day, 0) + 1
            current = self._states[guild]
            self._states[guild] = replace(
                current, clock=state.clock, moisture=state.moisture, last_update=state.last_update
            )
            window = self._openings.get(guild)
            if (
                window
                and window.appearance
                and (water or any(item.domain == "voice" for item in items))
                and self._still_current(window) is None
            ):
                self._discard_opening(guild)
                self._request(guild)
        if cancelled:
            raise asyncio.CancelledError
        return accepted

    def _note_thread(self, guild: int, thread: int, person: Person, increment: bool, now: float) -> None:
        rows = self._thread_activity.setdefault(guild, {}).setdefault(thread, {})
        n, first, _ = rows.get(person, (0, now, now))
        rows[person] = n + int(increment), first, now

    def _tracks(self, guild: int, thread: int) -> bool:
        rows = self._thread_activity.get(guild, {})
        return thread in rows or len(rows) < MAX_TRACKED_THREADS_PER_GUILD

    async def _record_thread_activity(
        self, guild_id: int, thread_id: int, author_id: int, now: float, increment: bool
    ) -> None:
        if not self._tracks(guild_id, thread_id):
            return
        person = self._person("thread", guild_id, author_id)
        if self._key is None:
            self._note_thread(guild_id, thread_id, person, increment, now)
        else:
            await self._receive(guild_id, author_id, now, "thread", thread=thread_id)

    async def water_plant(
        self,
        guild_id: int,
        user_id: int,
        now: float,
        *,
        message: int | None = None,
        thread: int | None = None,
    ) -> None:
        await self._receive(guild_id, user_id, now, "water", message, thread)

    async def _receive(
        self,
        guild: int,
        user: int,
        now: float,
        kind: str,
        message: int | None = None,
        thread: int | None = None,
    ) -> None:
        if self._shut_down:
            self._note_dropped_write(guild)
            return
        if guild not in self._states:
            return
        epoch = self._epochs.get(guild)
        # Sample both coordinates at receipt. A local queue can outlast
        # the skew tolerance even when the system clocks agree perfectly.
        boundary = observation.Boundary(now, time.monotonic())
        async with self._serial(guild):
            if (
                self._shut_down
                or self._epochs.get(guild) is not epoch
                or (self._key and guild not in self._boundaries)
            ):
                return
            target = await self._project(guild, boundary, receiving=True)
            if self._key and (target is None or self._epochs.get(guild) is not epoch):
                return
            state = self._states[guild]
            now = max(state.last_update, target.wall if target else now)
            person = self._person(kind, guild, user)
            token = None
            if self._key and message is not None:
                token = identity.replay(
                    self._key,
                    guild,
                    message,
                    person if kind == "reaction" and isinstance(person, bytes) else b"",
                )
            participation = None
            if thread is not None and self._tracks(guild, thread):
                participation = (thread, self._person("thread", guild, user), kind == "water")
                if kind == "thread" and participation[1] in self._thread_activity.get(guild, {}).get(
                    thread, {}
                ):
                    return
            items = []
            if kind != "thread":
                item, amount = self._quote(guild, kind, person, now)
                items.append(item)
                if kind == "water":
                    elapsed = (
                        target.elapsed - state.clock.sample
                        if target and state.clock
                        else now - state.last_update
                    )
                    if target:
                        target = replace(target, sample=target.elapsed)
                    state = replace(
                        state,
                        moisture=moisture.water(moisture.decay(state.moisture, elapsed), amount),
                        last_update=now,
                    )
            before = self._boundaries.get(guild)
            try:
                await self._commit_input(
                    replace(state, clock=target), now, items, token, participation, kind == "water"
                )
            finally:
                self._accepted(guild, before, boundary, target)

    async def _sweep_presence(
        self,
        ledger: dict[int, dict[Person, tuple[float, float]]],
        delete: Callable[[storage.Storage, int, list[Person]], None],
        guild_id: int,
        now: float,
    ) -> list[float]:
        """Decay a guild's ledger to ``now``, drop the negligible rows, return the live weights.

        Rows below :data:`AUTHOR_PRESENCE_PRUNE_FLOOR` are removed from memory and
        (via ``delete``) from disk, which keeps every presence table bounded to
        people genuinely still around rather than everyone who ever showed up.
        Run once per metabolic tick.
        """
        guild_ledger = ledger.get(guild_id, {})
        weights, stale = structure.decay_presence(guild_ledger, now, AUTHOR_PRESENCE_PRUNE_FLOOR)
        guild_storage = self._guild_storage(guild_id)
        if stale and guild_storage is not None:
            async with self._guild_db_lock(guild_id):
                cancelled = await _finish_write(lambda: delete(guild_storage, guild_id, stale))
                for person_id in stale:
                    del guild_ledger[person_id]
                if cancelled:
                    raise asyncio.CancelledError
        else:
            for person_id in stale:
                del guild_ledger[person_id]
        return weights

    async def _guild_reaction_warmth(self, guild_id: int, now: float) -> float:
        """Decay this guild's recorded reactors to ``now``, drop the negligible
        ones, and return its current reaction-warmth score.

        Deliberately reuses :func:`structure.author_breadth` rather than a
        parallel calculation: "how many distinct people cleared the presence
        floor, saturating at a modest count" is exactly the same anti-clique,
        anti-farming property reaction warmth needs, and there is no reason to
        calibrate it a second time. Mirrors :meth:`_guild_author_breadth`'s
        pruning, over ``self._reactor_presence`` instead.
        """
        weights = await self._sweep_presence(
            self._reactor_presence, storage.Storage.delete_reactor_presence, guild_id, now
        )
        return structure.author_breadth(weights)

    async def _guild_author_breadth(self, guild_id: int, now: float) -> float:
        """Decay this guild's recorded voices to ``now``, drop the negligible ones,
        and return its current author-breadth score (see :func:`structure.author_breadth`).

        Pruning here — once per metabolic tick — is the one place the table (and
        its in-memory mirror) is swept, so it stays bounded to genuinely
        still-relevant recent voices.
        """
        weights = await self._sweep_presence(
            self._author_presence, storage.Storage.delete_author_presence, guild_id, now
        )
        return structure.author_breadth(weights)

    async def _guild_rhythm(self, guild_id: int, now: float) -> float:
        today = structure.day_bucket(now)
        start = today - structure.RHYTHM_WINDOW_DAYS + 1
        days = self._daily_activity.get(guild_id, {})
        store = self._guild_storage(guild_id)
        if store and self._key:
            async with self._guild_db_lock(guild_id):
                covered: set[int] = set()
                if await _finish_write(lambda: covered.update(store.observed_days(guild_id))):
                    raise asyncio.CancelledError
        else:
            covered = set(range(start, today + 1))
        return structure.temporal_rhythm(
            [days.get(d, 0) for d in range(start, today + 1) if d in days or d in covered]
        )

    async def _guild_thread_depth(self, guild_id: int, now: float) -> float:
        """Aggregate this guild's recorded thread activity into its thread-depth score.

        Groups the per-(thread, author) rows this guild has accumulated by
        thread, drops threads that have gone fully stale (no message from
        anyone within :data:`structure.THREAD_RECENCY_SECONDS` of ``now`` —
        mirroring :meth:`_guild_author_breadth`'s and :meth:`_guild_rhythm`'s
        own per-tick pruning), and counts how many of the threads left clear
        :func:`structure.thread_qualifies`. Every thread left after pruning is,
        by construction, still within the recency window, so only whether it
        ever qualified remains to check.
        """
        guild_threads = self._thread_activity.get(guild_id, {})
        qualifying, stale_threads = structure.thread_census(guild_threads, now)
        cancelled = False
        guild_storage = self._guild_storage(guild_id)
        if stale_threads and guild_storage is not None:
            cutoff = now - structure.THREAD_RECENCY_SECONDS
            async with self._guild_db_lock(guild_id):
                cancelled = await _finish_write(lambda: guild_storage.prune_thread_activity(guild_id, cutoff))
        for thread_id in stale_threads:
            del guild_threads[thread_id]
        if cancelled:
            raise asyncio.CancelledError
        return structure.thread_depth(qualifying)

    # --- voice channels: the room nobody scrolling ever sees --------------------

    async def _settle_voice_channel(self, guild_id: int, channel_id: int, now: float) -> None:
        session = self._voice_sessions.get(guild_id, {}).get(channel_id)
        if session is None:
            return
        state = self._states[guild_id]
        if state.clock:
            now = state.clock.wall
        cursor = state.clock.elapsed if state.clock else now
        earned = structure.shared_voice_seconds(len(session.audible), cursor - session.since)
        if earned <= 0:
            session.since = cursor
            return
        credits = []
        balances = {}
        for person in sorted(session.audible, key=str):
            key = guild_id, person
            n, left = structure.voice_credits(self._fragment(key, now) + earned)
            balances[key] = left
            if n:
                credits.append(self._quote(guild_id, "voice", person, now, n)[0])
        if credits:
            try:
                if not await self._commit_input(state, now, credits):
                    return
            except BaseException:
                # A failed or cancelled batch must never extend an obsolete room.
                self._voice_sessions.pop(guild_id, None)
                raise
        if self._voice_sessions.get(guild_id, {}).get(channel_id) is session:
            self._voice_seconds.update(balances)
            self._fragment_at.update(dict.fromkeys(balances, now))
            session.since = cursor

    async def _settle_open_voice_sessions(self, now: float) -> None:
        for guild, channels in list(self._voice_sessions.items()):
            for channel in list(channels):
                await self._settle_voice_channel(guild, channel, now)

    def _voice_activity(self, guild_id: int, now: float) -> float:
        """Return a guild's current voice-activity reading (a pure read, no writes).

        Deliberately reuses :func:`structure.author_breadth`, for the same reason
        :meth:`_guild_reaction_warmth` does: "how many distinct people cleared
        the presence floor, saturating at a modest count" is exactly the
        anti-clique property this needs, and there is nothing to gain from
        calibrating a third copy of it. All the voice-specific shaping lives in
        :func:`structure.root_spread` instead.

        Unlike :meth:`_guild_author_breadth` this neither prunes nor persists
        anything — the living message and ``/plant`` both read it on demand to
        render with, not only once per tick, so it must be safe to call at any
        time. Pruning is :meth:`_prune_voice_presence`'s job, once per tick.
        """
        weights, _ = structure.decay_presence(self._voice_presence.get(guild_id, {}), now, 0.0)
        return structure.author_breadth(weights)

    async def _prune_voice_presence(self, guild_id: int, now: float) -> None:
        """Drop voice-presence rows whose weight has decayed to nothing.

        The sweep :meth:`_guild_author_breadth` performs inline, kept separate
        here because the reading itself must stay side-effect free (see
        :meth:`_voice_activity`). Run once per metabolic tick, so the table stays
        bounded to people genuinely still around in voice.
        """
        await self._sweep_presence(self._voice_presence, storage.Storage.delete_voice_presence, guild_id, now)

    # --- the dead plant's own records, and the year being lived -----------------

    def _forget_generation(self, guild_id: int) -> None:
        """Drop everything in memory that belonged to a dead plant's own life.

        Author, reactor and voice presence record *people currently around a
        particular plant*, and the year records are wood *this* trunk laid down;
        all four are this life's own to earn, so a successor starts without
        them, the same way it starts with fresh :class:`structure.LifeStats`.
        The daily-activity and thread tables are deliberately kept: they record
        what the community does, which a death has nothing to do with (see
        ``storage.py``'s module docstring). Roots make the distinction the most
        literal — a successor cannot inherit its predecessor's root system, and
        as a single sprout it has no trunk to flare — which is also why any call
        in progress and its unbanked seconds and windows go with it.

        Synchronous on purpose: the persisted half is :meth:`storage.Storage.
        rebirth`'s single transaction, see :meth:`_store_rebirth`.
        """
        self._author_presence.pop(guild_id, None)
        self._reactor_presence.pop(guild_id, None)
        self._voice_presence.pop(guild_id, None)
        self._voice_sessions.pop(guild_id, None)
        for key in [key for key in self._voice_seconds if key[0] == guild_id]:
            del self._voice_seconds[key]
            self._fragment_at.pop(key, None)
        for key in [key for key in self._voice_windows if key[0] == guild_id]:
            del self._voice_windows[key]
        self._yearly.pop(guild_id, None)

    async def _store_rebirth(
        self,
        guild_id: int,
        successor: structure.Structure,
        now: float,
        target: observation.Clock | None,
        current: float,
    ) -> None:
        """Serialize the historical transaction, independent of the delivery lane."""
        async with self._message_lock(guild_id), self._rebirth_lock(guild_id):
            self._ensure_writable(guild_id)
            latest = self._states[guild_id]
            reborn = replace(
                latest,
                structure=successor,
                moisture=current,
                clock=target,
                last_update=target.wall if target else max(now, latest.last_update),
                dead_ticks=0,
            )
            guild_storage = self._guild_storage(guild_id)
            cancelled = False
            if guild_storage is not None:
                async with self._guild_db_lock(guild_id):
                    cancelled = await _finish_write(lambda: guild_storage.rebirth(reborn, now))
            elif self._shut_down or target is not None:
                # The observed life still belongs to the last committed
                # generation. In particular do not clear its annual history.
                return
            watered = self._states[guild_id]
            if watered is not latest:
                # The only writer that can replace this guild's state while the
                # message and rebirth locks are held is a watering (moisture and
                # last_update only, and its UPDATE reaches the disk right after
                # this transaction). Adopt exactly what it stored, whatever its
                # timestamp says: comparing times would drop a watering stamped
                # earlier than the tick after a clock step backwards, while the
                # disk kept it.
                reborn = replace(reborn, moisture=watered.moisture, last_update=watered.last_update)
            self._states[guild_id] = reborn
            self._forget_generation(guild_id)
            if cancelled:
                raise asyncio.CancelledError

    def _fold_year(self, guild_id: int, year: int, moisture_value: float, wood_lost: int) -> None:
        """Fold one tick into its calendar year's in-memory record.

        The one record in this class that is kept for years rather than weeks,
        and the reason is that nothing else is: the presence tables decay, the
        daily and thread tables are pruned to their own windows, and the plant's
        moisture is a single current value. A tree ring needs a whole finished
        year, so a year is accumulated a tick at a time while it happens — there
        is no way to reconstruct one afterwards from records nobody kept, and
        this deliberately never tries. ``moisture_value`` is the vitality the
        growth step ran at and ``wood_lost`` how many nodes that step's dieback
        killed, so the record is a byproduct of the tick rather than a second
        measurement of it. Persisted together with the tick's body by
        :meth:`_store_tick`.
        """
        guild_years = self._yearly.setdefault(guild_id, {})
        record = guild_years.get(year)
        guild_years[year] = structure.YearRecord(
            year=year,
            ticks=(record.ticks if record else 0) + 1,
            moisture_sum=(record.moisture_sum if record else 0.0) + moisture_value,
            wood_lost=(record.wood_lost if record else 0) + wood_lost,
        )

    async def _store_tick(
        self,
        guild: int,
        before: structure.Structure,
        grown: structure.Structure | None,
        now: float,
        moisture_value: float,
        wood_lost: int,
        target: observation.Clock | None,
    ) -> str | None:
        """Publish the new body and year only once their events have committed.

        A missing grown body means a dead-phase countdown with no growth or
        annual entry. Keep its counter on disk and in memory together too.
        The message lock orders this commit against routing changes.
        The timeline excludes parallel watering in the commissioned writer.
        """
        self._ensure_writable(guild)
        year = structure.calendar_year(now)
        async with self._message_lock(guild):
            latest = self._states[guild]
            if latest.structure is not before:
                raise RuntimeError("Plant changed during a tick")
            state = replace(
                latest,
                structure=before if grown is None else grown,
                moisture=moisture_value
                if target
                else moisture.decay(latest.moisture, now - latest.last_update),
                clock=target,
                last_update=target.wall if target else max(now, latest.last_update),
                dead_ticks=latest.dead_ticks + 1 if grown is None else 0,
            )
            store = self._guild_storage(guild)
            cancelled = False
            opening: str | None = None
            if store is not None:
                async with self._guild_db_lock(guild):
                    if grown is None:
                        cancelled = await _finish_write(lambda: store.save(state))
                    else:

                        def write() -> None:
                            nonlocal opening
                            opening = store.save_tick(state, year, moisture_value, wood_lost, before, now)

                        cancelled = await _finish_write(write)
            elif self._shut_down or target is not None:
                # The observation clock, its body and its year are one
                # commit. A detached connection cannot advance any of them.
                return None
            watered = self._states[guild]
            if watered is not latest:
                state = replace(state, moisture=watered.moisture, last_update=watered.last_update)
            self._states[guild] = state
            if grown is not None:
                self._fold_year(guild, year, moisture_value, wood_lost)
            if cancelled:
                raise asyncio.CancelledError
            return opening

    # --- the record of finished years (the cross-section) ----------------------

    def _cross_section(self, guild_id: int, now: float) -> tuple[structure.Ring, ...]:
        """Return the rings to show right now, or empty for the rest of the year.

        The whole trigger, and it stores nothing to be one. The current year's
        ``ticks`` counts how many ticks of that year the bot has observed, so
        while it is still at or below :data:`RING_DISPLAY_TICKS` the year has
        only just turned — that is the window, it opens exactly once per calendar
        year, and it closes on its own. A plant with no finished year on record
        (a young one, or one whose germination year began too late to be
        measurable) yields an empty tuple and simply shows itself as usual: there
        is no partial, half-invented first ring, because a ring nobody could have
        measured would claim more history than the plant has.

        A pure read like :meth:`_voice_activity`, and for the same reason — the
        living message and ``/plant`` both call it outside the tick, so it must
        never write.
        """
        year = structure.calendar_year(now)
        records = self._yearly.get(guild_id, {})
        current = records.get(year)
        if current is None or current.ticks > RING_DISPLAY_TICKS:
            return ()
        return structure.rings(records.values(), year)

    # --- the weather (nothing is kept, nothing is measured) --------------------

    def _wind(self, guild_id: int, now: float) -> bool:
        """Whether the air around this guild's plant is currently moving.

        The judgement itself is :func:`structure.wind_is_stirring`'s; this only
        supplies the elapsed time from the one float :meth:`on_typing` keeps.
        A pure read, like :meth:`_voice_activity` and :meth:`_cross_section`, and
        this one has nothing it *could* write: there is no table, no decay and no
        window behind it. A guild nobody has typed in since the last restart has
        no entry at all, which reads as still air.
        """
        last = self._typing.get(guild_id)
        return structure.wind_is_stirring(None if last is None else now - last)

    def _fragment(self, key: tuple[int, Person], now: float) -> float:
        """Only unexpired seconds can complete a later voice credit."""
        if now - self._fragment_at.get(key, now) >= moisture.WATERING_WINDOW_SECONDS:
            return 0.0
        return self._voice_seconds.get(key, 0.0)

    def _prune_watering_windows(self, now: float | None) -> None:
        """Sweep transient balances without moving any clock past a waiting event.

        Installed windows follow the actual SQL deletions in _expire. For
        fragments the scheduler can use the last published guild clock.
        The check on use is exact even between sweeps. Simulations without
        a ledger supply a single instant and own the windows themselves.
        """
        if now is not None and not self._key:
            for windows in (self._windows, self._voice_windows, self._reaction_windows):
                for key in [
                    pair
                    for pair, window in windows.items()
                    if now - window.window_start >= moisture.WATERING_WINDOW_SECONDS
                ]:
                    del windows[key]
        for key in list(self._voice_seconds):
            at = now
            if at is None:
                clock = self._states[key[0]].clock
                if clock is None:
                    continue
                at = clock.wall
            if self._fragment(key, at) <= 0.0:
                del self._voice_seconds[key]
                self._fragment_at.pop(key, None)

    async def _reclaim_after_reseed(self) -> None:
        """Run VACUUM after a generational reseed, off the event loop.

        A death-to-rebirth reseed is a naturally rare event (unlike per-message or
        per-tick writes), and exactly when a large gone structure blob's freed
        pages become worth returning to the OS. Runs on :attr:`_storage`, the one
        connection reserved for whole-file operations — unlike every guild-scoped
        write, ``VACUUM`` cannot be narrowed to one guild's own connection, since
        it rewrites the entire on-disk file.

        That makes this the one write in the whole class that can now
        legitimately collide with another guild's: any other guild's own
        connection (see :meth:`_guild_storage`) may be mid-write on the same
        file while this runs, where before every write funnelled through this
        same single connection and could never overlap with it. SQLite's own
        ``busy_timeout`` (:func:`sqlite3.connect`'s ``timeout`` argument,
        5 seconds by default and left at that default here) already retries
        for a few seconds before giving up, but a contended VACUUM losing
        that race raises ``sqlite3.OperationalError``
        rather than corrupting anything — caught and logged here rather than
        propagated, since reclaiming disk space is an optimization, not a
        correctness requirement: the next reseed gets another chance at it,
        and a plant's own state was already durably stored before this ever
        runs.
        """
        async with self._db_lock:
            shared = self._storage
            if shared is None or self._shut_down:
                return

            def reclaim() -> None:
                try:
                    shared.vacuum()
                except sqlite3.OperationalError:
                    _log.exception("VACUUM skipped after reseed. Will retry on the next one.")

            if await _finish_write(reclaim):
                raise asyncio.CancelledError

    def _accepted(
        self,
        guild: int,
        before: observation.Boundary | None,
        end: observation.Boundary,
        target: observation.Clock | None,
    ) -> None:
        if (
            before is not None
            and self._boundaries.get(guild) is before
            and self._states[guild].clock == target
            and end.mono >= before.mono
        ):
            self._boundaries[guild] = end

    def _pause(self, guild: int) -> None:
        self._discard_opening(guild)
        self._outbox.withdraw(guild)
        self._dirty.pop(guild, None)
        self._epochs.pop(guild, None)
        self._boundaries.pop(guild, None)
        self._voice_sessions.pop(guild, None)
        self._typing.pop(guild, None)
        self._discard_fragments(guild)

    def _discard_fragments(self, guild: int) -> None:
        for key in [key for key in self._voice_seconds if key[0] == guild]:
            del self._voice_seconds[key]
            self._fragment_at.pop(key, None)

    def _resume(self, guild: int) -> None:
        if self._online and guild in self._states and not self._shut_down:
            self._boundaries.setdefault(guild, observation.Boundary(time.time(), time.monotonic()))
            self._epochs.setdefault(guild, object())

    @staticmethod
    def _observable(guild: discord.Guild) -> bool:
        """Limit silence claims to guilds with at least one visible event source."""
        if guild.unavailable:
            return False
        member = guild.me
        return member is not None and any(
            not isinstance(channel, discord.CategoryChannel) and channel.permissions_for(member).view_channel
            for channel in guild.channels
        )

    def _visibility(self, guild: discord.Guild) -> None:
        if guild.id not in self._states or not self._online:
            return
        if not self._observable(guild):
            if guild.id in self._boundaries:
                self._pause(guild.id)
        elif guild.id not in self._boundaries:
            self._resume(guild.id)
            self._request(guild.id, reconcile=True)

    def _observe_ready(self) -> None:
        if self._shut_down:
            return
        self._online = True
        available = {g.id for g in self.guilds if g.id in self._states and self._observable(g)}
        for guild in self._boundaries.keys() - available:
            self._pause(guild)
        for guild in available.intersection(self._states):
            if guild not in self._boundaries:
                self._resume(guild)
                self._request(guild, reconcile=True)

    async def on_disconnect(self) -> None:
        self._online = False
        for guild in list(self._boundaries):
            self._pause(guild)

    async def on_resumed(self) -> None:
        self._observe_ready()

    async def on_guild_unavailable(self, guild: discord.Guild) -> None:
        self._pause(guild.id)

    async def on_guild_remove(self, guild: discord.Guild) -> None:
        self._pause(guild.id)

    async def on_guild_available(self, guild: discord.Guild) -> None:
        self._visibility(guild)

    def _display(self, state: storage.GuildState, now: float) -> float:
        if state.clock is None:
            return _moisture_now(state, now)
        start = self._boundaries.get(state.guild_id)
        elapsed = (
            start.interval(observation.Boundary(now, time.monotonic()))
            if start and state.guild_id not in self._interrupted
            else None
        )
        return moisture.decay(state.moisture, state.clock.elapsed - state.clock.sample + (elapsed or 0))

    async def _project(
        self, guild: int, end: observation.Boundary, *, receiving: bool = False
    ) -> observation.Clock | None:
        """Consume any due hour before admitting a newer input. Never loop over downtime."""
        epoch = self._epochs.get(guild)
        await self._connect(guild)
        if epoch is not self._epochs.get(guild) or self._shut_down:
            return None
        start = self._boundaries.get(guild)
        clock = self._states[guild].clock
        if not clock or not start:
            return None
        delta = None if guild in self._interrupted and receiving else start.interval(end)
        self._interrupted.discard(guild)
        if delta is None:
            if guild in self._openings:
                self._discard_opening(guild)
                self._request(guild)
            self._typing.pop(guild, None)
            self._voice_sessions.pop(guild, None)
            self._discard_fragments(guild)
            self._boundaries[guild] = end
            return clock.progress(end.wall, 0)
        target = clock.progress(end.wall, delta)
        if target.ticks > clock.ticks:
            previous = self._receipts.get(guild)
            opening = None
            try:
                opening = await self._step(guild, end.wall, target)
            except BaseException:
                if self._states[guild].clock != target:
                    self._interrupted.add(guild)
                raise
            finally:
                self._accepted(guild, start, end, target)
                if self._states[guild].clock == target and guild in self._boundaries:
                    # A reconnect could already have reconciled the predecessor
                    # while the last observed hour was still being committed.
                    # Refresh its successor, without replaying an old opening.
                    fresh = opening if self._epochs.get(guild) is epoch else None
                    self._after_step(guild, end, fresh, previous)
            if self._boundaries.get(guild) is not end:
                return None
        return target

    async def _checkpoint_observation(self, guild: int, end: observation.Boundary) -> bool:
        target = await self._project(guild, end)
        if target is None:
            return False
        start = self._boundaries.get(guild)
        if self._states[guild].clock != target:
            store = self._guild_storage(guild)
            if store is None:
                return False
            async with self._guild_db_lock(guild):
                cancelled = await _finish_write(lambda: store.checkpoint_time(guild, target))
                self._states[guild] = replace(self._states[guild], clock=target)
            self._accepted(guild, start, end, target)
            if cancelled:
                raise asyncio.CancelledError
        return guild in self._boundaries

    async def advance_life(self, guild_id: int, now: float) -> None:
        observation.timestamp(now)
        if self._states[guild_id].clock is None:
            await self._step(guild_id, now, None)
            return
        epoch = self._epochs.get(guild_id)
        end = observation.Boundary(now, time.monotonic())
        async with self._serial(guild_id):
            if self._shut_down:
                return
            await self._expire(guild_id, now)
            # UTC retention can run while offline. The pulse's wall time,
            # captured before queueing, cannot anchor a resumed session.
            if self._epochs.get(guild_id) is not epoch:
                return
            if await self._checkpoint_observation(guild_id, end):
                for channel in list(self._voice_sessions.get(guild_id, {})):
                    await self._settle_voice_channel(guild_id, channel, now)

    async def _expire(self, guild: int, now: float) -> None:
        if now - self._last_sweep.get(guild, -86400) < 3600:
            return
        await self._connect(guild)
        store = self._guild_storage(guild)
        if store is None:
            return
        removed: list[tuple[str, bytes]] = []
        async with self._guild_db_lock(guild):
            cancelled = await _finish_write(lambda: removed.extend(store.expire(guild, now)))
        # A waiting input with an earlier receipt owns the old price.
        # Forget only what this guild has actually retired, even if the
        # writer was cancelled during the commit or UTC later recedes.
        for domain, retired in removed:
            windows, _ = self._accounts(domain)
            windows.pop((guild, retired), None)
        for accounts in (self._author_presence, self._voice_presence, self._reactor_presence):
            entries = accounts.get(guild, {})
            for person in [p for p, (_, last) in entries.items() if last < now - ledger.RETENTION]:
                del entries[person]
        threads = self._thread_activity.get(guild, {})
        for thread, rows in list(threads.items()):
            for person in [p for p, (_, _, last) in rows.items() if last < now - ledger.RETENTION]:
                del rows[person]
            if not rows:
                del threads[thread]
        days = self._daily_activity.get(guild, {})
        for day in list(days):
            if day <= structure.day_bucket(now) - structure.RHYTHM_WINDOW_DAYS:
                del days[day]
        self._last_sweep[guild] = now
        if cancelled:
            raise asyncio.CancelledError

    async def _step(self, guild_id: int, now: float, target: observation.Clock | None) -> str | None:
        state = self._states[guild_id]
        elapsed = target.elapsed - state.clock.sample if target and state.clock else now - state.last_update
        current = moisture.decay(state.moisture, elapsed)
        body = state.structure
        # A verified live tip rules out death. Without one, checking the
        # whole skeleton can take an entire interaction scheduling budget.
        if not body.active_tips and await _prepare_step(lambda: structure.is_dead(body)):
            dead_ticks = state.dead_ticks + 1
            if dead_ticks >= DEAD_PHASE_TICKS:
                await self._store_rebirth(
                    guild_id, structure.germinate_successor(state.structure), now, target, current
                )
            else:
                await self._store_tick(guild_id, state.structure, None, now, current, 0, target)
            return None

        genome = structure.genome_from_seed(state.structure.seed)
        breadth = await self._guild_author_breadth(guild_id, now)
        rhythm = await self._guild_rhythm(guild_id, now)
        reaction_warmth = await self._guild_reaction_warmth(guild_id, now)
        thread_depth = await self._guild_thread_depth(guild_id, now)
        # Voice activity is deliberately absent from this call: it drives the
        # root system in render.py and nothing in the growth model, which is what
        # makes it independent of the four values above by construction. Its
        # table is still swept here, where every other per-tick sweep happens.
        await self._prune_voice_presence(guild_id, now)

        def advance() -> tuple[structure.Structure, int]:
            grown = structure.grow(body, genome, current, 1, breadth, rhythm, reaction_warmth, thread_depth)
            # Keep both scans on the worker. A scar records the wood the
            # step actually killed. The writer checks it independently.
            loss = structure.dead_node_count(grown) - structure.dead_node_count(body)
            return grown, loss

        grown, wood_lost = await _prepare_step(advance)
        # Growth and the annual record use the same observed sample.
        return await self._store_tick(guild_id, state.structure, grown, now, current, wood_lost, target)

    def _eligible(self, guild: int, actor: discord.User | discord.Member | None) -> bool:
        state = self._states.get(guild)
        return bool(
            identity.snowflake(guild)
            and state
            and state.channel_id
            and not self._shut_down
            and guild not in self._quarantined
            and (not self._key or guild in self._boundaries)
            and actor
            and identity.snowflake(actor.id)
            and actor.bot is False
            and actor.system is False
            and (not self.user or actor.id != self.user.id)
        )

    async def on_message(self, message: discord.Message) -> None:
        if (
            message.guild is None
            or not self._eligible(message.guild.id, message.author)
            or message.webhook_id is not None
            or message.application_id is not None
            or message.type not in (discord.MessageType.default, discord.MessageType.reply)
            or not identity.snowflake(message.id)
        ):
            return
        thread = message.channel.id if isinstance(message.channel, discord.Thread) else None
        await self.water_plant(
            message.guild.id, message.author.id, time.time(), message=message.id, thread=thread
        )

    async def on_thread_create(self, thread: discord.Thread) -> None:
        owner = thread.owner
        if owner and self._eligible(thread.guild.id, owner) and owner.id == thread.owner_id:
            await self._record_thread_activity(thread.guild.id, thread.id, owner.id, time.time(), False)

    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent) -> None:
        guild = payload.guild_id
        if (
            guild is None
            or not self._eligible(guild, payload.member)
            or payload.member is None
            or payload.member.id != payload.user_id
            or payload.member.guild.id != guild
            or payload.message_author_id is None
            or not identity.snowflake(payload.message_author_id)
            or payload.user_id == payload.message_author_id
            or not identity.snowflake(payload.message_id)
        ):
            return
        await self._receive(guild, payload.user_id, time.time(), "reaction", payload.message_id)

    async def on_voice_state_update(
        self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState
    ) -> None:
        guild = member.guild.id
        if not self._eligible(guild, member):
            return
        afk = member.guild.afk_channel.id if member.guild.afk_channel else None
        was = _audible_channel_id(before, afk)
        channel = _audible_channel_id(after, afk)
        if was == channel:
            return
        epoch = self._epochs.get(guild)
        # Leaving an audible room stops earning shared seconds at receipt,
        # even if a writer ahead of this event is still committing.
        now = time.time()
        boundary = observation.Boundary(now, time.monotonic()) if self._key else None
        async with self._serial(guild):
            if self._epochs.get(guild) is not epoch or self._shut_down:
                return
            try:
                if boundary is not None and not await self._checkpoint_observation(guild, boundary):
                    return
            except BaseException:
                self._voice_sessions.pop(guild, None)
                raise
            if self._epochs.get(guild) is not epoch:
                return
            person = self._person("voice", guild, member.id)
            channels = self._voice_sessions.setdefault(guild, {})
            old = next((c for c, s in channels.items() if person in s.audible), None)
            if old == channel:
                return
            try:
                if old is not None:
                    await self._settle_voice_channel(guild, old, now)
                    channels[old].audible.discard(person)
                    if not channels[old].audible:
                        del channels[old]
                if channel is not None:
                    await self._settle_voice_channel(guild, channel, now)
                    clock = self._states[guild].clock
                    cursor = clock.elapsed if clock else now
                    channels.setdefault(channel, VoiceSession(set(), cursor)).audible.add(person)
            except BaseException:
                self._voice_sessions.pop(guild, None)
                raise

    async def on_typing(
        self, channel: discord.abc.Messageable, user: discord.User | discord.Member, when: datetime.datetime
    ) -> None:
        guild = getattr(channel, "guild", None)
        if guild and self._eligible(guild.id, user):
            self._typing[guild.id] = time.time()

    async def metabolic_tick(self) -> None:
        """One scheduler. The bounded delivery workers never own this lock."""
        async with self._tick_lock:
            if self._online:
                for g in self.guilds:
                    self._visibility(g)
            self._prune_watering_windows(None if self._key else time.time())
            for guild, state in list(self._states.items()):
                if self._shut_down:
                    return
                if state.channel_id is None:
                    continue
                try:
                    await self.advance_life(guild, time.time())
                except Exception as error:  # noqa: BLE001 — isolate one guild
                    _log.error("Observation failed for guild %s (%s).", guild, type(error).__name__)
            self._retry_due()

    @tasks.loop(minutes=PRESENCE_ROTATE_MINUTES)
    async def _rotate_presence(self) -> None:
        """Advance to the next in-fiction status line and apply it.

        Purely cosmetic flavour text — never a stand-in for the plant's real
        state, which only ever shows in the living message and embeds.
        """
        kind, name = voice.PRESENCE_LINES[self._presence_index % len(voice.PRESENCE_LINES)]
        self._presence_index += 1
        await self.change_presence(activity=discord.Activity(type=ACTIVITY_TYPES[kind], name=name))

    async def _clear_guild_command_duplicates(self) -> None:
        """Once ever, strip every already-connected guild's permanent command copy.

        A past deploy gave every guild it saw — through a since-removed
        ``on_guild_join`` handler and a since-removed startup backfill — a
        permanent guild-specific copy of every command via ``copy_global_to`` +
        ``sync(guild=...)``. Those copies never expire on their own, and once
        this bot's ordinary global sync (``setup_hook``) also reaches a guild,
        Discord shows both: the same command listed twice. This clears the
        guild-specific copy the same way ``setup_hook`` already does for
        ``EPIPHYTE_GUILD_ID`` — ``clear_commands(guild=guild)`` only empties
        that guild's entry in the local tree, never the global one, so the
        follow-up ``sync(guild=guild)`` deletes Discord's guild-specific copy
        and leaves the single global registration standing. Run once, for every
        guild connected right now, and never again: :meth:`storage.Storage.
        guild_command_cleanup_done` makes this a true one-time migration,
        persisted in the database rather than in memory, so a container restart
        mid-sweep resumes as "already done" instead of repeating one Discord API
        call per guild forever. A guild that joins fresh after this has run
        never picked up a guild-specific copy in the first place, so it needs no
        sweep of its own.
        """
        if self._storage is None or self._storage.guild_command_cleanup_done():
            return
        for guild in self.guilds:
            self.tree.clear_commands(guild=guild)
            try:
                await self.tree.sync(guild=guild)
            except discord.HTTPException:
                _log.exception("Could not clear duplicate commands for guild %s.", guild.id)
        self._storage.mark_guild_command_cleanup_done()
        _log.info(
            "Cleared duplicate guild-specific commands for %d already-connected guild(s).",
            len(self.guilds),
        )

    async def on_ready(self) -> None:
        """Start the presence rotation and, once ever, sweep duplicate guild commands.

        ``on_ready`` can fire again on every reconnect, unlike ``setup_hook``, so
        the presence loop is only started if it is not already running; the
        sweep guards itself the same way, but durably (see
        :meth:`_clear_guild_command_duplicates`).
        """
        if self._shut_down:
            return
        self._observe_ready()
        if not self._rotate_presence.is_running():
            self._rotate_presence.start()
        await self._clear_guild_command_duplicates()

    # --- the living channel message (I/O) ------------------------------------

    async def _text_channel(self, channel_id: int) -> discord.TextChannel | None:
        """Resolve a channel id to a text channel, or ``None`` if unavailable."""
        channel = self.get_channel(channel_id)
        if channel is None:
            try:
                channel = await self.fetch_channel(channel_id)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                return None
        return channel if isinstance(channel, discord.TextChannel) and channel.id == channel_id else None

    async def _read_portrait(self, read: Callable[[], _Reading]) -> _Reading:
        """Bound private reads until the worker finishes, even if the viewer leaves."""
        return await _limited_read(self._descriptions, read)

    def _drawing(self, state: storage.GuildState, now: float) -> _Drawing:
        """Take one synchronous reading after defer or public reconciliation."""
        guild = state.guild_id
        rings = self._cross_section(guild, now)
        phase = _quarter(now) if render.projection(state.structure, rings) == aureole.VERSION else 0
        return _Drawing(
            state.structure,
            self._display(state, now),
            self._voice_activity(guild, now),
            rings,
            self._wind(guild, now),
            phase,
        )

    async def _render_bytes(
        self,
        plant: structure.Structure,
        moisture_value: float,
        voice_activity: float = 0.0,
        rings: tuple[structure.Ring, ...] = (),
        wind: bool = False,
        phase: int = 0,
        *,
        key: bytes | None = None,
    ) -> bytes:
        args = _Drawing(plant, moisture_value, voice_activity, rings, wind, phase)
        if key is None:
            key = await self._read_portrait(lambda: flow.fingerprint(*args))
        # Latency at the PNG boundary, including sharing, queues and cache hits.
        started = asyncio.get_running_loop().time() if self._health else 0.0
        png = await self._cache.get(key, lambda: flow.paint(*args))
        if self._health:
            self._health.png = max(self._health.png, asyncio.get_running_loop().time() - started)
        return png

    async def _channel_trouble_message(self, channel_id: int) -> str:
        """Explain, for /plant, why the living message currently isn't showing.

        Only meaningful once :attr:`storage.GuildState.channel_unreachable_since`
        is set. Re-checks live whether the bound channel still resolves at all:
        that one cheap lookup is enough to tell the two causes apart without
        persisting which one applies. If it does not resolve, the channel itself
        is gone or the bot has lost access to it entirely. If it does, the bot's
        resolved permissions there name exactly which of
        :data:`LIVING_MESSAGE_PERMISSIONS` are missing; when none visibly are
        (the failure came from somewhere the cache cannot see), the reply lists
        all four the plant needs, so it is never a guess presented as a fact.
        """
        channel = await self._text_channel(channel_id)
        if channel is None:
            return (
                "The plant itself is fine and still growing — it just looks like its "
                "bound channel isn't there anymore. Run `/epiphyte-channel` again to "
                "give it a new home."
            )
        me = channel.guild.me
        missing = missing_permissions(channel.permissions_for(me)) if me is not None else []
        if missing:
            reason = f" because the bot is missing {_bold_list(missing)} there."
        else:
            labels = [label for _, label in LIVING_MESSAGE_PERMISSIONS]
            reason = f". It needs {_bold_list(labels)} there."
        return (
            "The plant itself is fine and still growing — it just can't post in its "
            f"bound channel right now{reason} Fix that, or run `/epiphyte-channel` "
            "again to move it somewhere it can post."
        )

    def _lane(self, guild: int) -> asyncio.Lock:
        return self._lanes.setdefault(guild, asyncio.Lock())

    async def _route(self, state: storage.GuildState, receipt: ledger.Receipt) -> None:
        guild = state.guild_id
        self._ensure_writable(guild)
        await self._connect(guild)
        async with self._message_lock(guild):
            store = self._guild_storage(guild)
            cancelled = False
            if store is not None:
                async with self._guild_db_lock(guild):
                    cancelled = await _finish_write(lambda: store.route(state, receipt))
            elif self._shut_down:
                return
            self._states[guild] = replace(
                self._states[guild],
                channel_id=state.channel_id,
                message_id=state.message_id,
                channel_unreachable_since=state.channel_unreachable_since,
            )
            self._receipts[guild] = receipt
            if cancelled:
                raise asyncio.CancelledError

    # --- a single opportunity after an observed biological opening ------------

    def _after_step(
        self, guild: int, end: observation.Boundary, opening: str | None, previous: ledger.Receipt | None
    ) -> None:
        """Never let an optional handoff interrupt the input that crossed the hour."""
        if opening and self._gif_enabled:
            try:
                if self._consider(guild, end, opening, previous):
                    return
            except Exception as error:  # noqa: BLE001 — isolated after commit and publication
                _log.warning("Opening unavailable in guild %s (%s).", guild, type(error).__name__)
        self._discard_opening(guild)
        self._request(guild)

    def _can_recheck_opening(self, guild: int) -> bool:
        """Bound repeated work before sampling root spread on the event loop."""
        return len(self._voice_presence.get(guild, {})) <= vesper.MAX_RECHECK_ROWS

    def _consider(
        self, guild: int, end: observation.Boundary, kind: str, previous: ledger.Receipt | None
    ) -> bool:
        """Accept only the writer's fresh evidence on an already confirmed route."""
        state = self._states[guild]
        epoch = self._epochs.get(guild)
        if (
            self._shut_down
            or not self._online
            or epoch is None
            or self._boundaries.get(guild) is not end
            or not state.channel_id
            or not state.message_id
            or state.channel_unreachable_since is not None
            or not previous
            or previous.status != "sent"
            or self._receipts.get(guild) is not previous
            or previous.confirmed is None
            or not 0 <= end.wall - previous.confirmed < flow.VERIFY_INTERVAL
            or guild in self._openings
            or len(self._openings) >= flow.DELIVERIES
            or guild in self._removed
            or guild in self._verify
            or guild in self._retries
            or guild in self._dirty
            or guild in self._outbox.active
            or self._outbox.queue
            or self._outbox.closed
            or self._lane(guild).locked()
            or self._slots.locked()
            or self._public_reads.locked()
            or not self._cache.can_animate()
            or not self._can_recheck_opening(guild)
            or not vesper.affordable(state.structure)
            or self._cross_section(guild, end.wall)
            or not vesper.visible(kind, state.structure, state.moisture)
        ):
            return False
        moment = vesper.Moment(
            guild,
            state.structure,
            kind,
            state.channel_id,
            state.message_id,
            epoch,
            previous,
            _quarter(end.wall),
            end.mono,
        )
        if not moment.fresh(time.monotonic()):
            return False
        self._openings[guild] = _Window(
            moment,
            previous.confirmed,
            flow.AnimationGuard(
                (moment.start, moment.deadline), time.monotonic, work_seconds=vesper.WORK_SECONDS
            ),
        )
        self._arm_return()
        return True

    def _arm_return(self) -> None:
        """One process timer for at most DELIVERIES windows, no waiting worker."""
        if self._return_timer:
            self._return_timer.cancel()
            self._return_timer = None
        if self._openings and not self._shut_down:
            deadline = min(w.moment.deadline for w in self._openings.values())
            self._return_timer = asyncio.get_running_loop().call_later(
                max(0.0, deadline - time.monotonic()), self._expire_openings
            )

    def _discard_opening(self, guild: int) -> None:
        window = self._openings.pop(guild, None)
        if window:
            window.moment.discard()
            window.guard.stop()
            self._arm_return()

    def _expire_openings(self) -> None:
        """Hand back to the ordinary queue. Its next snapshot owns the return."""
        now = time.monotonic()
        for guild, window in list(self._openings.items()):
            if not window.moment.start <= now < window.moment.deadline:
                self._discard_opening(guild)
                self._request(guild)
        self._arm_return()  # a timer may fire slightly early

    def _still_current(self, window: _Window) -> _Drawing | None:
        """Evidence is optional, including during water settlement and PNG refresh."""
        try:
            return self._read_opening(window)
        except Exception as error:  # noqa: BLE001 — invalidate only the optional presentation
            _log.warning("Opening invalid in guild %s (%s).", window.moment.event.guild, type(error).__name__)
            return None

    def _read_opening(self, window: _Window) -> _Drawing | None:
        """Recheck the weak body, effective organs and route without any await."""
        m = window.moment
        guild = m.event.guild
        state = self._states.get(guild)
        boundary = self._boundaries.get(guild)
        now = time.time()
        if (
            self._openings.get(guild) is not window
            or self._shut_down
            or not self._online
            or state is None
            or state.clock is None
            or state.channel_unreachable_since is not None
            or not 0 <= now - window.verified < flow.VERIFY_INTERVAL
            or guild in self._interrupted
            or guild in self._removed
            or guild in self._retries
            or guild in self._verify
            or boundary is None
            or not self._can_recheck_opening(guild)
            or boundary.interval(observation.Boundary(now, time.monotonic())) is None
            or not m.matches(
                state.structure, state.channel_id, state.message_id, self._epochs.get(guild), _quarter(now)
            )
        ):
            return None
        reading = self._drawing(state, now)
        if reading.rings or not vesper.visible(m.event.kind, reading.plant, reading.water):
            return None
        # A living passenger shares the water but inherits its own leaf
        # density. Its fan can lose a blade while the host looks the same.
        guest = reading.plant.epiphyte
        current = _Appearance(
            (state.moisture, state.last_update, state.clock.sample),
            structure.root_spread(reading.voice),
            reading.wind,
            moisture.stage(reading.water),
            reading.water < structure.DIEBACK_MOISTURE_THRESHOLD,
            leaves.count(structure.genome_from_seed(reading.plant.seed), reading.water),
            leaves.count(structure.epiphyte_genome(reading.plant.seed), reading.water)
            if guest and guest.structure.active_tips
            else 0,
        )
        if window.appearance is None:
            window.appearance = current
        return reading if window.appearance == current else None

    async def _illuminate(self, window: _Window) -> bool:
        """Try one edit. The public lane is free throughout the expensive work."""
        m = window.moment
        guild = m.event.guild
        if (
            self._outbox.queue
            or self._dirty
            or self._slots.locked()
            or self._public_reads.locked()
            or self._descriptions.locked()
            or self._lane(guild).locked()
            or self._receipts.get(guild) is not m.previous
            or not m.claim(time.monotonic())
        ):
            return False
        reading = self._still_current(window)
        if reading is None:
            return False
        clip = await self._cache.try_animation(
            partial(_animate, reading, m.event.kind, window.guard.checkpoint), guard=window.guard
        )
        del reading
        if clip is None or not m.fresh(time.monotonic()):
            return False
        async with self._lane(guild), self._slots:
            if self._still_current(window) is None:
                return False
            channel = await self._text_channel(m.channel)
            if (
                channel is None
                or not _can_attach(channel)
                or self._receipts.get(guild) is not m.previous
                or not m.fresh(time.monotonic())
                or self._still_current(window) is None
            ):
                return False
            marker = ledger.Receipt("editing")
            await self._route(self._states[guild], marker)

            def valid() -> bool:
                return (
                    self._receipts.get(guild) is marker
                    and _can_attach(channel)
                    and self._still_current(window) is not None
                    # The last reading also spends time from the dispatch budget.
                    and m.start <= time.monotonic() < m.deadline
                )

            if not valid() or not m.publish(time.monotonic()):
                return False
            try:
                reply = await channel.get_partial_message(m.message).edit(
                    embed=clip.embed, attachments=[clip.file(valid)]
                )
            except discord.NotFound:
                await self._route(replace(self._states[guild], message_id=None), ledger.Receipt("missing"))
                return False
            ack = time.monotonic()
            receipt = clip.receipt(time.time())
            if (
                not _own_message(reply, self.user, m.channel, m.message)
                or not _confirmed_portrait(
                    reply, clip.embed, media.FILENAME, media.MIME, receipt.alt, clip.data
                )
                or self._still_current(window) is None
                or not m.confirm(ack)
            ):
                return False
            self._arm_return()
            await self._route(self._states[guild], receipt)
            return m.displayed(time.monotonic()) and self._still_current(window) is not None

    def _request(self, guild: int, *, reconcile: bool = False) -> None:
        if guild not in self._states or self._shut_down:
            return
        if reconcile:
            self._discard_opening(guild)
            self._verify.add(guild)
            self._retries.pop(guild, None)
        if guild in self._retries:
            return
        if not self._outbox.offer(guild):
            self._dirty.setdefault(guild, None)

    def _retry_due(self) -> None:
        for guild, (deadline, _) in list(self._retries.items()):
            if deadline <= time.monotonic() and guild in self._boundaries:
                self._dirty.setdefault(guild, None)
        self._refill()

    def _refill(self) -> None:
        self._outbox.resume()
        for _ in range(len(self._dirty)):
            if len(self._outbox.queue) >= flow.QUEUE or self._shut_down:
                break
            guild, _ = self._dirty.popitem(last=False)
            if guild not in self._boundaries and self._key:
                continue
            if not self._outbox.offer(guild):
                self._dirty[guild] = None

    def _backoff(self, guild: int) -> None:
        count = min(self._retries.get(guild, (0, 0))[1] + 1, 8)
        self._retries[guild] = time.monotonic() + min(86400, 900 * 2 ** (count - 1)), count
        self._dirty.pop(guild, None)

    async def _deliver(self, guild: int) -> None:
        try:
            window = self._openings.get(guild)
            if window and window.moment.stage is vesper.Stage.CANDIDATE:
                complete = False
                try:
                    async with asyncio.timeout(vesper.LIFETIME):
                        complete = await self._illuminate(window)
                except Exception as error:  # noqa: BLE001 — no retry of an optional medium
                    _log.warning("Opening skipped in guild %s (%s).", guild, type(error).__name__)
                finally:
                    if not complete and self._openings.get(guild) is window:
                        self._discard_opening(guild)
                        self._request(guild)
                return
            try:
                async with asyncio.timeout(90):
                    await self.refresh_channel_message(guild)
            except asyncio.CancelledError:
                # The timer may already have handed off its only PNG request.
                # Retain the dirty bit on external cancellation of the worker.
                task = asyncio.current_task()
                if task and task.cancelling():
                    if guild in self._boundaries and not self._cache.closed:
                        self._request(guild)
                    raise
                # The awaited operation was cancelled independently.
                self._backoff(guild)
        except Exception as error:  # noqa: BLE001 — isolate one destination
            self._backoff(guild)
            _log.warning("Delivery deferred in guild %s (%s).", guild, type(error).__name__)
        finally:
            asyncio.get_running_loop().call_soon(self._refill)

    async def on_raw_message_delete(self, payload: discord.RawMessageDeleteEvent) -> None:
        if payload.guild_id is not None:
            self._deleted(payload.guild_id, payload.channel_id, {payload.message_id})

    async def on_raw_bulk_message_delete(self, payload: discord.RawBulkMessageDeleteEvent) -> None:
        if payload.guild_id is not None:
            self._deleted(payload.guild_id, payload.channel_id, payload.message_ids)

    def _deleted(self, guild: int, channel: int, ids: set[int]) -> None:
        state = self._states.get(guild)
        if state and state.channel_id == channel and state.message_id in ids:
            self._removed[guild] = state.message_id
            # Keep the tombstone even if visibility was lost while the
            # event was waiting. READY will reconcile in the new session.
            if not self._key or guild in self._boundaries:
                self._request(guild, reconcile=True)

    async def on_guild_channel_update(
        self, before: discord.abc.GuildChannel, after: discord.abc.GuildChannel
    ) -> None:
        self._visibility(after.guild)
        state = self._states.get(after.guild.id)
        if state and state.channel_id == after.id and (not self._key or after.guild.id in self._boundaries):
            self._request(after.guild.id, reconcile=True)

    async def on_guild_channel_create(self, channel: discord.abc.GuildChannel) -> None:
        self._visibility(channel.guild)

    async def on_guild_role_update(self, before: discord.Role, after: discord.Role) -> None:
        self._visibility(after.guild)

    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel) -> None:
        await self.on_guild_channel_update(channel, channel)

    async def _failed(self, state: storage.GuildState, *, unreachable: bool = False) -> None:
        guild = state.guild_id
        self._backoff(guild)
        old = self._receipts.get(guild)
        receipt = old if old and old.status == "creating" else ledger.Receipt("failed")
        if unreachable and state.channel_unreachable_since is None:
            _log.warning("Living message unreachable for guild %s. Backing off.", guild)
            state = replace(state, channel_unreachable_since=time.time())
        if old != receipt or state.channel_unreachable_since != self._states[guild].channel_unreachable_since:
            await self._route(state, receipt)

    async def refresh_channel_message(self, guild_id: int) -> None:
        await self._publish(guild_id, False)

    def _anchor(self, state: storage.GuildState) -> _Anchor:
        return _Anchor(self._epochs.get(state.guild_id), state.channel_id, state.message_id)

    async def reanchor_channel_message(self, guild_id: int, *, expected: _Anchor | None = None) -> None:
        """Only move the post a viewer saw when asking for their snapshot."""
        await self._publish(guild_id, True, expected)

    async def _publish(self, guild: int, reanchor: bool, expected: _Anchor | None = None) -> None:
        epoch = self._epochs.get(guild)
        # A channel command may finish confirming the durable route after
        # disconnect. Two missing epochs do not establish a live session.
        # Ready will reconcile this binding without losing the founder.
        if self._key and epoch is None:
            return
        async with self._lane(guild), self._slots:
            state = self._states.get(guild)
            if not state or not state.channel_id or self._shut_down or self._epochs.get(guild) is not epoch:
                return
            if expected is not None and expected != self._anchor(state):
                return
            window = self._openings.get(guild)
            if window:
                if (
                    not reanchor
                    and window.moment.displayed(time.monotonic())
                    and self._still_current(window) is not None
                ):
                    return
                self._discard_opening(guild)
            # Consume only the reconciliation requested before this attempt.
            # Another request may arrive during any of the awaits below.
            verify = guild in self._verify
            self._verify.discard(guild)
            complete = False
            try:
                channel = await self._text_channel(state.channel_id)
                if self._shut_down or self._epochs.get(guild) is not epoch:
                    return
                if channel is None:
                    await self._failed(state, unreachable=True)
                    return
                await self._send_current(guild, channel, reanchor, verify)
                complete = True
            except discord.Forbidden:
                latest = self._states[guild]
                if self._receipts.get(guild) == ledger.Receipt("creating"):
                    await self._route(latest, ledger.Receipt("failed"))
                await self._failed(latest, unreachable=True)
            except (discord.HTTPException, aiohttp.ClientError, OSError) as exc:
                # A server error or a lost response leaves the preflight marker in place.
                if isinstance(exc, discord.HTTPException) and 400 <= exc.status < 500:
                    latest = self._states[guild]
                    await self._route(latest, ledger.Receipt("failed"))
                self._backoff(guild)
                _log.warning("Discord delivery deferred for guild %s (%s).", guild, type(exc).__name__)
            finally:
                if not complete:
                    if verify:
                        self._verify.add(guild)
                    if window and self._epochs.get(guild) is epoch:
                        # A failed reanchor also consumed the return timer.
                        self._request(guild)

    async def _find_post(self, channel: discord.TextChannel, target: int) -> discord.Message | None:
        """Recover at most one plausible destination. History alone never proves delivery."""
        if self.user is None:
            return None
        found = None
        async for message in channel.history(limit=50):
            if not _own_message(message, self.user, target):
                continue
            if message.attachments:
                if len(message.attachments) != 1 or message.attachments[0].filename != PLANT_IMAGE_FILENAME:
                    continue
            elif len(message.embeds) != 1 or not _local_png(message.embeds[0].image.url, target):
                continue
            if found is not None:
                return None
            found = message
        return found

    async def _png_digest(self, data: bytes | bytearray) -> bytes:
        return await _limited_read(self._public_reads, lambda: hashlib.sha256(data).digest())

    async def _png_matches(
        self,
        reply: discord.Message,
        channel: int,
        receipt: ledger.Receipt,
        *,
        recover: bool = False,
        size: int | None = None,
    ) -> bool:
        """Separate a proven mismatch from a read that cannot establish delivery."""
        panels: list[discord.Embed] = getattr(reply, "embeds", [])
        image = panels[0].image if len(panels) == 1 else None
        # The pinned EmbedMediaProxy retains optional REST keys outside its type stub.
        description = getattr(image, "description", None)
        mime = getattr(image, "content_type", None)
        if mime not in (None, "image/png") or (
            description is not None
            and (not isinstance(description, str) or flow.digest(description) != receipt.alt)
        ):
            return False
        attachment = None
        if reply.attachments:
            item = reply.attachments[0]
            kind = getattr(item, "content_type", None)
            if (
                kind not in (None, "image/png")
                or not _attached(reply, PLANT_IMAGE_FILENAME, kind, receipt.alt)
                or (size is not None and getattr(item, "size", None) != size)
            ):
                return False
            if not recover and (kind or mime):
                return True
            # An interrupted edit has no receipt linking these bytes to this drawing.
            url = getattr(item, "url", None)
            attachment = getattr(item, "id", None)
            if attachment is None or not _local_png(url, channel, attachment):
                if kind is None and not recover:
                    raise OSError("Missing portrait type")
                return False
        else:
            if image is None:
                return False
            url = image.url
            if (
                not _local_png(url, channel)
                or image.width not in (None, render.WIDTH)
                or image.height not in (None, render.HEIGHT)
            ):
                return False
            if description is None and not recover:
                raise _MissingPortraitDescription
        assert url is not None
        data = await _read_png(url, channel, attachment)
        if await self._png_digest(data) != receipt.content:
            return False
        # A newer drawing can still replace stale bytes. Never keep uploading
        # the same file to compensate for an omitted accessibility field.
        if not reply.attachments and description is None:
            raise _MissingPortraitDescription
        return True

    async def _confirm_png(
        self,
        channel: discord.TextChannel,
        target: int,
        reply: discord.Message,
        embed: discord.Embed,
        receipt: ledger.Receipt,
        png: bytes | None,
    ) -> None:
        """A missing image description may be exposed by one fresh read of the same post."""
        size = len(png) if png is not None else None
        if not _matches_panel(reply, embed):
            raise OSError("Unconfirmed portrait panel")
        try:
            if await self._png_matches(reply, target, receipt, size=size):
                return
        except _MissingPortraitDescription:
            try:
                fresh = await channel.fetch_message(reply.id)
            except discord.HTTPException:
                # A verification error must never act like a failed PATCH or a deleted post.
                raise _MissingPortraitDescription from None
            if (
                _own_message(fresh, self.user, target, reply.id)
                and _matches_panel(fresh, embed)
                and await self._png_matches(
                    fresh, target, receipt, recover=bool(fresh.attachments), size=size
                )
            ):
                return
        raise OSError("Unconfirmed portrait media")

    def _superseded(self, state: storage.GuildState, epoch: object | None, verify: bool) -> bool:
        """Check after preparation and again after persisting intent.

        A new observation session reconciles independently. A change to the
        durable body or water sample needs a fresh reading in this session.
        Once Discord owns the call only the lane can order the next edit.
        """
        guild = state.guild_id
        if self._shut_down or self._epochs.get(guild) is not epoch:
            return True
        latest = self._states[guild]
        if (
            latest.structure is not state.structure
            or latest.last_update != state.last_update
            or latest.moisture != state.moisture
            or (state.message_id is not None and self._removed.get(guild) == state.message_id)
        ):
            self._request(guild, reconcile=verify)
            return True
        return False

    async def _begin_post(self, state: storage.GuildState, epoch: object | None, verify: bool) -> bool:
        """Only retract our own marker when we know no POST was attempted."""
        if self._superseded(state, epoch, verify):
            return False
        marker = ledger.Receipt("creating")
        try:
            await self._route(state, marker)
        except asyncio.CancelledError:
            if self._receipts.get(state.guild_id) is marker:
                await self._route(state, ledger.Receipt("missing"))
            raise
        if self._superseded(state, epoch, verify):
            await self._route(state, ledger.Receipt("missing"))
            return False
        return True

    async def _send_current(
        self, guild: int, channel: discord.TextChannel, reanchor: bool, verify: bool
    ) -> None:
        epoch = self._epochs.get(guild)
        state = self._states[guild]
        target = state.channel_id
        assert target is not None
        previous = self._receipts.get(guild, ledger.Receipt("missing"))
        checked = None
        if previous.status == "creating":
            try:
                checked = await self._find_post(channel, target)
            except discord.HTTPException:
                # A failed history lookup says nothing about the previous POST.
                self._backoff(guild)
                return
            if checked is None:
                self._backoff(guild)
                _log.warning("Check the uncertain post in guild %s before rebinding.", guild)
                return
            state = replace(state, message_id=checked.id)
            previous = ledger.Receipt("editing")
            await self._route(state, previous)
            reanchor = False
        if self._shut_down or self._epochs.get(guild) is not epoch:
            return
        if state.message_id and self._removed.pop(guild, None) == state.message_id:
            state = replace(state, message_id=None)
        if state.message_id is not None and reanchor:
            with contextlib.suppress(discord.NotFound):
                await channel.get_partial_message(state.message_id).delete()
            state = replace(state, message_id=None)
        if not state.message_id and self._states[guild].message_id:
            previous = ledger.Receipt("missing")
            await self._route(state, previous)
            checked = None
        now = time.time()
        force_edit = False
        due = verify or not 0 <= now - (previous.confirmed or 0) < flow.VERIFY_INTERVAL
        if (
            state.message_id
            and checked is None
            and (previous.status == "editing" or (previous.status == "sent" and due))
        ):
            try:
                checked = await channel.fetch_message(state.message_id)
                if not _own_message(checked, self.user, target, state.message_id):
                    # Keep requiring a read on retries. Never edit a disputed destination.
                    await self._route(state, ledger.Receipt("editing"))
                    raise OSError("Unconfirmed portrait destination")
            except discord.NotFound:
                state = replace(state, message_id=None)
                previous = ledger.Receipt("missing")
                await self._route(state, previous)
            except discord.Forbidden:
                # No Read Message History permission. An edit probes the existing target.
                force_edit = True
        if self._shut_down or self._epochs.get(guild) is not epoch:
            return
        state = replace(self._states[guild])
        now = time.time()
        drawing = self._drawing(state, now)
        image, embed, description = await _limited_read(self._public_reads, lambda: _describe(drawing))
        alt = flow.digest(description)
        panel = _panel(embed, PLANT_IMAGE_FILENAME)
        confirmed = previous.status == "sent" and state.message_id is not None
        content = previous.content
        png = None
        if not confirmed or image != previous.image or alt != previous.alt:
            png = await self._render_bytes(*drawing, key=image)
            content = await self._png_digest(png)
        same = confirmed and content == previous.content and alt == previous.alt
        receipt = ledger.Receipt("sent", image, content, panel, alt, now)
        if checked is not None:
            force_edit = not _matches_panel(checked, embed)
            if same or not confirmed:
                try:
                    same = await self._png_matches(
                        checked, target, receipt, recover=not confirmed, size=len(png) if png else None
                    )
                except OSError:
                    if confirmed:
                        await self._route(state, ledger.Receipt("editing"))
                    raise
                if not same and png is None:
                    png = await self._render_bytes(*drawing, key=image)
                    receipt = replace(receipt, content=await self._png_digest(png))
        else:
            force_edit = force_edit or panel != previous.panel
        if self._superseded(state, epoch, verify):
            return
        if same and not force_edit:
            self._retries.pop(guild, None)
            if checked is None:
                if image != previous.image:
                    await self._route(state, replace(previous, image=image))
                return
        elif state.message_id is not None:
            await self._route(state, ledger.Receipt("editing"))
            if self._superseded(state, epoch, verify):
                # No PATCH was attempted. Retain the last undisturbed evidence.
                if confirmed and checked is None and not force_edit:
                    await self._route(state, previous)
                return
            try:
                partial = channel.get_partial_message(state.message_id)
                if same:
                    reply = await partial.edit(embed=embed)
                else:
                    assert png is not None
                    reply = await partial.edit(
                        embed=embed,
                        attachments=[_plant_file(png, description)],
                    )
                if not _own_message(reply, self.user, target, state.message_id):
                    raise OSError("Unconfirmed portrait destination")
                await self._confirm_png(channel, target, reply, embed, receipt, png)
            except discord.NotFound:
                state = replace(state, message_id=None)
                await self._route(state, ledger.Receipt("missing"))
        if state.message_id is None:
            if png is None:
                png = await self._render_bytes(*drawing, key=image)
                receipt = replace(receipt, content=await self._png_digest(png))
            if not await self._begin_post(state, epoch, verify):
                return
            message = await channel.send(
                embed=embed,
                nonce=secrets.randbits(63),
                file=_plant_file(png, description),
            )
            if not _own_message(message, self.user, target):
                # Leave the creating marker. Only history can resolve this POST.
                raise OSError("Unconfirmed portrait destination")
            state = replace(state, message_id=message.id)
            try:
                await self._confirm_png(channel, target, message, embed, receipt, png)
            except (OSError, asyncio.CancelledError):
                # The destination is known even if the CDN read never completed.
                await self._route(state, ledger.Receipt("editing"))
                raise
        if state.channel_id and state.channel_unreachable_since is not None:
            _log.info("Living message for guild %s is deliverable again.", guild)
        await self._route(
            replace(state, channel_unreachable_since=None), replace(receipt, confirmed=time.time())
        )
        self._retries.pop(guild, None)

    def living_message_needs_reanchor(self, state: storage.GuildState) -> bool:
        """True if the living message is missing or has newer messages below it."""
        if state.message_id is None:
            return True
        channel = self.get_channel(state.channel_id) if state.channel_id else None
        if not isinstance(channel, discord.TextChannel):
            return False
        last = channel.last_message_id
        return last is not None and last != state.message_id

    async def _delete_message(self, channel: discord.TextChannel, message_id: int) -> None:
        """Best-effort delete a message by id, ignoring an already-gone one."""
        with contextlib.suppress(discord.NotFound, discord.Forbidden):
            await channel.get_partial_message(message_id).delete()

    async def _remove_stale_message(self, channel_id: int, message_id: int) -> None:
        """Delete a living message left behind in a channel the plant moved away from."""
        channel = await self._text_channel(channel_id)
        if channel is not None:
            await self._delete_message(channel, message_id)


client = EpiphyteClient()


async def require_guild(interaction: discord.Interaction) -> int | None:
    """Return the interaction's guild id, or reply with the DM error and ``None``.

    Every slash command is guild-only, since a server is what the plant belongs
    to. Shared so the three commands give the exact same ephemeral refusal
    instead of drifting apart over time.
    """
    if interaction.guild_id is not None:
        return interaction.guild_id
    await interaction.response.send_message(
        "Epiphyte only grows on servers, not in direct messages.",
        ephemeral=True,
    )
    return None


async def require_manage_channels(interaction: discord.Interaction) -> bool:
    """Return whether the invoker may configure the plant's channel; refuse if not.

    Only Manage Channels (or Administrator, which implies it) may bind or move
    the plant: unlike every other interaction with Epiphyte, this is a
    permanent, server-wide fixture rather than an ordinary member-facing
    action, so it is gated the same way a channel's own settings would be.
    Checked via :attr:`discord.Interaction.permissions` — the invoker's already
    -resolved permissions in the channel the command was run from — so this
    needs no extra API call and reflects the same permissions Discord itself
    used to decide whether to show the command at all.
    """
    permissions = interaction.permissions
    if permissions.manage_channels or permissions.administrator:
        return True
    await interaction.response.send_message(
        "Setting or moving the plant's channel needs the **Manage Channels** "
        "permission (or Administrator) — it's a permanent, server-wide fixture, "
        "not something every member can relocate.",
        ephemeral=True,
    )
    return False


@client.tree.command(
    name="plant",
    description="Show the plant right now, and bring it back into view.",
)
@app_commands.checks.cooldown(1, PLANT_COMMAND_COOLDOWN_SECONDS)
async def plant(interaction: discord.Interaction) -> None:
    """Render an immediate personal snapshot and re-anchor the living message.

    Growth is the metabolic tick's job now, so this never grows the plant. It
    renders the current state (moisture decayed to this moment, for display) as an
    ephemeral snapshot for the caller, opening on the same face the living channel
    message wears — the full-size plant and its own words — with a button that
    turns it over to every reading behind it (see :class:`PlantSnapshotView`).
    This is the only surface in the project where those readings appear at all:
    the living message is the plant, and somebody who wants the numbers has to
    ask. If the living channel message has scrolled out of view it quietly moves
    it back to the bottom. If the living message currently cannot be delivered —
    the bound channel is gone, or it's there but the bot can't post in it — this
    is also the one place that says so, with a wording matched to whichever of
    the two it currently is (see :meth:`EpiphyteClient._channel_trouble_message`):
    the living channel message itself can hardly speak up when it cannot even be
    posted.

    The interaction is acknowledged (deferred, ephemerally) before anything
    slow happens. Rendering is O(body size) and a body only ever grows, so an
    old enough plant would otherwise eventually miss Discord's three-second
    acknowledgement window and the user would see a bare "This interaction
    failed"; the replies that need no render still answer directly.
    """
    started = asyncio.get_running_loop().time() if client._health else 0.0
    guild_id = await require_guild(interaction)
    if guild_id is None:
        return
    if client.is_quarantined(guild_id):
        await interaction.response.send_message(QUARANTINE_MESSAGE, ephemeral=True)
        return
    state = client.state(guild_id)
    if state is None or state.channel_id is None:
        await interaction.response.send_message(
            "No channel set yet. Use `/epiphyte-channel` to choose which channel the plant lives in.",
            ephemeral=True,
        )
        return

    # Capture three scalar references before the first wait. The public
    # post may move while Discord acknowledges or the private PNG renders.
    anchor = client._anchor(state)
    await interaction.response.defer(ephemeral=True, thinking=True)
    if client._health:
        client._health.ack = max(client._health.ack, asyncio.get_running_loop().time() - started)
    state = client.state(guild_id) or state
    drawing = client._drawing(state, time.time())

    def snapshot() -> tuple[bytes, discord.Embed, str, discord.Embed]:
        # Both the alt text and the instruments can scan every node.
        return (*_describe(drawing), build_instrument_embed(drawing.water, drawing.plant, drawing.rings))

    key, face, description, readings = await client._read_portrait(snapshot)
    png = await client._render_bytes(*drawing, key=key)
    view = PlantSnapshotView(face, readings, author_id=interaction.user.id)
    content: str = discord.utils.MISSING  # a follow-up takes no content=None
    if state.channel_id and state.channel_unreachable_since is not None:
        content = await client._channel_trouble_message(state.channel_id)
    try:
        view.message = await interaction.followup.send(
            content=content,
            embed=view.embed,
            file=_plant_file(png, description),
            view=view,
            ephemeral=True,
            wait=True,
        )
        interaction.extras[ANSWERED_EXTRA] = True
        if client._health:
            client._health.reply = max(client._health.reply, asyncio.get_running_loop().time() - started)
    except (discord.Forbidden, discord.HTTPException):
        _log.exception("Failed to send the /plant snapshot for guild %s.", guild_id)
        return

    if client.living_message_needs_reanchor(state):
        await client.reanchor_channel_message(guild_id, expected=anchor)


@plant.error
async def on_plant_error(interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
    """Answer a cooldown hit with a plain wait time instead of a silent failure.

    Only the cooldown is handled here; every other error is
    :func:`on_command_error`'s, which discord.py calls right after this one.

    The wait rounds up, not to the nearest second: someone caught right at the
    tail of the window (e.g. 0.3s left) still has to wait a moment, and a
    message reading "in 0s" would say try again *now* while still blocking it.
    """
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"Slow down — try `/plant` again in {math.ceil(error.retry_after)}s.",
            ephemeral=True,
        )


@client.tree.error
async def on_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
    """Log any unexpected command failure and tell the invoker in plain words.

    discord.py calls this after a command's own handler for every error. Without
    it, a failure left the interaction unanswered and Discord showed the bare
    "This interaction failed". The details — command, guild id and traceback —
    go to the log, never to the user. A cooldown is the one expected error and is
    answered by :func:`on_plant_error`; it is not logged.

    The reply goes wherever the interaction still accepts one: as the response
    if none was sent yet, as a follow-up if the command had only deferred, and
    nowhere once the command's real answer was delivered (see
    :data:`ANSWERED_EXTRA`), so a late failure never contradicts a reply that
    already succeeded.
    """
    if isinstance(error, app_commands.CommandOnCooldown):
        return
    name = interaction.command.name if interaction.command is not None else "?"
    _log.error("Command /%s failed in guild %s.", name, interaction.guild_id, exc_info=error)
    try:
        if not interaction.response.is_done():
            await interaction.response.send_message(COMMAND_FAILED_MESSAGE, ephemeral=True)
        elif not interaction.extras.get(ANSWERED_EXTRA):
            await interaction.followup.send(COMMAND_FAILED_MESSAGE, ephemeral=True)
    except discord.HTTPException:
        _log.warning("Could not tell the invoker that /%s failed in guild %s.", name, interaction.guild_id)


@contextlib.contextmanager
def _binding_display(guild: int, channel: int) -> Iterator[None]:
    """Keep the live display owed if a binding command loses its caller after commit."""
    try:
        yield
    except BaseException:
        state = client.state(guild)
        if state and state.channel_id == channel and guild in client._boundaries:
            # Re-enter the ordinary lane. The durable receipt still decides
            # whether to reconcile, edit, create or leave a confirmed post.
            client._request(guild)
        raise


class ConfirmGerminationView(discord.ui.View):
    """One-time confirmation gate before a guild's first, permanent plant germinates.

    Only ever shown from the ``client.state(guild_id) is None`` branch of
    ``/epiphyte-channel`` — rebinding an existing plant to a new channel never
    goes through this view, and never re-triggers this notice. Silently expires
    with no plant created if nobody presses the button.
    """

    def __init__(self, guild_id: int, channel: discord.TextChannel, author_id: int) -> None:
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self._guild_id = guild_id
        self._channel = channel
        self._author_id = author_id
        self._confirming = asyncio.Lock()
        self.message: discord.Message | None = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Only the person who ran the command may press the confirm button."""
        if interaction.user.id != self._author_id:
            await interaction.response.send_message(
                "Only the person who ran this command can confirm it.", ephemeral=True
            )
            return False
        return True

    async def on_timeout(self) -> None:
        """Grey out the confirm button on the original message once the window expires."""
        async with self._confirming:
            if self.confirm.disabled:
                return
            self.confirm.disabled = True
            if self.message is not None:
                with contextlib.suppress(discord.HTTPException):
                    await self.message.edit(
                        content=(
                            "This confirmation window has expired. "
                            "Use `/epiphyte-channel` again to choose a channel."
                        ),
                        view=self,
                    )

    @discord.ui.button(label="Understood — plant it", style=discord.ButtonStyle.success)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        """Germinate the plant and post its living message in the chosen channel.

        If another confirmation already germinated this guild's plant while
        this view was open — two people confirming moments apart — this
        dialog no longer applies: it says so instead of silently resetting the
        plant that just came up (see :meth:`EpiphyteClient.germinate_plant`).
        """
        if self._confirming.locked() or self.confirm.disabled or self.is_finished():
            await interaction.response.defer()
            return
        async with self._confirming:
            # A component can defer the update of its own private message.
            # A cold guild opening or the first SQL commit can outlast the
            # interaction deadline even without a competing confirmation.
            await interaction.response.defer()
            with _binding_display(self._guild_id, self._channel.id):
                planted = await client.germinate_plant(self._guild_id, self._channel.id, time.time())
                self.confirm.disabled = True
                self.stop()
                state = client.state(self._guild_id)
                if not planted:
                    content = (
                        "This server already has a plant now. Another confirmation went through first. "
                        "Use `/epiphyte-channel` again to move the existing plant."
                        if state
                        else "I couldn't confirm this planting. Please check the plant before retrying."
                    )
                    await interaction.edit_original_response(content=content, view=None)
                    return
                assert state is not None
                greeting = voice.germination_greeting(state.structure.seed)
                warning = permission_warning(self._channel)
                try:
                    await interaction.edit_original_response(
                        content=(
                            f"{greeting}\n\n"
                            f"It lives in {self._channel.mention} from now on. Messages from people in "
                            "visible channels water it, and it will grow there on its own over time."
                            + (f"\n\n{warning}" if warning else "")
                        ),
                        view=None,
                    )
                except (discord.HTTPException, aiohttp.ClientError, OSError) as exc:
                    _log.warning("Private planting reply unavailable (%s).", type(exc).__name__)
                await client.refresh_channel_message(self._guild_id)


@client.tree.command(
    name="epiphyte-channel",
    description="Choose the channel the plant is displayed in.",
)
@app_commands.describe(channel="The text channel the plant's living message is posted in.")
async def epiphyte_channel(interaction: discord.Interaction, channel: discord.TextChannel) -> None:
    """Bind the plant's display channel and post its living message there.

    Restricted to members with Manage Channels or Administrator (see
    :func:`require_manage_channels`) — both on a guild's very first binding
    and on every later rebind, since either can move or create this permanent,
    server-wide fixture. A guild's very first binding does not germinate on
    the spot: it shows a one-time persistence notice with a confirm button
    (see :class:`ConfirmGerminationView`) so nobody creates a permanent plant
    by accident. Rebinding an already-germinated plant to a new channel needs
    no such confirmation and proceeds immediately, as before.
    """
    guild_id = await require_guild(interaction)
    if guild_id is None:
        return
    if not await require_manage_channels(interaction):
        return
    if client.is_quarantined(guild_id):
        await interaction.response.send_message(QUARANTINE_MESSAGE, ephemeral=True)
        return

    if client.state(guild_id) is None:
        warning = permission_warning(channel)
        view = ConfirmGerminationView(guild_id, channel, interaction.user.id)
        await interaction.response.send_message(
            "🌱 This server doesn't have a plant yet. Starting one here creates "
            "**one permanent plant tied to this server's id**. Eligible messages from people "
            "in visible channels water it. Activity uses short-lived pseudonymous records. "
            "The plant grows into a shape drawn from "
            "its own history over time. The bot keeps earlier plants, their portraits, "
            "yearly rings and major life events with this server.\n\n"
            "Kicking the bot and re-inviting it later does **not** reset it: the "
            "state lives independently of the bot's membership, so the plant just "
            "picks up where it left off. There is deliberately no delete or reset "
            "command.\n\n" + (f"{warning}\n\n" if warning else "") + f"Plant it in {channel.mention}?",
            view=view,
            ephemeral=True,
        )
        view.message = await interaction.original_response()
        return

    previous = client.state(guild_id)
    waiting = (
        client._storage_path is not None
        or client._lane(guild_id).locked()
        or client._message_lock(guild_id).locked()
        or client._guild_db_lock(guild_id).locked()
        or (previous and previous.channel_id != channel.id and previous.message_id is not None)
    )
    if waiting:
        await interaction.response.defer(ephemeral=True, thinking=True)
    with _binding_display(guild_id, channel.id):
        await client.set_channel(guild_id, channel.id, clean_up=True)
        try:
            # Removing the old post can take time outside the delivery
            # lane. A newer binding can already have replaced this one.
            current = client.state(guild_id)
            if not current or current.channel_id != channel.id:
                confirmation = "The display channel changed again before I could confirm your choice."
            else:
                warning = permission_warning(channel)
                confirmation = (
                    f"🌱 The plant now lives in {channel.mention}. Messages from people in visible "
                    "channels water it, and it will grow there on its own over time."
                    + (f"\n\n{warning}" if warning else "")
                )
            if waiting:
                await interaction.followup.send(confirmation, ephemeral=True)
            else:
                await interaction.response.send_message(confirmation, ephemeral=True)
        except (discord.HTTPException, aiohttp.ClientError, OSError) as exc:
            _log.warning("Private channel reply unavailable (%s).", type(exc).__name__)

        # Post (or refresh) the living message in the now-current channel.
        await client.refresh_channel_message(guild_id)


@client.tree.command(
    name="help",
    description="Explain what Epiphyte is and what its commands do.",
)
async def help_command(interaction: discord.Interaction) -> None:
    """Send a private, paginated explanation of the project's mechanic and commands."""
    guild_id = await require_guild(interaction)
    if guild_id is None:
        return
    pages = build_help_pages()
    view = HelpView(pages, interaction.user.id)
    try:
        await interaction.response.send_message(embed=pages[0], view=view, ephemeral=True)
        view.message = await interaction.original_response()
    except (discord.Forbidden, discord.HTTPException):
        _log.exception("Failed to send the /help embed for guild %s.", guild_id)


def _require_existing() -> bool:
    value = os.getenv(EXISTING_ENV, "0")
    if value not in ("0", "1"):
        raise ValueError(f"{EXISTING_ENV} must be 0 or 1")
    return value == "1"


def _private_errors(record: logging.LogRecord) -> bool:
    """Keep exception kinds in service logs without raw REST responses or event details."""
    if record.exc_info:
        _, error, tb = record.exc_info
        record.msg = f"{record.msg} ({type(error).__name__})"
        frames = []
        while tb:
            frame = tb.tb_frame
            frames.append(f"  {frame.f_globals.get('__name__')}.{frame.f_code.co_name}, line {tb.tb_lineno}")
            tb = tb.tb_next
        record.exc_info = None
        record.exc_text = "\n".join(["Traceback (most recent call last)", *frames]) if frames else None
    return True


def _configure_logging() -> None:
    """Set up logging the way ``discord.Client.run`` would, plus this bot's own logger.

    ``run`` configures only the ``discord`` logger, which left ``epiphyte``'s
    INFO lines unprinted and its warnings in Python's bare last-resort format.
    The bot's logger now shares the library's handler and format.
    """
    discord.utils.setup_logging(root=False)  # exactly what run() does by default
    if not _log.handlers:
        for handler in logging.getLogger("discord").handlers:
            if not isinstance(handler, logging.NullHandler):
                _log.addHandler(handler)
    for handler in _log.handlers:
        handler.addFilter(_private_errors)
    _log.setLevel(logging.INFO)
    _log.propagate = False


def _is_shutdown_fallout(error: Exception) -> bool:
    """Whether ``error`` is what a call in flight raises when shutdown closes its session.

    Exactly the two shapes the pinned versions (discord.py 2.7.1, aiohttp
    3.14.x) were measured to raise, on Python 3.11 and 3.14, when the HTTP
    client is closed under a login, a command sync or any other request:

    * ``aiohttp.ClientConnectionError("Connector is closed.")`` for a call in
      flight (discord.py does not wrap it);
    * ``RuntimeError("Session is closed")`` for a call made after the close.

    Matched by exact type and message, so subclasses do not count: a DNS
    failure, a reset connection or any :class:`discord.HTTPException` (403,
    429, 5xx) is a genuine error even when it happens to arrive after the
    signal. ``tests/test_shutdown.py`` reproduces both shapes against the
    installed libraries, so a dependency update that changes them fails there.
    """
    if type(error) is aiohttp.ClientConnectionError:
        return str(error) == "Connector is closed."
    return type(error) is RuntimeError and str(error) == "Session is closed"


async def _serve(token: str) -> None:
    """Run the client until Discord disconnects for good or SIGTERM/SIGINT arrives.

    ``discord.Client.run`` installs no signal handler, and in the container the
    bot is PID 1, for which the kernel ignores any signal without one: every
    ``docker compose up -d`` used to wait out the ten-second grace period and
    end in SIGKILL, so :meth:`EpiphyteClient.close` never ran. Both signals now
    trigger exactly that close.
    """
    loop = asyncio.get_running_loop()
    stop = asyncio.Event()

    def on_signal() -> None:
        client.note_shutdown_signal()
        stop.set()

    for signum in SHUTDOWN_SIGNALS:
        loop.add_signal_handler(signum, on_signal)
    # Deliberately not `async with client`: its exit awaits discord.py's own
    # closing task, which can sit in the 30 s websocket close timeout. login()
    # does the loop setup that `async with` would have done.
    serving = asyncio.create_task(client.start(token))
    stopping = asyncio.create_task(stop.wait())
    try:
        done, _ = await asyncio.wait({serving, stopping}, return_when=asyncio.FIRST_COMPLETED)
        if stopping not in done:
            await serving  # re-raises a login or connection failure
            return
        _log.info("Shutdown signal received.")
        await client.close()
        # A closed client's connect loop returns by itself; never let a stuck
        # one hold the process past Docker's grace period.
        # wait_for also waits for cancellation to finish. A setup_hook
        # owning a database write may still be waiting on a real thread.
        returned, _ = await asyncio.wait(
            {serving}, timeout=client.shutdown_time_left(SHUTDOWN_GATEWAY_SECONDS)
        )
        if not returned:
            serving.cancel()
            _log.warning("Gateway task did not stop after close; cancelled it.")
            return
        try:
            await serving
        except Exception as error:  # noqa: BLE001 — classified, logged and turned into exit 1
            # A signal during startup (login, setup_hook's command sync) closes
            # the HTTP session under a call still in flight, which then fails.
            # That failure is the shutdown's own doing, not a fault. Anything
            # else is genuine: the shutdown has already run to completion, so
            # it is logged with its traceback and makes the process exit 1.
            if _is_shutdown_fallout(error):
                _log.warning("Startup was interrupted by the shutdown.", exc_info=True)
            else:
                client._error_after_signal = True
                _log.error("Unexpected error after the shutdown signal.", exc_info=True)
    finally:
        stopping.cancel()
        await client.close()  # no-op after the first call


async def _finish_loop(pending: list[asyncio.Task]) -> None:
    """Drain cancelled owners and generators while the shutdown budget allows."""
    if pending:
        results = await asyncio.gather(*pending, return_exceptions=True)
        _log_teardown_failures(pending, results)
    await asyncio.get_running_loop().shutdown_asyncgens()


def _run_event_loop(token: str, executor: ThreadPoolExecutor) -> None:
    """Run :func:`_serve` on a fresh event loop whose blocking calls use ``executor``.

    What :func:`asyncio.run` does, minus one step: it never calls
    ``loop.shutdown_default_executor()``, which on Python 3.11 waits without any
    timeout for every worker thread, so one render still running would hold the
    process past Docker's SIGKILL. The executor is shut down without waiting
    instead, and :func:`main` decides how long to wait for its threads.
    """
    loop = asyncio.new_event_loop()
    loop.set_default_executor(executor)
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_serve(token))
    finally:
        try:
            pending = list(asyncio.all_tasks(loop))
            for task in pending:
                task.cancel()
            drain = loop.create_task(_finish_loop(pending))
            remaining = client.shutdown_time_left(SHUTDOWN_BUDGET_SECONDS)
            done, _ = loop.run_until_complete(asyncio.wait({drain}, timeout=remaining))
            if done:
                drain.result()
            else:
                client._teardown_timed_out = True
                _log.error("Shutdown budget exhausted while draining background work.")
        finally:
            if client._shutdown_started is not None:
                _ignore_further_signals(loop)
            executor.shutdown(wait=False, cancel_futures=True)
            asyncio.set_event_loop(None)
            loop.close()


def _log_teardown_failures(tasks: list[asyncio.Task], results: list[object]) -> None:
    """Log every task that raised something other than its cancellation at teardown.

    ``asyncio.run`` reports these through the loop's exception handler; the
    ``gather(..., return_exceptions=True)`` that replaces it here would
    otherwise drop them without a trace.
    """
    for task, result in zip(tasks, results, strict=True):
        if isinstance(result, BaseException) and not isinstance(result, asyncio.CancelledError):
            _log.warning(
                "Task %s failed while being cancelled at shutdown.", task.get_name(), exc_info=result
            )


def _ignore_further_signals(loop: asyncio.AbstractEventLoop) -> None:
    """Ignore SIGTERM and SIGINT for the rest of a process that is shutting down.

    ``loop.close()`` would otherwise put the defaults back, and a second Ctrl-C
    while :func:`main` waits for a busy worker would raise KeyboardInterrupt
    there: past the bounded exit, into an interpreter exit that joins the
    worker for as long as it runs. A signal landing between the two calls below
    raises that KeyboardInterrupt here instead, which :func:`main` catches.
    """
    for signum in SHUTDOWN_SIGNALS:
        loop.remove_signal_handler(signum)
        signal.signal(signum, signal.SIG_IGN)


def _exit_within_budget(status: int) -> None:
    """After a shutdown, wait for busy worker threads only until the budget ends.

    Python joins every executor thread at interpreter exit, so a render still
    running in one would otherwise hold the process open for as long as it
    takes. By now the database is closed (unless the close deadline cut it off,
    in which case leaving is what SIGKILL would have done anyway, and
    ``status`` is 1), so the only thing a worker can still be doing is
    computing a picture nobody will see. Leaves with ``status`` if any worker is
    still busy then; returns otherwise.
    """
    workers = [
        thread
        for thread in threading.enumerate()
        if thread.name.startswith(WORKER_THREAD_PREFIX) and thread.is_alive()
    ]
    for thread in workers:
        thread.join(client.shutdown_time_left(SHUTDOWN_BUDGET_SECONDS))
    busy = [thread for thread in workers if thread.is_alive()]
    if busy:
        _log.warning("Exiting with %d worker thread(s) still busy.", len(busy))
        logging.shutdown()
        os._exit(status)


def main() -> None:
    """Read the token from the environment and run the bot until it is told to stop.

    The token is read here, not at import time, so the module can be imported
    without a token (smoke test). A failure before any shutdown began (bad
    token, unreadable database) propagates and exits non-zero with its
    traceback.

    Once a shutdown has begun it always runs to completion, and the exit status
    then says how it went:

    * **0** if every database connection was closed, the final WAL checkpoint
      did not fail, and nothing unexpected was raised after the signal. A
      checkpoint that another process's reader kept *busy* still exits 0: it is
      logged as a warning, and every commit is durable in the WAL.
    * **1** if a connection could not be closed, the close deadline cut the
      shutdown off before the database was closed, the final checkpoint
      raised, or an error other than the expected fallout of closing the HTTP
      session (:func:`_is_shutdown_fallout`) was raised after the signal. The
      reason is logged.
    """
    token = os.getenv(TOKEN_ENV)
    if not token:
        raise SystemExit(
            f"Environment variable {TOKEN_ENV} is not set. The bot cannot start without a token."
        )
    if _require_existing():
        storage.check_activation(storage.DEFAULT_DB_PATH, identity.read_key(), require_existing=True)
    _configure_logging()
    executor = ThreadPoolExecutor(thread_name_prefix=WORKER_THREAD_PREFIX)
    try:
        _run_event_loop(token, executor)
    except KeyboardInterrupt:
        # Ctrl-C before the loop was serving, or a second one in the instant
        # _ignore_further_signals hands the signals over: only the latter is
        # part of a shutdown, which then still ends the usual way.
        if client._shutdown_started is None:
            raise
    if client._shutdown_started is None:
        return
    failure = client.shutdown_failure()
    if failure is not None:
        _log.error("Exiting with status 1: %s.", failure)
    status = 0 if failure is None else 1
    _exit_within_budget(status)
    if status:
        raise SystemExit(status)


if __name__ == "__main__":
    main()
