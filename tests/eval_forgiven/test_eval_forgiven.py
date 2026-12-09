"""What the review figures forgive at a "both fine" stop, tried on the 191 stops that were read.

Plan of 29 November 2026, section 2l, "9 December 2026: 'both are right' decided". The rule is
built from the page's readings (`tests/fixtures/both_fine_readings.json`, from
`research/docs/evaluation/both-are-right-2026-12-09.md`): it must recognise them, and must
forgive none of the 74 errors in "the rest" (rule 7).

Where the rule and the reading disagree on a stop the reading kept, the stop is named in
`DIFFERENCES` with the reason, so the disagreement stays visible instead of being averaged away.
"""

import hashlib
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from scripts.eval_forgiven import (EMPTY, KINDS, SORTS, EnglishWords, context, forgive,
                                   read_english_words, read_word_list, same_spelling)
from scripts.review_import import version_errors
from scripts.verse_match import skeleton

REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "tests/fixtures/both_fine_readings.json"
REST = ("one-text", "form", "different")
VOWEL_CHANGES = (("bija", "beja"), ("mumuksu", "mumukhyo"), ("nare", "nari"), ("kripa", "krupa"),
                 ("ahaituki", "ahetuki"))

# Stops the reading kept where the rule forgives a different number of errors:
# {stop id: (the rule forgives, the reading forgave, why)}.
DIFFERENCES = {
    # A doubled consonant. The rule cannot tell `alright / all right` or `kroddha / krodha` from
    # `later / latter`, an English word for another, which is one of the 74 errors in the rest.
    # `alright / all right` is one of the six pairs proposed for the word list (rule 4).
    "bg-3-37-the-duty-of-a-hu#0238": (0, 2, "alright / all right: a doubled consonant"),
    "bg-3-37-the-duty-of-a-hu#0239": (0, 2, "alright / all right: a doubled consonant"),
    "bg-3-37-the-duty-of-a-hu#0498": (0, 1, "kroddha / krodha: a doubled consonant"),
    "evening-darshan-about-bh#0405": (0, 1, "samvit / samvitta: a doubled consonant"),
    # The reading took `amsa haite / ansha hoite` as one pair the verse finder does not see as
    # the same; the rule takes the two words apart and forgives `haite / hoite`, which it does.
    "cc-adi-lila-3-19-21-gopi#0799": (1, 0, "haite / hoite forgiven on its own; amsa / ansha "
                                            "stays charged"),
    # The reading heard `bhasya` as written just outside the stop; the rule finds it in neither
    # text's edge more often than in its own, so it stays charged and listed.
    "cc-adi-lila-7-114-why-lo#0078": (0, 1, "bhasya: not found just outside the stop"),
}

# Stops of the rest where the rule forgives words the reading charged:
# {stop id: (windows the rule forgives, why)}. Every stop of the rest goes back to its reviewer
# (rule 7), so these move no figure; they are kept here so the rule's reach stays visible.
REST_DIFFERENCES = {
    # ElevenLabs wrote `krupa, the mercy is ahetuki`; the published text has `The mercy` two
    # words after the stop. The rule takes them for words written just outside it; the reading
    # took them for ElevenLabs's own words.
    "arrival-address-from-usa#0065": (2, "the mercy: in the published text just after the stop"),
}


# The rule alone, with no English word to hold a pair: how the readings were judged.
GUARD_OFF = EnglishWords.of((), source="none: the rule alone, as the reading judged it")

# Pairs the rule takes for one word that are two ordinary English words, or an English word and
# a Sanskrit look-alike (Mukul, 9 December 2026). None is in the 7 December export.
SPELLING_HELD = (("then", "than"), ("and", "end"), ("on", "an"), ("some", "same"),
                 ("were", "war"), ("for", "far"), ("get", "got"), ("around", "round"),
                 ("again", "gain"), ("away", "way"), ("ago", "go"),
                 ("maya", "may"), ("Veda", "bed"), ("sena", "son"), ("sanga", "sang"))
JOINED_HELD = (("may be", "maybe"), ("a part", "apart"), ("every day", "everyday"),
               ("any way", "anyway"), ("in to", "into"), ("on to", "onto"),
               ("a while", "awhile"))
