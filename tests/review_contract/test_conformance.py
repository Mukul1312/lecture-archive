"""The shared review format, as both projects must read it.

`contracts/review/` is the published format between this repository and the review app. The
app checks the same examples with Ajv and its own TypeScript rules, so these tests are the
Python half of one agreement: every golden example must give exactly the result
`examples/index.json` states. A failing example must break the rule it names and no other,
because an example that breaks two rules proves nothing about either.

The schema cannot compare one field with another, so the rules in the format's README (P1-P11,
A1-A10, C1-C3, R1, and D1, which refuses nothing) are code. Only some of them have an invalid
example, so each of the others is broken here once, in memory, on a copy of the valid example.
"""

import copy
import hashlib
import json
import unittest

from scripts.review_contract import (CONTRACT, accepted_rules, answer_rules, language_missing,
                                     package_rules, read_items, refuse_unknown_version,
                                     republish_rules, results_rules, schema_errors, stop_complete)

EXAMPLES = CONTRACT / "examples"
INDEX = json.loads((EXAMPLES / "index.json").read_text(encoding="utf-8"))


def sha(name: str) -> str:
    return hashlib.sha256((EXAMPLES / name).read_bytes()).hexdigest()


def items(name: str) -> list:
    return read_items(EXAMPLES / name)


def broken(example: dict, found: list) -> set[str]:
    """Which rules the example's records break, checked against the files it names."""
    kind = example["schema"].removesuffix(".schema.json")
    if kind == "lecture-review-package":
        rules = {b.rule for b in package_rules(found[0])}
        if "previous" in example:                       # a later version: P11 against it
            rules |= {b.rule for b in republish_rules(items(example["previous"])[0], found[0])}
        return rules
    if kind == "review-answers":
        package = example["package"]
        return {b.rule for b in answer_rules(found, {sha(package): items(package)[0]})}
    if kind == "accepted-answers":
        return {b.rule for b in accepted_rules(found[0], items(example["package"])[0],
                                               sha(example["package"]), items(example["answers"]),
                                               sha(example["answers"]))}
    return {b.rule for b in results_rules(found[0], sha(example["package"]),
                                          items(example["answers"]), sha(example["answers"]),
                                          items(example["accepted"])[0], sha(example["accepted"]))}


class GoldenExampleTests(unittest.TestCase):
    def test_every_example_gives_the_result_its_index_states(self):
        self.assertTrue(INDEX["examples"])
        for example in INDEX["examples"]:
            with self.subTest(example["file"]):
                kind = example["schema"].removesuffix(".schema.json")
                found = items(example["file"])
                errors = [e for item in found for e in schema_errors(kind, item)]
                if example["expect"] == "fails-schema":
                    self.assertTrue(errors, "the schema accepted an example that must fail it")
                    continue
                self.assertEqual(errors, [])
                expected = set() if example["expect"] == "valid" else {example["rule"]}
                self.assertEqual(broken(example, found), expected)
                if "completes_its_stop" in example:         # rule D1, never a refusal
                    package = items(example["package"])[0]
                    for record in found:
                        answered = next(s for s in package["stops"] if s["id"] == record["stop"])
                        self.assertEqual(stop_complete("answered", answered, record),
                                         example["completes_its_stop"])

    def test_every_example_file_is_listed_in_the_index(self):
        # An unlisted example is checked by nobody, on either side.
        listed = {example["file"] for example in INDEX["examples"]}
        on_disk = {p.relative_to(EXAMPLES).as_posix() for p in EXAMPLES.rglob("*.json*")} - {"index.json"}
        self.assertEqual(on_disk, listed)

    def test_the_example_answers_name_the_example_package_by_its_real_hash(self):
        # The hash is over bytes, so a CRLF checkout would break it without changing a word.
        package_sha = sha("valid/package-bg-3-37-brisbane.json")
        for record in items("valid/answers-bg-3-37-brisbane.jsonl"):
            self.assertEqual(record["package"]["sha256"], package_sha)


class VersionTests(unittest.TestCase):
    def test_a_newer_minor_version_is_refused_until_the_reader_is_updated(self):
        package = items("valid/package-bg-3-37-brisbane.json")[0]
        refuse_unknown_version("lecture-review-package", package)
        package["schema"] = "lecture-review-package/1.1"
        self.assertEqual(schema_errors("lecture-review-package", package), [])
        with self.assertRaises(ValueError):
            refuse_unknown_version("lecture-review-package", package)


