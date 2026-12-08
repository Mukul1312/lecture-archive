# What to build the evaluation dashboard on (2026-11-29)

**The question.** The first results page built today shows review progress and raw counts.
Mukul's verdict: it "is far from Eval we've expecting", and the dashboard must measure the way
[the evaluation docs](index.md) say. Three routes were on the table: build our own, extend the
`asr_eval` dashboard as another of Mukul's projects did, or adopt an existing evaluation dashboard.

## The answer

**Build our own, in two layers, and borrow from the existing tools instead of adopting one.**

1. **No existing dashboard shows the evaluation our docs define.** The three speech tools read
   at source are viewers of aligned text. Each computes its own error rate its own way. None has
   a place for a per-language figure with a lecture-level interval, the share of words heard, a
   trial label, or agreement between reviewers.
2. **So the measuring has to be ours whichever screen shows it.** What is missing is not the
   screen. It is a results layer: one tested command that turns the review's exports into every
   measure in the docs. Adopting a tool would not supply it, and would add a third definition of
   "error" beside the two this repository already has
   ([check 2](instrument-checks-2026-11-29.md#2-extra-words-are-charged-to-no-language)).
3. **For the screen, a local Dash app in this repository.** All three tools and a dashboard
   of Mukul's own are Dash apps, so their working parts can be copied in under their licences.
4. **Two of the tools are worth feeding as second viewers later**, through small exports, without
   depending on them: one for browsing stops, one for seeing a whole lecture's errors along the
   tape.

Nothing here is built. The first results page stays as the progress view. The build plan is
`docs/plan-evaluation-dashboard-2026-11-29.md`.

## What the dashboard must do

Taken from [the evaluation docs](index.md), not from any tool.

| | Requirement | From |
|---|---|---|
| R1 | Show **our** measures, computed by our scorer: per-language word error, the disfluency-forgiving figure, character error for Sanskrit and Bengali, key-term error, invention and omission, verse identification, word timing | "What the evaluation should measure" |
| R2 | Every figure with its lecture-level interval, the share of words heard, and its label (trial, partial). No pooled figure before the gates pass | "How the figure should be computed" |
| R3 | Drill down: archive, lecture, stop, words. Published, ElevenLabs and settled text side by side with the differences marked, diacritics intact | Check 2; the handbook's "worst errors" |
| R4 | Play the clip at a stop. Audio is private; lectures run 30 to 90 minutes | Review contract |
| R5 | Slice and filter: lecture, language, kind of stop, reviewer role, nearness to a Sanskrit word, recogniser confidence | Handbook Q35; S-D6 |
| R6 | Read the errors: worst stops, most-confused word pairs, errors along the tape | Handbook Q35; S-E7 |
| R7 | Reviewer quality: agreement between two reviewers, spot checks, time per stop | "No accuracy figure can be published yet" |
| R8 | Private and local: nothing leaves the machine; runs on Windows | AGENTS.md; review contract |
| R9 | Maintainable by one person: Python, few dependencies, clear licence | |

## The candidates against the requirements

Yes, part, or no. "Read" means the source file was downloaded and searched at a pinned commit;
none of the three outside tools was run.

| | `asr_eval` dashboard | NeMo Speech Data Explorer | MeetEval visualisation | Our own |
|---|---|---|---|---|
| R1 our measures | **No.** Four fixed quantities: error rate, replacements, insertions, deletions, by its own aligner | **Part.** Any extra field in its input becomes a sortable column, and numeric ones get a histogram. Its headline rates are recomputed on whitespace-split raw text | **No.** Its own alignment | Yes, to build |
| R2 interval, share heard, labels | **Part.** Resamples recordings, 10% and 90% points | No | No | Yes, to build |
| R3 three texts, drill-down | **Part.** Several systems against one reference, per sample | **Part.** Reference against prediction, two predictions compared, one level only | **Part.** Reference against hypothesis along time; two systems side by side | Yes, to build |
| R4 audio at the stop | **Part.** Exports each sample to an audio file | **Yes**, once each stop is cut to its own file: its input has no offset | **Part.** Needs local files or a file server | Yes, to build |
| R5 slices and filters | No. Dataset and system selectors only | **Yes.** Filter and sort on every column | No. Word search inside one session | Yes, to build |
| R6 reading errors | **Part.** A two-system tab listing common word errors | **Part.** A vocabulary table with per-word accuracy; sort by error | **Yes, along the tape.** A map of errors over time, for sessions over two hours | Yes, to build |
| R7 reviewer quality | No | No | No | Yes, to build |
| R8 private, local, Windows | **Part.** Listens on all network addresses by default; needs Python 3.12 | **Part.** Listens on all network addresses, fixed in code | **Part.** A plain file, no server. The package index holds source only, so Windows needs a compiler | Yes |
| R9 maintainable | **No.** One maintainer, no commit since March 2026 | **Yes.** One file, Apache-2.0, last commit 19 November 2026 | **Yes.** MIT, last commit 14 October 2026 | Ours |

**General evaluation platforms** (Langfuse, Weights & Biases, MLflow, Phoenix) were looked at
only through search excerpts. Two state that a row can carry audio and custom scores. They are
built for testing language-model applications, know nothing of stops or languages, and would
hold private audio on a server. They were not read further.

## Why not each route

**Extend `asr_eval`'s dashboard.** Its value is one thing: rows of several systems aligned
against a reference, with counts. Our stops already carry their versions aligned. Extending it
means taking on Python 3.12, its non-standard word count, an 80% interval, and a project with one
maintainer. One project that "extends" it imports only two names, `render_samples` and
`MultipleAlignment`, and builds everything else itself.

**Adopt the Speech Data Explorer as the dashboard.** It is the closest fit for browsing stops,
and it is alive. But its first page reports its own word and character error, computed by
splitting raw text on spaces, with no text rules and no languages. Our figures could only sit
beside those as extra columns. There is no place for an interval, a share heard or a trial
label.

**Adopt MeetEval's visualisation as the dashboard.** It does one thing none of the others do:
it shows a whole long recording's errors along the tape, in one shareable file. That is the view
for "runs of missing words" and "invented words per minute". It is a view of one lecture, not a
dashboard, and it needs a compiler to install on Windows.

*Update, 8 December 2026:* its examples were opened and used in Chrome. As a whole-lecture view
for this archive it is the wrong fit: it re-matches words itself, counts any word without a
reference as an error, and shows one word per box and one system per page. A Lecture page of
our own is proposed instead, borrowing three of its ideas. See
[A whole-lecture view](lecture-view-2026-12-08.md).

## What to build

**Layer 1: the results.** One command turns an export into tables, with tests, and writes them
beside the export:

- one row per stop: lecture, language, kind, the three texts, wrong, missing and extra words by
  one definition, letters wrong for Sanskrit and Bengali, the answer, the reviewer's role, time
  spent, nearness to a Sanskrit word, recogniser confidence;
- one row per lecture and language: words heard, share heard, errors, and what is outside the
  claim;
- one row per language over the archive: the figure and its interval, once the estimator exists.

**Layer 2: the screen.** A local Dash app, listening on this machine only, reading those tables:

| Page | Shows | Measures served |
|---|---|---|
| Overview | Per language: figure, interval, lectures behind it, share heard, label. Where a gate has not passed, the reason instead of a number | Headline; disfluency-forgiving figure |
| Lectures | Each lecture and language: progress, words heard, its own figure | The interval's inputs |
| Stops | A table to filter and sort; open a stop to see the three texts with differences and play its clip | Drill-down; slices |
| Errors | Most-confused word pairs, key terms, invented and missing runs, errors along one lecture's tape | Key-term error; invention and omission |
| Reviewers | Answers by role, time per stop, spot checks, agreement between two reviewers | Reviewer quality |
| Verses and timing | Verse identification outcomes; word timing once hand-marked onsets exist | Verse identification; word timing |

A page with no data says what is missing. It does not show a blank or a zero.

**Order, in small slices:**

1. The stop table and the lecture table for what exists now, with the Overview, Lectures and
   Stops pages. This needs the "one definition of an error" fix first.
2. The Errors page.
3. The estimator and its interval, which fills the Overview.
4. The Reviewers page, which stays mostly empty until two people answer the same stops.
5. Key terms, verses and timing.

**Second viewers, agreed the same day.** Mukul: "Yes I want second viewers as well now." The
stop table is written out in the Speech Data Explorer's input format, and a lecture's texts in
MeetEval's. Because they need the least code, they are built before our own pages. The build
plan, with fields, tests and order, is `docs/plan-evaluation-dashboard-2026-11-29.md`.

## Decisions that are Mukul's

- ~~Whether this route is the one.~~ Agreed 29 November 2026, with both second viewers.
- Who looks at it. A local app serves the owner. If supervisors should see it, it needs
  somewhere to run and a sign-in, which is a different piece of work.
- Whether the first results page built today is kept as the progress view or folded in.

## What this does not establish

- **None of the three outside tools was run.** Their behaviour is from source and documentation.
  How the Speech Data Explorer copes with ten thousand stops, and whether MeetEval installs on
  this machine, are untested.
- **The source files were searched, not read line by line.** The Speech Data Explorer is one
  file of 2,913 lines; the lines cited were read, the rest was not.
- **Dash against a plain generated page is a judgement.** Nothing was measured.
- **The dashboard shows nothing new until a fresh export exists.** The newest is 3 November.

## Sources

| ID | Source | Version | Read |
|---|---|---|---|
| S-F1 | `asr_eval` dashboard code, local clone: `bench/dashboard/run.py` lines 42 to 200, `utils.py` lines 32 to 201 | Commit `b2f15a5`, 9 March 2026 | Those lines. The default address is at `run.py:46`, the four quantities at `utils.py:82-137` |
| S-F2 | `asr_eval` guide, "Evaluation and dashboard" <https://sibnn.github.io/asr_eval/guide_evaluation_dashboard.html> | 0.4.0 | Search excerpt, long |
| S-F3 | A dashboard in another of Mukul's projects, lines 1 to 150 | Working files, 29 November 2026 | Those lines; code only |
| S-F4 | Speech Data Explorer guide <https://docs.nvidia.com/nemo-framework/user-guide/24.09/nemotoolkit/tools/speech_data_explorer.html> | NeMo 24.09 | Search excerpt |
| S-F5 | Comparison tool guide <https://docs.nvidia.com/nemo/speech/latest/tools/comparison_tool.html> | Latest | Search excerpt |
| S-F8 | `NVIDIA/NeMo`, `tools/speech_data_explorer/data_explorer.py` and `requirements.txt` <https://raw.githubusercontent.com/NVIDIA/NeMo/main/tools/speech_data_explorer/data_explorer.py> | Commit `db3dce2`, 19 November 2026 | Downloaded and searched. Lines read: 1 to 14, 847 to 935, 1111 to 1168, 1183 to 1188, 1636 to 1640, 2913 |
| S-F6 | MeetEval visualisation poster <https://fgnt.github.io/meeteval_viz/ICASSP_2024_Show___Tell_Poster.pdf> | ICASSP 2024 | Search excerpt holding most of the poster's text |
| S-F7 | MeetEval repository <https://github.com/fgnt/meeteval> | | Search excerpt of the README |
| S-F9 | `fgnt/meeteval`, `meeteval/viz/visualize.py` and `setup.py` <https://raw.githubusercontent.com/fgnt/meeteval/main/meeteval/viz/visualize.py>; package index entry <https://pypi.org/pypi/meeteval/json> | Commit `bd4e1a8`, 14 October 2026; version 0.4.3 | Downloaded and searched. Lines 645 to 700 read |
| S-F10 | Langfuse, Weights & Biases, MLflow, Phoenix documentation | | Search excerpts only |

**Every link the tools returned for this research** is in
[the link list](link-audit-dashboard-2026-11-29.md): 29 links, 10 opened, the rest seen
only as search excerpts.
