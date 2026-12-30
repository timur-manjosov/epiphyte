"""The plant's own voice: everything it says about itself.

Pure logic. No side effects, no clock reads, no ``import discord`` — given the
same plant and the same moisture these functions always return the same words,
which is what makes the voice testable and what keeps it steady between ticks.

Two ideas carry the whole module:

**A voice state, not an event stream.** The adapter never tells this module that
something happened. :func:`read_state` reads a :class:`VoiceState` out of the
plant as it stands — a handful of deliberately coarse, discrete facts (its mood,
how large a body it has grown, its generation, which milestones it is carrying).
Every line is then chosen as a pure function of that state, so the living message
can be re-rendered on every heartbeat and keep saying exactly the same thing
until something about the plant's condition genuinely changes. Nothing has to be
persisted for that to hold.

**An inherited voice.** The state chooses a pool, the existing genetic
coordinates choose an eligible family of lines (:func:`signature`), and
only then do we hash the seed together with the state to choose a line
inside that family (:func:`_index`). The same plant in the
same condition always speaks the same line — across restarts too, which is why
this hashes explicitly rather than using ``hash()``, whose salt changes with
every process. Two different plants in the identical condition usually say
different things, and one plant re-phrases itself as it dries out, grows into a
new size class, blooms or begins again.

Two categories sit deliberately outside :class:`VoiceState`: the germination
greeting, spoken once before there is any lived state to read, and the ring
lines, spoken on the one day a year the plant's finished years are shown instead
of the plant. Both have separate explicit keys within the inherited
voice. Keeping the year count separate keeps a
once-a-year retrospective from re-rolling every other line the plant speaks (see
:data:`_RING_TITLES`).

The persona these pools are written to — voice, register, and what the plant
never does — is documented in ``CLAUDE.md`` under "Die Stimme der Pflanze".
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import Enum, IntEnum
from functools import cached_property

import moisture
import snapshot
import structure

VERSION = "vesper-voice/1"
ANNUAL_VERSION = "ring-voice/2"


class Motif(IntEnum):
    """The recurring image in the condition line and greeting."""

    LIGHT = 0
    WATER = 1
    QUIET = 2


class Cadence(IntEnum):
    """The length of a spoken breath, independent of the subject."""

    BRIEF = 0
    FLOWING = 1


class Register(IntEnum):
    """Where the heading, body and milestone lines place their emphasis."""

    FORM = 0
    TIME = 1


@dataclass(frozen=True, slots=True)
class Signature:
    """Three independent readings of the existing genome. Never stored."""

    motif: Motif
    cadence: Cadence
    register: Register


def signature(seed: int) -> Signature:
    """Read hue in thirds, internode length and branch angle in halves.

    Each cut lies strictly between attainable alleles. A mutation can
    cross both hue cuts, but can change at most one axis of the voice.
    """
    g = structure.genome_from_seed(seed)
    if g.bloom_hue < 1 / 3:
        motif = Motif.LIGHT
    elif g.bloom_hue < 2 / 3:
        motif = Motif.WATER
    else:
        motif = Motif.QUIET
    return Signature(
        motif,
        Cadence.BRIEF if g.internode_length < 10.5 else Cadence.FLOWING,
        Register.FORM if g.branch_angle < 38 else Register.TIME,
    )


class Mood(Enum):
    """What the plant is currently going through — its condition, not its size."""

    SEEDLING = "seedling"
    REBORN = "reborn"
    LUSH = "lush"
    STEADY = "steady"
    DRY = "dry"
    WITHERED = "withered"
    PARCHED = "parched"
    DEAD = "dead"


class Chapter(Enum):
    """How much body the plant has accumulated — its size class, not its condition.

    Coarse on purpose: a chapter must last long enough that reaching the next one
    is a real event in the plant's life, so that re-phrasing on the boundary reads
    as growth rather than noise.
    """

    SEEDLING = "seedling"
    SPROUT = "sprout"
    YOUNG = "young"
    ESTABLISHED = "established"
    MATURE = "mature"
    OLD = "old"
    ANCIENT = "ancient"


#: Upper bound (exclusive) in nodes for each chapter, in order. The last chapter
#: is open-ended. The two highest bounds are deliberately the same numbers the
#: milestones use (``BLOOM_MIN_NODES``, ``EPIPHYTE_MIN_NODES``). The voices of
#: old and ancient wood start at these sizes. Neither a flower nor a guest
#: follows from size alone.
_CHAPTER_BOUNDS: tuple[tuple[int, Chapter], ...] = (
    (8, Chapter.SEEDLING),
    (40, Chapter.SPROUT),
    (150, Chapter.YOUNG),
    (500, Chapter.ESTABLISHED),
    (structure.BLOOM_MIN_NODES, Chapter.MATURE),
    (structure.EPIPHYTE_MIN_NODES, Chapter.OLD),
)


@dataclass(frozen=True)
class VoiceState:
    """Everything the voice is allowed to know, and nothing else.

    ``seed`` is the plant's identity rather than part of its condition: it never
    changes within a life, and is included so two plants in the same state speak
    differently. Every other field is a coarse, discrete fact about the plant
    right now, which is what makes the voice stable between heartbeats — as long
    as none of these change, every line derived from this state is unchanged too.
    """

    seed: int
    mood: Mood
    chapter: Chapter
    generation: int
    blooming: bool
    seeded: bool
    hosting: bool
    #: Whether an open bloom is an unusually vivid one (see
    #: ``structure.VIVID_BLOOM_THRESHOLD``) rather than an ordinary, modestly
    #: earned one. Always ``False`` while not blooming, and — because
    #: ``structure.LifeStats.bloom_intensity`` is itself fixed for a bloom's
    #: whole duration — never flips mid-bloom, so it costs no tick-stability
    #: exception of its own.
    vivid_bloom: bool

    @cached_property
    def _traits(self) -> Signature:
        """Share three derived values only within this transient reading.

        Headings, passage and milestones can use the same signature. Plain
        factual readings never need it. It adds no field to the state key.
        """
        return signature(self.seed)


def read_state(plant: structure.Structure, moisture_value: float) -> VoiceState:
    """Read the plant's current voice state from its body and its moisture.

    Death outranks everything. Below that, a body still small enough to be a
    seedling speaks as one whatever its moisture says: a plant that germinates
    into a dry server starts at zero moisture by definition, and letting the
    drought moods reach it would have it mourning branches it has not grown yet.
    Only past that does moisture decide the mood, with its own band below
    :data:`structure.DIEBACK_MOISTURE_THRESHOLD` — the point where a drought stops
    being survivable thirst and starts costing the plant wood for good.

    ``vivid_bloom`` reads whether an open bloom's already-fixed
    ``stats.bloom_intensity`` cleared :data:`structure.VIVID_BLOOM_THRESHOLD`; it
    is unconditionally ``False`` while not blooming.
    """
    chapter = _chapter_of(len(plant.nodes))
    blooming = structure.is_blooming(plant, moisture_value)
    return VoiceState(
        seed=plant.seed,
        mood=_mood_of(plant, moisture_value, chapter),
        chapter=chapter,
        generation=plant.generation,
        blooming=blooming,
        seeded=structure.has_seeded(plant),
        hosting=plant.epiphyte is not None,
        vivid_bloom=blooming and plant.stats.bloom_intensity >= structure.VIVID_BLOOM_THRESHOLD,
    )


def _chapter_of(node_count: int) -> Chapter:
    """Map a body size in nodes to the size class the plant speaks from."""
    for bound, chapter in _CHAPTER_BOUNDS:
        if node_count < bound:
            return chapter
    return Chapter.ANCIENT


def _mood_of(plant: structure.Structure, moisture_value: float, chapter: Chapter) -> Mood:
    """Map the plant's condition to a mood (see :func:`read_state` for the order)."""
    if snapshot.is_dead(plant):
        return Mood.DEAD
    if chapter is Chapter.SEEDLING:
        return Mood.REBORN if plant.generation > 1 else Mood.SEEDLING
    if moisture_value < structure.DIEBACK_MOISTURE_THRESHOLD:
        return Mood.PARCHED
    return _STAGE_MOODS[moisture.stage(moisture_value)]


