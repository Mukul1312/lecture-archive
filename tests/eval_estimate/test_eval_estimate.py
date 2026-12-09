"""The estimator: one error rate per language, an interval, and what the figure leaves out.

A rate with an interval is the first number of this evaluation that looks like a result, so what
is pinned here is what it may rest on. The rate is errors over words, added up over lectures, and
a lecture heard only in part counts for the part heard and no more. The interval treats the
lecture as the unit, and it is tested on made-up lectures whose true rate is set here: it must
hold that rate about as often as it claims, and an interval that treats words as the unit must
be seen to fail the same test, or the test proves nothing. Speech that is not the lecturer's,
stops whose timing is in doubt, words no stop asks about and stops nobody answered are counted
beside the figure and never inside it. A figure that cannot be given is null with its reason.
"""

import json
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy import stats

from scripts.eval_estimate import (MIN_LECTURES, TABLES_READ, check_interval, estimate, interval,
                                   made_up_lectures, read_tables, serialise, write)
from scripts.eval_tables import FORMAT as TABLES_FORMAT

NOW = "2026-12-08T00:00:00Z"
DONE = ("answered", "checked", "settled")


def stop(lecture: str, serial: int, language: str, words: int, errors: int, *,
         counts_in: str | None = "lecturer", state: str = "answered", kind: str = "agreement-sample",
         trial_answer: bool = False, by_id: str = "reviewer-01",
         answer: str = "confirmed", forgiven: tuple = (), awaiting: tuple = ()) -> dict:
    """One row of `stops.jsonl`, holding the columns the estimator reads. Ten seconds a stop.

    As in the real table, a stop answered "not the lecturer" settles as empty text: it holds no
    words, and every word ElevenLabs wrote there is an error of the stop. `errors` is what the
    figure charges (tables 0.5, strict first); `forgiven` holds (kind, errors) pairs taken off the
    strict count, and `awaiting` (checked, ElevenLabs, errors) pieces charged as a spelling that
    awaits review. The rest of `errors` is one piece labelled different.
    """
    settled = counts_in is not None
    heard = 0 if counts_in == "not-lecturer" else words
    taken_off = sum(n for _, n in forgiven)
    waiting = sum(n for *_, n in awaiting)
    charged = [{"label": "spelling", "settled": a, "elevenlabs": b, "errors": n, "english": None,
                "awaiting": True} for a, b, n in awaiting]
    if errors > waiting:
        charged.append({"label": "different", "settled": "a", "elevenlabs": "b",
                        "errors": errors - waiting, "english": None, "awaiting": False})
    return {"lecture": lecture, "stop": f"{serial:04d}", "kind": kind, "language": language,
            "counted_as": language, "start": 10.0 * serial, "end": 10.0 * serial + 5,
            "state": state if settled else ("open" if state == "answered" else state),
            "counts_in": counts_in, "timing_in_doubt": counts_in == "timing-in-doubt",
            "by_id": by_id if settled else None,
            "answer": ("not-lecturer" if counts_in == "not-lecturer" else answer) if settled else None,
            "trial_answer": trial_answer if settled else None,
            "settled": "x" if settled else None, "words_asked": heard if settled else words,
            "words_settled": heard if settled else None,
            "el_errors": errors if settled else None,
            "el_errors_import": errors + taken_off if settled else None,
            "el_errors_strict": errors + taken_off if settled else None,
            "el_errors_forgiven": taken_off if settled else None,
            "el_errors_awaiting": waiting if settled else None,
            "forgiven": [{"kind": kind, "settled": "a", "elevenlabs": "b", "errors": n}
                         for kind, n in forgiven] if settled else None,
            "charged": charged if settled else None}


def lecture_of(name: str, language: str, pieces: list[tuple[int, int]], **more) -> list[dict]:
    """A lecture as stop rows: one stop per (words, errors), in tape order."""
    return [stop(name, k + 1, language, words, errors, **more)
            for k, (words, errors) in enumerate(pieces)]


