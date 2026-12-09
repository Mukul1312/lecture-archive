"""The Speech Data Explorer's manifest: one row per answered stop, from the results tables.

    .venv/Scripts/python.exe -m scripts.eval_export_sde                  # the newest tables
    .venv/Scripts/python.exe -m scripts.eval_export_sde data/reference/review/eval/<export>

It reads `stops.jsonl` from a folder `scripts.eval_tables` wrote and each lecture's `clips.json`
from `scripts.eval_clips`, and writes `sde/` inside the tables folder (git-ignored):

- `manifest.json`: one JSON line per stop with a reference text, for NVIDIA's Speech Data
  Explorer (`third_party/speech_data_explorer/`, started by `scripts.eval_sde`).
- `no-reference.json`: the stops whose settled text has no words, in the same shape. The explorer
  needs a reference on every row, so these cannot sit in the first file: the reviewer said the
  words are another person's (`not-lecturer`), or that the lecturer said none of the words written
  there (`no-words-settled`), which makes every ElevenLabs word there an invented one.
- `made_from.json`: the hashes of every input and of the code, and the counts printed.

Nothing is counted here. Every count is the tables'.

**The explorer's own error count is our strict count.** It counts the edit distance between
`text` and `pred_text` split on spaces (`data_explorer.py`, line 1122). So `text` holds the settled
text and `pred_text` ElevenLabs's, each as the folded tokens the tables counted, joined by one
space: split, they give back those tokens, and its count equals `strict_wrong + strict_missing +
strict_extra`, the cheapest alignment with nothing forgiven. `our_errors` is the count the
evaluation uses: in tables 0.5, strict first, the strict count (`our_errors_strict`) less the
word list and identical words just outside a "both fine" stop (`our_errors_forgiven`, each piece
in `forgiven` as `kind: settled / elevenlabs (errors)`). Every charged error is in `charged`
under the sorter's label, and `our_errors_awaiting` is the part a person could still accept into
the word list. `our_errors_import` is the import's count, with the bake-off scorer's allowance.
Its WER and CER columns are the strict count before the word list and windows; say so wherever
its screen is shown.

`pred_text_published` is the published text, folded. Where the published text has no words at a
stop (a single-version stop) it is empty, so the explorer counts every word there as missing from
the published text, while the tables count no published error there. `published_present` says
which rows those are.

`language` is the language the stop counts under (`counted_as`); `package_language` is the
package's label, `unknown` where only ElevenLabs had words. No row carries a reviewer's id: the
tables hold `by_id`, and it stays there.

**Refusals.** A lecture with no `clips.json`; a clip whose file is missing, whose window is not the
stop's, whose package version is not the stop's, or whose length is not its window's within
`scripts.eval_clips.LENGTH_TOLERANCE`. A run whose inputs or code differ from what `sde/` was made
from is refused unless given `--replace`.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

import soundfile

from scripts.eval_clips import CLIPS, LENGTH_TOLERANCE
from scripts.eval_forgiven import describe as pieces
from scripts.eval_tables import EVAL, code_sha256
from scripts.review_import import tokens
from scripts.review_package import REPO

FORMAT = "eval-sde/0.1"
CODE_FILES = ("scripts/eval_export_sde.py", "scripts/review_import.py",
              "scripts/transcript_accuracy.py")
WINDOW_TOLERANCE = 0.001        # seconds: a clip's window as written against the stop's


def folded(text: str | None) -> str:
    """Folded tokens joined by one space: what the explorer splits back into the same tokens."""
    return " ".join(tokens([text])[0]) if text else ""


def tape_time(seconds: float) -> str:
    """`H:MM:SS.s`, so that sorting the column as text sorts it by time."""
    tenths = int(round(seconds * 10))
    hours, rest = divmod(tenths, 36000)
    minutes, rest = divmod(rest, 600)
    return f"{hours}:{minutes:02d}:{rest // 10:02d}.{rest % 10}"


def read_clips(clips: Path, lecture: str) -> dict:
    path = clips / lecture / "clips.json"
    if not path.is_file():
        raise ValueError(f"refused - {lecture} has no clips.json in {clips}; run "
                         "scripts.eval_clips for its export first")
    return json.loads(path.read_text(encoding="utf-8"))


def clip_for(row: dict, held: dict, folder: Path) -> tuple[Path, float]:
    """The stop's clip and its length as measured, or a refusal saying what is wrong."""
    name = f"{row['lecture']}#{row['stop']}"
    if held["package"]["version"] != row["package_version"]:
        raise ValueError(f"refused - {name}: its clip was cut from package version "
                         f"{held['package']['version']}, the tables use {row['package_version']}")
    entry = held["by_stop"].get(row["stop"])
    if entry is None:
        raise ValueError(f"refused - {name} has no clip in clips.json")
    if (abs(entry["start"] - row["clip_start"]) > WINDOW_TOLERANCE
            or abs(entry["end"] - row["clip_end"]) > WINDOW_TOLERANCE):
        raise ValueError(f"refused - {name}: its clip is {entry['start']}-{entry['end']} s, the "
                         f"stop's window is {row['clip_start']}-{row['clip_end']} s")
    path = folder / entry["file"]
    if not path.is_file():
        raise ValueError(f"refused - {name}: its clip {path} is missing")
    info = soundfile.info(path)
    seconds = info.frames / info.samplerate
    window = row["clip_end"] - row["clip_start"]
    if abs(seconds - window) > LENGTH_TOLERANCE:
        raise ValueError(f"refused - {name}: its clip is {seconds:.3f} s long, its window "
                         f"{window:.3f} s")
    return path, seconds