#: The mood each ordinary moisture stage speaks from, once a plant is past
#: seedling size and not in the dieback band.
_STAGE_MOODS: dict[moisture.Stage, Mood] = {
    moisture.Stage.WITHERED: Mood.WITHERED,
    moisture.Stage.DRY: Mood.DRY,
    moisture.Stage.HEALTHY: Mood.STEADY,
    moisture.Stage.THRIVING: Mood.LUSH,
}


# --- The pools ----------------------------------------------------------------
#
# Every pool below is a set of interchangeable phrasings for one situation. They
# are written to be composable: a mood line states a condition, a chapter line
# states a body, and any pairing of the two has to read as one plant speaking.
# That is why mood lines avoid claims about size ("my crown", "my trunk") and
# chapter lines avoid claims about water — each half owns exactly one subject.

#: Each heading starts with the existing mood mark. The first four
#: attend to form, the last four to time. No heading echoes a whole
#: phrase from its condition line.
_TITLES: dict[Mood, tuple[str, ...]] = {
    Mood.SEEDLING: (
        "🌱 Quietly here",
        "🌱 A small outline",
        "🌱 Barely here yet",
        "🌱 A little of me",
        "🌱 The very start of me",
        "🌱 Beginning",
        "🌱 Early days",
        "🌱 Still at the start",
    ),
    Mood.REBORN: (
        "🌱 A family likeness",
        "🌱 Inheriting a shape",
        "🌱 A slight difference",
        "🌱 A familiar outline",
        "🌱 The one after",
        "🌱 The next of my line",
        "🌱 After the grey wood",
        "🌱 New, in an old place",
    ),
    Mood.LUSH: (
        "🌿 Soaked",
        "🌿 Full to the brim",
        "🌿 Plenty",
        "🌿 Deep in the grain",
        "🌿 A time of plenty",
        "🌿 No need to hurry",
        "🌿 A long drink",
        "🌿 A moment of ease",
    ),
    Mood.STEADY: (
        "🍃 Steady",
        "🍃 Between thirst and plenty",
        "🍃 In balance",
        "🍃 Enough to hold",
        "🍃 An ordinary good day",
        "🍃 In no hurry",
        "🍃 At a pace I can hold",
        "🍃 An even stretch",
    ),
    Mood.DRY: (
        "🌾 A dry edge",
        "🌾 A little short",
        "🌾 Thirst",
        "🌾 The taste of dust",
        "🌾 Measuring it out",
        "🌾 A slow sip",
        "🌾 Time between drinks",
        "🌾 A dry spell",
    ),
    Mood.WITHERED: (
        "🍂 Withered",
        "🍂 Brittle",
        "🍂 A thin reserve",
        "🍂 Dry at the surface",
        "🍂 Waiting it out",
        "🍂 A long pause",
        "🍂 A time of thirst",
        "🍂 The slow part",
    ),
    Mood.PARCHED: (
        "🥀 Parched",
        "🥀 Deep thirst",
        "🥀 Dry to the core",
        "🥀 A hard dryness",
        "🥀 A time of drought",
        "🥀 The dry hours",
        "🥀 At a standstill",
        "🥀 The weight of a dry day",
    ),
    Mood.DEAD: (
        "🪵 Grey through the middle",
        "🪵 A shape left behind",
        "🪵 Silver wood",
        "🪵 Bare, and done growing",
        "🪵 Stopped",
        "🪵 One life ended here",
        "🪵 Standing, but finished",
        "🪵 After growth",
    ),
}

