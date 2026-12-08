"""One page showing what reviewers have answered so far, built from an export.

    .venv/Scripts/python.exe -m scripts.review_dashboard                 # the newest local export
    .venv/Scripts/python.exe -m scripts.review_dashboard data/reference/review/exports/<folder>

It writes `data/reference/review/dashboard/<export>/index.html` and prints the path. Open the file
in a browser. Nothing leaves this computer.

**What it is.** A view over `scripts.review_import`: every figure on the page is the import's own,
so the page cannot disagree with the results files. It adds only what the import does not print:
how far each lecture's review has got, who answered (by role, never by name), and the stops where
ElevenLabs was wrong, listed so they can be read.

**What it is not.** It is not an accuracy report. The words heard so far are mostly places where
the two texts differ, a lecture half answered is the first half of the tape, and answers from the
app's development project are a trial (`review_import.is_trial`). So the page shows counts and
per-lecture figures and never one pooled accuracy. What a publishable figure still needs is in
`research/docs/evaluation/index.md`.
"""

import argparse
import datetime
import html
import json
import sys
from collections import Counter
from pathlib import Path

from scripts.review_contract import read_items
from scripts.review_import import EXPORTS, checked_words, import_lecture, version_errors
from scripts.review_package import OUT as PACKAGES, REPO, git

PAGES = REPO / "data/reference/review/dashboard"
DONE = ("answered", "checked", "settled")
KINDS = ("word-disagreement", "agreement-sample", "single-version", "verse-check")
KIND_NAMES = {"word-disagreement": "The texts differ", "agreement-sample": "The texts agree",
              "single-version": "Only ElevenLabs has words", "verse-check": "Verse check"}


def progress(accepted: dict) -> dict:
    """How far one lecture's review has got. Complete means every stop has an answer that counts."""
    states = Counter(entry["state"] for entry in accepted["stops"])
    total = len(accepted["stops"])
    done = sum(states[state] for state in DONE)
    return {"total": total, "done": done, "needs-decision": states["needs-decision"],
            "open": states["open"], "complete": total > 0 and done == total}


def mistakes(package: dict, records: list[dict], accepted: dict) -> list[dict]:
    """Every applied stop where ElevenLabs's words differ from what the reviewer settled."""
    by_id = {record["id"]: record for record in records}
    stops = {stop["id"]: stop for stop in package["stops"]}
    rows = []
    for entry in accepted["stops"]:
        record = by_id.get(entry["record"]) if entry["record"] else None
        if record is None:
            continue
        stop = stops[entry["stop"]]
        versions = {v["source"]: [w["text"] for w in v["words"]] for v in stop["versions"]}
        settled = checked_words(stop, record["answer"])
        if settled is None or "elevenlabs" not in versions:
            continue
        errors = version_errors(settled, versions["elevenlabs"])
        if errors:
            rows.append({"stop": stop["id"].rsplit("#", 1)[1], "start": stop["start"],
                         "kind": stop["kind"], "language": stop["language"], "errors": errors,
                         "elevenlabs": " ".join(versions["elevenlabs"]),
                         "published": " ".join(versions.get("published", [])),
                         "settled": " ".join(settled), "answer": record["answer"]["kind"]})
    return rows


def lecture_view(accepted_path: Path, packages: Path, revision: str, source: str | None) -> dict:
    lecture = accepted_path.name.removesuffix(".accepted.json")
    answers_path = accepted_path.with_name(f"{lecture}.jsonl")
    accepted = json.loads(accepted_path.read_text(encoding="utf-8"))
    version = accepted["package"]["version"]
    package_path = packages / lecture / f"v{version}.json"
    package = json.loads(package_path.read_text(encoding="utf-8"))
    kind_of = {stop["id"]: stop["kind"] for stop in package["stops"]}
    by_kind = {kind: [0, 0] for kind in KINDS}
    for entry in accepted["stops"]:
        tally = by_kind.setdefault(kind_of.get(entry["stop"], "?"), [0, 0])
        tally[0] += entry["state"] in DONE
        tally[1] += 1
    view = {"lecture": lecture, "title": package["lecture"]["title"], "version": version,
            "minutes": round(package["lecture"]["duration_seconds"] / 60),
            "progress": progress(accepted), "by_kind": by_kind, "by_role": Counter(),
            "results": None, "summary": None, "mistakes": [], "active_minutes": 0.0}
    if not answers_path.exists() or not answers_path.read_bytes().strip():
        return view
    records = read_items(answers_path)
    view["by_role"] = Counter(record["by"]["role"] for record in records)
    view["active_minutes"] = round(sum(r.get("active_seconds", 0) for r in records) / 60, 1)
    view["results"], view["summary"] = import_lecture(
        answers_path, accepted_path, package_path, revision=revision, source=source,
        earlier=[packages / lecture / f"v{n}.json" for n in range(1, version)])
    view["mistakes"] = mistakes(package, records, accepted)
    return view


