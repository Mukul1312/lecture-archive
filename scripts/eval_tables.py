"""The results tables of the evaluation: one row per stop, per lecture and language, per language.

    .venv/Scripts/python.exe -m scripts.eval_tables                    # the newest local export
    .venv/Scripts/python.exe -m scripts.eval_tables data/reference/review/exports/<folder>

It writes five files to `data/reference/review/eval/<export>/` (git-ignored): `stops.jsonl`,
`lectures.jsonl`, `languages.json`, `manifest.json` and `awaiting-review.tsv`. Every screen of the
evaluation reads these and counts nothing itself (plan of 29 November 2026, section 4).

**Built on the tested import.** Each lecture goes through `review_import.import_lecture` first, so
an export that fails the import's checks is refused here too. The stop rows are then added up and
compared with the import's own results, language by language; tables that do not add up to them
are refused, never written.

**Three places a settled stop can count** (`counts_in` on a stop row):

- `lecturer`: the lecturer's words, checked by a person. Only these feed a rate.
- `not-lecturer`: the reviewer said the words are another person's, noise or singing. The import
  settles such a stop as empty text and charges every ElevenLabs word there as an extra word,
  which reads other people's speech, written down correctly, as invention. So these stops have
  their own columns and stay outside the lecturer's figures (Mukul, 7 December 2026).
- `timing-in-doubt`: the stop is on the list of stops whose clip may not play the words it asks
  about, so its answer may be about other words. It and its answer stay out of the lecturer's
  figures, whatever the answer was (Mukul, 7 December 2026).
- `sent-back` (since tables 0.4): a "both fine" stop whose texts differ by more than spelling, on the
  list of stops going back to the same reviewer (plan section 2l, rule 7). It sits out of the
  lecturer's figures in its own count until it is answered again: the list names the answer it
  sends back, so a newer answer brings the stop back. Order: timing in doubt, not played, not
  the lecturer, sent back.

`words_heard` and `el_errors_import` on a lecture row are the import's totals over all of them,
so they can be checked against the results files. The `lecturer_` columns are what a rate may
rest on.

**Strict first** (tables 0.5; Mukul, 9 December 2026, evening; plan section 2s;
`scripts.eval_forgiven`). It replaces the forgiving rule and the scorer's allowance of tables 0.4,
for the review figures only. `el_errors_strict` is the scorer's count with nothing forgiven: no
romanisation is accepted. `el_errors` is what the figure charges: the strict count less
`el_errors_forgiven`, which only two things forgive, each listed in `forgiven` with its `kind`,
both spellings (`settled`, `elevenlabs`) and the errors it took off:

- `listed`: a pair on the word list (`inputs.word_list`, its version named), each entry accepted
  by a person, at every stop;
- `window`: at a "both fine" stop, a word in one text only that the other text wrote identically,
  after the scorer's normalisation, just outside the stop. No near matches.

Every other difference is charged and listed in `charged` with a `label` (`spelling`, `joined`,
`english`, `different`, `one-text`), the ordinary English word that gave the label `english`
(`inputs.english_words`, a public list named by source, licence and hash), and `awaiting`: the
pair looks like one word written two ways and the verse finder sees both spellings as the same,
so the word list could take it and it awaits a person's review. `el_errors_awaiting` adds those
up. The lecture rows count the forgiven errors by kind (`lecturer_el_forgiven_*`), the charged
ones by label (`lecturer_el_charged_*`), and what awaits review (`lecturer_awaiting_errors`, and
`lecturer_awaiting_pairs`, the distinct pairs, which do not add up across lectures). A stop sent
back forgives no window. Tables are refused without the English list. The bake-off scorer is not
changed, so no bake-off figure moves.

**The pairs awaiting review** (`awaiting-review.tsv`): one row per distinct pair awaiting review
at a stop behind a figure (`counts_in` `lecturer`), with both spellings, its errors and how many
times it was charged, the label, what the verse finder sees, any English word, the languages, the
lectures and stops, and one example in its sentence. It is what a person reviews to put pairs on
the word list.

**One definition of an error.** `el_errors_import` is the import's count: wrong, missing and extra
words with a romanisation a reader accepts forgiven, which the stop rows are checked against.
`el_errors_strict` is the scorer's count with nothing forgiven, and `el_wrong`, `el_missing`,
`el_extra` split the strict errors three ways by the cheapest alignment (`scripts.word_errors`).
The scorer's alignment is not the cheapest one, so the two strict counts can differ; the
manifest's `counters_disagree` is the number of stops where they do. `el_letter_errors` counts
folded letters: a diacritic dropped is not an error there.

**Words a settled text holds beyond its stop's own** (tables 0.3; Mukul, 8 December 2026, the
plan's section 2j, decision 7) are counted as the import counts them (`review_import.counted_stop`,
`scripts.reaching_words`): one another stop settles is left to that stop, and one no other stop
settles stays here with each text's own word for it beside that text's words. So the three texts
a row stores are the ones counted, and every count on the row comes from them:

- `settled`: the answer's words, less any that another stop settles.
- `elevenlabs`, `published`: each version's own words, with that text's word for each reached word
  kept here beside them.
- `reached`: each word beyond the stop's own, in order: its place among the answer's words (`at`),
  the `side` of the stop it lies on, the stops that settle it (`settled_by`, empty when it is kept
  here), and the word it stands for in each text (`elevenlabs`, `published`: its text, the stops
  holding it, its index in the package transcript and its times, or null). The answer's own text
  is `settled` with the words another stop settles put back at their `at`. An empty list when
  nothing reaches, null when nothing is settled.

`difference` and `confidence_*` describe the stop's own words, whatever its answer reaches.

**Which language a stop counts under** (`counted_as`) is the import's rule: the package's label,
or `mixed` when the answer that counts heard it as mixed. Where only ElevenLabs has words the
package cannot name a language and labels the stop `unknown`. `--count-unknown-as-heard` counts
such a stop under the language its reviewer named. That is off unless asked for, because it is
Mukul's decision, and the manifest records which way a set of tables was built.

**Trial.** `trial` is the import's word for the whole export. `trial_answer` is worked out stop by
stop from the id of the answer that counts: the owner's trial runs of the app. The list of trial
ids is `TRIAL_IDS`, proposed by the review app's side and **not yet confirmed by Mukul**.

**No pooled accuracy.** A lecture row holds one rate, the lecturer's, and only from
`review_import.MIN_WORDS` words up. `languages.json` holds counts and the reason it has no figure.

`confidence_min` and `confidence_mean` are ElevenLabs's own `p` for its words in the stop, as its
file holds it: a log-probability, 0 for certain and never above 0.

**Whether anyone heard a stop** (`listening`, Mukul, 8 December 2026) is read from every answer in
the chain of the one that counts, following `supersedes`, never from the newest alone: a person
who answers a stop again often does not replay it. `clip_played_seconds` counts only audio played
while that stop is on screen, and a clip runs a few seconds either side of its words, so a stop is
often heard in the clip of the stop before it. Three classes:

- `own-clip`: played on its own screen in some answer of the chain.
- `neighbouring-clip`: not, but it lies inside the clip of the stop that person answered just
  before one of those answers, and that clip played at least as long as it takes to reach this
  stop's end from the clip's start. Counted, and marked (`heard_in_clip_of`). A lower bound only:
  a replay adds seconds too.
- `not-played`: neither. Such a stop is kept out of the figures, `counts_in` `not-played`, in a
  count of its own, to be sent back to the same reviewer. Timing in doubt comes first, then this,
  then "not the lecturer".

An answer that does not say how much of its clip played is refused: nothing is assumed. Time per
stop is the total over the chain (`active_seconds_total`), beside the first answer's.

**Complete** is rule D1 of the review format (answers 1.2): the app lists an answer for the stop,
and on a stop labelled `unknown` that answer names the language, `not-sure` included; a "not the
lecturer" answer needs none. A lecture is complete when every one of its stops is. `not-sure`
never moves a stop out of `unknown`.
"""