def tables_from(stops: list[dict], unasked: dict | None = None, rules: dict | None = None,
                word_list: dict | None = None) -> dict:
    """The four tables as `read_tables` returns them, added up from stop rows as the build does."""
    unasked = unasked or {}
    lectures = []
    for name in dict.fromkeys(row["lecture"] for row in stops):
        mine = [row for row in stops if row["lecture"] == name]
        complete = all(row["state"] in DONE for row in mine)
        for language in dict.fromkeys(row["counted_as"] for row in mine):
            rows = [row for row in mine if row["counted_as"] == language]
            settled = [row for row in rows if row["settled"] is not None]
            lecturer = [row for row in settled if row["counts_in"] == "lecturer"]
            elsewhere = [row for row in settled if row["counts_in"] == "not-lecturer"]
            doubted = [row for row in rows if row["timing_in_doubt"]]
            sent = [row for row in settled if row["counts_in"] == "sent-back"]
            total = lambda chosen, field: sum(row[field] or 0 for row in chosen)
            gap = unasked.get((name, language), 0)
            words_total = total(rows, "words_asked") + gap
            lectures.append({
                "lecture": name, "title": name.title(), "minutes": 30.0, "language": language,
                "stops_total": len(rows),
                "stops_done": sum(1 for row in rows if row["state"] in DONE),
                "complete": complete, "words_total": words_total, "words_unasked": gap,
                "words_heard": total(settled, "words_settled"),
                "not_lecturer_stops": len(elsewhere),
                "not_lecturer_el_errors": total(elsewhere, "el_errors"),
                "timing_in_doubt_stops": len(doubted),
                "timing_in_doubt_answered": sum(1 for row in doubted if row["state"] in DONE),
                "timing_in_doubt_words": total(doubted, "words_settled"),
                "timing_in_doubt_el_errors": total(doubted, "el_errors"),
                "lecturer_stops": len(lecturer),
                "lecturer_words": total(lecturer, "words_settled"),
                "lecturer_el_words": total(lecturer, "words_settled"),
                "lecturer_el_errors": total(lecturer, "el_errors"),
                "lecturer_el_errors_import": total(lecturer, "el_errors_import"),
                "lecturer_el_errors_strict": total(lecturer, "el_errors_strict"),
                "lecturer_el_forgiven": total(lecturer, "el_errors_forgiven"),
                "lecturer_awaiting_errors": total(lecturer, "el_errors_awaiting"),
                "sent_back_stops": len(sent), "sent_back_words": total(sent, "words_settled"),
                "lecturer_words_owner_trial": total(
                    [row for row in lecturer if row["trial_answer"]], "words_settled"),
                "trial": True})
    manifest = {"schema": TABLES_FORMAT, "export": "2026-12-08T000000Z", "trial": True,
                "rules": {"unknown_stops_counted_as_heard": True,
                          "trial_ids": ["owner-a"], "trial_ids_confirmed": False,
                          "minimum_words_for_a_rate": 100, **(rules or {})},
                "inputs": {"word_list": word_list or {"file": "forgiven-words.json", "version": 1,
                                                      "sha256": "0" * 64, "entries": 0}},
                "rows": {"stops": len(stops), "lectures": len(lectures)}}
    return {"stops": stops, "lectures": lectures, "manifest": manifest,
            "hashes": {name: "0" * 64 for name in ("stops.jsonl", "lectures.jsonl",
                                                    "languages.json", "manifest.json")}}


def language(result: dict, name: str) -> dict:
    return next(entry for entry in result["languages"] if entry["language"] == name)


def run(stops: list[dict], **more) -> dict:
    options = {"owner_trial": "count", "claim": "these-lectures", "now": NOW}
    unasked, rules = more.pop("unasked", None), more.pop("rules", None)
    word_list = more.pop("word_list", None)
    return estimate(tables_from(stops, unasked, rules, word_list), **{**options, **more})


# Six lectures of 400 English words each, at 2, 3, 4, 5, 6 and 10 errors in a hundred.
SIX = [(f"lecture-{k}", errors) for k, errors in enumerate((2, 3, 4, 5, 6, 10), start=1)]


def six_english() -> list[dict]:
    return [row for name, errors in SIX
            for row in lecture_of(name, "english", [(100, errors)] * 4)]


