"""The Speech Data Explorer's manifest, made from the results tables and the clips.

The explorer counts its own word errors as the edit distance between `text` and `pred_text`
split on spaces. So the export must put folded words there, joined so that splitting them gives
back exactly the tokens the tables counted: then its count is our strict count, and the tests pin
that with a textbook edit distance written here, not with the code under test. They also pin
that every row's clip exists and is as long as the row says, that a clip which is not the stop's
window is refused, that no row carries a reviewer's id, and where each stop that cannot be a row
goes.
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile

from scripts.eval_export_sde import build, pieces, write

RATE = 8000
LECTURE = "lec"
REVIEWER_IDS = ("reviewer-04", "mukul")


def distance(reference: list[str], hypothesis: list[str]) -> int:
    """Levenshtein distance over tokens with unit costs: what the explorer's kaldialign returns."""
    previous = list(range(len(hypothesis) + 1))
    for i, said in enumerate(reference, 1):
        current = [i]
        for j, written in enumerate(hypothesis, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1,
                               previous[j - 1] + (said != written)))
        previous = current
    return previous[-1]


def stop(serial: str, **fields) -> dict:
    """A stop row as `scripts.eval_tables` writes it, with only what the export reads."""
    row = {
        "lecture": LECTURE, "stop": serial, "package_version": 3, "kind": "word-disagreement",
        "language": "english", "heard_language": None, "counted_as": "english",
        "start": 1.2, "end": 1.6, "clip_start": 1.0, "clip_end": 2.0, "state": "answered",
        "answer": "typed-fix", "by_role": "reviewer", "by_id": "reviewer-04",
        "active_seconds": 12.5, "trial": True, "trial_answer": False,
        "timing_in_doubt": False, "counts_in": "lecturer", "published": None,
        "elevenlabs": None, "settled": None, "el_errors": None, "el_wrong": None,
        "el_missing": None, "el_extra": None, "el_letter_errors": None, "pub_errors": None,
        "near_indic": None, "confidence_min": None,
    }
    row.update(fields)
    return row


STOPS = [
    # Diacritics, a hyphen and punctuation: folding makes four tokens of each text, two differ.
    # Strict first charges both (tables 0.5); the import's allowance forgave `krishna`.
    stop("0001", published="Vedānta-sūtras said Kṛṣṇa", elevenlabs="vedanta sutra said krishna",
         settled="Vedānta-sūtras, said Kṛṣṇa.", el_errors=2, el_errors_import=1,
         el_errors_strict=2, el_wrong=2, el_missing=0,
         el_extra=0, pub_errors=0, start=0.9, end=1.5, clip_start=0.5, clip_end=1.75),
    # The reviewer said the words are another person's: no reference text.
    stop("0002", answer="not-lecturer", counts_in="not-lecturer", published=None,
         elevenlabs="hare krishna", settled="", el_errors=2, el_wrong=0, el_missing=0,
         el_extra=2),
    # The lecturer's stop, and the reviewer settled no words: ElevenLabs invented these.
    stop("0003", answer="chose-version", kind="single-version", elevenlabs="so the", settled="",
         el_errors=2, el_wrong=0, el_missing=0, el_extra=2),
    # Not answered.
    stop("0004", state="open", answer=None, by_role=None, by_id=None, active_seconds=None,
         trial_answer=None, counts_in=None, published="and so", elevenlabs="and so"),
    # A verse check has no ElevenLabs version, so the explorer has nothing to compare.
    stop("0005", kind="verse-check", answer="confirmed", published="dharma-kṣetre kuru-kṣetre",
         settled="dharma-kṣetre kuru-kṣetre", language="sanskrit", counted_as="sanskrit"),
    # Only ElevenLabs has words here, the owner's trial answer, heard as Bengali.
    stop("0006", kind="single-version", language="unknown", heard_language="bengali",
         counted_as="bengali", answer="confirmed", by_role="owner", by_id="mukul",
         trial_answer=True, elevenlabs="ami tomake", settled="ami tomake", el_errors=0,
         el_wrong=0, el_missing=0, el_extra=0, el_letter_errors=0, start=3600.5, end=3600.9,
         clip_start=3600.0, clip_end=3601.0),
    # On the timing-in-doubt list: exported, and marked.
    stop("0007", timing_in_doubt=True, counts_in="timing-in-doubt", published="the lord",
         elevenlabs="the lord is", settled="the lord", el_errors=1, el_wrong=0, el_missing=0,
         el_extra=1, pub_errors=0),
]


