"""Import reviewers' answers: check an export pair, apply the app's list, measure each language.

    .venv/Scripts/python.exe -m scripts.review_import \
        gs://ssggsm-seva-review-dev-exports/exports/2026-10-30T135524Z --configuration ssggsm

An export folder holds, for each published package, every answer record so far
(`<lecture>.jsonl`) and the app's list of the answer that counts at each stop
(`<lecture>.accepted.json`). The folder is copied read-only into the gitignored
`data/reference/review/exports/`; nothing is ever written back to the bucket.

**Only the app decides which answer counts** (agreed 29 October 2026). So the import checks the
pair and applies the list as it stands; it never works the list out again. Before anything is
counted, the pair must belong to the package it names: the package's bytes, the answers file's
hash and record count, every record against its stop (A1-A10), and the list itself (C1-C3). A pair
that fails is refused, because it would apply answers to the wrong words.

**Answers carry over.** A republished package keeps every earlier stop under its id, so the app's
list may name a record given on an earlier version. The import loads every version, checks each
record against the one it was given on, and refuses a version that asks an earlier stop in other
words (P11), since the answer is applied to this version's stop.

**What is measured.** A lecture's checked text is the answer at every answered stop, and nothing
else: the chosen version, the published words for "both are right", the typed fix, the confirmed
single text, or the printed words ticked as recited. A published word no stop asks about was heard
by nobody, so it counts toward the lecture's total and lowers the checked share, and is never
counted as checked or right (plan of 31 October 2026, §6; until then every such word inside a
finished span was, which made each accuracy an upper bound). Each version is then charged the
scorer's own errors against the checked text (`transcript_accuracy.score`: wrong, missing and
invented words, with a romanisation a reader accepts forgiven).

**A settled text can hold words beyond its stop's own** (Mukul, 8 December 2026: the plan's
section 2j, decision 7). A typed fix holds what the clip played, and the clip runs past the stop;
a verse check's printed words can run on too. `scripts.reaching_words` finds each such word and
the word it stands for in each text. One that another stop settles is counted there only, so it
is neither heard twice nor charged twice; one that no other stop settles is counted here, beside
each text's own word for it, so a word a text wrote just outside the stop is not charged as
missing. Before this, Arrival address #0185's "it is not anything of mine" charged both texts
three words that #0040 and #0186 settle.

At an agreement stop both versions are one text, so its errors are words both sources got wrong
together; the summary counts them per language, beside the stops. Stops are grouped by the
language the package gave them; a reviewer's
`spoken_language` correction is counted separately and never relabels a stop. The one exception
(Mukul, 27 November 2026): a stop heard as `mixed` holds more than one language, so it is counted
under `mixed` and never inside its label's figures, and it is kept as a test case for splitting
passages where the language changes.

**A language on every `unknown` stop** (answers 1.2, Mukul, 8 December 2026). On a stop labelled
`unknown` the answer that counts names the language heard, or says `not-sure`; without either the
stop is incomplete (rule D1), and the summary counts such stops. `not-sure` corrects nothing: it
is counted on its own, never as a correction, and the stop stays under `unknown`.

**The published transcript is deliberately edited** (Mukul, 30 October 2026): its English grammar
was tidied where the lecturer's was irregular. So a "published" error here is a distance from what
was said, not a mistake, and these figures measure verbatim fidelity, not correctness.

**Trial answers are never applied.** Answers from the review app's dev project are Mukul's own
trial runs (30 October 2026): "No they can't be correct published transcript." Their results are
written under `results/TRIAL-<export>/`, marked TRIAL, and nothing here changes a transcript. An
export of unknown origin is treated as a trial too. Publishing results is not built.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from scripts.review_contract import (APPLIED, accepted_rules, answer_rules, language_missing,
                                     read_items, refuse_unknown_version, republish_rules,
                                     results_rules, schema_errors)
from scripts.reaching_words import Reached, counted, lecture_reach
from scripts.review_package import OUT, PRODUCER_FILES, REPO, git
from scripts.transcript_accuracy import folded_with_marks, normalise, score

EXPORTS = REPO / "data/reference/review/exports"
RESULTS = REPO / "data/reference/review/results"
FORMAT = "review-results/0.2"
# Below this many checked words a source's accuracy is null: too few to say.
MIN_WORDS = 100
LANGUAGES = ("english", "sanskrit", "bengali", "odia", "other", "mixed", "unknown")
SOURCES = ("published", "elevenlabs")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tokens(words: list[str]) -> tuple[list[str], list[bool]]:
    """Words as the scorer reads them: normalised, folded, each token carrying its Indic mark."""
    return folded_with_marks(normalise(" ".join(words)))


def version_errors(checked: list[str], version: list[str]) -> int:
    """The scorer's errors for one version against the checked text."""
    reference, marks = tokens(checked)
    tally = score(reference, marks, tokens(version)[0])
    return tally["wrong"] + tally["missing"] + tally["inserted"]