class Interval(unittest.TestCase):
    def test_the_rate_is_errors_over_words_added_up_and_not_an_average_of_lecture_rates(self):
        # One long clean lecture and two short poor ones. Averaging the three lecture rates would
        # give 0.137, as if the short lectures were as long as the long one.
        figure = interval([(10, 1000), (20, 100), (20, 100)])
        self.assertAlmostEqual(figure["rate"], 50 / 1200)
        self.assertEqual((figure["errors"], figure["words"], figure["lectures"]), (50, 1200, 3))

    def test_the_interval_is_a_t_interval_over_lectures_on_the_log_of_the_rate(self):
        units = [(12, 400), (30, 500), (9, 300), (40, 800)]
        errors, words = sum(e for e, _ in units), sum(w for _, w in units)
        rate, n = errors / words, len(units)
        # The spread, by leaving each lecture out in turn.
        without = [(errors - e) / (words - w) for e, w in units]
        centre = sum(without) / n
        spread = math.sqrt((n - 1) / n * sum((r - centre) ** 2 for r in without))
        reach = stats.t.ppf(0.975, n - 1) * spread / rate
        figure = interval(units)
        self.assertAlmostEqual(figure["low"], rate * math.exp(-reach))
        self.assertAlmostEqual(figure["high"], rate * math.exp(reach))
        self.assertEqual(figure["level"], 0.95)
        self.assertLess(figure["low"], rate)
        self.assertLess(rate, figure["high"])

    def test_lectures_that_all_run_at_one_rate_give_an_interval_of_no_width(self):
        figure = interval([(5, 100), (10, 200), (15, 300)])
        self.assertAlmostEqual(figure["low"], 0.05)
        self.assertAlmostEqual(figure["high"], 0.05)

    def test_too_few_lectures_gives_the_rate_and_no_interval_with_the_reason(self):
        figure = interval([(5, 200), (9, 300)][:MIN_LECTURES - 1])
        self.assertAlmostEqual(figure["rate"], 14 / 500)
        self.assertIsNone(figure["low"])
        self.assertIsNone(figure["high"])
        self.assertIn("2 lectures", figure["interval_reason"])

    def test_too_few_words_gives_no_rate_and_no_interval_with_the_reason(self):
        figure = interval([(3, 30), (2, 30), (4, 30)])
        self.assertIsNone(figure["rate"])
        self.assertIn("90 words", figure["rate_reason"])
        self.assertIsNone(figure["low"])
        self.assertEqual((figure["errors"], figure["words"]), (9, 90))

    def test_no_errors_at_all_gives_a_rate_of_zero_and_no_interval(self):
        figure = interval([(0, 200), (0, 300), (0, 250)])
        self.assertEqual(figure["rate"], 0.0)
        self.assertIsNone(figure["low"])
        self.assertIn("no error", figure["interval_reason"])

    def test_a_lecture_with_no_words_is_not_a_lecture_of_this_language(self):
        self.assertEqual(interval([(5, 200), (9, 300), (4, 250), (0, 0)])["lectures"], 3)


class Coverage(unittest.TestCase):
    """Made-up lectures whose true rate is set here."""

    @classmethod
    def setUpClass(cls):
        cls.rows = check_interval(trials=1200, seed=20261208)

    def test_made_up_lectures_have_the_sizes_asked_for_and_errors_that_differ_by_lecture(self):
        rng = np.random.default_rng(1)
        lectures = made_up_lectures(rng, lectures=200, rate=0.05, spread=0.03, sizes=(700, 5200))
        words = [w for _, w in lectures]
        rates = [e / w for e, w in lectures]
        self.assertTrue(all(690 <= w <= 5200 for w in words))
        self.assertAlmostEqual(float(np.mean(rates)), 0.05, delta=0.008)
        self.assertAlmostEqual(float(np.std(rates)), 0.03, delta=0.008)

    def test_the_interval_holds_the_true_rate_about_as_often_as_it_claims(self):
        self.assertGreaterEqual(len(self.rows), 6)
        for row in self.rows:
            with self.subTest(row["made_up"], lectures=row["lectures"]):
                self.assertEqual(row["claimed"], 0.95)
                self.assertGreaterEqual(row["held"], 0.90)
                self.assertLessEqual(row["held"], 0.975)

    def test_an_interval_that_treats_words_as_the_unit_fails_the_same_test(self):
        # If it passed, the made-up lectures would be too alike to test anything.
        for row in self.rows:
            with self.subTest(row["made_up"], lectures=row["lectures"]):
                self.assertLess(row["held_with_words_as_the_unit"], 0.80)

    def test_the_same_seed_gives_the_same_table(self):
        self.assertEqual(check_interval(trials=60, seed=7), check_interval(trials=60, seed=7))
        self.assertNotEqual(check_interval(trials=60, seed=7), check_interval(trials=60, seed=8))


