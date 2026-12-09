"""What the evaluation's pages show, worked from small hand-made tables.

The strongest tests are where a page could mislead: an estimate made from other tables must be
refused, not shown; no figure may combine languages; the marks, pairs and runs must add up to
the tables' strict columns (rule 6); a clip that is not its stop's window must be refused, and a
stop past the end of its tape must be reported (rule 8); no reviewer's id may reach a page (rule
11). The strict counts below were worked by hand, not by the code under test.
"""

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.eval_app import views
from scripts.word_errors import split

LECTURE, QUIET = "lec", "quiet"


def stop(serial: str, start: float, **fields) -> dict:
    """A stop row as `scripts.eval_tables` writes it."""
    row = {
        "lecture": LECTURE, "stop": serial, "package_version": 2, "kind": "agreement-sample",
        "language": "english", "heard_language": None, "counted_as": "english",
        "start": start, "end": start + 2, "clip_start": start - 1, "clip_end": start + 3,
        "state": "answered", "answer": "confirmed", "by_role": "reviewer",
        "by_id": "reviewer-04", "active_seconds": 6.0, "answered_at": "2026-12-01T10:00:00Z",
        "trial": True, "trial_answer": False, "timing_in_doubt": False, "counts_in": "lecturer",
        "listening": "own-clip", "heard_in_clip_of": None,
        "published": None, "elevenlabs": None, "settled": None, "words_asked": 0,
        "words_settled": None, "el_errors": None, "el_errors_import": None,
        "el_errors_forgiven": None, "el_errors_awaiting": None, "forgiven": None, "charged": None,
        "el_errors_strict": None, "el_wrong": None,
        "el_missing": None, "el_extra": None, "letters_settled": None, "el_letter_errors": None,
        "pub_errors": None, "difference": None, "near_indic": None, "confidence_min": None,
        "confidence_mean": None,
    }
    row.update(fields)
    return row


def unanswered(serial: str, start: float, lecture: str = LECTURE) -> dict:
    return stop(serial, start, lecture=lecture, state="open", answer=None, by_role=None,
                by_id=None, active_seconds=None, trial_answer=None, counts_in=None,
                elevenlabs="one two", published="one two")


STOPS = [
    # Hyphen, comma and diacritics: four tokens a side, `sutras`/`sutra` and `krsna`/`krishna`
    # differ.
    stop("0001", 1.0, settled="Vedānta-sūtras, said Kṛṣṇa.", published="Vedānta-sūtras, said Kṛṣṇa.",
         elevenlabs="vedanta sutra said krishna", words_settled=4, el_errors=1, el_wrong=2,
         el_missing=0, el_extra=0, pub_errors=0),
    # Two words written where nothing was said: the first `holy` (ties put it in front) and `is`.
    stop("0002", 4.0, settled="the holy name", published="the holy name",
         elevenlabs="the holy holy name is", words_settled=3, el_errors=2, el_wrong=0,
         el_missing=0, el_extra=2, pub_errors=0),
    # Two said words not written, in one run.
    stop("0003", 7.0, settled="chant the holy name", published="chant the holy name",
         elevenlabs="chant name", words_settled=4, el_errors=2, el_wrong=0, el_missing=2,
         el_extra=0, pub_errors=0),
    # Not the lecturer: settled empty, every ElevenLabs word extra, outside the figure.
    stop("0004", 10.0, settled="", answer="not-lecturer", counts_in="not-lecturer",
         elevenlabs="hello there", words_settled=0, el_errors=2, el_wrong=0, el_missing=0,
         el_extra=2),
    unanswered("0005", 20.0),
    unanswered("0006", 23.0),
    # Sanskrit, the owner's trial.
    stop("0007", 30.0, language="unknown", heard_language="sanskrit", counted_as="sanskrit",
         settled="kṛṣṇa caitanya", elevenlabs="krishna chaitanya", by_role="owner",
         by_id="mukul", trial_answer=True, words_settled=2, el_errors=0, el_wrong=2,
         el_missing=0, el_extra=0),
    unanswered("0001", 2.0, lecture=QUIET),
]


def lecture_row(lecture: str, language: str, **fields) -> dict:
    row = {"lecture": lecture, "title": "A Lecture" if lecture == LECTURE else "A Quiet One",
           "minutes": 1.0, "language": language, "stops_total": 0, "stops_done": 0,
           "complete": False, "words_total": 0, "words_unasked": 0, "words_heard": 0,
           "share_heard": None, "lecturer_el_words": 0, "lecturer_el_errors": 0,
           "lecturer_el_error_rate": None, "not_lecturer_stops": 0, "timing_in_doubt_stops": 0,
           "stops_done_owner_trial": 0, "lecturer_awaiting_errors": 0,
           "lecturer_awaiting_pairs": 0, "trial": True}
    row.update(fields)
    return row


LECTURES = [
    lecture_row(LECTURE, "english", stops_total=6, stops_done=4, words_total=20, words_heard=13,
                share_heard=0.65, lecturer_el_words=11, lecturer_el_errors=5,
                not_lecturer_stops=1, lecturer_awaiting_errors=2, lecturer_awaiting_pairs=1),
    lecture_row(LECTURE, "sanskrit", stops_total=1, stops_done=1, complete=True, words_total=2,
                words_heard=2, share_heard=1.0, lecturer_el_words=2, lecturer_el_errors=0,
                stops_done_owner_trial=1),
    lecture_row(QUIET, "english", stops_total=1, words_total=2),
]


def figure(rate=None, low=None, high=None, errors=0, words=0, lectures=1, reason=None,
           interval_reason=None, awaiting=None) -> dict:
    """An estimate's figure. `awaiting` is (errors, pairs, stops, the lowest figure); tables 0.5
    give every figure one, and an estimate of older tables none."""
    out = {"rate": rate, "rate_reason": reason, "low": low, "high": high,
           "interval_reason": interval_reason, "level": 0.95, "errors": errors, "words": words,
           "lectures": lectures}
    if awaiting is not None:
        waiting, pairs, stops, lowest = awaiting
        out["awaiting_review"] = {"errors": waiting, "pairs": pairs, "stops": stops,
                                  "if_all_accepted": lowest}
    return out


def language(name: str, main: dict, lectures: list[dict]) -> dict:
    # One "both are right" stop charging 2 errors: taken off, 2 fewer remain.
    if_not = dict(main, errors=max(0, main["errors"] - 2))
    return {
        "language": name, "figure": main, "whole_lectures_only": main,
        "answered_both_are_right": {"stops": 1, "stops_charging_an_error": 1, "errors": 2,
                                    "figure_if_not_errors": if_not},
        "pass_mark": None, "pass_mark_reason": "no pass mark has been set for this language",
        # The parts add up to the 20 words in the lectures, as the estimator's do.
        "words": {"in_the_lectures": 20, "in_the_figure": main["words"],
                  "no_stop_asks_about": 18 - main["words"], "in_stops_with_nothing_settled": 2,
                  "timing_in_doubt": 0, "no_elevenlabs_version": 0,
                  "left_out_as_the_owners_trial": 0,
                  "in_the_figure_from_the_owners_trial": 0, "share_in_the_figure": 0.55},
        "outside_the_figure": {
            "not_the_lecturer": {"stops": 1, "elevenlabs_words": 2},
            "timing_in_doubt": {"stops": 0, "answered": 0, "words": 0, "elevenlabs_errors": 0},
            "nothing_settled": {"stops": 2, "unanswered": 2, "answered_without_text": 0}},
        "leaves_out": [f"{name}: what the claim leaves out"],
        "lectures": lectures,
    }


def estimate_for(folder: Path) -> dict:
    return {
        "schema": "eval-estimate/0.1", "export": "2026-12-01T000000Z", "trial": True,
        "tables": {name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
                   for name in views.TABLES},
        "rules": {"claim": "these-lectures", "owner_trial_answers": "count",
                  "unknown_stops_counted_as_heard": True, "trial_ids_confirmed": False,
                  "error": "the import's count", "rate": "errors over words",
                  "interval": "the lecture is the unit", "level": 0.95,
                  "minimum_words_for_a_rate": 100, "minimum_lectures_for_an_interval": 3},
        "reading": {"rate": "A count, not a sample."},
        "interval_check": [{"held": 0.93, "trials": 10}, {"held": 0.95, "trials": 10}],
        "languages": [
            # Two of English's five errors, one pair at one stop, await review: 3 if accepted.
            language("english", figure(0.4545, 0.30, 0.60, errors=5, words=11, awaiting=(
                2, 1, 1, figure(0.2727, 0.15, 0.40, errors=3, words=11))),
                     [{"lecture": LECTURE, "answered": "part", "errors": 5, "words": 11,
                       "rate": 0.4545, "rate_without_it": None, "awaiting_errors": 2,
                       "awaiting_pairs": 1, "rate_if_all_accepted": 0.2727}]),
            language("sanskrit", figure(errors=0, words=2, reason="too few words: 2 words",
                                        awaiting=(0, 0, 0, figure(
                                            errors=0, words=2, reason="too few words: 2 words"))),
                     [{"lecture": LECTURE, "answered": "whole", "errors": 0, "words": 2,
                       "rate": None, "rate_without_it": None, "awaiting_errors": 0,
                       "awaiting_pairs": 0, "rate_if_all_accepted": None}]),
            language("odia", figure(errors=0, words=0, lectures=0,
                                    reason="too few words: 0 words",
                                    awaiting=(0, 0, 0, figure(errors=0, words=0, lectures=0,
                                                              reason="too few words: 0 words"))),
                     []),
        ],
    }


