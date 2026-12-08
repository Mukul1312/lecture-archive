"""Start NVIDIA's Speech Data Explorer on the evaluation's stops, on this machine only.

    .venv-eval/Scripts/python.exe -m scripts.eval_sde                   # the newest export
    .venv-eval/Scripts/python.exe -m scripts.eval_sde data/reference/review/eval/<export>
    .venv-eval/Scripts/python.exe -m scripts.eval_sde --no-reference    # stops with no reference

Runs in `.venv-eval`, which holds the explorer's packages; the export it opens is made in `.venv`
by `scripts.eval_export_sde`. It starts `third_party/speech_data_explorer/data_explorer.py`, and
refuses to if that file is not the one `PROVENANCE.md` there records. The explorer listens on
127.0.0.1; Ctrl+C here stops it. Standard library only, so that it imports nothing of the
repository's own.
"""

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXPLORER = REPO / "third_party/speech_data_explorer/data_explorer.py"
# As third_party/speech_data_explorer/PROVENANCE.md records it, line endings set aside.
EXPLORER_SHA256 = "10a0d7fcec2b753c05c6603cfb93c085d51c2982ff5fbf8e74a4172d207de95c"
EVAL = REPO / "data/reference/review/eval"
NEEDED = ("dash", "dash_bootstrap_components", "diff_match_patch", "kaldialign", "librosa",
          "pandas", "plotly", "soundfile", "tqdm")

NOTE = """\
What this screen shows, and what it does not:
- One row per answered stop with a reference text ({rows} rows). `language` is the language the
  stop counts under; `package_language` is the package's label.
- WER and CER are the explorer's own: the strict count over folded words, nothing forgiven.
  `strict_wrong + strict_missing + strict_extra` is its word count. `our_errors` is the count the
  evaluation uses, with a romanisation a reader accepts forgiven.
- Its summary figures above the table add up every row, all languages together. That is a pooled
  figure, which the evaluation does not make (plan, section 3, rules 1 and 4): read it as a count,
  not as accuracy.
- The published column: {absent} rows have no published words at their stop
  (`published_present` false). The explorer counts those words as missing from the published
  text; the tables do not.
- `trial` is true on every row of a development export; `trial_answer` marks the owner's trial
  answers. `counts_in` timing-in-doubt rows stay out of the lecturer's figures.
- The player plays both channels, as the reviewer heard them. The waveform and spectrogram draw
  the two channels mixed.
- {no_reference} stops with no reference text are not here: open them with --no-reference.
"""

NOTE_NO_REFERENCE = """\
Stops with no reference text ({rows} rows): `why_no_reference` is `not-lecturer` (the reviewer said
the words are another person's) or `no-words-settled` (the lecturer said none of the words written
there, so every ElevenLabs word there is invented). The explorer has nothing to count against, so
it shows no error rate. The player plays both channels; the drawing mixes them.
"""


def explorer_sha256() -> str:
    return hashlib.sha256(EXPLORER.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tables", nargs="?", help="a tables folder holding sde/; default is the "
                        "newest under data/reference/review/eval/")
    parser.add_argument("--no-reference", action="store_true",
                        help="open the stops with no reference text instead")
    parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args(argv)

    missing = [name for name in NEEDED if importlib.util.find_spec(name) is None]
    if missing:
        print(f"refused - this Python lacks {', '.join(missing)}; run it with "
              ".venv-eval/Scripts/python.exe", file=sys.stderr)
        return 2
    if not EXPLORER.is_file() or explorer_sha256() != EXPLORER_SHA256:
        print(f"refused - {EXPLORER.relative_to(REPO)} is not the file PROVENANCE.md records",
              file=sys.stderr)
        return 2
    folders = sorted(path for path in EVAL.glob("*") if (path / "sde/made_from.json").is_file())
    tables = Path(args.tables) if args.tables else (folders[-1] if folders else None)
    sde = tables / "sde" if tables else None
    if sde is None or not (sde / "made_from.json").is_file():
        print("no export for the explorer found; make one with "
              ".venv/Scripts/python.exe -m scripts.eval_export_sde", file=sys.stderr)
        return 2

    rows = json.loads((sde / "made_from.json").read_text(encoding="utf-8"))["rows"]
    if args.no_reference:
        command = ["no-reference.json"]
        print(NOTE_NO_REFERENCE.format(rows=rows["no_reference"]))
    else:
        command = ["manifest.json", "--names_compared", "pred_text_elevenlabs",
                   "pred_text_published"]
        absent = sum(not json.loads(line)["published_present"]
                     for line in (sde / "manifest.json").read_text(encoding="utf-8").splitlines())
        print(NOTE.format(rows=rows["manifest"], absent=absent, no_reference=rows["no_reference"]))
    print(f"tables {tables.name}; loading takes a few seconds. Open http://127.0.0.1:{args.port}/ "
          "once it says it is running. Ctrl+C stops it.\n", flush=True)
    # From the export's folder, so the clip paths, relative to it, resolve whatever the caller's.
    try:
        return subprocess.call([sys.executable, str(EXPLORER), *command, "--port",
                                str(args.port)], cwd=sde)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