class Languages(unittest.TestCase):
    def test_each_language_has_its_own_figure_and_none_combines_them(self):
        stops = six_english()
        for name, errors in SIX:
            stops += lecture_of(name, "sanskrit", [(50, 5 * errors)] * 2)
        result = run(stops)
        english, sanskrit = language(result, "english"), language(result, "sanskrit")
        self.assertAlmostEqual(english["figure"]["rate"], 120 / 2400)
        self.assertAlmostEqual(sanskrit["figure"]["rate"], 300 / 600)
        self.assertEqual([entry["language"] for entry in result["languages"]],
                         ["english", "sanskrit"])
        # Nothing in the file adds the languages together: figures live only inside a language.
        self.assertFalse({"figure", "words", "errors", "rate", "lectures"} & set(result))

    def test_sanskrit_and_bengali_carry_no_pass_mark_and_say_why(self):
        stops = []
        for name, errors in SIX:
            stops += lecture_of(name, "sanskrit", [(60, errors)] * 2)
            stops += lecture_of(name, "bengali", [(60, errors)] * 2)
        result = run(stops)
        for name in ("sanskrit", "bengali"):
            entry = language(result, name)
            self.assertIsNotNone(entry["figure"]["low"])
            self.assertIsNone(entry["pass_mark"])
            self.assertIn("verses", entry["pass_mark_reason"])

    def test_mixed_and_unknown_stops_are_counted_and_given_no_rate(self):
        stops = six_english()
        for name, errors in SIX:
            stops += lecture_of(name, "mixed", [(60, errors)] * 2)
            stops += lecture_of(name, "unknown", [(60, errors)] * 2)
        result = run(stops)
        for name in ("mixed", "unknown"):
            entry = language(result, name)
            self.assertIsNone(entry["figure"]["rate"])
            self.assertIsNone(entry["figure"]["low"])
            self.assertEqual(entry["figure"]["words"], 720)
        self.assertIn("more than one language", language(result, "mixed")["figure"]["rate_reason"])
        self.assertIn("named no language", language(result, "unknown")["figure"]["rate_reason"])

    def test_the_per_lecture_figures_stand_beside_the_interval(self):
        entry = language(run(six_english()), "english")
        self.assertEqual([(row["lecture"], row["errors"], row["words"]) for row in entry["lectures"]],
                         [(name, 4 * errors, 400) for name, errors in SIX])
        self.assertEqual([row["rate"] for row in entry["lectures"]],
                         [errors / 100 for _, errors in SIX])

    def test_each_lecture_row_says_what_the_rate_would_be_without_that_lecture(self):
        entry = language(run(six_english()), "english")
        # Without the sixth lecture, at 10 in a hundred: 2 + 3 + 4 + 5 + 6 in five hundred.
        self.assertEqual(entry["lectures"][-1]["rate_without_it"], 0.04)
        self.assertEqual(entry["lectures"][0]["rate_without_it"], 0.056)
        alone = language(run(lecture_of("only", "english", [(100, 5)] * 4)), "english")
        self.assertIsNone(alone["lectures"][0]["rate_without_it"])

    def test_a_lecture_under_a_hundred_words_has_no_rate_of_its_own_and_still_counts(self):
        stops = six_english() + lecture_of("short", "english", [(10, 2)] * 4)
        entry = language(run(stops), "english")
        short = entry["lectures"][-1]
        self.assertIsNone(short["rate"])
        self.assertIn("40 words", short["rate_reason"])
        self.assertAlmostEqual(entry["figure"]["rate"], 128 / 2440)
        self.assertEqual(entry["figure"]["lectures"], 7)


class OutsideTheFigure(unittest.TestCase):
    def test_only_the_lecturers_stops_feed_the_rate_and_the_rest_are_counts(self):
        stops = six_english()
        stops += [stop("lecture-1", 90, "english", 12, 12, counts_in="not-lecturer"),
                  stop("lecture-1", 91, "english", 12, 12, counts_in="not-lecturer"),
                  stop("lecture-2", 92, "english", 7, 6, counts_in="timing-in-doubt")]
        entry = language(run(stops), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 120 / 2400)
        outside = entry["outside_the_figure"]
        self.assertEqual(outside["not_the_lecturer"], {"stops": 2, "elevenlabs_words": 24})
        self.assertEqual(outside["timing_in_doubt"],
                         {"stops": 1, "answered": 1, "words": 7, "elevenlabs_errors": 6})

    def test_a_word_no_stop_asks_about_is_in_the_share_and_never_counted_as_right(self):
        with_gap = language(run(six_english(), unasked={("lecture-1", "english"): 600}), "english")
        without = language(run(six_english()), "english")
        self.assertEqual(with_gap["figure"], without["figure"])
        self.assertEqual(with_gap["words"]["in_the_lectures"], 3000)
        self.assertEqual(with_gap["words"]["in_the_figure"], 2400)
        self.assertEqual(with_gap["words"]["no_stop_asks_about"], 600)
        self.assertAlmostEqual(with_gap["words"]["share_in_the_figure"], 0.8)
        self.assertEqual(without["words"]["share_in_the_figure"], 1.0)

    def test_every_word_of_the_lectures_is_in_one_place_and_the_places_add_up(self):
        stops = six_english()
        stops += [stop("lecture-1", 90, "english", 12, 12, counts_in="not-lecturer"),
                  stop("lecture-2", 92, "english", 7, 6, counts_in="timing-in-doubt"),
                  stop("lecture-3", 93, "english", 9, 0, counts_in=None)]
        words = language(run(stops, unasked={("lecture-4", "english"): 50}), "english")["words"]
        self.assertEqual(words["in_the_lectures"],
                         words["in_the_figure"] + words["no_elevenlabs_version"]
                         + words["timing_in_doubt"] + words["in_stops_with_nothing_settled"]
                         + words["left_out_as_the_owners_trial"] + words["no_stop_asks_about"])
        self.assertEqual(words["in_stops_with_nothing_settled"], 9)

    def test_a_stop_nobody_played_is_left_out_and_counted_beside_the_figure(self):
        # Nothing played on its own screen and no neighbouring clip reached it (Mukul, 8 December
        # 2026): its answer may not rest on listening, so it goes back to the same reviewer.
        stops = six_english() + [stop("lecture-1", 94, "english", 10, 3, counts_in="not-played")]
        entry = language(run(stops), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 120 / 2400)
        self.assertEqual(entry["outside_the_figure"]["not_played"],
                         {"stops": 1, "words": 10, "elevenlabs_errors": 3})
        self.assertEqual(entry["words"]["not_played"], 10)
        self.assertIn("no record that their audio was played", " ".join(entry["leaves_out"]))

    def test_a_place_the_estimator_does_not_know_is_refused_never_taken_as_the_lecturers(self):
        stops = six_english() + [stop("lecture-1", 95, "english", 10, 3, counts_in="somewhere-new")]
        with self.assertRaisesRegex(ValueError, "refused.*somewhere-new"):
            run(stops)

    def test_what_the_figure_leaves_out_is_said_in_words_with_its_counts(self):
        stops = six_english() + [stop("lecture-1", 90, "english", 12, 12, counts_in="not-lecturer")]
        entry = language(run(stops, unasked={("lecture-1", "english"): 600}), "english")
        said = " ".join(entry["leaves_out"])
        self.assertIn("600 words", said)
        self.assertIn("not the lecturer", said)
        self.assertIn("neither text", said)


