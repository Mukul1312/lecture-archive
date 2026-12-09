"""The results tables: one row per stop, one per lecture and language, one per language.

Every screen and every figure of the evaluation reads these tables, so what is pinned here is the
counting: that the stop rows add up to the lecture row and the lecture row is the import's own;
that speech which is not the lecturer's, and stops whose clip may play the wrong words, sit in
their own columns outside the lecturer's figures; that an `unknown` stop moves to the language a
reviewer heard only when that rule is switched on; and that a set of tables can be traced to the
exact inputs that made it. Run on the format's own example export.
"""

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import eval_tables
from scripts.eval_forgiven import KINDS, LABELS, EnglishWords, read_word_list
from scripts.eval_tables import code_sha256, confidence, near_indic, serialise, write
from scripts.review_import import import_lecture, tokens
from scripts.word_errors import split

# The English guard's words for these tests: the real list is tried in tests/eval_forgiven.
TEST_ENGLISH = EnglishWords.of({"then", "than", "the", "and", "in", "other", "words", "not",
                                "you", "will", "live", "for", "only", "eating"},
                               source="the tables' tests")


def build(*args, **options):
    """The tables, with the tests' own English words unless a test names others."""
    options.setdefault("english", TEST_ENGLISH)
    return eval_tables.build(*args, **options)

EXAMPLES = Path("contracts/review/examples/valid")
LECTURE = "bg-3-37-the-duty-of-a-human-being-brisbane"
REVISION = "0" * 40
NOW = "2026-12-08T00:00:00Z"


def example_export(folder: Path, edit_package=None, edit_answers=None,
                   edit_accepted=None) -> tuple[Path, Path]:
    """The format's example pair as (export folder, packages folder), optionally edited.

    After an edit every hash is renamed, so the pair still passes the import's checks.
    `edit_accepted` is given the app's list and the answer records.
    """
    export = folder / "exports" / "2026-11-02T000000Z"
    export.mkdir(parents=True)
    answers, accepted = export / f"{LECTURE}.jsonl", export / f"{LECTURE}.accepted.json"
    package = folder / "packages" / LECTURE / "v1.json"
    package.parent.mkdir(parents=True)
    shutil.copyfile(EXAMPLES / "answers-bg-3-37-brisbane.jsonl", answers)
    shutil.copyfile(EXAMPLES / "accepted-bg-3-37-brisbane.json", accepted)
    shutil.copyfile(EXAMPLES / "package-bg-3-37-brisbane.json", package)
    listed = json.loads(accepted.read_text(encoding="utf-8"))
    if edit_package:
        old = hashlib.sha256(package.read_bytes()).hexdigest()
        content = json.loads(package.read_bytes().decode("utf-8"))
        edit_package(content)
        package.write_bytes(json.dumps(content, ensure_ascii=False).encode("utf-8"))
        new = hashlib.sha256(package.read_bytes()).hexdigest()
        answers.write_bytes(answers.read_bytes().replace(old.encode(), new.encode()))
        listed["package"]["sha256"] = new
    if edit_answers:
        lines = answers.read_bytes().decode("utf-8").splitlines()
        answers.write_bytes(("\n".join(edit_answers(lines)) + "\n").encode("utf-8"))
    listed["answers"]["sha256"] = hashlib.sha256(answers.read_bytes()).hexdigest()
    if edit_accepted:
        edit_accepted(listed, [json.loads(line) for line in
                               answers.read_bytes().decode("utf-8").splitlines() if line])
    accepted.write_text(json.dumps(listed, ensure_ascii=False), encoding="utf-8")
    return export, folder / "packages"


def on_stop(serial: str, change):
    """An answers edit applied to the records of one stop."""
    return lambda lines: [change(line) if f"#{serial}\"" in line else line for line in lines]


def label_first_stop_unknown(package: dict) -> None:
    """Stop #0001 holds only ElevenLabs's words; real packages label such a stop `unknown`."""
    package["stops"][0]["language"] = "unknown"
    for word in package["transcript"]["words"]:
        if word["stop"] == package["stops"][0]["id"]:
            word["language"] = "unknown"


def heard(language: str, version: str = "1.1"):
    """An answers edit: the reviewer names the language heard (`mixed` needs format 1.1,
    `not-sure` 1.2)."""
    return lambda line: (line.replace('"schema": "review-answers/1.0"',
                                      f'"schema": "review-answers/{version}"')
                         .replace('"app_revision"',
                                  f'"spoken_language": "{language}", "app_revision"'))


def on_record(prefix: str, **fields):
    """An answers edit: set fields on the record whose id starts with `prefix`."""
    def edit(lines):
        out = []
        for line in lines:
            record = json.loads(line)
            if record["id"].startswith(prefix):
                record.update(fields)
                line = json.dumps(record, ensure_ascii=False)
            out.append(line)
        return out
    return edit


def both(*edits):
    """Several answers edits, one after another."""
    def edit(lines):
        for each in edits:
            lines = each(lines)
        return lines
    return edit


def widen_clip(serial: str, end: float):
    """A package edit: stop `serial`'s clip runs on to `end` seconds."""
    def edit(package):
        next(s for s in package["stops"] if s["id"].endswith(f"#{serial}"))["context"]["end"] = end
    return edit


def everything_answered(listed: dict, records: list[dict]) -> None:
    """An accepted-list edit: #0176, waiting for the supervisor, is listed as answered instead."""
    for entry in listed["stops"]:
        if entry["state"] == "needs-decision":
            mine = [r for r in records if r["stop"] == entry["stop"]]
            entry.update(state="answered", record=mine[-1]["id"])


class TableTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def tables(self, name="plain", edit_package=None, edit_answers=None, edit_accepted=None,
               **options):
        export, packages = example_export(self.folder / name, edit_package, edit_answers,
                                          edit_accepted)
        return build(export, packages, revision=REVISION, now=NOW, **options)

    def stop(self, tables, serial):
        return next(row for row in tables["stops"] if row["stop"] == serial)

    def lecture(self, tables, language):
        return next(row for row in tables["lectures"] if row["language"] == language)

    def timing_list(self, *rows):
        path = self.folder / f"timing-{len(list(self.folder.glob('timing-*')))}.tsv"
        lines = ["lecture\tversion\tstop\tkind\tlanguage"]
        lines += [f"{LECTURE}\t{version}\t{serial}\tword-disagreement\tenglish"
                  for version, serial in rows]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path