import argparse
import hashlib
import json
import sys
from bisect import bisect_left
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from scripts.eval_forgiven import (EMPTY, KINDS, LABELS, EnglishWords, WordList, awaiting_pairs,
                                   forgive, read_english_words, read_word_list)
from scripts.eval_forgiven import context as edge_context
from scripts.verse_match import skeleton as verse_skeleton
from scripts.review_contract import APPLIED, DONE, language_missing, read_items, stop_complete
from scripts.review_findings import classify
from scripts.reaching_words import Reached
from scripts.review_import import (EXPORTS, LANGUAGES, MIN_WORDS, counted_stop, import_lecture,
                                   is_trial, reached_words, tokens, version_errors)
from scripts.review_package import OUT as PACKAGES, REPO, git
from scripts.transcript_accuracy import score
from scripts.word_errors import letter_errors, rate, split

FORMAT = "eval-tables/0.5"
EVAL = REPO / "data/reference/review/eval"
HOSTED = REPO / "data/reference/analysis/hosted/elevenlabs"
TIMING_IN_DOUBT = REPO / "data/reference/review/timing-in-doubt-2026-12-07.tsv"
# The "both fine" stops whose texts differ by more than spelling, read on 9 December 2026.
SENT_BACK = REPO / "data/reference/review/sent-back-2026-12-09.tsv"
WORD_LIST = REPO / "data/review/forgiven-words.json"
ENGLISH_WORDS = REPO / "data/review/english-words/source.json"
# The owner's trial accounts, as the review app's side listed them on 7 December 2026.
TRIAL_IDS = ("mukul", "mukul-dualite")
TRIAL_IDS_CONFIRMED = True          # Mukul confirmed the list on 8 December 2026
INDIC = ("sanskrit", "bengali")
# Where a settled stop can count (`counts_in`); the app holds a label for each.
COUNTS_IN = ("lecturer", "not-lecturer", "timing-in-doubt", "not-played", "sent-back")
# The code that decides what the tables say. A table is traced to these files by their bytes.
CODE_FILES = ("scripts/eval_tables.py", "scripts/word_errors.py", "scripts/review_import.py",
              "scripts/review_contract.py", "scripts/review_findings.py",
              "scripts/transcript_accuracy.py", "scripts/reaching_words.py",
              "scripts/eval_forgiven.py", "scripts/verse_match.py")
# The pairs awaiting review, one row a pair, written beside the tables for a person to review.
AWAITING_FILE = "awaiting-review.tsv"
AWAITING_COLUMNS = ("settled", "elevenlabs", "errors", "times", "label", "verse_finder",
                    "english", "languages", "lectures", "stops", "example")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def code_sha256(path: Path) -> str:
    """A code file's hash with line endings set aside.

    Git on Windows may write the same file out with CRLF line endings. That is the same code,
    and it must not make tables look as if they were made by other code.
    """
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def counted_language(label: str, heard: str | None, unknown_as_heard: bool) -> str:
    """The language a settled stop counts under; `heard` is what its counting answer named."""
    if heard == "mixed":
        return "mixed"
    if unknown_as_heard and label == "unknown" and heard and heard != "not-sure":
        return heard
    return label


def indic_index(words: list[dict]):
    """A function from a stop to its distance, in transcript words, from Sanskrit or Bengali."""
    indic = [k for k, word in enumerate(words) if word["language"] in INDIC]
    own: dict[str, list[int]] = {}
    for k, word in enumerate(words):
        if word["stop"] is not None:
            own.setdefault(word["stop"], []).append(k)
    timed = [(word["start"], k) for k, word in enumerate(words) if word["start"] is not None]
    starts = [start for start, _ in timed]

    def distance(stop: dict) -> int | None:
        if not indic:
            return None
        mine = own.get(stop["id"])
        if mine:
            if any(words[k]["language"] in INDIC for k in mine):
                return 0
            first, last = mine[0], mine[-1]
        else:
            # None of the stop's words are in the transcript (ElevenLabs's words inside a
            # published span are not), so it is placed by its time, between two words.
            at = bisect_left(starts, stop["start"])
            last = timed[at][1] - 1 if at < len(timed) else len(words) - 1
            first = last + 1
        before = bisect_left(indic, first)          # how many such words come before the stop
        after = bisect_left(indic, last + 1)
        candidates = ([first - indic[before - 1]] if before else []) \
            + ([indic[after] - last] if after < len(indic) else [])
        return min(candidates) if candidates else 0

    return distance


def near_indic(words: list[dict], stop: dict) -> int | None:
    """Words from this stop to the nearest Sanskrit or Bengali word of the package's transcript.

    0 when the stop holds one, 1 when one is next to it, None when the lecture has none.
    """
    return indic_index(words)(stop)


def hosted_index(path: Path) -> dict[tuple[float, str], float]:
    """ElevenLabs's `p` for each of its words, by the word's start time and text."""
    words = json.loads(path.read_text(encoding="utf-8"))["words"]
    return {(round(word["s"], 3), word["w"]): word["p"] for word in words}


def confidence(index: dict | None, words: list[dict]) -> tuple[float | None, float | None]:
    """(lowest, mean) of ElevenLabs's `p` over a stop's words, or nulls.

    Null unless every word is found: a stop found only in part means the file is not the one the
    package was made from, and a figure from the words that happen to match would be a guess.
    """
    if index is None or not words:
        return None, None
    found = [index.get((round(word["start"], 3), word["text"])) for word in words]
    if any(p is None for p in found):
        return None, None
    return round(min(found), 4), round(sum(found) / len(found), 4)


def read_timing_list(path: Path) -> dict[str, dict[str, str]]:
    """The stops whose timing is in doubt, as {lecture: {stop serial: package version}}."""
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    header = lines[0].split("\t") if lines else []
    if any(column not in header for column in ("lecture", "version", "stop")):
        raise ValueError(f"refused - {path} is not a timing-in-doubt list: its first line must "
                         "name the columns lecture, version and stop")
    listed: dict[str, dict[str, str]] = {}
    for line in lines[1:]:
        cells = dict(zip(header, line.split("\t")))
        listed.setdefault(cells["lecture"], {})[cells["stop"]] = cells["version"]
    return listed