def build(export: Path, packages: Path = PACKAGES, *, revision: str,
          source: str | None = None) -> list[dict]:
    """One view per lecture in the export, in name order."""
    return [lecture_view(path, packages, revision, source)
            for path in sorted(export.glob("*.accepted.json"))]


def clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def share(part: int, whole: int) -> str:
    return f"{part / whole:.0%}" if whole else "-"


def cell(value, number: bool = False) -> str:
    return f"<td{' class=n' if number else ''}>{html.escape(str(value))}</td>"


def table(head: list[str], rows: list[list], numbers: set[int] = frozenset()) -> str:
    out = ["<table><thead><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in head)
           + "</tr></thead><tbody>"]
    out += ["<tr>" + "".join(cell(v, i in numbers) for i, v in enumerate(row)) + "</tr>"
            for row in rows]
    return "".join(out) + "</tbody></table>"


STYLE = """
body{font:15px/1.5 system-ui,sans-serif;margin:2rem auto;max-width:1150px;padding:0 1rem;color:#1b1f24}
h1{font-size:1.5rem;margin-bottom:.2rem} h2{font-size:1.15rem;margin-top:2.2rem}
p.note{color:#57606a;max-width:75ch} .warn{background:#fff8c5;border:1px solid #d4a72c;padding:.6rem .9rem;border-radius:6px}
.cards{display:flex;gap:1rem;flex-wrap:wrap;margin:1rem 0}
.card{border:1px solid #d0d7de;border-radius:8px;padding:.7rem 1rem;min-width:11rem}
.card b{display:block;font-size:1.5rem}
table{border-collapse:collapse;width:100%;margin:.6rem 0;font-size:14px}
th,td{border-bottom:1px solid #d8dee4;padding:.35rem .5rem;text-align:left;vertical-align:top}
th{background:#f6f8fa;position:sticky;top:0} td.n{text-align:right;font-variant-numeric:tabular-nums}
details{margin:.4rem 0} summary{cursor:pointer;font-weight:600}
"""