def valid_package() -> dict:
    return copy.deepcopy(items("valid/package-bg-3-37-brisbane.json")[0])


def stop(package: dict, serial: str) -> dict:
    return next(s for s in package["stops"] if s["id"].endswith(serial))


class PackageRuleTests(unittest.TestCase):
    """Each rule broken once, so a rule that never fires cannot pass unnoticed."""

    def assertBreaks(self, package: dict, rule: str):
        self.assertEqual(schema_errors("lecture-review-package", package), [])
        self.assertEqual({b.rule for b in package_rules(package)}, {rule})

    def test_the_valid_example_breaks_nothing(self):
        self.assertEqual(package_rules(valid_package()), [])

    def test_p2_a_span_that_runs_backwards(self):
        package = valid_package()
        package["untranscribed"][1] = {"start": 2516.495, "end": 2506.442}
        self.assertBreaks(package, "P2")

    def test_p2_a_word_with_only_one_time(self):
        package = valid_package()
        stop(package, "#0012")["versions"][0]["words"][0]["end"] = None
        self.assertBreaks(package, "P2")

    def test_p2_an_untimed_word_that_did_not_come_from_the_published_text(self):
        # Only the aligner leaves a word unplaced; a recogniser's word always has its time.
        package = valid_package()
        word = stop(package, "#0012")["versions"][1]["words"][0]
        word["start"] = word["end"] = None
        self.assertBreaks(package, "P2")

    def test_p3_a_clip_that_does_not_cover_its_stop(self):
        package = valid_package()
        stop(package, "#0088")["context"]["end"] = 1217.0
        # Its last word now lies outside the clip as well, so P10 fires with it.
        self.assertEqual({b.rule for b in package_rules(package)}, {"P3", "P10"})

    def test_p5_a_stop_id_from_another_lecture(self):
        package = valid_package()
        old = stop(package, "#0088")["id"]
        stop(package, "#0088")["id"] = "another-lecture#0088"
        for word in package["transcript"]["words"]:
            if word["stop"] == old:
                word["stop"] = "another-lecture#0088"
        self.assertBreaks(package, "P5")

    def test_p5_a_transcript_word_naming_a_stop_that_does_not_exist(self):
        package = valid_package()
        package["transcript"]["words"][0]["stop"] = package["lecture"]["id"] + "#9999"
        self.assertBreaks(package, "P5")

    def test_p6_a_listening_copy_of_a_different_length(self):
        package = valid_package()
        package["audio"]["listening_copy"]["seconds"] = 3649.2
        self.assertBreaks(package, "P6")

    def test_p7_an_agreement_sample_whose_versions_differ(self):
        package = valid_package()
        stop(package, "#0175")["versions"][1]["words"][1]["text"] = "properly"
        self.assertBreaks(package, "P7")

    def test_p7_a_differing_position_beyond_the_words(self):
        package = valid_package()
        stop(package, "#0012")["versions"][0]["differs"] = [0, 1]
        self.assertBreaks(package, "P7")

    def test_p8_a_recited_position_beyond_the_printed_words(self):
        package = valid_package()
        stop(package, "#0089")["verse"]["recited"] = [0, 3]
        self.assertBreaks(package, "P8")

    def test_p9_text_not_in_nfc(self):
        package = valid_package()
        stop(package, "#0012")["versions"][0]["before"][0] = "Kṛṣṇa"
        self.assertBreaks(package, "P9")

    def test_p10_a_word_outside_its_clip(self):
        # The clip still covers the stop; one of the stop's own words runs past the clip's end.
        package = valid_package()
        stop(package, "#0012")["versions"][1]["words"][0]["end"] = 329.0
        self.assertBreaks(package, "P10")


def valid_answers() -> list[dict]:
    return copy.deepcopy(items("valid/answers-bg-3-37-brisbane.jsonl"))


def packages() -> dict:
    return {sha("valid/package-bg-3-37-brisbane.json"): valid_package()}


