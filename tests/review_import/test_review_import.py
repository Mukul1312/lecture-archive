"""Reading reviewers' answers back, and what they are allowed to change.

An export is a pair: every answer record so far, and the app's list of the answer that counts at
each stop. Only the app decides which answer counts (agreed 29 October 2026), so the import checks
the pair and applies the list; it never works the list out again. A pair that does not belong to
the package it names would apply answers to the wrong words, so it is refused before anything is
counted. And the first real export is Mukul's own trial run, which must never be applied to the
published transcript: it is deliberately edited, so choosing what was said is not a correction.
"""

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.review_contract import results_rules, schema_errors
from scripts.review_import import import_lecture, version_errors

EXAMPLES = Path("contracts/review/examples/valid")
LECTURE = "bg-3-37-the-duty-of-a-human-being-brisbane"
REVISION = "0" * 40


def example_export(folder: Path, edit_answers=None) -> tuple[Path, Path, Path]:
    """The format's own example pair, laid out as the export folder its list names."""
    export = folder / "exports" / "2026-11-02"
    export.mkdir(parents=True)
    answers = export / f"{LECTURE}.jsonl"
    accepted = export / f"{LECTURE}.accepted.json"
    shutil.copyfile(EXAMPLES / "answers-bg-3-37-brisbane.jsonl", answers)
    shutil.copyfile(EXAMPLES / "accepted-bg-3-37-brisbane.json", accepted)
    if edit_answers:
        lines = answers.read_bytes().decode("utf-8").splitlines()
        answers.write_bytes(("\n".join(edit_answers(lines)) + "\n").encode("utf-8"))
    return answers, accepted, EXAMPLES / "package-bg-3-37-brisbane.json"


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_exactly_the_records_the_list_names_are_applied(self):
        answers, accepted, package = example_export(self.folder)
        results, _ = import_lecture(answers, accepted, package, revision=REVISION)
        expected = json.loads((EXAMPLES / "results-bg-3-37-brisbane.json").read_text(encoding="utf-8"))
        self.assertEqual(results["applied"], expected["applied"])   # #0176 still needs a decision
        self.assertEqual(schema_errors("review-results", results), [])
        records = [json.loads(l) for l in answers.read_text(encoding="utf-8").splitlines() if l]
        self.assertEqual(results_rules(results, expected["package"]["sha256"], records,
                                       expected["imported"]["answers"]["sha256"],
                                       json.loads(accepted.read_text(encoding="utf-8")),
                                       expected["imported"]["accepted"]["sha256"]), [])

    def test_answers_that_are_not_the_file_the_list_names_are_refused(self):
        # One record more than the list counted: the list was decided on other answers.
        answers, accepted, package = example_export(self.folder,
                                                    lambda lines: lines + [lines[0]])
        with self.assertRaisesRegex(ValueError, "C1"):
            import_lecture(answers, accepted, package, revision=REVISION)

    def test_a_package_that_is_not_the_one_answered_is_refused(self):
        answers, accepted, _ = example_export(self.folder)
        other = EXAMPLES / "package-arrival-from-bali-no-listening-copy.json"
        with self.assertRaisesRegex(ValueError, "not the package"):
            import_lecture(answers, accepted, other, revision=REVISION)

    def test_answers_from_the_dev_project_are_a_trial(self):
        answers, accepted, package = example_export(self.folder)
        results, summary = import_lecture(answers, accepted, package, revision=REVISION,
                                          source="gs://ssggsm-seva-review-dev-exports")
        self.assertTrue(summary["trial"])
        self.assertTrue(results["producer"]["notes"].startswith("TRIAL"))

    def test_an_example_reviewer_in_production_is_not_a_trial(self):
        answers, accepted, package = example_export(self.folder)
        _, summary = import_lecture(answers, accepted, package, revision=REVISION,
                                    source="gs://ssggsm-seva-review-exports")
        self.assertFalse(summary["trial"])