def read_sent_back(path: Path) -> dict[str, dict[str, tuple[str, str]]]:
    """The stops sent back to their reviewer, as {lecture: {stop serial: (package version, the
    record of the answer sent back)}}."""
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    header = lines[0].split("\t") if lines else []
    if any(column not in header for column in ("lecture", "version", "stop", "record")):
        raise ValueError(f"refused - {path} is not a list of stops sent back: its first line must "
                         "name the columns lecture, version, stop and record")
    listed: dict[str, dict[str, tuple[str, str]]] = {}
    for line in lines[1:]:
        cells = dict(zip(header, line.split("\t")))
        listed.setdefault(cells["lecture"], {})[cells["stop"]] = (cells["version"],
                                                                  cells["record"])
    return listed


def played(record: dict) -> float:
    """Seconds of a record's clip played on its own screen. A record that does not say is
    refused."""
    if "clip_played_seconds" not in record:
        raise ValueError(f"refused - record {record['id']} ({record['stop']}) has no "
                         "clip_played_seconds, so whether its stop was heard cannot be read; "
                         "nothing is assumed")
    return record["clip_played_seconds"]


def chain_of(record: dict, by_id: dict[str, dict]) -> list[dict]:
    """The answer that counts and every earlier answer of that person's it replaced, oldest
    first."""
    chain = [record]
    while chain[-1]["supersedes"]:
        chain.append(by_id[chain[-1]["supersedes"]])
    return chain[::-1]


def answered_before(records: list[dict]) -> dict[str, dict | None]:
    """Each record's id, mapped to the same person's record written just before it."""
    before: dict[str, dict | None] = {}
    last: dict[str, dict] = {}
    when = lambda r: datetime.fromisoformat(r["answered_at"].replace("Z", "+00:00"))
    for record in sorted(records, key=when):                # stable: file order on a tie
        before[record["id"]] = last.get(record["by"]["id"])
        last[record["by"]["id"]] = record
    return before


def listening(stop: dict, chain: list[dict], before: dict[str, dict | None],
              stops: dict[str, dict]) -> tuple[str, str | None]:
    """How a stop was heard (`own-clip`, `neighbouring-clip`, `not-played`), and in whose clip.

    A neighbouring clip counts only if the stop lies inside it and it played at least as long as
    it takes to reach the stop's end from the clip's start (Mukul, 8 December 2026).
    """
    if any(played(record) > 0 for record in chain):
        return "own-clip", None
    for record in chain:
        previous = before[record["id"]]
        if previous is None:
            continue
        neighbour = stops.get(previous["stop"])
        if neighbour is None:
            raise ValueError(f"refused - record {previous['id']} answers {previous['stop']}, "
                             "which this package version does not hold")
        clip = neighbour["context"]
        if (clip["start"] <= stop["start"] and stop["end"] <= clip["end"]
                and played(previous) >= round(stop["end"] - clip["start"], 3)):
            return "neighbouring-clip", previous["stop"].rsplit("#", 1)[1]
    return "not-played", None


def language_given(chain: list[dict]) -> tuple[int | None, bool | None]:
    """Which answer of the chain (1 = the first) first named the language the counting one names,
    and whether that answer's clip played. Nulls when the counting answer names none."""
    heard = chain[-1].get("spoken_language")
    if heard is None:
        return None, None
    at = next(k for k, record in enumerate(chain) if record.get("spoken_language") == heard)
    return at + 1, played(chain[at]) > 0


def stop_row(stop: dict, entry: dict, record: dict | None, *, lecture: str, version: int,
             trial: bool, in_doubt: bool, distance, hosted: dict | None,
             unknown_as_heard: bool, chain: list[dict] | None = None,
             heard_how: tuple[str, str | None] | None = None,
             reached: list[Reached] | None = None, sent_back: bool = False,
             word_list: WordList = EMPTY, english: EnglishWords | None = None) -> dict:
    """One stop: what it asked, what was answered, and what each text got wrong.

    `chain` is the answer that counts and the answers it replaced, oldest first, and `heard_how`
    what `listening` says of it; both are None when no answer counts. `reached` is the answer's
    words beyond the stop's own (`review_import.reached_words`). `sent_back` says the list of
    stops sent back names this stop's answer; `word_list` is the list of accepted spellings and
    `english` the English words the labels name, which no stop with ElevenLabs's words can do
    without.
    """
    versions = {v["source"]: v["words"] for v in stop["versions"]}
    own = {source: [w["text"] for w in listed] for source, listed in versions.items()}
    kind = record.get("answer", {}).get("kind") if record else None
    applied = kind in APPLIED
    heard = record.get("spoken_language") if record else None
    reached = reached or []
    settled, words = (counted_stop(stop, record["answer"], reached) if applied
                      else (None, own))

    counts = dict.fromkeys(("words_settled", "el_errors", "el_errors_import",
                            "el_errors_forgiven", "el_errors_awaiting", "forgiven", "charged",
                            "el_errors_strict", "el_wrong", "el_missing", "el_extra",
                            "letters_settled", "el_letter_errors", "pub_errors"))
    # Only an applied answer can move a stop to another language, as in the import.
    counted_as = counted_language(stop["language"], heard if applied else None, unknown_as_heard)
    if settled is None:
        # No text is settled, so the stop counts toward the lecture's total and nothing else.
        words_asked = max(len(tokens(text)[0]) for text in own.values())
        counts_in = None
    else:
        reference, marks = tokens(settled)
        words_asked = counts["words_settled"] = len(reference)
        counts_in = ("timing-in-doubt" if in_doubt else
                     "not-played" if heard_how[0] == "not-played" else
                     "not-lecturer" if kind == "not-lecturer" else
                     "sent-back" if sent_back else "lecturer")
        if "elevenlabs" in words:
            written = tokens(words["elevenlabs"])[0]
            counts["el_errors_import"] = version_errors(settled, words["elevenlabs"])
            edges = {source: edge_context(version) for source, version in
                     ((v["source"], v) for v in stop["versions"])}
            for source in ("published", "elevenlabs"):
                edges.setdefault(source, edge_context({}))
            kept = counts_in == "sent-back"          # it forgives no window until answered again
            forgiving = forgive(settled, words["elevenlabs"], contexts=edges,
                                both_right=kind == "both-right" and not kept,
                                word_list=word_list, english=english)
            tally = score(reference, marks, written)
            counts["el_errors_strict"] = (tally["wrong"] + tally["missing"] + tally["inserted"]
                                          + tally["near"])
            if forgiving.errors_strict != counts["el_errors_strict"]:
                raise ValueError(f"refused - {stop['id']}: the strict count is "
                                 f"{counts['el_errors_strict']} by the scorer and "
                                 f"{forgiving.errors_strict} by the sorter")
            counts["el_errors"] = forgiving.errors
            counts["el_errors_forgiven"] = forgiving.forgiven_errors
            counts["el_errors_awaiting"] = forgiving.awaiting_errors
            counts["forgiven"] = [piece.as_row() for piece in forgiving.forgiven]
            counts["charged"] = [piece.as_row() for piece in forgiving.charged]
            three = split(reference, written)
            counts["el_wrong"], counts["el_missing"], counts["el_extra"] = (
                three["wrong"], three["missing"], three["extra"])
            if counted_as in INDIC:
                counts["letters_settled"], counts["el_letter_errors"] = letter_errors(
                    reference, written)
        if "published" in words:
            counts["pub_errors"] = version_errors(settled, words["published"])

    low, mean = confidence(hosted, versions.get("elevenlabs", []))
    text = lambda source: " ".join(words[source]) if source in words else None
    by = record["by"] if record else {}
    given_at, given_played = language_given(chain) if chain else (None, None)
    return {
        "lecture": lecture, "stop": stop["id"].rsplit("#", 1)[1], "package_version": version,
        "kind": stop["kind"], "language": stop["language"], "heard_language": heard,
        "counted_as": counted_as,
        "start": stop["start"], "end": stop["end"],
        "clip_start": stop["context"]["start"], "clip_end": stop["context"]["end"],
        "state": entry["state"], "answer": kind,
        "by_role": by.get("role"), "by_id": by.get("id"),
        "active_seconds": record.get("active_seconds") if record else None,
        "answered_at": record.get("answered_at") if record else None,
        "complete": stop_complete(entry["state"], stop, record),
        "language_missing": language_missing(stop, record),
        "language_given_at": given_at, "language_given_with_clip_played": given_played,
        "answers_given": len(chain) if chain else None,
        "active_seconds_total": (round(sum(r["active_seconds"] for r in chain), 3)
                                 if chain else None),
        "active_seconds_first": chain[0]["active_seconds"] if chain else None,
        "played_seconds": round(sum(played(r) for r in chain), 3) if chain else None,
        "listening": heard_how[0] if heard_how else None,
        "heard_in_clip_of": heard_how[1] if heard_how else None,
        "trial": trial, "trial_answer": by["id"] in TRIAL_IDS if record else None,
        "timing_in_doubt": in_doubt, "counts_in": counts_in,
        "published": text("published"), "elevenlabs": text("elevenlabs"),
        "settled": None if settled is None else " ".join(settled),
        "reached": None if settled is None else [r.as_row() for r in reached],
        "words_asked": words_asked, **counts,
        "difference": (classify(own.get("published", []), own.get("elevenlabs", []))[1]
                       if stop["kind"] == "word-disagreement" else None),
        "near_indic": distance(stop),
        "confidence_min": low, "confidence_mean": mean,
    }


