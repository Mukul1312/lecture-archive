"""Strict first: what the review figures forgive, and how they sort what they charge.

Plan of 29 November 2026, section 2s (Mukul, 9 December 2026, evening), replacing the forgiving
rule of section 2l: the review figures charge every difference left after the scorer's own
normalisation, with no romanisation allowance. The only forgiveness is the word list, each pair
accepted by a person, and a word the other text wrote identically just outside a "both fine"
stop (a window). Spelling, joined words and the English guard forgive nothing: they sort each
charged difference under a label, so a person can review it fast. A pair that looks like one word
written two ways, and that the verse finder sees as the same, is awaiting review: the word list
could take it.

The sorter is tried on the 191 "both fine" stops that were read
(`tests/fixtures/both_fine_readings.json`, from `research/docs/evaluation/both-are-right-2026-12-09.md`):
what the reading took for one word must be awaiting review, and the 74 errors in "the rest"
(rule 7) must not be forgiven. Where the sorter and the reading disagree on a stop the reading
kept, the stop is named in `DIFFERENCES` with the reason, so the disagreement stays visible
instead of being averaged away.
"""

import hashlib
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from scripts.eval_forgiven import (EMPTY, KINDS, LABELS, EnglishWords, Piece, context, forgive,
                                   read_english_words, read_word_list, same_spelling,
                                   strict_errors)
from scripts.review_import import tokens, version_errors
from scripts.transcript_accuracy import score
from scripts.verse_match import skeleton

REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "tests/fixtures/both_fine_readings.json"
REST = ("one-text", "form", "different")
VOWEL_CHANGES = (("bija", "beja"), ("mumuksu", "mumukhyo"), ("nare", "nari"), ("kripa", "krupa"),
                 ("ahaituki", "ahetuki"))
LOOK_ALIKE = ("spelling", "joined", "english")


# The sorter with no English word to label a pair: how the readings were judged.
GUARD_OFF = EnglishWords.of((), source="none: the sorter alone, as the reading judged it")

# Pairs that look like one word written two ways and are two ordinary English words, or an
# English word and a Sanskrit look-alike (Mukul, 9 December 2026). None is in the 7 December
# export.
SPELLING_HELD = (("then", "than"), ("and", "end"), ("on", "an"), ("some", "same"),
                 ("were", "war"), ("for", "far"), ("get", "got"), ("around", "round"),
                 ("again", "gain"), ("away", "way"), ("ago", "go"),
                 ("maya", "may"), ("Veda", "bed"), ("sena", "son"), ("sanga", "sang"))
JOINED_HELD = (("may be", "maybe"), ("a part", "apart"), ("every day", "everyday"),
               ("any way", "anyway"), ("in to", "into"), ("on to", "onto"),
               ("a while", "awhile"))
WINDOW_HELD = (("there", "their"), ("then", "than"), ("were", "where"), ("quiet", "quite"),
               ("these", "those"), ("though", "through"), ("lose", "loose"))
# The label's own tests use these words as the English list; the real list is tried on the
# readings below.
ENGLISH = EnglishWords.of(
    ({word for pairs in (SPELLING_HELD, JOINED_HELD, WINDOW_HELD) for pair in pairs
      for side in pair for word in side.lower().split()}
     | {"apart", "maybe", "everyday", "anyway", "into", "onto", "awhile", "spiritual", "some",
        "somebody", "where", "somewhere", "mad", "man", "madman"})
    - {"maya", "veda", "sena", "sanga"},
    source="the label's tests")


def readings() -> list[dict]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["readings"]


def run(reading: dict, word_list=EMPTY, english=None):
    """The sorter on one reading. Without `english` no pair is labelled `english`, so the sorter
    is judged as the reading judged it; `TheEnglishLabelOnTheReadingsTests` adds the list."""
    contexts = {source: context(version) for source, version in reading["context"].items()}
    return forgive(reading["settled"].split(), reading["elevenlabs"].split(), contexts=contexts,
                   both_right=True, word_list=word_list, english=english or GUARD_OFF)


def word_list_of(*entries: tuple[str, ...]):
    """A word list of `entries`, each accepted by a role, written and read back."""
    path = Path(tempfile.mkdtemp()) / "forgiven-words.json"
    path.write_text(json.dumps({"schema": "forgiven-words/1", "version": 1, "removed": [],
                                "entries": [{"spellings": list(spellings),
                                             "accepted_by": "supervisor",
                                             "accepted_on": "2026-12-09", "evidence": "a test"}
                                            for spellings in entries]}), encoding="utf-8")
    return read_word_list(path)


def read_safe(reading: dict) -> dict[str, int]:
    """What the reading took for the same word, by kind: windows, and spellings or joined words
    the verse finder sees as the same with no vowel changed."""
    out = Counter()
    for kind, n, text in reading["labels"]:
        if kind == "window":
            out["window"] += n
        elif kind in ("spelling", "joined"):
            pairs = [part.strip().split(" / ") for part in text.replace(", twice", "").split(";")]
            same = all(skeleton(a) == skeleton(b) for a, b in pairs)
            vowel = any(tuple(pair) in VOWEL_CHANGES for pair in pairs)
            out["spelling_joined"] += n if same and not vowel else 0
    return out


def labelled(result) -> list[tuple]:
    return [(p.label, p.settled, p.elevenlabs, p.errors, p.english, p.awaiting)
            for p in result.charged]


