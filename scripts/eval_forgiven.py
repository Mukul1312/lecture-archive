"""What the review figures forgive, and what they list for a person to read.

Plan of 29 November 2026, section 2l, "9 December 2026: 'both are right' decided" (Mukul, five
rounds of questions), after all 191 "both fine" stops that charge an error were read
(`research/docs/evaluation/both-are-right-2026-12-09.md`). The rules built here:

1. **Forgiven means recognised.** Each forgiven word keeps its kind (`spelling`, `joined`,
   `window` or `listed`), both its spellings and the errors it took off, and the tables count
   them per lecture and language.
2. **At a "both fine" stop** (`both-right`) a spelling, or words joined or split, are forgiven
   only where the verse finder (`scripts.verse_match.skeleton`) sees both spellings as the same,
   and `spelling_form` does too. That second test leaves out vowel changes (`bīja / beja`,
   `kripa / krupa`) and English words for other words (`later / latter`): to the verse finder
   these look the same, because it drops every vowel and doubled letter.
3. **A difference the rule does not recognise** stays charged and is listed (`not_recognised`),
   with both spellings and its sort: `spelling` or `joined` when a reader would recognise the
   word, `one-text` for a word in one text only, `different` otherwise.
4. **The word list** (`read_word_list`) forgives its pairs at every stop, labelled `listed`.
   It starts empty; each set of tables names the list's version in its manifest.
6. **A word written just outside the stop** (`window`) is forgiven at a "both fine" stop: the
   other text holds it in the few words beside the stop more often than this text does.

**The English guard** (Mukul, 9 December 2026, step B). Wherever the rule takes two different
spellings for one word (a spelling, words joined or split, a join on the stop's edge, a word near
one just outside the stop), an ordinary English word on either side holds the pair: `then /
than`, `may be / maybe` and `there / their` are two words to a reader, and so are `may / māyā`
and `bed / Veda`. A held pair stays charged and is listed as not recognised, marked `held` with
the English word, for a reader to judge. The same word written twice is not two spellings, so
`spiritual` written just outside the stop is still a window. The English words come from a
public list (`read_english_words`) whose source, licence and hash each set of tables names.

**The scorer's allowance, guarded too** (Mukul, 9 December 2026). The bake-off scorer accepts a
romanisation a reader would recognise when the checked word carries diacritics, so `Rāma / ram`
charges nothing and never reaches the rule. Where the word ElevenLabs wrote is an ordinary English
word, the review figures charge it back, at every stop: one error each, listed as not recognised
with the sort `romanisation` and held by the English word. A pair on the word list is not charged
back, since a person accepted it. The bake-off scorer keeps the same allowance and is not changed:
changing it is a separate decision, because it would move the bake-off's figures.

Rule 7, "the rest" sent back to the reviewer, is decided by reading, not by this code; the
tables take the list of those stops as an input (`scripts.eval_tables`).

**The bake-off scorer is not changed** (rule 4): this starts from the import's own count
(`review_import.version_errors`), takes its charged blocks apart and gives every charged error
to exactly one piece. A stop whose pieces do not add up to the import's count is refused.
"""

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

from scripts.review_import import tokens, version_errors
from scripts.transcript_accuracy import _rescue_near_matches, recognisable
from scripts.transcript_accuracy import skeleton as scorer_skeleton
from scripts.verse_match import skeleton as verse_skeleton

KINDS = ("spelling", "joined", "window", "listed")
SORTS = ("spelling", "joined", "one-text", "different", "romanisation")
WORD_LIST_SCHEMA = "forgiven-words/1"
ENGLISH_SCHEMA = "english-words/1"
EDGE = 3                # words of each text's context, either side, a window may come from
LONGEST_JOIN = 4        # words on one side of a joined or split pair

# Sounds written two ways in romanised Sanskrit and Bengali, as the verse finder folds them.
_FOLD = (("chh", "c"), ("sh", "s"), ("ch", "c"), ("kh", "k"), ("gh", "g"), ("th", "t"),
         ("dh", "d"), ("ph", "p"), ("bh", "b"), ("jh", "j"), ("w", "b"), ("v", "b"),
         ("y", "i"), ("z", "j"), ("q", "k"), ("x", "ks"), ("ee", "i"), ("oo", "u"))
_CONSONANT = "bcdfghjklmnpqrstvwxz"