def checked_words(stop: dict, answer: dict) -> list[str] | None:
    """The text an applied answer settles for its stop, or None when it settles no text."""
    kind = answer["kind"]
    versions = {v["source"]: [w["text"] for w in v["words"]] for v in stop["versions"]}
    if kind == "chose-version":
        return versions[answer["chosen_source"]]
    if kind == "both-right":
        return versions["published"]
    if kind == "typed-fix":
        return answer["typed_text"].split()
    if kind == "confirmed":
        return [w["text"] for w in stop["versions"][0]["words"]]
    if kind == "verse-confirmed":
        printed = stop["verse"]["printed_words"]
        return [printed[i] for i in sorted(answer["recited"])]
    if kind == "not-lecturer":
        return []       # a marking: none of these words are the lecturer's
    return None


def reached_words(package: dict, settled: dict[str, dict]) -> dict[str, list[Reached]]:
    """Each settled stop's words beyond its own, by stop id; `settled` maps a stop's id to the
    record whose applied answer counts there."""
    stops = {stop["id"]: stop for stop in package["stops"]}
    return lecture_reach(package, {stop_id: checked_words(stops[stop_id], record["answer"])
                                   for stop_id, record in settled.items()})


def counted_stop(stop: dict, answer: dict,
                 reached: list[Reached]) -> tuple[list[str], dict[str, list[str]]]:
    """A settled stop's words as counted, and each of its versions' words as counted."""
    return counted(checked_words(stop, answer),
                   {v["source"]: [w["text"] for w in v["words"]] for v in stop["versions"]},
                   reached)


def is_trial(source: str | None) -> bool:
    return source is None or "-dev-" in source