class AnswerRuleTests(unittest.TestCase):
    def assertBreaks(self, records: list[dict], rule: str):
        for record in records:
            self.assertEqual(schema_errors("review-answers", record), [])
        self.assertEqual({b.rule for b in answer_rules(records, packages())}, {rule})

    def test_a2_an_answer_that_does_not_fit_the_stop(self):
        records = valid_answers()
        # The first record answers the single-version stop #0001; a verse answer cannot fit it.
        records[0]["answer"] = {"kind": "not-a-verse"}
        self.assertBreaks(records, "A2")

    def test_a4_a_spot_check_of_a_record_that_does_not_exist(self):
        records = valid_answers()
        check = next(r for r in records if r["record"] == "spot-check")
        check["reviews"] = "00000000-0000-4000-8000-000000000000"
        self.assertBreaks(records, "A4")

    def test_a5_an_answer_changed_after_it_was_spot_checked(self):
        records = valid_answers()
        check = next(r for r in records if r["record"] == "spot-check")
        checked = next(r for r in records if r["id"] == check["reviews"])
        late = {**copy.deepcopy(checked), "id": "11111111-1111-4111-8111-111111111111",
                "supersedes": checked["id"], "answered_at": "2026-11-03T09:00:00Z"}
        self.assertBreaks(records + [late], "A5")

    def test_a6_two_records_sharing_an_id(self):
        records = valid_answers()
        records[1]["id"] = records[0]["id"]
        self.assertIn("A6", {b.rule for b in answer_rules(records, packages())})

    def test_a7_typed_text_not_in_nfc(self):
        records = valid_answers()
        records[0]["note"] = "Kṛṣṇa"
        self.assertBreaks(records, "A7")

    def test_a8_an_answer_older_than_its_package(self):
        records = valid_answers()
        records[0]["answered_at"] = "2026-10-28T00:00:00Z"
        self.assertBreaks(records, "A8")


def republished() -> tuple[dict, dict]:
    """The example package and a version 2 of it that adds one agreement stop, as a republish does."""
    previous, current = valid_package(), valid_package()
    lecture = current["lecture"]["id"]
    current["package"].update(id=f"{lecture}/v2", version=2, published_at="2026-11-01T06:00:00Z")
    words = current["transcript"]["words"]
    at = next(i for i in range(len(words) - 2) if all(
        w["source"] == "published" and w["stop"] is None and w["start"] is not None
        for w in words[i:i + 3]))
    piece = [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in words[at:at + 3]]
    new = {"id": f"{lecture}#0177", "kind": "agreement-sample", "language": "english",
           "start": piece[0]["start"], "end": piece[-1]["end"],
           "context": {"start": round(piece[0]["start"] - 3, 3), "end": round(piece[-1]["end"] + 3, 3)},
           "versions": [{"source": source, "before": [], "words": piece, "after": [], "differs": []}
                        for source in ("published", "elevenlabs")]}
    current["stops"] = sorted(current["stops"] + [new], key=lambda s: (s["start"], s["end"]))
    for w in words[at:at + 3]:
        w["stop"] = new["id"]
    return previous, current


class RepublishRuleTests(unittest.TestCase):
    """P11: a later version keeps every earlier question, so every earlier answer still fits it."""

    def assertBreaks(self, previous: dict, current: dict):
        self.assertEqual({b.rule for b in republish_rules(previous, current)}, {"P11"})

    def test_a_version_that_only_adds_stops_breaks_nothing(self):
        previous, current = republished()
        self.assertEqual(package_rules(current), [])
        self.assertEqual(republish_rules(previous, current), [])

    def test_p11_another_lecture(self):
        previous, current = republished()
        previous["lecture"]["id"] = "another-lecture"
        self.assertBreaks(previous, current)

    def test_p11_a_version_that_is_not_the_next_one(self):
        previous, current = republished()
        lecture = current["lecture"]["id"]
        current["package"].update(id=f"{lecture}/v3", version=3)
        self.assertBreaks(previous, current)

    def test_p11_an_earlier_stop_left_out(self):
        previous, current = republished()
        dropped = stop(current, "#0088")["id"]
        current["stops"] = [s for s in current["stops"] if s["id"] != dropped]
        for word in current["transcript"]["words"]:
            if word["stop"] == dropped:
                word["stop"] = None
        self.assertBreaks(previous, current)

    def test_p11_an_earlier_stop_changed(self):
        previous, current = republished()
        stop(current, "#0012")["versions"][0]["after"].append("now")
        self.assertBreaks(previous, current)

    def test_p11_a_new_id_that_does_not_come_after_every_earlier_one(self):
        # An id may have been retired by a version in between, so only a higher serial is
        # certainly unused.
        previous, current = republished()
        new = stop(current, "#0177")
        for word in current["transcript"]["words"]:
            if word["stop"] == new["id"]:
                word["stop"] = new["id"].replace("#0177", "#0002")
        new["id"] = new["id"].replace("#0177", "#0002")
        self.assertBreaks(previous, current)

    def test_p11_a_transcript_word_whose_text_changed(self):
        previous, current = republished()
        current["transcript"]["words"][0]["text"] = "Changed"
        self.assertBreaks(previous, current)

    def test_p11_a_transcript_word_moved_from_one_stop_to_another(self):
        previous, current = republished()
        word = next(w for w in current["transcript"]["words"] if w["stop"] and w["stop"].endswith("#0088"))
        word["stop"] = stop(current, "#0177")["id"]
        self.assertBreaks(previous, current)