def unasked_words(package: dict) -> dict[str, int]:
    """Published words inside a trustworthy span that no stop asks about, by language.

    Nobody heard them, so they count toward a lecture's total and nothing else. The same rule
    as `review_import.import_lecture`; `check_against_import` compares the two.
    """
    spans = package["trustworthy_spans"]
    unasked = dict.fromkeys(LANGUAGES, 0)
    for word in package["transcript"]["words"]:
        if word["source"] != "published" or word["stop"] is not None or word["start"] is None:
            continue
        if any(span["start"] <= word["start"] < span["end"] for span in spans):
            unasked[word["language"]] += len(tokens([word["text"]])[0])
    return unasked


def check_against_import(lecture: str, rows: list[dict], unasked: dict[str, int],
                         results: dict, summary: dict) -> None:
    """Refuse stop rows that do not add up to the import's own results for every language."""
    mine: dict[str, Counter] = {}
    agreed: dict[str, Counter] = {}
    for row in rows:
        applied = row["settled"] is not None
        language = "mixed" if applied and row["heard_language"] == "mixed" else row["language"]
        tally = mine.setdefault(language, Counter())
        tally["total"] += row["words_asked"]
        if not applied:
            continue
        tally["applied_stops"] += 1
        tally["reference_words"] += row["words_settled"]
        tally["elevenlabs"] += row["el_errors_import"] or 0
        tally["published"] += row["pub_errors"] or 0
        if row["kind"] == "agreement-sample":
            both = agreed.setdefault(language, Counter())
            both["stops"] += 1
            both["words"] += row["words_settled"]
            both["word_errors"] += max(row["el_errors_import"] or 0, row["pub_errors"] or 0)
    for language, words in unasked.items():
        if words:
            mine.setdefault(language, Counter())["total"] += words

    def figures(tally: Counter) -> tuple:
        share = (round(min(1.0, tally["reference_words"] / tally["total"]), 3)
                 if tally["total"] else 0.0)
        return (tally["applied_stops"], tally["reference_words"], share, tally["elevenlabs"],
                tally["published"])

    theirs = {}
    for entry in results["languages"]:
        errors = {source["source"]: source["errors"] for source in entry["sources"]}
        theirs[entry["language"]] = (entry["applied_stops"], entry["reference_words"],
                                     entry["checked_share"], errors["elevenlabs"],
                                     errors["published"])
    ours = {language: figures(tally) for language, tally in mine.items()}
    if ours != theirs:
        differing = sorted(language for language in set(ours) | set(theirs)
                           if ours.get(language) != theirs.get(language))
        raise ValueError(
            f"refused - {lecture}: the stop table does not add up to the import's results for "
            + ", ".join(f"{language} (table {ours.get(language)}, import {theirs.get(language)})"
                        for language in differing)
            + "; each is (stops applied, words heard, share heard, ElevenLabs errors, "
              "published errors)")
    for language, tally in summary["agreement"].items():
        both = agreed.get(language, Counter())
        if (both["stops"], both["words"], both["word_errors"]) != (
                tally["stops"], tally["words"], tally["word_errors"]):
            raise ValueError(f"refused - {lecture}: the agreed words in {language} do not add up "
                             f"to the import's ({dict(both)} against {tally})")


