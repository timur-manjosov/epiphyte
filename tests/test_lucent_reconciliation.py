"""Synthetic REST only. Exercise discord.py's multipart, JSON and message constructors."""

import asyncio
import hashlib
import json
from collections import Counter
from contextlib import asynccontextmanager
from copy import deepcopy
from email import policy
from email.parser import BytesParser
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

import aiohttp
import discord
import pytest
from test_vesper_delivery import record

import bot
import flow
import ledger
import structure
from lab import receipts, transport

PATH = "https://cdn.discordapp.com/attachments/1001/3001/plant.png"
QUERY = "?ex=71abcdef&is=71abc000&hm=" + "a" * 64 + "&"


class Wire:
    """Hold only a synthetic bot's remote state across client and SQLite reopens."""

    def __init__(self, root):
        self.clock = transport.Clock()
        self.path, self.key = receipts.prepare(root, [(structure.germinate(42), 0.6)], self.clock)
        self.calls = Counter()
        self.regular = False
        self.fault = ""
        self.history = 1
        self.change = lambda reply: None

    @asynccontextmanager
    async def open(self, monkeypatch):
        async with transport.session(self.path, self.key, self.clock, transport.Messages()) as client:
            http = discord.http.HTTPClient(asyncio.get_running_loop())
            http._global_over = asyncio.Event()
            http._global_over.set()
            http._HTTPClient__session = NS(request=self.request)
            monkeypatch.setattr(client._connection, "http", http)
            channel = client.get_partial_messageable(1001)
            monkeypatch.setattr(client, "_text_channel", AsyncMock(return_value=channel))

            def get(session, url, **options):
                assert not session.headers and not session.trust_env and not session.auto_decompress
                assert isinstance(session.cookie_jar, aiohttp.DummyCookieJar)
                assert 0 < session.timeout.total <= 5
                return self.download(url, **options)

            monkeypatch.setattr(aiohttp.ClientSession, "get", get)
            assert not client._gif_enabled
            yield client, channel

    @asynccontextmanager
    async def request(self, method, url, *, data=None, **options):
        self.calls[method] += 1
        if method != "GET":
            assert method in ("PATCH", "POST")
            if method == "POST":
                assert self.calls[method] == 1 and url.endswith("/channels/1001/messages")
            else:
                assert url.endswith("/channels/1001/messages/2001")
            if callable(data):
                writer = data()
                raw = bytearray(f"Content-Type: {writer.content_type}\r\n\r\n".encode())
                await writer.write(NS(write=AsyncMock(side_effect=raw.extend)))
                meta, file = BytesParser(policy=policy.default).parsebytes(bytes(raw)).iter_parts()
                payload = json.loads(meta.get_payload(decode=True))
                (item,) = payload["attachments"]
                assert file.get_filename() == item["filename"] == "plant.png" and item["description"]
                self.png = file.get_payload(decode=True)
                self.alt = item["description"]
                self.calls["files"] += 1
            else:
                payload = json.loads(data)
                assert "attachments" not in payload and method == "PATCH"
            (panel,) = payload["embeds"]
            assert panel["image"]["url"] == "attachment://plant.png"
            panel["image"] = dict(url=PATH + QUERY, width=480, height=600)
            item = dict(
                id="3001",
                filename="plant.png",
                size=len(self.png),
                url=PATH,
                proxy_url=PATH,
                content_type="image/png",
                description=self.alt,
            )
            if not self.regular:
                panel["image"].update(description=self.alt, content_type="image/png")
            self.remote = dict(
                id="2001",
                type=0,
                channel_id="1001",
                content="",
                embeds=[panel],
                author=dict(id="99", username="fixture", discriminator="0", avatar=None, bot=True),
                attachments=[item] if self.regular else [],
            )
            if self.fault == "lost":
                raise TimeoutError
        reply = deepcopy(self.remote)
        self.change(reply)
        if self.fault == "no_type":
            reply["embeds"][0]["image"].pop("content_type", None)
        if self.fault == "no_alt" or (method == "PATCH" and self.fault == "patch_no_alt"):
            reply["embeds"][0]["image"].pop("description", None)
        if url.endswith("/messages") and method == "GET":
            assert options["params"]["limit"] == 50
            reply = [dict(reply, id=str(2001 + i)) for i in range(self.history)]
        yield NS(
            status=200,
            headers={"content-type": "application/json"},
            text=AsyncMock(return_value=json.dumps(reply)),
        )

    @asynccontextmanager
    async def download(self, url, **options):
        self.calls["cdn"] += 1
        assert url == (PATH if self.regular else PATH + QUERY) and options["allow_redirects"] is False
        assert "auth" not in options and "Authorization" not in options.get("headers", {})
        if self.fault == "timeout":
            raise TimeoutError(url)

        async def chunks(size):
            assert 0 < size <= 65536
            if self.fault == "large":
                for _ in range(33):
                    yield bytes(65536)
                pytest.fail("read past the limit")
            if self.fault in ("declared", "encoding", "range"):
                pytest.fail("body must be rejected before reading")
            yield self.png[:8]
            if self.fault == "abort":
                raise aiohttp.ClientPayloadError(url)
            if self.fault != "short":
                yield self.png[8:-1]
                yield bytes([self.png[-1] ^ int(self.fault == "swapped")])
            if self.fault == "extra":
                yield b"x"

        mime = "image/gif" if self.fault == "mime" else "image/png"
        status = {"redirect": 302, "partial": 206, "unavailable": 503}.get(self.fault, 200)
        headers = {"Content-Type": mime}
        if self.fault == "encoding":
            headers["Content-Encoding"] = "gzip"
        if self.fault == "range":
            headers["Content-Range"] = "bytes 0-7/1234"
        yield NS(
            status=status,
            headers=headers,
            content_type=mime,
            content_length={"declared": 2**30, "truncated": len(self.png) + 1}.get(self.fault),
            content=NS(iter_chunked=chunks),
        )


