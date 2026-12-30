# Epiphyte 🌱

**A Discord bot that grows one living plant from your server's activity.**

Human messages in visible channels water it. Observed quiet lets it wither. A long
enough drought kills branches for good, and the scars stay. Epiphyte is not a
utility bot; it is a small art project with an honest side effect — the plant
shows, unflatteringly, how alive a server actually is.

<p align="center">
  <img src="assets/reviews/aureole/life-1-2-aureole.png" alt="Light between the folds of a closed jade seed above dark water" width="31%">
  <img src="assets/reviews/aureole/hero-first.png" alt="The same seed has opened into five leaves inside a fine gold halo" width="31%">
  <img src="assets/reviews/aureole/life-1-7-aureole.png" alt="Four small flowers above an open crown reflected in the pool" width="31%">
</p>

These three Aureole 1.5 studies follow one simulated plant at steps 1, 2 and 402.
**Firstlight** gives each seed a shape of its own. As water reaches it, light
gathers behind the translucent folds. Even at full moisture it can stay closed.
At the first extension, **Jadeweave** gives each stem and leaf its shape.
**Lumenflow** carries the light into the veins. It fades with drought.
Where a branch dies, the wood keeps a silver sheen.
**Aureole** keeps the gold and the water in view as the plant opens.
The curve of the halo runs in the family. The reflection belongs to
the plant as it looks today, down to the gaps between branches.
[Follow the first steps](assets/reviews/aureole/transition.jpg)
or [compare nine portraits](assets/reviews/aureole/selection.jpg).

**Vesper** gives the plant a voice that runs in the family. For a few
seconds, light can follow a [first shoot](assets/reviews/vesper/stem-resonance.gif)
or [gather in open flowers](assets/reviews/vesper/cups-resonance.gif).
The plant spends almost all its time still.
[See both moments without motion](assets/reviews/vesper/treatments.jpg).

**Lucent** brings the crown closer. At the turn of a recorded year,
the plant can show you the grain of its wood. The silver in the cut
belongs to the same losses you can see among its branches.