def lecture_rows(package: dict, accepted: dict, records: list[dict], rows: list[dict],
                 unasked: dict[str, int], trial: bool) -> list[dict]:
    """One row per language of one lecture, added up from its stop rows."""
    lecture = package["lecture"]
    if len(rows) != len(accepted["stops"]):
        raise ValueError(f"refused - {lecture['id']}: {len(rows)} stop rows for "
                         f"{len(accepted['stops'])} stops in the app's list")
    complete = bool(rows) and all(row["complete"] for row in rows)        # rule D1
    counted = {f"{lecture['id']}#{row['stop']}": row["counted_as"] for row in rows}
    roles: dict[str, Counter] = {}
    for record in records:
        if record["stop"] not in counted:
            raise ValueError(f"refused - record {record['id']} answers {record['stop']}, which "
                             f"package version {package['package']['version']} does not hold")
        roles.setdefault(counted[record["stop"]], Counter())[record["by"]["role"]] += 1

    out = []
    for language in LANGUAGES:
        stops = [row for row in rows if row["counted_as"] == language]
        if not stops and not unasked[language]:
            continue
        settled = [row for row in stops if row["settled"] is not None]
        lecturer = [row for row in settled if row["counts_in"] == "lecturer"]
        elsewhere = [row for row in settled if row["counts_in"] == "not-lecturer"]
        silent = [row for row in settled if row["counts_in"] == "not-played"]
        sent = [row for row in settled if row["counts_in"] == "sent-back"]
        doubted = [row for row in stops if row["timing_in_doubt"]]
        owner = [row for row in lecturer if row["trial_answer"]]
        agreed = [row for row in lecturer if row["kind"] == "agreement-sample"]
        total = lambda chosen, field: sum(row[field] or 0 for row in chosen)
        words_total = total(stops, "words_asked") + unasked[language]
        words_heard = total(settled, "words_settled")
        # ElevenLabs is compared only where the package holds its version of the stop.
        compared = [row for row in lecturer if row["el_errors"] is not None]
        el_words = total(compared, "words_settled")
        el_rate = rate(total(lecturer, "el_errors"), el_words)
        forgiven = lambda kind: sum(piece["errors"] for row in lecturer
                                    for piece in row["forgiven"] or [] if piece["kind"] == kind)
        charged = lambda label: sum(piece["errors"] for row in lecturer
                                    for piece in row["charged"] or [] if piece["label"] == label)
        out.append({
            "lecture": lecture["id"], "title": lecture["title"],
            "minutes": round(lecture["duration_seconds"] / 60, 1), "language": language,
            "stops_total": len(stops),
            "stops_done": sum(1 for row in stops if row["state"] in DONE),
            "complete": complete,
            "stops_missing_language": sum(1 for row in stops if row["language_missing"]),
            "words_total": words_total, "words_unasked": unasked[language],
            "words_heard": words_heard,
            "share_heard": round(min(1.0, words_heard / words_total), 3) if words_total else 0.0,
            "el_errors": total(settled, "el_errors"),
            "el_errors_import": total(settled, "el_errors_import"),
            "el_errors_strict": total(settled, "el_errors_strict"),
            "el_wrong": total(settled, "el_wrong"),
            "el_missing": total(settled, "el_missing"), "el_extra": total(settled, "el_extra"),
            "pub_errors": total(settled, "pub_errors"),
            "not_lecturer_stops": len(elsewhere),
            "not_lecturer_el_errors": total(elsewhere, "el_errors"),
            "timing_in_doubt_stops": len(doubted),
            "timing_in_doubt_answered": sum(1 for row in doubted if row["state"] in DONE),
            "timing_in_doubt_words": total(doubted, "words_settled"),
            "timing_in_doubt_el_errors": total(doubted, "el_errors"),
            "not_played_stops": len(silent), "not_played_words": total(silent, "words_settled"),
            "not_played_el_errors": total(silent, "el_errors"),
            "sent_back_stops": len(sent), "sent_back_words": total(sent, "words_settled"),
            "sent_back_el_errors": total(sent, "el_errors"),
            "neighbouring_clip_stops": sum(1 for row in lecturer
                                           if row["listening"] == "neighbouring-clip"),
            "lecturer_stops": len(lecturer),
            "lecturer_words": total(lecturer, "words_settled"),
            "lecturer_el_words": el_words,
            "lecturer_el_errors": total(lecturer, "el_errors"),
            "lecturer_el_errors_import": total(lecturer, "el_errors_import"),
            "lecturer_el_errors_strict": total(lecturer, "el_errors_strict"),
            "lecturer_el_forgiven": total(lecturer, "el_errors_forgiven"),
            **{f"lecturer_el_forgiven_{kind}": forgiven(kind) for kind in KINDS},
            **{f"lecturer_el_charged_{label}": charged(label) for label in LABELS},
            "lecturer_awaiting_stops": sum(1 for row in lecturer if row["el_errors_awaiting"]),
            "lecturer_awaiting_errors": total(lecturer, "el_errors_awaiting"),
            # Distinct pairs: they do not add up across lectures.
            "lecturer_awaiting_pairs": len(awaiting_pairs(lecturer)),
            "lecturer_el_wrong": total(lecturer, "el_wrong"),
            "lecturer_el_missing": total(lecturer, "el_missing"),
            "lecturer_el_extra": total(lecturer, "el_extra"),
            "lecturer_pub_errors": total(lecturer, "pub_errors"),
            "lecturer_el_error_rate": round(el_rate, 4)
            if el_rate is not None and el_words >= MIN_WORDS else None,
            "stops_done_owner_trial": sum(1 for row in stops if row["trial_answer"]),
            "lecturer_words_owner_trial": total(owner, "words_settled"),
            "lecturer_el_errors_owner_trial": total(owner, "el_errors"),
            "agreed_stops": len(agreed), "agreed_words": total(agreed, "words_settled"),
            "agreed_words_both_wrong": sum(max(row["el_errors"] or 0, row["pub_errors"] or 0)
                                           for row in agreed),
            "records_by_role": dict(sorted(roles.get(language, Counter()).items())),
            "trial": trial,
        })
    return out


LANGUAGE_SUMS = ("stops_total", "stops_done", "stops_missing_language", "words_total",
                 "words_heard", "el_errors", "el_errors_import", "el_errors_strict", "pub_errors",
                 "not_lecturer_stops", "not_lecturer_el_errors", "timing_in_doubt_stops",
                 "timing_in_doubt_answered", "timing_in_doubt_words", "timing_in_doubt_el_errors",
                 "not_played_stops", "not_played_words", "not_played_el_errors",
                 "sent_back_stops", "sent_back_words", "sent_back_el_errors",
                 "neighbouring_clip_stops", "lecturer_stops", "lecturer_words",
                 "lecturer_el_words", "lecturer_el_errors", "lecturer_el_errors_import",
                 "lecturer_el_errors_strict", "lecturer_el_forgiven",
                 *(f"lecturer_el_forgiven_{kind}" for kind in KINDS),
                 *(f"lecturer_el_charged_{label}" for label in LABELS),
                 "lecturer_awaiting_stops", "lecturer_awaiting_errors", "lecturer_el_wrong",
                 "lecturer_el_missing", "lecturer_el_extra", "lecturer_words_owner_trial",
                 "lecturer_el_errors_owner_trial")


def language_table(export: str, lectures: list[dict], stops: list[dict]) -> dict:
    """Counts per language over every lecture, and the reason there is no figure yet. The
    distinct pairs awaiting review are counted from the stops, since they do not add up."""
    entries = []
    for language in LANGUAGES:
        rows = [row for row in lectures if row["language"] == language]
        if not rows:
            continue
        lecturer = [row for row in stops if row["counted_as"] == language
                    and row["counts_in"] == "lecturer"]
        entries.append({"language": language, "lectures": len(rows),
                        "lectures_complete": sum(1 for row in rows if row["complete"]),
                        **{field: sum(row[field] for row in rows) for field in LANGUAGE_SUMS},
                        "lecturer_awaiting_pairs": len(awaiting_pairs(lecturer)),
                        "figure": None, "reason": "estimator not built"})
    return {"schema": FORMAT, "export": export, "languages": entries}


