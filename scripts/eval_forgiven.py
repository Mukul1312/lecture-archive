"""What the review figures forgive, and how they sort what they charge: strict first.

Plan of 29 November 2026, section 2s (Mukul, 9 December 2026, evening). It replaces the forgiving
rule of section 2l, rule 2, and the scorer's allowance, **for the review figures only**:

- **No scorer allowance.** Every difference left after the scorer's own normalisation is charged
  (`strict_errors`): the bake-off scorer's rescue of a romanisation a reader accepts
  (`transcript_accuracy._rescue_near_matches`) is not applied here. The bake-off scorer is not
  changed, so no bake-off figure moves.
- **The only forgiveness is the word list** (`read_word_list`), applied at every stop and
  labelled `listed`. Each entry is accepted by a person, with who, when and evidence; the verse
  finder must see its spellings as the same; an ordinary English word in an entry gives a
  warning, and the person decides. The condition that a word appears in at least 2 of the 100
  published lectures is dropped, because a person reviews every pair. The list starts empty.
- **A window**: at a "both fine" stop (`both-right`), a word in one text only that the other text
  wrote, identically after the scorer's normalisation, in the few words just outside the stop,
  more often than this text did there. No near matches.
- **Spelling, joined and the English guard forgive nothing.** They sort each charged difference
  under a label (`LABELS`), so a person can review it fast: `spelling` (looks like one word
  spelled two ways), `joined` (words joined or split, or joined to a word just outside the stop),
  `english` (either of those, where a side is an ordinary English word, named), `different`, and
  `one-text` (a word in one text only). The English words come from a public list
  (`read_english_words`) whose source, licence and hash each set of tables names.
- **Awaiting review**: a charged pair with words on both sides, labelled `spelling`, `joined` or
  `english`, that the verse finder (`scripts.verse_match.skeleton`) sees as the same and that no
  person has decided are two words. These are the pairs the word list could take, so what they
  charge is the most the list could ever forgive.
- **A person's other answers** (list version 2, Mukul, 10 December 2026): a pair decided
  `different` stays charged and awaits no review; a pair `held` until a condition is met still
  awaits review, and the next review round leaves it out until then.

Rule 7, "the rest" sent back to the reviewer, is decided by reading, not by this code; the tables
take the list of those stops as an input (`scripts.eval_tables`).
"""

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

# `describe` and `awaiting_pairs` live in `eval_pieces`, which the pages read without jsonschema.
from scripts.eval_pieces import awaiting_pairs, describe  # noqa: F401  (re-exported)
from scripts.review_import import tokens
from scripts.transcript_accuracy import recognisable
from scripts.verse_match import skeleton as verse_skeleton

KINDS = ("listed", "window")                                    # what the figure forgives
LABELS = ("spelling", "joined", "english", "different", "one-text")
LOOK_ALIKE = ("spelling", "joined", "english")                  # may await review
WORD_LIST_SCHEMA = "forgiven-words/2"
# Version 1 holds entries only; version 2 adds a person's other two answers about a pair.
WORD_LIST_SCHEMAS = ("forgiven-words/1", WORD_LIST_SCHEMA)
DECISIONS = ("different", "held")
ENGLISH_SCHEMA = "english-words/1"
EDGE = 3                # words of each text's context, either side, a window may come from
LONGEST_JOIN = 4        # words on one side of a joined or split pair

# Sounds written two ways in romanised Sanskrit and Bengali, as the verse finder folds them.
_FOLD = (("chh", "c"), ("sh", "s"), ("ch", "c"), ("kh", "k"), ("gh", "g"), ("th", "t"),
         ("dh", "d"), ("ph", "p"), ("bh", "b"), ("jh", "j"), ("w", "b"), ("v", "b"),
         ("y", "i"), ("z", "j"), ("q", "k"), ("x", "ks"), ("ee", "i"), ("oo", "u"))
_CONSONANT = "bcdfghjklmnpqrstvwxz"

