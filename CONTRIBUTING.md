# Contributing to Epiphyte

Thanks for considering a contribution. Epiphyte is a small art project, and its
code is meant to stay small and legible. This guide explains how it is built and
what to keep in mind when changing it.

## The guiding principle: the razor

When a change can be built in more than one way, **build the simplest structure
that correctly expresses the idea at hand.** No abstraction, no configurability,
no library added "for later" until the need is real. In case of doubt, the
simpler solution wins — this is the tie-breaker, not a reason to stall.

Concretely, this means we do *not* add abstraction layers, plugin systems,
configuration frameworks, or dependencies in anticipation of features that do
not exist yet.

## Project structure

The core discipline is a clean split between **pure logic** and **I/O**.

| File | Role | Depends on |
|---|---|---|
| `moisture.py` | **Pure logic** — moisture decay and the anti-farming curve. | nothing but the stdlib |
| `structure.py` | **Pure logic** — the plant's genome, its accumulating seeded growth, drought dieback, the death/reseed lifecycle, and the milestones earned from its life statistics. | nothing but the stdlib |
| `voice.py` | **Pure logic** — everything the plant says about itself: the coarse voice state it is read from, the pools of phrasings, and the seeded deterministic choice between them. | nothing but the stdlib |
| `presentation.py` | **Pure logic** — the frame around the plant: which life event it is having, and that event's accent colour, field structure, image placement and footer. Returns a `Panel`, never a `discord.Embed`. | nothing but the stdlib |
| `render.py` | **I/O** — selects the public projection and preserves historical Nord and annual rings. | Pillow |
| `jadeweave/anatomy.py`, `jadeweave/leaves.py` | **Pure logic** — derive a camera, anchored limbs and leaf surfaces from the immutable body. | stdlib and structure |
| Other `jadeweave/` painting modules | **I/O** — turn those transient surfaces into a grown portrait. | Pillow |
| `firstlight.py` | **I/O** — renders the closed germ in the new palette. | Pillow |
| `storage.py`, `history.py` | **I/O** — guild state, historical portraits and sparse events. | SQLite and the portrait renderer |
| `baseline.py`, `backup.py` | **Operations** — controlled capture, backup and verification. | SQLite and Pillow for capture |
| `bot.py` | **Thin adapter** — Discord client, slash commands, events, and the metabolic tick that grows and re-renders each plant; wires the above together. | discord.py, APScheduler |
| `tests/` | Pure logic, pixels, temporary databases, restarts and offline Discord interactions. | pytest, Hypothesis and runtime pins |

### Pure logic ⟷ I/O — the heart of the design

- **Pure functions** (`moisture.py`, `structure.py`, `voice.py`,
  `presentation.py`) are deterministic, have no side effects, and contain **no
  `import discord`** and no Pillow. Same input, same output. They never read the
  clock — elapsed time and timestamps are passed in.
- **Any line the plant speaks belongs in `voice.py`**, never as a literal in
  `bot.py`, and must follow the persona document in `CLAUDE.md` ("Die Stimme der
  Pflanze") — including the rule that operational messages stay plain.
- **Any embed's shape or colour belongs in `presentation.py`**, likewise never as
  an ad-hoc `discord.Embed(...)` in `bot.py`. A new message, field or milestone
  gets its own deliberate colour and structure per `CLAUDE.md` ("Präsentation") —
  falling back to a bare functional embed is as unfinished as adding a new plant
  state with no words for it.
- **`bot.py` is a thin adapter**: it receives events, calls the pure logic, and
  sends the result to Discord. It holds no meaningful computation of its own.
- Keep Pillow and database operations outside the pure logic. See
  [Firstlight](docs/FIRSTLIGHT.md) for storage and [Jadeweave](docs/JADEWEAVE.md)
  for the current rendering boundaries.

The payoff: the interesting parts are testable with pytest without ever starting
Discord.

## Architecture invariants (non-negotiable)

- **Secrets only via environment variables** (`EPIPHYTE_TOKEN`,
  `EPIPHYTE_GUILD_ID`) — never in code or the repository.
- **No privileged gateway intents**, and never read message content. The bot
  only needs to know *that* a message arrived. `discord.Intents.default()` is
  enough.
- **Slash commands only**, via `discord.Client` with a `CommandTree` — not
  `commands.Bot`. Watering is always passive, never a command.
- **Pure logic imports neither `discord` nor Pillow.** Keep computation out of
  `bot.py`.
- **Add a dependency only when the code actually needs it.**

## Conventions

- **Language: everything committed is English** — identifiers, comments,
  docstrings, log messages, all user-facing bot text, documentation, and commit
  messages.
- **Style:** PEP 8, full type hints, and docstrings for every module, class and
  public function. Keep functions small and focused on one responsibility.
- **Don't reformat or rewrite** untouched code you aren't changing.
- Keep Firstlight for live closed seeds, Jadeweave for grown public and private
  portraits, and [Nord](https://www.nordtheme.com/) for historical captures
  and annual rings. Preserve old pixel witnesses. Bump the relevant projection
  version for drawing changes and inspect the regenerated review plates.

## Running the tests

Run the suite offline. Use synthetic data and mocked Discord calls.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest -q -ra
python -m mypy
ruff check .  # install Ruff separately
env -u EPIPHYTE_TOKEN python -c "import bot"
```

Please keep the suite green, and add tests for any new pure logic you write.

## Commits and pull requests

- Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`,
  `fix:`, `docs:`, `chore:`, `test:`, `refactor:`. Split changes into meaningful,
  self-contained commits.
- Keep the README truthful: document only what already exists, never features
  that are merely planned.
- Before opening a pull request, run the tests and the smoke test, and describe
  what changed and why.

Small, sharp, and honest — that's the whole idea. Welcome aboard. 🌱
