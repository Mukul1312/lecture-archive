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

from scripts.eval_tables import build, code_sha256, confidence, near_indic, serialise, write
from scripts.review_import import import_lecture, tokens

EXAMPLES = Path("contracts/review/examples/valid")
LECTURE = "bg-3-37-the-duty-of-a-human-being-brisbane"
REVISION = "0" * 40
NOW = "2026-12-08T00:00:00Z"


def example_export(folder: Path, edit_package=None, edit_answers=None) -> tuple[Path, Path]:
    """The format's example pair as (export folder, packages folder), optionally edited.

    After an edit every hash is renamed, so the pair still passes the import's checks.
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


def heard(language: str):
    """An answers edit: the reviewer names the language heard (`mixed` needs format 1.1)."""
    return lambda line: (line.replace('"schema": "review-answers/1.0"',
                                      '"schema": "review-answers/1.1"')
                         .replace('"app_revision"',
                                  f'"spoken_language": "{language}", "app_revision"'))


class TableTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def tables(self, name="plain", edit_package=None, edit_answers=None, **options):
        export, packages = example_export(self.folder / name, edit_package, edit_answers)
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
            self.assertEqual((row["words_heard"], row["share_heard"], row["el_errors"],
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
        self.assertEqual(english["el_errors"], 9)               # the import charges all nine
        self.assertEqual(english["lecturer_el_errors"], 1)      # one is the lecturer's
        self.assertEqual((english["lecturer_el_wrong"], english["lecturer_el_missing"],
                          english["lecturer_el_extra"]), (2, 0, 0))    # strict: Krishna too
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
        self.assertEqual((english["lecturer_words"], english["lecturer_el_errors"]), (14, 0))
        self.assertEqual((english["words_heard"], english["el_errors"]), (21, 9))   # the import's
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
                         (["mukul", "mukul-dualite"], False))


class LanguageTableTests(TableTests):
    def test_the_archive_table_holds_counts_and_a_reason_never_a_rate(self):
        tables = self.tables()
        by_language = {entry["language"]: entry for entry in tables["languages"]["languages"]}
        english = by_language["english"]
        self.assertEqual((english["lectures"], english["lectures_complete"],
                          english["words_heard"], english["el_errors"],
                          english["not_lecturer_stops"]), (1, 0, 21, 9, 1))
        for entry in by_language.values():
            self.assertEqual((entry["figure"], entry["reason"]), (None, "estimator not built"))
            self.assertFalse([key for key in entry if "rate" in key or "accuracy" in key])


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
        self.assertEqual(sorted(first), ["languages.json", "lectures.jsonl", "manifest.json",
                                         "stops.jsonl"])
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


if __name__ == "__main__":
    unittest.main()