#: Condition alone. Light, water and quiet each have three brief and
#: three flowing readings. A seedling may still be closed, live wood can
#: lack every tip, and even a parched body may have no scar yet.
_MOODS: dict[Mood, tuple[str, ...]] = {
    Mood.SEEDLING: (
        # Light
        "A little light finds me.",
        "I begin in a pale glow.",
        "Light rests on my skin.",
        "There is a great deal of light above me still.",
        "I feel the light along the very edge of me.",
        "I hardly interrupt the light that falls around me.",
        # Water
        "I hang above the water.",
        "My reflection is a small thing.",
        "The water holds my outline.",
        "I see the start of myself in the water below.",
        "The water beneath me has room for a much larger shadow.",
        "A little of my shape has settled on the water.",
        # Quiet
        "I begin quietly.",
        "I fit into a small silence.",
        "How still it is around me.",
        "I am small enough to leave the quiet almost whole.",
        "The quiet reaches all the way around me here.",
        "I am a small interruption in the stillness of this place.",
    ),
    Mood.REBORN: (
        # Light
        "I meet the light in my turn.",
        "I stand in my parent's light.",
        "I inherit this patch of light.",
        "I begin where the light once fell on my parent.",
        "I have my own small shadow in a familiar light.",
        "The light that fell on the last stem falls on me.",
        # Water
        "My reflection follows another.",
        "I inherit a place above water.",
        "My own outline meets the water.",
        "I hang over water that once held my parent's reflection.",
        "The water has a different shape to hold in me.",
        "I take my place above the pool where another stood.",
        # Quiet
        "My turn begins in the quiet.",
        "My line begins again in silence.",
        "I inherit a little stillness.",
        "I follow the one before me as quietly as I can.",
        "There was a plant here before me, in this same quiet.",
        "I have a silence of my own where my parent stood.",
    ),
    Mood.LUSH: (
        # Light
        "I feel full in the light.",
        "I catch the light, wet through.",
        "My fullness has a sheen to it.",
        "There is enough water in me to soften the light.",
        "I am so full that even the shade feels bright.",
        "The light seems to linger on my well-watered skin.",
        # Water
        "There is water to spare in me.",
        "I am full of water.",
        "Water fills me to the edges.",
        "I carry so much water that I feel heavy with it.",
        "The water sits deep in me, right out to the edges.",
        "I can feel how much water I am carrying.",
        # Quiet
        "I am quietly full.",
        "My thirst has fallen silent.",
        "I have plenty, and a deep quiet.",
        "There is a quiet in me that comes with being full.",
        "I am full to the point of stillness today.",
        "I scarcely make a sound with all this water in me.",
    ),
    Mood.STEADY: (
        # Light
        "I have enough under this light.",
        "I feel at ease in the light.",
        "I rest easily in this glow.",
        "I rest in the light with enough water in me.",
        "There is an even light on me and enough water within.",
        "The light is gentle, and I have enough to drink.",
        # Water
        "I am neither thirsty nor full.",
        "The water sits well in me.",
        "I have the water I need.",
        "I carry a comfortable weight of water in me today.",
        "I have enough water to let it move at its own pace.",
        "I know how it feels to carry just enough water.",
        # Quiet
        "I am comfortable in this quiet.",
        "My thirst is quiet.",
        "I have enough for a quiet day.",
        "I am taking in the quiet as easily as the water.",
        "With enough to drink, I settle into a familiar quiet.",
        "I feel the quiet most clearly when I have enough.",
    ),
    Mood.DRY: (
        # Light
        "I feel thirsty in the light.",
        "My dry skin catches the light.",
        "I feel the bright edge of thirst.",
        "My skin feels a little dry on the side facing the light.",
        "I notice my thirst most where the light touches me.",
        "A little dryness shows in the way I catch the light.",
        # Water
        "I am thirsty in the ordinary way.",
        "I take my water in small sips.",
        "My water runs a little low.",
        "I feel the distance between the water below and the water in me.",
        "I am careful with the water that still moves through me.",
        "There is some water left in me, and a little thirst.",
        # Quiet
        "I feel a quiet thirst.",
        "I am a little dry, a little still.",
        "My thirst makes very little sound.",
        "I am aware of a little thirst beneath the quiet.",
        "I am quiet enough to notice the beginnings of thirst.",
        "I have begun to feel the dryness in the stillness between sips.",
    ),
    Mood.WITHERED: (
        # Light
        "I feel thin in this light.",
        "The light finds me dry and brittle.",
        "I stand dry in a pale glow.",
        "There is a brittle sheen where the light falls on me.",
        "My skin feels thin wherever the light rests on it.",
        "I feel dry even on the side away from the light.",
        # Water
        "My water runs very low.",
        "I am down to a trickle.",
        "A few drops of water remain inside me.",
        "I can feel the last little pool of water inside me.",
        "There is very little water left to move through me.",
        "I feel the small measure of water still inside me.",
        # Quiet
        "I am withered and very still.",
        "I hold my thirst in silence.",
        "I am dry enough to fall quiet.",
        "The last drops of water move so quietly through me.",
        "I feel the dryness most keenly when I am still.",
        "A deep quiet settles in me when I have so little water.",
    ),
    Mood.PARCHED: (
        # Light
        "The light finds me parched.",
        "I feel brittle under the light.",
        "I stand dry even in shadow.",
        "The light rests on me where the drought runs deep.",
        "I feel the dryness even where the light is faint.",
        "My thirst reaches deeper than the light can follow it.",
        # Water
        "I am almost all thirst.",
        "There is hardly any water in me.",
        "I feel the weight of thirst.",
        "The water beneath me feels a long way from my thirst.",
        "There is scarcely a trace of water left in me.",
        "My thirst reaches even the innermost part of me.",
        # Quiet
        "I am parched and very quiet.",
        "I feel the stillness of drought.",
        "My thirst is deep and soundless.",
        "My thirst runs all the way through the quiet in me.",
        "I stand very still in the deepest part of this drought.",
        "There is a dry silence at the very centre of me.",
    ),
    Mood.DEAD: (
        # Light
        "Light rests on my dead wood.",
        "I am silver where light falls.",
        "My last shape catches the light.",
        "The light still reaches me where my growth has ended.",
        "I have stopped growing and the light lies on my wood.",
        "The light has my whole shape to rest on now.",
        # Water
        "My last reflection lies on the water.",
        "The water holds my finished shape.",
        "My wood lies still above the pool.",
        "The water goes on holding the shape I had in life.",
        "My growth ended here, with the water still beneath me.",
        "My reflection reaches the water just as it did in life.",
        # Quiet
        "I have gone still.",
        "My wood is silent now.",
        "I have ended quietly.",
        "What is left of me stands in its own silence.",
        "My wood keeps the quiet shape of a finished life.",
        "I have fallen still in the shape I grew into.",
    ),
}