def import_lecture(answers_path: Path, accepted_path: Path, package_path: Path, *,
                   revision: str, earlier: Sequence[Path] = (), source: str | None = None,
                   now: str | None = None) -> tuple[dict, dict]:
    """Check one export pair against its package and return (results, summary).

    `earlier` holds the lecture's earlier package versions, oldest first. The app carries answers
    over by stop id, so its list may name a record given on any of them.
    """
    answers_bytes, accepted_bytes, package_bytes = (
        answers_path.read_bytes(), accepted_path.read_bytes(), package_path.read_bytes())
    package = json.loads(package_bytes.decode("utf-8"))
    accepted = json.loads(accepted_bytes.decode("utf-8"))
    records = read_items(answers_path)
    older = [(sha256(b), json.loads(b.decode("utf-8"))) for b in (p.read_bytes() for p in earlier)]
    for _, version in older + [(None, package)]:
        refuse_unknown_version("lecture-review-package", version)
    refuse_unknown_version("accepted-answers", accepted)
    for record in records:
        refuse_unknown_version("review-answers", record)

    package_sha = sha256(package_bytes)
    if package_sha != accepted["package"]["sha256"]:
        raise ValueError(f"{package_path} is not the package these answers were given on "
                         f"(SHA-256 {package_sha}, the list names {accepted['package']['sha256']})")
    # A carried-over answer is applied to this version's stop, so every version must ask each
    # earlier stop in the same words as the one before it (P11).
    chain = [version for _, version in older] + [package]
    broken = [b for previous, current in zip(chain, chain[1:])
              for b in republish_rules(previous, current)]
    problems = schema_errors("accepted-answers", accepted)
    for record in records:
        problems += [f"{record.get('id')}: {e}" for e in schema_errors("review-answers", record)]
    answers_sha = sha256(answers_bytes)
    broken += (answer_rules(records, dict(older) | {package_sha: package})
               + accepted_rules(accepted, package, package_sha, records, answers_sha))
    if problems or broken:
        lines = problems[:5] + [f"{b.rule}: {b.message}" for b in broken[:10]]
        raise ValueError("refused - the export does not check:\n  " + "\n  ".join(lines))

    by_id = {r["id"]: r for r in records}
    stops = {s["id"]: s for s in package["stops"]}
    applied, settled = [], {}
    for entry in accepted["stops"]:
        record = by_id.get(entry["record"]) if entry["record"] else None
        if record and record.get("answer", {}).get("kind") in APPLIED:
            applied.append({"stop": entry["stop"], "record": entry["record"]})
            settled[entry["stop"]] = record

    # The lecture's text, by language: every published word in a span, counted once, either at
    # the stop that asks about it or on its own. Only a stop's settled text is ever checked. A
    # word no stop asks about was heard by nobody, so it counts toward the total and nothing else.
    total = {language: 0 for language in LANGUAGES}
    checked = {language: 0 for language in LANGUAGES}
    scored = {(language, source): [0, 0] for language in LANGUAGES for source in SOURCES}
    spans = package["trustworthy_spans"]
    for word in package["transcript"]["words"]:
        if word["source"] != "published" or word["stop"] is not None or word["start"] is None:
            continue
        if any(span["start"] <= word["start"] < span["end"] for span in spans):
            total[word["language"]] += len(tokens([word["text"]])[0])

    corrections, agreement, mixed = {}, {}, []
    counted_as = {}   # each stop's language in these results: its label, or mixed if heard so
    reached = reached_words(package, settled)
    for stop in package["stops"]:
        record = settled.get(stop["id"])
        heard_mixed = record is not None and record.get("spoken_language") == "mixed"
        language = counted_as[stop["id"]] = "mixed" if heard_mixed else stop["language"]
        if record is None:
            total[language] += max(len(tokens([w["text"] for w in v["words"]])[0])
                                   for v in stop["versions"])
            continue
        text, versions = counted_stop(stop, record["answer"], reached.get(stop["id"], []))
        n = len(tokens(text)[0])
        total[language] += n
        checked[language] += n
        errors = {}
        for version in stop["versions"]:
            errors[version["source"]] = version_errors(text, versions[version["source"]])
            tally = scored[(language, version["source"])]
            tally[0] += errors[version["source"]]
            tally[1] += n
        if stop["kind"] == "agreement-sample":
            # Both versions are one text, so an error in either is one both made together.
            tally = agreement.setdefault(language, {"stops": 0, "both_wrong": 0,
                                                    "words": 0, "word_errors": 0})
            tally["stops"] += 1
            tally["both_wrong"] += record["answer"]["kind"] == "typed-fix"
            tally["words"] += n
            tally["word_errors"] += max(errors.values())
        if "spoken_language" in record and record["spoken_language"] != "not-sure":
            key = (stop["language"], record["spoken_language"])
            corrections[key] = corrections.get(key, 0) + 1
        if heard_mixed:
            mixed.append({"lecture": package["lecture"]["id"], "stop": stop["id"],
                          "start": stop["start"], "end": stop["end"], "kind": stop["kind"],
                          "labelled": stop["language"], "checked_text": text,
                          "record": record["id"]})

    languages = []
    # A language whose words no stop asks about is still reported, as unchecked.
    present = set(counted_as.values()) | {language for language in LANGUAGES if total[language]}
    for language in LANGUAGES:
        if language not in present:
            continue
        entry = {
            "language": language,
            "applied_stops": sum(1 for s in package["stops"]
                                 if counted_as[s["id"]] == language and s["id"] in settled),
            "reference_words": checked[language],
            "checked_share": round(min(1.0, checked[language] / total[language]), 3)
            if total[language] else 0.0,
            "sources": [{"source": source,
                         "errors": scored[(language, source)][0],
                         "accuracy": round(max(0.0, 1 - scored[(language, source)][0]
                                               / scored[(language, source)][1]), 4)
                         if scored[(language, source)][1] >= MIN_WORDS else None}
                        for source in SOURCES],
        }
        if any(s["kind"] == "agreement-sample" and counted_as[s["id"]] == language
               for s in package["stops"]):
            tally = agreement.get(language, {"stops": 0, "both_wrong": 0})
            entry["agreement_sample"] = {"stops": tally["stops"], "both_wrong": tally["both_wrong"]}
        languages.append(entry)

    trial = is_trial(source)
    notes = ("TRIAL - never to be applied to the published transcript: answers from the review "
             "app's dev project, Mukul's own trial run. " if trial else "")
    notes += ("The published transcript is deliberately edited for grammar, so a published error "
              "is a distance from what was said, not a mistake. Accuracy is the share of checked "
              f"words a source matched, null under {MIN_WORDS} words; stops are grouped by the "
              "language the package gave them, except a stop an answer heard as mixed, which is "
              "counted under mixed.")
    answers_object = accepted["answers"]["object"]
    results = {
        "schema": FORMAT,
        "lecture": package["lecture"]["id"],
        "package": {"id": package["package"]["id"], "version": package["package"]["version"],
                    "sha256": package_sha},
        "producer": {"name": "lecture-archive", "revision": revision,
                     "published_at": now or datetime.now(timezone.utc).strftime(
                         "%Y-%m-%dT%H:%M:%SZ"),
                     "notes": notes},
        "imported": {
            "answers": {"object": answers_object, "sha256": answers_sha, "records": len(records)},
            "accepted": {"object": answers_object.removesuffix(".jsonl") + ".accepted.json",
                         "sha256": sha256(accepted_bytes)}},
        "applied": applied,
        "languages": languages,
    }
    errors = schema_errors("review-results", results)
    broken = results_rules(results, package_sha, records, answers_sha, accepted,
                           sha256(accepted_bytes))
    if errors or broken:
        raise ValueError(f"the results fail their own checks: {errors[:3]} "
                         f"{[b.message for b in broken]}")
    # Rule D1, over every answer that counts, whether or not it settles text.
    counting = [(stops[entry["stop"]], by_id[entry["record"]]) for entry in accepted["stops"]
                if entry["record"]]
    # The agreement words stay out of the results file until its format has a place for them.
    summary = {"trial": trial, "records": len(records), "applied": len(applied),
               "stops": len(package["stops"]), "corrections": corrections, "mixed": mixed,
               "agreement": agreement,
               "not_sure": sum(1 for _, record in counting
                               if record.get("spoken_language") == "not-sure"),
               "language_missing": sum(1 for stop, record in counting
                                       if language_missing(stop, record))}
    return results, summary