def heard_as_mixed(folder: Path) -> tuple[Path, Path, Path]:
    """The example export, with the answer at stop #0001 (labelled English) heard as mixed."""
    def mark(lines):
        first = lines[0].replace('"schema": "review-answers/1.0"', '"schema": "review-answers/1.1"')
        lines[0] = first.replace('"app_revision"', '"spoken_language": "mixed", "app_revision"')
        return lines
    answers, accepted, package = example_export(folder, mark)
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    listed["answers"]["sha256"] = hashlib.sha256(answers.read_bytes()).hexdigest()
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return answers, accepted, package


class MixedLanguageTests(unittest.TestCase):
    """A stop heard as mixed counts toward no single language (Mukul, 27 November 2026).

    The package gives every stop one language, and results group stops by it. A reviewer who
    hears English and Sanskrit in one stop says `mixed`; counting that stop's words as English
    would put Sanskrit into the English figures, so it is counted under `mixed` instead, like
    `unknown`, and kept as a test case for splitting passages where the language changes.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def by_language(self, results):
        return {entry["language"]: entry for entry in results["languages"]}

    def test_a_stop_heard_as_mixed_is_counted_under_mixed_not_its_label(self):
        before, _ = import_lecture(*example_export(self.folder / "plain"), revision=REVISION)
        after, _ = import_lecture(*heard_as_mixed(self.folder / "mixed"), revision=REVISION)
        plain, marked = self.by_language(before), self.by_language(after)
        self.assertNotIn("mixed", plain)
        self.assertEqual(marked["mixed"]["applied_stops"], 1)
        words = marked["mixed"]["reference_words"]   # "Read Srimad Bhagavad Gita. Srimad Bhagavad Gita."
        self.assertEqual(words, 7)
        self.assertEqual(marked["english"]["applied_stops"], plain["english"]["applied_stops"] - 1)
        self.assertEqual(marked["english"]["reference_words"],
                         plain["english"]["reference_words"] - words)
        self.assertEqual(schema_errors("review-results", after), [])

    def test_a_stop_heard_as_mixed_is_collected_for_the_split_test_set(self):
        _, summary = import_lecture(*heard_as_mixed(self.folder), revision=REVISION)
        self.assertEqual([(case["stop"], case["labelled"], case["start"], case["end"])
                          for case in summary["mixed"]],
                         [(f"{LECTURE}#0001", "english", 0.72, 3.48)])
        self.assertEqual(summary["mixed"][0]["checked_text"],
                         "Read Srimad Bhagavad Gita. Srimad Bhagavad Gita.".split())


def on_a_later_version(folder: Path, package: Path) -> tuple[Path, Path, Path]:
    """The example export as the app lists it once `package`, a later version, is out.

    The answers are all given on version 1. Every stop keeps its counting record by id (answers
    carry over, agreed 29 October 2026) and the stops new in this version start open.
    """
    answers, accepted, _ = example_export(folder)
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    later = json.loads(package.read_bytes().decode("utf-8"))
    kept = {entry["stop"]: entry for entry in listed["stops"]}
    listed["package"] = {"id": later["package"]["id"], "version": later["package"]["version"],
                         "sha256": hashlib.sha256(package.read_bytes()).hexdigest()}
    listed["stops"] = [kept.get(stop["id"], {"stop": stop["id"], "state": "open", "record": None})
                       for stop in later["stops"]]
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return answers, accepted, package


class CarriedOverTests(unittest.TestCase):
    """Answers given on version 1 still count on version 2 (plan of 31 October 2026, §6.1).

    A republished package keeps every earlier stop under its id, so the app carries each answer
    over and lists a version 1 record against the version 2 package. Such a record can only be
    checked against the package it was given on, so the import loads every version. And it applies
    the answer to version 2's stop, which is only right if that stop is version 1's, word for word:
    rule P11, which the import checks rather than trusts.
    """

    V1 = EXAMPLES / "package-bg-3-37-brisbane.json"
    V2 = EXAMPLES / "package-bg-3-37-brisbane-v2.json"

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_a_record_given_on_version_1_is_applied_on_version_2(self):
        answers, accepted, package = on_a_later_version(self.folder, self.V2)
        results, _ = import_lecture(answers, accepted, package, earlier=[self.V1],
                                    revision=REVISION)
        on_v1, _ = import_lecture(*example_export(self.folder / "v1"), revision=REVISION)
        self.assertEqual(results["package"]["version"], 2)
        self.assertEqual(results["applied"], on_v1["applied"])
        self.assertEqual(schema_errors("review-results", results), [])

    def test_without_the_version_it_was_given_on_a_carried_record_is_refused(self):
        with self.assertRaisesRegex(ValueError, "A1"):
            import_lecture(*on_a_later_version(self.folder, self.V2), revision=REVISION)

    def test_a_version_that_rewords_an_earlier_stop_is_refused(self):
        reworded = Path("contracts/review/examples/invalid/package-v2-changes-an-earlier-stop.json")
        answers, accepted, package = on_a_later_version(self.folder, reworded)
        with self.assertRaisesRegex(ValueError, "P11"):
            import_lecture(answers, accepted, package, earlier=[self.V1], revision=REVISION)


def with_package_edited(folder: Path, edit, edit_answers=None) -> tuple[Path, Path, Path]:
    """The example export over an edited package, every hash renamed so the pair still checks."""
    answers, accepted, original = example_export(folder, edit_answers)
    package = json.loads(original.read_bytes().decode("utf-8"))
    edit(package)
    edited = folder / "package.json"
    edited.write_bytes(json.dumps(package, ensure_ascii=False).encode("utf-8"))
    old, new = (hashlib.sha256(p.read_bytes()).hexdigest() for p in (original, edited))
    answers.write_bytes(answers.read_bytes().replace(old.encode(), new.encode()))
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    listed["package"]["sha256"] = new
    listed["answers"]["sha256"] = hashlib.sha256(answers.read_bytes()).hexdigest()
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return answers, accepted, edited


def stopless_words_in_english(package: dict) -> None:
    """Label English every published word no stop asks about, as most are in real packages."""
    for word in package["transcript"]["words"]:
        if word["source"] == "published" and word["stop"] is None:
            word["language"] = "english"


class UncheckedWordTests(unittest.TestCase):
    """A word no stop asks about was never heard by anyone (plan of 31 October 2026, §6.2).

    Even with every exact-text agreed piece asked, about a fifth of the published words inside
    spans still have no stop: pieces the two sources wrote alike only after folding, and
    disagreements too long to ask. Counting them as checked and right for both sources made every
    accuracy an upper bound and every checked share 100%. They now count only toward the
    lecture's total, so the checked share says how much is still unheard.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def english(self, export):
        results, _ = import_lecture(*export, revision=REVISION)
        return next(e for e in results["languages"] if e["language"] == "english")

    def test_a_word_no_stop_asks_about_is_neither_checked_nor_scored(self):
        plain = self.english(example_export(self.folder / "plain"))
        relabelled = self.english(with_package_edited(self.folder / "relabelled",
                                                      stopless_words_in_english))
        self.assertEqual(relabelled["reference_words"], plain["reference_words"])
        self.assertEqual(relabelled["sources"], plain["sources"])

    def test_a_word_no_stop_asks_about_lowers_the_checked_share(self):
        english = self.english(with_package_edited(self.folder, stopless_words_in_english))
        # 21 words settled at five English stops; 5 at #0176, still waiting for a decision; and
        # 39 published words no stop asks about, which the scorer reads as 40 ('Don't: do not).
        self.assertEqual(english["reference_words"], 21)
        self.assertEqual(english["checked_share"], round(21 / (21 + 5 + 40), 3))

    def test_a_language_no_stop_asks_about_is_reported_as_unchecked(self):
        # The evening darshan has seven Bengali words in its spans and no Bengali stop; leaving
        # Bengali out of its results would hide that nobody has heard them.
        results, _ = import_lecture(*example_export(self.folder), revision=REVISION)
        unknown = next(e for e in results["languages"] if e["language"] == "unknown")
        self.assertEqual((unknown["applied_stops"], unknown["reference_words"],
                          unknown["checked_share"]), (0, 0, 0.0))