class StrictFirst(unittest.TestCase):
    """Strict first (plan 2s; Mukul, 9 December 2026, evening): the figure charges every
    difference left after the scorer's normalisation; the word list and an identical word just
    outside a "both fine" stop are taken off and stand beside it by kind; what a person could
    still accept awaits review, and every figure says how much and how low it could go. The stops
    sent back to their reviewer sit outside it in their own count (plan 2l, rule 7)."""

    def stops(self) -> list[dict]:
        both = {"answer": "both-right", "kind": "word-disagreement"}
        return six_english() + [
            stop("lecture-1", 60, "english", 3, 2, forgiven=(("window", 1),),
                 awaiting=(("krsna", "krishna", 2),), **both),
            stop("lecture-2", 61, "english", 4, 3,
                 awaiting=(("krsna", "krishna", 1), ("caitanya", "chaitanya", 1))),
            stop("lecture-3", 62, "english", 1, 0, forgiven=(("listed", 1),),
                 answer="chose-version")]

    def test_the_figure_charges_what_is_left_and_the_forgiven_stand_beside_it_by_kind(self):
        entry = language(run(self.stops()), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 125 / 2408)
        self.assertEqual(entry["forgiven"], {"stops": 2, "errors": 2, "listed": 1, "window": 1})

    def test_every_charged_error_is_under_one_label(self):
        entry = language(run(self.stops()), "english")
        self.assertEqual(entry["charged"], {"spelling": 4, "joined": 0, "english": 0,
                                            "different": 121, "one-text": 0})
        self.assertEqual(sum(entry["charged"].values()), entry["figure"]["errors"])

    def test_the_figure_says_what_awaits_review_and_how_low_it_could_go(self):
        figure = language(run(self.stops()), "english")["figure"]
        waiting = figure["awaiting_review"]
        # `krsna / krishna` at two stops in two lectures is one pair.
        self.assertEqual((waiting["errors"], waiting["pairs"], waiting["stops"]), (4, 2, 2))
        lowest = waiting["if_all_accepted"]
        self.assertAlmostEqual(lowest["rate"], 121 / 2408)
        self.assertEqual(lowest["errors"], figure["errors"] - 4)
        self.assertIsNotNone(lowest["low"])

    def test_every_figure_carries_its_own_line(self):
        entry = language(run(self.stops()), "english")
        for figure in (entry["figure"], entry["whole_lectures_only"],
                       entry["answered_both_are_right"]["figure_if_not_errors"]):
            self.assertIn("awaiting_review", figure)
        # The "both are right" figure has already taken off #0060's errors, its pair among them.
        second = entry["answered_both_are_right"]["figure_if_not_errors"]["awaiting_review"]
        self.assertEqual((second["errors"], second["pairs"], second["stops"]), (2, 2, 1))
        self.assertAlmostEqual(second["if_all_accepted"]["rate"], 121 / 2408)

    def test_each_lecture_row_says_what_awaits_review_in_it(self):
        rows = {row["lecture"]: row for row in language(run(self.stops()), "english")["lectures"]}
        self.assertEqual((rows["lecture-2"]["awaiting_errors"], rows["lecture-2"]["awaiting_pairs"]),
                         (2, 2))
        self.assertAlmostEqual(rows["lecture-2"]["rate_if_all_accepted"], 13 / 404, places=4)
        self.assertEqual(rows["lecture-4"]["awaiting_errors"], 0)
        self.assertEqual(rows["lecture-4"]["rate_if_all_accepted"], rows["lecture-4"]["rate"])

    def test_a_figure_withheld_withholds_its_lowest_too(self):
        archive = language(run(self.stops(), claim="archive"), "english")["figure"]
        self.assertIsNone(archive["rate"])
        self.assertIsNone(archive["awaiting_review"]["if_all_accepted"]["rate"])
        self.assertEqual(archive["awaiting_review"]["errors"], 4)
        rows = six_english() + [stop("lecture-1", 60, "mixed", 200, 9,
                                     awaiting=(("krsna", "krishna", 3),))]
        mixed = language(run(rows), "mixed")["figure"]
        self.assertIsNone(mixed["awaiting_review"]["if_all_accepted"]["rate"])
        self.assertEqual(mixed["awaiting_review"]["errors"], 3)

    def test_a_stop_whose_awaiting_errors_do_not_add_up_is_refused(self):
        rows = self.stops()
        rows[-2]["el_errors_awaiting"] = 1
        with self.assertRaisesRegex(ValueError, "refused.*awaiting"):
            run(rows)

    def test_a_stop_whose_labels_do_not_add_up_is_refused(self):
        rows = self.stops()
        rows[-2]["charged"] = rows[-2]["charged"][:1]
        with self.assertRaisesRegex(ValueError, "refused.*label"):
            run(rows)

    def test_a_stop_sent_back_is_left_out_and_counted_beside_the_figure(self):
        stops = six_english() + [stop("lecture-1", 93, "english", 4, 2, counts_in="sent-back",
                                      answer="both-right", kind="word-disagreement")]
        entry = language(run(stops), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 120 / 2400)
        self.assertEqual(entry["outside_the_figure"]["sent_back"],
                         {"stops": 1, "words": 4, "elevenlabs_errors": 2})
        self.assertEqual(entry["words"]["sent_back"], 4)
        self.assertIn("sent back", " ".join(entry["leaves_out"]))

    def test_a_stop_whose_forgiven_errors_do_not_add_up_is_refused(self):
        rows = self.stops()
        rows[-1]["el_errors_strict"] = 5
        with self.assertRaisesRegex(ValueError, "refused.*forgiven"):
            run(rows)

    def test_the_word_list_version_used_is_named_in_the_estimate(self):
        listed = {"file": "forgiven-words.json", "version": 4, "sha256": "1" * 64, "entries": 7}
        result = run(self.stops(), word_list=listed)
        self.assertEqual(result["rules"]["word_list"], listed)
        self.assertIn("word list", result["rules"]["error"])