# What sorting a stop costs, piece by piece: the cheapest sorting is taken, so a forgiven
# reading wins over a charged one only where the rule recognises it.
_COST = {"spelling": 0.0, "joined": 0.01, "listed": 0.0, "window": 0.4,
         ("not-recognised", "spelling"): 1.0, ("not-recognised", "different"): 1.5,
         ("not-recognised", "one-text"): 1.6}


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
    """Rule 2: the verse finder and `spelling_form` both see the two spellings as the same."""
    single = " " not in a.strip() and " " not in b.strip()
    return (verse_skeleton(a) == verse_skeleton(b)
            and spelling_form(a, single) == spelling_form(b, single))


def _looks_alike(a: str, b: str) -> bool:
    """A reader would recognise one as the other, though the rule does not forgive it."""
    return recognisable(a, b) or verse_skeleton(a) == verse_skeleton(b)


def _near(a: str, b: str) -> bool:
    """The same word, as far as finding it beside the stop goes, before the English guard."""
    return (a == b or scorer_skeleton(a) == scorer_skeleton(b) or same_spelling(a, b)
            or (min(len(a), len(b)) >= 4 and SequenceMatcher(None, a, b).ratio() >= 0.8))


def context(version: dict) -> dict[str, list[str]]:
    """The scorer's tokens of the words just before and after a version of a stop."""
    return {"before": tokens(version.get("before", []))[0][-EDGE:],
            "after": tokens(version.get("after", []))[0][:EDGE]}


@dataclass(frozen=True)
class Entry:
    spellings: tuple[str, ...]          # as the scorer folds them
    accepted_by: str
    accepted_on: str
    evidence: str


@dataclass(frozen=True)
class WordList:
    """Spellings accepted for one word, forgiven at every stop (rules 4 and 5)."""
    file: str | None
    version: int | None
    sha256: str | None
    entries: tuple[Entry, ...]

    def accepts(self, a: str, b: str) -> bool:
        return a != b and any(a in entry.spellings and b in entry.spellings
                              for entry in self.entries)

    def manifest(self) -> dict:
        return {"file": self.file, "version": self.version, "sha256": self.sha256,
                "entries": len(self.entries)}


EMPTY = WordList(file=None, version=None, sha256=None, entries=())


@dataclass(frozen=True)
class EnglishWords:
    """Ordinary English words, from a public list: the English guard's words."""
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
        """The English word that holds the pair `a / b`, or None. The same word written twice
        is not two spellings, so nothing holds it."""
        if a == b:
            return None
        return self.holds(a) or self.holds(b)

    def manifest(self) -> dict:
        return {"file": self.file, "source": self.source, "licence": self.licence,
                "sha256": self.sha256, "words": len(self.words)}


def read_english_words(path: Path) -> EnglishWords:
    """The English guard's word list: `path` is its record (`english-words/1`), naming the word
    file beside it with its sha256, where it came from, its licence and the notice the licence
    asks to keep. Refused if any of these is missing, if the words changed since the hash was
    recorded, or if the list holds no words: a missing guard must stop the build, not wave every
    pair through."""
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


def read_word_list(path: Path) -> WordList:
    """The word list, refused unless every entry passes the verse finder and says who accepted
    it, when, and on what evidence (rule 5)."""
    data = path.read_bytes()
    document = json.loads(data.decode("utf-8"))
    if document.get("schema") != WORD_LIST_SCHEMA:
        raise ValueError(f"refused - {path} is not a word list ({WORD_LIST_SCHEMA})")
    version = document.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ValueError(f"refused - {path} names no version; each set of figures must name the "
                         "list version it used")
    entries, seen = [], {}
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
        entries.append(Entry(spellings, item["accepted_by"], item["accepted_on"],
                             item["evidence"]))
    return WordList(file=path.name, version=version, sha256=hashlib.sha256(data).hexdigest(),
                    entries=tuple(entries))


@dataclass(frozen=True)
class Piece:
    """Some charged words of a stop: forgiven (`kind`) or listed (`sort`), and the errors they
    account for. `settled` is the checked text's side: at a "both fine" stop, the published
    spelling."""
    kind: str | None
    sort: str | None
    settled: str
    elevenlabs: str
    errors: int
    held: str | None = None             # the English word that held it from being forgiven

    def as_row(self) -> dict:
        if self.kind:
            return {"kind": self.kind, "settled": self.settled, "elevenlabs": self.elevenlabs,
                    "errors": self.errors}
        return {"sort": self.sort, "settled": self.settled, "elevenlabs": self.elevenlabs,
                "errors": self.errors, "held": self.held}


@dataclass(frozen=True)
class Forgiving:
    errors_import: int
    forgiven: list[Piece]
    not_recognised: list[Piece]

    @property
    def forgiven_errors(self) -> int:
        return sum(piece.errors for piece in self.forgiven)

    @property
    def charged_back(self) -> int:
        """Errors the scorer's allowance accepted for an English word, charged back."""
        return sum(piece.errors for piece in self.not_recognised
                   if piece.sort == "romanisation")

    @property
    def errors(self) -> int:
        """What the figure charges."""
        return self.errors_import - self.forgiven_errors + self.charged_back