@pytest.mark.parametrize("shape", ["regular", "embedded", "no_type"])
def test_real_transport_keeps_the_file_and_skips_identical_requests(tmp_path, monkeypatch, shape):
    async def run():
        wire = Wire(tmp_path)
        wire.regular = shape == "regular"
        wire.fault = shape
        async with wire.open(monkeypatch) as (client, channel):
            await client.refresh_channel_message(1)
            current = client._receipts[1]
            assert current.status == "sent"
            assert current.content == hashlib.sha256(wire.png).digest() and current.alt == flow.digest(
                wire.alt
            )
            assert wire.calls["cdn"] == int(not wire.regular)
            message = await channel.fetch_message(2001)
            assert isinstance(message, discord.Message)
            if not wire.regular:
                assert message.attachments == [] and len(message.embeds) == 1
                image = message.embeds[0].image
                assert image.description == wire.alt and image.url == PATH + QUERY
                assert image.content_type == ("image/png" if shape == "embedded" else None)
            old, calls = record(client), wire.calls.copy()
            client._cache = flow.RenderCache()
            await transport.publish(client)
            assert calls == wire.calls
            original = bot.build_plant_embed

            def changed(*args):
                panel = original(*args)
                panel.title = "Fixture"
                return panel

            monkeypatch.setattr(bot, "build_plant_embed", changed)
            await transport.publish(client)
            assert (
                client._receipts[1].panel != current.panel and client._receipts[1].content == current.content
            )
            assert wire.calls["PATCH"] == wire.calls["files"] == 1
            assert not client._cache.misses and record(client) == old
        async with wire.open(monkeypatch) as (client, _):
            await transport.publish(client, verify=True)
            assert wire.calls["PATCH"] == wire.calls["files"] == 1 and not client._cache.misses
            assert wire.calls["cdn"] == (0 if wire.regular else 3)
            assert record(client) == old

    asyncio.run(run())