def write_tables(folder: Path, stops=STOPS, lectures=LECTURES, estimate=True,
                 packages: dict | None = None, schema: str = "eval-tables/0.5",
                 minimum: int = 100) -> None:
    """`packages` is the manifest's record of the packages the tables were made from:
    `<lecture>/v<version>.json` to its SHA-256. `minimum` is the words a rate needs."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "stops.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in stops), encoding="utf-8")
    (folder / "lectures.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in lectures), encoding="utf-8")
    manifest = {"schema": schema, "export": "2026-12-01T000000Z", "trial": True,
                "rows": {"stops": len(stops), "lectures": len(lectures), "languages": 2},
                "rules": {"minimum_words_for_a_rate": minimum}, "counters_disagree": 0}
    if packages is not None:
        manifest["inputs"] = {"packages": packages}
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    if estimate:
        (folder / "estimate.json").write_text(json.dumps(estimate_for(folder)), encoding="utf-8")


def write_clips(root: Path, tape_seconds: float = 60.0, wrong_window: str | None = None) -> None:
    folder = root / LECTURE
    folder.mkdir(parents=True)
    clips = []
    for row in STOPS:
        if row["lecture"] != LECTURE:
            continue
        start = row["clip_start"] + (0.5 if row["stop"] == wrong_window else 0.0)
        clips.append({"stop": row["stop"], "file": f"{row['stop']}.flac", "start": start,
                      "end": row["clip_end"]})
        (folder / f"{row['stop']}.flac").write_bytes(b"fLaC")
    (folder / "clips.json").write_text(json.dumps(
        {"schema": "eval-clips/0.1", "source": {"seconds": tape_seconds}, "clips": clips}),
        encoding="utf-8")


class Folder(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.folder = self.root / "eval" / "2026-12-01T000000Z"
        self.clips = self.root / "clips"

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)


class Loading(Folder):
    def test_loads_tables_and_their_estimate(self):
        write_tables(self.folder)
        tables = views.load(self.folder)
        self.assertEqual(len(tables.stops), len(STOPS))
        self.assertIsNotNone(tables.estimate)
        self.assertIsNone(tables.no_estimate)

    def test_refuses_an_estimate_made_before_the_tables_changed(self):
        write_tables(self.folder)
        with (self.folder / "stops.jsonl").open("a", encoding="utf-8") as handle:
            handle.write("\n")
        with self.assertRaisesRegex(views.Refused, "made from another stops.jsonl"):
            views.load(self.folder)

    def test_refuses_an_estimate_whose_lecture_counts_are_not_the_tables(self):
        lectures = [dict(LECTURES[0], lecturer_el_errors=6), *LECTURES[1:]]
        write_tables(self.folder, lectures=lectures)
        with self.assertRaisesRegex(views.Refused, "5 errors in 11 words"):
            views.load(self.folder)

    def test_refuses_an_estimate_whose_word_parts_do_not_add_up(self):
        write_tables(self.folder)
        path = self.folder / "estimate.json"
        estimate = json.loads(path.read_text(encoding="utf-8"))
        estimate["languages"][0]["words"]["no_stop_asks_about"] += 1
        path.write_text(json.dumps(estimate), encoding="utf-8")
        with self.assertRaisesRegex(views.Refused, "add up to 21, and the lectures hold 20"):
            views.load(self.folder)

    def test_refuses_a_missing_table(self):
        write_tables(self.folder)
        (self.folder / "lectures.jsonl").unlink()
        with self.assertRaisesRegex(views.Refused, "lacks lectures.jsonl"):
            views.load(self.folder)

    def test_reads_tables_0_5_and_names_them(self):
        write_tables(self.folder)
        self.assertEqual(views.tables_version(views.load(self.folder)), ("tables 0.5", None))

    def test_tables_0_3_still_open_by_path_and_say_how_they_count(self):
        # The 0.3 tables of 8 December are kept for the figures measured on them before strict
        # first (plan 2l, 2s).
        write_tables(self.folder, schema="eval-tables/0.3")
        label, older = views.tables_version(views.load(self.folder))
        self.assertEqual(label, "tables 0.3")
        self.assertIn("Every difference at a stop answered \"both are right\" is charged", older)
        self.assertIn("strict first", older)
        self.assertIn("allowance", older)

    def test_tables_0_4_were_never_written_and_are_not_read(self):
        write_tables(self.folder, schema="eval-tables/0.4")
        with self.assertRaisesRegex(views.Refused, "eval-tables/0.4"):
            views.load(self.folder)

    def test_refuses_tables_counting_a_stop_in_a_place_it_does_not_know(self):
        write_tables(self.folder, stops=[*STOPS, stop("0008", 40.0, counts_in="elsewhere")])
        with self.assertRaisesRegex(views.Refused, "elsewhere.*COUNTS_IN"):
            views.load(self.folder)

    def test_the_pages_load_without_jsonschema(self):
        # .venv-eval, where the app runs, has no jsonschema; tables 0.4's views reached it through
        # eval_forgiven and the app could not start. Imported here with jsonschema made missing.
        import subprocess
        import sys
        code = ("import sys; sys.modules['jsonschema'] = None; "
                "import scripts.eval_app.views, scripts.eval_app.app")
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                              cwd=Path(__file__).resolve().parents[2])
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_every_place_the_tables_count_a_stop_has_a_label(self):
        from scripts.eval_tables import COUNTS_IN
        self.assertEqual([place for place in COUNTS_IN if place not in views.COUNTS_IN], [])

    def test_tables_0_2_still_open_by_path_and_say_what_they_count_twice(self):
        # The 0.2 tables of 7 December are kept, moved out of eval/, for the evidence page's
        # figures (plan 2l). Both folders carry the same export name, so the bar says which.
        write_tables(self.folder, schema="eval-tables/0.2")
        label, older = views.tables_version(views.load(self.folder))
        self.assertEqual(label, "tables 0.2")
        self.assertIn("counted twice", older)

    def test_refuses_tables_of_a_format_it_does_not_read(self):
        write_tables(self.folder, schema="eval-tables/0.1")
        with self.assertRaisesRegex(views.Refused, "'eval-tables/0.1', and these pages read "
                                                   "eval-tables/0.5"):
            views.load(self.folder)

    def test_no_estimate_is_said_on_the_overview_with_counts_and_no_rate(self):
        write_tables(self.folder, estimate=False)
        page = views.overview(views.load(self.folder))
        self.assertTrue(page["no_figure"].startswith("No figure yet: the estimator has not been "
                                                     "run"))
        self.assertEqual(page["figures"], [])
        english = next(row for row in page["counts"] if row["language"] == "English")
        self.assertEqual((english["errors"], english["words"]), (5, 11))
        self.assertNotIn("rate", english)


class Overview(Folder):
    def setUp(self):
        super().setUp()
        write_tables(self.folder)
        self.page = views.overview(views.load(self.folder))

    def test_each_language_has_its_own_figure_and_none_is_combined(self):
        figures = {row["language"]: row for row in self.page["figures"]}
        self.assertEqual(list(figures), ["English", "Sanskrit"])
        self.assertEqual(figures["English"]["rate"], "45.45%")
        self.assertEqual(figures["English"]["interval"], "30.00% to 60.00%")
        self.assertEqual((figures["English"]["errors"], figures["English"]["words"]), (5, 11))
        # Sanskrit always gets its card, and without a rate it says why.
        self.assertIsNone(figures["Sanskrit"]["rate"])
        self.assertEqual(figures["Sanskrit"]["rate_reason"], "too few words: 2 words")
        self.assertEqual([row["language"] for row in self.page["others"]], ["Odia"])

    def test_both_are_right_figure_says_what_was_taken_off_and_what_is_left(self):
        both = self.page["figures"][0]["both_are_right"]
        self.assertEqual((both["stops"], both["taken_off"], both["errors"]), (1, 2, 3))

    def test_what_is_outside_the_claim_is_carried(self):
        english = self.page["figures"][0]
        self.assertEqual(english["leaves_out"], ["english: what the claim leaves out"])
        self.assertIn("1 stops answered \"not the lecturer\" (2 ElevenLabs words)",
                      english["outside"])
        self.assertIn("these 2 lectures, not the archive", self.page["claim"])
        self.assertIn("held the true rate 93.0% to 95.0%", self.page["interval_check"])

    def test_trial_is_said_with_the_owners_count(self):
        self.assertIn("TRIAL export 2026-12-01T000000Z", self.page["trial"])
        self.assertIn("1 of the 5 counting answers are the owner's trial", self.page["trial"])


class StrictFirst(Folder):
    """Tables 0.5, strict first (plan 2s; Mukul, 9 December 2026, evening): beside every figure,
    what awaits review, how many distinct pairs, and how low the figure could go; each stop lists
    what was forgiven and what is charged under which label; stops sent back are their own place
    (plan 2l, rule 7)."""

    def both_fine(self, **fields) -> dict:
        """#0008: published and checked `the acaryas`, ElevenLabs `acharyas prema`. Strict 3: the
        `prema` a window forgives, `the` charged, `acaryas / acharyas` awaiting review."""
        row = dict(kind="word-disagreement", answer="both-right", settled="the acaryas",
                   published="the acaryas", elevenlabs="acharyas prema", words_settled=2,
                   el_errors=2, el_errors_import=2, el_errors_strict=3, el_errors_forgiven=1,
                   el_errors_awaiting=1,
                   forgiven=[{"kind": "window", "settled": "", "elevenlabs": "prema",
                              "errors": 1}],
                   charged=[{"label": "spelling", "settled": "acaryas", "elevenlabs": "acharyas",
                             "errors": 1, "english": None, "awaiting": True},
                            {"label": "one-text", "settled": "the", "elevenlabs": "",
                             "errors": 1, "english": None, "awaiting": False}])
        row.update(fields)
        return stop("0008", 40.0, **row)

    def facts(self, stops, key=f"{LECTURE}/0008"):
        write_tables(self.folder, stops=stops)
        return {fact["label"]: fact for fact in
                views.stop_detail(views.load(self.folder), key)["facts"]}

    def test_every_figure_on_the_overview_carries_what_awaits_review(self):
        write_tables(self.folder)
        english = views.overview(views.load(self.folder))["figures"][0]
        self.assertEqual(english["awaiting"], {
            "errors": 2, "pairs": 1, "stops": 1, "lowest": "27.27%",
            "lowest_interval": "15.00% to 40.00%", "lowest_reason": None})
        for other in (english["whole_lectures_only"], english["both_are_right"]):
            self.assertEqual(other["awaiting"]["errors"], 2)
        sanskrit = views.overview(views.load(self.folder))["figures"][1]
        self.assertEqual((sanskrit["awaiting"]["errors"], sanskrit["awaiting"]["lowest"]), (0, None))

    def test_the_headline_figures_have_their_line(self):
        write_tables(self.folder)
        line = views.overview(views.load(self.folder))["awaiting_line"]
        self.assertEqual(line, "Strict first: every difference is charged. Awaiting review in "
                               "English: 2 errors in 1 distinct pair, 27.27% if every pair were "
                               "accepted.")

    def test_an_estimate_of_older_tables_says_it_counted_no_awaiting_review(self):
        write_tables(self.folder)
        path = self.folder / "estimate.json"
        estimate = json.loads(path.read_text(encoding="utf-8"))
        for entry in estimate["languages"]:
            for figure in (entry["figure"], entry["whole_lectures_only"],
                           entry["answered_both_are_right"]["figure_if_not_errors"]):
                figure.pop("awaiting_review", None)
        path.write_text(json.dumps(estimate), encoding="utf-8")
        page = views.overview(views.load(self.folder))
        self.assertIsNone(page["figures"][0]["awaiting"])
        self.assertIn("not counted", page["awaiting_line"])

    def test_the_forgiven_and_charged_counts_stand_beside_the_figure(self):
        write_tables(self.folder)
        path = self.folder / "estimate.json"
        estimate = json.loads(path.read_text(encoding="utf-8"))
        estimate["languages"][0]["forgiven"] = {"stops": 1, "errors": 1, "listed": 0,
                                                "window": 1}
        estimate["languages"][0]["charged"] = {"spelling": 2, "joined": 0, "english": 1,
                                               "different": 1, "one-text": 1}
        path.write_text(json.dumps(estimate), encoding="utf-8")
        english = views.overview(views.load(self.folder))["figures"][0]
        self.assertEqual(english["forgiven"]["window"], 1)
        self.assertEqual(english["charged"]["spelling"], 2)

    def test_the_forest_marks_how_low_each_figure_could_go(self):
        write_tables(self.folder)
        english = views.forest(views.load(self.folder))[0]
        self.assertEqual((english["lowest"], english["awaiting_errors"],
                          english["awaiting_pairs"]), (0.2727, 2, 1))

    def test_the_stop_panel_lists_what_was_forgiven_charged_and_awaits_review(self):
        facts = self.facts([*STOPS, self.both_fine()])
        self.assertEqual(facts["ElevenLabs errors (charged)"]["value"],
                         "2 in 2 words; strict 3, 1 forgiven; the import's count is 2")
        self.assertEqual(facts["Forgiven"]["value"], "window: nothing / prema (1)")
        self.assertEqual(facts["Charged, by label"]["value"],
                         "spelling: acaryas / acharyas (1, awaiting review); "
                         "one-text: the / nothing (1)")
        self.assertEqual(facts["Awaiting review"]["value"], "1 error in 1 pair")
        for label in ("Forgiven", "Charged, by label", "Awaiting review"):
            self.assertTrue(facts[label]["help"], label)

    def test_an_english_word_in_a_pair_is_named(self):
        facts = self.facts([*STOPS, self.both_fine(
            settled="then", published="then", elevenlabs="than", words_settled=1, el_errors=1,
            el_errors_import=1, el_errors_strict=1, el_errors_forgiven=0, el_errors_awaiting=1,
            forgiven=[], charged=[{"label": "english", "settled": "then", "elevenlabs": "than",
                                   "errors": 1, "english": "then", "awaiting": True}])])
        self.assertEqual(facts["Charged, by label"]["value"],
                         "english: then / than (1, then is English, awaiting review)")

    def test_a_stop_with_nothing_awaiting_says_none_and_old_rows_say_nothing(self):
        facts = self.facts([*STOPS, self.both_fine(
            el_errors_awaiting=0, charged=[{"label": "different", "settled": "acaryas",
                                            "elevenlabs": "prema", "errors": 2, "english": None,
                                            "awaiting": False}])])
        self.assertEqual(facts["Awaiting review"]["value"], "none")
        old = self.facts(STOPS, key=f"{LECTURE}/0002")
        self.assertFalse({"Forgiven", "Charged, by label", "Awaiting review"} & set(old))

    def test_each_lecture_row_says_what_awaits_review(self):
        write_tables(self.folder)
        tables = views.load(self.folder)
        row = next(r for r in views.lecture_matrix(tables) if r["lecture"] == LECTURE)
        self.assertEqual(row["cells"]["english"]["awaiting"], "awaiting 2 in 1 pair")
        # 11 words have no rate, so the lowest is the count it could fall to, as on the Errors
        # page: the 5 errors less the 2 awaiting.
        self.assertEqual(row["cells"]["english"]["lowest"], "3")
        self.assertIsNone(row["cells"]["sanskrit"]["lowest"])
        listed = {(r["lecture"], r["language"]): r for r in views.lecture_table(tables)}
        self.assertEqual(listed[("A Lecture", "English")]["awaiting_review"], "2 in 1 pair")

    def test_the_lecture_page_says_what_awaits_review_beside_its_counts(self):
        write_tables(self.folder, stops=[*STOPS, self.both_fine()])
        write_clips(self.clips)
        found = views.tape(views.load(self.folder), LECTURE, clips=self.clips)
        self.assertEqual(found["awaiting"], ["English: 5 errors in 11 words, 2 awaiting review "
                                             "in 1 distinct pair",
                                             "Sanskrit: 0 errors in 2 words, none awaiting review"])
        point = next(p for p in found["points"] if p["stop"] == "0008")
        self.assertIn("1 awaiting review", point["hover"])
        published = views.tape(views.load(self.folder), LECTURE, clips=self.clips,
                               marks="published")
        self.assertEqual(published["awaiting"], [])

    def test_a_stop_sent_back_is_its_own_place_and_says_why(self):
        write_tables(self.folder, stops=[*STOPS, stop(
            "0008", 40.0, counts_in="sent-back", answer="both-right", kind="word-disagreement",
            settled="later", published="later", elevenlabs="latter", words_settled=1,
            el_errors=1, el_errors_import=1, el_errors_strict=1, el_errors_forgiven=0,
            el_errors_awaiting=1, forgiven=[],
            charged=[{"label": "english", "settled": "later", "elevenlabs": "latter",
                      "errors": 1, "english": "later", "awaiting": True}])])
        tables = views.load(self.folder)
        facts = {fact["label"]: fact for fact in
                 views.stop_detail(tables, f"{LECTURE}/0008")["facts"]}
        self.assertEqual(facts["Counts in"]["value"], "sent back to its reviewer")
        self.assertIn("answered again", facts["Counts in"]["value_help"])
        listed = views.stop_rows(tables, counts_in="sent-back")
        self.assertEqual([row["stop"] for row in listed], ["0008"])

    def test_the_words_sent_back_are_a_part_of_where_the_words_went(self):
        parts = views.coverage({"in_the_lectures": 10, "in_the_figure": 6, "sent_back": 4})
        self.assertEqual([(part["part"], part["words"]) for part in parts],
                         [("in_the_figure", 6), ("sent_back", 4)])


class Marks(unittest.TestCase):
    def test_written_words_keep_their_diacritics_and_their_marks(self):
        found = views.marked("Vedānta-sūtras, said Kṛṣṇa.", "Vedānta-sūtra said krishna")
        self.assertEqual([(s["text"], s["mark"]) for s in found["spans"]],
                         [("Vedānta-sūtra", "wrong"), ("said", "correct"), ("krishna", "wrong")])
        self.assertEqual(found["spans"][0]["detail"], "vedanta: correct, sutra: wrong")
        self.assertEqual((found["wrong"], found["missing"], found["extra"]), (2, 0, 0))

    def test_missing_words_show_as_said_with_diacritics(self):
        found = views.marked("Kṛṣṇa said this", "said this")
        self.assertEqual(found["spans"][0], {"text": "Kṛṣṇa", "mark": "missing",
                                             "detail": "said, not written: krsna"})

    def test_extra_and_missing_runs_sit_where_the_alignment_puts_them(self):
        extra = views.marked("the holy name", "the holy holy name is")
        self.assertEqual([s["mark"] for s in extra["spans"]],
                         ["correct", "extra", "correct", "correct", "extra"])
        missing = views.marked("chant the holy name", "chant name")
        self.assertEqual([(s["text"], s["mark"]) for s in missing["spans"]],
                         [("chant", "correct"), ("the holy", "missing"), ("name", "correct")])

    def test_a_filler_is_shown_and_not_counted(self):
        found = views.marked("the name", "the um name")
        self.assertEqual([s["mark"] for s in found["spans"]], ["correct", "uncounted", "correct"])

    def test_text_whose_words_do_not_map_onto_its_tokens_is_shown_folded(self):
        # A bracketed reference is removed by the text rules across three written words.
        found = views.marked("namo namaḥ [Cc Ādi 4.258]", "namo nama")
        self.assertEqual(found["counted"], "written")
        self.assertIsNone(views.written_words("namo namaḥ [Cc Ādi 4.258]"))
        shown = views.marked("namo namaḥ", "namo namah [Cc Ādi 4.258]")
        self.assertEqual(shown["counted"], "folded")
        self.assertEqual([s["text"] for s in shown["spans"]], ["namo", "namah"])

    def test_counts_are_the_strict_split_of_the_same_tokens(self):
        for said, written in (("Vedānta-sūtras, said Kṛṣṇa.", "vedanta sutra said krishna"),
                              ("chant the holy name", "the holy holy name is chant"),
                              ("", "hello there")):
            found = views.marked(said, written)
            expected = split(views.tokens(said), views.tokens(written))
            self.assertEqual((found["wrong"], found["missing"], found["extra"]),
                             (expected["wrong"], expected["missing"], expected["extra"]))


class AgreesWithTheTables(Folder):
    def setUp(self):
        super().setUp()
        write_tables(self.folder)
        self.tables = views.load(self.folder)

    def test_strict_check_passes_on_the_hand_counted_stops(self):
        self.assertEqual(views.check_strict(self.tables), [])

    def test_strict_check_names_a_stop_whose_count_is_not_its_texts(self):
        self.tables.by_key["lec/0003"]["el_missing"] = 1
        self.assertEqual(views.check_strict(self.tables), ["lec/0003"])

    def test_tokens_are_the_imports(self):
        from scripts.review_import import tokens
        for text in ("Vedānta-sūtras, said Kṛṣṇa.", "don't you see", "will be s-",
                     "namo namaḥ [Cc Ādi 4.258]"):
            self.assertEqual(views.tokens(text), tokens(text.split())[0])

    def test_done_states_are_the_tables(self):
        from scripts.eval_tables import DONE
        self.assertEqual(set(views.DONE), set(DONE))

    def test_pairs_add_up_to_the_wrong_column_of_the_lecturers_stops(self):
        found = views.confused_pairs(self.tables, "english")
        self.assertEqual(found["stops"], 3)        # 0004 is not the lecturer's; 0005-6 unsettled
        self.assertEqual(found["pairs"], found["el_wrong"])
        self.assertEqual(found["pairs"], 2)
        self.assertEqual({(r["said"], r["written"]) for r in found["rows"]},
                         {("sutras", "sutra"), ("krsna", "krishna")})
        sanskrit = views.confused_pairs(self.tables, "sanskrit")
        self.assertEqual(sanskrit["owner_trial"], 1)
        # The scorer forgives only a said word written with diacritics: `kṛṣṇa` has them,
        # `caitanya` as settled here has none, although `chaitanya` would be recognised.
        accepts = {(r["said"], r["written"]): r["reader_accepts"] for r in sanskrit["rows"]}
        self.assertEqual(accepts, {("krsna", "krishna"): "yes", ("caitanya", "chaitanya"): ""})

    def test_runs_add_up_to_the_extra_and_missing_columns(self):
        found = views.runs(self.tables, "english")
        self.assertEqual((found["invented_words"], found["missing_words"]),
                         (found["el_extra"], found["el_missing"]))
        self.assertEqual((found["invented_words"], found["missing_words"]), (2, 2))
        self.assertEqual([(r["words"], r["length"]) for r in found["missing"]], [("the holy", 2)])
        self.assertEqual(sorted(r["words"] for r in found["invented"]), ["holy", "is"])


class Pages(Folder):
    def setUp(self):
        super().setUp()
        write_tables(self.folder)
        self.tables = views.load(self.folder)

    def test_no_reviewer_id_reaches_a_page(self):
        shown = json.dumps([views.stop_rows(self.tables),
                            [views.stop_detail(self.tables, key) for key in self.tables.by_key],
                            views.lecture_table(self.tables), views.overview(self.tables)],
                           ensure_ascii=False)
        self.assertNotIn("reviewer-04", shown)
        self.assertNotIn("mukul", shown)
        self.assertNotIn("by_id", shown)

    def test_owners_trial_is_marked_on_its_stop(self):
        rows = {row["id"]: row for row in views.stop_rows(self.tables)}
        self.assertEqual(rows["lec/0007"]["answer_from"], "owner's trial")
        self.assertEqual(rows["lec/0001"]["answer_from"], "team")
        self.assertEqual(rows["lec/0005"]["answer_from"], "")

    def test_stops_filter_by_language_and_where_they_count(self):
        self.assertEqual([r["stop"] for r in views.stop_rows(self.tables, language="sanskrit")],
                         ["0007"])
        self.assertEqual([r["id"] for r in views.stop_rows(self.tables, counts_in="nothing")],
                         ["lec/0005", "lec/0006", "quiet/0001"])
        self.assertEqual([r["id"] for r in views.stop_rows(self.tables, answer="not-lecturer")],
                         ["lec/0004"])
        self.assertEqual(len(views.stop_rows(self.tables, answer="none")), 3)
        self.assertEqual([r["stop"] for r in views.stop_rows(self.tables, language="english",
                                                             with_errors=True)],
                         ["0001", "0002", "0003", "0004"])

    def test_where_each_languages_words_went_adds_up_to_its_whole(self):
        english = self.tables.estimate["languages"][0]
        parts = views.coverage(english["words"], "english")
        self.assertEqual([(p["label"], p["words"]) for p in parts],
                         [("in the figure", 11), ("no stop asks about them", 7),
                          ("in stops nobody has settled", 2)])
        self.assertAlmostEqual(sum(p["share"] for p in parts), 1.0)

    def test_every_part_of_where_the_words_went_has_a_fill_on_the_overview(self):
        # A part with no fill stopped the Overview with a KeyError once (tables 0.2's
        # "not_played"); app.py imports Dash only inside build(), so this runs in .venv.
        from scripts.eval_app import app
        self.assertEqual([part for part, _ in views.COVERAGE if part not in app.PARTS], [])

    def test_words_nobody_played_are_a_part_of_their_own(self):
        parts = views.coverage({"in_the_lectures": 10, "in_the_figure": 6, "not_played": 4})
        self.assertEqual([(p["label"], p["words"]) for p in parts],
                         [("in the figure", 6), ("nobody played them", 4)])

    def test_lecture_matrix_sums_stops_over_languages(self):
        row = next(r for r in views.lecture_matrix(self.tables) if r["lecture"] == LECTURE)
        self.assertEqual((row["done"], row["total"], row["owner_share"]), (5, 7, 0.2))
        self.assertEqual(row["cells"]["english"]["rate_text"], "under 100 words")
        self.assertIsNone(row["cells"]["bengali"])
        quiet = next(r for r in views.lecture_matrix(self.tables) if r["lecture"] == QUIET)
        self.assertEqual(quiet["cells"]["english"]["rate_text"], "no answers yet")

    def test_short_names_are_the_reviews_own(self):
        self.assertEqual(views.short_name("cc-adi-lila-3-19-21-gopi-bhava-bhubaneswar"),
                         "Cc. Ādi 3.19-21")
        self.assertEqual(views.short_name("cc-adi-lila-9-46-a-true-attitude"), "Cc. Ādi 9.46")
        self.assertEqual(views.short_name("bg-3-37-the-duty-of-a-human-being-brisbane"),
                         "BG 3.37")
        self.assertEqual(views.short_name("sb-8-9-26-x"), "SB 8.9.26")
        self.assertEqual(views.short_name("evening-darshan-about-bhubaneswar-temple"),
                         "Evening darshan")

    def test_lecture_without_answers_says_so_and_small_counts_get_no_rate(self):
        rows = {(r["lecture"], r["language"]): r for r in views.lecture_table(self.tables)}
        self.assertEqual(rows[("A Quiet One", "English")]["rate"], "No answers yet")
        self.assertEqual(rows[("A Lecture", "English")]["rate"],
                         "no rate: 11 words, a rate needs 100")
        self.assertEqual(rows[("A Lecture", "English")]["answered"], "part")

    def test_stop_detail_marks_against_what_was_said(self):
        detail = views.stop_detail(self.tables, "lec/0003")
        lines = {line["source"]: line for line in detail["lines"]}
        self.assertEqual([s["mark"] for s in lines["ElevenLabs"]["spans"]],
                         ["correct", "missing", "correct"])
        self.assertIsNone(detail["note"])
        unsettled = views.stop_detail(self.tables, "lec/0005")
        self.assertIn("Nothing is settled", unsettled["note"])
        self.assertEqual({s["mark"] for line in unsettled["lines"] for s in line["spans"]},
                         {"plain"})


class Explanations(Folder):
    """Every label and code on the pages can explain itself, and a new code cannot slip in."""

    def test_every_code_the_review_contract_allows_is_explained(self):
        from scripts.review_contract import FITS
        codes = (set(FITS) | set().union(*FITS.values())
                 | {"open", "answered", "checked", "needs-decision", "settled"}
                 | {"reviewer", "supervisor", "owner"} | set(views.COUNTS_IN.values())
                 | {"unanswered", "nobody", "team", "owner's trial"})
        self.assertEqual(sorted(codes - set(views.CODE_HELP)), [])

    def test_a_stop_nobody_played_or_heard_in_a_neighbours_clip_says_so(self):
        write_tables(self.folder, stops=[
            *STOPS, stop("0008", 40.0, counts_in="not-played", listening="not-played"),
            stop("0009", 41.0, listening="neighbouring-clip", heard_in_clip_of="0008",
                 heard_language="not-sure")])
        tables = views.load(self.folder)

        def facts(serial):
            return {fact["label"]: fact
                    for fact in views.stop_detail(tables, f"{LECTURE}/{serial}")["facts"]}

        silent, near = facts("0008"), facts("0009")
        self.assertEqual(silent["Counts in"]["value"], "nobody played it")
        self.assertTrue(silent["Counts in"]["value_help"])
        self.assertIn("no answer shows its audio was played", silent["Heard"]["value"])
        self.assertIn("stop 0008's clip", near["Heard"]["value"])
        self.assertIn("heard as not sure which", near["Language"]["value"])

    def test_tables_holding_a_code_nobody_explained_are_refused(self):
        write_tables(self.folder, stops=[*STOPS, stop("0008", 40.0, answer="shrugged")])
        with self.assertRaisesRegex(views.Refused, "shrugged.*CODE_HELP"):
            views.load(self.folder)

    def test_the_stop_panel_explains_every_label_and_every_code(self):
        write_tables(self.folder)
        tables = views.load(self.folder)
        for row in STOPS:
            detail = views.stop_detail(tables, f"{row['lecture']}/{row['stop']}")
            self.assertTrue(all(fact["help"] for fact in detail["facts"]))
            coded = {fact["label"]: fact["value_help"] for fact in detail["facts"]
                     if fact["label"] in ("Kind", "State", "Answer", "Answered by", "Counts in")}
            self.assertEqual(len(coded), 5)
            self.assertTrue(all(coded.values()))
            self.assertTrue(all(chip["help"] for chip in detail["chips"]))
            self.assertTrue(all(line["help"] for line in detail["lines"]))

    def test_every_stop_column_is_a_field_of_the_stop_rows(self):
        write_tables(self.folder)
        row = views.stop_rows(views.load(self.folder))[0]
        self.assertEqual([field for field, _, _ in views.STOP_COLUMNS if field not in row], [])


class Clock(unittest.TestCase):
    def test_a_stop_under_a_second_long_does_not_read_as_no_time(self):
        self.assertEqual(views.clock(0.62), "0:00")
        self.assertEqual(views.clock(0.2, tenths=True), "0:00.2")
        self.assertEqual(views.clock(0.62, tenths=True), "0:00.6")
        self.assertEqual(views.clock(59.96, tenths=True), "1:00.0")


class Timing(Folder):
    def setUp(self):
        super().setUp()
        write_tables(self.folder)
        self.tables = views.load(self.folder)

    def test_clip_is_served_only_when_its_window_is_the_stops(self):
        write_clips(self.clips, wrong_window="0002")
        self.assertEqual(views.clip(self.tables, LECTURE, "0001", clips=self.clips),
                         self.clips / LECTURE / "0001.flac")
        with self.assertRaisesRegex(views.Refused, "the stop's window is 3.0 to 7.0"):
            views.clip(self.tables, LECTURE, "0002", clips=self.clips)
        with self.assertRaisesRegex(views.Refused, "no stop 0099"):
            views.clip(self.tables, LECTURE, "0099", clips=self.clips)
        with self.assertRaisesRegex(views.Refused, "has no clips.json"):
            views.clip(self.tables, QUIET, "0001", clips=self.clips)

    def test_tape_shows_unanswered_stretches_as_gaps_and_its_coverage(self):
        write_clips(self.clips)
        found = views.tape(self.tables, LECTURE, clips=self.clips)
        self.assertEqual(found["minutes"], 1.0)
        self.assertEqual([gap["stops"] for gap in found["gaps"]], [2])
        self.assertEqual(found["gaps"][0]["text"], "0:20 to 0:25: 2 stops unanswered")
        # Settled stops: five of two seconds; with the two unanswered, seven.
        self.assertEqual((found["settled_share"], found["asked_share"]), ("16.7%", "23.3%"))
        self.assertEqual(found["problems"], [])
        self.assertEqual([p["minute"] for p in found["points"]],
                         sorted(p["minute"] for p in found["points"]))

    def test_a_stop_past_the_end_of_its_tape_is_reported(self):
        write_clips(self.clips, tape_seconds=31.0)
        found = views.tape(self.tables, LECTURE, clips=self.clips)
        self.assertEqual(found["problems"],
                         ["stop 0007 runs 0:30 to 0:32, past the end of the tape at 0:31"])


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LectureAudio(Folder):
    """The whole lecture's audio on the Lecture page (plan 2j, Step 4, slice 5): the reviewers'
    listening copy, served only once its SHA-256 is the one the package names. Never the
    original: browsers seek the archive's variable-bit-rate MP3s seconds short (the read-along
    page, 12 October 2026), and the highlight would then run ahead of the voice (rule 8)."""

    def setUp(self):
        super().setUp()
        self.listening = self.root / "listen"
        self.listening.mkdir()
        self.copy = self.listening / f"{LECTURE}.mp3"
        self.copy.write_bytes(b"a constant-bit-rate copy")
        self.packages = self.root / "packages"

    def tables(self, listening_copy, **audio):
        path = self.packages / LECTURE / "v2.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "audio": {"original": {"sha256": "c" * 64, "object": f"audio/{'c' * 64}.mp3"},
                      "listening_copy": listening_copy, **audio},
            "transcript": {"words": []}, "stops": []}), encoding="utf-8")
        write_tables(self.folder, packages={f"{LECTURE}/v2.json": sha(path)})
        return views.load(self.folder)

    def named(self, digest=None):
        return {"object": f"listen/{'c' * 64}-cbr128.mp3", "sha256": digest or sha(self.copy),
                "seconds": 61.5}

    def audio(self, tables):
        return views.lecture_audio(tables, LECTURE, packages=self.packages,
                                   listening=self.listening)

    def test_the_listening_copy_is_served_once_its_sha256_is_the_packages(self):
        found = self.audio(self.tables(self.named()))
        self.assertEqual(found["path"], self.copy)
        self.assertEqual(found["seconds"], 61.5)
        self.assertIn("listening copy", found["help"])

    def test_a_listening_copy_that_is_not_the_packages_is_refused(self):
        tables = self.tables(self.named("0" * 64))
        with self.assertRaisesRegex(views.Refused, "not the listening copy the package names"):
            self.audio(tables)

    def test_no_listening_copy_is_refused_and_the_original_is_never_played_instead(self):
        tables = self.tables(None, listening_copy_missing="the copy was not made")
        with self.assertRaisesRegex(views.Refused, "the copy was not made.*variable bit rate"):
            self.audio(tables)
        self.copy.unlink()
        tables = self.tables(self.named("0" * 64))
        with self.assertRaisesRegex(views.Refused, "no file at"):
            self.audio(tables)

    def test_a_package_that_is_not_the_tables_is_refused(self):
        tables = self.tables(self.named())
        with self.assertRaisesRegex(views.Refused, "no lecture nowhere in these tables"):
            views.lecture_audio(tables, "nowhere", packages=self.packages,
                                listening=self.listening)
        (self.packages / LECTURE / "v2.json").write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(views.Refused, "not the package the tables were made from"):
            self.audio(tables)

    def test_the_copy_is_looked_for_where_the_clips_were_cut_from(self):
        from scripts import eval_clips
        self.assertEqual(views.LISTENING, eval_clips.LISTENING)


# ---- the stop panel's context: the package transcript around a stop ----------------------------
# Modelled on the Arrival address around #0083 (plan 2j): the stop judges one word of a sentence
# whose other words belong to neighbouring stops, to no stop, or to a stop the transcript holds no
# word for because only ElevenLabs wrote one there (#0082, "yourself").

def transcript_word(text, start, serial=None, source="published"):
    return {"text": text, "start": start, "end": None if start is None else start + 0.2,
            "language": "english", "source": source,
            "stop": f"{LECTURE}#{serial}" if serial else None}


CONTEXT_TRANSCRIPT = [
    transcript_word("Thank", 8.0),                    # seventh word before #0083: not shown
    transcript_word("it;", 10.0),
    transcript_word("therefore", 10.5),
    transcript_word("you", 11.0, "0224"),
    transcript_word("feel", 11.2, "0224"),
    # #0082 sits here: the published text has no word for it.
    transcript_word("disappointed", 12.0, "0225"),
    transcript_word("and", 12.4, "0225"),
    transcript_word("pessimistic.", 13.0, "0083"),
    transcript_word("But", 14.0, "0226"),
    transcript_word("there", 14.2, "0226"),
    transcript_word("is", None),                      # no time, and in no stop
    # Outside a trustworthy span the transcript holds ElevenLabs's words.
    transcript_word("no", 14.6, "0227", source="elevenlabs"),
    transcript_word("question", 14.9, "0227", source="elevenlabs"),
    transcript_word("of", 15.2),
    transcript_word("it.", 15.5),                     # seventh word after: not shown
]


def package_stop(serial, versions=()):
    return {"id": f"{LECTURE}#{serial}", "versions": list(versions)}


def version(source, words, before=(), after=()):
    return {"source": source, "before": list(before), "words": list(words), "after": list(after),
            "differs": []}


CONTEXT_PACKAGE = {
    "transcript": {"words": CONTEXT_TRANSCRIPT},
    "stops": [
        package_stop("0224"), package_stop("0225"), package_stop("0083"), package_stop("0226"),
        package_stop("0227"),
        # Placed by the published version's own neighbours: eight of them line up after "feel".
        package_stop("0082", [
            version("published", [], before=["it;", "therefore", "you", "feel"],
                    after=["disappointed", "and", "pessimistic.", "But"]),
            version("elevenlabs", [{"text": "yourself", "start": 11.5, "end": 11.8}])]),
        # Its published neighbours are nowhere in the transcript: its place is not known.
        package_stop("0090", [
            version("published", [], before=["something", "else"],
                    after=["entirely", "different"]),
            version("elevenlabs", [{"text": "lost", "start": 12.2, "end": 12.4}])]),
    ],
}

CONTEXT_STOPS = [
    stop("0224", 11.0, settled="you feel", published="you feel", elevenlabs="you feel",
         words_settled=2, el_errors=0),
    stop("0082", 11.5, kind="word-disagreement", language="unknown", answer="chose-version",
         settled="yourself", published="", elevenlabs="yourself", words_settled=1, el_errors=0),
    stop("0225", 12.0, settled="disappointed and", published="disappointed and",
         elevenlabs="disappointed and", words_settled=2, el_errors=0),
    stop("0090", 12.2, kind="word-disagreement", language="unknown", answer="chose-version",
         settled="lost", published="", elevenlabs="lost", words_settled=1, el_errors=0),
    stop("0083", 13.0, kind="word-disagreement", answer="chose-version",
         settled="disheartened.", published="pessimistic.", elevenlabs="disheartened.",
         words_settled=1, el_errors=0, pub_errors=1),
    stop("0226", 14.0, settled="But there", published="But there", elevenlabs="But there",
         words_settled=2, el_errors=0),
    unanswered("0227", 14.6),
]


class Context(Folder):
    """The stop panel takes a stop's context from the package transcript, never from the stop's
    own context words, and names the stop each word around it belongs to (plan 2j, decision 5)."""

    def setUp(self):
        super().setUp()
        self.packages = self.root / "packages"
        path = self.packages / LECTURE / "v2.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(CONTEXT_PACKAGE), encoding="utf-8")
        self.digest = hashlib.sha256(path.read_bytes()).hexdigest()

    def tables(self, digest=None, packages=True):
        write_tables(self.folder, stops=CONTEXT_STOPS, estimate=False,
                     packages={f"{LECTURE}/v2.json": digest or self.digest} if packages else None)
        return views.load(self.folder)

    def context(self, serial, **options):
        return views.stop_context(self.tables(**options), f"{LECTURE}/{serial}",
                                  packages=self.packages)

    def test_six_words_either_side_each_run_named_by_the_stop_it_belongs_to(self):
        found = self.context("0083")
        self.assertIsNone(found["refusal"])
        self.assertEqual([(run["text"], run["stop"], run["this"]) for run in found["runs"]], [
            ("it; therefore", None, False), ("you feel", "0224", False),
            ("", "0082", False), ("disappointed and", "0225", False),
            ("pessimistic.", "0083", True),
            ("But there", "0226", False), ("is", None, False), ("no question", "0227", False),
            ("of", None, False)])
        marker = found["runs"][2]
        self.assertTrue(marker["marker"])
        self.assertIn("yourself", marker["help"])

    def test_the_sentence_says_the_stop_settles_only_its_own_words_and_names_the_others(self):
        sentence = self.context("0083")["sentence"]
        self.assertIn("This stop settles the words in bold only.", sentence)
        self.assertIn("before them belong to #0224, #0082 and #0225", sentence)
        self.assertIn("after them to #0226 and #0227", sentence)
        self.assertIn("4 words here were never asked", sentence)
        # A stop near here that could not be placed is named, not left out without a word.
        self.assertIn("#0090", sentence)

    def test_each_run_says_how_its_stop_was_answered(self):
        runs = {run["stop"]: run for run in self.context("0083")["runs"]}
        self.assertIn("confirmed", runs["0224"]["help"])
        self.assertIn("you feel", runs["0224"]["help"])
        self.assertIn("nothing is settled", runs["0227"]["help"])
        self.assertIn("ElevenLabs's words", runs["0227"]["help"])
        never = [run for run in self.context("0083")["runs"] if run["stop"] is None]
        self.assertTrue(all("never asked" in run["help"].lower() for run in never))
        self.assertIn("no time", never[1]["help"])

    def test_a_stop_the_transcript_holds_no_word_for_is_placed_by_its_published_neighbours(self):
        found = self.context("0082")
        texts = [(run["text"], run["stop"], run["this"]) for run in found["runs"]]
        at = texts.index(("", "0082", True))
        self.assertEqual(texts[at - 1], ("you feel", "0224", False))
        self.assertEqual(texts[at + 1], ("disappointed and", "0225", False))
        self.assertIn("no words for it", found["sentence"])

    def test_a_stop_whose_place_cannot_be_found_says_so_and_shows_no_context(self):
        found = self.context("0090")
        self.assertEqual(found["runs"], [])
        self.assertRegex(found["refusal"], "place in the transcript is not known.*0 of its 4")

    def test_a_package_that_is_not_the_one_the_tables_were_made_from_is_refused(self):
        self.assertRegex(self.context("0083", digest="0" * 64)["refusal"],
                         "not the package the tables were made from")
        self.assertRegex(self.context("0083", packages=False)["refusal"],
                         "do not record the package")
        (self.packages / LECTURE / "v2.json").unlink()
        self.assertRegex(self.context("0083")["refusal"], "not on disk")

    def test_the_stop_panel_carries_its_context_and_no_neighbours_list(self):
        detail = views.stop_detail(self.tables(), f"{LECTURE}/0083", packages=self.packages)
        self.assertEqual(detail["context"]["runs"][4]["text"], "pessimistic.")
        self.assertFalse(hasattr(views, "tape_window"))


# ---- the lecture as running text (plan 2j, Step 3) -----------------------------------------------
# A made-up lecture holding one case of each rule Mukul decided, modelled on cases the evidence
# page read: #0005 is the Arrival address's #0221 (a typed fix reaching into #0004); #0003 keeps a
# word no stop asks about, as #0206 does; #0015/#0016 is a span edge both answers keep (Bg. 3.37
# #0126/#0127); #0008/#0009 each text's copy of a word in a different stop (X01); #0011/#0013 a
# word-order split (X30). #0017/#0018 is evening darshan #0304/#0305, "Thank you for your coming":
# the published "for" of #0018 is ElevenLabs's "for" of #0017, #0017 settled "for" and #0018
# "your". The cheapest alignment calls #0018's "for" replaced by "your", but the two answers read
# "for your" and agree, so nothing is flagged.

def said_word(text, start, serial=None, source="published"):
    """A transcript word, its end rounded as the package builder rounds it."""
    return {"text": text, "start": start, "end": None if start is None else round(start + 0.2, 3),
            "language": "english", "source": source,
            "stop": f"{LECTURE}#{serial}" if serial else None}


def timed(text, start):
    return {"text": text, "start": start, "end": round(start + 0.2, 3)}


def text_stop(serial, kind, published, elevenlabs, before=(), after=()):
    versions = [] if published is None else [version("published", published, before, after)]
    if elevenlabs is not None:
        versions.append(version("elevenlabs", elevenlabs))
    return {"id": f"{LECTURE}#{serial}", "kind": kind, "versions": versions}


TEXT_TRANSCRIPT = [
    said_word("Thank", 0.4, "0001"), said_word("you,", 0.8, "0001"),
    said_word("all.", 1.2), said_word("Today", None),          # never asked; "Today" has no time
    said_word("we", 2.0, "0002"),
    said_word("speak", 2.4, "0003"), said_word("of", 2.6, "0003"),
    said_word("it.", 2.8),                                       # never asked, kept by #0003
    # #0004 sits here: only ElevenLabs wrote "You have".
    said_word("just", 5.4, "0005"), said_word("have", 5.6, "0006"),
    said_word("to", 5.8, "0007"), said_word("catch", 6.0, "0007"), said_word("it.", 6.2, "0007"),
    # Never asked, agreeing with ElevenLabs's "There's" only token by token; a dash with no time.
    said_word("There", 7.0), said_word("is", 7.2), said_word("–", None),
    said_word("there", 8.0, "0008"), said_word("darkness", 8.3, "0009"),
    said_word("be", 8.5, "0009"), said_word("dispelled.", 8.7, "0010"),
    said_word("only", 10.0, "0011"), said_word("they", 10.2, "0012"),
    # #0013 sits here: only ElevenLabs wrote "only", after "they".
    said_word("know.", 10.6, "0014"),
    said_word("Krishna.", 19.6, "0015"),                         # the first span ends at 20 s
    said_word("Krishna.", 19.9, "0016", "elevenlabs"), said_word("Oh,", 20.3, "0016", "elevenlabs"),
    said_word("hm", 25.0, None, "elevenlabs"),
    said_word("for", 29.6, "0017", "elevenlabs"),                # the second span starts at 30 s
    said_word("for", 30.0, "0018"), said_word("all", 30.4, "0019"), said_word("noise", 33.0, "0020"),
]

TEXT_PACKAGE_STOPS = [
    text_stop("0001", "agreement-sample", [timed("Thank", 0.4), timed("you,", 0.8)],
              [timed("Thank", 0.4), timed("you,", 0.8)]),
    text_stop("0002", "word-disagreement", [timed("we", 2.0)], [timed("they", 2.0)]),
    text_stop("0003", "agreement-sample", [timed("speak", 2.4), timed("of", 2.6)],
              [timed("speak", 2.4), timed("of", 2.6)]),
    text_stop("0004", "word-disagreement", [], [timed("You", 5.0), timed("have", 5.2)],
              before=["we", "speak", "of", "it."], after=["just", "have", "to"]),
    text_stop("0005", "agreement-sample", [timed("just", 5.4)], [timed("just", 5.4)]),
    text_stop("0006", "word-disagreement", [timed("have", 5.6)], []),
    text_stop("0007", "agreement-sample", [timed("to", 5.8), timed("catch", 6.0), timed("it.", 6.2)],
              [timed("to", 5.8), timed("catch", 6.0), timed("it.", 6.2)]),
    text_stop("0008", "word-disagreement", [timed("there", 8.0)],
              [timed("their", 8.0), timed("darkness", 8.2)]),
    text_stop("0009", "word-disagreement", [timed("darkness", 8.3), timed("be", 8.5)], []),
    text_stop("0010", "agreement-sample", [timed("dispelled.", 8.7)], [timed("dispelled.", 8.7)]),
    text_stop("0011", "word-disagreement", [timed("only", 10.0)], []),
    text_stop("0012", "agreement-sample", [timed("they", 10.2)], [timed("they", 10.0)]),
    text_stop("0013", "word-disagreement", [], [timed("only", 10.3)],
              before=["dispelled.", "only", "they"], after=["know.", "Krishna."]),
    text_stop("0014", "agreement-sample", [timed("know.", 10.6)], [timed("know.", 10.6)]),
    text_stop("0015", "word-disagreement", [timed("Krishna.", 19.6)], []),
    text_stop("0016", "single-version", None, [timed("Krishna.", 19.9), timed("Oh,", 20.3)]),
    text_stop("0017", "single-version", None, [timed("for", 29.6)]),
    text_stop("0018", "word-disagreement", [timed("for", 30.0)], [timed("your", 30.1)]),
    text_stop("0019", "agreement-sample", [timed("all", 30.4)], [timed("all", 30.4)]),
    text_stop("0020", "agreement-sample", [timed("noise", 33.0)], [timed("noise", 33.0)]),
]

# ElevenLabs's whole output: every stop's words, its words outside the spans, and the agreed words
# no stop asks about ("all", "today", and the "it." #0003 keeps).
HOSTED_WORDS = [("Thank", 0.4), ("you,", 0.8), ("all", 1.25), ("today", 1.7), ("they", 2.0),
                ("speak", 2.4), ("of", 2.6), ("it.", 2.85), ("You", 5.0), ("have", 5.2),
                ("just", 5.4), ("to", 5.8), ("catch", 6.0), ("it.", 6.2), ("There's", 7.0),
                ("their", 8.0),
                ("darkness", 8.2), ("dispelled.", 8.7), ("they", 10.0), ("only", 10.3),
                ("know.", 10.6), ("Krishna.", 19.9), ("Oh,", 20.3), ("hm", 25.0), ("for", 29.6),
                ("your", 30.1), ("all", 30.4), ("noise", 33.0)]


def reached(at, word, side, settled_by=(), elevenlabs=None, published=None):
    """A row of the tables' `reached`, as `reaching_words.Reached.as_row` writes it."""
    return {"at": at, "word": word, "side": side, "settled_by": list(settled_by),
            "elevenlabs": elevenlabs, "published": published}