class TheStrictCountTests(unittest.TestCase):
    """No scorer allowance: every difference left after the scorer's normalisation is charged.
    The bake-off scorer keeps its allowance, so no bake-off figure moves."""

    NONE = {"published": context({}), "elevenlabs": context({})}

    def test_a_romanisation_the_scorer_accepts_is_charged(self):
        self.assertEqual(version_errors(["Kṛṣṇa"], ["Krishna"]), 0)     # the bake-off's count
        self.assertEqual(strict_errors(["Kṛṣṇa"], ["Krishna"]), 1)
        for both_right in (False, True):
            result = forgive(["Kṛṣṇa"], ["Krishna"], contexts=self.NONE, both_right=both_right,
                             word_list=EMPTY, english=ENGLISH)
            self.assertEqual((result.errors_strict, result.errors, result.forgiven),
                             (1, 1, []))
            self.assertEqual(labelled(result), [("spelling", "krsna", "krishna", 1, None, True)])

    def test_the_strict_count_is_the_scorer_s_with_no_word_marked(self):
        for settled, written in (("Kṛṣṇa is the Supreme", "Krishna is Supreme Lord"),
                                 ("rajo-guṇa, tamo-guṇa,", "raj gun, tamagun,"),
                                 ("", "Gauranga Mahaprabhu."), ("a bona fide", "bonafide")):
            reference = tokens(settled.split())[0]
            tally = score(reference, [False] * len(reference), tokens(written.split())[0])
            self.assertEqual(strict_errors(settled.split(), written.split()),
                             tally["wrong"] + tally["missing"] + tally["inserted"], settled)
            self.assertEqual(tally["near"], 0)

    def test_every_charged_error_is_given_to_one_piece(self):
        result = forgive("rajo-guṇa, tamo-guṇa,".split(), "raj gun, tamagun,".split(),
                         contexts=self.NONE, both_right=False, word_list=EMPTY, english=ENGLISH)
        self.assertEqual(sum(p.errors for p in result.charged + result.forgiven),
                         result.errors_strict)
        self.assertEqual(result.errors_strict, 4)