#: Accumulated body alone. Form then time, each brief then flowing.
#: A chapter measures size. It cannot date a season, count branches,
#: certify a particular old wound or promise further growth.
_CHAPTERS: dict[Chapter, tuple[str, ...]] = {
    Chapter.SPROUT: (
        # Form
        "I have a stem worth calling a stem.",
        "I am still mostly stem.",
        "My whole stem fits in a glance.",
        "Just a little length of stem gives me my shape.",
        "My stem is small enough to take in at a glance.",
        "Only a little wood separates my ends from my base.",
        # Time
        "My beginning is still close.",
        "I am only a short way from seed.",
        "My history fits in a small stem.",
        "I can still trace my whole life along a little wood.",
        "My earliest wood is very close to my newest growth.",
        "I have only a short stretch of growth behind me.",
    ),
    Chapter.YOUNG: (
        # Form
        "I am young and already complicated.",
        "My outline has begun to take shape.",
        "My stem has some length to it.",
        "The line of my stem is easy to follow now.",
        "My stem has grown long enough to show its turns.",
        "My young body has taken on a shape of its own.",
        # Time
        "My first wood feels a little older.",
        "I have a little past now.",
        "My first growth lies further down.",
        "I can trace my early days in the wood below.",
        "I have kept the small shape I began with inside me.",
        "My first stretch of growth is already part of my history.",
    ),
    Chapter.ESTABLISHED: (
        # Form
        "I take up room.",
        "The grain runs deep in me.",
        "My lower wood carries some weight.",
        "I can follow the grain from my base through every turn.",
        "My shadow has a shape of its own by now.",
        "My lower stem takes the weight of my whole body.",
        # Time
        "My early days are in the grain.",
        "I have been here a while.",
        "My shape has taken time.",
        "A good stretch of time has settled into my grain.",
        "My oldest wood has had some time to settle in.",
        "It took me a while to take up this much room.",
    ),
    Chapter.MATURE: (
        # Form
        "My stem has filled out.",
        "My wood has a weight of its own.",
        "There is substance to my wood.",
        "My outline has filled out around a solid stem.",
        "The wood at my base carries a good deal of me.",
        "I could follow my grain for quite a distance now.",
        # Time
        "I have stood here a while.",
        "My wood holds many small decisions.",
        "My past takes up some space.",
        "My first small stem has been here for some time.",
        "Much of what I am took its shape a while ago.",
        "My early growth has a history of its own by now.",
    ),
    Chapter.OLD: (
        # Form
        "My wood has considerable weight.",
        "There is a great deal of me.",
        "My outline holds a lot of wood.",
        "A good part of my outline is solid wood now.",
        "I can trace a long path from my base through the grain.",
        "Much of the weight I carry lies in the older wood.",
        # Time
        "I keep my past in the grain.",
        "I carry a good deal of history.",
        "My first growth is distant now.",
        "There is more of my history in me than there is of my present.",
        "My oldest wood remembers the shape of my first stem.",
        "I have stood here long enough to feel my own age.",
    ),
    Chapter.ANCIENT: (
        # Form
        "I have become a place.",
        "There is room in my wood.",
        "My grain runs a long way.",
        "I am as much a place as a plant now.",
        "Another body could fit between the folds of my wood.",
        "Even the small turns in my grain take a while to trace.",
        # Time
        "My past fills most of me.",
        "I hold time deep in my wood.",
        "My beginnings are a long way off.",
        "I have kept the shape of every stretch of growth.",
        "My wood holds a longer history than my outline shows.",
        "My first small length of stem is still here beneath it all.",
    ),
}