# What sorting a stop costs, piece by piece: the cheapest sorting is taken, so a pair is read as
# one word written two ways only where it looks like one. These are the costs tables 0.4 forgave
# by, so the sorting is the one the readings were checked against; only the window is narrower.
_COST = {"same": 0.0, "same-joined": 0.01, "listed": 0.0, "window": 0.4,
         "look-alike": 1.0, "different": 1.5, "one-text": 1.6}


def spelling_form(text: str, single: bool = False) -> str:
    """A spelling with what romanisation writes two ways taken out, and nothing more.

    The verse finder's folds, then: `o` and `e` read as `a` (Bengali `hoite / haite`); an `i`
    between consonants dropped (`jayantakrt / jayantakrita`); doubled vowels as one; a final
    `a` dropped (`rupaya / rupay`). A doubled consonant stays: `latter` is not `later`. A
    leading `a` is dropped only when one word stands against one word (`ami / mi`), so an
    article is never taken for part of the next word.
    """
    plain = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    plain = re.sub(r"[^a-z]+", "", plain.lower())
    for source, target in _FOLD:
        plain = plain.replace(source, target)
    plain = plain.replace("o", "a").replace("e", "a")
    plain = re.sub(rf"(?<=[{_CONSONANT}])i(?=[{_CONSONANT}])", "", plain)
    out: list[str] = []
    for ch in plain:
        if out and out[-1] == ch and ch in "aiu":
            continue
        out.append(ch)
    form = "".join(out)
    if len(form) > 1 and form.endswith("a"):
        form = form[:-1]
    if single and len(form) > 1 and form.startswith("a"):
        form = form[1:]
    return form


def same_spelling(a: str, b: str) -> bool:
    """The verse finder and `spelling_form` both see the two spellings as the same: the closest
    look-alike, sorted first. Vowel changes (`bīja / beja`) and an English word for another
    (`later / latter`) are left out; to the verse finder these look the same, because it drops
    every vowel and doubled letter."""
    single = " " not in a.strip() and " " not in b.strip()
    return (verse_skeleton(a) == verse_skeleton(b)
            and spelling_form(a, single) == spelling_form(b, single))


def _looks_alike(a: str, b: str) -> bool:
    """A reader might take one for the other."""
    return recognisable(a, b) or verse_skeleton(a) == verse_skeleton(b)


def verse_finder_same(a: str, b: str) -> bool:
    """Whether the verse finder sees two spellings as one: the word list's own test."""
    return verse_skeleton(a) == verse_skeleton(b)


def context(version: dict) -> dict[str, list[str]]:
    """The scorer's tokens of the words just before and after a version of a stop."""
    return {"before": tokens(version.get("before", []))[0][-EDGE:],
            "after": tokens(version.get("after", []))[0][:EDGE]}


def strict_errors(settled: list[str], elevenlabs: list[str]) -> int:
    """The scorer's count with nothing forgiven: wrong, missing and extra words after its own
    normalisation, and no romanisation accepted. The scorer's alignment, so it is the bake-off
    scorer's count with no word marked as written with diacritics."""
    return sum(max(m, n) for m, n in ((len(a), len(b)) for a, b in
                                      _blocks(tokens(settled)[0], tokens(elevenlabs)[0])))


def _blocks(reference: list[str], written: list[str]) -> list[tuple[list[str], list[str]]]:
    """Each charged block of the scorer's alignment: (checked tokens, ElevenLabs tokens)."""
    return [(reference[i1:i2], written[j1:j2]) for tag, i1, i2, j1, j2 in
            SequenceMatcher(None, reference, written, autojunk=False).get_opcodes()
            if tag != "equal"]


@dataclass(frozen=True)
class Entry:
    spellings: tuple[str, ...]          # as the scorer folds them
    accepted_by: str
    accepted_on: str
    evidence: str


@dataclass(frozen=True)
class Decision:
    """A person's answer about one pair that forgives nothing: `different` (two words, so the
    list can never take it) or `held` (to be reviewed again `until` a condition is met)."""
    spellings: tuple[str, str]          # as the scorer folds them
    decided_by: str
    decided_on: str
    evidence: str
    until: str | None = None