def manifest_row(row: dict, audio: str, seconds: float) -> dict:
    """One row for the explorer. Scalars only: it makes a column of each."""
    return {
        "audio_filepath": audio, "duration": round(seconds, 4),
        "text": folded(row["settled"]), "pred_text": folded(row["elevenlabs"]),
        "pred_text_elevenlabs": folded(row["elevenlabs"]),
        "pred_text_published": folded(row["published"]),
        "lecture": row["lecture"], "stop": row["stop"], "tape_time": tape_time(row["start"]),
        "words_start_in_clip": round(row["start"] - row["clip_start"], 2),
        "language": row["counted_as"], "package_language": row["language"],
        "kind": row["kind"], "answer": row["answer"], "counts_in": row["counts_in"],
        "by_role": row["by_role"], "trial": row["trial"], "trial_answer": row["trial_answer"],
        "published_present": row["published"] is not None,
        "our_errors": row["el_errors"], "our_errors_strict": row.get("el_errors_strict"),
        "our_errors_import": row.get("el_errors_import"),
        "our_errors_forgiven": row.get("el_errors_forgiven"),
        "our_errors_awaiting": row.get("el_errors_awaiting"),
        "forgiven": pieces(row.get("forgiven"), "kind"),
        "charged": pieces(row.get("charged"), "label"),
        "strict_wrong": row["el_wrong"],
        "strict_missing": row["el_missing"], "strict_extra": row["el_extra"],
        "folded_letter_errors": row["el_letter_errors"], "near_indic": row["near_indic"],
        "confidence_min": row["confidence_min"], "active_seconds": row["active_seconds"],
        "said": row["settled"], "elevenlabs": row["elevenlabs"], "published": row["published"],
    }