def _clean(text: str) -> str:
    """A cell of the pairs file: one line, no tab."""
    return " ".join(str(text).split())


def stop_example(stop: dict, row: dict) -> str:
    """A stop's two texts in their sentences, the stop's own words in brackets: the checked text
    with the published version's words around it, and ElevenLabs's with its own."""
    versions = {version["source"]: version for version in stop["versions"]}
    around = versions.get("published") or versions.get("elevenlabs") or {}
    theirs = versions.get("elevenlabs", {})
    sentence = lambda version, words: " ".join(
        [*version.get("before", []), f"[{words}]", *version.get("after", [])])
    return _clean(f"{row['lecture']} #{row['stop']}: checked: "
                  f"{sentence(around, row['settled'])} | ElevenLabs: "
                  f"{sentence(theirs, row['elevenlabs'] or '')}")


def awaiting_table(found: list[tuple[dict, dict, str]]) -> list[dict]:
    """The pairs awaiting review, one row a distinct pair, most errors first. `found` holds
    (stop row, charged piece, the stop's example) for each piece awaiting review at a stop behind
    a figure."""
    pairs: dict[tuple[str, str], dict] = {}
    for row, piece, example in found:
        entry = pairs.setdefault((piece["settled"], piece["elevenlabs"]), {
            "settled": piece["settled"], "elevenlabs": piece["elevenlabs"], "errors": 0,
            "times": 0, "labels": Counter(), "english": Counter(), "languages": Counter(),
            "stops": {}, "example": example})
        entry["errors"] += piece["errors"]
        entry["times"] += 1
        entry["labels"][piece["label"]] += 1
        if piece["english"]:
            entry["english"][piece["english"]] += 1
        entry["languages"][row["counted_as"]] += piece["errors"]
        # A dict as an ordered set: a pair twice in one stop names that stop once.
        entry["stops"].setdefault(row["lecture"], {})[row["stop"]] = None
    out = []
    for entry in pairs.values():
        skeleton = verse_skeleton(entry["settled"])
        out.append({
            "settled": entry["settled"], "elevenlabs": entry["elevenlabs"],
            "errors": entry["errors"], "times": entry["times"],
            "label": entry["labels"].most_common(1)[0][0],
            "verse_finder": (f"same: {skeleton}" if skeleton == verse_skeleton(entry["elevenlabs"])
                             else f"different: {skeleton} / {verse_skeleton(entry['elevenlabs'])}"),
            "english": ", ".join(entry["english"]),
            "languages": ", ".join(f"{language} {n}" for language, n in
                                   entry["languages"].most_common()),
            "lectures": len(entry["stops"]),
            "stops": "; ".join(f"{lecture} " + " ".join(f"#{serial}" for serial in serials)
                               for lecture, serials in entry["stops"].items()),
            "example": entry["example"]})
    return sorted(out, key=lambda pair: (-pair["errors"], -pair["times"], pair["settled"],
                                         pair["elevenlabs"]))


