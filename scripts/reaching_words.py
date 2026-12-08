"""Words a settled text holds beyond its own stop's words, and the stop each one belongs to.

A stop asks about its own words: its ElevenLabs version and its published version. But an answer
that types its text can hold more, because the clip runs a few seconds past the stop and the
reviewer types what they hear. #0185 of the Arrival address asks about "it is not"; its typed fix
"it is not anything of mine" also holds "anything of", which #0040 asks about and settled, and
"mine", which #0186 did. Counted stop by stop, each such word is charged to a text twice: once as
missing here, and once where it belongs. And where the word belongs to no settled stop, a text
that wrote it just outside the stop is charged as missing although it wrote the word.

Mukul decided on 8 December 2026 that this exact part of the double count is fixed first (plan
`docs/plan-evaluation-dashboard-2026-11-29.md`, section 2j, decision 7). The method is the one the
evidence page measured and read cases with (`research/docs/evaluation/lecture-view-evidence-
2026-12-08.md`, section 1, `e1b_reach.py`), with one defect fixed (below).

**How a reached word is found.**

1. A settled word is one of the stop's own when it lines up (difflib, on the scorer's folded form)
   with one of the stop's ElevenLabs words, or with one of its published words. Each version is
   lined up separately, so one settled word can stand for a word in both texts.
2. The settled words before the first own word and after the last are matched outward, one by
   one and without skipping, against each of the lecture's two texts: ElevenLabs's words in time
   order (every stop's, and the transcript's own outside the trustworthy spans), and the package
   transcript's published words in their order, words no stop asks about included. The walk
   starts beside the stop's matched words and ends at the first word that differs, or at a word of
   the stop itself. A settled word matched in either text is reached, and the word it matched is
   its instance in that text.
3. ElevenLabs's words that agree with the published text and that no stop asks about are not in
   the package, except as a stop's context. So a reached word with no ElevenLabs instance is
   matched outward against the stop's own ElevenLabs context too. And the walk over ElevenLabs's
   stop words cannot see them, so from an agreement stop it may jump over them. The package
   builder (`review_package.piece_draft`) stops an agreement stop's context short of any
   disagreement's or verse check's words. So while an agreement stop's context still has words
   on a side, a word of a disagreement or verse check there is not its neighbour: the walk stops,
   and the context gives the words. BG 3.37 #0788 is the case: the lecturer said "all can
   understand it" twice, #0084 settled the first time and #0788's typed fix holds the second,
   which only its context holds; the walk alone found the first.
4. A reached word is **settled twice** when another stop holds one of its instances as one of its
   own settled words (step 1). It is that stop's word: this stop's count leaves it out. Otherwise
   it is **kept** here, and each text's instance, where it has one, is put beside that text's own
   words for the count, so a word a text wrote just outside the stop is not charged as missing.

Only a typed fix or a verse's printed words can reach: every other answer settles a version's own
words, and all of them are the stop's own. Two verse checks on the export of 7 December reach.

**The defect fixed.** The evidence page's script numbered a stop's own published words by their
place among the published words only, and a reached word by its place among all the transcript's
words, which hold ElevenLabs's words outside the spans too. The two numberings met by chance in
the evening darshan: #0604's own "they'll" and the unasked "21" that #1483 typed shared the number
4116, and "21" was counted as settled twice. Here every published word is its transcript index.
It also meant a reached word could never be found settled through its published instance, only
through its ElevenLabs one.

The module reads nothing and writes nothing; it takes a package and the settled texts. It imports
only the standard library and the scorer's text rules, so `scripts/eval_app/views.py` can use it
where `scripts.review_contract`'s `jsonschema` is not installed.
"""

from __future__ import annotations

import difflib
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from scripts.transcript_accuracy import folded_with_marks, normalise

SOURCES = ("elevenlabs", "published")
SIDES = ("before", "after")
# An agreement stop's context stops short of these stops' words (`review_package.piece_draft`).
BLOCKING = ("word-disagreement", "verse-check")


def fold(word: str) -> str:
    """A word as the scorer reads it, its tokens joined: "" for a word the scorer drops."""
    return " ".join(folded_with_marks(normalise(word))[0])


@dataclass(frozen=True)
class Instance:
    """The word in one text that a reached word stands for.

    `stops` are the stops whose versions hold it (more than one only where two stops share a
    word), empty when no stop asks about it. `transcript` is its index in the package transcript's
    words, when the transcript holds it: every published word, and ElevenLabs's words outside the
    trustworthy spans. A word found only in a stop's ElevenLabs context has no times.
    """
    text: str
    stops: tuple[str, ...]
    transcript: int | None
    start: float | None
    end: float | None