#: Milestones. Form then time, each brief then flowing. Bloom intensity
#: describes colour, never how many ends are in flower. Seed is past
#: tense even if active tips have gone. A guest may itself be dead.
_BLOOM_MODEST: tuple[str, ...] = (
    "🌸 I have a little colour to spare.",
    "🌸 My colour is a soft wash.",
    "🌸 A little colour, in a shade I carried in my seed.",
    "🌸 I have just a faint touch of colour at my edges.",
    "🌸 My season of colour is gentle.",
    "🌸 I hold a little colour for now.",
    "🌸 This season brings me a gentle touch of colour.",
    "🌸 For a brief time I wear a hint of colour.",
)

_BLOOM_VIVID: tuple[str, ...] = (
    "🌸 My colour runs deep.",
    "🌸 I hold a strong, clear colour.",
    "🌸 The colour I carry has a bright heart to it.",
    "🌸 My colour has a glow that spills beyond its edges.",
    "🌸 My season of colour is vivid.",
    "🌸 I wear a bright colour for now.",
    "🌸 For a little while I have colour to spare.",
    "🌸 I have a rich colour to spend on this brief season.",
)

_SEEDED: tuple[str, ...] = (
    "🌰 I have set seed.",
    "🌰 I have made a seed of my own.",
    "🌰 I have put some of my own shape into seed.",
    "🌰 A little of my shape has gone into the seed I made.",
    "🌰 I flowered long enough to set seed.",
    "🌰 My time in flower left seed behind.",
    "🌰 The day I first set seed belongs to my story.",
    "🌰 My days in flower gave me time to set seed.",
)