def build(export: Path, packages: Path = PACKAGES, *, revision: str, dirty: bool = False,
          source: str | None = None, timing_in_doubt: Path | None = None,
          hosted: Path | None = None, unknown_as_heard: bool = False,
          sent_back: Path | None = None, word_list: WordList = EMPTY,
          english: EnglishWords | None = None, now: str | None = None) -> dict:
    """The four tables for one export folder, in memory. Nothing is written.

    `timing_in_doubt` is the list of stops whose clip cannot be trusted, `hosted` the folder of
    ElevenLabs's own files, `sent_back` the list of "both fine" stops going back to their
    reviewer and `word_list` the accepted spellings (`eval_forgiven.read_word_list`); without
    them no stop is flagged, no confidence is given, none is sent back and no word is listed,
    and the manifest says so. `english` is the English word list the labels name
    (`eval_forgiven.read_english_words`): without it an export with ElevenLabs's words at an
    answered stop is refused.
    """
    accepted_paths = sorted(export.glob("*.accepted.json"))
    if not accepted_paths:
        raise ValueError(f"refused - {export} holds no accepted list; it is not an export folder")
    listed = read_timing_list(timing_in_doubt) if timing_in_doubt else {}
    going_back = read_sent_back(sent_back) if sent_back else {}
    inputs = {"answers": {}, "accepted": {}, "packages": {},
              "timing_in_doubt": {"file": timing_in_doubt.name, "sha256": sha256(timing_in_doubt)}
              if timing_in_doubt else None,
              "elevenlabs": {} if hosted else None,
              "sent_back": {"file": sent_back.name, "sha256": sha256(sent_back)}
              if sent_back else None,
              "word_list": word_list.manifest(),
              "english_words": english.manifest() if english else None}
    stops, lectures, found_awaiting = [], [], []
    doubt = Counter(listed=sum(len(serials) for serials in listed.values()))
    back = Counter(listed=sum(len(serials) for serials in going_back.values()))
    found = Counter()
    trial = is_trial(source)
    for accepted_path in accepted_paths:
        lecture = accepted_path.name.removesuffix(".accepted.json")
        answers_path = accepted_path.with_name(f"{lecture}.jsonl")
        if not answers_path.exists():
            raise ValueError(f"refused - {accepted_path.name} has no answers file beside it")
        accepted = json.loads(accepted_path.read_text(encoding="utf-8"))
        version = accepted["package"]["version"]
        package_path = packages / lecture / f"v{version}.json"
        earlier = [packages / lecture / f"v{n}.json" for n in range(1, version)]
        missing = [str(path) for path in [*earlier, package_path] if not path.exists()]
        if missing:
            raise ValueError(f"refused - {lecture}: package file not found: {', '.join(missing)}")
        package = json.loads(package_path.read_text(encoding="utf-8"))
        inputs["answers"][lecture] = sha256(answers_path)
        inputs["accepted"][lecture] = sha256(accepted_path)
        for path in [*earlier, package_path]:
            inputs["packages"][f"{lecture}/{path.name}"] = sha256(path)

        records = read_items(answers_path) if answers_path.read_bytes().strip() else []
        results = summary = None
        if records:     # the import checks the pair; without answers there is nothing to check
            results, summary = import_lecture(answers_path, accepted_path, package_path,
                                              revision=revision, earlier=earlier, source=source,
                                              now=now)

        by_stop = {stop["id"]: stop for stop in package["stops"]}
        entries = {entry["stop"]: entry for entry in accepted["stops"]}
        if set(entries) != set(by_stop):
            raise ValueError(f"refused - {lecture}: the accepted list and package version "
                             f"{version} do not hold the same stops")
        in_doubt = set()
        for serial, listed_version in listed.get(lecture, {}).items():
            if listed_version != f"v{version}" or f"{lecture}#{serial}" not in by_stop:
                raise ValueError(
                    f"refused - the timing-in-doubt list names stop {serial} of {lecture} "
                    f"{listed_version}, and this export answers version v{version}"
                    + ("" if listed_version != f"v{version}" else ", which has no such stop")
                    + "; make the list again from the packages this export was given on")
            in_doubt.add(f"{lecture}#{serial}")
        sent: set[str] = set()
        for serial, (listed_version, record_id) in going_back.get(lecture, {}).items():
            stop_id = f"{lecture}#{serial}"
            if listed_version != f"v{version}" or stop_id not in by_stop:
                raise ValueError(
                    f"refused - the list of stops sent back names stop {serial} of {lecture} "
                    f"{listed_version}, and this export answers version v{version}"
                    + ("" if listed_version != f"v{version}" else ", which has no such stop"))
            back["in_this_export"] += 1
            if entries[stop_id]["record"] != record_id:
                back["answered_again"] += 1          # a newer answer counts: the stop is back
                continue
            answer = next((r for r in records if r["id"] == record_id), {}).get("answer", {})
            if answer.get("kind") != "both-right":
                raise ValueError(f"refused - the list of stops sent back names stop {serial} of "
                                 f"{lecture}, whose answer is {answer.get('kind')!r}, not "
                                 "\"both are right\"")
            sent.add(stop_id)

        index = None
        if hosted:
            hosted_path = hosted / f"{lecture}.json"
            if not hosted_path.exists():
                raise ValueError(f"refused - {lecture}: no ElevenLabs file at {hosted_path}")
            inputs["elevenlabs"][lecture] = sha256(hosted_path)
            index = hosted_index(hosted_path)

        by_id = {record["id"]: record for record in records}
        before = answered_before(records)
        distance = indic_index(package["transcript"]["words"])
        # The import's own rule for which stops settle text, so both count the same words.
        settled = {stop_id: by_id[entry["record"]] for stop_id, entry in entries.items()
                   if entry["record"]
                   and by_id[entry["record"]].get("answer", {}).get("kind") in APPLIED}
        reached = reached_words(package, settled)
        rows = []
        for stop in package["stops"]:
            entry = entries[stop["id"]]
            record = by_id[entry["record"]] if entry["record"] else None
            chain = chain_of(record, by_id) if record else None
            heard_how = listening(stop, chain, before, by_stop) if record else None
            rows.append(stop_row(stop, entry, record, lecture=lecture, version=version,
                                 trial=trial, in_doubt=stop["id"] in in_doubt, distance=distance,
                                 hosted=index, unknown_as_heard=unknown_as_heard, chain=chain,
                                 heard_how=heard_how, reached=reached.get(stop["id"]),
                                 sent_back=stop["id"] in sent, word_list=word_list,
                                 english=english))
            if any(v["source"] == "elevenlabs" and v["words"] for v in stop["versions"]):
                found["stops_with_elevenlabs_words"] += 1
                found["stops_every_word_found"] += rows[-1]["confidence_min"] is not None
            row = rows[-1]
            if row["counts_in"] == "lecturer" and row["el_errors_awaiting"]:
                example = stop_example(stop, row)
                found_awaiting += [(row, piece, example) for piece in row["charged"]
                                   if piece["awaiting"]]
        unasked = unasked_words(package)
        if results:
            check_against_import(lecture, rows, unasked, results, summary)
        doubt["in_this_export"] += len(in_doubt)
        doubt["answered"] += sum(1 for row in rows
                                 if row["timing_in_doubt"] and row["state"] in DONE)
        stops += rows
        lectures += lecture_rows(package, accepted, records, rows, unasked, trial)

    languages = language_table(export.name, lectures, stops)
    awaiting = awaiting_table(found_awaiting)
    manifest = {
        "schema": FORMAT, "export": export.name, "source": source, "trial": trial,
        "built_at": now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rules": {"unknown_stops_counted_as_heard": unknown_as_heard,
                  "trial_ids": list(TRIAL_IDS), "trial_ids_confirmed": TRIAL_IDS_CONFIRMED,
                  "minimum_words_for_a_rate": MIN_WORDS,
                  "complete": "review format rule D1 (answers 1.2)",
                  "not_played_kept_out": True,
                  "neighbouring_clip_must_play_to": "the stop's end",
                  "strict_first": "plan section 2s, Mukul, 9 December 2026, evening, for the "
                                  "review figures only: every difference left after the "
                                  "scorer's normalisation is charged (el_errors_strict); the "
                                  "word list forgives at every stop and a window at a 'both fine' "
                                  "stop; nothing else is forgiven; the bake-off scorer is not "
                                  "changed; rule 7's stops sent back sit out",
                  "scorer_allowance": False,
                  "forgiven_kinds": list(KINDS),
                  "window": "a word in one text only that the other text wrote identically, "
                            "after the scorer's normalisation, in the 3 words either side of a "
                            "'both fine' stop more often than this text did there; no near "
                            "matches; none at a stop sent back",
                  "word_list": "each entry accepted by a person with who, when and evidence; "
                               "the verse finder must see its spellings as the same; an "
                               "ordinary English word gives a warning (inputs.word_list."
                               "warnings); no condition on how many lectures hold the word",
                  "labels": list(LABELS),
                  "awaiting_review": "a charged pair with words on both sides, labelled "
                                     "spelling, joined or english, that the verse finder sees "
                                     "as the same: the word list could take it"},
        "inputs": inputs,
        "code": {"revision": revision, "dirty": dirty,
                 "files": {name: code_sha256(REPO / name) for name in CODE_FILES}},
        "rows": {"stops": len(stops), "lectures": len(lectures),
                 "languages": len(languages["languages"])},
        "counters_disagree": sum(
            1 for row in stops if row["el_errors_strict"] is not None
            and row["el_wrong"] + row["el_missing"] + row["el_extra"] != row["el_errors_strict"]),
        "timing_in_doubt": {key: doubt[key] for key in ("listed", "in_this_export", "answered")},
        "sent_back": {key: back[key] for key in ("listed", "in_this_export", "answered_again")},
        "forgiven": {kind: sum(piece["errors"] for row in stops for piece in row["forgiven"] or []
                               if piece["kind"] == kind) for kind in KINDS},
        "charged": {label: sum(piece["errors"] for row in stops for piece in row["charged"] or []
                               if piece["label"] == label) for label in LABELS},
        "awaiting_review": {"errors": sum(pair["errors"] for pair in awaiting),
                            "pairs": len(awaiting)},
        "listening": {how: sum(1 for row in stops if row["listening"] == how)
                      for how in ("own-clip", "neighbouring-clip", "not-played")},
        "confidence": {key: found[key] for key in ("stops_with_elevenlabs_words",
                                                   "stops_every_word_found")},
    }
    return {"stops": stops, "lectures": lectures, "languages": languages, "manifest": manifest,
            "awaiting": awaiting}


