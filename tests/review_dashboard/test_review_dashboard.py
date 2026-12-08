"""The results page: what reviewers have answered so far, and what it does and does not show.

The page is a view over the import's own results, so these tests pin only what the page adds: when
a lecture counts as completely reviewed, that trial answers are marked, that a rate is withheld
where the import withholds it, and that the list of mistakes adds up to the table above it.
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.review_dashboard import build, progress, render

EXAMPLES = Path("contracts/review/examples/valid")
LECTURE = "bg-3-37-the-duty-of-a-human-being-brisbane"
REVISION = "0" * 40


def example_export(folder: Path) -> tuple[Path, Path]:
    """The format's own example pair as an export folder, and the packages folder it needs."""
    export = folder / "exports" / "2026-11-02T000000Z"
    export.mkdir(parents=True)
    shutil.copyfile(EXAMPLES / "answers-bg-3-37-brisbane.jsonl", export / f"{LECTURE}.jsonl")
    shutil.copyfile(EXAMPLES / "accepted-bg-3-37-brisbane.json", export / f"{LECTURE}.accepted.json")
    packages = folder / "packages"
    (packages / LECTURE).mkdir(parents=True)
    shutil.copyfile(EXAMPLES / "package-bg-3-37-brisbane.json", packages / LECTURE / "v1.json")
    return export, packages


def stops(*states):
    return {"stops": [{"stop": f"x#{i:04d}", "state": s, "record": "r" if s != "open" else None}
                      for i, s in enumerate(states, 1)]}


class ProgressTests(unittest.TestCase):
    def test_a_lecture_is_complete_only_when_every_stop_has_an_answer_that_counts(self):
        done = progress(stops("answered", "checked", "settled"))
        self.assertEqual((done["done"], done["total"], done["complete"]), (3, 3, True))

    def test_a_stop_waiting_for_the_supervisor_keeps_a_lecture_incomplete(self):
        waiting = progress(stops("answered", "needs-decision"))
        self.assertFalse(waiting["complete"])
        self.assertEqual(waiting["needs-decision"], 1)

    def test_an_open_stop_keeps_a_lecture_incomplete(self):
        self.assertFalse(progress(stops("answered", "open"))["complete"])

    def test_a_lecture_with_no_stops_is_not_called_complete(self):
        self.assertFalse(progress(stops())["complete"])


class PageTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        export, packages = example_export(self.folder)
        self.views = build(export, packages, revision=REVISION)
        self.page = render(self.views, export.name, today="2026-11-29")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_the_page_says_how_many_lectures_are_completely_reviewed(self):
        # Stop #0176 of the example is flagged, so it waits for the supervisor.
        self.assertIn("<b>0 of 1</b> lectures completely reviewed", self.page)
        view = self.views[0]
        self.assertEqual(view["progress"]["needs-decision"], 1)
        self.assertEqual(view["progress"]["total"], 8)

    def test_an_export_of_unknown_origin_is_marked_trial(self):
        self.assertIn("TRIAL", self.page)

    def test_the_export_s_age_is_stated(self):
        self.assertIn("27 days old", self.page)

    def test_no_rate_is_shown_where_the_import_gives_none(self):
        languages = self.views[0]["results"]["languages"]
        self.assertTrue(any(s["accuracy"] is None for l in languages for s in l["sources"]))
        self.assertIn("too few", self.page)

    def test_the_listed_mistakes_add_up_to_the_table(self):
        view = self.views[0]
        listed = sum(row["errors"] for row in view["mistakes"])
        tabled = sum(s["errors"] for l in view["results"]["languages"]
                     for s in l["sources"] if s["source"] == "elevenlabs")
        self.assertEqual(listed, tabled)
        self.assertTrue(all(row["errors"] > 0 for row in view["mistakes"]))

    def test_who_answered_is_counted_by_role_never_by_name(self):
        self.assertEqual(sum(self.views[0]["by_role"].values()), 11)     # the example's 11 records
        self.assertNotIn("reviewer-01", self.page)

    def test_a_lecture_with_no_answers_yet_is_still_shown(self):
        export, packages = example_export(Path(tempfile.mkdtemp(dir=self.folder)))
        (export / f"{LECTURE}.jsonl").write_bytes(b"")
        listed = export / f"{LECTURE}.accepted.json"
        untouched = json.loads(listed.read_text(encoding="utf-8"))
        untouched["stops"] = [dict(s, state="open", record=None) for s in untouched["stops"]]
        listed.write_text(json.dumps(untouched), encoding="utf-8")
        views = build(export, packages, revision=REVISION)
        self.assertEqual(views[0]["progress"]["done"], 0)
        self.assertIsNone(views[0]["results"])
        self.assertIn("no answers yet", render(views, export.name, today="2026-11-29"))


if __name__ == "__main__":
    unittest.main()