def first_stop_unknown(package: dict) -> None:
    """Stop #0001 holds only ElevenLabs's words; real packages label such a stop `unknown`."""
    package["stops"][0]["language"] = "unknown"
    for word in package["transcript"]["words"]:
        if word["stop"] == package["stops"][0]["id"]:
            word["language"] = "unknown"


def first_stop_heard_as(language: str):
    """An answers edit: the answer at #0001 names `language`, in answers 1.2."""
    def mark(line):
        return (line.replace('"schema": "review-answers/1.0"', '"schema": "review-answers/1.2"')
                .replace('"app_revision"', f'"spoken_language": "{language}", "app_revision"'))
    return lambda lines: [mark(line) if '#0001"' in line else line for line in lines]


class LanguageRuleTests(unittest.TestCase):
    """Answers 1.2 (Mukul, 8 December 2026): on a stop labelled `unknown` the answer that counts
    names the language, or says `not-sure`; without either the stop is incomplete (rule D1).

    `not-sure` corrects nothing, so it is never counted as a correction, and it moves no stop:
    the stop stays under `unknown`.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_not_sure_is_not_a_correction_and_the_stop_stays_under_unknown(self):
        results, summary = import_lecture(*with_package_edited(
            self.folder, first_stop_unknown, first_stop_heard_as("not-sure")), revision=REVISION)
        self.assertEqual((summary["corrections"], summary["not_sure"], summary["language_missing"]),
                         ({}, 1, 0))
        unknown = next(e for e in results["languages"] if e["language"] == "unknown")
        self.assertEqual((unknown["applied_stops"], unknown["reference_words"]), (1, 7))

    def test_an_unknown_stop_answered_without_a_language_is_counted_as_missing_one(self):
        _, summary = import_lecture(*with_package_edited(self.folder, first_stop_unknown),
                                    revision=REVISION)
        self.assertEqual((summary["not_sure"], summary["language_missing"]), (0, 1))

    def test_a_language_named_there_is_a_correction_as_before(self):
        _, summary = import_lecture(*with_package_edited(
            self.folder, first_stop_unknown, first_stop_heard_as("english")), revision=REVISION)
        self.assertEqual((summary["corrections"], summary["language_missing"]),
                         ({("unknown", "english"): 1}, 0))


def agreement_retyped(folder: Path, typed: str) -> tuple[Path, Path, Path]:
    """The example export, with the agreement stop #0175 corrected to `typed` instead of confirmed."""
    def retype(lines):
        return [line.replace('"answer": {"kind": "confirmed"}',
                             '"answer": {"kind": "typed-fix", "typed_text": "' + typed + '"}')
                if "#0175" in line else line for line in lines]
    answers, accepted, package = example_export(folder, retype)
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    listed["answers"]["sha256"] = hashlib.sha256(answers.read_bytes()).hexdigest()
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return answers, accepted, package


