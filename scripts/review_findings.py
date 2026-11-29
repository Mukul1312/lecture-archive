"""What reviewers' answers say about the two versions, stop by stop.

    .venv/Scripts/python.exe -m scripts.review_findings data/reference/review/exports/<export>

The published transcript is deliberately edited (Mukul, 30 October 2026): where the lecturer's
English grammar was irregular, the editor tidied it. So most word disagreements are an editor's
grammar against the spoken grammar, and a reviewer choosing what was said corrects nothing. This
sorts every answered word disagreement by what actually differs, so the few that matter - words
with meaning lost or misheard - can be read one by one:

- *grammar*: only function words (articles, prepositions, pronouns, auxiliaries, discourse words
  such as "so" and "just") or the inflection of the same word ("forgot", "forget") differ;
- *disfluency*: the spoken version holds a false start or a repeated word ("I, I", "cau--");
- *content*: a word with meaning differs, was left out, or was added.

These classes are a reading aid, not a measurement of correctness: "their" heard as "there" is
"grammar" here, yet it is a mishearing. The lists are printed so that a person can read them.
Answers from the review app's dev project are trials and are reported as such; nothing here
changes a transcript.
"""

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

from scripts.review_contract import read_items
from scripts.review_package import OUT
from scripts.transcript_accuracy import expand_contractions, fold

FUNCTION = frozenset("""
    a an the and or but so if then than as of to in on at by for from with into onto upon about
    over under through after before up down out off i me my mine myself we us our you your
    yourself he him his she her it its they them their this that these those there here who which
    what is am are was were be been being have has had do does did will would shall should can
    could may might must just also only very much really now well yes yeah oh huh okay ok all one
    thing things such some any though although because while since still even too again
    anyhow anyway else
""".split())
IRREGULAR = {"forgot": "forget", "became": "become", "felt": "feel", "found": "find",
             "spoke": "speak", "got": "get", "took": "take", "came": "come", "told": "tell",
             "said": "say", "went": "go", "gave": "give", "thought": "think", "ran": "run",
             "knew": "know", "met": "meet", "made": "make", "brought": "bring", "kept": "keep",
             "left": "leave", "lands": "land"}


def stem(token: str) -> str:
    """A crude English stem, enough to see that two words are one word inflected."""
    token = IRREGULAR.get(token, token)
    for suffix, keep in (("ings", 4), ("ing", 5), ("ies", 4), ("es", 4), ("ed", 4)):
        if token.endswith(suffix) and len(token) > keep:
            return token[:-len(suffix)] + ("y" if suffix == "ies" else "")
    if token.endswith("s") and not token.endswith("ss") and len(token) > 3:
        return token[:-1]
    return token


def _tokens(words: list[str]) -> list[str]:
    """Folded tokens, with contractions written out the scorer's way (\"it's\" is \"it is\")."""
    return fold(expand_contractions(" ".join(words)))


def _disfluent(words: list[str]) -> bool:
    if any(w.rstrip(",.;:!?\"'").endswith("-") for w in words):
        return True
    tokens = _tokens(words)
    return any(a == b or (len(a) >= 3 and b.startswith(a) and a != b)
               for a, b in zip(tokens, tokens[1:]))


def classify(published: list[str], heard: list[str]) -> tuple[str, str]:
    """(direction, nature) of the difference from the published words to the heard ones."""
    direction = "added" if not heard else "removed" if not published else "replaced"
    if _disfluent(heard):
        return direction, "disfluency"
    content = lambda words: sorted(stem(t) for t in _tokens(words) if t not in FUNCTION)
    return direction, "grammar" if content(published) == content(heard) else "content"


