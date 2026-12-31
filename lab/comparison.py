"""Independent, fail-closed comparison of paired trials. No elapsed time enters a verdict."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from lab.control import Report

_GROWN = ("aureole/1", "aureole/2")
_ANNUAL = ("rings/1", "rings/2")
_RETROSPECTIVE = ("ring-voice/1", "ring-voice/2")


def canonical(record: object) -> bytes:
    """One deterministic UTF-8 encoding, including the final newline."""
    return (
        json.dumps(record, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
    ).encode()


def digest(record: object) -> str:
    """Identify a complete canonical record including numeric types."""
    return hashlib.sha256(canonical(record)).hexdigest()


@dataclass(frozen=True)
class Difference:
    """Location, classification and both complete record digests for a single contract."""

    trial: str
    contract: str
    inputs: str
    finding: str
    before: str
    after: str
    reference: str
    current: str
    previous_sha256: str
    current_sha256: str
    detail: str


def _change(a: object, b: object) -> str:
    if isinstance(a, dict) and isinstance(b, dict):
        fields = sorted(set(a) | set(b))
        return " ".join(k for k in fields if k not in a or k not in b or canonical(a[k]) != canonical(b[k]))
    return "value"


@dataclass(frozen=True)
class _Trial:
    name: str
    paired: bool
    inputs: str
    location: str

    def result(
        self,
        contract: str,
        a: object,
        b: object,
        domains: tuple[str, str] = ("", ""),
        verdict: str = "unexpected",
        media: bool = False,
        required: bool = False,
    ) -> Difference:
        previous = digest(a) if self.paired else ""
        current = digest(b)
        if not self.paired:
            verdict = "observed"
        elif current == previous and not required:
            verdict = "same"
        elif self.inputs == "changed" and contract != "inputs":
            verdict = "review"

        def address(side: str, row: object) -> str:
            if media and isinstance(row, dict):
                return f"{side}/{row['file']}"
            return f"evidence.json#/{side}/{self.location}/{self.name}"

        old = address("vesper", a) if self.paired else ""
        detail = _change(a, b) if self.paired and previous != current else ""
        if self.paired and required and previous == current:
            detail = "missing wording change" if contract == "wording" else "missing key change"
        return Difference(
            self.name,
            contract,
            self.inputs,
            verdict,
            domains[0] if self.paired else "",
            domains[1],
            old,
            address("candidate", b),
            previous,
            current,
            detail,
        )


def _version(domains: tuple[str, str]) -> str:
    first, last = domains
    if domains in (_GROWN, _ANNUAL):
        return "expected"
    if first != last and first.partition("/")[0] == last.partition("/")[0]:
        return "review"
    return "unexpected"


def _retrospective(a: Report, inputs: Report) -> Report:
    # Resolve only in the comparing checkout. Importing these at module scope
    # would contaminate the worker about to select the pinned Vesper tree.
    import presentation
    import structure
    import voice

    seed = inputs["seed"]
    rings = tuple(structure.Ring(**item) for item in inputs["rings"])
    revised = dict(a, alt=presentation.annual_alt(rings))
    if a.get("mood") not in ("DEAD", "SEEDLING", "REBORN"):
        face = a["face"]
        _, separator, milestones = face["description"].partition("\n\n")
        revised["face"] = dict(
            face,
            title=voice.ring_title(seed, len(rings)),
            description=voice.ring_passage(seed, len(rings)) + separator + milestones,
        )
    return revised


def _dead_guest(a: Report, steps: int) -> Report | None:
    # The Vesper and Lucent observations both advance in one-hour steps.
    # Recompute the field independently. No death time exists in the body.
    days = steps // 24
    old = f"{days} days old" if days else "newly settled"
    span = "less than a day" if not days else ("1 day" if days == 1 else f"{days} days")
    back = a.get("back", {})
    fields = list(back.get("fields", ()))
    matches = [i for i, field in enumerate(fields) if field.get("name") == "Epiphyte"]
    if len(matches) != 1 or fields[matches[0]].get("value") != old:
        return None
    index = matches[0]
    fields[index] = dict(fields[index], value=f"Dead · {span} recorded since settlement")
    return dict(a, back=dict(back, fields=fields))


def _words(a: Report, b: Report, inputs: Report, voices: tuple[str, str]) -> str:
    if inputs["rings"] and voices == _RETROSPECTIVE:
        a = _retrospective(a, inputs)
    # Preserve the surrounding UTF-8 byte stream, including all milestones.
    if re.sub(rb"(?<!\d)1 days\b", b"1 day", canonical(a)) == canonical(b):
        return "expected"
    return "unexpected"


def _flower_alt(a: Report, alt: str) -> str:
    # Only the selected organs justify a change. Keep the rest of the
    # historical description byte for byte, including any guest.
    tips = a["biology"].get("flower_tips")
    if not tips or a["inputs"]["rings"] or a["image"]["projection"] != _GROWN[0]:
        return alt
    if len(tips) == 1:
        return alt.replace("A flower glows at its centre.", "The plant bears one flower.", 1)
    return alt.replace("The flowers have glowing centres.", "The plant bears flowers.", 1)


def _specimen(
    trial: _Trial, a: Report, b: Report, voices: tuple[str, str], *, current: bool = True
) -> Iterator[Difference]:
    yield trial.result("inputs", a["inputs"], b["inputs"])
    yield trial.result("biology", a["biology"], b["biology"])
    for key in sorted(set(a["history"]) | set(b["history"])):
        yield trial.result(key, a["history"].get(key), b["history"].get(key), (key, key))
    x, y = a["words"], b["words"]
    alt = _flower_alt(a, x["alt"]) if current else x["alt"]
    required = alt != x["alt"] or (bool(a["inputs"]["rings"]) and voices == _RETROSPECTIVE)
    original = dict(x, alt=alt)
    guest = a["biology"].get("guest")
    if current and trial.paired and guest and guest["dead"]:
        proposal = _dead_guest(original, guest["step"])
        required = True
    else:
        proposal = original
    wording = _words(proposal, y, a["inputs"], voices) if proposal is not None else "unexpected"
    yield trial.result("wording", x, y, voices, wording, required=required)
    old, new = a["image"], b["image"]
    versions = old["projection"], new["projection"]
    allowed = _version(versions) if old["key"] != new["key"] else "unexpected"
    if allowed == "expected" and canonical(a["biology"]) != canonical(b["biology"]):
        allowed = "review"
    yield trial.result("still", old, new, versions, allowed, True)
    p, q = a["motion"], b["motion"]
    if p or q:
        versions = (p["version"] if p else "", q["version"] if q else "")
        if (
            not p
            or not q
            or p["key"] == q["key"]
            or not p["alt"].endswith(x["alt"])
            or p["alt"].removesuffix(x["alt"]) + alt != q["alt"]
        ):
            allowed = "unexpected"
        elif versions[0] != versions[1]:
            allowed = "review"
        yield trial.result("opening", p, q, versions, allowed, True, old["key"] != new["key"])


def matrix(run: Report) -> list[Difference]:
    """Separate anatomy, inherited traits, history, words and each projection domain."""
    paired = "vesper" in run
    new: Report = run["candidate"]
    old: Report = run["vesper"] if paired else new
    voices = old["edition"]["voice"], new["edition"]["voice"]
    versions = old["edition"]["grown"], new["edition"]["grown"]
    same = "same" if paired else "current"
    result: list[Difference] = []
    for group in ("samples", "trials"):
        if old[group].keys() != new[group].keys():
            raise ValueError(f"Different {group} cases in paired run")
        for name, b in sorted(new[group].items()):
            a = old[group][name]
            if group == "samples":
                status = same if canonical(a["inputs"]) == canonical(b["inputs"]) else "changed"
                speech = voices
                if a["inputs"]["rings"]:
                    speech = old["edition"]["annual_voice"], new["edition"]["annual_voice"]
                result.extend(_specimen(_Trial(name, paired, status, group), a, b, speech))
            else:
                trial = _Trial(name, paired, same, group)
                if name.startswith(("corner-", "stratum-")):
                    left, right = a.copy(), b.copy()
                    x, y = left.pop("optics"), right.pop("optics")
                    sections = "section" in left or "section" in right
                    if sections:
                        u, v = left.pop("historical_section"), right.pop("historical_section")
                        start, end = left.pop("section"), right.pop("section")
                    result.append(trial.result("genetics", left, right))
                    unchanged = canonical(left) == canonical(right)
                    allowed = _version(versions) if unchanged else "review"
                    result.append(trial.result("optics", x, y, versions, allowed))
                    if sections:
                        result.append(trial.result("historical_section", u, v, ("rings/1", "rings/1")))
                        domains = old["edition"]["annual"], new["edition"]["annual"]
                        expected = _version(domains) if unchanged else "review"
                        if domains != (start["domain"], end["domain"]) or domains == _GROWN:
                            expected = "unexpected"
                        result.append(trial.result("section", start, end, domains, expected))
                else:
                    label = "lifetime" if name.startswith("life-") else name
                    result.append(trial.result(label, a, b))
    if not result:
        raise ValueError("No laboratory cases")
    return result


def holds(rows: Sequence[Difference]) -> bool:
    """Require investigation for a regression or an unclassified change."""
    return any(r.finding not in ("observed", "same", "expected") for r in rows)