def build(tables: Path, clips: Path = CLIPS, target: Path | None = None) -> dict:
    """The rows of both files, what was left out and why, and what they were made from."""
    target = target or tables / "sde"
    stops_path = tables / "stops.jsonl"
    rows = [json.loads(line) for line in stops_path.read_text(encoding="utf-8").splitlines()
            if line]
    held: dict[str, dict] = {}
    manifest, no_reference, left_out = [], [], Counter()
    for row in rows:
        lecture = row["lecture"]
        if lecture not in held:
            entry = read_clips(clips, lecture)
            entry["by_stop"] = {clip["stop"]: clip for clip in entry["clips"]}
            held[lecture] = entry
        if row["settled"] is None:
            left_out[f"no text settled ({row['state']})"] += 1
            continue
        if row["elevenlabs"] is None:
            left_out["no ElevenLabs version"] += 1
            continue
        path, seconds = clip_for(row, held[lecture], clips / lecture)
        audio = Path(os.path.relpath(path, target)).as_posix()
        out = manifest_row(row, audio, seconds)
        if out["text"]:
            manifest.append(out)
        else:
            out["why_no_reference"] = ("not-lecturer" if row["answer"] == "not-lecturer"
                                       else "no-words-settled")
            no_reference.append(out)

    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    made_from = {
        "schema": FORMAT, "tables": tables.name,
        "inputs": {"stops.jsonl": sha(stops_path),
                   "manifest.json": sha(tables / "manifest.json"),
                   "clips": {lecture: sha(clips / lecture / "clips.json")
                             for lecture in sorted(held)}},
        "code": {name: code_sha256(REPO / name) for name in CODE_FILES},
        "rows": {"manifest": len(manifest), "no_reference": len(no_reference),
                 "no_reference_why": dict(sorted(Counter(
                     row["why_no_reference"] for row in no_reference).items())),
                 "left_out": dict(sorted(left_out.items()))},
    }
    return {"manifest": manifest, "no_reference": no_reference, "left_out": dict(left_out),
            "made_from": made_from}


def serialise(built: dict) -> dict[str, bytes]:
    lines = lambda rows: "".join(json.dumps(row, ensure_ascii=False) + "\n"
                                 for row in rows).encode("utf-8")
    return {"manifest.json": lines(built["manifest"]),
            "no-reference.json": lines(built["no_reference"]),
            "made_from.json": (json.dumps(built["made_from"], ensure_ascii=False, indent=1)
                               + "\n").encode("utf-8")}


def write(built: dict, target: Path, replace: bool = False) -> None:
    """Write the three files, refusing to put them over files made from anything else."""
    files = serialise(built)
    if target.exists() and any(target.iterdir()) and not replace:
        try:
            before = json.loads((target / "made_from.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise ValueError(f"refused - {target} holds files and no readable made_from.json; "
                             "give --replace to write over them") from None
        changed = [key for key in ("inputs", "code") if before.get(key) != built["made_from"][key]]
        if changed:
            raise ValueError(f"refused - {target} was made from other {' and '.join(changed)}; "
                             "give --replace to write over it")
    target.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (target / name).write_bytes(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tables", nargs="?", help="a folder scripts.eval_tables wrote; default "
                        "is the newest under data/reference/review/eval/")
    parser.add_argument("--clips", type=Path, default=CLIPS, help="the folder of clips")
    parser.add_argument("--replace", action="store_true",
                        help="write over an export made from other inputs or code")
    args = parser.parse_args(argv)
    folders = sorted(path for path in EVAL.glob("*") if (path / "stops.jsonl").is_file())
    tables = Path(args.tables) if args.tables else (folders[-1] if folders else None)
    if tables is None or not (tables / "stops.jsonl").is_file():
        print("no tables found; make them with scripts.eval_tables first", file=sys.stderr)
        return 2
    target = tables / "sde"
    try:
        built = build(tables, args.clips, target)
        write(built, target, replace=args.replace)
    except ValueError as refusal:
        print(refusal, file=sys.stderr)
        return 2

    rows = built["made_from"]["rows"]
    print(f"tables {tables.name}: {rows['manifest']} stops in manifest.json")
    why = ", ".join(f"{count} {reason}" for reason, count in rows["no_reference_why"].items())
    print(f"{rows['no_reference']} stops with no reference text in no-reference.json ({why})")
    for reason, count in rows["left_out"].items():
        print(f"left out: {count} stops, {reason}")
    absent = sum(not row["published_present"] for row in built["manifest"])
    print(f"{absent} rows have no published words at their stop; the explorer counts those "
          "words as missing from the published text, the tables do not")
    print(f"written to {target.relative_to(REPO) if target.is_relative_to(REPO) else target}")
    print("start the explorer: .venv-eval/Scripts/python.exe -m scripts.eval_sde")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