def instance(text, start, stops=(), transcript=None):
    return {"text": text, "stops": list(stops), "transcript": transcript, "start": start,
            "end": None if start is None else round(start + 0.2, 3)}


def said(serial, start, end, settled, published, elevenlabs, strict, pub_errors, **fields):
    """A settled stop; `strict` is ElevenLabs's wrong, missing and extra, worked by hand."""
    words = len(views.tokens(settled))
    return stop(serial, start, end=end, settled=settled, published=published,
                elevenlabs=elevenlabs, words_settled=words, el_errors=sum(strict),
                el_wrong=strict[0], el_missing=strict[1], el_extra=strict[2],
                pub_errors=pub_errors, **fields)


DISAGREE = {"kind": "word-disagreement", "answer": "chose-version"}
TEXT_STOPS = [
    said("0001", 0.4, 1.0, "Thank you,", "Thank you,", "Thank you,", (0, 0, 0), 0),
    said("0002", 2.0, 2.2, "we", "we", "they", (1, 0, 0), 0, **DISAGREE),
    # Typed "speak of it.": the "it." both texts wrote just after it, which no stop asks about.
    said("0003", 2.4, 3.05, "speak of it.", "speak of it.", "speak of it.", (0, 0, 0), 0,
         answer="typed-fix", reached=[reached(2, "it.", "after",
                                              elevenlabs=instance("it.", 2.85),
                                              published=instance("it.", 2.8, transcript=7))]),
    said("0004", 5.0, 5.4, "You have", "", "You have", (0, 0, 0), 2, **DISAGREE),
    # Typed "you have just": "you have" are #0004's, so the counted text is "just".
    said("0005", 5.4, 5.6, "just", "just", "just", (0, 0, 0), 0, answer="typed-fix",
         by_role="supervisor", by_id="supervisor-01",
         reached=[reached(0, "you", "before", ["0004"], instance("You", 5.0, ["0004"])),
                  reached(1, "have", "before", ["0004"], instance("have", 5.2, ["0004"]))]),
    said("0006", 5.6, 5.8, "", "have", "", (0, 0, 0), 1, **DISAGREE),
    said("0007", 5.8, 6.4, "to catch it.", "to catch it.", "to catch it.", (0, 0, 0), 0),
    said("0008", 8.0, 8.4, "their darkness", "there", "their darkness", (0, 0, 0), 2, **DISAGREE),
    said("0009", 8.3, 8.7, "darkness be", "darkness be", "", (0, 2, 0), 0, **DISAGREE),
    said("0010", 8.7, 8.9, "dispelled.", "dispelled.", "dispelled.", (0, 0, 0), 0),
    said("0011", 10.0, 10.2, "only", "only", "", (0, 1, 0), 0, **DISAGREE),
    said("0012", 10.0, 10.4, "they", "they", "they", (0, 0, 0), 0),
    said("0013", 10.3, 10.5, "only", "", "only", (0, 0, 0), 1, **DISAGREE),
    said("0014", 10.6, 10.8, "know.", "know.", "know.", (0, 0, 0), 0),
    said("0015", 19.6, 19.8, "Krishna.", "Krishna.", "", (0, 1, 0), 0, **DISAGREE),
    said("0016", 19.9, 20.5, "Krishna. Oh,", None, "Krishna. Oh,", (0, 0, 0), None,
         kind="single-version"),
    said("0017", 29.6, 29.8, "for", None, "for", (0, 0, 0), None, kind="single-version"),
    said("0018", 30.0, 30.3, "your", "for", "your", (0, 0, 0), 1, **DISAGREE),
    stop("0019", 30.4, end=30.6, state="open", answer=None, by_role=None, by_id=None,
         active_seconds=None, trial_answer=None, counts_in=None, published="all",
         elevenlabs="all"),
    said("0020", 33.0, 33.2, "", "noise", "noise", (0, 0, 1), 1, answer="not-lecturer",
         counts_in="not-lecturer"),
]