@pytest.mark.parametrize(
    "fault",
    [
        "timeout",
        "abort",
        "short",
        "swapped",
        "extra",
        "mime",
        "redirect",
        "partial",
        "unavailable",
        "large",
        "declared",
        "truncated",
        "encoding",
        "range",
        "no_alt",
    ],
)
def test_failed_proof_survives_backoff_and_restart_without_reposting(tmp_path, monkeypatch, caplog, fault):
    async def run():
        wire = Wire(tmp_path)
        wire.fault = fault
        async with wire.open(monkeypatch) as (client, _):
            await client.refresh_channel_message(1)
            assert client._storage.receipts()[1] == ledger.Receipt("editing")
            assert client._states[1].message_id == 2001
            assert client._retries[1] == (wire.clock.mono + 900, 1)
            assert wire.calls["cdn"] == int(fault != "no_alt")
            before = record(client)
            client._retry_due()
            await client._outbox.join()
            assert wire.calls["GET"] == int(fault == "no_alt")
            if fault in ("no_alt", "timeout"):
                wire.clock.mono += 900
                client._retry_due()
                await client._outbox.join()
                assert client._retries[1] == (wire.clock.mono + 1800, 2)
                assert client._storage.receipts()[1] == ledger.Receipt("editing")
                assert not wire.calls["PATCH"]
        wire.fault = ""
        async with wire.open(monkeypatch) as (client, _):
            await transport.publish(client, verify=True)
            assert client._storage.receipts()[1].status == "sent"
            assert record(client) == before
            assert wire.calls["files"] == wire.calls["POST"] == 1 and not wire.calls["PATCH"]
            assert QUERY not in caplog.text and QUERY.encode() not in wire.path.read_bytes()

    asyncio.run(run())


@pytest.mark.parametrize("regular", [False, True])
def test_one_history_candidate_only_after_uncertain_creation(tmp_path, monkeypatch, regular):
    async def run():
        wire = Wire(tmp_path)
        wire.regular = regular
        wire.fault = "lost"
        async with wire.open(monkeypatch) as (client, _):
            await client.refresh_channel_message(1)
            assert client._storage.receipts()[1] == ledger.Receipt("creating")
        wire.fault = ""
        async with wire.open(monkeypatch) as (client, _):
            for count in (0, 2):
                wire.history = count
                await client.refresh_channel_message(1)
                assert client._storage.receipts()[1] == ledger.Receipt("creating")
                assert not client.state(1).message_id and not wire.calls["cdn"]
            wire.history = 1
            await transport.publish(client, verify=True)
            assert client._storage.receipts()[1].status == "sent"
            assert client.state(1).message_id == 2001
            assert wire.calls == Counter(POST=1, files=1, GET=3, cdn=1)

    asyncio.run(run())


@pytest.mark.parametrize(
    "problem",
    [
        "missing",
        "foreign",
        "alt",
        "type",
        "dimensions",
        "owner",
        "webhook",
        "id",
        "footer",
        "fields",
        "colour",
        "text",
        "extra",
    ],
)
def test_patch_must_confirm_the_correct_destination_panel_and_media(tmp_path, monkeypatch, problem):
    def damage(reply):
        panel = reply["embeds"][0]
        if problem == "missing":
            panel.pop("image")
        elif problem == "foreign":
            panel["image"]["url"] = PATH.replace("/1001/", "/1002/")
        elif problem == "alt":
            panel["image"]["description"] = "Other"
        elif problem == "type":
            panel["image"]["content_type"] = "image/gif"
        elif problem == "dimensions":
            panel["image"]["width"] = 1
        elif problem == "owner":
            reply["author"]["id"] = "100"
        elif problem == "webhook":
            reply["webhook_id"] = "55"
        elif problem == "id":
            reply["id"] = "2002"
        elif problem == "footer":
            panel["footer"] = {"text": "Other"}
        elif problem == "fields":
            panel["fields"] = [dict(name="A", value="B", inline=False)]
        elif problem == "colour":
            panel["color"] = 0
        elif problem == "text":
            panel["description"] = "Other"
        else:
            reply["embeds"].append(deepcopy(panel))

    async def run():
        wire = Wire(tmp_path)
        async with wire.open(monkeypatch) as (client, _):
            await transport.publish(client)
            before = record(client)
            wire.change = damage
            monkeypatch.setattr(bot.presentation, "alt_text", lambda *_: "A new reading.")
            await client.refresh_channel_message(1)
            assert client._storage.receipts()[1] == ledger.Receipt("editing")
            assert client.state(1).message_id == 2001
            assert wire.calls == Counter(POST=1, PATCH=1, files=2, cdn=1)
            wire.change = lambda reply: None
            await transport.publish(client, verify=True)
            assert wire.calls == Counter(POST=1, PATCH=1, files=2, cdn=2, GET=1)
            assert client._receipts[1].alt == flow.digest("A new reading.") and record(client) == before

    asyncio.run(run())