def findings(package: dict, records: list[dict], accepted: dict) -> dict:
    by_id = {r["id"]: r for r in records}
    stops = {s["id"]: s for s in package["stops"]}
    counted = [(stops[e["stop"]], by_id[e["record"]]) for e in accepted["stops"] if e["record"]]
    sorted_ = Counter()
    lists: dict[str, list] = {}
    for stop, record in counted:
        if stop["kind"] != "word-disagreement":
            continue
        answer = record["answer"]
        outcome = (answer.get("chosen_source") or answer["kind"])
        versions = {v["source"]: [w["text"] for w in v["words"]] for v in stop["versions"]}
        direction, nature = classify(versions["published"], versions["elevenlabs"])
        sorted_[(outcome, direction, nature)] += 1
        if nature == "content" or outcome != "elevenlabs":
            lists.setdefault(f"{outcome} / {nature} / {direction}", []).append(
                (stop["id"].rsplit("#", 1)[1], " ".join(versions["published"]) or "-",
                 " ".join(versions["elevenlabs"]) or "-", answer.get("typed_text")))
    answers = [r for r in records if r["record"] == "answer"]
    replaced = {r["supersedes"]: r for r in answers if r["supersedes"]}
    changes = Counter()
    for old_id, new in replaced.items():
        old = by_id[old_id]["answer"]
        changes[(old.get("chosen_source") or old["kind"],
                 new["answer"].get("chosen_source") or new["answer"]["kind"])] += 1
    seconds = {}
    for stop, record in counted:
        seconds.setdefault(stop["kind"], []).append(record["active_seconds"])
    return {
        "trial": any(r["by"]["id"] == "mukul" for r in records),
        "kinds": Counter(stop["kind"] for stop, _ in counted),
        "answers": Counter((r["answer"].get("chosen_source") or r["answer"]["kind"])
                           for _, r in counted),
        "sorted": sorted_, "lists": lists, "changes": changes,
        "languages": Counter((stop["language"], r.get("spoken_language"))
                             for stop, r in counted if "spoken_language" in r),
        "unlabelled_left": [stop["id"].rsplit("#", 1)[1] for stop, r in counted
                            if stop["language"] == "unknown" and "spoken_language" not in r],
        "seconds": {k: (round(statistics.median(v), 1), len(v)) for k, v in seconds.items()},
        "active_minutes": round(sum(r["active_seconds"] for r in answers) / 60, 1),
        "clips_played": sum(1 for r in answers if r.get("clip_played_seconds", 0) > 0),
        "records": len(records), "answer_records": len(answers),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", type=Path, help="a local copy of an export folder")
    args = parser.parse_args(argv)
    for accepted_path in sorted(args.export.glob("*.accepted.json")):
        lecture = accepted_path.name.removesuffix(".accepted.json")
        records = read_items(args.export / f"{lecture}.jsonl")
        if not records:
            continue
        accepted = json.loads(accepted_path.read_text(encoding="utf-8"))
        package = json.loads((OUT / lecture / f"v{accepted['package']['version']}.json")
                             .read_text(encoding="utf-8"))
        f = findings(package, records, accepted)
        print(f"# {lecture}{'  (TRIAL)' if f['trial'] else ''}\n")
        print(f"{f['records']} records, {f['answer_records']} answers; stops by kind "
              f"{dict(f['kinds'])}; answers that count {dict(f['answers'])}")
        print(f"active {f['active_minutes']} min; clips played on {f['clips_played']} of "
              f"{f['answer_records']} answers; median seconds per stop "
              f"{ {k: v[0] for k, v in f['seconds'].items()} }\n")
        print("word disagreements, by answer and by what differs:")
        for (outcome, direction, nature), n in sorted(f["sorted"].items(), key=lambda kv: -kv[1]):
            print(f"  {n:4}  {outcome:11} {nature:11} {direction}")
        print(f"\nanswers changed: {dict(f['changes'])}")
        print(f"language corrections: {dict(f['languages'])}; 'unknown' left alone: "
              f"{f['unlabelled_left']}\n")
        for name, rows in sorted(f["lists"].items()):
            print(f"## {name} ({len(rows)})")
            for stop, published, heard, typed in rows:
                print(f"  #{stop}  published: {published}\n         heard:     {heard}"
                      + (f"\n         typed:     {typed}" if typed else ""))
            print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