class LectureText(Folder):
    """The lecture as running text: what was said, each word from the stop that settled it, by
    the rules Mukul decided on 8 December 2026 (plan 2j, Step 3, decisions 3 and 4)."""

    def setUp(self):
        super().setUp()
        hosted = self.root / "hosted" / f"{LECTURE}.json"
        hosted.parent.mkdir(parents=True)
        hosted.write_text(json.dumps({"unit": "word", "words": [
            {"w": text, "s": start, "e": round(start + 0.2, 3)} for text, start in HOSTED_WORDS]}),
            encoding="utf-8")
        package = {"trustworthy_spans": [{"start": 0.0, "end": 20.0}, {"start": 30.0, "end": 60.0}],
                   "producer": {"inputs": [{"role": "elevenlabs", "path": f"hosted/{LECTURE}.json",
                                            "sha256": hashlib.sha256(hosted.read_bytes()).hexdigest()}]},
                   "transcript": {"words": TEXT_TRANSCRIPT}, "stops": TEXT_PACKAGE_STOPS}
        self.packages = self.root / "packages"
        path = self.packages / LECTURE / "v2.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(package), encoding="utf-8")
        self.digest = hashlib.sha256(path.read_bytes()).hexdigest()

    def text(self, schema="eval-tables/0.5", **options):
        write_tables(self.folder, stops=TEXT_STOPS, estimate=False, schema=schema,
                     packages={f"{LECTURE}/v2.json": self.digest})
        return views.lecture_text(views.load(self.folder), LECTURE, packages=self.packages,
                                  repo=self.root, **options)

    def test_the_text_is_what_was_said_in_tape_order_each_word_from_its_stop(self):
        found = self.text()
        self.assertIsNone(found["refusal"])
        self.assertEqual([(item["text"], item["state"], item["stops"]) for item in found["items"]], [
            ("Thank", "said", ["0001"]), ("you,", "said", ["0001"]),
            ("all.", "never-asked", []), ("Today", "never-asked", []),
            ("we", "said", ["0002"]),
            ("speak", "said", ["0003"]), ("of", "said", ["0003"]), ("it.", "said", ["0003"]),
            ("You", "said", ["0004"]), ("have", "said", ["0004"]),
            ("just", "said", ["0005"]),
            ("", "nothing-said", ["0006"]),
            ("to", "said", ["0007"]), ("catch", "said", ["0007"]), ("it.", "said", ["0007"]),
            ("There", "never-asked", []), ("is", "never-asked", []), ("–", "never-asked", []),
            ("their", "said", ["0008"]), ("darkness", "said", ["0008"]),
            ("darkness", "said", ["0009"]), ("be", "said", ["0009"]),
            ("dispelled.", "said", ["0010"]),
            ("only", "said", ["0011"]), ("they", "said", ["0012"]), ("only", "said", ["0013"]),
            ("know.", "said", ["0014"]),
            ("Krishna.", "said", ["0016", "0015"]), ("Oh,", "said", ["0016"]),
            ("hm", "never-asked", []),
            ("for", "said", ["0017"]), ("your", "said", ["0018"]),
            ("all", "unsettled", ["0019"]), ("noise", "outside", ["0020"])])

    def test_a_never_asked_word_is_grey_and_shows_elevenlabss_word(self):
        items = {item["text"]: item for item in self.text()["items"]
                 if item["state"] == "never-asked"}
        self.assertEqual(items["all."]["elevenlabs"], "all")
        self.assertIn("never asked", items["all."]["help"].lower())
        self.assertIn('ElevenLabs wrote "all"', items["all."]["help"])
        # No time: placed between its neighbours by text order, and off the strip.
        self.assertIsNone(items["Today"]["start"])
        self.assertEqual(items["Today"]["elevenlabs"], "today")
        self.assertIn("no time", items["Today"]["help"])
        self.assertIn("outside the trustworthy spans", items["hm"]["help"])
        # Lined up as the scorer counts them: "There's" is two tokens, "there is".
        self.assertEqual((items["There"]["elevenlabs"], items["is"]["elevenlabs"]),
                         ("There's", "There's"))
        self.assertIsNone(items["–"]["elevenlabs"])
        self.assertIn("scoring rules drop", items["–"]["help"])

    def test_a_word_a_typed_fix_reaches_is_shown_once_in_the_stop_that_owns_it(self):
        found = self.text()
        # "you have" typed at #0005 are #0004's: shown there only, and each stop says so.
        self.assertEqual([item["text"] for item in found["items"] if "0005" in item["stops"]],
                         ["just"])
        self.assertIn('typed "you have just"', found["stops"]["0005"]["notes"][0])
        self.assertIn("#0004", found["stops"]["0005"]["notes"][0])
        self.assertIn("#0005", found["stops"]["0004"]["notes"][0])
        # The "it." #0003 keeps is no stop's: shown in #0003, and not again in grey.
        self.assertEqual(sum(item["text"] == "it." for item in found["items"][:9]), 1)
        self.assertIn('"it."', found["stops"]["0003"]["notes"][0])

    def test_a_span_edge_word_both_answers_keep_is_shown_once_as_settled_by_two_stops(self):
        found = self.text()
        word = next(item for item in found["items"] if item["text"] == "Krishna.")
        self.assertEqual([(m["stop"], m["mark"]) for m in word["marks"]],
                         [("0016", "correct"), ("0015", "missing")])
        self.assertEqual(word["mark"], "two-stops")
        self.assertIn("settled by two stops", word["help"])
        self.assertEqual(word["flags"], [])

    def test_two_readings_of_one_moment_are_both_shown_and_flagged(self):
        found = self.text()
        flags = {(flag["route"], tuple(flag["stops"])): flag for flag in found["flags"]}
        # Not #0017/#0018: "for your" is one reading, though the alignment calls "for" replaced.
        self.assertEqual(set(flags), {("copy", ("0008", "0009")), ("word-order", ("0011", "0013"))})
        self.assertEqual(flags[("copy", ("0008", "0009"))]["words"], ["darkness"])
        self.assertIn("for a person to look at", flags[("word-order", ("0011", "0013"))]["help"])
        flagged = {stop for item in found["items"] if item["flags"] for stop in item["stops"]}
        self.assertEqual(flagged, {"0008", "0009", "0011", "0013"})

    def test_elevenlabss_errors_are_marked_unless_the_switch_asks_for_the_published_texts(self):
        def marks(found):
            return [(item["text"], item["mark"], item["marks"][0]["written"] if item["marks"]
                     else None) for item in found["items"] if set(item["stops"]) & {"0002", "0006",
                                                                                  "0018"}]
        self.assertEqual(marks(self.text()), [("we", "wrong", "they"), ("", None, None),
                                              ("your", "correct", "your")])
        self.assertEqual(marks(self.text(marks="published")),
                         [("we", "correct", "we"), ("have", "extra", "have"),
                          ("your", "wrong", "for")])

    def test_each_stops_marks_add_up_to_its_strict_split_for_both_systems(self):
        rows = {row["stop"]: row for row in TEXT_STOPS}
        for system in ("elevenlabs", "published"):
            found, totals = self.text(marks=system), {}
            for item in found["items"]:
                for mark in item["marks"]:
                    totals[mark["stop"]] = [a + b for a, b in
                                            zip(totals.get(mark["stop"], [0, 0, 0]), mark["errors"])]
            for serial, row in rows.items():
                if row["settled"] is None or row[system] is None or row["counts_in"] != "lecturer":
                    continue
                expected = views.strict_split(row["settled"], row[system])
                if system == "elevenlabs":
                    self.assertEqual(expected, (row["el_wrong"], row["el_missing"], row["el_extra"]))
                self.assertEqual(tuple(totals.get(serial, [0, 0, 0])), expected, (system, serial))

    def test_each_stop_says_how_it_was_answered_and_by_whom_never_who(self):
        found = self.text()
        self.assertIn("#0002", found["stops"]["0002"]["help"])
        self.assertIn("chose-version", found["stops"]["0002"]["help"])
        self.assertIn("reviewer", found["stops"]["0002"]["help"])
        self.assertIn("not the lecturer", found["stops"]["0020"]["help"])
        shown = json.dumps(found, ensure_ascii=False)
        for hidden in ("reviewer-04", "supervisor-01", "by_id"):
            self.assertNotIn(hidden, shown)

    def test_only_the_stretch_selected_is_shown(self):
        found = self.text(start=8.0, end=11.0)
        self.assertEqual(" ".join(item["text"] for item in found["items"]),
                         "their darkness darkness be dispelled. only they only know.")
        self.assertEqual(set(found["stops"]), {"0008", "0009", "0010", "0011", "0012", "0013",
                                               "0014"})
        self.assertEqual({tuple(flag["stops"]) for flag in found["flags"]},
                         {("0008", "0009"), ("0011", "0013")})

    def test_tables_that_do_not_record_reached_words_are_refused(self):
        found = self.text(schema="eval-tables/0.2")
        self.assertEqual(found["items"], [])
        self.assertRegex(found["refusal"], "eval-tables/0.2.*eval-tables/0.3")

    def test_an_elevenlabs_file_that_is_not_the_packages_is_not_read_and_the_page_says_why(self):
        (self.root / "hosted" / f"{LECTURE}.json").write_text("{}", encoding="utf-8")
        found = self.text()
        self.assertEqual(len(found["items"]), 34)
        self.assertRegex(found["elevenlabs_words"], "not the one the package was made from")
        never = next(item for item in found["items"] if item["text"] == "all.")
        self.assertIsNone(never["elevenlabs"])
        self.assertIn("cannot be shown", never["help"])

    # ---- the page (plan 2j, Step 4, slice 3) ----------------------------------------------------

    def test_the_page_draws_each_stops_words_as_one_run_and_never_asked_words_together(self):
        runs = views.text_runs(self.text())
        self.assertEqual([(run["kind"], run["stops"], [word["text"] for word in run["words"]])
                          for run in runs[:7]], [
            ("stop", ["0001"], ["Thank", "you,"]),
            ("never-asked", [], ["all.", "Today"]),
            ("stop", ["0002"], ["we"]),
            ("stop", ["0003"], ["speak", "of", "it."]),
            ("stop", ["0004"], ["You", "have"]),
            ("stop", ["0005"], ["just"]),
            ("nothing-said", ["0006"], [])])
        self.assertEqual((runs[0]["key"], runs[1]["key"]), (f"{LECTURE}/0001", None))
        self.assertEqual([word["mark"] for word in runs[1]["words"]], ["never", "never"])
        self.assertEqual(runs[2]["words"][0]["mark"], "wrong")
        # Every stop shown, once each: the runs hold every item of the text, in its order.
        self.assertEqual([word["text"] for run in runs for word in run["words"]],
                         [item["text"] for item in self.text()["items"] if item["text"]])

    def test_a_words_hover_says_how_it_fared_and_which_stop_settled_it(self):
        runs = {tuple(run["stops"]): run for run in views.text_runs(self.text())}
        we = runs[("0002",)]["words"][0]
        self.assertIn('ElevenLabs wrote "they" here', we["title"])
        self.assertIn("#0002, word-disagreement", we["title"])
        self.assertIn("#0002, word-disagreement", runs[("0002",)]["title"])
        # A stop's notes travel with it: #0005's typed fix.
        self.assertIn('typed "you have just"', runs[("0005",)]["title"])

    def test_a_word_two_stops_settle_is_its_own_run_and_shows_the_error_the_tables_count(self):
        runs = {tuple(run["stops"]): run for run in views.text_runs(self.text())}
        edge = runs[("0016", "0015")]
        self.assertEqual((edge["kind"], edge["key"]), ("two-stops", f"{LECTURE}/0016"))
        # ElevenLabs's copy is in #0016, so #0015 counts the word missing: the page shows that.
        self.assertEqual([(word["text"], word["mark"]) for word in edge["words"]],
                         [("Krishna.", "missing")])
        self.assertIn("#0015", edge["title"])
        self.assertEqual([word["text"] for word in runs[("0016",)]["words"]], ["Oh,"])

    def test_flagged_runs_and_stretches_outside_the_figure_are_named(self):
        runs = views.text_runs(self.text())
        self.assertEqual(sorted(s for run in runs if run["flagged"] for s in run["stops"]),
                         ["0008", "0009", "0011", "0013"])
        self.assertEqual([(run["stops"], run["opens"]) for run in runs if run["opens"]],
                         [(["0019"], "nothing settled"), (["0020"], "not the lecturer")])
        self.assertEqual({run["state"] for run in runs if run["stops"] == ["0020"]}, {"outside"})

    def test_the_strip_counts_the_errors_of_the_text_the_switch_marks(self):
        self.text()
        tables = views.load(self.folder)
        for marks, at_0002, edge in (("elevenlabs", 1, 0), ("published", 0, None)):
            points = {point["stop"]: point
                      for point in views.tape(tables, LECTURE, clips=self.clips,
                                              marks=marks)["points"]}
            self.assertEqual(points["0002"]["errors"], at_0002, marks)
            self.assertIn(views.SYSTEMS[marks], points["0002"]["hover"])
            self.assertEqual(points["0016"]["errors"], edge, marks)
        # One error in one word is said as English says it, here and in the stop's own help.
        self.assertTrue(points["0002"]["hover"].endswith("0 errors in 1 word."))
        said = {tuple(run["stops"]): run for run in views.text_runs(self.text())}
        self.assertIn("as the figure charges them: 1 in 1 word.", said[("0002",)]["title"])
        # A stop of the lecturer's that one text has no version of goes in a lane of its own.
        self.assertEqual(points["0016"]["lane"], "no-version")
        self.assertIsNone(points["0002"]["lane"])
        self.assertEqual(points["0020"]["lane"], "not-lecturer")

    # ---- the audio's highlight (plan 2j, Step 4, slice 5) ----------------------------------------

    def test_each_word_carries_the_time_the_highlight_follows(self):
        runs = views.text_runs(self.text())
        words = {(tuple(run["stops"]), word["text"]): (word["start"], word["end"])
                 for run in runs for word in run["words"]}
        # A settled stop's words have no times of their own: each carries its stop's.
        self.assertEqual(words[("0001",), "Thank"], (0.4, 1.0))
        self.assertEqual(words[("0001",), "you,"], (0.4, 1.0))
        # A never-asked word carries its own time in the transcript; one with none has none.
        self.assertEqual(words[(), "all."], (1.2, 1.4))
        self.assertEqual(words[(), "Today"], (None, None))
        # An unsettled stop shows the transcript's words, each at its own time.
        self.assertEqual(words[("0019",), "all"], (30.4, 30.6))
        # A word two stops settle lights while either stop's time holds it.
        self.assertEqual(words[("0016", "0015"), "Krishna."], (19.6, 20.5))
        # A stop where nothing was said has no words: its run carries the stop's time.
        empty = next(run for run in runs if run["kind"] == "nothing-said")
        self.assertEqual((empty["start"], empty["end"]), (5.6, 5.8))