class BothAreRight(unittest.TestCase):
    """The import settles "both are right" as the published words, so ElevenLabs's own wording
    there is an error of the stop although its reviewer accepted it."""

    def stops(self) -> list[dict]:
        return six_english() + [
            stop("lecture-1", 60, "english", 1, 1, answer="both-right", kind="word-disagreement"),
            stop("lecture-1", 61, "english", 2, 2, answer="both-right", kind="word-disagreement"),
            stop("lecture-2", 62, "english", 1, 0, answer="both-right", kind="word-disagreement")]

    def test_the_figure_keeps_the_imports_count_and_says_how_much_of_it_they_are(self):
        entry = language(run(self.stops()), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 123 / 2404)
        both = entry["answered_both_are_right"]
        self.assertEqual((both["stops"], both["stops_charging_an_error"], both["errors"]),
                         (3, 2, 3))

    def test_a_second_labelled_figure_takes_those_errors_off_and_nothing_else(self):
        entry = language(run(self.stops()), "english")
        second = entry["answered_both_are_right"]["figure_if_not_errors"]
        self.assertAlmostEqual(second["rate"], 120 / 2404)
        self.assertEqual(second["errors"], entry["figure"]["errors"] - 3)
        self.assertEqual(second["words"], entry["figure"]["words"])
        self.assertEqual(second["lectures"], entry["figure"]["lectures"])
        self.assertIsNotNone(second["low"])

    def test_a_language_with_no_rate_has_no_second_rate_either(self):
        rows = six_english() + [stop("lecture-1", 60, "mixed", 200, 9, answer="both-right")]
        second = language(run(rows), "mixed")["answered_both_are_right"]
        self.assertEqual(second["errors"], 9)
        self.assertIsNone(second["figure_if_not_errors"]["rate"])