_HOSTING: tuple[str, ...] = (
    "🌿 I carry another plant.",
    "🌿 My branch holds a second plant.",
    "🌿 There is another plant on a limb of mine.",
    "🌿 A branch of mine is home to another plant.",
    "🌿 Another plant has settled on me.",
    "🌿 I have become a host.",
    "🌿 Another plant found a place on my older wood.",
    "🌿 In time my wood became a home for another plant.",
)

#: A founder's first words. Light, water and quiet each have two brief
#: and two flowing readings. No water inside or open tissue is presumed.
_GERMINATION: tuple[str, ...] = (
    "🌱 I am a seed in the light.",
    "🌱 A pale light rests on me.",
    "🌱 I have a small place in the light here.",
    "🌱 There is room for the light to pass around me.",
    "🌱 I begin above the water.",
    "🌱 My reflection is hardly there.",
    "🌱 I see the outline of a seed beneath me in the water.",
    "🌱 My small reflection has a pool of its own.",
    "🌱 My seed coat holds a little hush.",
    "🌱 I have settled into the quiet.",
    "🌱 I am here now, and I am very still.",
    "🌱 My whole beginning fits inside this little patch of quiet.",
)


#: What the plant says on the one day a year its record is shown instead of its
#: portrait. Two pools rather than one, in the same shape every other spoken
#: surface uses: a heading and a passage, drawn independently.
#:
#: These sit *outside* :class:`VoiceState` on purpose, exactly as
#: :data:`_GERMINATION` does, and it is a tick-stability decision rather than a
#: convenience. Folding "is showing its rings" into the state would re-roll every
#: other line the plant speaks — its mood, its body, its milestones — on the day
#: the cross-section opens and again on the day it closes, so a once-a-year
#: retrospective would read as the plant changing its mind about everything else
#: too. Selected from the seed and the number of years instead, which changes
#: only when another observed year qualifies for the record.
#:
#: The count is what the choice is *keyed* on; no line may ever state it. A plant
#: does not count its own years, and the persona forbids numbers in speech — the
#: instrument field beside these words is where a reader gets the figure.
_RING_TITLES: tuple[str, ...] = (
    # Form
    "🌳 Beneath my bark",
    "🌳 The way my grain runs",
    "🌳 From pith to rim",
    "🌳 A view through the wood",
    # Time
    "🌳 Where a year settles",
    "🌳 The shape of time",
    "🌳 What the year leaves behind",
    "🌳 The past in my keeping",
)