class Stretch(unittest.TestCase):
    """The stretch of the lecture the text shows: two minutes to begin with, or what is dragged
    on the strip (slice 4). It starts on a whole second and ends on one, or with the tape, so the
    page address can hold it exactly."""

    def test_the_stretch_stays_inside_the_tape(self):
        self.assertEqual(views.stretch(-5, 600), (0, 120))
        self.assertEqual(views.stretch(550, 600), (480, 600))
        self.assertEqual(views.stretch(0, 90), (0, 90))
        # A start between seconds goes back to the second; the last stretch ends with the tape.
        self.assertEqual(views.stretch(30.7, 600), (30, 150))
        self.assertEqual(views.stretch(900, 1000.5), (881, 1000.5))

    def test_a_stretch_around_a_moment_starts_a_quarter_before_it(self):
        self.assertEqual(views.stretch_at(300, 600), (270, 390))
        self.assertEqual(views.stretch_at(10, 600), (0, 120))
        self.assertEqual(views.stretch_at(590, 600), (480, 600))
        self.assertEqual(views.stretch_at(300, 600, 40), (290, 330))

    def test_earlier_and_later_step_by_the_stretchs_own_length(self):
        self.assertEqual(views.step(250, 372, 1000.5, 1), (372, 494))
        self.assertEqual(views.step(250, 372, 1000.5, -1), (128, 250))
        self.assertEqual(views.step(60, 182, 1000.5, -1), (0, 122))
        # The last stretch is a little short of two minutes: stepping back keeps two minutes.
        self.assertEqual(views.step(881, 1000.5, 1000.5, -1), (761, 881))

    def test_a_dragged_stretch_is_what_was_dragged_to_the_whole_second(self):
        self.assertEqual(views.dragged(250.4, 371.2, 1000.5),
                         {"start": 250, "end": 372, "note": None})
        self.assertEqual(views.dragged(900.2, 1000.5, 1000.5),
                         {"start": 900, "end": 1000.5, "note": None})
        # A drag with no width has nothing in it; one inside a second is that second.
        self.assertIsNone(views.dragged(300.1, 300.1, 1000.5))
        self.assertEqual(views.dragged(300.1, 300.4, 1000.5),
                         {"start": 300, "end": 301, "note": None})

    def test_a_dragged_stretch_longer_than_the_text_shows_at_once_is_cut_and_says_so(self):
        found = views.dragged(60, 1000, 1000.5)
        self.assertEqual((found["start"], found["end"]), (60, 60 + views.LONGEST))
        self.assertIn("1:00 to 16:40", found["note"])
        self.assertIn(f"{views.LONGEST / 60:.0f} minutes at most", found["note"])

    def test_the_stretch_follows_the_playhead_as_earlier_and_later_would_reach_it(self):
        # Slice 5: the lecture plays on past the stretch, and the text turns to where it is.
        self.assertEqual(views.follow(120, 240, 250, 3600), (240, 360))
        self.assertEqual(views.follow(120, 240, 500, 3600), (480, 600))
        self.assertEqual(views.follow(120, 240, 50, 3600), (0, 120))
        # Inside the stretch nothing moves.
        self.assertEqual(views.follow(120, 240, 130, 3600), (120, 240))
        # A dragged stretch keeps its length.
        self.assertEqual(views.follow(250, 372, 380, 1000.5), (372, 494))
        # The last stretch ends with the tape, and a time at or past the end stays in it.
        self.assertEqual(views.follow(761, 881, 900, 1000.5), (881, 1000.5))
        self.assertEqual(views.follow(761, 881, 1000.5, 1000.5), (881, 1000.5))
        self.assertEqual(views.follow(881, 1000.5, 800, 1000.5), (761, 881))