class TheSorterTests(unittest.TestCase):
    def test_the_vowel_changes_are_not_the_same_spelling(self):
        for a, b in VOWEL_CHANGES:
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_what_the_verse_finder_sees_differently_is_not_the_same_spelling(self):
        for a, b in (("jiveta yavata", "jivetajavata"), ("manava", "manavah"),
                     ("jagat", "jagad")):
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_spellings_a_reader_and_the_verse_finder_agree_on_are_the_same_spelling(self):
        for a, b in (("acaryas", "acharyas"), ("cetana", "chetana"), ("vikacita", "vikachita"),
                     ("jayantakrt", "jayantakrita"), ("bona fide", "bonafide"),
                     ("upata rupayo", "upatarupaya")):
            self.assertTrue(same_spelling(a, b), (a, b))

    def test_an_english_word_for_another_is_not_the_same_spelling(self):
        # `later / latter` is among the 74 errors of the rest (BG 3.37 #0014).
        for a, b in (("later", "latter"), ("beasts", "beast"), ("economics", "economic"),
                     ("intelligence", "intelligences")):
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_a_spelling_is_charged_labelled_and_awaiting_review(self):
        contexts = {"published": context({}), "elevenlabs": context({})}
        for both_right in (True, False):
            result = forgive(["acaryas"], ["acharyas"], contexts=contexts, both_right=both_right,
                             word_list=EMPTY, english=ENGLISH)
            self.assertEqual((result.errors, result.forgiven), (1, []))
            self.assertEqual(labelled(result),
                             [("spelling", "acaryas", "acharyas", 1, None, True)])
            self.assertEqual(result.awaiting_errors, 1)

    def test_the_same_word_written_just_outside_the_stop_is_forgiven_as_a_window(self):
        # ElevenLabs wrote `Krishna prema`, and in the published text `prema` fell after the
        # stop's end.
        contexts = {"published": context({"before": ["of"], "after": ["prema", "is", "the"]}),
                    "elevenlabs": context({"before": ["of"], "after": ["is", "the"]})}
        result = forgive(["Krishna"], ["Krishna", "prema"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual(result.errors_strict, 1)
        self.assertEqual([(p.kind, p.settled, p.elevenlabs, p.errors) for p in result.forgiven],
                         [("window", "", "prema", 1)])
        self.assertEqual((result.charged, result.errors), ([], 0))

    def test_a_near_word_just_outside_the_stop_is_no_window(self):
        # Only the identical word, after the scorer's normalisation: `premah` beside `prema` is
        # charged, a word in one text only.
        contexts = {"published": context({"before": ["of"], "after": ["premah", "is", "the"]}),
                    "elevenlabs": context({"before": ["of"], "after": ["is", "the"]})}
        result = forgive(["Krishna"], ["Krishna", "prema"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual((result.forgiven, result.errors), ([], 1))
        self.assertEqual(labelled(result), [("one-text", "", "prema", 1, None, False)])

    def test_a_window_is_forgiven_only_at_a_both_fine_stop(self):
        contexts = {"published": context({"before": ["of"], "after": ["prema", "is", "the"]}),
                    "elevenlabs": context({"before": ["of"], "after": ["is", "the"]})}
        result = forgive(["Krishna"], ["Krishna", "prema"], contexts=contexts, both_right=False,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual((result.forgiven, result.errors), ([], 1))
        self.assertEqual(labelled(result), [("one-text", "", "prema", 1, None, False)])

    def test_an_article_beside_a_joined_word_is_a_word_in_one_text(self):
        # BG 3.37 #0108: `a bona fide` against `bonafide`. The join awaits review; `a` does not.
        contexts = {"published": context({"before": ["is"], "after": ["teacher"]}),
                    "elevenlabs": context({"before": ["is"], "after": ["teacher"]})}
        result = forgive("a bona fide".split(), ["bonafide"], contexts=contexts,
                         both_right=True, word_list=EMPTY, english=ENGLISH)
        self.assertEqual((result.forgiven, result.errors), ([], 3))
        self.assertEqual(labelled(result),
                         [("one-text", "a", "", 1, None, False),
                          ("joined", "bona fide", "bonafide", 2, None, True)])

    def test_a_different_word_is_charged_and_not_awaiting(self):
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["Krsna"], ["Christ"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual(labelled(result), [("different", "krsna", "christ", 1, None, False)])
        self.assertEqual(result.awaiting_errors, 0)

    def test_a_look_alike_the_verse_finder_sees_differently_is_not_awaiting(self):
        # The scorer accepts `nṛsiṁha / narasimha`-like look-alikes by letters alone; the verse
        # finder must see both as the same before the word list could take the pair.
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["jagat"], ["jagad"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual(labelled(result), [("spelling", "jagat", "jagad", 1, None, False)])

    def test_a_vowel_change_the_verse_finder_sees_as_the_same_is_awaiting(self):
        # The verse finder drops vowels, so the list could take `bija / beja`; a person decides.
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["bija"], ["beja"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual(labelled(result), [("spelling", "bija", "beja", 1, None, True)])

    def test_every_piece_has_a_known_kind_or_label(self):
        self.assertEqual(KINDS, ("listed", "window"))
        self.assertEqual(LABELS, ("spelling", "joined", "english", "different", "one-text"))


class TheEnglishLabelTests(unittest.TestCase):
    """Where a pair looks like one word written two ways and either side holds an ordinary
    English word, it is labelled `english` with the word named: still charged, so a reader can
    judge it fast (Mukul, 9 December 2026)."""

    QUIET = {"before": ["bhagavan", "prabhu"], "after": ["krishna", "prabhu", "bhagavan"]}

    def pair(self, settled: str, elevenlabs: str, english=ENGLISH, both_right=True):
        contexts = {"published": context(self.QUIET), "elevenlabs": context(self.QUIET)}
        return forgive(settled.split(), elevenlabs.split(), contexts=contexts,
                       both_right=both_right, word_list=EMPTY, english=english)

    def window(self, word: str, beside: str, english=ENGLISH):
        # The checked text says `word` at the stop; ElevenLabs wrote nothing there and `beside`
        # just after it.
        contexts = {"published": context(self.QUIET),
                    "elevenlabs": context({"before": self.QUIET["before"],
                                           "after": [beside, "prabhu", "bhagavan"]})}
        return forgive([word], [], contexts=contexts, both_right=True, word_list=EMPTY,
                       english=english)

    def test_without_the_list_the_pairs_below_are_labelled_spelling_or_joined(self):
        for settled, elevenlabs in SPELLING_HELD:
            self.assertEqual([p.label for p in self.pair(settled, elevenlabs, GUARD_OFF).charged],
                             ["spelling"], (settled, elevenlabs))
        for settled, elevenlabs in JOINED_HELD:
            self.assertEqual([p.label for p in self.pair(settled, elevenlabs, GUARD_OFF).charged],
                             ["joined"], (settled, elevenlabs))

    def test_an_english_word_labels_a_spelling_and_names_the_word(self):
        for settled, elevenlabs in SPELLING_HELD + JOINED_HELD:
            with self.subTest(pair=(settled, elevenlabs)):
                result = self.pair(settled, elevenlabs)
                self.assertEqual(result.forgiven, [])
                self.assertEqual([p.label for p in result.charged], ["english"])
                self.assertIn(result.charged[0].english, ENGLISH.words)
                self.assertEqual(result.errors, result.errors_strict)
        self.assertEqual(self.pair("maya", "may").charged[0].english, "may")
        # The words written together name the pair, not the article.
        self.assertEqual(self.pair("a part", "apart").charged[0].english, "apart")

    def test_the_label_is_given_at_every_stop(self):
        self.assertEqual([p.label for p in self.pair("then", "than", both_right=False).charged],
                         ["english"])

    def test_the_label_changes_no_count_and_no_review(self):
        # The English list only names: the same errors are charged and the same pairs await
        # review with it and without it.
        for settled, elevenlabs in SPELLING_HELD + JOINED_HELD + (("cetana", "chetana"),):
            on, off = self.pair(settled, elevenlabs), self.pair(settled, elevenlabs, GUARD_OFF)
            self.assertEqual((on.errors, on.awaiting_errors), (off.errors, off.awaiting_errors))

    def test_a_near_english_word_just_outside_the_stop_is_no_window(self):
        for word, beside in WINDOW_HELD + (("some", "somebody"),):
            with self.subTest(pair=(word, beside)):
                for english in (GUARD_OFF, ENGLISH):
                    result = self.window(word, beside, english)
                    self.assertEqual((result.forgiven, [p.label for p in result.charged]),
                                     ([], ["one-text"]))

    def test_a_join_on_the_edge_of_the_stop_is_labelled_joined_or_english(self):
        # One text joined a word just before the stop to the stop's word.
        contexts = {"published": context({"before": ["go", "some"], "after": []}),
                    "elevenlabs": context({"before": ["go"], "after": []})}
        joined = forgive(["where"], ["somewhere"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=GUARD_OFF)
        self.assertEqual([(p.label, p.errors) for p in joined.charged], [("joined", 1)])
        held = forgive(["where"], ["somewhere"], contexts=contexts, both_right=True,
                       word_list=EMPTY, english=ENGLISH)
        # The words written together name the pair: `some where` is `somewhere`. The pair's own
        # words differ, so the word list could not take it: not awaiting review.
        self.assertEqual([(p.label, p.english, p.awaiting) for p in held.charged],
                         [("english", "somewhere", False)])

    def test_the_label_changes_no_sorting(self):
        # Cc. Adi 4.256-258 #0204: `mad man / madman` is found as one pair, not swallowed by a
        # looser join of all five words.
        result = self.pair("mad man's activities", "madman's activity")
        self.assertEqual(result.forgiven, [])
        self.assertEqual(labelled(result),
                         [("english", "mad man", "madman", 2, "madman", True),
                          ("different", "activities", "activity", 1, None, False)])

    def test_the_same_word_written_just_outside_the_stop_is_still_a_window(self):
        result = self.window("spiritual", "spiritual")
        self.assertEqual([(p.kind, p.settled, p.errors) for p in result.forgiven],
                         [("window", "spiritual", 1)])
        self.assertEqual(result.charged, [])

    def test_pairs_with_no_english_word_keep_their_label(self):
        self.assertEqual([(p.label, p.errors) for p in self.pair("cetana", "chetana").charged],
                         [("spelling", 1)])
        self.assertEqual([(p.label, p.errors) for p in
                          self.pair("tamo guna", "tamagun").charged], [("joined", 2)])
        self.assertEqual([(p.kind, p.elevenlabs) for p in self.window("prema", "prema").forgiven],
                         [("window", "")])
        self.assertTrue(all(p.english is None for p in self.pair("bija", "beja").charged))

    def test_a_charged_piece_carries_its_label_english_word_and_review(self):
        self.assertEqual(self.pair("then", "than").charged[0].as_row(),
                         {"label": "english", "settled": "then", "elevenlabs": "than",
                          "errors": 1, "english": "then", "awaiting": True})
        self.assertEqual(self.pair("bija", "beja").charged[0].as_row(),
                         {"label": "spelling", "settled": "bija", "elevenlabs": "beja",
                          "errors": 1, "english": None, "awaiting": True})
        self.assertEqual(self.window("prema", "prema").forgiven[0].as_row(),
                         {"kind": "window", "settled": "prema", "elevenlabs": "", "errors": 1})

    def test_a_stop_without_an_english_list_is_refused(self):
        contexts = {"published": context({}), "elevenlabs": context({})}
        for both_right in (True, False):
            with self.assertRaisesRegex(ValueError, "English"):
                forgive(["cetana"], ["chetana"], contexts=contexts, both_right=both_right,
                        word_list=EMPTY, english=None)


class TheAllowanceIsGoneTests(unittest.TestCase):
    """What the bake-off scorer's allowance accepted (`Rāma / ram`, `Kṛṣṇa / Krishna`) is
    charged in the review figures like any other difference, and sorted (Mukul, 9 December 2026,
    evening). The scorer itself is not changed."""

    ROMANISED = EnglishWords.of({"ram", "gun", "three", "ray", "man", "sat", "may"},
                                source="the allowance's tests")
    QUIET = {"before": ["bhagavan", "prabhu"], "after": ["krishna", "prabhu", "bhagavan"]}

    def stop(self, settled: list[str], elevenlabs: list[str], *, both_right=False,
             word_list=EMPTY, english=None):
        contexts = {"published": context(self.QUIET), "elevenlabs": context(self.QUIET)}
        return forgive(settled, elevenlabs, contexts=contexts, both_right=both_right,
                       word_list=word_list, english=english or self.ROMANISED)

    def test_an_english_word_the_scorer_accepted_is_charged_and_labelled(self):
        for both_right in (False, True):
            with self.subTest(both_right=both_right):
                self.assertEqual(version_errors(["Rāma"], ["ram"]), 0)
                result = self.stop(["Rāma"], ["ram"], both_right=both_right)
                self.assertEqual((result.errors_strict, result.errors), (1, 1))
                self.assertEqual(labelled(result), [("english", "rama", "ram", 1, "ram", True)])

    def test_each_word_is_one_error(self):
        result = self.stop(["Rāma", "guṇa"], ["ram", "gun"])
        self.assertEqual(result.errors, 2)
        self.assertEqual([(p.settled, p.elevenlabs, p.english) for p in result.charged],
                         [("rama", "ram", "ram"), ("guna", "gun", "gun")])

    def test_a_romanisation_that_is_no_english_word_is_charged_too(self):
        result = self.stop(["Rāma", "Kṛṣṇa"], ["ram", "Krishna"])
        self.assertEqual(result.errors, 2)
        self.assertEqual([(p.label, p.settled) for p in result.charged],
                         [("english", "rama"), ("spelling", "krsna")])

    def test_a_pair_on_the_word_list_is_forgiven_at_every_stop(self):
        # A person accepted it as one word (rule 5): the only forgiveness besides a window.
        listed = word_list_of(("rāma", "ram"), ("kṛṣṇa", "krishna"))
        for both_right in (False, True):
            result = self.stop(["Rāma", "Kṛṣṇa"], ["ram", "Krishna"], word_list=listed,
                               both_right=both_right)
            self.assertEqual((result.errors, result.charged), (0, []))
            self.assertEqual([(p.kind, p.settled, p.elevenlabs) for p in result.forgiven],
                             [("listed", "rama", "ram"), ("listed", "krsna", "krishna")])

    def test_the_real_list_holds_the_english_words_the_scorer_accepted(self):
        # The import's count over the 7 December export accepts these for a word with
        # diacritics: rajo-guṇa / gun twice, tri-tāpas / three, Rāya / ray, māna / man and
        # Rāma / ram in Sanskrit, and śata / sat in Odia (plan 2s).
        english = read_english_words(REAL)
        for word in ("gun", "three", "ray", "man", "ram", "sat"):
            self.assertIn(word, english.words, word)
        self.assertEqual([p.label for p in self.stop(["māna"], ["man"], english=english).charged],
                         ["english"])


class TheEnglishListTests(unittest.TestCase):
    def write(self, words: str, **changes) -> Path:
        folder = Path(tempfile.mkdtemp())
        (folder / "words.txt").write_bytes(words.encode("utf-8"))
        record = {"schema": "english-words/1", "file": "words.txt",
                  "sha256": hashlib.sha256(words.encode("utf-8")).hexdigest(),
                  "source": "https://example.org/list", "licence": "a test licence",
                  "notice": "COPYRIGHT", **changes}
        (folder / "COPYRIGHT").write_text("Copyright a test\n", encoding="utf-8")
        path = folder / "source.json"
        path.write_text(json.dumps({k: v for k, v in record.items() if v is not None}),
                        encoding="utf-8")
        return path

    def test_the_list_names_its_source_licence_and_hash(self):
        listed = read_english_words(self.write("then\nthan\nmaybe\n"))
        self.assertEqual(listed.words, frozenset({"then", "than", "maybe"}))
        manifest = listed.manifest()
        self.assertEqual((manifest["file"], manifest["source"], manifest["licence"],
                          manifest["words"]),
                         ("words.txt", "https://example.org/list", "a test licence", 3))
        self.assertEqual(manifest["sha256"],
                         hashlib.sha256("then\nthan\nmaybe\n".encode()).hexdigest())

    def test_a_side_holds_an_english_word_or_its_words_written_together(self):
        listed = read_english_words(self.write("may\nmaybe\nbonafide\n"))
        self.assertEqual(listed.holds("may be"), "maybe")
        self.assertEqual(listed.holds("bona fide"), "bonafide")
        self.assertEqual(listed.holds("tamo guna"), None)

    def test_each_entry_is_folded_as_the_scorer_folds_a_word(self):
        # SCOWL writes `attaché` and possessives; the scorer reads `attache` and never gives one
        # token for `abbey's`, so that entry can hold nothing and is left out.
        listed = read_english_words(self.write("attaché\nabbey's\nthen\n"))
        self.assertEqual(listed.words, frozenset({"attache", "then"}))
        self.assertEqual(listed.manifest()["words"], 2)

    def test_a_list_that_changed_since_it_was_recorded_is_refused(self):
        path = self.write("then\nthan\n")
        (path.parent / "words.txt").write_text("then\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sha256"):
            read_english_words(path)

    def test_a_list_without_source_licence_or_notice_is_refused(self):
        for missing in ("source", "licence", "notice"):
            with self.assertRaisesRegex(ValueError, missing):
                read_english_words(self.write("then\n", **{missing: None}))

    def test_an_empty_list_is_refused(self):
        with self.assertRaisesRegex(ValueError, "no words"):
            read_english_words(self.write(""))


REAL = REPO / "data/review/english-words/source.json"

# What the real English list labels `english` on the read stops, among the pairs that look like
# one word: {stop id: [(settled, ElevenLabs, errors, English word)]}.
ENGLISH_IN_READINGS = {
    # Held by the guard in tables 0.4: what it would have forgiven but for the English word.
    # (#0215 charged 2 there because the window `sarva` was taken out first; it is no window now,
    # see WINDOW_DIFFERENCES, so the pair accounts for 1.)
    "arrival-address-from-usa#0143": [("jaya", "jay", 1, "jay")],
    "bg-3-37-the-duty-of-a-hu#0465": [("girl friend", "girlfriend", 2, "girlfriend")],
    "bg-3-37-the-duty-of-a-hu#0488": [("moho yam", "mohayam", 2, "yam")],
    "cc-adi-lila-3-19-21-gopi#0712": [("ta", "to", 1, "to")],
    "cc-adi-lila-4-231-233-un#0007": [("post graduate", "postgraduate", 2, "postgraduate")],
    "cc-adi-lila-4-256-258-kr#0167": [("mad man", "madman", 2, "madman")],
    "cc-adi-lila-4-256-258-kr#0204": [("mad man", "madman", 2, "madman")],
    "cc-adi-lila-4-256-258-kr#0228": [("mad man", "madman", 2, "madman")],
    "cc-adi-lila-7-114-why-lo#0215": [("haya", "ha i", 1, "ha")],
    "cc-adi-lila-7-114-why-lo#0239": [("upto", "up to", 2, "up")],
    "cc-adi-lila-9-46-a-true-#0196": [("labe", "lobe", 1, "lobe")],
    "cc-adi-lila-9-46-a-true-#0199": [("dibe", "dive", 1, "dive")],
    "cc-adi-lila-9-46-a-true-#0224": [("any more", "anymore", 2, "more")],
    "cc-adi-lila-9-46-a-true-#0559": [("ho bo", "habo", 2, "hobo")],
    # Accepted by the scorer's allowance, charged back in tables 0.4 (`bajars / bazaars` is at a
    # stop of the rest, sent back).
    "bg-3-37-the-duty-of-a-hu#0229": [("guna", "gun", 1, "gun")],
    "bg-3-37-the-duty-of-a-hu#0320": [("tri", "three", 1, "three")],
    "cc-adi-lila-9-46-a-true-#0216": [("bajars", "bazaars", 1, "bazaars")],
    # Look-alikes tables 0.4 already charged, which its guard did not reach: the label now names
    # an English word wherever a pair looks like one word. Four are at stops the reading kept.
    "bg-3-37-the-duty-of-a-hu#0238": [("alright", "all right", 2, "right")],
    "bg-3-37-the-duty-of-a-hu#0239": [("alright", "all right", 2, "right")],
    "cc-adi-lila-4-256-258-kr#0030": [("jagat guru", "jagadguru", 2, "guru")],
    "cc-adi-lila-4-256-258-kr#0035": [("jagat guru", "jagadguru", 2, "guru")],
    "evening-darshan-about-bh#0005": [("guesthouse", "guest house", 2, "guest")],
    "arrival-class-only-a-dea#0338": [("prapana", "to prapanna", 2, "to")],
    "arrival-class-only-a-dea#0782": [("raja niti", "of rajneeti", 2, "of")],
    "bg-3-37-the-duty-of-a-hu#0014": [("later", "latter", 1, "later")],
    "bg-3-37-the-duty-of-a-hu#0223": [("beasts", "beast", 1, "beasts")],
    "bg-3-37-the-duty-of-a-hu#0255": [("intelligence", "intelligences", 1, "intelligence")],
    "bg-3-37-the-duty-of-a-hu#0440": [("economics", "economic", 1, "economics")],
    "bg-3-37-the-duty-of-a-hu#0526": [("blasphemes", "blasphemies", 1, "blasphemes")],
    "cc-adi-lila-3-19-21-gopi#0419": [("instructions", "instruction", 1, "instructions")],
    "cc-adi-lila-9-46-a-true-#0198": [("laying", "lying", 1, "laying")],
}


class TheRealEnglishListTests(unittest.TestCase):
    """The list the tables read: SCOWL 2020.12.07 at size 35, the smallest of 35, 50 and 60 that
    holds every English word above (plan 2s)."""

    @classmethod
    def setUpClass(cls):
        cls.english = read_english_words(REAL)

    def test_it_holds_every_english_word_of_the_label_s_tests(self):
        self.assertEqual(sorted(ENGLISH.words - self.english.words), [])
        for settled, elevenlabs in SPELLING_HELD + JOINED_HELD + WINDOW_HELD:
            self.assertIsNotNone(self.english.guard(settled.lower(), elevenlabs.lower()),
                                 (settled, elevenlabs))

    def test_which_indic_words_it_holds(self):
        # Mukul asked which: of those named, size 35 holds guru, yoga and jay; karma, mantra,
        # dharma and swami come in at size 50.
        for word in ("guna", "maya", "karma", "raja", "rama", "katha", "veda", "sena", "sanga",
                     "cetana", "chetana", "tamo", "tamagun", "prema", "mantra", "dharma",
                     "krishna", "chaitanya", "vishnu", "acharya", "goswami"):
            self.assertNotIn(word, self.english.words, word)
        for word in ("guru", "yoga", "jay"):
            self.assertIn(word, self.english.words, word)
        for settled, elevenlabs in (("cetana", "chetana"), ("tamo guna", "tamagun"),
                                    ("krsna", "krishna")):
            self.assertIsNone(self.english.guard(settled, elevenlabs))

    def test_it_names_its_source_licence_and_keeps_the_whole_notice(self):
        manifest = self.english.manifest()
        self.assertIn("SCOWL 2020.12.07", manifest["source"])
        self.assertIn("WordNet", manifest["licence"])
        notice = (REAL.parent / "COPYRIGHT").read_text(encoding="utf-8")
        for holder in ("Copyright 2000-2018 by Kevin Atkinson",
                       "WordNet 1.6 Copyright 1997 by Princeton University",
                       "Copyright (c) J Ross Beresford 1993-1999", "Copyright 1993, Geoff Kuenning"):
            self.assertIn(holder, notice)


class TheEnglishLabelOnTheReadingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        english = read_english_words(REAL)
        cls.readings = readings()
        cls.off = {r["id"]: run(r) for r in cls.readings}
        cls.on = {r["id"]: run(r, english=english) for r in cls.readings}

    def test_what_the_english_list_labels_on_the_read_stops(self):
        found = {rid: [(p.settled, p.elevenlabs, p.errors, p.english)
                       for p in result.charged if p.label == "english"]
                 for rid, result in self.on.items()}
        self.assertEqual({rid: pieces for rid, pieces in found.items() if pieces},
                         ENGLISH_IN_READINGS)

    def test_the_label_moves_no_error_and_no_review(self):
        for reading in self.readings:
            off, on = self.off[reading["id"]], self.on[reading["id"]]
            self.assertEqual((on.errors, on.awaiting_errors, on.forgiven),
                             (off.errors, off.awaiting_errors, off.forgiven), reading["id"])
            self.assertEqual([(p.settled, p.elevenlabs, p.errors) for p in on.charged],
                             [(p.settled, p.elevenlabs, p.errors) for p in off.charged])


# Stops the reading kept where what awaits review is not what the reading took for the same
# word: {stop id: (awaiting, the reading's spellings and joined words, why)}.
DIFFERENCES = {
    # The reading took `amsa haite / ansha hoite` as one pair the verse finder does not see as
    # the same; the sorter takes the two words apart, and `haite / hoite` it sees as the same.
    "cc-adi-lila-3-19-21-gopi#0799": (1, 0, "haite / hoite awaits review on its own; amsa / "
                                            "ansha does not"),
    # A join across the stop's edge: ElevenLabs joined `mrga`, just before the stop, to `mada`.
    # Charged and labelled joined, but the pair's own words differ, so the word list could not
    # take it. Fixing the stop edges (rule 6's later step) is what would remove it.
    "cc-adi-lila-4-231-233-un#0280": (0, 1, "mada / mrgamada: joined across the stop's edge"),
}

# Windows the reading found at the stops it kept that are not forgiven now, because only the
# identical word just outside the stop is a window.
# {stop id: (windows forgiven, the reading's windows, why)}.
WINDOW_DIFFERENCES = {
    "arrival-class-only-a-dea#0284": (0, 1, "janasya is found just outside the stop, but taking "
                                            "it out lowers no charge: its block is three checked "
                                            "words against three, and the strict count charges "
                                            "three either way"),
    "bg-3-37-the-duty-of-a-hu#0506": (0, 1, "ElevenLabs's `Ram` just after the stop is not the "
                                            "identical word"),
    "cc-adi-lila-3-19-21-gopi#0540": (2, 4, "nama and prema are windows; the reading also put "
                                            "pracara / prachar's two errors down to the window, "
                                            "and the sorter charges it as a spelling, awaiting "
                                            "review"),
    "cc-adi-lila-7-114-why-lo#0078": (0, 1, "bhasya: in neither text's edge more often than in "
                                            "its own (as in tables 0.4)"),
    "cc-adi-lila-7-114-why-lo#0215": (0, 1, "ElevenLabs wrote `sarvanasha` just after the stop, "
                                            "joined to the next word: not the identical word"),
}


class TheReadingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readings = readings()
        cls.results = {reading["id"]: run(reading) for reading in cls.readings}

    def test_the_fixture_holds_the_191_stops_and_the_56_of_the_rest(self):
        self.assertEqual(len(self.readings), 191)
        rest = [r for r in self.readings if r["rest"]]
        self.assertEqual(Counter(r["language"] for r in rest), {"english": 38, "sanskrit": 18})
        self.assertEqual(sum(n for r in rest for kind, n, _ in r["labels"] if kind in REST), 74)

    def test_every_error_the_strict_count_charges_is_forgiven_or_labelled(self):
        for reading in self.readings:
            result = self.results[reading["id"]]
            settled, written = reading["settled"].split(), reading["elevenlabs"].split()
            # The reading's count is the import's; the strict count adds what the scorer's
            # allowance accepted.
            self.assertEqual(version_errors(settled, written), reading["el_errors"], reading["id"])
            self.assertEqual(result.errors_strict, strict_errors(settled, written))
            self.assertGreaterEqual(result.errors_strict, reading["el_errors"], reading["id"])
            self.assertEqual(sum(p.errors for p in result.forgiven + result.charged),
                             result.errors_strict, reading["id"])
            self.assertTrue(all(p.kind in KINDS for p in result.forgiven))
            self.assertTrue(all(p.label in LABELS for p in result.charged))
            self.assertTrue(all(p.label in LOOK_ALIKE for p in result.charged if p.awaiting))

    def test_the_74_errors_of_the_rest_are_not_forgiven_but_at_one_named_stop(self):
        for reading in self.readings:
            if not reading["rest"]:
                continue
            result, safe = self.results[reading["id"]], read_safe(reading)
            self.assertTrue(all(p.kind == "window" for p in result.forgiven), reading["id"])
            windows = sum(p.errors for p in result.forgiven)
            if reading["id"] in REST_DIFFERENCES:
                self.assertEqual((windows, safe["window"]),
                                 (REST_DIFFERENCES[reading["id"]][0], 0), reading["id"])
            else:
                self.assertLessEqual(windows, safe["window"], reading["id"])
            for kind, _, text in reading["labels"]:
                if kind in ("form", "different"):
                    for pair in text.split(";"):
                        a, b = pair.strip().split(" / ")
                        self.assertFalse(same_spelling(a, b), (reading["id"], a, b))

    def test_what_the_reading_took_for_one_word_awaits_review(self):
        for reading in self.readings:
            if reading["rest"]:
                continue
            result = self.results[reading["id"]]
            mine = sum(p.errors for p in result.charged if p.awaiting)
            theirs = read_safe(reading)["spelling_joined"]
            expected = DIFFERENCES.get(reading["id"])
            if expected is None:
                self.assertGreaterEqual(mine, theirs, (reading["id"], result))
            else:
                self.assertEqual((mine, theirs), expected[:2], reading["id"])

    def test_the_windows_at_the_stops_the_reading_kept(self):
        for reading in self.readings:
            if reading["rest"]:
                continue
            mine = sum(p.errors for p in self.results[reading["id"]].forgiven)
            theirs = read_safe(reading)["window"]
            expected = WINDOW_DIFFERENCES.get(reading["id"])
            if expected is None:
                self.assertEqual(mine, theirs, reading["id"])
            else:
                self.assertEqual((mine, theirs), expected[:2], reading["id"])

    def test_the_totals_at_the_stops_the_reading_kept(self):
        # The reading's count is the import's: English 105, Sanskrit 89, Bengali 5 errors. With no
        # scorer allowance the strict count is 105, 138 and 7. Windows forgive the reading's 8,
        # 44 and 3 less the named differences: 7, 39 and 3. Of what stays charged, 83, 78 and 2
        # errors await review; the rest is vowel changes and other look-alikes the verse finder
        # sees differently, different words and words in one text only.
        totals = {key: Counter() for key in ("import", "strict", "window", "awaiting",
                                             "charged")}
        for reading in self.readings:
            if reading["rest"]:
                continue
            result, language = self.results[reading["id"]], reading["language"]
            totals["import"][language] += reading["el_errors"]
            totals["strict"][language] += result.errors_strict
            totals["window"][language] += result.forgiven_errors
            totals["awaiting"][language] += result.awaiting_errors
            totals["charged"][language] += result.errors
        self.assertEqual(totals["import"], {"english": 105, "sanskrit": 89, "bengali": 5})
        self.assertEqual(totals["strict"], {"english": 105, "sanskrit": 138, "bengali": 7})
        self.assertEqual(totals["window"], {"english": 8 - 1, "sanskrit": 44 - 5, "bengali": 3})
        self.assertEqual(totals["awaiting"], {"english": 83, "sanskrit": 78, "bengali": 2})
        self.assertEqual(totals["charged"], {"english": 98, "sanskrit": 99, "bengali": 4})
        lost = sum(theirs - mine for mine, theirs, _ in WINDOW_DIFFERENCES.values())
        self.assertEqual(lost, 6)

    def test_every_named_difference_is_a_stop_of_its_kind(self):
        kept = {reading["id"] for reading in self.readings if not reading["rest"]}
        rest = {reading["id"] for reading in self.readings if reading["rest"]}
        self.assertLessEqual(set(DIFFERENCES) | set(WINDOW_DIFFERENCES), kept)
        self.assertLessEqual(set(REST_DIFFERENCES), rest)


# Stops of the rest where a window is forgiven that the reading charged:
# {stop id: (windows forgiven, why)}. Every stop of the rest goes back to its reviewer (rule 7),
# so these move no figure; they are kept here so the windows' reach stays visible.
REST_DIFFERENCES = {
    # ElevenLabs wrote `krupa, the mercy is ahetuki`; the published text has `The mercy` two
    # words after the stop. The window takes them for words written just outside it; the reading
    # took them for ElevenLabs's own words.
    "arrival-address-from-usa#0065": (2, "the mercy: in the published text just after the stop"),
}


class TheWordListTests(unittest.TestCase):
    def write(self, document: dict) -> Path:
        folder = Path(tempfile.mkdtemp())
        path = folder / "forgiven-words.json"
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def entry(self, *spellings: str, **changes) -> dict:
        return {"spellings": list(spellings), "accepted_by": "supervisor", "accepted_on": "2026-12-09",
                "evidence": "a test", **changes}

    def test_the_empty_list_forgives_nothing_and_names_its_version(self):
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                            "entries": [], "removed": []}))
        self.assertEqual((listed.version, listed.entries), (1, ()))
        self.assertEqual(listed.manifest()["entries"], 0)
        self.assertEqual(listed.manifest()["version"], 1)
        self.assertFalse(listed.accepts("caitanya", "chaitanya"))

    def test_an_entry_is_forgiven_at_any_stop_and_labelled_listed(self):
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 2,
                                            "entries": [self.entry("caitanya", "chaitanya")],
                                            "removed": []}))
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["Caitanya"], ["Chaitanya"], contexts=contexts, both_right=False,
                         word_list=listed, english=ENGLISH)
        self.assertEqual([(p.kind, p.settled, p.elevenlabs, p.errors) for p in result.forgiven],
                         [("listed", "caitanya", "chaitanya", 1)])

    def test_an_entry_the_verse_finder_sees_as_two_words_is_refused(self):
        with self.assertRaisesRegex(ValueError, "verse finder"):
            read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                       "entries": [self.entry("jagat", "jagad")],
                                       "removed": []}))

    def test_an_entry_without_who_when_and_evidence_is_refused(self):
        for missing in ("accepted_by", "accepted_on", "evidence"):
            entry = self.entry("cetana", "chetana")
            del entry[missing]
            with self.assertRaisesRegex(ValueError, missing):
                read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                           "entries": [entry], "removed": []}))

    def test_a_list_without_a_version_is_refused(self):
        with self.assertRaisesRegex(ValueError, "version"):
            read_word_list(self.write({"schema": "forgiven-words/1", "entries": [],
                                       "removed": []}))

    def test_an_english_word_in_an_entry_gives_a_warning_and_the_entry_stays(self):
        # A person accepted it, so the list takes it; the warning goes into the manifest.
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                            "entries": [self.entry("rama", "ram"),
                                                        self.entry("cetana", "chetana")],
                                            "removed": []}),
                                english=EnglishWords.of({"ram"}, source="a test"))
        self.assertTrue(listed.accepts("rama", "ram"))
        self.assertEqual(len(listed.warnings), 1)
        self.assertIn("ram", listed.warnings[0])
        self.assertEqual(listed.manifest()["warnings"], list(listed.warnings))

    def test_without_the_english_list_no_warning_is_looked_for_and_the_manifest_says_so(self):
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                            "entries": [self.entry("rama", "ram")],
                                            "removed": []}))
        self.assertEqual(listed.warnings, ())
        self.assertFalse(listed.manifest()["english_checked"])

    def test_a_word_in_only_one_lecture_may_be_accepted(self):
        # Rule 5's condition 3 (the word appears in at least 2 of the 100 published lectures) is
        # dropped: a person reviews every pair (Mukul, 9 December 2026, evening). The loader
        # never needs the published lectures.
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                            "entries": [self.entry("vikacita", "vikachita")],
                                            "removed": []}))
        self.assertTrue(listed.accepts("vikacita", "vikachita"))

    # A person's other two answers in a review round (Mukul, 10 December 2026): "different
    # word" and "wait for more lectures". Both are decisions about one pair, kept beside the
    # entries with who decided, when, and the evidence.

    def decision(self, *spellings: str, **changes) -> dict:
        return {"spellings": list(spellings), "decided_by": "supervisor",
                "decided_on": "2026-12-10", "evidence": "a test", **changes}

    def cari(self, word_list) -> Piece:
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["cari"], ["chari"], contexts=contexts, both_right=False,
                         word_list=word_list, english=ENGLISH)
        self.assertEqual((result.errors, result.forgiven), (1, []))
        [piece] = result.charged
        self.assertEqual((piece.label, piece.settled, piece.elevenlabs), ("spelling", "cari", "chari"))
        return piece

    def test_without_a_decision_a_look_alike_pair_awaits_review(self):
        listed = read_word_list(self.write({"schema": "forgiven-words/2", "version": 1,
                                            "entries": [], "removed": []}))
        self.assertTrue(self.cari(listed).awaiting)

    def test_a_pair_decided_different_stays_charged_and_awaits_no_review(self):
        # The list can never take it, so what it charges is not part of "the most a review could
        # still forgive", and the next round does not ask it again.
        listed = read_word_list(self.write({
            "schema": "forgiven-words/2", "version": 1, "entries": [], "removed": [],
            "different": [self.decision("chari", "cari")]}))
        self.assertTrue(listed.decided_different("cari", "chari"))
        self.assertFalse(self.cari(listed).awaiting)
        self.assertEqual(listed.manifest()["different"], 1)

    def test_a_held_pair_still_awaits_review_and_is_named_with_its_condition(self):
        listed = read_word_list(self.write({
            "schema": "forgiven-words/2", "version": 1, "entries": [], "removed": [],
            "held": [self.decision("cari", "chari", until="10 more lectures reviewed")]}))
        self.assertTrue(self.cari(listed).awaiting)
        self.assertEqual(listed.held_pairs(), {("cari", "chari"): "10 more lectures reviewed"})
        self.assertEqual(listed.manifest()["held"], 1)

    def test_a_decision_without_who_when_evidence_or_condition_is_refused(self):
        for where, missing in (("different", "decided_by"), ("different", "decided_on"),
                               ("different", "evidence"), ("held", "decided_by"),
                               ("held", "until")):
            decision = self.decision("cari", "chari", until="10 more lectures reviewed")
            del decision[missing]
            with self.assertRaisesRegex(ValueError, missing):
                read_word_list(self.write({"schema": "forgiven-words/2", "version": 1,
                                           "entries": [], "removed": [], where: [decision]}))

    def test_a_decision_must_name_two_spellings(self):
        with self.assertRaisesRegex(ValueError, "two spellings"):
            read_word_list(self.write({"schema": "forgiven-words/2", "version": 1,
                                       "entries": [], "removed": [],
                                       "different": [self.decision("Cari", "cari")]}))

    def test_a_pair_decided_twice_is_refused(self):
        accepted, different, held = (
            ("entries", self.entry("cari", "chari")), ("different", self.decision("cari", "chari")),
            ("held", self.decision("chari", "cari", until="10 more lectures reviewed")))
        for (one, a), (two, b) in ((accepted, different), (accepted, held), (different, held)):
            with self.assertRaisesRegex(ValueError, "decided twice"):
                read_word_list(self.write({"schema": "forgiven-words/2", "version": 1,
                                           "removed": [], "entries": [], one: [a], two: [b]}))

    def test_a_first_version_list_cannot_hold_decisions(self):
        # Code that knew only entries would read such a list and ignore the decisions silently.
        listed = read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                            "entries": [], "removed": []}))
        self.assertEqual((listed.manifest()["different"], listed.manifest()["held"]), (0, 0))
        with self.assertRaisesRegex(ValueError, "forgiven-words/2"):
            read_word_list(self.write({"schema": "forgiven-words/1", "version": 1,
                                       "entries": [], "removed": [],
                                       "different": [self.decision("cari", "chari")]}))

    def test_the_real_list_holds_review_rounds_1_and_2(self):
        # Mukul, review rounds 1 and 2 of the pairs awaiting review, 9-10 December 2026: round 1
        # 36 pairs the same word, 5 different, 9 held until 10 more lectures are reviewed; round 2
        # 27 the same, 2 different, 21 held.
        listed = read_word_list(REPO / "data/review/forgiven-words.json",
                                english=read_english_words(REAL))
        self.assertEqual(listed.version, 4)
        self.assertEqual(len(listed.entries), 36 + 27)
        self.assertEqual({entry.accepted_by for entry in listed.entries}, {"steward"})
        self.assertEqual((listed.manifest()["different"], listed.manifest()["held"]),
                         (5 + 2, 9 + 21))
        # Round 1.
        self.assertTrue(listed.accepts("krsna", "krishna"))
        self.assertTrue(listed.accepts("caitanyacandraya namas te", "chaitanya chandrayo namaste"))
        self.assertEqual(len(listed.warnings), 2)
        self.assertTrue(any("alright / all right" in w for w in listed.warnings))
        self.assertTrue(any("mad man / madman" in w for w in listed.warnings))
        self.assertTrue(listed.decided_different("it is", "this"))
        self.assertFalse(listed.accepts("ba he", "bahe"))
        self.assertIn(("ba he", "bahe"), listed.held_pairs())
        # Round 2, and guna / gun as he ruled it in chat on 9 December.
        self.assertTrue(listed.accepts("kaviraj", "kaviraja"))
        self.assertTrue(listed.decided_different("guna", "gun"))
        self.assertFalse(listed.accepts("rajo", "raja"))
        self.assertIn(("rajo", "raja"), listed.held_pairs())
        about = json.loads((REPO / "data/review/forgiven-words.json")
                           .read_text(encoding="utf-8"))["about"]
        self.assertNotIn("2 of the 100", about)

if __name__ == "__main__":
    unittest.main()