def describe(listed: list[dict] | None, label: str) -> str:
    """Forgiven or unrecognised pieces of a stop as one line, for a person: `kind: settled /
    elevenlabs (errors)`, "nothing" for a text with no word there, and the English word that
    held a piece: `spelling: then / than (1, held: then is English)`."""
    def one(piece: dict) -> str:
        held = f", held: {piece['held']} is English" if piece.get("held") else ""
        return (f"{piece[label]}: {piece['settled'] or 'nothing'} / "
                f"{piece['elevenlabs'] or 'nothing'} ({piece['errors']}{held})")
    return "; ".join(one(piece) for piece in listed or [])


def _charged_blocks(reference: list[str], marks: list[bool], written: list[str]
                    ) -> tuple[list[tuple[list[str], list[str]]], list[tuple[str, str]]]:
    """The import's charged blocks: each (checked tokens, ElevenLabs tokens) the scorer leaves
    charged after its own romanisation rescue, and the (checked, ElevenLabs) pairs it rescued.
    A block charges the longer of the two, so each rescued pair put back adds exactly one."""
    out, accepted = [], []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, reference, written,
                                               autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        rescued = (_rescue_near_matches(reference, marks, written, i1, i2, j1, j2)
                   if tag == "replace" else set())
        taken: set[int] = set()
        for i in sorted(rescued):           # the scorer's own pairing, in its order
            for j in range(j1, j2):
                if j not in taken and recognisable(reference[i], written[j]):
                    taken.add(j)
                    accepted.append((reference[i], written[j]))
                    break
        mine = [reference[i] for i in range(i1, i2) if i not in rescued]
        theirs = [written[j] for j in range(j1, j2) if j not in taken]
        if mine or theirs:
            out.append((mine, theirs))
    return out, accepted


def _charge(left: list[list[int]]) -> int:
    return sum(max(m, n) for m, n in left)


def _sort(blocks, contexts: dict, both_right: bool, word_list: WordList,
          english: EnglishWords | None) -> list[tuple]:
    """The cheapest sorting of a stop's charged words into pieces, over the whole stop: the
    scorer may split one difference across two blocks. Each piece is (kind, sort, settled
    words, ElevenLabs words, the English word that held it or None).

    A held piece costs what it would cost forgiven, so the English guard changes no sorting:
    the held pieces are exactly those the rule would forgive, now charged. Were it costed as
    not recognised, a looser join nobody would forgive could swallow it and lose its mark."""
    mine = [(word, b) for b, (words, _) in enumerate(blocks) for word in words]
    theirs = [(word, b) for b, (_, words) in enumerate(blocks) for word in words]
    side = {"settled": contexts["published"], "elevenlabs": contexts["elevenlabs"]}

    def edge_joined(a: str, b: str) -> tuple[bool, str | None]:
        # One text joined the stop's word to a word just outside it: `mada / mrgamada`.
        held = None
        for own, word, other in (("settled", a, b), ("elevenlabs", b, a)):
            before, after = side[own]["before"], side[own]["after"]
            joins = ([f"{before[-1]} {word}"] if before else []) + \
                    ([f"{word} {after[0]}"] if after else [])
            for joined in joins:
                if same_spelling(joined, other):
                    blocker = english.guard(joined, other)
                    if blocker is None:
                        return True, None
                    held = held or blocker
        return False, held

    def unpaired(word: str, own: str) -> tuple[str | None, str | None, str | None, float]:
        if not both_right:
            return None, "one-text", None, _COST[("not-recognised", "one-text")]
        other = "elevenlabs" if own == "settled" else "settled"
        edge = lambda name: side[name]["before"] + side[name]["after"]
        there, held_there, held = 0, 0, None

        def found(beside: str) -> None:
            nonlocal there, held_there, held
            blocker = english.guard(word, beside)
            if blocker is None:
                there += 1
            else:
                held_there += 1
                held = held or blocker

        for beside in edge(other):
            if _near(word, beside):
                found(beside)
        # No guard here: a match in this text's own edge only ever keeps the word charged.
        here = sum(_near(word, w) for w in edge(own))
        form = spelling_form(word)
        if len(form) >= 3:          # the other text joined it to its first or last word
            after, before = side[other]["after"], side[other]["before"]
            if after and spelling_form(after[0]).startswith(form) and not _near(word, after[0]):
                found(after[0])
            if before and spelling_form(before[-1]).endswith(form) \
                    and not _near(word, before[-1]):
                found(before[-1])
        if there > here:
            return "window", None, None, _COST["window"]
        if there + held_there > here:   # a window but for the English word
            return None, "one-text", held, _COST["window"]
        return None, "one-text", None, _COST[("not-recognised", "one-text")]

    def pair(a: str, b: str, one_to_one: bool) -> tuple | None:
        if word_list.accepts(a, b):
            return "listed", None, _COST["listed"], None
        if not both_right:
            return (None, "different", _COST[("not-recognised", "different")], None) \
                if one_to_one else None
        if same_spelling(a, b):
            kind = "spelling" if one_to_one else "joined"
            blocker = english.guard(a, b)
            if blocker is None:
                return kind, None, _COST[kind], None
            # Held for the English word: charged, and listed as what a reader would judge.
            return None, kind, _COST[kind], blocker
        if one_to_one:
            joined, held = edge_joined(a, b)
            if joined:
                return "joined", None, _COST["joined"], None
            if held:
                return None, "joined", _COST["joined"], held
            sort = "spelling" if _looks_alike(a, b) else "different"
            return None, sort, _COST[("not-recognised", sort)], None
        if _looks_alike(a.replace(" ", ""), b.replace(" ", "")):
            return None, "joined", None, None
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
            kind, sort, held, price = unpaired(word, own)
            cost, rest = best(i + step[0], j + step[1])
            piece = (kind, sort, (mine[i],) if own == "settled" else (),
                     (theirs[j],) if own == "elevenlabs" else (), held)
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
                kind, sort, cost, held = found
                if cost is None:                # a join a reader would recognise, not forgiven
                    cost = _COST[("not-recognised", "spelling")] * max(a, b)
                rest_cost, rest = best(i + a, j + b)
                options.append((rest_cost + cost,
                                ((kind, sort, tuple(left), tuple(right), held),) + rest))
        return min(options, key=lambda option: option[0])

    return list(best(0, 0)[1])