def serialise(tables: dict) -> dict[str, bytes]:
    """The five files as bytes, by file name."""
    lines = lambda rows: "".join(json.dumps(row, ensure_ascii=False) + "\n"
                                 for row in rows).encode("utf-8")
    whole = lambda item: (json.dumps(item, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    pairs = "".join("\t".join(_clean(row[column]) for column in AWAITING_COLUMNS) + "\n"
                    for row in tables["awaiting"])
    return {"stops.jsonl": lines(tables["stops"]), "lectures.jsonl": lines(tables["lectures"]),
            "languages.json": whole(tables["languages"]), "manifest.json": whole(tables["manifest"]),
            AWAITING_FILE: ("\t".join(AWAITING_COLUMNS) + "\n" + pairs).encode("utf-8")}


def made_from(manifest: dict) -> dict:
    """What decides a set of tables: the export, the rules, every input and the code."""
    return {"export": manifest.get("export"), "source": manifest.get("source"),
            "rules": manifest.get("rules"), "inputs": manifest.get("inputs"),
            "code": manifest.get("code", {}).get("files")}


def write(tables: dict, target: Path, replace: bool = False) -> None:
    """Write the four files, refusing to put them over tables made from anything else."""
    files = serialise(tables)
    if target.exists() and any(target.iterdir()) and not replace:
        try:
            before = made_from(json.loads((target / "manifest.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            raise ValueError(f"refused - {target} holds files and no readable manifest; give "
                             "--replace to write over them") from None
        after = made_from(tables["manifest"])
        changed = [key for key in after if before[key] != after[key]]
        if changed:
            raise ValueError(f"refused - {target} holds tables made differently (what differs: "
                             f"{', '.join(changed)}); give --replace to write over them")
    target.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (target / name).write_bytes(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", nargs="?", help="a local export folder; default is the newest "
                        "under data/reference/review/exports/")
    parser.add_argument("--source", help="the gs:// address the export was copied from. Without "
                        "it the export's origin is unknown and it is treated as a trial")
    parser.add_argument("--timing-in-doubt", type=Path, default=TIMING_IN_DOUBT,
                        help="the list of stops whose clip cannot be trusted")
    parser.add_argument("--sent-back", type=Path, default=SENT_BACK,
                        help="the list of \"both fine\" stops sent back to their reviewer")
    parser.add_argument("--word-list", type=Path, default=WORD_LIST,
                        help="the accepted spellings, forgiven at every stop")
    parser.add_argument("--english-words", type=Path, default=ENGLISH_WORDS,
                        help="the record of the English word list the labels name")
    parser.add_argument("--count-unknown-as-heard", action="store_true",
                        help="count a stop labelled unknown under the language its reviewer named")
    parser.add_argument("--replace", action="store_true",
                        help="write over tables made from other inputs, rules or code")
    args = parser.parse_args(argv)
    folders = sorted(path for path in EXPORTS.glob("*") if path.is_dir())
    export = Path(args.export) if args.export else (folders[-1] if folders else None)
    if export is None or not export.is_dir():
        print("no export folder found; fetch one with scripts.review_import first", file=sys.stderr)
        return 2
    for needed, what in ((args.timing_in_doubt, "the timing-in-doubt list"),
                         (HOSTED, "the folder of ElevenLabs's files"),
                         (args.sent_back, "the list of stops sent back"),
                         (args.word_list, "the word list"),
                         (args.english_words, "the English word list")):
        if not needed.exists():
            print(f"refused - {what} is not at {needed}", file=sys.stderr)
            return 2
    target = EVAL / export.name
    try:
        english = read_english_words(args.english_words)
        tables = build(export, revision=git("rev-parse", "HEAD"),
                       dirty=bool(git("status", "--porcelain", "--", *CODE_FILES)),
                       source=args.source, timing_in_doubt=args.timing_in_doubt, hosted=HOSTED,
                       unknown_as_heard=args.count_unknown_as_heard, sent_back=args.sent_back,
                       word_list=read_word_list(args.word_list, english=english),
                       english=english)
        write(tables, target, replace=args.replace)
    except ValueError as refusal:
        print(refusal, file=sys.stderr)
        return 2

    manifest, stops = tables["manifest"], tables["stops"]
    print(f"export {export.name}{' (TRIAL)' if manifest['trial'] else ''}: "
          f"{len(stops)} stops, {len(tables['lectures'])} lecture rows, "
          f"{len(tables['languages']['languages'])} languages")
    if manifest["code"]["dirty"]:
        print("note: the code has uncommitted changes; the manifest holds each file's hash")
    print(f"unknown stops counted under the language heard: "
          f"{'yes' if args.count_unknown_as_heard else 'no'}")
    print(f"stops where the two strict counters disagree: {manifest['counters_disagree']}")
    doubt = manifest["timing_in_doubt"]
    print(f"timing in doubt: {doubt['in_this_export']} stops of this export "
          f"({doubt['answered']} answered), outside the lecturer's figures")
    heard = manifest["listening"]
    print(f"listening: {heard['own-clip']} answers that count played their own clip; "
          f"{heard['neighbouring-clip']} were heard in the clip answered just before (counted, "
          f"marked); {heard['not-played']} have no record of being played (kept out, to go back "
          "to the same reviewer)")
    back, words = manifest["sent_back"], manifest["inputs"]["word_list"]
    print(f"sent back: {back['in_this_export']} stops of this export listed, "
          f"{back['answered_again']} answered again since; the rest outside the figures")
    print("strict first: no scorer allowance; forgiven, every stop: "
          + ", ".join(f"{kind} {n}" for kind, n in manifest["forgiven"].items())
          + f"; word list version {words['version']} ({words['entries']} entries)")
    for warning in words["warnings"]:
        print(f"WARNING, word list: {warning}")
    print("charged, every stop, by label: " + ", ".join(f"{label} {n}" for label, n in
                                                         manifest["charged"].items()))
    english = manifest["inputs"]["english_words"]
    awaiting = manifest["awaiting_review"]
    print(f"awaiting review, at the stops behind the figures: {awaiting['errors']} errors in "
          f"{awaiting['pairs']} distinct pairs, listed in {AWAITING_FILE}; English list "
          f"{english['file']} ({english['words']:,} words, {english['source']})")
    lectures = {row["lecture"]: row["complete"] for row in tables["lectures"]}
    print(f"lectures complete (rule D1): {sum(lectures.values())} of {len(lectures)}; stops "
          f"labelled unknown answered without a language: "
          f"{sum(1 for row in stops if row['language_missing'])}")
    held = manifest["confidence"]
    print(f"ElevenLabs's confidence found for {held['stops_every_word_found']} of "
          f"{held['stops_with_elevenlabs_words']} stops where it has words")
    print("per language, counts only (no pooled figure: the estimator is not built):")
    for entry in tables["languages"]["languages"]:
        print(f"  {entry['language']:8} {entry['lectures']:2} lectures, "
              f"{entry['words_heard']:6} words heard of {entry['words_total']:6}; lecturer's "
              f"{entry['lecturer_words']:6} words, {entry['lecturer_el_errors']:5} ElevenLabs "
              f"errors, {entry['lecturer_awaiting_errors']:5} of them awaiting review in "
              f"{entry['lecturer_awaiting_pairs']:4} pairs; not the lecturer "
              f"{entry['not_lecturer_stops']:4} stops")
    print(f"written to {target.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