def clip_file(folder: Path, serial: str, seconds: float) -> None:
    sound = np.zeros((int(round(seconds * RATE)), 2))
    soundfile.write(folder / f"{serial}.flac", sound, RATE, subtype="PCM_16")


def fixture(root: Path, stops: list[dict] = STOPS, lengths: dict | None = None,
            windows: dict | None = None, version: int = 3) -> tuple[Path, Path]:
    """A tables folder and a clips folder; `lengths` and `windows` override a clip's truth."""
    tables = root / "eval" / "EXPORT"
    tables.mkdir(parents=True)
    (tables / "stops.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in stops), encoding="utf-8")
    (tables / "manifest.json").write_text(json.dumps({"export": "EXPORT", "trial": True}),
                                          encoding="utf-8")
    clips = root / "clips"
    folder = clips / LECTURE
    folder.mkdir(parents=True)
    entries = []
    for row in stops:
        start, end = (windows or {}).get(row["stop"], (row["clip_start"], row["clip_end"]))
        seconds = round(end - start, 3)
        clip_file(folder, row["stop"], (lengths or {}).get(row["stop"], seconds))
        entries.append({"stop": row["stop"], "file": f"{row['stop']}.flac", "start": start,
                        "end": end, "seconds": seconds})
    (folder / "clips.json").write_text(json.dumps({
        "schema": "eval-clips/0.1", "lecture": LECTURE,
        "package": {"version": version, "sha256": "0" * 64}, "clips": entries}),
        encoding="utf-8")
    return tables, clips


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def built(self, **kwargs):
        tables, clips = fixture(self.root, **kwargs)
        return build(tables, clips), tables / "sde"

    def test_the_explorers_count_is_the_strict_count(self):
        built, _ = self.built()
        rows = built["manifest"]
        self.assertTrue(rows)
        for row in rows:
            for words in (row["text"], row["pred_text"]):
                self.assertEqual(words, " ".join(words.split()))  # nothing for a split to lose
            self.assertEqual(distance(row["text"].split(), row["pred_text"].split()),
                             row["strict_wrong"] + row["strict_missing"] + row["strict_extra"],
                             row["stop"])
            self.assertEqual(row["pred_text"], row["pred_text_elevenlabs"])
        first = next(row for row in rows if row["stop"] == "0001")
        self.assertEqual(first["text"], "vedanta sutras said krsna")
        self.assertEqual(first["said"], "Vedānta-sūtras, said Kṛṣṇa.")   # as written
        # What the figure charges: strict first, nothing forgiven at this stop.
        self.assertEqual((first["our_errors"], first["our_errors_strict"],
                          first["our_errors_import"]), (2, 2, 1))

    def test_what_was_forgiven_charged_and_awaits_review_is_carried_beside_the_count(self):
        # Tables 0.5: `our_errors` is what the figure charges, the strict and import counts beside.
        both_fine = stop("0008", answer="both-right", published="the acaryas",
                         elevenlabs="acharyas", settled="the acaryas", el_errors=1,
                         el_errors_import=1, el_errors_strict=2, el_errors_forgiven=1,
                         el_errors_awaiting=1, el_wrong=1, el_missing=1, el_extra=0, pub_errors=0,
                         forgiven=[{"kind": "window", "settled": "the", "elevenlabs": "",
                                    "errors": 1}],
                         charged=[{"label": "spelling", "settled": "acaryas",
                                   "elevenlabs": "acharyas", "errors": 1, "english": None,
                                   "awaiting": True}])
        built, _ = self.built(stops=[*STOPS, both_fine])
        row = next(row for row in built["manifest"] if row["stop"] == "0008")
        self.assertEqual((row["our_errors"], row["our_errors_strict"], row["our_errors_import"],
                          row["our_errors_forgiven"], row["our_errors_awaiting"]),
                         (1, 2, 1, 1, 1))
        self.assertEqual(row["forgiven"], "window: the / nothing (1)")
        self.assertEqual(row["charged"], "spelling: acaryas / acharyas (1, awaiting review)")
        self.assertNotIn("not_recognised", row)
        self.assertEqual(pieces([{"label": "english", "settled": "then", "elevenlabs": "than",
                                  "errors": 1, "english": "then", "awaiting": True}], "label"),
                         "english: then / than (1, then is English, awaiting review)")

    def test_every_clip_exists_and_is_as_long_as_its_row_says(self):
        built, target = self.built()
        for row in built["manifest"] + built["no_reference"]:
            clip = (target / row["audio_filepath"]).resolve()
            self.assertTrue(clip.is_file(), row["stop"])
            info = soundfile.info(clip)
            self.assertAlmostEqual(info.frames / info.samplerate, row["duration"], places=3)

    def test_a_clip_that_is_not_the_stops_window_is_refused(self):
        cases = ({"lengths": {"0001": 0.9}},                 # shorter than its window
                 {"windows": {"0007": (1.1, 2.1)}},          # another window, the same length
                 {"version": 2})                              # cut from another package version
        for case in cases:
            with self.subTest(case=case):
                root = Path(tempfile.mkdtemp())
                self.addCleanup(shutil.rmtree, root, ignore_errors=True)
                tables, clips = fixture(root, **case)
                with self.assertRaisesRegex(ValueError, "refused"):
                    build(tables, clips)

    def test_a_lecture_with_no_clips_is_refused(self):
        tables, clips = fixture(self.root)
        (clips / LECTURE / "clips.json").unlink()
        with self.assertRaisesRegex(ValueError, "eval_clips"):
            build(tables, clips)

    def test_no_row_carries_a_reviewers_id(self):
        built, _ = self.built()
        for row in built["manifest"] + built["no_reference"]:
            self.assertNotIn("by_id", row)
            self.assertFalse(set(map(str, row.values())) & set(REVIEWER_IDS), row["stop"])

    def test_where_each_stop_goes(self):
        built, _ = self.built()
        self.assertEqual([row["stop"] for row in built["manifest"]], ["0001", "0006", "0007"])
        self.assertEqual({row["stop"]: row["why_no_reference"] for row in built["no_reference"]},
                         {"0002": "not-lecturer", "0003": "no-words-settled"})
        self.assertEqual(built["left_out"], {"no text settled (open)": 1,
                                             "no ElevenLabs version": 1})
        by_stop = {row["stop"]: row for row in built["manifest"]}
        self.assertTrue(by_stop["0006"]["trial_answer"])
        self.assertEqual(by_stop["0006"]["language"], "bengali")
        self.assertEqual(by_stop["0006"]["package_language"], "unknown")
        self.assertEqual(by_stop["0006"]["tape_time"], "1:00:00.5")
        self.assertEqual(by_stop["0006"]["words_start_in_clip"], 0.5)
        self.assertFalse(by_stop["0006"]["published_present"])
        self.assertEqual(by_stop["0006"]["pred_text_published"], "")
        self.assertEqual(by_stop["0007"]["counts_in"], "timing-in-doubt")

    def test_writing_twice_gives_the_same_bytes_and_other_inputs_are_refused(self):
        tables, clips = fixture(self.root)
        target = tables / "sde"
        write(build(tables, clips), target)
        first = {path.name: path.read_bytes() for path in target.iterdir()}
        write(build(tables, clips), target)
        self.assertEqual(first, {path.name: path.read_bytes() for path in target.iterdir()})
        changed = [dict(row, active_seconds=99.0) if row["stop"] == "0001" else row
                   for row in STOPS]
        (tables / "stops.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in changed),
            encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "refused"):
            write(build(tables, clips), target)
        write(build(tables, clips), target, replace=True)


if __name__ == "__main__":
    unittest.main()