@dataclass(frozen=True)
class Reached:
    """A settled word beyond the stop's own words.

    `at` is its place among the settled words (the text split on spaces), `side` whether it comes
    before the stop's own words or after them. `settled_by` names the other stops that settle the
    same spoken word as their own; empty, it is kept and counted here.
    """
    at: int
    word: str
    side: str
    elevenlabs: Instance | None
    published: Instance | None
    settled_by: tuple[str, ...]

    @property
    def kept(self) -> bool:
        return not self.settled_by

    def as_row(self) -> dict:
        """As the tables hold it: stops by their number (`0186`), as the stop rows name them."""
        serial = lambda stop: stop.rsplit("#", 1)[1]
        instance = lambda found: None if found is None else {
            "text": found.text, "stops": [serial(s) for s in found.stops],
            "transcript": found.transcript, "start": found.start, "end": found.end}
        return {"at": self.at, "word": self.word, "side": self.side,
                "settled_by": [serial(s) for s in self.settled_by],
                "elevenlabs": instance(self.elevenlabs), "published": instance(self.published)}

    @classmethod
    def from_row(cls, row: dict, lecture: str) -> Reached:
        """A row of the tables' `reached`, back, for a stop of `lecture`."""
        full = lambda serials: tuple(f"{lecture}#{serial}" for serial in serials)
        instance = lambda found: None if found is None else Instance(
            found["text"], full(found["stops"]), found["transcript"], found["start"], found["end"])
        return cls(row["at"], row["word"], row["side"], instance(row["elevenlabs"]),
                   instance(row["published"]), full(row["settled_by"]))


def counted(settled: Sequence[str], versions: dict[str, Sequence[str]],
            reached: Sequence[Reached]) -> tuple[list[str], dict[str, list[str]]]:
    """The settled words and each version's words as a stop is counted.

    The settled words lose every reached word another stop settles. Each version gains, beside
    its own words, its text's word for every reached word kept here, where it has one.
    """
    dropped = {r.at for r in reached if not r.kept}
    said = [word for at, word in enumerate(settled) if at not in dropped]
    out = {}
    for source, own in versions.items():
        beside = {side: [getattr(r, source).text for r in reached
                         if r.kept and r.side == side and getattr(r, source) is not None]
                  for side in SIDES}
        out[source] = beside["before"] + list(own) + beside["after"]
    return said, out


class _Texts:
    """The lecture's two texts, each a list of word keys in order, with the stops holding each."""

    def __init__(self, package: dict):
        transcript = package["transcript"]["words"]
        self.words: dict[tuple, Instance] = {}
        # Published: the transcript's words, by their index in it.
        self.published = [("published", k) for k, word in enumerate(transcript)
                          if word["source"] == "published"]
        held = defaultdict(list)
        for key in self.published:
            word = transcript[key[1]]
            if word["stop"] is not None:
                held[word["stop"]].append(key)
            self.words[key] = Instance(word["text"], (word["stop"],) if word["stop"] else (),
                                       key[1], word["start"], word["end"])
        # Each stop's published version, word for word, is its words in the transcript.
        self.own: dict[tuple[str, str], list[tuple]] = {}
        for stop in package["stops"]:
            version = _version(stop, "published")
            if version is None:
                continue
            keys = held.get(stop["id"], [])
            if [w["text"] for w in version["words"]] != [self.words[k].text for k in keys]:
                raise ValueError(f"refused - {stop['id']}: its published words are not the "
                                 "transcript's words for it, so a word reached there cannot be "
                                 "told from its own")
            self.own[(stop["id"], "published")] = keys
        # ElevenLabs: every stop's words and the transcript's outside the spans, by start and end.
        on_transcript = {(w["start"], w["end"], w["text"]): k for k, w in enumerate(transcript)
                         if w["source"] == "elevenlabs"}
        holders = defaultdict(list)
        for stop in package["stops"]:
            version = _version(stop, "elevenlabs")
            if version is None:
                continue
            keys = [("elevenlabs", w["start"], w["end"], w["text"]) for w in version["words"]]
            self.own[(stop["id"], "elevenlabs")] = keys
            for key in keys:
                holders[key].append(stop["id"])
        for (start, end, text), k in on_transcript.items():
            holders.setdefault(("elevenlabs", start, end, text), [])
        for key, stops in holders.items():
            self.words[key] = Instance(key[3], tuple(stops), on_transcript.get(key[1:]),
                                       key[1], key[2])
        self.elevenlabs = sorted(holders, key=lambda key: (key[1], key[2]))
        self.place = {"published": {key: n for n, key in enumerate(self.published)},
                      "elevenlabs": {key: n for n, key in enumerate(self.elevenlabs)}}

    def stream(self, source: str) -> list[tuple]:
        return self.published if source == "published" else self.elevenlabs


def _version(stop: dict, source: str) -> dict | None:
    return next((v for v in stop["versions"] if v["source"] == source), None)