def fetch(url: str, configuration: str | None) -> Path:
    """Copy an export folder from the bucket into data/, read-only, once."""
    local = EXPORTS / url.rstrip("/").rsplit("/", 1)[-1]
    if not local.exists():
        EXPORTS.mkdir(parents=True, exist_ok=True)
        command = ["gcloud", "storage", "cp", "--recursive", url.rstrip("/"), str(EXPORTS)]
        if configuration:
            command.append(f"--configuration={configuration}")
        done = subprocess.run(command, capture_output=True, text=True,
                              shell=sys.platform == "win32")
        if done.returncode != 0:
            raise RuntimeError(f"could not copy {url}: {done.stderr.strip()[-500:]}")
    return local


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", help="gs:// URL of an export folder, or a local copy of one")
    parser.add_argument("--configuration", help="the gcloud configuration that can read it")
    args = parser.parse_args(argv)

    if args.export.startswith("gs://"):
        folder, source = fetch(args.export, args.configuration), args.export
    else:
        folder, source = Path(args.export), None
    revision = git("rev-parse", "HEAD")
    if git("status", "--porcelain", "--", *PRODUCER_FILES, "scripts/review_import.py"):
        print("note: the import code has uncommitted changes; its revision does not hold it")
    for accepted_path in sorted(folder.glob("*.accepted.json")):
        lecture = accepted_path.name.removesuffix(".accepted.json")
        answers_path = folder / f"{lecture}.jsonl"
        if not answers_path.read_bytes().strip():
            print(f"{lecture}: no answers yet")
            continue
        version = json.loads(accepted_path.read_text(encoding="utf-8"))["package"]["version"]
        results, summary = import_lecture(answers_path, accepted_path,
                                          OUT / lecture / f"v{version}.json",
                                          earlier=[OUT / lecture / f"v{n}.json"
                                                   for n in range(1, version)],
                                          revision=revision, source=source)
        target = (RESULTS / (("TRIAL-" if summary["trial"] else "") + folder.name)
                  / f"{lecture}.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((json.dumps(results, ensure_ascii=False, indent=1) + "\n")
                           .encode("utf-8"))
        print(f"{lecture}: {summary['records']} records, {summary['applied']} of "
              f"{summary['stops']} stops applied{' (TRIAL)' if summary['trial'] else ''}")
        for entry in results["languages"]:
            figures = ", ".join(f"{s['source']} {s['errors']} errors"
                                + (f" ({s['accuracy']:.1%} right)" if s["accuracy"] is not None
                                   else "") for s in entry["sources"])
            print(f"  {entry['language']:8} {entry['applied_stops']:4} stops, "
                  f"{entry['reference_words']:5} checked words "
                  f"({entry['checked_share']:.0%} of the lecture's): {figures}")
        for language, tally in summary["agreement"].items():
            print(f"  {language:8} where both agreed: {tally['stops']} stops, "
                  f"{tally['words']} words, {tally['word_errors']} both got wrong")
        for (labelled, heard), n in sorted(summary["corrections"].items()):
            print(f"  language corrected {labelled} -> {heard}: {n} stops")
        if summary["not_sure"]:
            print(f"  not sure of the language: {summary['not_sure']} stops, left under unknown")
        if summary["language_missing"]:
            print(f"  {summary['language_missing']} stops labelled unknown are answered without a "
                  "language, so they are not complete (rule D1)")
        if summary["mixed"]:
            cases = target.with_name(f"{lecture}.mixed.json")
            cases.write_bytes((json.dumps(summary["mixed"], ensure_ascii=False, indent=1) + "\n")
                              .encode("utf-8"))
            print(f"  {len(summary['mixed'])} stops heard as mixed, kept as language-change test "
                  f"cases in {cases.relative_to(REPO)}")
        print(f"  written to {target.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