def render(views: list[dict], export_name: str, today: str | None = None) -> str:
    """The page. `today` is a date such as 2026-11-29, used only to say how old the export is."""
    today = today or datetime.date.today().isoformat()
    age = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(export_name[:10])).days
    complete = sum(1 for v in views if v["progress"]["complete"])
    started = sum(1 for v in views if v["progress"]["done"])
    trial = any(v["results"] and v["results"]["producer"]["notes"].startswith("TRIAL")
                for v in views)
    roles = sum((v["by_role"] for v in views), Counter())
    stops_done = sum(v["progress"]["done"] for v in views)
    stops_all = sum(v["progress"]["total"] for v in views)

    out = ["<!doctype html><html lang=en><head><meta charset=utf-8>",
           "<meta name=robots content=noindex>",
           f"<title>Review results, export {html.escape(export_name)}</title>",
           f"<style>{STYLE}</style></head><body>",
           "<h1>Review results so far</h1>",
           f"<p class=note>Export <b>{html.escape(export_name)}</b>, {age} days old on {today}. "
           "Answers given since then are not here: a new export has to be made by the review app.</p>"]
    if trial:
        out.append("<p class=warn><b>TRIAL.</b> These answers come from the review app's development "
                   "project, or from an export of unknown origin. They are applied to no transcript, "
                   "and no figure here is an accuracy.</p>")
    out.append("<div class=cards>"
               f"<div class=card><b>{complete} of {len(views)}</b> lectures completely reviewed</div>"
               f"<div class=card><b>{started}</b> lectures started</div>"
               f"<div class=card><b>{stops_done:,} of {stops_all:,}</b> stops answered "
               f"({share(stops_done, stops_all)})</div>"
               f"<div class=card><b>{sum(roles.values()):,}</b> answer records: "
               + html.escape(", ".join(f"{role} {n:,}" for role, n in sorted(roles.items())) or "none")
               + "</div></div>")

    out.append("<h2>1. How far each lecture has got</h2>")
    out.append("<p class=note>Complete means every stop has an answer that counts. A stop waiting "
               "for the supervisor is not done.</p>")
    rows = []
    for v in views:
        p = v["progress"]
        rows.append([v["title"], f"v{v['version']}", v["minutes"], p["total"], p["done"],
                     share(p["done"], p["total"]), p["needs-decision"], p["open"]]
                    + [f"{v['by_kind'][k][0]} / {v['by_kind'][k][1]}" for k in KINDS]
                    + [", ".join(f"{r} {n}" for r, n in sorted(v["by_role"].items())) or "-",
                       v["active_minutes"] or "-"])
    out.append(table(["Lecture", "Package", "Minutes of tape", "Stops", "Answered", "Share",
                      "Waiting for a decision", "Open"] + [KIND_NAMES[k] for k in KINDS]
                     + ["Records by role", "Minutes spent answering"], rows, set(range(2, 12)) | {13}))

    out.append("<h2>2. What was heard, by language</h2>")
    out.append("<p class=note>Words heard are the words at answered stops. They are mostly places "
               "where the two texts differ, so the rate in this table is <b>not</b> the lecture's "
               "error rate. A published word no stop asks about was heard by nobody and counts "
               "only toward the share. No rate is shown under 100 words heard.</p>")
    rows = []
    for v in views:
        if v["results"] is None:
            rows.append([v["title"], "no answers yet", "", "", "", "", "", ""])
            continue
        for entry in v["results"]["languages"]:
            sources = {s["source"]: s for s in entry["sources"]}
            heard = entry["reference_words"]

            def rate(source):
                accuracy = sources[source]["accuracy"]
                return "too few" if accuracy is None else f"{1 - accuracy:.1%}"
            rows.append([v["title"], entry["language"], entry["applied_stops"], heard,
                         f"{entry['checked_share']:.0%}", sources["elevenlabs"]["errors"],
                         rate("elevenlabs"), sources["published"]["errors"]])
    out.append(table(["Lecture", "Language", "Stops answered", "Words heard",
                      "Share of the lecture's words heard", "ElevenLabs errors",
                      "ElevenLabs errors per word heard",
                      "Published text differs from what was said (words)"], rows, {2, 3, 4, 5, 6, 7}))

    out.append("<h2>3. Places where both texts agree</h2>")
    out.append("<p class=note>The only measure of how often the published text and ElevenLabs are "
               "wrong together. It counts what a reviewer noticed when shown one text, which may "
               "be fewer than were there.</p>")
    rows = [[v["title"], language, t["stops"], t["words"], t["word_errors"], t["both_wrong"]]
            for v in views if v["summary"] for language, t in sorted(v["summary"]["agreement"].items())]
    out.append(table(["Lecture", "Language", "Agreed stops answered", "Words",
                      "Words both got wrong", "Stops with a typed fix"], rows, {2, 3, 4, 5})
               if rows else "<p class=note>No agreed stop has been answered.</p>")

    out.append("<h2>4. Language corrections</h2>")
    rows = [[v["title"], labelled, heard, n] for v in views if v["summary"]
            for (labelled, heard), n in sorted(v["summary"]["corrections"].items())]
    out.append(table(["Lecture", "Labelled", "Reviewer heard", "Stops"], rows, {3})
               if rows else "<p class=note>No language was corrected.</p>")

    out.append("<h2>5. Where ElevenLabs was wrong</h2>")
    out.append("<p class=note>Every answered stop where ElevenLabs's words differ from what the "
               "reviewer settled, in tape order. Read these before trusting any rate above.</p>")
    for v in views:
        if not v["mistakes"]:
            continue
        rows = [[clock(m["start"]), f"#{m['stop']}", KIND_NAMES.get(m["kind"], m["kind"]),
                 m["language"], m["errors"], m["elevenlabs"] or "(nothing)",
                 m["settled"] or "(nothing: not the lecturer)", m["published"] or "(nothing)"]
                for m in v["mistakes"]]
        out.append(f"<details><summary>{html.escape(v['title'])}: {len(rows)} stops, "
                   f"{sum(m['errors'] for m in v['mistakes'])} wrong words</summary>"
                   + table(["Tape time", "Stop", "Kind", "Language", "Wrong words",
                            "ElevenLabs wrote", "Settled as said", "Published text"], rows, {4})
                   + "</details>")
    out.append("</body></html>")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", nargs="?", help="a local export folder; default is the newest "
                        "under data/reference/review/exports/")
    parser.add_argument("--source", help="the gs:// address the export was copied from. Without "
                        "it the export's origin is unknown and it is treated as a trial")
    args = parser.parse_args(argv)
    folders = sorted(p for p in EXPORTS.glob("*") if p.is_dir())
    export = Path(args.export) if args.export else (folders[-1] if folders else None)
    if export is None or not export.is_dir():
        print("no export folder found; fetch one with scripts.review_import first", file=sys.stderr)
        return 2
    views = build(export, revision=git("rev-parse", "HEAD"), source=args.source)
    target = PAGES / export.name / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(views, export.name), encoding="utf-8", newline="\n")
    done = sum(1 for v in views if v["progress"]["complete"])
    print(f"{done} of {len(views)} lectures completely reviewed in export {export.name}")
    print(f"written to {target.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