class StopRowTests(TableTests):
    def test_every_stop_appears_in_package_order(self):
        rows = self.tables()["stops"]
        self.assertEqual([row["stop"] for row in rows],
                         ["0001", "0012", "0040", "0088", "0089", "0130", "0175", "0176"])
        self.assertEqual({row["lecture"] for row in rows}, {LECTURE})

    def test_a_stop_with_no_answer_that_counts_has_null_counts_and_still_appears(self):
        waiting = self.stop(self.tables(), "0176")      # flagged: it waits for the supervisor
        self.assertEqual((waiting["state"], waiting["answer"], waiting["settled"]),
                         ("needs-decision", None, None))
        for field in ("words_settled", "el_errors", "el_errors_strict", "el_wrong", "el_missing",
                      "el_extra", "pub_errors", "counts_in", "by_role", "by_id", "trial_answer"):
            self.assertIsNone(waiting[field], field)
        self.assertEqual(waiting["elevenlabs"], "Gauranga. Any question? Five minutes.")
        self.assertEqual(waiting["words_asked"], 5)     # still part of the lecture's total

    def test_an_answered_stop_carries_the_three_texts_and_who_answered(self):
        row = self.stop(self.tables(), "0088")
        self.assertEqual((row["kind"], row["language"], row["counted_as"], row["state"]),
                         ("word-disagreement", "english", "english", "checked"))
        self.assertEqual((row["published"], row["elevenlabs"], row["settled"]),
                         ("Not you'll live for only eating.", "Not we'll live for only eating.",
                          "Not you'll live for only eating."))
        self.assertEqual((row["answer"], row["by_role"], row["by_id"]),
                         ("chose-version", "reviewer", "reviewer-01"))
        self.assertEqual((row["start"], row["end"], row["clip_start"], row["clip_end"]),
                         (1215.703, 1217.534, 1212.703, 1220.534))
        # "you'll" is read as "you will", so seven words; ElevenLabs wrote "we" for "you".
        self.assertEqual((row["words_settled"], row["el_errors"], row["pub_errors"]), (7, 1, 0))
        self.assertEqual((row["el_wrong"], row["el_missing"], row["el_extra"]), (1, 0, 0))
        self.assertEqual(row["counts_in"], "lecturer")

    def test_not_the_lecturer_settles_empty_text_and_every_elevenlabs_word_is_extra(self):
        row = self.stop(self.tables(), "0130")
        self.assertEqual((row["answer"], row["settled"], row["words_settled"]),
                         ("not-lecturer", "", 0))
        # "Um, well, talking to devotees, knowing more about Krishna.": "um" is a filler.
        self.assertEqual((row["el_errors"], row["el_wrong"], row["el_missing"], row["el_extra"]),
                         (8, 0, 0, 8))
        self.assertEqual(row["counts_in"], "not-lecturer")

    def test_letters_are_counted_for_sanskrit_and_bengali_stops_only(self):
        tables = self.tables()
        sanskrit = self.stop(tables, "0040")
        # narthoyas·ceha·karmabhih against narthoyas·yahi·karmabhih: three letters differ.
        self.assertEqual((sanskrit["letters_settled"], sanskrit["el_letter_errors"]), (22, 3))
        english = self.stop(tables, "0088")
        self.assertEqual((english["letters_settled"], english["el_letter_errors"]), (None, None))

    def test_only_a_stop_where_the_texts_differ_says_how_they_differ(self):
        tables = self.tables()
        self.assertEqual(self.stop(tables, "0088")["difference"], "grammar")    # you'll / we'll
        self.assertIsNone(self.stop(tables, "0175")["difference"])              # the texts agree
        self.assertIsNone(self.stop(tables, "0001")["difference"])              # one text only


class LectureRowTests(TableTests):
    def test_the_lecture_row_is_the_import_s_own_result_for_that_language(self):
        export, packages = example_export(self.folder / "plain")
        tables = build(export, packages, revision=REVISION, now=NOW)
        results, summary = import_lecture(export / f"{LECTURE}.jsonl",
                                          export / f"{LECTURE}.accepted.json",
                                          packages / LECTURE / "v1.json", revision=REVISION)
        self.assertEqual([row["language"] for row in tables["lectures"]],
                         [entry["language"] for entry in results["languages"]])
        for entry in results["languages"]:
            row = self.lecture(tables, entry["language"])
            errors = {source["source"]: source["errors"] for source in entry["sources"]}
            # `el_errors_import` is the import's count; `el_errors`, what the review figure
            # charges, is strict (tables 0.5) and need not equal it.
            self.assertEqual((row["words_heard"], row["share_heard"], row["el_errors_import"],
                              row["pub_errors"]),
                             (entry["reference_words"], entry["checked_share"],
                              errors["elevenlabs"], errors["published"]), entry["language"])
        english = self.lecture(tables, "english")
        agreed = summary["agreement"]["english"]
        self.assertEqual((english["agreed_stops"], english["agreed_words"],
                          english["agreed_words_both_wrong"]),
                         (agreed["stops"], agreed["words"], agreed["word_errors"]))

    def test_the_stop_rows_add_up_to_the_lecture_row(self):
        tables = self.tables()
        for row in tables["lectures"]:
            stops = [s for s in tables["stops"] if s["counted_as"] == row["language"]]
            total = lambda field: sum(s[field] or 0 for s in stops)
            self.assertEqual(row["stops_total"], len(stops))
            self.assertEqual(row["words_total"], total("words_asked") + row["words_unasked"])
            for field, column in (("words_heard", "words_settled"), ("el_errors", "el_errors"),
                                  ("pub_errors", "pub_errors"), ("el_wrong", "el_wrong"),
                                  ("el_missing", "el_missing"), ("el_extra", "el_extra")):
                self.assertEqual(row[field], total(column), (row["language"], field))
        english = self.lecture(tables, "english")
        self.assertEqual((english["stops_total"], english["stops_done"], english["complete"]),
                         (6, 5, False))
        self.assertEqual((english["words_total"], english["words_heard"]), (26, 21))

    def test_not_the_lecturer_has_its_own_column_outside_the_lecturer_s_figures(self):
        english = self.lecture(self.tables(), "english")
        self.assertEqual((english["not_lecturer_stops"], english["not_lecturer_el_errors"]),
                         (1, 8))
        self.assertEqual(english["el_errors_import"], 9)        # the import charges nine
        # Strict first (tables 0.5): the figure charges `Krishna` for `Kṛṣṇa` too, which the
        # import's allowance accepts, so ten, and two of them the lecturer's.
        self.assertEqual(english["el_errors"], 10)
        self.assertEqual(english["lecturer_el_errors"], 2)
        self.assertEqual((english["lecturer_el_wrong"], english["lecturer_el_missing"],
                          english["lecturer_el_extra"]), (2, 0, 0))    # the same strict split
        self.assertEqual(english["lecturer_words"], 21)

    def test_a_rate_is_null_under_the_import_s_minimum_never_a_division_by_zero(self):
        for row in self.tables()["lectures"]:           # the example holds 21 English words
            self.assertIsNone(row["lecturer_el_error_rate"], row["language"])

    def test_a_language_whose_words_no_stop_asks_about_still_gets_a_row(self):
        unknown = self.lecture(self.tables(), "unknown")
        self.assertEqual((unknown["stops_total"], unknown["words_heard"],
                          unknown["share_heard"]), (0, 0, 0.0))

    def test_records_are_counted_by_role_never_by_name(self):
        tables = self.tables()
        english, sanskrit = self.lecture(tables, "english"), self.lecture(tables, "sanskrit")
        self.assertEqual(english["records_by_role"], {"reviewer": 7, "supervisor": 1})
        self.assertEqual(sanskrit["records_by_role"], {"reviewer": 2, "supervisor": 1})


class TimingInDoubtTests(TableTests):
    """A stop whose clip may not play its words stays out of the rates (Mukul, 7 December 2026)."""

    def test_a_listed_stop_is_flagged_and_counted_in_its_own_column(self):
        tables = self.tables(timing_in_doubt=self.timing_list(("v1", "0088")))
        row = self.stop(tables, "0088")
        self.assertEqual((row["timing_in_doubt"], row["counts_in"]), (True, "timing-in-doubt"))
        self.assertFalse(self.stop(tables, "0012")["timing_in_doubt"])
        english = self.lecture(tables, "english")
        self.assertEqual((english["timing_in_doubt_stops"], english["timing_in_doubt_answered"],
                          english["timing_in_doubt_words"], english["timing_in_doubt_el_errors"]),
                         (1, 1, 7, 1))
        # `Krishna` for `Kṛṣṇa` stays the lecturer's, charged strictly (tables 0.5).
        self.assertEqual((english["lecturer_words"], english["lecturer_el_errors"]), (14, 1))
        self.assertEqual((english["words_heard"], english["el_errors"],
                          english["el_errors_import"]), (21, 10, 9))
        self.assertEqual(tables["manifest"]["timing_in_doubt"],
                         {"listed": 1, "in_this_export": 1, "answered": 1})

    def test_without_a_list_no_stop_is_flagged_and_the_manifest_says_none_was_read(self):
        tables = self.tables()
        self.assertFalse(any(row["timing_in_doubt"] for row in tables["stops"]))
        self.assertIsNone(tables["manifest"]["inputs"]["timing_in_doubt"])

    def test_a_list_naming_a_stop_the_package_does_not_have_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*9999"):
            self.tables(timing_in_doubt=self.timing_list(("v1", "9999")))

    def test_a_list_made_from_another_version_of_the_package_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*v7"):
            self.tables(timing_in_doubt=self.timing_list(("v7", "0088")))