The project's production deployment remains on hold through review
of 1.7 Lucent. **Upgrading an existing database?** Follow the
[offline Firstlight and Clearwater upgrade](DEPLOY.md#firstlight-upgrade) before starting this version.

## The thesis

**One server, one plant, one continuously accumulating measure of vitality.**
Everything else in this project is derived from that single mechanic — never a
second feature bolted on beside it.

The important word is *accumulating*. The plant is not a gauge that reads out
current moisture; it is the sum of its whole life. Growth is permanent, and so
is death: a branch a drought killed in March is still a pale, bare scar in
September, long after the leaves came back. Two plants at identical moisture
will not look alike, because they did not live alike.

There is no final form and no win state. The plant grows, can die, and its line
continues in a mutated successor. Every server gets its own isolated plant —
there is no shared cross-server world, and nothing to compare against anyone
else.

## What it refuses to do

These are not defaults awaiting a config flag. They are the design.

- **Three commands, total** — `/plant`, `/epiphyte-channel`, `/help`. That
  number is meant to stay small for the lifetime of the project.
- **No settings, no themes, no options.** Everything about how the plant looks
  and what it says is *derived* from state. If it could be chosen, it would stop
  being a measurement. The one button in the project — the readings toggle on
  `/plant` — is not an exception to this: it is a momentary way of looking at one
  private snapshot, stored nowhere, changing nothing for anyone else.
- **No leaderboard, ever.** The plant is a mirror, not a scoreboard. It says
  nothing about who talked most.
- **No privileged gateway intents.** `discord.Intents.default()` is the whole
  ask. The bot ignores message content, even when Discord includes it.
  Server Members, Presence and Message Content intents stay off.
- **Nothing farmable by one person.** Every signal below either caps a single
  account's contribution or requires several people at once. That constraint is
  a precondition for admitting a signal at all, not a patch applied afterwards.
- **Depth comes from rules and time, not from commands.** Richness lives in the
  system's behaviour over weeks; the surface stays narrow.

## Six ways a server shows up in the plant

Six independent honest signals feed the same organism, each moving a *different*
part of it. They do not interfere: crown width, angle noise, branching depth,
bloom vividness and the root system are separate levers, and the base mechanic
gates all of it.

| What the server does | What it grows | Why it can't be farmed |
|---|---|---|
| **Eligible messages and replies** in visible channels | Moisture, and the growth it gates | Repeat watering by one person decays within a window — one account's total per window is bounded no matter how much it posts |
| **How many different people** talk | Crown breadth — a wider, bushier canopy | A voice only registers after it has held presence across several real days; fresh accounts today count for nothing |
| **How evenly** they talk over 8 weeks | Growth form — calm and symmetric, or gnarled | Measured as evenness across days, which is scale-invariant: volume buys nothing, only genuine spread |
| **Reactions**, sampled once as a bloom opens | Bloom vividness — sparse pale flowers, or colour everywhere | Self-reactions count zero; a clique trading reactions only ever counts as its own headcount |
| **Threads** that become real conversations | Branching depth — more deeply nested structure | A thread needs ≥2 people, each posting more than once, spread over ≥30 minutes |
| **Shared voice time** | A root system and a thickening trunk foot | At least two eligible people share a channel, neither muted nor deafened |

A few of these deserve more than a table row.

**Breadth vs. rhythm are genuinely different questions.** Breadth asks *how many
voices*; rhythm asks *how evenly spread over time*, regardless of headcount. A
server carried by two people every single day and a server with a dozen people
who only appear on Saturdays grow visibly different bodies — one calm and even,
one knotted — at the same size.

**Threads only ever help.** Most servers never use threads, and that must never
count against them permanently. Depth moves from neutral upward only; a server
with no threads renders exactly as it always did.

**The roots are meant to stay hidden.** Everything else happens in writing,
where anyone scrolling can see it. Time spent together in voice is the
half of a server's life nobody sees, so it grows the half of a plant nobody
sees. Nothing appears at all below a real threshold of sustained shared time,
and then it emerges slowly. Sitting muted, deafened, or parked in the AFK
channel counts precisely as much as not being connected. **Epiphyte never joins
a voice channel and never receives, records or listens to any audio** — there is
no code in it that could. It sees voice state, the same thing your own client
shows you. This measures shared presence. It cannot establish who spoke.

**Clearwater** uses ordinary Discord metadata. It skips bot accounts,
webhooks, system posts and uncertain reactions. A human account can still be
automated. A server with private channels can supply only a partial picture.
Reactions require a known member and a different known message author. A
repeat by the same person on the same message counts once while its replay
record survives, regardless of emoji.

Activity records use keyed pseudonyms specific to a server and signal.
They remain personal data. Contribution windows survive restarts for their
24-hour term. Raw person IDs stay out of the activity tables. Recent
presence and thread records expire within 56 days of the last contribution
plus the maintenance interval during operation. See the [privacy and
retention rules](docs/CLEARWATER.md#identity-and-retention) for backups,
exceptions and deletion.

Same rules, different seeds — four mature plants, each an individual:

![Four different mature plants grown from different seeds](assets/individuals.png)

## A body that keeps the record

Vitality and body are separate things, and that separation is the whole point.

- **Leaves and posture follow the moment.** They flush on living tips when
  moisture is high, fall when it drops, and the plant droops when parched.
- **Growth and death do not.** Each observed hour lets the bot advance the
  plant one step, gated by moisture — so a full tree is the reward of *weeks* of
  sustained activity, never one busy evening. What grows, stays.
- **A prolonged drought kills wood.** Branches die back from the tips inward and
  are never removed or revived. The recovery is real; so is the scar.

[See what remains after a drought](assets/reviews/aureole/large-scars.jpg).
A living stem can lose every growing tip. It stays bare even in wet conditions.

Kept genuinely healthy for weeks, the plant banks that health and eventually
comes into **bloom**, in a colour its own genome chose. Flowering then spends
the very reserve that bought it, so the bloom fades on its own and the next one
must be earned again — a season, not a switch. A bloom held long enough **sets
seed**, and those pale heads stay on the body long after the colour is gone.

[Compare flowering plants and seed heads as moisture changes](assets/reviews/aureole/matrix-2.jpg).

The rarest state is the one the project is named after. A tree grown very old
and very large, that has flowered several times over, can take on **an epiphyte
of its own**: a second, far smaller plant that settles on one of its old limbs
and grows there, with its own seed and a dwarfed genome. It cannot be hurried.

[See the little blue-green plant and where it attaches](assets/reviews/aureole/large-details.jpg).

And when neglect is total, the inner wood dies too. The plant dies, lingers a
while as a bare, pale skeleton, then a new seed takes its place — a mutation
of the one before, recognisably related and unmistakably its own individual. A
plant that lived long enough to set seed hands on a richer line.

The bot keeps a record of each life from Firstlight onward. At succession the
previous body, annual records and a final still portrait stay together in
SQLite. The archive keeps its original Nord portrait format. A small journal
records biological transitions. The journal and the portraits omit personal
activity ledgers. This history stays private. Removing and inviting the bot
again preserves the plant and its past.

[Compare parents with their grown successors](assets/reviews/aureole/family-1.jpg).

## It speaks for itself

The plant speaks in the **first person**. Here is one plant on an ordinary
day and again as the same wood dries out.

> I feel at ease in the light. The grain runs deep in me.

> My dry skin catches the light. I take up room.

Another plant in the same dry spell takes a longer breath.

> I am aware of a little thirst beneath the quiet. It took me a while to take up this much room.

The genes that shape flower colour, the spaces between nodes and the angles
of branches also shape the imagery, rhythm and emphasis of the voice. A
successor can keep all three or change one. [Read twelve lives and their
family resemblances](assets/reviews/vesper/voices.md).

The plant speaks about what it can carry now and what it has lived through.
A change in moisture band, size class or flowering can change its words.
The same condition and seed keep the same words through a restart, a new
season of light or a visit from a reader. A flower line needs an actual
flowering tip.

Operational messages — permissions, setup, `/help` — stay deliberately plain.
Nobody debugging a channel binding should have to decode poetry.

## The message in the channel is the plant, and nothing else

The living message carries a **full-size picture, the plant's own words, and a
colour read off its condition.** No moisture percentage, no stage, no age, no
node count. That message is the one surface nobody opted into — it sits in a
channel people are using for something else and updates as needed — and a
number beside a picture is the one thing guaranteed to be read instead of it.

The colour is still a readout, and still its own per event: leaf green when
steady, sky blue when flourishing, gold at first thirst, brown in drought, red
while a drought is actively costing wood, grey at death — and the plant's *own*
flower colour while it is in bloom. Beneath it, one quiet constant: a
seed-derived sigil, generation, and age in days.

Like everything else here, it is derived, not chosen. There is no theme to pick.

### The readings are one button away

Every instrument that used to sit beside the picture still exists — all of it
moved behind a button on `/plant`, which is private to whoever ran it. Press
**Readings** and the same message turns over: the plant steps back to a
thumbnail, and every measurement the plant currently has appears at once —
moisture, stage, age, growing tips, wood lost, and, where the plant has actually
earned them, its flowerings, its passenger, the line behind it, and its finished
years. Press **The plant** and it turns back.

Both faces are built from a single reading of the state, so the numbers always
describe the same instant as the picture beside them; it is a snapshot, not a
live gauge. The button greys itself out after three minutes and leaves nothing
behind. This is not a setting: it changes nothing for the next person who looks,
and the channel message never has a button at all.

## What else appears in the portrait

Four details in the portrait have no effect on growth.

**A brief opening.** When motion is enabled, a generation has at most two
opportunities to change the light in its existing message. One comes at
the first shoot. The other comes when flowering is first recorded, and
only if there is light from a flower to show. A missed moment stays missed.
An older imported plant may have flowered before its records began.
The bot requests the current still about 20 seconds after a confirmed
edit. Reconnecting can restore a still but never replays a missed moment.
The first frame shows the whole plant at rest, so it can stand on its own
when autoplay is off.
`/plant` always gives you a private still, even during a public animation.

**Light over the water.** In January, April, July and October (UTC),
the mist behind a grown plant takes on a slightly different colour.
The next ordinary view picks it up. If the bot is offline from March
to July, it can return to a new light without adding those months to
the plant's age. [See the same branches under all four skies](assets/reviews/aureole/phases.jpg).

**Once a year, the rings.** During the first 24 recorded steps of a new
UTC year, you may see a section through the trunk. Read it from the centre
out. Each band belongs to an earlier year with at least 720 observed
hours. If there are none, the ordinary portrait stays in place. A wetter
year gets a larger share of the wood. Its colour runs deeper too, so a
series of dry years stays pale even when it fills the whole cut. Silver
marks a year that cost the plant wood. The little spot at the centre and
the gold at the edge do not count as years. Many thin bands can merge
to the eye. The written count still includes them all. A successor starts
its own record.

**A little wind.** While somebody in the server is typing, the crown leans a few
pixels — a minute and a half after the last keystroke it stands still again. It
is the smallest thing in the project and deliberately the least significant: it
measures nothing, stores nothing, and is gone from memory on restart. Two people
typing stir exactly as much air as one. Nothing is redrawn for it either — it
only appears in a picture that was already being drawn, so it is something you
catch rather than something you are shown. It is weather over the plant, not
part of it.

## Quickstart

Use CPython 3.11, the pinned dependencies, a Discord bot token and a
private key file. For a service installation follow the
[operator guide](DEPLOY.md), including the release holds.

### 1. Create the bot and get a token

1. Open the [Discord Developer Portal](https://discord.com/developers/applications)
   and create a **New Application**.
2. Go to **Bot** and click **Reset Token** to reveal it. Keep it secret — it
   reaches Epiphyte only as an environment variable.
3. Leave **Message Content Intent**, **Server Members Intent** and **Presence
   Intent** switched **off**. Epiphyte needs none of them.

### 2. Invite the bot

Under **OAuth2 → URL Generator**, select the scopes `bot` and
`applications.commands`, and the permissions **View Channels**, **Send
Messages**, **Embed Links** and **Attach Files**.

Equivalently, use this URL with your application's client id:

```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&scope=bot%20applications.commands&permissions=52224
```

### 3. Install and run

These Bash steps assume an authorized, genuinely new local installation.
For an existing installation, including a missing database or mount,
stop its writer and follow [the inventory and commissioning steps](DEPLOY.md)
first. Do not initialize a replacement.

```bash
git clone https://github.com/timur-manjosov/epiphyte.git
cd epiphyte

set +x
set -e
umask 077
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock

# One time only. Existing directories or files are a reason to stop.
mkdir -m 700 "$HOME/.epiphyte-local" data
export EPIPHYTE_KEY_FILE="$HOME/.epiphyte-local/epiphyte.key"
python - <<'PY'
import os, secrets
from contextlib import closing
from pathlib import Path
import identity, storage
with Path(os.environ["EPIPHYTE_KEY_FILE"]).open("xb") as file:
    file.write(secrets.token_bytes(32))
path = Path("data/epiphyte.db")
path.touch(mode=0o600, exist_ok=False)
with closing(storage.Storage(str(path))) as store:
    if store.start(identity.read_key()) != ({}, {}):
        raise SystemExit("Unexpected population")
PY
python clearwater.py data/epiphyte.db --verify --expect-plants 0
```

Back up the matching key separately in encrypted storage. Require the
empty, verified installation before the first authorized login. For
normal starts from the project directory with the same virtual environment
active, use the following block only.

```bash
set +x
export EPIPHYTE_KEY_FILE="$HOME/.epiphyte-local/epiphyte.key"
export EPIPHYTE_REQUIRE_EXISTING=1
unset EPIPHYTE_VESPER_GIF
(
    cd data || exit 1
    read -rs -p 'Bot token: ' EPIPHYTE_TOKEN || exit 1
    printf '\n'
    export EPIPHYTE_TOKEN
    exec python ../bot.py
)
```

The bot opens `epiphyte.db` in its working directory. Preserve that
directory, including SQLite sidecars, and use [online backups](DEPLOY.md#backups).

### 4. Use it

1. **`/epiphyte-channel #channel`** — choose where the plant lives. The bot
   posts its living message there straight away. Until this is set, messages are
   ignored.
2. **Chat in a visible channel.** Eligible messages quietly water the plant. It
   grows and withers in that one message on its own, over days, with nobody
   watching.
3. **`/plant`** *(optional)* — a private snapshot right now, with a button for
   every reading behind it, and a nudge to bring the living message back down if
   it has scrolled away.

## Configuration

Keep the key and token outside version control. The key must be 32 random binary bytes, readable only by the owner.

| Variable | Required | Purpose |
|---|---|---|
| `EPIPHYTE_TOKEN` | yes | The Discord bot token. |
| `EPIPHYTE_KEY_FILE` | file required | Path to the private key. Defaults to `/run/secrets/epiphyte_key` in Compose. |
| `EPIPHYTE_KEY_SOURCE` | Compose host | Absolute path of the original key on the host. The compatibility default is `./secrets/epiphyte.key`, excluded from builds. |
| `EPIPHYTE_REQUIRE_EXISTING` | installed writer | `1` requires an existing authenticated Clearwater database. The image and Compose set this. Unset or `0` permits a new local database. |
| `EPIPHYTE_HEALTH_LOG` | no | `1` enables [local five-minute service maxima](DEPLOY.md#operator-watch). Off by default. |
| `EPIPHYTE_GUILD_ID` | no | Clear old guild-only command copies on this server. Registration is global. |
| `EPIPHYTE_VESPER_GIF` | no | Motion is off by default. Only `1` at startup enables attempts after client approval. This applies to the whole process. |

## Commands

| Command | What it does |
|---|---|
| `/epiphyte-channel #channel` | Choose the channel the plant is displayed in, and post its living message there. Requires **Manage Channels** or **Administrator**. |
| `/plant` | Show a private snapshot now, with a button that turns it over to every reading behind it, and re-anchor the living message if it has scrolled away. Never grows the plant — the heartbeat does that. |
| `/help` | A private, paginated explanation, in five pages: what Epiphyte is, what it reads, its commands, what arrives on its own, and what is permanent. |

## What happens during downtime

The plant loses half its moisture in 24 **observed** hours. One observed
hour earns a biological step. On disconnect, loss of all visible channels,
shutdown or an unexplained gap, observation pauses. Restart resumes from the
last durable observation with a new start time. The bot never simulates the
missing hours. Calendar time still dates history, expires recent signals and
determines the year of a step.

A slow Discord edit can leave a picture behind the living plant. Delivery
retries separately. Unchanged pictures can stay attached across text changes.
A private view reads one instant and cannot advance time, water the plant or
change its history. See the [time model](docs/CLEARWATER.md#observation-and-time).

## Development

The pure logic depends on neither Discord nor Pillow and is tested with pytest:
moisture decay and the anti-farming curve (`moisture.py`); genome, growth,
dieback, lifecycle, milestones, author breadth, temporal rhythm, thread depth,
voice activity, the yearly rings and the wind (`structure.py`); everything the
plant says about itself (`voice.py`); and the shape and colour of the message it
says it in (`presentation.py`). The [Firstlight design](docs/FIRSTLIGHT.md) describes the
seed and the SQLite contracts in `storage.py` and `history.py`.
[Jadeweave](docs/JADEWEAVE.md) covers the anatomy.
[Lumenflow](docs/LUMENFLOW.md) describes how living tissue carries light.
[Aureole](docs/AUREOLE.md) covers the grown portrait, the
[visual review](docs/AUREOLE.md#visual-review) and
[how to reproduce it](docs/AUREOLE.md#reproduction).
The suite covers real temporary databases, decoded
pixels, offline Discord interactions and process restarts.

For a quick offline comparison, see the [botanical laboratory](docs/LAB.md).
With the locked environment active and no application settings, run
`python -I -B scripts/lucent_lab.py smoke ../quick` from a Git checkout.
Use a new output directory. Longer profiles cover genetics, complete
synthetic lives, pressure and migration separately.

```bash
pip install -r requirements-dev.txt
python -m pytest -q -ra
python -m mypy
ruff check .  # install Ruff separately
env -u EPIPHYTE_TOKEN -u EPIPHYTE_KEY_FILE python -c "import bot"
python scripts/firstlight_review.py /tmp/firstlight-review  # choose a new directory
python scripts/jadeweave_review.py /tmp/jadeweave-review
```

Both the voice and the frame have standing design documents in
[CLAUDE.md](CLAUDE.md): *"Die Stimme der Pflanze"* covers the plant's register,
what it never says, which messages are spoken in character and which stay plain,
and why the text holds still between heartbeats; *"Präsentation"* covers how
each life event gets its own colour and layout, and why none of it is
configurable. Read the relevant one before touching any line the plant speaks,
or any message it speaks in.

See [CONTRIBUTING.md](CONTRIBUTING.md) for structure, conventions and design
guidelines. [Vesper](docs/VESPER.md) describes the inherited voice,
the one-play file and the checks before public delivery.

## Deployment

A `Dockerfile` and `docker-compose.yml` are included. See [DEPLOY.md](DEPLOY.md)
for the exact steps.

## Built with

Python, [discord.py](https://github.com/Rapptz/discord.py) (slash commands only,
`discord.Client` + a `CommandTree`), [Pillow](https://python-pillow.org/) for
rendering, [APScheduler](https://github.com/agronholm/apscheduler) for the
metabolic tick, and SQLite from the standard library. Firstlight uses twilight blue, jade
and gold for the closed seed. Jadeweave carries its translucent folds into
grown plants. Lumenflow traces living tissue through those folds.
Aureole frames the body in inherited gold and reflects it on the water.
Historical captures and annual cross-sections retain
the [Nord](https://www.nordtheme.com/) palette.

## License

[MIT](LICENSE) © 2026 Timur Manjosov