# Even a single pale ring with no scar must be enough for every line.
_RINGS: tuple[str, ...] = (
    # Light
    "Light finds a path through my grain.",
    "A year shows through in the light.",
    "Even my centre catches the light.",
    "The light reaches into my wood and picks out the curve of a year.",
    "I have a fleck of light at the very heart of me.",
    "A fine thread of light runs along the outer edge of my wood.",
    # Water
    "My grain has the curve of water.",
    "A year has settled like silt.",
    "I have the shape of a ripple.",
    "The grain spreads from my centre like a ripple across still water.",
    "I wear the shape a pool takes just after a drop has fallen.",
    "A year lies in my wood as a reflection lies in deep water.",
    # Quiet
    "I hold a year very still.",
    "The grain turns quietly around my heart.",
    "Time falls silent here.",
    "There is a hush in the wood where a year has come to rest.",
    "I keep a little of the past in the quiet of my grain.",
    "How still it is inside the curve of a year.",
)

#: The status lines the bot wears, as ``(activity kind, text)``. Kept here with
#: the rest of the plant's speech, as plain strings the adapter maps to Discord's
#: own activity types — this module stays free of ``import discord``. The one
#: rotating exception to the tick-stability rule: these are worn by the bot as a
#: whole rather than spoken by any one plant, so they cycle on their own timer and
#: are chosen by position rather than by state.
PRESENCE_LINES: tuple[tuple[str, str], ...] = (
    ("playing", "growing quietly"),
    ("watching", "the light"),
    ("playing", "photosynthesizing"),
    ("listening", "for the next voice"),
    ("watching", "the light move"),
    ("playing", "putting on wood"),
    ("watching", "a slow week"),
    ("listening", "to the quiet"),
    ("playing", "drinking what I am given"),
    ("watching", "for rain"),
)


# --- Choosing what to say ------------------------------------------------------