class UnknownStopTests(TableTests):
    """Where only ElevenLabs has words the package cannot name the language, and says `unknown`.

    The import counts such a stop under `unknown` whatever the reviewer heard. Counting it under
    the language heard is a rule that is switched on, never assumed: it is Mukul's decision.
    """

    def unknown_first_stop(self, name, language="english", **options):
        return self.tables(name, label_first_stop_unknown,
                           on_stop("0001", heard(language)) if language else None, **options)

    def test_as_the_import_counts_it_the_stop_stays_under_unknown(self):
        tables = self.unknown_first_stop("off")
        row = self.stop(tables, "0001")
        self.assertEqual((row["language"], row["heard_language"], row["counted_as"]),
                         ("unknown", "english", "unknown"))
        self.assertEqual(self.lecture(tables, "unknown")["words_heard"], 7)
        self.assertEqual(self.lecture(tables, "english")["words_heard"], 14)
        self.assertFalse(tables["manifest"]["rules"]["unknown_stops_counted_as_heard"])

    def test_switched_on_the_stop_counts_under_the_language_heard(self):
        off, on = (self.unknown_first_stop(name, unknown_as_heard=flag)
                   for name, flag in (("off", False), ("on", True)))
        self.assertEqual(self.stop(on, "0001")["counted_as"], "english")
        self.assertEqual(self.lecture(on, "english")["words_heard"], 21)
        self.assertEqual(self.lecture(on, "unknown")["words_heard"], 0)
        self.assertTrue(on["manifest"]["rules"]["unknown_stops_counted_as_heard"])
        # Words move between languages; none appear or vanish.
        for field in ("stops_total", "words_total", "words_heard", "el_errors", "pub_errors"):
            self.assertEqual(sum(row[field] for row in on["lectures"]),
                             sum(row[field] for row in off["lectures"]), field)

    def test_an_unknown_stop_whose_reviewer_named_no_language_stays_unknown(self):
        tables = self.unknown_first_stop("silent", language=None, unknown_as_heard=True)
        row = self.stop(tables, "0001")
        self.assertEqual((row["heard_language"], row["counted_as"]), (None, "unknown"))

    def test_a_stop_with_a_label_is_never_moved_by_what_was_heard(self):
        tables = self.tables("relabel", edit_answers=on_stop("0012", heard("sanskrit")),
                             unknown_as_heard=True)
        row = self.stop(tables, "0012")
        self.assertEqual((row["language"], row["heard_language"], row["counted_as"]),
                         ("english", "sanskrit", "english"))

    def test_heard_as_mixed_counts_under_mixed_either_way(self):
        for flag in (False, True):
            tables = self.unknown_first_stop(f"mixed-{flag}", language="mixed",
                                             unknown_as_heard=flag)
            self.assertEqual(self.stop(tables, "0001")["counted_as"], "mixed")


class TrialTests(TableTests):
    def test_a_trial_export_marks_every_row(self):
        tables = self.tables()                  # an export of unknown origin is a trial
        self.assertTrue(all(row["trial"] for row in tables["stops"]))
        self.assertTrue(all(row["trial"] for row in tables["lectures"]))
        self.assertTrue(tables["manifest"]["trial"])

    def test_an_export_from_production_is_not_marked(self):
        tables = self.tables(source="gs://ssggsm-seva-review-exports/exports/2026-11-02T000000Z")
        self.assertFalse(any(row["trial"] for row in tables["stops"]))
        self.assertFalse(tables["manifest"]["trial"])

    def test_the_owner_s_trial_answers_are_marked_stop_by_stop_from_the_id(self):
        as_owner = lambda line: line.replace('{"id": "reviewer-01", "role": "reviewer"}',
                                             '{"id": "mukul", "role": "owner"}')
        tables = self.tables("owner", edit_answers=on_stop("0001", as_owner))
        row = self.stop(tables, "0001")
        self.assertEqual((row["by_id"], row["by_role"], row["trial_answer"]),
                         ("mukul", "owner", True))
        self.assertFalse(self.stop(tables, "0012")["trial_answer"])
        english = self.lecture(tables, "english")
        self.assertEqual((english["stops_done_owner_trial"], english["lecturer_words_owner_trial"],
                          english["lecturer_el_errors_owner_trial"]), (1, 7, 0))
        rules = tables["manifest"]["rules"]
        self.assertEqual((rules["trial_ids"], rules["trial_ids_confirmed"]),
                         (["mukul", "mukul-dualite"], True))


class LanguageTableTests(TableTests):
    def test_the_archive_table_holds_counts_and_a_reason_never_a_rate(self):
        tables = self.tables()
        by_language = {entry["language"]: entry for entry in tables["languages"]["languages"]}
        english = by_language["english"]
        self.assertEqual((english["lectures"], english["lectures_complete"],
                          english["words_heard"], english["el_errors"],
                          english["not_lecturer_stops"]), (1, 0, 21, 10, 1))
        for entry in by_language.values():
            self.assertEqual((entry["figure"], entry["reason"]), (None, "estimator not built"))
            self.assertFalse([key for key in entry if "rate" in key or "accuracy" in key])


REACHING = {"kind": "typed-fix",
            "typed_text": "Not you'll live for only eating. This is śreya, lābho"}