class AcceptedAndResultsRuleTests(unittest.TestCase):
    def test_c1_a_list_naming_a_different_answers_file(self):
        accepted = items("valid/accepted-bg-3-37-brisbane.json")[0]
        accepted["answers"]["records"] += 1
        found = accepted_rules(accepted, valid_package(), sha("valid/package-bg-3-37-brisbane.json"),
                               valid_answers(), sha("valid/answers-bg-3-37-brisbane.jsonl"))
        self.assertEqual({b.rule for b in found}, {"C1"})

    def test_r1_results_that_applied_a_record_the_list_did_not_name(self):
        results = items("valid/results-bg-3-37-brisbane.json")[0]
        results["applied"] = results["applied"][1:]
        found = results_rules(results, sha("valid/package-bg-3-37-brisbane.json"), valid_answers(),
                              sha("valid/answers-bg-3-37-brisbane.jsonl"),
                              items("valid/accepted-bg-3-37-brisbane.json")[0],
                              sha("valid/accepted-bg-3-37-brisbane.json"))
        self.assertEqual({b.rule for b in found}, {"R1"})


if __name__ == "__main__":
    unittest.main()


class MixedLanguageTests(unittest.TestCase):
    """Answers 1.1 and results 0.2: a reviewer may hear a stop as `mixed` (27 November 2026).

    A stop can hold two languages, such as English with a Sanskrit phrase. The package still gives
    every stop one language, so `mixed` is only ever the reviewer's correction: it is allowed on
    any stop, and it never repeats a label because no stop is labelled mixed. Results count such
    stops under `mixed`, never inside English or Sanskrit, so each language's figures stay clean.
    """

    def corrected(self, name: str) -> dict:
        record = items(name)[0]
        record["schema"] = "review-answers/1.1"
        record["spoken_language"] = "mixed"
        return record

    def test_mixed_is_allowed_on_a_stop_of_any_label(self):
        package = {sha("valid/package-bg-3-37-brisbane.json"): valid_package()}
        for name in ("valid/answer-language-corrected.json",       # stop #0012, labelled English
                     "invalid/answer-language-same-as-stop.json"):  # stop #0040, labelled Sanskrit
            record = self.corrected(name)
            self.assertEqual(schema_errors("review-answers", record), [], name)
            self.assertEqual(answer_rules([record], package), [], name)

    def test_no_stop_can_be_labelled_mixed(self):
        # Why A9 can never trip on mixed: the package has one language per stop, and mixed is not one.
        package = valid_package()
        stop(package, "#0012")["language"] = "mixed"
        self.assertNotEqual(schema_errors("lecture-review-package", package), [])

    def test_a_version_1_0_record_cannot_say_mixed(self):
        record = self.corrected("valid/answer-language-corrected.json")
        record["schema"] = "review-answers/1.0"
        self.assertNotEqual(schema_errors("review-answers", record), [])

    def test_the_reader_takes_answers_1_1_and_refuses_1_3(self):
        # It refused 1.2 until 1.2 was published (8 December 2026); now 1.3 is the newer minor.
        record = self.corrected("valid/answer-language-corrected.json")
        refuse_unknown_version("review-answers", record)
        record["schema"] = "review-answers/1.3"
        with self.assertRaises(ValueError):
            refuse_unknown_version("review-answers", record)

    def test_results_report_mixed_as_a_language_of_its_own_from_0_2(self):
        results = items("valid/results-bg-3-37-brisbane.json")[0]
        results["schema"] = "review-results/0.2"
        results["languages"].append({**copy.deepcopy(results["languages"][0]), "language": "mixed"})
        self.assertEqual(schema_errors("review-results", results), [])
        refuse_unknown_version("review-results", results)
        results["schema"] = "review-results/0.1"
        self.assertNotEqual(schema_errors("review-results", results), [])