@dataclass(frozen=True)
class WordList:
    """Spellings a person accepted for one word, forgiven at every stop; and the pairs a person
    decided are two words (`different`) or held for a later review (`held`)."""
    file: str | None
    version: int | None
    sha256: str | None
    entries: tuple[Entry, ...]
    warnings: tuple[str, ...] = ()
    english_checked: bool = False
    different: tuple[Decision, ...] = ()
    held: tuple[Decision, ...] = ()

    def accepts(self, a: str, b: str) -> bool:
        return a != b and any(a in entry.spellings and b in entry.spellings
                              for entry in self.entries)

    def decided_different(self, a: str, b: str) -> bool:
        """A person decided `a / b` are two words: charged, and awaiting no review."""
        return {a, b} in [set(decision.spellings) for decision in self.different]

    def held_pairs(self) -> dict[tuple[str, str], str]:
        """The pairs held for a later review, each with the condition it waits for."""
        return {decision.spellings: decision.until for decision in self.held}

    def manifest(self) -> dict:
        return {"file": self.file, "version": self.version, "sha256": self.sha256,
                "entries": len(self.entries), "english_checked": self.english_checked,
                "warnings": list(self.warnings), "different": len(self.different),
                "held": len(self.held)}


EMPTY = WordList(file=None, version=None, sha256=None, entries=())


@dataclass(frozen=True)
class EnglishWords:
    """Ordinary English words, from a public list: the words that label a pair `english` and
    warn on a word-list entry."""
    file: str | None
    source: str | None
    licence: str | None
    sha256: str | None
    words: frozenset[str]

    @classmethod
    def of(cls, words, *, source: str) -> "EnglishWords":
        """A list made in code, for tests: it names its source and has no file."""
        return cls(file=None, source=source, licence=None, sha256=None,
                   words=frozenset(words))

    def holds(self, text: str) -> str | None:
        """The ordinary English word a side holds, or None: its words written together, or
        the longest of its words that is English (`a part` holds `apart`)."""
        parts = text.lower().split()
        whole = ["".join(parts)] if len(parts) > 1 else []
        for candidate in whole + sorted(parts, key=len, reverse=True):
            if candidate in self.words:
                return candidate
        return None

    def guard(self, a: str, b: str) -> str | None:
        """The English word that labels the pair `a / b`, or None. The same word written twice
        is not two spellings, so nothing labels it."""
        if a == b:
            return None
        return self.holds(a) or self.holds(b)

    def manifest(self) -> dict:
        return {"file": self.file, "source": self.source, "licence": self.licence,
                "sha256": self.sha256, "words": len(self.words)}


def read_english_words(path: Path) -> EnglishWords:
    """The English word list: `path` is its record (`english-words/1`), naming the word file
    beside it with its sha256, where it came from, its licence and the notice the licence asks to
    keep. Refused if any of these is missing, if the words changed since the hash was recorded,
    or if the list holds no words: a missing list must stop the build, not label nothing."""
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("schema") != ENGLISH_SCHEMA:
        raise ValueError(f"refused - {path} is not an English word list ({ENGLISH_SCHEMA})")
    for field in ("file", "sha256", "source", "licence", "notice"):
        if not str(record.get(field) or "").strip():
            raise ValueError(f"refused - {path} names no {field}; the tables record where the "
                             "English words came from, under what licence, and their hash")
    if not (path.parent / record["notice"]).is_file():
        raise ValueError(f"refused - the notice {record['notice']} the licence asks to keep is "
                         f"not beside {path}")
    data = (path.parent / record["file"]).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != record["sha256"]:
        raise ValueError(f"refused - {record['file']} has sha256 {digest}, and {path} records "
                         f"{record['sha256']}: the list changed since it was recorded")
    # Each entry folded as the scorer folds a word (`attaché` is `attache`); an entry that folds
    # into two words (`abbey's`) can never be one token of a pair, so it holds nothing.
    folded = (tokens([line.strip()])[0] for line in data.decode("utf-8").splitlines()
              if line.strip())
    words = frozenset(parts[0] for parts in folded if len(parts) == 1)
    if not words:
        raise ValueError(f"refused - {record['file']} holds no words")
    return EnglishWords(file=record["file"], source=record["source"], licence=record["licence"],
                        sha256=digest, words=words)