class AgreementWordTests(unittest.TestCase):
    """Where both sources wrote the same words, how many were wrong (plan of 31 October, §6.3).

    An agreement stop's two versions are one text, so a word either version gets wrong there, both
    got wrong together: the one error no comparison of the two can find. Counting stops alone says
    how often that happens; counting words says how much of the text it costs.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_a_confirmed_agreement_counts_its_words_and_no_errors(self):
        _, summary = import_lecture(*example_export(self.folder), revision=REVISION)
        # "a proper teacher, bona fide teacher."
        self.assertEqual(summary["agreement"],
                         {"english": {"stops": 1, "both_wrong": 0, "words": 6, "word_errors": 0}})

    def test_a_corrected_agreement_counts_the_words_both_got_wrong(self):
        _, summary = import_lecture(
            *agreement_retyped(self.folder, "a proper teacher, a bona fide teacher."),
            revision=REVISION)
        self.assertEqual(summary["agreement"],
                         {"english": {"stops": 1, "both_wrong": 1, "words": 7, "word_errors": 1}})


def reaching(folder: Path, typed: str) -> tuple[Path, Path, Path]:
    """The example export, with the answer that counts at #0088 a typed fix of `typed`.

    #0088 asks about "Not you'll live for only eating." Next in the published text come "This
    is", which no stop asks about, and #0089's "śreya, lābho jīveta yāvatā.", of which #0089's
    verse check settles the printed "lābho jīveta yāvatā". ElevenLabs wrote "No. This shreya."
    there, so it holds no word for "This is" beside #0088.
    """
    def retype(lines):
        return [line.replace('"answer": {"kind": "chose-version", "chosen_source": "published"}',
                             '"answer": {"kind": "typed-fix", "typed_text": "' + typed + '"}')
                if "2e9c55dd" in line else line for line in lines]
    answers, accepted, package = example_export(folder, retype)
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    listed["answers"]["sha256"] = hashlib.sha256(answers.read_bytes()).hexdigest()
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return answers, accepted, package


class ReachTests(unittest.TestCase):
    """A typed fix that holds words beyond its own stop (Mukul, 8 December 2026, plan 2j,
    decision 7): a word another stop settles is counted there only, and a word a text wrote just
    outside the stop is not charged to it as missing.

    Before: "Not you'll live for only eating. This is śreya, lābho" was eleven words heard at
    #0088; ElevenLabs was charged 5 (we'll, and four missing) and the published text 4, among
    them "lābho", which #0089 settles too.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def english(self, results):
        return next(e for e in results["languages"] if e["language"] == "english")

    def test_a_word_another_stop_settles_is_counted_there_only(self):
        results, _ = import_lecture(*reaching(self.folder, "Not you'll live for only eating. "
                                                           "This is śreya, lābho"),
                                    revision=REVISION)
        english = self.english(results)
        # 21 words heard at the five English stops, then #0088's 7 become 10: "lābho" is #0089's.
        self.assertEqual(english["reference_words"], 24)
        errors = {s["source"]: s["errors"] for s in english["sources"]}
        # ElevenLabs: 8 at "not the lecturer" #0130, and at #0088 "we'll" and the three words it
        # did not write beside it. The published text wrote "This is śreya," just outside #0088.
        self.assertEqual(errors, {"published": 0, "elevenlabs": 12})

    def test_a_word_both_texts_wrote_just_outside_the_stop_is_charged_to_neither(self):
        # "from" is the published word no stop asks about before #0175, and ElevenLabs's last
        # context word there.
        _, summary = import_lecture(
            *agreement_retyped(self.folder, "from a proper teacher, bona fide teacher."),
            revision=REVISION)
        self.assertEqual(summary["agreement"],
                         {"english": {"stops": 1, "both_wrong": 1, "words": 7, "word_errors": 0}})


class ErrorCountTests(unittest.TestCase):
    def test_a_version_is_charged_what_it_got_wrong_against_the_checked_text(self):
        checked = "the material mode of passion".split()
        self.assertEqual(version_errors(checked, "material mode of passion".split()), 1)
        self.assertEqual(version_errors(checked, checked), 0)

    def test_a_romanisation_a_reader_accepts_is_not_charged(self):
        self.assertEqual(version_errors(["Kṛṣṇa"], ["Krishna"]), 0)


if __name__ == "__main__":
    unittest.main()