class PartAnswered(unittest.TestCase):
    """A lecture answered only in its first part counts for that part, and is not weighted up."""

    def stops(self) -> list[dict]:
        rows = six_english()
        # A seventh lecture: 5 errors a hundred in its first two stops; the last two never heard.
        rows += lecture_of("lecture-7", "english", [(100, 5), (100, 5)])
        rows += [stop("lecture-7", 3, "english", 100, 0, counts_in=None),
                 stop("lecture-7", 4, "english", 100, 0, counts_in=None)]
        return rows

    def test_it_counts_for_the_words_heard_and_no_more(self):
        entry = language(run(self.stops()), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], (120 + 10) / (2400 + 200))
        self.assertEqual(entry["figure"]["lectures"], 7)
        seventh = entry["lectures"][-1]
        self.assertEqual((seventh["errors"], seventh["words"]), (10, 200))

    def test_it_is_marked_with_where_on_the_tape_the_answers_stop(self):
        seventh = language(run(self.stops()), "english")["lectures"][-1]
        self.assertEqual(seventh["answered"], "part")
        self.assertEqual(seventh["tape"], {
            "stops": 4, "unanswered": 2, "unanswered_after_the_last_answered": 2,
            "last_answered_minute": 0.3, "last_stop_minute": 0.7})
        first = language(run(self.stops()), "english")["lectures"][0]
        self.assertEqual(first["answered"], "whole")
        self.assertEqual(first["tape"]["unanswered"], 0)

    def test_unanswered_stops_scattered_through_the_tape_are_told_from_an_unheard_end(self):
        rows = six_english()
        rows += [stop("lecture-7", 1, "english", 100, 5),
                 stop("lecture-7", 2, "english", 100, 0, counts_in=None, state="needs-decision"),
                 stop("lecture-7", 3, "english", 100, 5),
                 stop("lecture-7", 4, "english", 100, 5)]
        tape = language(run(rows), "english")["lectures"][-1]["tape"]
        self.assertEqual((tape["unanswered"], tape["unanswered_after_the_last_answered"]), (1, 0))

    def test_the_figure_from_whole_lectures_alone_stands_beside_it(self):
        entry = language(run(self.stops()), "english")
        self.assertAlmostEqual(entry["whole_lectures_only"]["rate"], 120 / 2400)
        self.assertEqual(entry["whole_lectures_only"]["lectures"], 6)
        self.assertEqual(entry["words"]["in_stops_with_nothing_settled"], 200)
        self.assertEqual(entry["outside_the_figure"]["nothing_settled"],
                         {"stops": 2, "unanswered": 2, "answered_without_text": 0})

    def test_a_lecture_is_part_answered_when_any_of_its_stops_is_open_whatever_the_language(self):
        rows = six_english() + [stop("lecture-1", 80, "unknown", 6, 0, counts_in=None)]
        first = language(run(rows), "english")["lectures"][0]
        self.assertEqual(first["answered"], "part")


class Decisions(unittest.TestCase):
    def stops(self) -> list[dict]:
        rows = six_english()
        # The owner's trial answers: the whole of an eighth lecture and one stop of the first.
        rows += lecture_of("lecture-8", "english", [(100, 20)] * 4, trial_answer=True,
                           by_id="owner-a")
        rows.append(stop("lecture-1", 50, "english", 100, 20, trial_answer=True, by_id="owner-a"))
        return rows

    def test_the_owners_trial_answers_count_when_he_says_they_count(self):
        entry = language(run(self.stops(), owner_trial="count"), "english")
        self.assertAlmostEqual(entry["figure"]["rate"], (120 + 80 + 20) / (2400 + 400 + 100))
        self.assertEqual(entry["words"]["in_the_figure_from_the_owners_trial"], 500)

    def test_left_out_they_are_stops_nobody_answered(self):
        result = run(self.stops(), owner_trial="leave-out")
        entry = language(result, "english")
        self.assertAlmostEqual(entry["figure"]["rate"], 120 / 2400)
        self.assertEqual(entry["figure"]["lectures"], 6)
        self.assertEqual(entry["words"]["left_out_as_the_owners_trial"], 500)
        self.assertEqual(entry["lectures"][0]["answered"], "part")
        self.assertEqual(result["rules"]["owner_trial_answers"], "leave-out")

    def test_the_archive_cannot_be_claimed_from_lectures_not_drawn_at_random(self):
        result = run(six_english(), claim="archive")
        entry = language(result, "english")
        self.assertIsNone(entry["figure"]["rate"])
        self.assertIn("at random", entry["figure"]["rate_reason"])
        self.assertEqual(len(entry["lectures"]), 6)

    def test_the_file_says_which_decisions_it_was_made_under(self):
        rules = run(self.stops())["rules"]
        self.assertEqual(rules["claim"], "these-lectures")
        self.assertEqual(rules["owner_trial_answers"], "count")
        self.assertIs(rules["unknown_stops_counted_as_heard"], True)
        self.assertEqual(rules["trial_ids"], ["owner-a"])
        self.assertIs(rules["trial_ids_confirmed"], False)

    def test_a_decision_that_was_not_made_is_refused(self):
        for options in ({"owner_trial": "perhaps"}, {"claim": "everything"}):
            with self.subTest(options), self.assertRaisesRegex(ValueError, "refused"):
                run(six_english(), **options)