def read_word_list(path: Path, english: EnglishWords | None = None) -> WordList:
    """The word list, refused unless every entry passes the verse finder and says who accepted
    it, when, and on what evidence. With `english`, an entry holding an ordinary English word
    gives a warning; the entry stays, because a person accepted it."""
    data = path.read_bytes()
    document = json.loads(data.decode("utf-8"))
    if document.get("schema") not in WORD_LIST_SCHEMAS:
        raise ValueError(f"refused - {path} is not a word list ({WORD_LIST_SCHEMA})")
    if document["schema"] != WORD_LIST_SCHEMA and any(key in document for key in DECISIONS):
        raise ValueError(f"refused - {path} holds decisions about pairs, which only a "
                         f"{WORD_LIST_SCHEMA} list may hold: code that knew only entries would "
                         "ignore them")
    version = document.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ValueError(f"refused - {path} names no version; each set of figures must name the "
                         "list version it used")
    entries, seen, warnings = [], {}, []
    for item in document.get("entries", []):
        for field in ("accepted_by", "accepted_on", "evidence"):
            if not str(item.get(field) or "").strip():
                raise ValueError(f"refused - the entry {item.get('spellings')} has no {field}: "
                                 "an entry records who accepted it, when, and the evidence")
        spellings = tuple(dict.fromkeys(" ".join(tokens(s.split())[0])
                                        for s in item.get("spellings", [])))
        if len(spellings) < 2:
            raise ValueError(f"refused - the entry {item.get('spellings')} names fewer than two "
                             "spellings")
        if len({verse_skeleton(s) for s in spellings}) != 1:
            raise ValueError(f"refused - the verse finder does not see the spellings of "
                             f"{item['spellings']} as the same, so forgiving them could make a "
                             "verse harder to find")
        for spelling in spellings:
            if spelling in seen:
                raise ValueError(f"refused - {spelling!r} is in two entries ({seen[spelling]} and "
                                 f"{item['spellings']}); an entry names one word")
            seen[spelling] = item["spellings"]
        if english is not None:
            found = [word for word in map(english.holds, spellings) if word]
            if found:
                warnings.append(f"the entry {' / '.join(spellings)} holds the ordinary English "
                                f"word {', '.join(dict.fromkeys(found))}: it was accepted by "
                                f"{item['accepted_by']} on {item['accepted_on']}; check it is "
                                "one word, not two")
        entries.append(Entry(spellings, item["accepted_by"], item["accepted_on"],
                             item["evidence"]))
    decided = {"different": [], "held": []}
    where: dict[frozenset, str] = {}
    for kind in DECISIONS:
        for item in document.get(kind, []):
            needed = ("decided_by", "decided_on", "evidence") + (("until",) if kind == "held"
                                                                  else ())
            for field in needed:
                if not str(item.get(field) or "").strip():
                    raise ValueError(f"refused - the {kind} pair {item.get('spellings')} has no "
                                     f"{field}: a decision records who made it, when, the "
                                     "evidence" + (", and what it waits for" if kind == "held"
                                                   else ""))
            spellings = tuple(dict.fromkeys(" ".join(tokens(s.split())[0])
                                            for s in item.get("spellings", [])))
            if len(spellings) != 2:
                raise ValueError(f"refused - the {kind} pair {item.get('spellings')} must name "
                                 "two spellings")
            pair = frozenset(spellings)
            if any(pair <= set(entry.spellings) for entry in entries) or pair in where:
                raise ValueError(f"refused - the pair {' / '.join(spellings)} is decided twice: "
                                 f"{kind}, and {where.get(pair, 'an entry')}")
            where[pair] = kind
            decided[kind].append(Decision(spellings, item["decided_by"], item["decided_on"],
                                          item["evidence"], item.get("until")))
    return WordList(file=path.name, version=version, sha256=hashlib.sha256(data).hexdigest(),
                    entries=tuple(entries), warnings=tuple(warnings),
                    english_checked=english is not None,
                    different=tuple(decided["different"]), held=tuple(decided["held"]))