class Address(Folder):
    """The page address holds the view, so a link or a reload opens the same place (slice 4)."""

    def setUp(self):
        super().setUp()
        write_tables(self.folder)
        write_clips(self.clips, tape_seconds=1000.5)
        self.tables = views.load(self.folder)

    def view(self, search):
        return views.view_from_address(self.tables, search, clips=self.clips)

    def test_the_address_holds_the_view_and_gives_it_back(self):
        self.assertEqual(views.address({"lecture": LECTURE, "marks": "published", "start": 250,
                                        "end": 372}),
                         f"?lecture={LECTURE}&marks=published&from=4:10&to=6:12")
        for shown in ({"lecture": LECTURE, "marks": "elevenlabs", "start": 0, "end": 120},
                      {"lecture": LECTURE, "marks": "published", "start": 250, "end": 372},
                      # The last stretch ends with the tape, between two seconds.
                      {"lecture": LECTURE, "marks": "elevenlabs", "start": 881, "end": 1000.5},
                      {"lecture": QUIET, "marks": "elevenlabs", "start": 0, "end": 60}):
            found = self.view(views.address(shown))
            self.assertEqual({part: found[part] for part in shown}, shown)
            self.assertIsNone(found["refusal"])
            self.assertIsNone(found["note"])

    def test_an_address_with_less_in_it_opens_where_it_says_and_two_minutes_on(self):
        first = sorted(self.tables.titles, key=lambda lecture: self.tables.short[lecture])[0]
        self.assertEqual(self.view(""), {"lecture": first, "marks": "elevenlabs", "start": 0,
                                         "end": 120, "note": None, "refusal": None})
        found = self.view(f"?lecture={LECTURE}&from=4:41")
        self.assertEqual((found["start"], found["end"]), (281, 401))
        found = self.view(f"?lecture={LECTURE}&from=281&to=0:05:00")
        self.assertEqual((found["start"], found["end"]), (281, 300))
        # Past the end of the tape is to the end.
        found = self.view(f"?lecture={LECTURE}&from=16:00&to=20:00")
        self.assertEqual((found["start"], found["end"], found["refusal"]), (960, 1000.5, None))

    def test_only_another_lecture_adds_a_step_to_the_history(self):
        """Mukul, 9 December: a drag, Earlier and Later, a dot and the switch replace the
        history's step; only another lecture adds one, so Back goes to the lecture before."""
        def step(search, view):
            return views.history_step(self.tables, search, view, clips=self.clips)

        here = {"lecture": LECTURE, "marks": "elevenlabs", "start": 240, "end": 360}
        search = views.address(here)
        self.assertIsNone(step(search, here))
        for moved in (dict(here, start=0, end=120), dict(here, start=60, end=660),
                      dict(here, marks="published")):
            self.assertEqual(step(search, moved), {"search": views.address(moved), "add": False})
        other = {"lecture": QUIET, "marks": "elevenlabs", "start": 0, "end": 60}
        self.assertEqual(step(search, other), {"search": views.address(other), "add": True})
        # A bare address, or one naming a lecture the tables lack, shows the first lecture:
        # moving in it replaces the address.
        for bare in ("", "?lecture=nowhere"):
            shown = self.view(bare)
            moved = {"lecture": shown["lecture"], "marks": "elevenlabs", "start": 120,
                     "end": 240}
            self.assertEqual(step(bare, moved), {"search": views.address(moved), "add": False})

    def test_a_stretch_longer_than_the_text_shows_at_once_is_cut_and_says_so(self):
        found = self.view(f"?lecture={LECTURE}&from=1:00&to=15:00")
        self.assertEqual((found["start"], found["end"]), (60, 60 + views.LONGEST))
        self.assertIn("1:00 to 15:00", found["note"])
        self.assertIsNone(found["refusal"])

    def test_an_address_the_page_cannot_follow_is_refused_by_name_and_the_rest_is_kept(self):
        found = self.view("?lecture=nowhere&from=4:00")
        self.assertIn('"nowhere"', found["refusal"])
        self.assertNotEqual(found["lecture"], "nowhere")
        self.assertEqual((found["start"], found["end"]), (0, 120))
        found = self.view(f"?lecture={LECTURE}&marks=whisper&from=4:00")
        self.assertIn('"whisper"', found["refusal"])
        self.assertEqual((found["marks"], found["start"]), ("elevenlabs", 240))
        for search, said in ((f"?lecture={LECTURE}&marks=published&from=abc", '"abc" is not a time'),
                             (f"?lecture={LECTURE}&marks=published&from=4:61", '"4:61" is not a time'),
                             (f"?lecture={LECTURE}&marks=published&from=17:00",
                              "past the end of this lecture at 16:40"),
                             (f"?lecture={LECTURE}&marks=published&from=6:00&to=4:00",
                              "ends before it starts")):
            found = self.view(search)
            self.assertIn(said, found["refusal"] or "", search)
            self.assertEqual((found["lecture"], found["marks"], found["start"], found["end"]),
                             (LECTURE, "published", 0, 120), search)