WINDOW_HELD = (("there", "their"), ("then", "than"), ("were", "where"), ("quiet", "quite"),
               ("these", "those"), ("though", "through"), ("lose", "loose"))
# The guard's own tests use these words as the English list; the real list is tried on the
# readings below.
ENGLISH = EnglishWords.of(
    ({word for pairs in (SPELLING_HELD, JOINED_HELD, WINDOW_HELD) for pair in pairs
      for side in pair for word in side.lower().split()}
     | {"apart", "maybe", "everyday", "anyway", "into", "onto", "awhile", "spiritual", "some",
        "somebody", "where", "somewhere", "mad", "man", "madman"})
    - {"maya", "veda", "sena", "sanga"},
    source="the guard's tests")


def readings() -> list[dict]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["readings"]


def run(reading: dict, word_list=EMPTY, english=None):
    """The rule on one reading. Without `english` the guard is off, so the rule is judged as the
    reading judged it; `TheGuardOnTheReadingsTests` adds the English word list."""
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
    """What the reading forgives under rules 2 and 6, by kind."""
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


class TheRuleTests(unittest.TestCase):
    def test_the_vowel_changes_are_not_forgiven(self):
        for a, b in VOWEL_CHANGES:
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_what_the_verse_finder_sees_differently_is_not_forgiven(self):
        for a, b in (("jiveta yavata", "jivetajavata"), ("manava", "manavah"),
                     ("jagat", "jagad")):
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_spellings_a_reader_and_the_verse_finder_agree_on_are_forgiven(self):
        for a, b in (("acaryas", "acharyas"), ("cetana", "chetana"), ("vikacita", "vikachita"),
                     ("jayantakrt", "jayantakrita"), ("bona fide", "bonafide"),
                     ("upata rupayo", "upatarupaya")):
            self.assertTrue(same_spelling(a, b), (a, b))

    def test_an_english_word_for_another_is_not_forgiven(self):
        # `later / latter` is among the 74 errors of the rest (BG 3.37 #0014).
        for a, b in (("later", "latter"), ("beasts", "beast"), ("economics", "economic"),
                     ("intelligence", "intelligences")):
            self.assertFalse(same_spelling(a, b), (a, b))

    def test_a_word_written_just_outside_the_stop_is_forgiven_as_a_window(self):
        # ElevenLabs wrote `Krishna prema`, and in the published text `prema` fell after the
        # stop's end.
        contexts = {"published": context({"before": ["of"], "after": ["prema", "is", "the"]}),
                    "elevenlabs": context({"before": ["of"], "after": ["is", "the"]})}
        result = forgive(["Krishna"], ["Krishna", "prema"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual(result.errors_import, 1)
        self.assertEqual([(p.kind, p.settled, p.elevenlabs, p.errors) for p in result.forgiven],
                         [("window", "", "prema", 1)])
        self.assertEqual(result.not_recognised, [])

    def test_an_article_beside_a_joined_word_stays_charged(self):
        # BG 3.37 #0108: `a bona fide` against `bonafide`. The join is forgiven; `a` is not.
        contexts = {"published": context({"before": ["is"], "after": ["teacher"]}),
                    "elevenlabs": context({"before": ["is"], "after": ["teacher"]})}
        result = forgive("a bona fide".split(), ["bonafide"], contexts=contexts,
                         both_right=True, word_list=EMPTY, english=ENGLISH)
        self.assertEqual([(p.kind, p.settled, p.elevenlabs, p.errors) for p in result.forgiven],
                         [("joined", "bona fide", "bonafide", 2)])
        self.assertEqual([(p.sort, p.settled, p.elevenlabs, p.errors)
                          for p in result.not_recognised], [("one-text", "a", "", 1)])

    def test_away_from_a_both_fine_stop_nothing_is_forgiven_without_the_list(self):
        contexts = {"published": context({}), "elevenlabs": context({})}
        result = forgive(["acaryas"], ["acharyas"], contexts=contexts, both_right=False,
                         word_list=EMPTY, english=ENGLISH)
        self.assertEqual((result.errors_import, result.forgiven, result.not_recognised),
                         (1, [], []))


class TheGuardTests(unittest.TestCase):
    """Where the rule takes two different spellings for one word, an ordinary English word on
    either side holds the pair: it stays charged, listed as not recognised and marked `held`
    with the English word, for a reader to judge (Mukul, 9 December 2026)."""

    QUIET = {"before": ["bhagavan", "prabhu"], "after": ["krishna", "prabhu", "bhagavan"]}

    def pair(self, settled: str, elevenlabs: str, english=ENGLISH):
        contexts = {"published": context(self.QUIET), "elevenlabs": context(self.QUIET)}
        return forgive(settled.split(), elevenlabs.split(), contexts=contexts, both_right=True,
                       word_list=EMPTY, english=english)

    def window(self, word: str, beside: str, english=ENGLISH):
        # The checked text says `word` at the stop; ElevenLabs wrote nothing there and `beside`
        # just after it.
        contexts = {"published": context(self.QUIET),
                    "elevenlabs": context({"before": self.QUIET["before"],
                                           "after": [beside, "prabhu", "bhagavan"]})}
        return forgive([word], [], contexts=contexts, both_right=True, word_list=EMPTY,
                       english=english)

    def assertHeld(self, result, sort: str):
        self.assertEqual(result.forgiven, [])
        self.assertEqual(sum(p.errors for p in result.not_recognised), result.errors_import)
        self.assertTrue(result.not_recognised)
        for piece in result.not_recognised:
            self.assertEqual(piece.sort, sort)
            self.assertIsNotNone(piece.held)
            self.assertIn(piece.held, ENGLISH.words)
            self.assertEqual(piece.as_row()["held"], piece.held)

    def test_without_the_guard_the_rule_forgives_every_pair_below(self):
        for settled, elevenlabs in SPELLING_HELD:
            self.assertEqual([p.kind for p in self.pair(settled, elevenlabs, GUARD_OFF).forgiven],
                             ["spelling"], (settled, elevenlabs))
        for settled, elevenlabs in JOINED_HELD:
            self.assertEqual([p.kind for p in self.pair(settled, elevenlabs, GUARD_OFF).forgiven],
                             ["joined"], (settled, elevenlabs))
        for word, beside in WINDOW_HELD:
            self.assertEqual([p.kind for p in self.window(word, beside, GUARD_OFF).forgiven],
                             ["window"], (word, beside))

    def test_an_english_word_holds_a_spelling(self):
        for settled, elevenlabs in SPELLING_HELD:
            with self.subTest(pair=(settled, elevenlabs)):
                self.assertHeld(self.pair(settled, elevenlabs), "spelling")
        self.assertEqual(self.pair("maya", "may").not_recognised[0].held, "may")

    def test_the_scorer_already_accepts_two_look_alikes_written_with_diacritics(self):
        # The bake-off scorer forgives a romanisation a reader accepts when the checked word
        # carries diacritics, so `māyā / may` and `saṅga / sang` charge nothing and never reach
        # the rule. The scorer is not changed here (rule 4); written plainly, they are held.
        for marked, english in (("māyā", "may"), ("saṅga", "sang")):
            self.assertEqual(version_errors([marked], [english]), 0, marked)
            self.assertTrue(same_spelling(marked, english), marked)
        self.assertEqual(version_errors(["Veda"], ["bed"]), 1)

    def test_an_english_word_holds_words_joined_or_split(self):
        for settled, elevenlabs in JOINED_HELD:
            with self.subTest(pair=(settled, elevenlabs)):
                self.assertHeld(self.pair(settled, elevenlabs), "joined")
        # The words written together name the pair, not the article.
        self.assertEqual(self.pair("a part", "apart").not_recognised[0].held, "apart")

    def test_an_english_word_holds_a_word_near_one_just_outside_the_stop(self):
        for word, beside in WINDOW_HELD:
            with self.subTest(pair=(word, beside)):
                self.assertHeld(self.window(word, beside), "one-text")

    def test_an_english_word_holds_a_join_on_the_edge_of_the_stop(self):
        # The other text joined the stop's word to the word just outside it.
        self.assertEqual([p.kind for p in self.window("some", "somebody", GUARD_OFF).forgiven],
                         ["window"])
        self.assertHeld(self.window("some", "somebody"), "one-text")
        # One text joined a word just before the stop to the stop's word.
        contexts = {"published": context({"before": ["go", "some"], "after": []}),
                    "elevenlabs": context({"before": ["go"], "after": []})}
        joined = forgive(["where"], ["somewhere"], contexts=contexts, both_right=True,
                         word_list=EMPTY, english=GUARD_OFF)
        self.assertEqual([p.kind for p in joined.forgiven], ["joined"])
        held = forgive(["where"], ["somewhere"], contexts=contexts, both_right=True,
                       word_list=EMPTY, english=ENGLISH)
        self.assertHeld(held, "joined")

    def test_the_guard_changes_no_sorting_so_a_held_pair_keeps_its_mark(self):
        # Cc. Adi 4.256-258 #0204. The rule forgives `mad man / madman` and charges `activities /
        # activity`. Held, the pair must still be found as held, not swallowed by a looser join
        # of all five words that nobody would forgive.
        result = self.pair("mad man's activities", "madman's activity")
        self.assertEqual(result.forgiven, [])
        self.assertEqual([(p.sort, p.settled, p.elevenlabs, p.errors, p.held)
                          for p in result.not_recognised],
                         [("joined", "mad man", "madman", 2, "madman"),
                          ("different", "activities", "activity", 1, None)])

    def test_the_same_word_written_just_outside_the_stop_is_still_a_window(self):
        result = self.window("spiritual", "spiritual")
        self.assertEqual([(p.kind, p.settled, p.errors) for p in result.forgiven],
                         [("window", "spiritual", 1)])
        self.assertEqual(result.not_recognised, [])

    def test_pairs_with_no_english_word_stay_forgiven(self):
        self.assertEqual([(p.kind, p.errors) for p in self.pair("cetana", "chetana").forgiven],
                         [("spelling", 1)])
        self.assertEqual([(p.kind, p.errors) for p in
                          self.pair("tamo guna", "tamagun").forgiven], [("joined", 2)])
        self.assertEqual([(p.kind, p.elevenlabs) for p in self.window("prema", "prema").forgiven],
                         [("window", "")])
        self.assertTrue(all(p.held is None for p in self.pair("bija", "beja").not_recognised))

    def test_a_held_pair_is_marked_and_an_unheld_one_is_not(self):
        held = self.pair("then", "than").not_recognised[0].as_row()
        self.assertEqual(held, {"sort": "spelling", "settled": "then", "elevenlabs": "than",
                                "errors": 1, "held": "then"})
        plain = self.pair("bija", "beja").not_recognised[0].as_row()
        self.assertIsNone(plain["held"])
        self.assertNotIn("held", self.pair("cetana", "chetana").forgiven[0].as_row())

    def test_a_stop_without_an_english_list_is_refused(self):
        # At every stop now: the guard also charges back what the scorer's allowance accepts
        # (`TheScorersAllowanceTests`), so no stop can be counted without the list.
        contexts = {"published": context({}), "elevenlabs": context({})}
        for both_right in (True, False):
            with self.assertRaisesRegex(ValueError, "English"):
                forgive(["cetana"], ["chetana"], contexts=contexts, both_right=both_right,
                        word_list=EMPTY, english=None)


class TheScorersAllowanceTests(unittest.TestCase):
    """The bake-off scorer accepts a romanisation a reader would recognise when the checked word
    carries diacritics, so `Rāma / ram` charges nothing and never reaches the rule. Where the word
    ElevenLabs wrote is an ordinary English word, the review figures charge it back, at every
    stop, listed as not recognised with the sort `romanisation` and held by the English word
    (Mukul, 9 December 2026). The scorer itself is not changed, so no bake-off figure moves."""

    ROMANISED = EnglishWords.of({"ram", "gun", "three", "ray", "man", "sat", "may"},
                                source="the allowance's tests")
    QUIET = {"before": ["bhagavan", "prabhu"], "after": ["krishna", "prabhu", "bhagavan"]}

    def stop(self, settled: list[str], elevenlabs: list[str], *, both_right=False,
             word_list=EMPTY, english=None):
        contexts = {"published": context(self.QUIET), "elevenlabs": context(self.QUIET)}
        return forgive(settled, elevenlabs, contexts=contexts, both_right=both_right,
                       word_list=word_list, english=english or self.ROMANISED)

    def test_an_english_word_the_scorer_accepts_is_charged_back_at_every_stop(self):
        for both_right in (False, True):
            with self.subTest(both_right=both_right):
                result = self.stop(["Rāma"], ["ram"], both_right=both_right)
                self.assertEqual(result.errors_import, 0)
                self.assertEqual((result.errors, result.charged_back), (1, 1))
                self.assertEqual(result.forgiven, [])
                self.assertEqual([p.as_row() for p in result.not_recognised],
                                 [{"sort": "romanisation", "settled": "rama", "elevenlabs": "ram",
                                   "errors": 1, "held": "ram"}])

    def test_each_word_charged_back_is_one_error(self):
        result = self.stop(["Rāma", "guṇa"], ["ram", "gun"])
        self.assertEqual((result.errors_import, result.errors, result.charged_back), (0, 2, 2))
        self.assertEqual([(p.settled, p.elevenlabs, p.held) for p in result.not_recognised],
                         [("rama", "ram", "ram"), ("guna", "gun", "gun")])
        # A word split by a hyphen is two tokens; only the English one is charged back.
        result = self.stop(["tri-tāpa"], ["three", "tapa"])
        self.assertEqual((result.errors, result.charged_back), (1, 1))
        self.assertEqual(result.not_recognised[0].held, "three")

    def test_a_romanisation_that_is_no_english_word_stays_accepted(self):
        result = self.stop(["Rāma", "Kṛṣṇa"], ["ram", "Krishna"])
        self.assertEqual((result.errors_import, result.errors, result.charged_back), (0, 1, 1))
        self.assertEqual([p.settled for p in result.not_recognised], ["rama"])
        self.assertEqual(self.stop(["Kṛṣṇa"], ["Krishna"]).errors, 0)

    def test_the_rule_forgives_beside_a_word_charged_back(self):
        # The import charges `cetana / chetana` 1, the rule forgives it, and `Rāma / ram` is
        # charged back: what the figure charges is the import's count, less what was forgiven,
        # plus what was charged back.
        result = self.stop(["Rāma", "cetana"], ["ram", "chetana"], both_right=True)
        self.assertEqual(result.errors_import, 1)
        self.assertEqual([(p.kind, p.errors) for p in result.forgiven], [("spelling", 1)])
        self.assertEqual((result.charged_back, result.errors), (1, 1))
        self.assertEqual([p.sort for p in result.not_recognised], ["romanisation"])

    def test_a_pair_on_the_word_list_is_not_charged_back(self):
        # A person accepted it as one word (rule 5), and the list forgives at every stop.
        listed = word_list_of(("rāma", "ram"))
        result = self.stop(["Rāma"], ["ram"], word_list=listed)
        self.assertEqual((result.errors, result.charged_back, result.not_recognised), (0, 0, []))

    def test_the_real_list_holds_the_english_words_the_scorer_accepted(self):
        # The import's count over the 7 December export accepts these for a word with
        # diacritics: rajo-guṇa / gun twice, tri-tāpas / three, Rāya / ray, māna / man and
        # Rāma / ram in Sanskrit, and śata / sat in Odia (plan 2s).
        english = read_english_words(REAL)
        for word in ("gun", "three", "ray", "man", "ram", "sat"):
            self.assertIn(word, english.words, word)
        self.assertEqual(self.stop(["māna"], ["man"], english=english).charged_back, 1)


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

# What the real English list holds on the read stops: {stop id: [(sort, settled, ElevenLabs,
# errors, English word)]}. Each was forgiven with the guard off. #0204 is in the rest.
HELD_IN_READINGS = {
    "arrival-address-from-usa#0143": [("spelling", "jaya", "jay", 1, "jay")],
    "bg-3-37-the-duty-of-a-hu#0465": [("joined", "girl friend", "girlfriend", 2, "girlfriend")],
    "bg-3-37-the-duty-of-a-hu#0488": [("joined", "moho yam", "mohayam", 2, "yam")],
    "bg-3-37-the-duty-of-a-hu#0506": [("one-text", "rama", "", 1, "ram")],
    "cc-adi-lila-3-19-21-gopi#0712": [("spelling", "ta", "to", 1, "to")],
    "cc-adi-lila-4-231-233-un#0007": [("joined", "post graduate", "postgraduate", 2,
                                       "postgraduate")],
    "cc-adi-lila-4-256-258-kr#0167": [("joined", "mad man", "madman", 2, "madman")],
    "cc-adi-lila-4-256-258-kr#0204": [("joined", "mad man", "madman", 2, "madman")],
    "cc-adi-lila-4-256-258-kr#0228": [("joined", "mad man", "madman", 2, "madman")],
    "cc-adi-lila-7-114-why-lo#0215": [("joined", "haya", "ha i", 2, "ha")],
    "cc-adi-lila-7-114-why-lo#0239": [("joined", "upto", "up to", 2, "up")],
    "cc-adi-lila-9-46-a-true-#0196": [("spelling", "labe", "lobe", 1, "lobe")],
    "cc-adi-lila-9-46-a-true-#0199": [("spelling", "dibe", "dive", 1, "dive")],
    "cc-adi-lila-9-46-a-true-#0224": [("joined", "any more", "anymore", 2, "more")],
    "cc-adi-lila-9-46-a-true-#0559": [("joined", "ho bo", "habo", 2, "hobo")],
}


# What the scorer's allowance accepted at the read stops for an ordinary English word, charged
# back by the guard (`TheScorersAllowanceTests`). The third is a stop of the rest, sent back.
CHARGED_BACK_IN_READINGS = {
    "bg-3-37-the-duty-of-a-hu#0229": [("romanisation", "guna", "gun", 1, "gun")],
    "bg-3-37-the-duty-of-a-hu#0320": [("romanisation", "tri", "three", 1, "three")],
    "cc-adi-lila-9-46-a-true-#0216": [("romanisation", "bajars", "bazaars", 1, "bazaars")],
}


class TheRealEnglishListTests(unittest.TestCase):
    """The list the tables read: SCOWL 2020.12.07 at size 35, the smallest of 35, 50 and 60 that
    holds every English word above (plan 2s)."""

    @classmethod
    def setUpClass(cls):
        cls.english = read_english_words(REAL)

    def test_it_holds_every_english_word_of_the_guard_s_tests(self):
        self.assertEqual(sorted(ENGLISH.words - self.english.words), [])
        for settled, elevenlabs in SPELLING_HELD + JOINED_HELD + WINDOW_HELD:
            self.assertIsNotNone(self.english.guard(settled.lower(), elevenlabs.lower()),
                                 (settled, elevenlabs))

    def test_which_indic_words_it_holds(self):
        # Mukul asked which: of those named, size 35 holds guru, yoga and jay; karma, mantra,
        # dharma and swami come in at size 50.
        for word in ("guna", "maya", "karma", "raja", "rama", "katha", "veda", "sena", "sanga",
                     "cetana", "chetana", "tamo", "tamagun", "prema", "mantra", "dharma"):
            self.assertNotIn(word, self.english.words, word)
        for word in ("guru", "yoga", "jay"):
            self.assertIn(word, self.english.words, word)
        for settled, elevenlabs in (("cetana", "chetana"), ("tamo guna", "tamagun")):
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


class TheGuardOnTheReadingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        english = read_english_words(REAL)
        cls.readings = readings()
        cls.off = {r["id"]: run(r) for r in cls.readings}
        cls.on = {r["id"]: run(r, english=english) for r in cls.readings}

    def held(self, charged_back: bool) -> dict:
        found = {rid: [(p.sort, p.settled, p.elevenlabs, p.errors, p.held)
                       for p in result.not_recognised
                       if p.held and (p.sort == "romanisation") == charged_back]
                 for rid, result in self.on.items()}
        return {rid: pieces for rid, pieces in found.items() if pieces}

    def test_what_the_english_list_holds_on_the_read_stops(self):
        self.assertEqual(self.held(charged_back=False), HELD_IN_READINGS)

    def test_what_the_english_list_charges_back_on_the_read_stops(self):
        self.assertEqual(self.held(charged_back=True), CHARGED_BACK_IN_READINGS)

    def test_the_guard_only_moves_forgiven_errors_to_held_ones(self):
        for reading in self.readings:
            off, on = self.off[reading["id"]], self.on[reading["id"]]
            self.assertEqual(on.errors_import, off.errors_import)
            lost = sum(p.errors for p in off.forgiven) - sum(p.errors for p in on.forgiven)
            self.assertEqual(lost, sum(p.errors for p in on.not_recognised
                                       if p.held and p.sort != "romanisation"), reading["id"])
            # What the figure charges grows by what was held and what was charged back.
            self.assertEqual(on.errors - off.errors, lost + on.charged_back, reading["id"])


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

    def test_every_error_the_import_charges_is_either_forgiven_or_listed(self):
        for reading in self.readings:
            result = self.results[reading["id"]]
            self.assertEqual(result.errors_import, reading["el_errors"], reading["id"])
            self.assertEqual(result.errors_import,
                             version_errors(reading["settled"].split(),
                                            reading["elevenlabs"].split()))
            self.assertEqual(sum(p.errors for p in result.forgiven + result.not_recognised),
                             reading["el_errors"], reading["id"])
            self.assertTrue(all(p.kind in KINDS for p in result.forgiven))
            self.assertTrue(all(p.sort in SORTS for p in result.not_recognised))

    def test_the_74_errors_of_the_rest_are_not_forgiven_but_at_one_named_stop(self):
        for reading in self.readings:
            if not reading["rest"]:
                continue
            result, safe = self.results[reading["id"]], read_safe(reading)
            mine = Counter()
            for piece in result.forgiven:
                mine["window" if piece.kind == "window" else "spelling_joined"] += piece.errors
            if reading["id"] in REST_DIFFERENCES:
                self.assertEqual((mine["window"], safe["window"]),
                                 (REST_DIFFERENCES[reading["id"]][0], 0), reading["id"])
            else:
                self.assertLessEqual(mine["window"], safe["window"], reading["id"])
            self.assertLessEqual(mine["spelling_joined"], safe["spelling_joined"], reading["id"])
            for kind, _, text in reading["labels"]:
                if kind in ("form", "different"):
                    for pair in text.split(";"):
                        a, b = pair.strip().split(" / ")
                        self.assertFalse(same_spelling(a, b), (reading["id"], a, b))

    def test_the_rule_recognises_what_the_reading_kept(self):
        for reading in self.readings:
            if reading["rest"]:
                continue
            mine = sum(p.errors for p in self.results[reading["id"]].forgiven)
            theirs = sum(read_safe(reading).values())
            expected = DIFFERENCES.get(reading["id"])
            if expected is None:
                self.assertEqual(mine, theirs, (reading["id"], self.results[reading["id"]]))
            else:
                self.assertEqual((mine, theirs), expected[:2], reading["id"])

    def test_every_named_difference_is_a_stop_of_its_kind(self):
        # Whether each is still a difference is checked above, stop by stop.
        kept = {reading["id"] for reading in self.readings if not reading["rest"]}
        rest = {reading["id"] for reading in self.readings if reading["rest"]}
        self.assertLessEqual(set(DIFFERENCES), kept)
        self.assertLessEqual(set(REST_DIFFERENCES), rest)

    def test_what_stays_charged_at_the_stops_the_reading_kept(self):
        # Rule 3: the 30 errors read as not recognised (English 14, Sanskrit 15, Bengali 1), and
        # the six named differences.
        listed = Counter()
        for reading in self.readings:
            if not reading["rest"]:
                listed[reading["language"]] += sum(
                    p.errors for p in self.results[reading["id"]].not_recognised)
        self.assertEqual(listed, {"english": 14 + 4 + 1, "sanskrit": 15 + 1 - 1 + 1,
                                  "bengali": 1})

    def test_the_window_errors_at_the_stops_the_reading_kept(self):
        # Rule 6. The reading found English 8, Sanskrit 44 and Bengali 3 there. At Cc. Adi
        # 3.19-21 #0540 the rule forgives `pracara / prachar` (2) as a spelling, which the reading
        # put down to the window; #0078 is the one it does not find.
        windows = Counter()
        for reading in self.readings:
            if not reading["rest"]:
                windows[reading["language"]] += sum(
                    p.errors for p in self.results[reading["id"]].forgiven if p.kind == "window")
        self.assertEqual(windows, {"english": 8, "sanskrit": 44 - 2 - 1, "bengali": 3})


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


if __name__ == "__main__":
    unittest.main()