def forgive(settled: list[str], elevenlabs: list[str], *, contexts: dict, both_right: bool,
            word_list: WordList, english: EnglishWords | None) -> Forgiving:
    """What one stop's ElevenLabs errors become under rules 1 to 6 and the English guard.

    `settled` and `elevenlabs` are the words the import counted; `contexts` maps `published`
    and `elevenlabs` to `context(version)` of the package's versions of the stop. Away from a
    "both fine" stop only the word list forgives, and only a word charged back is listed. Every
    stop is refused without `english`: without its words the guard would hold nothing, and an
    English word the scorer accepts as a romanisation would go uncharged.
    """
    if english is None:
        raise ValueError("refused - every stop needs the English word list: without it two "
                         "English words could be forgiven as one, and an English word the scorer "
                         "accepts as a romanisation could not be charged back")
    reference, marks = tokens(settled)
    written = tokens(elevenlabs)[0]
    errors_import = version_errors(settled, elevenlabs)
    blocks, accepted = _charged_blocks(reference, marks, written)
    left = [[len(m), len(t)] for m, t in blocks]
    if _charge(left) != errors_import:
        raise ValueError(f"refused - the charged words of {' '.join(settled)!r} against "
                         f"{' '.join(elevenlabs)!r} add up to {_charge(left)}, and the import "
                         f"charges {errors_import}")
    # The scorer's allowance, guarded: the word ElevenLabs wrote is an ordinary English word.
    charged_back = [Piece(None, "romanisation", mine, theirs, 1, theirs)
                    for mine, theirs in accepted
                    if theirs != mine and theirs in english.words
                    and not word_list.accepts(mine, theirs)]
    if not blocks or (not both_right and not word_list.entries):
        return Forgiving(errors_import, [], charged_back)

    pieces = _sort(blocks, contexts, both_right, word_list, english)
    # Each piece accounts for the fall in the stop's charge as it is taken out, the forgiven
    # pieces first: a block charges the longer side, so a word may account for none.
    forgiven, listed = [], []
    for kind, sort, left_words, right_words, held in sorted(pieces,
                                                            key=lambda p: p[0] is None):
        before = _charge(left)
        for _, b in left_words:
            left[b][0] -= 1
        for _, b in right_words:
            left[b][1] -= 1
        piece = Piece(kind, sort, " ".join(w for w, _ in left_words),
                      " ".join(w for w, _ in right_words), before - _charge(left), held)
        if kind:
            forgiven.append(piece)
        elif both_right:
            listed.append(piece)
    if _charge(left) != 0:
        raise ValueError(f"refused - {' '.join(settled)!r}: {_charge(left)} errors were given "
                         "to no piece")
    return Forgiving(errors_import, forgiven, listed + charged_back)