# ---- the Errors page: every lecture, language by language (plan 2p) ----------------------------
# A lecture of ten minutes whose English errors sit in three places: one at 0:10, two at 5:00 and
# one at 6:40. No two-minute stretch with an erring stop a quarter of the way in holds the three
# at 5:00 and 6:40 together (the first version tried only those, and on Evening darshan named a
# stretch of 74 errors "the most" where one of 81 exists). Its Sanskrit stop has none.
LONG = "long"
LONG_STOPS = [
    stop("0001", 10.0, lecture=LONG, settled="one", published="one", elevenlabs="won",
         words_settled=1, el_errors=1, el_wrong=1, el_missing=0, el_extra=0, pub_errors=0),
    stop("0002", 300.0, lecture=LONG, settled="the holy name", published="the holy name",
         elevenlabs="the", words_settled=3, el_errors=2, el_wrong=0, el_missing=2, el_extra=0,
         pub_errors=0),
    stop("0003", 400.0, lecture=LONG, settled="name", published="name", elevenlabs="name is",
         words_settled=1, el_errors=1, el_wrong=0, el_missing=0, el_extra=1, pub_errors=0),
    stop("0004", 420.0, lecture=LONG, counted_as="sanskrit", language="sanskrit",
         settled="kṛṣṇa", published="kṛṣṇa", elevenlabs="kṛṣṇa", words_settled=1, el_errors=0,
         el_wrong=0, el_missing=0, el_extra=0, pub_errors=0),
]
LONG_LECTURES = [lecture_row(LONG, "english", title="A Long One", minutes=10.0),
                 lecture_row(LONG, "sanskrit", title="A Long One", minutes=10.0)]