def test_no_external_or_ambiguous_request(monkeypatch):
    async def run():
        def forbidden(*args, **kwargs):
            pytest.fail("unvalidated CDN access")

        monkeypatch.setattr(aiohttp, "ClientSession", forbidden)
        assert bot._local_png(PATH, 1001, 3001) and not bot._local_png(PATH, 1001, 3002)
        for url in (
            PATH.replace("https:", "http:"),
            PATH.replace(".com", ".com.evil.invalid"),
            PATH.replace(".com", ".com:443"),
            PATH.replace("cdn.", "user@cdn."),
            PATH.replace("cdn.", "media."),
            PATH.replace(".com", ".com@localhost"),
            PATH.replace("1001", "1002"),
            PATH.replace("3001", "0"),
            PATH.replace("3001", "../3001"),
            PATH.replace("3001", "3%2F001"),
            PATH.replace("plant", "other"),
            PATH.replace(".png", ".gif"),
            PATH + "#fragment",
            PATH + "?size=2",
            PATH + QUERY + "ex=71abcdef",
            PATH + QUERY + "\n",
            "attachment://plant.png",
        ):
            with pytest.raises(OSError):
                await bot._read_png(url, 1001, None)

    asyncio.run(run())


def test_reconcile_twelve_interrupted_edits_with_empty_caches(tmp_path, monkeypatch):
    async def run():
        clock, book = transport.Clock(), transport.Messages()
        path, key = receipts.prepare(tmp_path, [(structure.germinate(i), 0.6) for i in range(12)], clock)
        media = {}
        async with transport.session(path, key, clock, book) as client:
            await transport.publish(client)
            old = client._receipts.copy()
            for state in client._states.values():
                await client._route(state, ledger.Receipt("editing"))
                media[state.channel_id] = await client._render_bytes(*client._drawing(state, clock.wall))
            life = record(client)

        async def fetch(self, number):
            remote = self._find(number)
            channel = self.number
            panel = remote.panel.to_dict()
            panel["image"] = dict(
                url=f"https://cdn.discordapp.com/attachments/{channel}/3001/plant.png",
                description=remote.attachment.description,
                width=480,
                height=600,
            )
            return NS(
                id=number,
                author=NS(id=99),
                channel=NS(id=channel),
                attachments=[],
                embeds=[discord.Embed.from_dict(panel)],
            )

        @asynccontextmanager
        async def download(session, url, **options):
            channel = int(url.split("/")[4])
            requested.append(channel)

            async def parts(size):
                await asyncio.sleep(0)
                data = media[channel]
                for offset in range(0, len(data), size):
                    yield data[offset : offset + size]

            yield NS(
                status=200,
                headers={},
                content_type="image/png",
                content_length=len(media[channel]),
                content=NS(iter_chunked=parts),
            )

        requested = []
        calls = book.calls.copy()
        monkeypatch.setattr(transport.Channel, "fetch_message", fetch)
        monkeypatch.setattr(aiohttp.ClientSession, "get", download)
        async with transport.session(path, key, clock, book) as client:
            assert list(client._receipts.values()) == [ledger.Receipt("editing")] * 12
            await transport.publish(client, verify=True)
            assert client._receipts == old == client._storage.receipts()
            client._cache = flow.RenderCache()
            await transport.publish(client)
            assert not client._cache.misses and record(client) == life
            assert sorted(requested) == sorted(media) and calls == book.calls

    asyncio.run(run())