class NotSureOfTheLanguageTests(unittest.TestCase):
    """Answers 1.2: `not-sure`, and when an answer completes its stop (Mukul, 8 December 2026).

    On a stop labelled `unknown` the app's language menu offers "Not sure", and before 1.2 that
    saved nothing, so "not sure" and "never given" looked the same in an export. Now a reviewer who
    honestly cannot tell says `not-sure`. The app offers it only where the label is `unknown`, so
    that is the only place it is allowed (A10); allowing it elsewhere later only adds, a minor
    version.

    Rule D1: on a stop labelled `unknown`, the answer that counts completes the stop only when it
    carries a language, and `not-sure` counts as one. A "not the lecturer" answer is exempt (Mukul,
    8 December 2026). D1 is never a reason to refuse a file: an answer with no language is still a
    valid answer, it only leaves its stop incomplete.
    """

    def package_with_unknown_first_stop(self) -> dict:
        package = valid_package()
        stop(package, "#0001")["language"] = "unknown"
        return package

    def record(self, language: str | None = "not-sure", kind: str = "confirmed") -> dict:
        record = valid_answers()[0]                     # stop #0001, answered "confirmed"
        record["schema"] = "review-answers/1.2"
        record["answer"] = {"kind": kind}
        if language is not None:
            record["spoken_language"] = language
        return record

    def test_not_sure_is_allowed_on_a_stop_labelled_unknown(self):
        record = self.record()
        self.assertEqual(schema_errors("review-answers", record), [])
        unknown = {sha("valid/package-bg-3-37-brisbane.json"):
                   self.package_with_unknown_first_stop()}
        self.assertEqual(answer_rules([record], unknown), [])

    def test_a10_not_sure_on_a_stop_with_a_language_label(self):
        record = self.record()
        self.assertEqual(schema_errors("review-answers", record), [])
        self.assertEqual({b.rule for b in answer_rules([record], packages())}, {"A10"})

    def test_a_record_before_version_1_2_cannot_say_not_sure(self):
        for version in ("1.0", "1.1"):
            record = self.record()
            record["schema"] = f"review-answers/{version}"
            self.assertNotEqual(schema_errors("review-answers", record), [], version)

    def test_no_stop_can_be_labelled_not_sure(self):
        package = valid_package()
        stop(package, "#0001")["language"] = "not-sure"
        self.assertNotEqual(schema_errors("lecture-review-package", package), [])

    def test_the_reader_takes_answers_1_2_and_refuses_1_3(self):
        record = self.record()
        refuse_unknown_version("review-answers", record)
        record["schema"] = "review-answers/1.3"
        with self.assertRaises(ValueError):
            refuse_unknown_version("review-answers", record)

    def test_d1_an_unknown_stop_answered_without_a_language_is_not_complete(self):
        unknown = stop(self.package_with_unknown_first_stop(), "#0001")
        record = self.record(language=None)
        self.assertTrue(language_missing(unknown, record))
        self.assertFalse(stop_complete("answered", unknown, record))
        # Still a valid answer: D1 says what is complete, it refuses nothing.
        package = {sha("valid/package-bg-3-37-brisbane.json"):
                   self.package_with_unknown_first_stop()}
        self.assertEqual(schema_errors("review-answers", record), [])
        self.assertEqual(answer_rules([record], package), [])

    def test_d1_a_language_mixed_other_or_not_sure_completes_it(self):
        unknown = stop(self.package_with_unknown_first_stop(), "#0001")
        for language in ("english", "sanskrit", "bengali", "odia", "other", "mixed", "not-sure"):
            record = self.record(language)
            self.assertFalse(language_missing(unknown, record), language)
            for state in ("answered", "checked", "settled"):
                self.assertTrue(stop_complete(state, unknown, record), (language, state))

    def test_d1_not_the_lecturer_completes_it_without_a_language(self):
        unknown = stop(self.package_with_unknown_first_stop(), "#0001")
        record = self.record(language=None, kind="not-lecturer")
        self.assertFalse(language_missing(unknown, record))
        self.assertTrue(stop_complete("answered", unknown, record))

    def test_d1_a_stop_with_a_language_label_needs_none(self):
        labelled = stop(valid_package(), "#0001")
        self.assertTrue(stop_complete("answered", labelled, self.record(language=None)))

    def test_d1_a_stop_still_open_or_waiting_is_not_complete_whatever_it_carries(self):
        unknown = stop(self.package_with_unknown_first_stop(), "#0001")
        for state in ("open", "needs-decision"):
            self.assertFalse(stop_complete(state, unknown, None), state)
        self.assertFalse(language_missing(unknown, None))     # nothing answered, nothing missing