class ErrorsByLecture(Folder):
    """The Errors page's chart: each lecture's errors in each language, split into wrong, missing
    and invented words, so the lectures can be compared language by language. No cell or total
    combines languages; the bar is the strict alignment's count and says so, and the figure's
    count rides beside it; under the Overview's minimum a lecture gets counts, not a rate; and a
    click opens the lecture where that language's errors are thickest."""

    def chart(self, **written):
        write_tables(self.folder, **written)
        found = views.lecture_errors(views.load(self.folder), clips=self.clips)
        cells = {(row["lecture"], language): cell
                 for row in found["rows"] for language, cell in row["cells"].items()}
        return found, cells

    def test_each_lecture_has_a_cell_per_language_and_nothing_combines_them(self):
        found, cells = self.chart()
        self.assertEqual([entry["language"] for entry in found["languages"]],
                         list(views.FIGURE_LANGUAGES))
        self.assertEqual([row["lecture"] for row in found["rows"]], [LECTURE, QUIET])
        self.assertEqual(sorted(found), ["forgives", "languages", "minimum", "rows", "says",
                                         "tick"])
        self.assertEqual(sorted(found["rows"][0]), ["cells", "href", "lecture", "minutes", "short",
                                                    "title"])
        # Hand-counted: 0001 has 2 wrong, 0002 2 invented, 0003 2 missing; 0004 is not the
        # lecturer's, 0005 and 0006 are unsettled. The figure forgives one of 0001's.
        english = cells[(LECTURE, "english")]
        self.assertEqual((english["words"], english["wrong"], english["missing"],
                          english["invented"], english["strict"], english["figure"]),
                         (11, 2, 2, 2, 6, 5))
        self.assertEqual((english["stops"], english["owner_trial"]), (3, 0))
        sanskrit = cells[(LECTURE, "sanskrit")]
        self.assertEqual((sanskrit["words"], sanskrit["wrong"], sanskrit["strict"],
                          sanskrit["figure"], sanskrit["owner_trial"]), (2, 2, 2, 0, 1))
        # The quiet lecture has an English stop nobody settled; neither lecture has Bengali.
        self.assertEqual(cells[(QUIET, "english")]["state"], "no-words")
        self.assertEqual(cells[(QUIET, "sanskrit")]["state"], "no-stops")
        self.assertEqual(cells[(LECTURE, "bengali")]["state"], "no-stops")
        self.assertEqual(cells[(QUIET, "english")]["text"], "no words in the figure yet")
        self.assertEqual(cells[(LECTURE, "bengali")]["text"], "no Bengali stops")

    def test_each_languages_cells_add_up_to_the_errors_pages_own_counts(self):
        _, cells = self.chart()
        tables = views.load(self.folder)
        for language in views.FIGURE_LANGUAGES:
            pairs, made = (views.confused_pairs(tables, language), views.runs(tables, language))
            mine = [cell for (_, lang), cell in cells.items() if lang == language]
            # A language with no stops behind the figure has no totals there (Bengali here).
            self.assertEqual(
                [sum(cell[part] for cell in mine)
                 for part in ("stops", "wrong", "missing", "invented", "figure")],
                [pairs.get("stops", 0), pairs["pairs"], made["missing_words"],
                 made["invented_words"], pairs.get("el_errors", 0)], language)

    def test_a_lecture_with_too_few_words_gets_counts_and_no_rate_as_on_the_overview(self):
        _, cells = self.chart()
        english = cells[(LECTURE, "english")]
        self.assertEqual(english["state"], "count")
        self.assertIsNone(english["strict_rate"])
        self.assertIsNone(english["figure_rate"])
        self.assertEqual(english["segments"], [])
        self.assertIsNone(english["tick"])
        self.assertEqual(english["value"], "6 in 11 words")
        self.assertEqual(english["figure_value"], "5")
        self.assertEqual(english["split"], "2 wrong, 2 missing, 2 invented")
        self.assertIn("too few words for a rate: 11 words, and a rate needs 100", english["help"])

    def test_with_enough_words_the_bar_is_the_strict_rate_by_kind_and_the_figure_a_tick(self):
        found, cells = self.chart(minimum=10)
        english = cells[(LECTURE, "english")]
        self.assertEqual(english["state"], "rate")
        self.assertAlmostEqual(english["strict_rate"], 6 / 11)
        self.assertAlmostEqual(english["figure_rate"], 5 / 11)
        self.assertEqual((english["value"], english["figure_value"]), ("54.5%", "45.5%"))
        # English's own scale runs to 60%, so 2 of 11 words is 30.3% of the bar's track each.
        scale = {entry["language"]: entry for entry in found["languages"]}
        self.assertAlmostEqual(scale["english"]["top"], 0.6)
        self.assertEqual(scale["english"]["ticks"], ["0", "20%", "40%", "60%"])
        self.assertEqual([(s["kind"], s["label"], s["count"]) for s in english["segments"]],
                         [("wrong", "wrong", 2), ("missing", "missing", 2),
                          ("extra", "invented", 2)])
        for segment, left in zip(english["segments"], (0.0, 30.30, 60.61)):
            self.assertAlmostEqual(segment["left"], left, places=1)
            self.assertAlmostEqual(segment["width"], 30.30, places=1)
        self.assertAlmostEqual(english["tick"], 75.76, places=1)
        # Sanskrit's 2 words stay under even this minimum, so it has counts and no scale.
        self.assertEqual(cells[(LECTURE, "sanskrit")]["state"], "count")
        self.assertIsNone(scale["sanskrit"]["top"])
        self.assertEqual(scale["sanskrit"]["ticks"], [])

    def test_a_scale_is_round_and_holds_its_languages_highest_rate(self):
        # Four steps at most: in Chrome five put "80%" and "100%" against each other.
        for highest, top, ticks in ((0.126, 0.15, ["0", "5%", "10%", "15%"]),
                                    (0.864, 1.0, ["0", "25%", "50%", "75%", "100%"]),
                                    (0.369, 0.4, ["0", "10%", "20%", "30%", "40%"]),
                                    (0.026, 0.03, ["0", "1%", "2%", "3%"]),
                                    (0.0, 0.01, ["0", "1%"]),
                                    (1.7, 2.0, ["0", "50%", "100%", "150%", "200%"])):
            found = views.scale(highest)
            self.assertAlmostEqual(found["top"], top, msg=highest)
            self.assertEqual(found["ticks"], ticks, highest)

    def test_the_chart_says_which_count_it_shows_and_every_cell_names_both(self):
        found, cells = self.chart(minimum=10)
        self.assertIn("strict alignment", found["says"])
        self.assertIn("figure's count", found["says"])
        self.assertIn("10 words", found["says"])
        english = cells[(LECTURE, "english")]
        self.assertIn("Lec, English.", english["help"])
        self.assertIn("By the strict alignment, nothing forgiven: 6 errors in 11 words (54.5%): "
                      "2 wrong, 2 missing, 2 invented.", english["help"])
        self.assertIn("The figure's count, which forgives only a pair a person accepted onto the "
                      "word list and the same word said just outside the stop: 5 (45.5%).",
                      english["help"])
        sanskrit = cells[(LECTURE, "sanskrit")]
        self.assertIn("1 of 1 stop rests on the owner's trial.", sanskrit["help"])

    def test_strict_first_no_text_says_the_figure_forgives_a_romanisation(self):
        found, cells = self.chart(minimum=10)
        shown = json.dumps([found["says"], found["forgives"], found["tick"],
                            *(cell["help"] for cell in cells.values())])
        self.assertNotIn("romanisation", shown)
        self.assertIn("word list", found["says"])
        self.assertIn("word list", found["tick"])

    def test_older_tables_keep_what_their_figure_forgave(self):
        found, cells = self.chart(minimum=10, schema="eval-tables/0.3")
        for said in (found["says"], found["forgives"], found["tick"],
                     cells[(LECTURE, "english")]["help"]):
            self.assertIn("romanisation a reader accepts", said)
        self.assertEqual(cells[(LECTURE, "english")]["awaiting"],
                         "awaiting review not counted (older tables)")

    def test_a_click_opens_the_lecture_where_that_languages_errors_are_thickest(self):
        found, cells = self.chart(stops=[*STOPS, *LONG_STOPS], lectures=[*LECTURES,
                                                                         *LONG_LECTURES])
        self.assertEqual([row["lecture"] for row in found["rows"]], [LECTURE, LONG, QUIET])
        # Two minutes from 5:00 hold 0002 and 0003, three errors, and no stretch holds more. They
        # are then centred, 5:00 to 6:40 in 4:50 to 6:50, so the text shows what leads up to them.
        english = cells[(LONG, "english")]
        self.assertEqual(english["href"],
                         f"/lecture?lecture={LONG}&marks=elevenlabs&from=4:50&to=6:50")
        self.assertIn("Click to open it on the Lecture page at 4:50 to 6:50, the stretch with "
                      "the most English errors (3).", english["help"])
        # No errors: the lecture from its start. The lecture's name opens it there too.
        sanskrit = cells[(LONG, "sanskrit")]
        self.assertEqual(sanskrit["href"],
                         f"/lecture?lecture={LONG}&marks=elevenlabs&from=0:00&to=2:00")
        self.assertIn("Click to open it on the Lecture page at its start.", sanskrit["help"])
        row = next(row for row in found["rows"] if row["lecture"] == LONG)
        self.assertEqual(row["href"], f"/lecture?lecture={LONG}")
        self.assertEqual((row["short"], row["title"], row["minutes"]), ("Long", "A Long One", 10.0))
        # A cell with no stops opens nothing.
        self.assertIsNone(cells[(LONG, "bengali")]["href"])

    def test_no_reviewer_id_reaches_the_chart(self):
        _, cells = self.chart()
        shown = json.dumps(list(cells.values()), ensure_ascii=False)
        self.assertNotIn("reviewer-04", shown)
        self.assertNotIn("mukul", shown)


class ErrorsAwaitingReview(Folder):
    """Strict first (tables 0.5): beside every figure on the Errors page, what awaits review in
    errors and distinct pairs, and the lowest the figure could go with every pair accepted."""

    def chart(self, minimum=100):
        # 0001's krsna/krishna awaits review; 0002 and 0003 hold nothing that could.
        first = dict(STOPS[0], el_errors_strict=2, el_errors_awaiting=1, charged=[
            {"label": "spelling", "settled": "krsna", "elevenlabs": "krishna", "errors": 1,
             "english": None, "awaiting": True}])
        rest = [dict(row, el_errors_awaiting=0, charged=[])
                if row["counts_in"] == "lecturer" and row["el_errors"] is not None else row
                for row in STOPS[1:]]
        write_tables(self.folder, stops=[first, *rest], minimum=minimum)
        found = views.lecture_errors(views.load(self.folder), clips=self.clips)
        return {(row["lecture"], language): cell
                for row in found["rows"] for language, cell in row["cells"].items()}

    def test_a_rated_cell_carries_what_awaits_review_and_the_lowest_the_figure_could_go(self):
        english = self.chart(minimum=10)[(LECTURE, "english")]
        self.assertEqual((english["awaiting_errors"], english["awaiting_pairs"]), (1, 1))
        # The figure's 5 errors less the 1 awaiting, over 11 words.
        self.assertEqual(english["lowest"], "36.4%")
        self.assertEqual(english["awaiting"], "awaiting 1 in 1 pair, lowest 36.4%")
        self.assertIn("Awaiting review: 1 error in 1 distinct pair; the lowest the figure could "
                      "go, every pair accepted: 4 (36.4%).", english["help"])

    def test_under_the_minimum_the_cell_gives_the_count_it_could_fall_to(self):
        cells = self.chart()
        english = cells[(LECTURE, "english")]
        self.assertIsNone(english["lowest"])
        self.assertEqual(english["awaiting"], "awaiting 1 in 1 pair, lowest 4")
        self.assertIn("every pair accepted: 4.", english["help"])
        sanskrit = cells[(LECTURE, "sanskrit")]
        self.assertEqual(sanskrit["awaiting"], "none awaiting review")
        # A cell with no figure has nothing beside it.
        self.assertIsNone(cells[(QUIET, "english")]["awaiting"])
        self.assertIsNone(cells[(LECTURE, "bengali")]["awaiting"])

    def test_the_errors_charged_tile_and_the_confused_words_say_what_awaits_review(self):
        self.chart()
        found = views.confused_pairs(views.load(self.folder), "english")
        self.assertEqual((found["el_errors"], found["awaiting_errors"], found["awaiting_pairs"]),
                         (5, 1, 1))
        self.assertEqual(found["charged"],
                         "the figure's count; awaiting review 1 in 1 pair, lowest 4")
        marked = {(row["said"], row["written"]): row["awaiting"] for row in found["rows"]}
        self.assertEqual(marked, {("krsna", "krishna"): "yes", ("sutras", "sutra"): ""})
        self.assertIn("figure charges it until", found["note"])
        self.assertNotIn("usually forgives", found["note"])

    def test_the_stops_page_says_what_its_errors_are_in_each_format(self):
        write_tables(self.folder)
        said = views.stops_errors(views.load(self.folder))
        self.assertIn("strict first", said)
        self.assertIn("word list", said)
        self.assertNotIn("import's count", said)
        write_tables(self.folder, schema="eval-tables/0.3")
        self.assertIn("the import's count, less what the \"both are right\" rules forgive",
                      views.stops_errors(views.load(self.folder)))

    def test_older_tables_say_the_tile_and_table_count_nothing_awaiting(self):
        write_tables(self.folder, schema="eval-tables/0.3")
        found = views.confused_pairs(views.load(self.folder), "english")
        self.assertIsNone(found["awaiting_errors"])
        self.assertEqual(found["charged"], "what the figure counts; awaiting review not counted "
                                           "(older tables)")
        self.assertIn("usually forgives", found["note"])
        self.assertTrue(all(row["awaiting"] is None for row in found["rows"]))

class SaidMarked(unittest.TestCase):
    def test_what_was_said_is_marked_and_written_words_nothing_was_said_for_sit_in_place(self):
        found = views.said_marked("the holy name", "the holy holy name is")
        self.assertEqual([(entry["text"], entry["mark"]) for entry in found],
                         [("the", "correct"), ("holy", "extra"), ("holy", "correct"),
                          ("name", "correct"), ("is", "extra")])
        missing = views.said_marked("Kṛṣṇa said this", "said this")
        self.assertEqual([(entry["text"], entry["mark"]) for entry in missing],
                         [("Kṛṣṇa", "missing"), ("said", "correct"), ("this", "correct")])
        self.assertEqual([entry["mark"] for entry in views.said_marked("the name", None)],
                         [None, None])


if __name__ == "__main__":
    unittest.main()