class ReachTests(TableTests):
    """A typed fix that holds words beyond its own stop (Mukul, 8 December 2026, plan 2j,
    decision 7), in the rows every screen reads.

    #0088 asks about "Not you'll live for only eating."; next come "This is", which no stop asks
    about, and #0089's "śreya, lābho …", of which #0089 settles the printed "lābho jīveta yāvatā".
    The stored texts are the ones counted, so a screen working from them gets the row's counts.
    """

    def reaching(self):
        return self.tables("reaching", edit_answers=on_record("2e9c55dd", answer=REACHING))

    def test_the_word_another_stop_settles_is_left_to_it_and_said_so(self):
        row = self.stop(self.reaching(), "0088")
        self.assertEqual(row["settled"], "Not you'll live for only eating. This is śreya,")
        self.assertEqual([(r["at"], r["word"], r["side"], r["settled_by"]) for r in row["reached"]],
                         [(6, "This", "after", []), (7, "is", "after", []),
                          (8, "śreya,", "after", []), (9, "lābho", "after", ["0089"])])
        self.assertEqual(row["reached"][3]["published"],
                         {"text": "lābho", "stops": ["0089"], "transcript": 47,
                          "start": 1221.43, "end": 1221.771})

    def test_each_text_is_counted_with_its_words_beside_the_stop(self):
        row = self.stop(self.reaching(), "0088")
        # The published text wrote "This is śreya," just outside #0088; ElevenLabs wrote "No.
        # This shreya." there, so it has no word beside the stop for any of them.
        self.assertEqual(row["published"], "Not you'll live for only eating. This is śreya,")
        self.assertEqual(row["elevenlabs"], "Not we'll live for only eating.")
        self.assertEqual((row["words_settled"], row["words_asked"], row["el_errors"],
                          row["pub_errors"]), (10, 10, 4, 0))
        self.assertEqual((row["el_wrong"], row["el_missing"], row["el_extra"]), (1, 3, 0))

    def test_the_stored_texts_give_back_the_row_s_strict_split(self):
        # The app marks every word from these texts and refuses to start if they disagree.
        for row in self.reaching()["stops"]:
            if row["settled"] is not None and row["elevenlabs"] is not None:
                three = split(tokens(row["settled"].split())[0],
                              tokens(row["elevenlabs"].split())[0])
                self.assertEqual((three["wrong"], three["missing"], three["extra"]),
                                 (row["el_wrong"], row["el_missing"], row["el_extra"]), row["stop"])

    def test_the_lecture_row_is_still_the_import_s_own(self):
        export, packages = example_export(self.folder / "both",
                                          edit_answers=on_record("2e9c55dd", answer=REACHING))
        tables = build(export, packages, revision=REVISION, now=NOW)
        results, _ = import_lecture(export / f"{LECTURE}.jsonl",
                                    export / f"{LECTURE}.accepted.json",
                                    packages / LECTURE / "v1.json", revision=REVISION)
        english = next(e for e in results["languages"] if e["language"] == "english")
        row = self.lecture(tables, "english")
        self.assertEqual((row["words_heard"], row["el_errors_import"], row["pub_errors"]),
                         (english["reference_words"],
                          *[next(s["errors"] for s in english["sources"] if s["source"] == source)
                            for source in ("elevenlabs", "published")]))
        self.assertEqual((row["words_heard"], row["el_errors_import"], row["pub_errors"]),
                         (24, 12, 0))

    def test_a_stop_that_reaches_nothing_says_so_and_one_with_nothing_settled_says_nothing(self):
        tables = self.tables()
        self.assertEqual(self.stop(tables, "0088")["reached"], [])
        self.assertIsNone(self.stop(tables, "0176")["reached"])       # waiting for a decision

    def test_the_tables_name_the_format_that_counts_this_way(self):
        self.assertEqual(self.tables()["manifest"]["schema"], "eval-tables/0.5")