def _own(folded: list[str], keys: list[tuple], texts: _Texts) -> dict[int, tuple]:
    """Settled word index -> the version word it lines up with, on the folded form."""
    mine = [n for n, word in enumerate(folded) if word]
    theirs = [key for key in keys if fold(texts.words[key].text)]
    matcher = difflib.SequenceMatcher(None, [folded[n] for n in mine],
                                      [fold(texts.words[key].text) for key in theirs],
                                      autojunk=False)
    return {mine[block.a + k]: theirs[block.b + k]
            for block in matcher.get_matching_blocks() for k in range(block.size)}


def _walk(folded: list[str], order: list[int], stream: list[tuple], step: int, start: int,
          texts: _Texts, stop_id: str, context: int = 0,
          blocking: frozenset[str] = frozenset()) -> dict[int, tuple]:
    """Settled word index -> stream word, matching outward from `start` without skipping.

    The first `context` words outward are known to be no word of a `blocking` stop: meeting one
    there means the stream skipped words it does not hold, and the walk stops.
    """
    found = {}
    at = start
    for outward, n in enumerate(n for n in order if folded[n]):
        if not 0 <= at < len(stream):
            break
        word = texts.words[stream[at]]
        if stop_id in word.stops or fold(word.text) != folded[n]:
            break
        if outward < context and blocking.intersection(word.stops):
            break
        found[n] = stream[at]
        at += step
    return found


def _context(folded: list[str], order: list[int], context: list[str]) -> dict[int, str]:
    """Settled word index -> the ElevenLabs context word it matches, outward without skipping."""
    found = {}
    listed = [word for word in context if fold(word)]
    at = 0
    for n in order:
        if not folded[n]:
            continue
        if at >= len(listed) or fold(listed[at]) != folded[n]:
            break
        found[n] = listed[at]
        at += 1
    return found


def lecture_reach(package: dict, settled: dict[str, Sequence[str]]) -> dict[str, list[Reached]]:
    """Every stop whose settled words reach beyond its own, with the words it reaches, in order.

    `settled` maps a stop's id to the words its counting answer settles (an empty list for "not
    the lecturer"); a stop with no settled text is left out of it. Stops that reach nothing are
    left out of the result.
    """
    texts = _Texts(package)
    stops = {stop["id"]: stop for stop in package["stops"]}
    blocking = frozenset(stop["id"] for stop in package["stops"] if stop["kind"] in BLOCKING)
    own: dict[str, dict[int, dict[str, tuple]]] = {}
    claims: dict[tuple, set[str]] = defaultdict(set)
    for stop_id, words in settled.items():
        folded = [fold(word) for word in words]
        mine: dict[int, dict[str, tuple]] = defaultdict(dict)
        for source in SOURCES:
            for n, key in _own(folded, texts.own.get((stop_id, source), []), texts).items():
                mine[n][source] = key
                claims[key].add(stop_id)
        own[stop_id] = mine

    out = {}
    for stop_id, words in settled.items():
        mine = own[stop_id]
        if not mine:
            continue
        folded = [fold(word) for word in words]
        first, last = min(mine), max(mine)
        sides = {"before": list(range(first - 1, -1, -1)),
                 "after": list(range(last + 1, len(words)))}
        found: dict[int, dict[str, tuple | Instance]] = defaultdict(dict)
        version = _version(stops[stop_id], "elevenlabs")
        # How many of ElevenLabs's neighbours on each side an agreement stop's context names.
        known = {side: (sum(1 for word in version[side] if fold(word))
                        if version is not None and stops[stop_id]["kind"] == "agreement-sample"
                        else 0) for side in SIDES}
        for source in SOURCES:
            stream, place = texts.stream(source), texts.place[source]
            anchors = [place[keys[source]] for keys in mine.values() if source in keys]
            if not anchors:     # nothing of this text lines up: start beside all its words
                anchors = [place[key] for key in texts.own.get((stop_id, source), [])]
            if not anchors:
                continue
            for side, step, start in (("before", -1, min(anchors) - 1),
                                      ("after", 1, max(anchors) + 1)):
                limit = known[side] if source == "elevenlabs" else 0
                for n, key in _walk(folded, sides[side], stream, step, start, texts, stop_id,
                                    limit, blocking).items():
                    found[n][source] = key
        if version is not None:
            for side, context in (("before", version["before"][::-1]),
                                  ("after", version["after"])):
                for n, word in _context(folded, sides[side], context).items():
                    found[n].setdefault("elevenlabs", Instance(word, (), None, None, None))
        reached = []
        for n in sorted(found):
            hits = found[n]
            instance = {source: (texts.words[hit] if isinstance(hit, tuple) else hit)
                        for source, hit in hits.items()}
            owners = set()
            for hit in hits.values():
                if isinstance(hit, tuple):
                    owners |= claims[hit] - {stop_id}
            reached.append(Reached(n, words[n], "before" if n < first else "after",
                                   instance.get("elevenlabs"), instance.get("published"),
                                   tuple(sorted(owners))))
        if reached:
            out[stop_id] = reached
    return out