@dataclass(frozen=True)
class Piece:
    """Some charged words of a stop: forgiven (`kind`) or charged under a `label`, and the errors
    they account for. `settled` is the checked text's side: at a "both fine" stop, the published
    spelling. `english` is the ordinary English word that gave the label `english`; `awaiting`
    says the word list could take the pair, so it awaits a person's review."""
    kind: str | None
    label: str | None
    settled: str
    elevenlabs: str
    errors: int
    english: str | None = None
    awaiting: bool = False

    def as_row(self) -> dict:
        if self.kind:
            return {"kind": self.kind, "settled": self.settled, "elevenlabs": self.elevenlabs,
                    "errors": self.errors}
        return {"label": self.label, "settled": self.settled, "elevenlabs": self.elevenlabs,
                "errors": self.errors, "english": self.english, "awaiting": self.awaiting}


@dataclass(frozen=True)
class Forgiving:
    errors_strict: int
    forgiven: list[Piece]
    charged: list[Piece]

    @property
    def forgiven_errors(self) -> int:
        return sum(piece.errors for piece in self.forgiven)

    @property
    def awaiting_errors(self) -> int:
        """Errors in pairs the word list could take: the most a review could still forgive."""
        return sum(piece.errors for piece in self.charged if piece.awaiting)

    @property
    def errors(self) -> int:
        """What the figure charges."""
        return self.errors_strict - self.forgiven_errors


def _charge(left: list[list[int]]) -> int:
    return sum(max(m, n) for m, n in left)


def _sort(blocks, contexts: dict, both_right: bool, word_list: WordList,
          english: EnglishWords) -> list[tuple]:
    """The cheapest sorting of a stop's charged words into pieces, over the whole stop: the
    scorer may split one difference across two blocks. Each piece is (kind, label, settled words,
    ElevenLabs words, the English word that labelled it or None).

    The English label costs nothing extra, so it changes no sorting: a pair with an English word
    is found exactly where the same pair without one would be."""
    mine = [(word, b) for b, (words, _) in enumerate(blocks) for word in words]
    theirs = [(word, b) for b, (_, words) in enumerate(blocks) for word in words]
    side = {"settled": contexts["published"], "elevenlabs": contexts["elevenlabs"]}

    def edge_joined(a: str, b: str) -> tuple[bool, str | None]:
        # One text joined the stop's word to a word just outside it: `mada / mrgamada`.
        for own, word, other in (("settled", a, b), ("elevenlabs", b, a)):
            before, after = side[own]["before"], side[own]["after"]
            joins = ([f"{before[-1]} {word}"] if before else []) + \
                    ([f"{word} {after[0]}"] if after else [])
            for joined in joins:
                if same_spelling(joined, other):
                    return True, english.guard(joined, other)
        return False, None

    def unpaired(word: str, own: str) -> tuple[str | None, str | None, float]:
        if both_right:
            other = "elevenlabs" if own == "settled" else "settled"
            edge = lambda name: side[name]["before"] + side[name]["after"]
            # Only the identical word: the other text wrote it just outside the stop more often
            # than this text did there.
            if edge(other).count(word) > edge(own).count(word):
                return "window", None, _COST["window"]
        return None, "one-text", _COST["one-text"]

    def labelled(label: str, a: str, b: str) -> tuple[str, str | None]:
        word = english.guard(a, b)
        return ("english", word) if word else (label, None)

    @lru_cache(None)
    def pair(a: str, b: str, one_to_one: bool) -> tuple | None:
        if word_list.accepts(a, b):
            return "listed", None, _COST["listed"], None
        if same_spelling(a, b):
            label, word = labelled("spelling" if one_to_one else "joined", a, b)
            return None, label, _COST["same" if one_to_one else "same-joined"], word
        if one_to_one:
            joined, word = edge_joined(a, b)
            if joined:
                return None, "english" if word else "joined", _COST["same-joined"], word
            if _looks_alike(a, b):
                label, word = labelled("spelling", a, b)
                return None, label, _COST["look-alike"], word
            return None, "different", _COST["different"], None
        if _looks_alike(a.replace(" ", ""), b.replace(" ", "")):
            label, word = labelled("joined", a, b)
            return None, label, None, word
        return None

    @lru_cache(None)
    def best(i: int, j: int):
        if i == len(mine) and j == len(theirs):
            return 0.0, ()
        options = []
        for own, step in (("settled", (1, 0)), ("elevenlabs", (0, 1))):
            if (i + step[0] > len(mine)) or (j + step[1] > len(theirs)):
                continue
            word = mine[i][0] if own == "settled" else theirs[j][0]
            kind, label, price = unpaired(word, own)
            cost, rest = best(i + step[0], j + step[1])
            piece = (kind, label, (mine[i],) if own == "settled" else (),
                     (theirs[j],) if own == "elevenlabs" else (), None)
            options.append((cost + price, (piece,) + rest))
        for a in range(1, LONGEST_JOIN + 1):
            for b in range(1, LONGEST_JOIN + 1):
                if i + a > len(mine) or j + b > len(theirs):
                    continue
                left, right = mine[i:i + a], theirs[j:j + b]
                found = pair(" ".join(w for w, _ in left), " ".join(w for w, _ in right),
                             (a, b) == (1, 1))
                if found is None:
                    continue
                kind, label, cost, word = found
                if cost is None:                # a join a reader might take for one word
                    cost = _COST["look-alike"] * max(a, b)
                rest_cost, rest = best(i + a, j + b)
                options.append((rest_cost + cost,
                                ((kind, label, tuple(left), tuple(right), word),) + rest))
        return min(options, key=lambda option: option[0])

    return list(best(0, 0)[1])