class Refusals(unittest.TestCase):
    def test_stop_rows_that_do_not_add_up_to_the_lecture_rows_are_refused(self):
        tables = tables_from(six_english())
        tables["lectures"][0]["lecturer_el_errors"] += 1
        with self.assertRaisesRegex(ValueError, "refused.*lecture-1.*do not add up"):
            estimate(tables, owner_trial="count", claim="these-lectures", now=NOW)

    def test_a_lecture_whose_agreed_pieces_were_sampled_is_refused(self):
        # Sixty disagreements and three agreed pieces: what a package that samples would hold.
        rows = six_english()
        rows += lecture_of("sampled", "english", [(4, 1)] * 60, kind="word-disagreement")
        rows += [stop("sampled", 100 + k, "english", 6, 0) for k in range(3)]
        with self.assertRaisesRegex(ValueError, "refused.*sampled.*chance"):
            run(rows)

    def test_tables_of_another_format_are_refused(self):
        tables = tables_from(six_english())
        tables["manifest"]["schema"] = "eval-tables/9.0"
        with self.assertRaisesRegex(ValueError, "refused.*eval-tables/9.0"):
            estimate(tables, owner_trial="count", claim="these-lectures", now=NOW)


class Files(unittest.TestCase):
    def folder(self, parent: str, stops: list[dict]) -> Path:
        tables = tables_from(stops)
        folder = Path(parent) / "eval" / tables["manifest"]["export"]
        folder.mkdir(parents=True)
        lines = lambda rows: "".join(json.dumps(row) + "\n" for row in rows)
        (folder / "stops.jsonl").write_text(lines(tables["stops"]), encoding="utf-8")
        (folder / "lectures.jsonl").write_text(lines(tables["lectures"]), encoding="utf-8")
        (folder / "languages.json").write_text("{}", encoding="utf-8")
        (folder / "manifest.json").write_text(json.dumps(tables["manifest"]), encoding="utf-8")
        return folder

    def test_the_estimate_names_the_tables_it_read_by_their_hash(self):
        import hashlib
        with tempfile.TemporaryDirectory() as parent:
            folder = self.folder(parent, six_english())
            result = estimate(read_tables(folder), owner_trial="count", claim="these-lectures",
                              now=NOW)
            self.assertEqual(sorted(result["tables"]), sorted(TABLES_READ))
            for name in TABLES_READ:
                self.assertEqual(result["tables"][name],
                                 hashlib.sha256((folder / name).read_bytes()).hexdigest())
            self.assertEqual(result["export"], "2026-12-08T000000Z")

    def test_a_table_with_fewer_rows_than_its_manifest_says_is_refused(self):
        with tempfile.TemporaryDirectory() as parent:
            folder = self.folder(parent, six_english())
            lines = (folder / "stops.jsonl").read_text(encoding="utf-8").splitlines(True)
            (folder / "stops.jsonl").write_text("".join(lines[:-1]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "refused.*stops.jsonl"):
                read_tables(folder)

    def test_it_is_written_beside_the_tables_and_twice_gives_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as parent:
            folder = self.folder(parent, six_english())
            make = lambda: estimate(read_tables(folder), owner_trial="count",
                                    claim="these-lectures", now=NOW)
            write(make(), folder)
            first = (folder / "estimate.json").read_bytes()
            write(make(), folder)
            self.assertEqual((folder / "estimate.json").read_bytes(), first)
            self.assertEqual(first, serialise(make()))
            self.assertEqual(sorted(path.name for path in folder.iterdir()),
                             ["estimate.json", "languages.json", "lectures.jsonl",
                              "manifest.json", "stops.jsonl"])

    def test_an_estimate_made_under_other_decisions_is_not_written_over(self):
        with tempfile.TemporaryDirectory() as parent:
            folder = self.folder(parent, six_english())
            tables = read_tables(folder)
            write(estimate(tables, owner_trial="count", claim="these-lectures", now=NOW), folder)
            other = estimate(tables, owner_trial="leave-out", claim="these-lectures", now=NOW)
            with self.assertRaisesRegex(ValueError, "refused.*rules"):
                write(other, folder)
            write(other, folder, replace=True)
            kept = json.loads((folder / "estimate.json").read_text(encoding="utf-8"))
            self.assertEqual(kept["rules"]["owner_trial_answers"], "leave-out")


if __name__ == "__main__":
    unittest.main()