def _index(state: VoiceState, category: str, size: int) -> int:
    """Choose a pool position from the plant's identity, its state and the category.

    Hashed explicitly rather than with the built-in ``hash()``, whose salt is
    randomised per process: the living message must say the same thing after a
    restart as it did before one, or every restart would look like a mood swing.
    Including the whole state means the plant re-phrases itself whenever any part
    of its condition genuinely changes, and only then; including the category
    means the heading, the passage and each milestone line are drawn
    independently rather than all landing on the same position in their pools.
    """
    key = "|".join(
        (
            VERSION,
            str(state.seed),
            category,
            state.mood.value,
            state.chapter.value,
            str(state.generation),
            str(int(state.blooming)),
            str(int(state.seeded)),
            str(int(state.hosting)),
            str(int(state.vivid_bloom)),
        )
    )
    digest = hashlib.blake2b(key.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big") % size


def _family(pool: tuple[str, ...], traits: Signature, category: str) -> tuple[str, ...]:
    """Partition a biological pool into equally sized, disjoint families.

    Headings have register alone. Every other pool has a pair of cadences
    for each motif (condition, greeting) or register (body, milestones).
    Enum values name the printed block order. Each pool owns its width.
    """
    if category == "title":
        group, count = int(traits.register), len(Register)
    elif category in ("mood", "germination"):
        group = len(Cadence) * traits.motif + traits.cadence
        count = len(Motif) * len(Cadence)
    elif category in ("chapter", "bloom", "seed", "epiphyte"):
        group = len(Cadence) * traits.register + traits.cadence
        count = len(Register) * len(Cadence)
    else:
        raise ValueError(f"Unknown voice category {category}")
    width, remainder = divmod(len(pool), count)
    if remainder or width < 2:
        raise ValueError(f"Uneven or incomplete families for {category}")
    return pool[group * width : (group + 1) * width]


def _pick(pool: tuple[str, ...], state: VoiceState, category: str) -> str:
    """The individual choice can vary only inside the inherited family."""
    options = _family(pool, state._traits, category)
    return options[_index(state, category, len(options))]


def title(state: VoiceState) -> str:
    """Return the short heading the plant is currently speaking under."""
    return _pick(_TITLES[state.mood], state, "title")


def passage(state: VoiceState) -> str:
    """Return what the plant says about itself right now.

    A condition line, plus — once it has a body worth mentioning and while it is
    still alive — a line about that body. The two pools are written so that any
    pairing reads as one plant speaking: the first owns water and feeling, the
    second owns wood and size, and neither trespasses on the other.
    """
    lines = [_pick(_MOODS[state.mood], state, "mood")]
    body = _CHAPTERS.get(state.chapter)
    if body is not None and state.mood is not Mood.DEAD:
        lines.append(_pick(body, state, "chapter"))
    return " ".join(lines)


def milestone_lines(state: VoiceState, *, has_flower: bool = True) -> list[str]:
    """Return the plant's words for each rare state it is carrying, in order.

    The state alone describes a biological season. On a portrait pass
    the separate evidence from real tips. Its absence can silence the
    colour line, but cannot change the wording of this or any other line.
    Seed is a completed act. The guest is a physical presence.
    """
    lines = []
    if state.blooming and has_flower and state.mood is not Mood.DEAD:
        pool = _BLOOM_VIVID if state.vivid_bloom else _BLOOM_MODEST
        lines.append(_pick(pool, state, "bloom"))
    if state.seeded:
        lines.append(_pick(_SEEDED, state, "seed"))
    if state.hosting:
        lines.append(_pick(_HOSTING, state, "epiphyte"))
    return lines


def germination_greeting(seed: int) -> str:
    """Return the first thing a newly germinated plant says, chosen from its seed."""
    options = _family(_GERMINATION, signature(seed), "germination")
    digest = hashlib.blake2b(f"{VERSION}|{seed}|germination".encode(), digest_size=8).digest()
    return options[int.from_bytes(digest, "big") % len(options)]


def _ring_pick(pool: tuple[str, ...], seed: int, rings: int, category: str) -> str:
    """Choose a ring line from the plant's seed, its year count and the category.

    The same explicit ``blake2b`` the rest of this module selects with, and for
    the same reason (see :func:`_index`). Keyed on the year count rather than on
    a :class:`VoiceState` so the cross-section's words neither move while it is
    on show nor disturb anything the plant says on the other days of the year —
    see :data:`_RING_TITLES`.
    """
    # Read a whole family once in each block. A shuffle on its own can
    # still put the same line either side of a boundary. Reserve the first
    # line of the next block and, on a collision, exchange the last two of
    # this block. With at least three lines the first never has to move,
    # so a read needs no history, look-back or recursive repair.
    size = len(pool)
    if size < 3:
        raise ValueError("An annual family needs at least three different lines")
    block, offset = divmod(rings - 1, size)

    def draw(number: int) -> int:
        first_year = number * size + 1
        key = f"{ANNUAL_VERSION}|{seed}|{category}|{first_year}"
        digest = hashlib.blake2b(key.encode(), digest_size=8).digest()
        return int.from_bytes(digest, "big")

    deck = list(pool)
    order: list[str] = []
    choice = draw(block)
    while deck:
        choice, index = divmod(choice, len(deck))
        order.append(deck.pop(index))
    if order[-1] == pool[draw(block + 1) % size]:
        order[-2], order[-1] = order[-1], order[-2]
    return order[offset]


def ring_title(seed: int, rings: int) -> str:
    """Return the heading over a plant's cross-section."""
    titles = _family(_RING_TITLES, signature(seed), "title")
    return _ring_pick(titles, seed, rings, "ring-title")


def ring_passage(seed: int, rings: int) -> str:
    """Return what a plant says while its finished years are on show."""
    passages = _family(_RINGS, signature(seed), "mood")
    return _ring_pick(passages, seed, rings, "rings")