def test_cancellation_keeps_the_known_address_and_releases_the_lane(tmp_path, monkeypatch):
    async def run():
        wire = Wire(tmp_path)
        entered, closed = asyncio.Event(), asyncio.Event()

        @asynccontextmanager
        async def pause(session, url, **options):
            try:
                entered.set()
                await asyncio.Future()
                yield
            finally:
                closed.set()

        async with wire.open(monkeypatch) as (client, _):
            with monkeypatch.context() as patch:
                patch.setattr(aiohttp.ClientSession, "get", pause)
                task = asyncio.create_task(client.refresh_channel_message(1))
                await asyncio.wait_for(entered.wait(), 5)
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
            assert closed.is_set() and not client._lane(1).locked()
            assert client._storage.receipts()[1] == ledger.Receipt("editing")
            assert client.state(1).message_id == 2001
            await transport.publish(client)
            assert wire.calls == Counter(POST=1, files=1, GET=1, cdn=1)

    asyncio.run(run())


@pytest.mark.parametrize("damage", ["gone", "swapped", "no_alt", "channel"])
def test_verify_repair_or_hold_existing_destination(tmp_path, monkeypatch, damage):
    async def run():
        wire = Wire(tmp_path)
        async with wire.open(monkeypatch) as (client, channel):
            await transport.publish(client)
            before = record(client)
            if damage == "gone":
                del wire.remote["embeds"][0]["image"]
            elif damage == "swapped":
                wire.png = wire.png[:-1] + bytes([wire.png[-1] ^ 1])
            elif damage == "channel":
                message = await channel.fetch_message(2001)
                message.channel = client.get_partial_messageable(1002)
                monkeypatch.setattr(channel, "fetch_message", AsyncMock(return_value=message))
            else:
                wire.fault = "no_alt"
            client._request(1, reconcile=True)
            await client._outbox.join()
            if damage in ("channel", "no_alt"):
                assert client._retries and not wire.calls["PATCH"]
                assert client._storage.receipts()[1].status != "sent"
                await client.refresh_channel_message(1)
                assert not wire.calls["PATCH"]
            else:
                assert client._storage.receipts()[1].content == hashlib.sha256(wire.png).digest()
                assert wire.calls["PATCH"] == 1 and wire.calls["files"] == 2
            assert wire.calls["POST"] == 1 and record(client) == before

    asyncio.run(run())


def test_a_single_fresh_read_can_supply_missing_patch_metadata(tmp_path, monkeypatch):
    async def run():
        wire = Wire(tmp_path)
        async with wire.open(monkeypatch) as (client, _):
            await transport.publish(client)
            before = record(client)
            wire.fault = "patch_no_alt"
            monkeypatch.setattr(bot.presentation, "alt_text", lambda *_: "A new reading.")
            await transport.publish(client)
            assert client._storage.receipts()[1].alt == flow.digest("A new reading.")
            assert wire.calls == Counter(POST=1, files=2, PATCH=1, GET=1, cdn=2)
            assert record(client) == before

    asyncio.run(run())


@pytest.mark.parametrize("fault", ["absent", "type", "mime", "swapped", "missing_alt", "wrong_id"])
def test_regular_attachment_metadata_is_not_inferred_from_its_name(tmp_path, monkeypatch, fault):
    def change(reply):
        (item,) = reply["attachments"]
        if fault == "type":
            item["content_type"] = "image/gif"
        elif fault == "missing_alt":
            item.pop("description")
        else:
            item.pop("content_type")
            if fault == "wrong_id":
                item["id"] = "3002"

    async def run():
        wire = Wire(tmp_path)
        wire.regular = True
        wire.change = change
        wire.fault = fault
        async with wire.open(monkeypatch) as (client, _):
            await client.refresh_channel_message(1)
            assert wire.calls["cdn"] == int(fault in ("absent", "mime", "swapped"))
            assert client._storage.receipts()[1].status == ("sent" if fault == "absent" else "editing")

    asyncio.run(run())