def forgive(settled: list[str], elevenlabs: list[str], *, contexts: dict, both_right: bool,
            word_list: WordList, english: EnglishWords | None) -> Forgiving:
    """What one stop's ElevenLabs errors become: the strict count, less the word list's pairs
    and, at a "both fine" stop, the windows; every other difference charged and labelled.

    `settled` and `elevenlabs` are the words the import counted; `contexts` maps `published`
    and `elevenlabs` to `context(version)` of the package's versions of the stop. Every stop is
    refused without `english`: without its words no pair could be labelled `english`, and a
    person reviewing `then / than` would not be told.
    """
    if english is None:
        raise ValueError("refused - every stop needs the English word list: without it a pair "
                         "of two English words would not be labelled for the person reviewing it")
    blocks = _blocks(tokens(settled)[0], tokens(elevenlabs)[0])
    left = [[len(m), len(t)] for m, t in blocks]
    errors_strict = _charge(left)
    if not blocks:
        return Forgiving(0, [], [])

    pieces = _sort(blocks, contexts, both_right, word_list, english)
    # Each piece accounts for the fall in the stop's charge as it is taken out, the forgiven
    # pieces first: a block charges the longer side, so a word may account for none.
    forgiven, charged = [], []
    for kind, label, left_words, right_words, word in sorted(pieces, key=lambda p: p[0] is None):
        before = _charge(left)
        for _, b in left_words:
            left[b][0] -= 1
        for _, b in right_words:
            left[b][1] -= 1
        a, b = " ".join(w for w, _ in left_words), " ".join(w for w, _ in right_words)
        errors = before - _charge(left)
        if kind:
            forgiven.append(Piece(kind, None, a, b, errors))
        else:
            awaiting = (label in LOOK_ALIKE and bool(a) and bool(b) and verse_finder_same(a, b)
                        and not word_list.decided_different(a, b))
            charged.append(Piece(None, label, a, b, errors, word, awaiting))
    if _charge(left) != 0:
        raise ValueError(f"refused - {' '.join(settled)!r}: {_charge(left)} errors were given "
                         "to no piece")
    return Forgiving(errors_strict, forgiven, charged)