class ManifestTests(TableTests):
    def test_the_manifest_names_every_file_read_by_its_hash(self):
        export, packages = example_export(self.folder / "plain")
        manifest = build(export, packages, revision=REVISION, now=NOW)["manifest"]
        digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(manifest["export"], "2026-11-02T000000Z")
        self.assertEqual(manifest["inputs"]["answers"],
                         {LECTURE: digest(export / f"{LECTURE}.jsonl")})
        self.assertEqual(manifest["inputs"]["accepted"],
                         {LECTURE: digest(export / f"{LECTURE}.accepted.json")})
        self.assertEqual(manifest["inputs"]["packages"],
                         {f"{LECTURE}/v1.json": digest(packages / LECTURE / "v1.json")})
        self.assertEqual(manifest["rows"], {"stops": 8, "lectures": 3, "languages": 3})
        self.assertEqual((manifest["code"]["revision"], manifest["built_at"]), (REVISION, NOW))

    def test_the_same_code_with_other_line_endings_is_the_same_code(self):
        unix, windows = self.folder / "unix.py", self.folder / "windows.py"
        unix.write_bytes(b"a = 1\nb = 2\n")
        windows.write_bytes(b"a = 1\r\nb = 2\r\n")
        self.assertEqual(code_sha256(unix), code_sha256(windows))
        unix.write_bytes(b"a = 1\nb = 3\n")
        self.assertNotEqual(code_sha256(unix), code_sha256(windows))

    def test_the_two_counters_are_compared_and_the_number_is_recorded_not_assumed(self):
        tables = self.tables()
        differing = sum(1 for row in tables["stops"] if row["el_errors_strict"] is not None
                        and row["el_wrong"] + row["el_missing"] + row["el_extra"]
                        != row["el_errors_strict"])
        self.assertEqual(tables["manifest"]["counters_disagree"], differing)

    def test_running_twice_gives_the_same_bytes(self):
        export, packages = example_export(self.folder / "plain")
        first = serialise(build(export, packages, revision=REVISION, now=NOW))
        second = serialise(build(export, packages, revision=REVISION, now=NOW))
        self.assertEqual(first, second)
        self.assertEqual(sorted(first), ["awaiting-review.tsv", "languages.json",
                                         "lectures.jsonl", "manifest.json", "stops.jsonl"])
        later = serialise(build(export, packages, revision=REVISION, now="2026-12-09T00:00:00Z"))
        for name in ("stops.jsonl", "lectures.jsonl", "languages.json"):
            self.assertEqual(first[name], later[name], name)    # only the manifest holds a time

    def test_writing_again_from_the_same_inputs_is_allowed(self):
        export, packages = example_export(self.folder / "plain")
        target = self.folder / "eval"
        write(build(export, packages, revision=REVISION, now=NOW), target)
        write(build(export, packages, revision=REVISION, now="2026-12-09T00:00:00Z"), target)
        rows = (target / "stops.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), 8)

    def test_writing_after_an_input_changed_is_refused_unless_replace_is_given(self):
        export, packages = example_export(self.folder / "plain")
        target = self.folder / "eval"
        write(build(export, packages, revision=REVISION, now=NOW), target)
        before = (target / "stops.jsonl").read_bytes()
        changed = build(export, packages, revision=REVISION, now=NOW,
                        timing_in_doubt=self.timing_list(("v1", "0088")))
        with self.assertRaisesRegex(ValueError, "refused"):
            write(changed, target)
        self.assertEqual((target / "stops.jsonl").read_bytes(), before)     # nothing was touched
        write(changed, target, replace=True)
        self.assertNotEqual((target / "stops.jsonl").read_bytes(), before)

    def test_writing_under_another_counting_rule_is_refused_too(self):
        export, packages = example_export(self.folder / "plain")
        target = self.folder / "eval"
        write(build(export, packages, revision=REVISION, now=NOW), target)
        with self.assertRaisesRegex(ValueError, "refused"):
            write(build(export, packages, revision=REVISION, now=NOW, unknown_as_heard=True),
                  target)


def word(text, language, stop=None, start=None):
    return {"text": text, "language": language, "stop": stop, "start": start}


class NearIndicTests(unittest.TestCase):
    WORDS = [word("so", "english", "L#0001", 0.0), word("he", "english", None, 1.0),
             word("ātmā", "sanskrit", None, 2.0), word("is", "english", "L#0002", 3.0),
             word("not", "english", "L#0002", 4.0), word("dead", "english", None, 5.0)]

    def test_it_counts_words_to_the_nearest_sanskrit_or_bengali_word(self):
        self.assertEqual(near_indic(self.WORDS, {"id": "L#0001", "start": 0.0}), 2)
        self.assertEqual(near_indic(self.WORDS, {"id": "L#0002", "start": 3.0}), 1)

    def test_a_stop_holding_such_a_word_is_at_zero(self):
        words = [dict(w, stop="L#0003") if w["language"] == "sanskrit" else w for w in self.WORDS]
        self.assertEqual(near_indic(words, {"id": "L#0003", "start": 2.0}), 0)

    def test_a_stop_with_no_words_in_the_transcript_is_placed_by_its_time(self):
        self.assertEqual(near_indic(self.WORDS, {"id": "L#0009", "start": 2.5}), 1)
        self.assertEqual(near_indic(self.WORDS, {"id": "L#0009", "start": 5.5}), 4)

    def test_a_lecture_with_no_such_word_gives_null(self):
        english = [w for w in self.WORDS if w["language"] == "english"]
        self.assertIsNone(near_indic(english, {"id": "L#0001", "start": 0.0}))


class ConfidenceTests(unittest.TestCase):
    HOSTED = {(0.72, "Read"): -0.5, (0.92, "Srimad"): -0.1}

    def test_it_is_the_lowest_and_the_mean_of_elevenlabs_s_own_numbers(self):
        words = [{"text": "Read", "start": 0.72}, {"text": "Srimad", "start": 0.92}]
        self.assertEqual(confidence(self.HOSTED, words), (-0.5, -0.3))

    def test_a_stop_found_only_in_part_gives_null_not_a_guess(self):
        words = [{"text": "Read", "start": 0.72}, {"text": "Gita.", "start": 1.46}]
        self.assertEqual(confidence(self.HOSTED, words), (None, None))
        self.assertEqual(confidence(None, words[:1]), (None, None))
        self.assertEqual(confidence(self.HOSTED, []), (None, None))

    def test_the_tables_carry_it_when_the_file_is_given(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        export, packages = example_export(folder)
        hosted = folder / "hosted"
        hosted.mkdir()
        package = json.loads((packages / LECTURE / "v1.json").read_text(encoding="utf-8"))
        first_stop = package["stops"][0]["versions"][0]["words"]       # seven words
        (hosted / f"{LECTURE}.json").write_text(json.dumps({"words": [
            {"w": word["text"], "s": word["start"], "e": word["end"], "p": -0.1 * (k + 1)}
            for k, word in enumerate(first_stop)]}), encoding="utf-8")
        tables = build(export, packages, revision=REVISION, now=NOW, hosted=hosted)
        first = tables["stops"][0]
        self.assertEqual((first["confidence_min"], first["confidence_mean"]), (-0.7, -0.4))
        self.assertIsNone(tables["stops"][1]["confidence_min"])
        self.assertEqual(tables["manifest"]["confidence"],
                         {"stops_with_elevenlabs_words": 8, "stops_every_word_found": 1})

    def test_a_lecture_with_no_elevenlabs_file_is_refused_when_one_is_expected(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        export, packages = example_export(folder)
        (folder / "hosted").mkdir()
        with self.assertRaisesRegex(ValueError, "refused"):
            build(export, packages, revision=REVISION, now=NOW, hosted=folder / "hosted")


class ListeningTests(TableTests):
    """Whether anyone heard a stop, read from every answer in the chain of the one that counts.

    `clip_played_seconds` counts only audio played while that stop is on screen, and a clip runs a
    few seconds either side of its words, so a stop is often heard in the clip of the stop before
    it. Three classes (Mukul, 8 December 2026): played on its own screen in any answer of the
    chain; if not, inside the clip of the stop that person answered just before, which played
    long enough to reach this stop's end, counted and marked; neither, kept out of the figures in
    a count of its own and sent back to the same reviewer.
    """

    def test_a_changed_answer_is_read_with_the_answers_it_replaced(self):
        row = self.stop(self.tables(), "0088")       # answered twice by reviewer-01
        self.assertEqual((row["answers_given"], row["active_seconds"], row["active_seconds_total"],
                          row["active_seconds_first"], row["played_seconds"]),
                         (2, 11.3, 20.0, 8.7, 10.5))
        self.assertEqual((row["listening"], row["heard_in_clip_of"]), ("own-clip", None))

    def test_played_on_an_earlier_answer_is_played(self):
        # 75 real stops: the newest answer shows nothing played while an earlier one does.
        row = self.stop(self.tables(edit_answers=on_record("2e9c55dd", clip_played_seconds=0)),
                        "0088")
        self.assertEqual((row["listening"], row["counts_in"], row["played_seconds"]),
                         ("own-clip", "lecturer", 4.0))

    def test_a_stop_heard_in_the_clip_answered_just_before_is_counted_and_marked(self):
        # #0089 runs to 1223.054 s; #0088's clip, widened, starts at 1212.703 s and played 11 s.
        tables = self.tables(edit_package=widen_clip("0088", end=1226.0),
                             edit_answers=both(on_record("2ce7ac01", clip_played_seconds=0),
                                               on_record("c1629c6e", clip_played_seconds=11.0)))
        row = self.stop(tables, "0089")
        self.assertEqual((row["listening"], row["heard_in_clip_of"], row["counts_in"]),
                         ("neighbouring-clip", "0088", "lecturer"))
        sanskrit = self.lecture(tables, "sanskrit")
        self.assertEqual((sanskrit["neighbouring_clip_stops"], sanskrit["not_played_stops"]),
                         (1, 0))
        self.assertEqual(tables["manifest"]["listening"],
                         {"own-clip": 6, "neighbouring-clip": 1, "not-played": 0})

    def test_a_neighbouring_clip_that_stopped_before_reaching_the_stop_does_not_count(self):
        # The same, but #0088's clip played 4 s: it stopped 6 s short of #0089's last word.
        tables = self.tables(edit_package=widen_clip("0088", end=1226.0),
                             edit_answers=on_record("2ce7ac01", clip_played_seconds=0))
        row = self.stop(tables, "0089")
        self.assertEqual((row["listening"], row["heard_in_clip_of"], row["counts_in"]),
                         ("not-played", None, "not-played"))

    def test_a_neighbouring_clip_played_exactly_to_the_stop_s_end_reaches_it(self):
        # 1223.054 - 1212.703 is 10.351000000000113 in floating point. Times are in milliseconds,
        # so the reach is 10.351 s, and a clip played that long reaches the stop (real case:
        # Cc. Ādi 4.256-258 #0572, 7.2 s played against 7.2000000000000455).
        tables = self.tables(edit_package=widen_clip("0088", end=1226.0),
                             edit_answers=both(on_record("2ce7ac01", clip_played_seconds=0),
                                               on_record("c1629c6e", clip_played_seconds=10.351)))
        self.assertEqual(self.stop(tables, "0089")["listening"], "neighbouring-clip")

    def test_the_answer_just_before_is_found_by_time_not_by_the_text_of_the_time(self):
        # 08:01:38.55 is after 08:01:38.5, though as text it sorts first. So #0088's answer is
        # not the one just before #0089's, and its widened, well-played clip does not count.
        tables = self.tables(edit_package=widen_clip("0088", end=1226.0),
                             edit_answers=both(
                                 on_record("2ce7ac01", clip_played_seconds=0,
                                           answered_at="2026-11-02T08:01:38.5Z"),
                                 on_record("c1629c6e", clip_played_seconds=11.0,
                                           answered_at="2026-11-02T08:01:38.55Z")))
        self.assertEqual(self.stop(tables, "0089")["listening"], "not-played")

    def test_a_stop_outside_the_clip_answered_before_it_was_not_heard(self):
        tables = self.tables(edit_answers=both(on_record("2ce7ac01", clip_played_seconds=0),
                                               on_record("c1629c6e", clip_played_seconds=60.0)))
        self.assertEqual(self.stop(tables, "0089")["listening"], "not-played")

    def test_a_stop_nobody_played_stays_out_of_the_figures_in_its_own_count(self):
        plain = self.tables("plain")
        tables = self.tables("silent", edit_answers=on_record("2ce7ac01", clip_played_seconds=0))
        row = self.stop(tables, "0089")
        sanskrit, before = self.lecture(tables, "sanskrit"), self.lecture(plain, "sanskrit")
        self.assertGreater(row["words_settled"], 0)
        self.assertEqual((sanskrit["not_played_stops"], sanskrit["not_played_words"],
                          sanskrit["not_played_el_errors"]),
                         (1, row["words_settled"], row["el_errors"] or 0))
        self.assertEqual(sanskrit["lecturer_words"],
                         before["lecturer_words"] - row["words_settled"])
        self.assertEqual(sanskrit["words_heard"], before["words_heard"])    # the import's total
        self.assertEqual(tables["manifest"]["listening"],
                         {"own-clip": 6, "neighbouring-clip": 0, "not-played": 1})
        by_language = {e["language"]: e for e in tables["languages"]["languages"]}
        self.assertEqual(by_language["sanskrit"]["not_played_stops"], 1)

    def test_not_played_comes_after_timing_in_doubt_and_before_not_the_lecturer(self):
        silent = on_record("8e64ff64", clip_played_seconds=0)      # #0130, "not the lecturer"
        row = self.stop(self.tables("silent", edit_answers=silent), "0130")
        self.assertEqual((row["listening"], row["counts_in"]), ("not-played", "not-played"))
        doubted = self.tables("doubted", edit_answers=silent,
                              timing_in_doubt=self.timing_list(("v1", "0130")))
        self.assertEqual(self.stop(doubted, "0130")["counts_in"], "timing-in-doubt")

    def test_a_stop_with_no_answer_that_counts_has_no_listening(self):
        row = self.stop(self.tables(), "0176")
        for field in ("listening", "answers_given", "active_seconds_total", "active_seconds_first",
                      "played_seconds", "heard_in_clip_of"):
            self.assertIsNone(row[field], field)

    def test_an_answer_without_a_record_of_listening_is_refused_not_guessed(self):
        def drop(lines):
            return [json.dumps({k: v for k, v in json.loads(line).items()
                                if k != "clip_played_seconds"}) if "2ce7ac01" in line else line
                    for line in lines]
        with self.assertRaisesRegex(ValueError, "refused.*clip_played_seconds"):
            self.tables(edit_answers=drop)


class CompletenessTests(TableTests):
    """A stop is complete when the app lists an answer for it and rule D1 holds (answers 1.2).

    On a stop labelled `unknown` the answer that counts must name the language, `not-sure`
    included; a "not the lecturer" answer is exempt (Mukul, 8 December 2026). The tables' word
    `complete` was the app's alone before.
    """

    def unknown(self, name, edit_answers=None, **options):
        return self.tables(name, label_first_stop_unknown, edit_answers,
                           everything_answered, **options)

    def test_an_unknown_stop_answered_without_a_language_leaves_the_lecture_incomplete(self):
        tables = self.unknown("silent")
        row = self.stop(tables, "0001")
        self.assertEqual((row["state"], row["language_missing"], row["complete"]),
                         ("answered", True, False))
        self.assertTrue(all(s["complete"] for s in tables["stops"] if s["stop"] != "0001"))
        self.assertFalse(any(lecture["complete"] for lecture in tables["lectures"]))
        self.assertEqual(self.lecture(tables, "unknown")["stops_missing_language"], 1)
        by_language = {e["language"]: e for e in tables["languages"]["languages"]}
        self.assertEqual(by_language["unknown"]["stops_missing_language"], 1)

    def test_with_a_language_the_lecture_is_complete(self):
        tables = self.unknown("named", on_stop("0001", heard("english")))
        self.assertTrue(all(lecture["complete"] for lecture in tables["lectures"]))
        self.assertEqual(self.lecture(tables, "unknown")["stops_missing_language"], 0)

    def test_not_sure_completes_it_and_the_stop_stays_under_unknown(self):
        tables = self.unknown("not-sure", on_stop("0001", heard("not-sure", "1.2")),
                              unknown_as_heard=True)
        row = self.stop(tables, "0001")
        self.assertEqual((row["heard_language"], row["counted_as"], row["complete"]),
                         ("not-sure", "unknown", True))
        self.assertTrue(all(lecture["complete"] for lecture in tables["lectures"]))
        self.assertNotIn("not-sure", {lecture["language"] for lecture in tables["lectures"]})

    def test_not_the_lecturer_completes_it_without_a_language(self):
        tables = self.unknown("elsewhere", on_record(
            "6761ac77", answer={"kind": "not-lecturer", "heard": "questioner-or-other-speaker"}))
        self.assertEqual(self.stop(tables, "0001")["language_missing"], False)
        self.assertTrue(all(lecture["complete"] for lecture in tables["lectures"]))

    def test_a_stop_waiting_for_a_decision_still_leaves_the_lecture_incomplete(self):
        tables = self.tables()
        self.assertEqual(self.stop(tables, "0176")["complete"], False)
        self.assertFalse(any(lecture["complete"] for lecture in tables["lectures"]))


class LanguageGivenTests(TableTests):
    """Which answer of the chain first gave the language that counts, and whether its clip played.

    Answering a stop again is the second round (Mukul, 8 December 2026: the reviewer may give the
    language in the first round or the second), so the row says when the language came.
    """

    def given(self, *edits):
        row = self.stop(self.tables(edit_answers=both(*edits)), "0088")
        return (row["heard_language"], row["language_given_at"],
                row["language_given_with_clip_played"])

    def test_given_with_the_second_answer_while_its_clip_played(self):
        self.assertEqual(self.given(on_record("2e9c55dd", spoken_language="sanskrit")),
                         ("sanskrit", 2, True))

    def test_given_with_the_second_answer_without_playing(self):
        self.assertEqual(self.given(on_record("2e9c55dd", spoken_language="sanskrit",
                                              clip_played_seconds=0)), ("sanskrit", 2, False))

    def test_given_first_and_kept_is_the_first_answer(self):
        self.assertEqual(self.given(on_record("c1629c6e", spoken_language="sanskrit"),
                                    on_record("2e9c55dd", spoken_language="sanskrit",
                                              clip_played_seconds=0)), ("sanskrit", 1, True))

    def test_no_language_named_gives_nulls(self):
        self.assertEqual(self.given(), (None, None, None))


BOTH_FINE = "dc294336-b667-5762-b36e-8f091845e2e8"      # #0012's answer: "both are right"


def respell_0012(published: str, elevenlabs: list[str], elevenlabs_after: list[str] | None = None):
    """A package edit: #0012's published word and ElevenLabs's words, so the "both fine" stop
    charges an error."""
    def edit(package):
        stop = next(s for s in package["stops"] if s["id"].endswith("#0012"))
        versions = {v["source"]: v for v in stop["versions"]}
        versions["published"]["words"][0]["text"] = published
        for word in package["transcript"]["words"]:
            if word["stop"] == stop["id"]:
                word["text"] = published
        step = round((stop["end"] - 325.3) / len(elevenlabs), 3)
        versions["elevenlabs"]["words"] = [
            {"text": text, "start": round(325.3 + k * step, 3),
             "end": round(325.3 + (k + 1) * step, 3)} for k, text in enumerate(elevenlabs)]
        if elevenlabs_after is not None:
            versions["elevenlabs"]["after"] = elevenlabs_after
    return edit


class StrictFirstTests(TableTests):
    """Strict first (plan 2s; Mukul, 9 December 2026, evening): the review figure charges every
    difference left after the scorer's normalisation, forgives only the word list and an
    identical word just outside a "both fine" stop, and labels the rest. `el_errors` is what the
    figure charges; `el_errors_import` the import's count, which the import's own results are
    checked against; `el_errors_strict` the count with nothing forgiven."""

    def word_list(self, *entries, version=1):
        path = self.folder / f"words-{len(list(self.folder.glob('words-*')))}.json"
        path.write_text(json.dumps({"schema": "forgiven-words/1", "version": version,
                                    "entries": list(entries), "removed": []}), encoding="utf-8")
        return read_word_list(path)

    def sent_back(self, *rows):
        path = self.folder / f"sent-back-{len(list(self.folder.glob('sent-back-*')))}.tsv"
        lines = ["lecture\tversion\tstop\trecord"]
        lines += [f"{LECTURE}\t{version}\t{serial}\t{record}" for version, serial, record in rows]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def test_the_pairs_file_names_a_stop_once_however_often_the_pair_comes_in_it(self):
        # In the 7 December export krsna/krishna came twice in one stop, and its row read
        # "#0033 #0033". `times` counts the occurrences; `stops` names the stops.
        piece = {"settled": "krsna", "elevenlabs": "krishna", "errors": 1, "label": "spelling",
                 "english": None, "awaiting": True}
        first = {"lecture": LECTURE, "stop": "0033", "counted_as": "sanskrit"}
        second = dict(first, stop="0040")
        found = eval_tables.awaiting_table([(first, piece, "x"), (first, piece, "x"),
                                            (second, piece, "y")])
        self.assertEqual((found[0]["errors"], found[0]["times"], found[0]["lectures"]), (3, 3, 1))
        self.assertEqual(found[0]["stops"], f"{LECTURE} #0033 #0040")

    def test_a_romanisation_the_scorer_accepts_is_charged_and_awaits_review(self):
        # The example's own #0012: published `Kṛṣṇa`, ElevenLabs `Krishna`, answered "both fine".
        # The import's allowance counts no error; strict first charges one.
        tables = self.tables()
        row = self.stop(tables, "0012")
        self.assertEqual((row["settled"], row["elevenlabs"]), ("Kṛṣṇa", "Krishna"))
        self.assertEqual((row["el_errors_import"], row["el_errors_strict"], row["el_errors"],
                          row["el_errors_forgiven"], row["el_errors_awaiting"]), (0, 1, 1, 0, 1))
        self.assertEqual(row["forgiven"], [])
        self.assertEqual(row["charged"], [
            {"label": "spelling", "settled": "krsna", "elevenlabs": "krishna", "errors": 1,
             "english": None, "awaiting": True}])
        english = self.lecture(tables, "english")
        self.assertEqual(english["lecturer_el_errors"], english["lecturer_el_errors_import"] + 1)
        self.assertEqual(english["lecturer_el_charged_spelling"], 1)

    def test_a_spelling_is_charged_and_the_identical_word_outside_the_stop_forgiven(self):
        # Published `Krsna`; ElevenLabs `Krishna consciousness`, the published text's next word.
        tables = self.tables(edit_package=respell_0012(
            "Krsna", ["Krishna", "consciousness"], ["and", "in", "other", "words,", "desiring"]))
        row = self.stop(tables, "0012")
        self.assertEqual((row["el_errors_import"], row["el_errors_strict"],
                          row["el_errors_forgiven"], row["el_errors"]), (2, 2, 1, 1))
        self.assertEqual(row["forgiven"], [
            {"kind": "window", "settled": "", "elevenlabs": "consciousness", "errors": 1}])
        self.assertEqual([(p["label"], p["awaiting"]) for p in row["charged"]],
                         [("spelling", True)])
        english = self.lecture(tables, "english")
        self.assertEqual((english["lecturer_el_forgiven"], english["lecturer_el_forgiven_window"],
                          english["lecturer_el_forgiven_listed"]), (1, 1, 0))
        self.assertEqual(english["lecturer_el_errors_strict"],
                         english["lecturer_el_errors"] + english["lecturer_el_forgiven"])
        by_language = {e["language"]: e for e in tables["languages"]["languages"]}
        self.assertEqual(by_language["english"]["lecturer_el_forgiven"], 1)

    def test_a_different_word_is_charged_and_does_not_await_review(self):
        tables = self.tables(edit_package=respell_0012("Krsna", ["Christ"]))
        row = self.stop(tables, "0012")
        self.assertEqual((row["el_errors_import"], row["el_errors"], row["forgiven"],
                          row["el_errors_awaiting"]), (1, 1, [], 0))
        self.assertEqual(row["charged"], [
            {"label": "different", "settled": "krsna", "elevenlabs": "christ", "errors": 1,
             "english": None, "awaiting": False}])

    def test_an_english_word_labels_a_pair_and_names_the_word(self):
        tables = self.tables(edit_package=respell_0012("then", ["than"]))
        row = self.stop(tables, "0012")
        self.assertEqual(row["charged"], [
            {"label": "english", "settled": "then", "elevenlabs": "than", "errors": 1,
             "english": "then", "awaiting": True}])
        self.assertEqual(self.lecture(tables, "english")["lecturer_el_charged_english"], 1)

    def test_every_error_is_forgiven_or_charged_under_one_label(self):
        tables = self.tables(edit_package=respell_0012("then", ["than"]))
        for row in tables["stops"]:
            if row["el_errors"] is None:
                continue
            self.assertEqual(sum(p["errors"] for p in row["forgiven"] + row["charged"]),
                             row["el_errors_strict"], row["stop"])
            self.assertEqual(row["el_errors"], row["el_errors_strict"] - row["el_errors_forgiven"])
        english = self.lecture(tables, "english")
        self.assertEqual(sum(english[f"lecturer_el_charged_{label}"] for label in LABELS),
                         english["lecturer_el_errors"])

    def test_the_lecture_and_language_rows_carry_what_awaits_review(self):
        # #0040 (Sanskrit) holds `yaś / yasya` (1 error) and `karmabhiḥ / karma bhih` (2 errors,
        # one pair). Respelling #0012 (English) to `yaś / yasya` puts that pair at a second stop,
        # in another language.
        tables = self.tables(edit_package=respell_0012("yaś", ["yasya"]))
        for language, expected in (("english", (1, 1)), ("sanskrit", (3, 2))):
            lecture = self.lecture(tables, language)
            awaiting = [p for row in tables["stops"] if row["counts_in"] == "lecturer"
                        and row["counted_as"] == language for p in row["charged"] or []
                        if p["awaiting"]]
            self.assertEqual(lecture["lecturer_awaiting_errors"],
                             sum(p["errors"] for p in awaiting))
            self.assertEqual(lecture["lecturer_awaiting_pairs"],
                             len({(p["settled"], p["elevenlabs"]) for p in awaiting}))
            self.assertEqual((lecture["lecturer_awaiting_errors"],
                              lecture["lecturer_awaiting_pairs"]), expected, language)
        by_language = {e["language"]: e for e in tables["languages"]["languages"]}
        self.assertEqual((by_language["sanskrit"]["lecturer_awaiting_errors"],
                          by_language["sanskrit"]["lecturer_awaiting_pairs"]), (3, 2))
        # Distinct pairs do not add up: `yas / yasya` is one pair in two languages.
        self.assertEqual(tables["manifest"]["awaiting_review"], {"errors": 4, "pairs": 2})

    def test_the_pairs_awaiting_review_are_listed_one_row_a_pair(self):
        tables = self.tables(edit_package=respell_0012("yaś", ["yasya"]))
        self.assertEqual([(p["settled"], p["elevenlabs"]) for p in tables["awaiting"]],
                         [("yas", "yasya"), ("karmabhih", "karma bhih")])
        pair = tables["awaiting"][0]
        self.assertEqual((pair["errors"], pair["times"], pair["label"], pair["english"],
                          pair["languages"], pair["lectures"], pair["stops"]),
                         (2, 2, "spelling", "", "english 1, sanskrit 1", 1,
                          f"{LECTURE} #0012 #0040"))
        # The verse finder reads `yaś` and `yasya` as the same: why a person accepts each entry.
        self.assertEqual(pair["verse_finder"], "same: s")
        self.assertIn("[yaś]", pair["example"])
        self.assertIn("[yasya]", pair["example"])
        self.assertEqual(tables["awaiting"][1]["label"], "joined")
        text = serialise(tables)["awaiting-review.tsv"].decode("utf-8")
        lines = text.splitlines()
        self.assertEqual(lines[0].split("\t"), list(eval_tables.AWAITING_COLUMNS))
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1].split("\t")[:4], ["yas", "yasya", "2", "2"])

    def test_a_pair_at_a_stop_outside_the_figure_is_not_listed(self):
        tables = self.tables(timing_in_doubt=self.timing_list(("v1", "0012")))
        self.assertEqual([(p["settled"], p["times"], p["stops"]) for p in tables["awaiting"]],
                         [("karmabhih", 1, f"{LECTURE} #0040"), ("yas", 1, f"{LECTURE} #0040")])
        self.assertIn("krsna", [p["settled"] for p in self.tables("all")["awaiting"]])

    def test_the_rules_and_the_english_list_are_named_in_the_manifest(self):
        manifest = self.tables()["manifest"]
        self.assertEqual(manifest["inputs"]["english_words"], TEST_ENGLISH.manifest())
        rules = manifest["rules"]
        self.assertFalse(rules["scorer_allowance"])
        self.assertEqual(rules["forgiven_kinds"], list(KINDS))
        self.assertEqual(rules["labels"], list(LABELS))
        for key in ("strict_first", "window", "awaiting_review"):
            self.assertIn(key, rules)

    def test_an_export_is_refused_without_the_english_list(self):
        with self.assertRaisesRegex(ValueError, "English"):
            self.tables(english=None)

    def test_the_import_s_own_results_are_still_what_the_rows_are_checked_against(self):
        # build() refuses rows that do not add up to the import; charging strictly must not
        # trip it.
        tables = self.tables()
        self.assertEqual(self.stop(tables, "0012")["el_errors"], 1)
        self.assertEqual(self.lecture(tables, "english")["el_errors_import"], 9)

    def test_away_from_a_both_fine_stop_differences_are_labelled_too(self):
        row = self.stop(self.tables(), "0088")          # chose-version, `we'll` for `you'll`
        self.assertEqual((row["el_errors_import"], row["el_errors_strict"], row["el_errors"],
                          row["el_errors_forgiven"], row["forgiven"]), (1, 1, 1, 0, []))
        self.assertEqual([(p["label"], p["settled"], p["elevenlabs"]) for p in row["charged"]],
                         [("different", "you", "we")])

    def test_a_stop_with_nothing_settled_has_no_counts(self):
        row = self.stop(self.tables(), "0176")
        for field in ("el_errors_import", "el_errors_strict", "el_errors_forgiven",
                      "el_errors_awaiting", "forgiven", "charged"):
            self.assertIsNone(row[field], field)

    def test_the_word_list_forgives_at_any_stop_and_its_version_is_in_the_manifest(self):
        # `yaś / yasya` at #0012, answered "both fine", and at #0040, answered otherwise.
        listed = self.word_list({"spellings": ["yas", "yasya"], "accepted_by": "supervisor",
                                 "accepted_on": "2026-12-09", "evidence": "a test"}, version=3)
        tables = self.tables(edit_package=respell_0012("yaś", ["yasya"]), word_list=listed)
        for serial, left in (("0012", (0, 0)), ("0040", (3, 2))):
            row = self.stop(tables, serial)
            self.assertEqual(row["forgiven"], [
                {"kind": "listed", "settled": "yas", "elevenlabs": "yasya", "errors": 1}])
            self.assertEqual((row["el_errors"], row["el_errors_awaiting"]), left, serial)
        for language in ("english", "sanskrit"):
            self.assertEqual(self.lecture(tables, language)["lecturer_el_forgiven_listed"], 1)
        self.assertEqual([(p["settled"], p["elevenlabs"]) for p in tables["awaiting"]],
                         [("karmabhih", "karma bhih")])
        self.assertEqual(tables["manifest"]["inputs"]["word_list"],
                         {"file": listed.file, "version": 3, "sha256": listed.sha256,
                          "entries": 1, "english_checked": False, "warnings": [],
                          "different": 0, "held": 0})

    def test_the_empty_word_list_is_named_by_its_version(self):
        tables = self.tables(word_list=self.word_list())
        self.assertEqual((tables["manifest"]["inputs"]["word_list"]["version"],
                          tables["manifest"]["inputs"]["word_list"]["entries"]), (1, 0))

    def test_without_a_word_list_the_manifest_says_none_was_read(self):
        self.assertEqual(self.tables()["manifest"]["inputs"]["word_list"],
                         {"file": None, "version": None, "sha256": None, "entries": 0,
                          "english_checked": False, "warnings": [], "different": 0, "held": 0})

    def test_a_stop_sent_back_sits_out_of_the_figure_in_its_own_count(self):
        edit = respell_0012("Krsna", ["Christ"])
        plain = self.tables("plain", edit_package=edit)
        tables = self.tables("sent", edit_package=edit,
                             sent_back=self.sent_back(("v1", "0012", BOTH_FINE)))
        row = self.stop(tables, "0012")
        self.assertEqual((row["counts_in"], row["el_errors"], row["forgiven"]),
                         ("sent-back", 1, []))
        english, before = self.lecture(tables, "english"), self.lecture(plain, "english")
        self.assertEqual((english["sent_back_stops"], english["sent_back_words"],
                          english["sent_back_el_errors"]), (1, 1, 1))
        self.assertEqual((english["lecturer_stops"], english["lecturer_el_words"],
                          english["lecturer_el_errors"]),
                         (before["lecturer_stops"] - 1, before["lecturer_el_words"] - 1,
                          before["lecturer_el_errors"] - 1))
        self.assertEqual(tables["manifest"]["sent_back"],
                         {"listed": 1, "in_this_export": 1, "answered_again": 0})
        by_language = {e["language"]: e for e in tables["languages"]["languages"]}
        self.assertEqual(by_language["english"]["sent_back_stops"], 1)

    def test_a_stop_sent_back_forgives_no_window(self):
        edit = respell_0012("Krsna", ["Krishna", "consciousness"],
                            ["and", "in", "other", "words,", "desiring"])
        tables = self.tables(edit_package=edit,
                             sent_back=self.sent_back(("v1", "0012", BOTH_FINE)))
        row = self.stop(tables, "0012")
        self.assertEqual((row["counts_in"], row["el_errors_forgiven"], row["el_errors"]),
                         ("sent-back", 0, 2))

    def test_a_stop_sent_back_and_answered_again_comes_back(self):
        tables = self.tables(sent_back=self.sent_back(("v1", "0012", "an-earlier-answer")))
        self.assertEqual(self.stop(tables, "0012")["counts_in"], "lecturer")
        self.assertEqual(tables["manifest"]["sent_back"],
                         {"listed": 1, "in_this_export": 1, "answered_again": 1})

    def test_timing_in_doubt_comes_before_sent_back(self):
        tables = self.tables(sent_back=self.sent_back(("v1", "0012", BOTH_FINE)),
                             timing_in_doubt=self.timing_list(("v1", "0012")))
        self.assertEqual(self.stop(tables, "0012")["counts_in"], "timing-in-doubt")

    def test_a_sent_back_list_naming_a_stop_not_answered_both_fine_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*0088"):
            self.tables(sent_back=self.sent_back(
                ("v1", "0088", "2e9c55dd-2741-52e1-bcb5-97c6b2922542")))

    def test_a_sent_back_list_from_another_package_version_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*v7"):
            self.tables(sent_back=self.sent_back(("v7", "0012", BOTH_FINE)))

    def test_a_sent_back_list_naming_a_stop_the_package_does_not_have_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*9999"):
            self.tables(sent_back=self.sent_back(("v1", "9999", BOTH_FINE)))

    def test_without_a_sent_back_list_the_manifest_says_none_was_read(self):
        tables = self.tables()
        self.assertIsNone(tables["manifest"]["inputs"]["sent_back"])
        self.assertFalse(any(row["counts_in"] == "sent-back" for row in tables["stops"]))


if __name__ == "__main__":
    unittest.main()
