# Plan — the evaluation dashboard and its two second viewers (2026-11-29)

**For:** the session that builds this, from 30 November 2026. Read this file first. Then
`research/docs/evaluation/index.md` (what is measured and why) and
`research/docs/evaluation/dashboard-options-2026-11-29.md` (why this route).

**Status:** nothing in this plan is built. Every section is a plan, and each is marked with what
is already decided and what is still Mukul's to decide.

---

## 0. In one paragraph

Reviewers' answers arrive as exports. A new **results layer** turns an export into three tables:
one row per stop, one per lecture and language, one per language over the archive. Three things
read those tables. **Our own app** shows what no outside tool can: per-language figures with
their interval and the share of words heard, trial labels, reviewer quality. Two **second
viewers** are fed by small exports: NVIDIA's **Speech Data Explorer**, to filter and sort stops
and play their clips, and **MeetEval's visualisation**, to see one lecture's errors along the
tape. The second viewers come first in the build order, because they show real results with the
least code.

```
exports + packages + ElevenLabs words
        |
        v
  scripts/eval_tables  ->  stops.jsonl, lectures.jsonl, languages.json, manifest.json
        |                         |
        |          +--------------+----------------+
        v          v                               v
  scripts/eval_clips        scripts/eval_export_sde     scripts/eval_export_meeteval
  (one clip per stop)       (manifest for the           (reference and hypotheses
        |                    Speech Data Explorer)       for MeetEval)
        +-----------> scripts/eval_app  (our own pages)
```

## 1. What Mukul said, 29 November 2026

- On the first results page (`scripts/review_dashboard.py`): "It is far from Eval we've
  expecting. You should read eval docs we have prepare so we need to now measure that way."
- On the route (own results layer and local app, borrowing from tools, adopting none), with the
  second viewers offered as "later, if wanted": "Yes I want second viewers as well now. Please
  planned and document what needs to be built because context about to loose so we will built
  that tomorrow."

So the route and both second viewers are agreed. The details below are proposals.

## 2. Where things stand

**Code and documents, all uncommitted, on branch `import-counts-only-what-was-heard`:**

| Thing | State |
|---|---|
| `research/docs/evaluation/` | Six pages: the answer, three checks on our scorer, evidence notes, sources, two link lists, the dashboard decision. Site builds in strict mode |
| `scripts/review_dashboard.py`, `tests/review_dashboard/` | A progress page: how far each lecture has got, words heard, agreed places, ElevenLabs's mistakes. 11 tests pass. Keep it as the progress view |
| The research skill | `C:\Users\Mukul\.agents\skills\evidence-backed-research` now has `scripts/link_audit.py` and an eval. Not part of this plan |

**Data:**

- The newest export on disk and in the bucket is `2026-11-03T041210Z`: 0 of 7 lectures complete,
  1,259 of 7,302 stops answered, 1,320 of 1,389 records the owner's trial.
- The review app's screen on 29 November shows much more: five of ten lectures fully answered
  (evening darshan 1687, Cc. Ādi 4.256 948, arrival address 279, BG 3.37 1513, Cc. Ādi 7.114
  788), Cc. Ādi 9.46 at 1244 of 1247, four in progress. **None of it is exported.**
- A prompt went to the `review-assistance` session asking for: a fresh export of all ten
  lectures; the nightly export switched on; which `by.id`s are real reviewers and which are
  trial accounts; what "Listen again" and "Look again" write; how many spot checks exist. The
  answer had not come back when this was written.

**Development does not wait for the export.** Build and test on `2026-11-03T041210Z`. When the
new export arrives:

```
.venv/Scripts/python.exe -m scripts.review_import gs://ssggsm-seva-review-dev-exports/exports/<folder> --configuration ssggsm
```

The import still marks every export from the development project as TRIAL
(`review_import.is_trial`). Which people's answers are real is Mukul's decision, and the tables
must carry the trial flag through until he makes it.

**Environment:**

- `.venv` is Python 3.11.4 with numpy, soundfile, librosa and jsonschema. It has no pandas, dash,
  plotly, kaldialign or meeteval.
- `ffmpeg` 8.1 is on the path.
- Lecture audio: the original at `data/lectures/<slug>/audio.mp3`, the reviewers' listening
  copy at `data/reference/read-along/audio/<slug>.mp3`. A package names both by SHA-256
  (`audio.original.sha256`, `audio.listening_copy.sha256`).
- ElevenLabs's words with their confidence: `data/reference/analysis/hosted/elevenlabs/<slug>.json`,
  each word `{"w", "s", "e", "p"}`.

## 2a. Update, 7 December 2026: the export arrived

Nothing in this plan had been built by this date. Read this section before section 2; where the
two differ, this one is current.

**The export.** `gs://ssggsm-seva-review-dev-exports/exports/2026-12-07T161906Z/`, all ten
lectures, 10,064 records. Copied and imported here the same day with
`scripts.review_import`: every pair passed this repository's own checks. Local copy in
`data/reference/review/exports/2026-12-07T161906Z/`, results in
`data/reference/review/results/TRIAL-2026-12-07T161906Z/`.

| Lecture | Stops done | Counting answer is the owner's trial | Counting answer is the team's | Stops two people answered |
|---|---:|---:|---:|---:|
| Arrival address | 279 of 279 | 143 | 136 | 0 |
| Arrival class | 840 of 840 | 397 | 443 | 8 |
| BG 3.37 | 1,513 of 1,513 | 1,457 | 56 | 56 |
| Cc. Ādi 3.19-21 | 789 of 1,167 | 0 | 789 | 40 |
| Cc. Ādi 4.231-233 | 610 of 619 | 0 | 610 | 0 |
| Cc. Ādi 4.256-258 | 948 of 948 | 0 | 948 | 0 |
| Cc. Ādi 7.108-109 | 407 of 676 | 0 | 407 | 4 |
| Cc. Ādi 7.114 | 788 of 788 | 0 | 788 | 6 |
| Cc. Ādi 9.46 | 1,247 of 1,247 | 388 | 859 | 24 |
| Evening darshan | 1,685 of 1,687 | 0 | 1,685 | 0 |
| **All** | **9,106 of 9,764** | **2,385** | **6,721** | **138** |

Six lectures have every stop done. The evening darshan has two stops waiting for a supervisor.

**What the review app's side answered** (their reply of 7 December):

- **Who is who. Go by `by.id`, not by role.** `mukul` (owner) and `mukul-dualite` (a test
  account, role supervisor) are Mukul's trial: 2,580 and 1 records. `reviewer-01`,
  `reviewer-02`, `reviewer-05`, `reviewer-07` and `reviewer` are real reviewers. `reviewer-04`
  and `reviewer-06` are real people who both review and supervise; their ordinary answers since
  24 November carry the role `supervisor`. So a row's role does not say whether it is trial.
- **Listen again and Look again add nothing to the format.** A stop answered again counts its
  newest answer; both are kept.
- **Spot checks are not built.** No spot-check record exists. The only supervisor work is four
  adjudications on the arrival class.
- **Regular exports are not built.** The database sleeps and the export job cannot wake it.
  Their proposal: the sleep job exports just before it stops the database, when anything
  changed. It waits for Mukul's go-ahead. Until then an export is run by hand on request.
- **Two independent answers per stop:** the format already holds several answers per stop, but
  the app would have to hide the first answer from the second reviewer, and this side would
  probably need a format marker for "answered blind" first.

**What this changes in the plan:**

1. **The stop table carries `by_id`** (the exported id, which is a pseudonym, never a name or an
   email) beside `by_role`, and `trial` is worked out per stop from the id of the answer that
   counts. Which ids are trial is a small list in one place. The proposed list is `mukul` and
   `mukul-dualite`. **Mukul has not confirmed it.**
2. **`review_import.is_trial` still marks the whole export TRIAL.** Changing that is a change to
   the import, in the strict test-first class, and needs his decision first. Until then the
   tables can show both: every figure split into "team's answers" and "owner's trial answers".
3. **Whether Mukul's own trial answers count for measuring is his to say.** He listened to
   2,385 stops himself. He called them a trial of the app. BG 3.37 rests almost entirely on
   them (1,457 of 1,513).
4. **"Not the lecturer" needs a counting rule before the darshan is reported.** The import
   settles such a stop as empty text and charges every word there as an extra word. On the
   evening darshan 729 of 1,685 answers are "not the lecturer", so it prints ElevenLabs as 9.4%
   right in English and 1,582 "both wrong" words in 1,472 agreed words. That is other people's
   speech written down correctly, counted as invention. It is not a recognition failure. ADR-0017
   section 7 already lists "whose speech counts" as undecided. In the tables, keep those stops in
   their own column, outside the lecturer's rate, and say so on every screen.
5. **A first sample of two people on one stop exists: 138 stops.** It was not designed: the
   second person may have seen the first answer. It is still the only data on whether two
   people agree, and the Reviewers page should show it with that caveat.
6. **"Timing in doubt" is its own column, decided by Mukul on 7 December** (his word: "yes";
   recorded in `docs/review-packages.md`). 91 published stops have a published word aligned
   over 5 s or shared words placed over 1 s apart, so their clip may not play what they ask
   about. The list is `data/reference/review/timing-in-doubt-2026-12-07.tsv` (git-ignored,
   beside the script that made it). The stop table carries a `timing_in_doubt` flag; those stops
   and every answer given to them stay out of the per-language rates, and every screen shows
   their count. 33 were already answered in this export. The review app changes nothing for
   them.

**A fresh session should start at slice 0 of section 9**, with this export as its data.

**Later on 7 December: on hold before slice 0.** Nine more lectures were published that day (19
in the bucket; see `docs/review-packages.md`), so later exports will hold far more stops than the
table above. Mukul asked to hold `.venv-eval` and slice 0 until he has discussed, in a new chat,
other evaluation frameworks he has found, and AWS (AgentCore and its ML services). That
discussion may change the build route in sections 6 to 9; ask him what it settled before
building anything here.

**Later still on 7 December: the inputs to that discussion are written down.** Two pages were
added to the evaluation research, both in the site's navigation:

- `research/docs/evaluation/insights-from-dictate-evals-2026-12-07.md`: what the dictate-evals
  research (frameworks, trackers, speech scoring tools, harnesses, statistics) carries over. It
  proposes changes to slices 1, 2, 5 and 8, listed in its last table. None is adopted.
- `research/docs/evaluation/aws-services-2026-12-07.md`: eight AWS services read at AWS's own
  pages. None can be the evaluation.

Neither page changes the route in sections 4 to 9. **The hold stays until Mukul says to start.**
His decisions are listed at the end of each page.

## 2b. Update, 8 December 2026: the results layer is built

Read this before 2a; where they differ, this is current.

**The hold is lifted for section 4 only.** Mukul, 8 December: "lets work on result layer in new
chat." AWS and outside frameworks are set aside for this evaluation. `.venv-eval` is still not
made and still needs his word; the results layer runs in the existing `.venv`.

**Built, tests passing, committed 8 December:** `scripts/word_errors.py` (11 tests) and
`scripts/eval_tables.py` (39 tests). Slices 1 and 2 of section 9 are done; slice 0's probes for
the second viewers are not.

```
.venv/Scripts/python.exe -m scripts.eval_tables data/reference/review/exports/2026-12-07T161906Z --source gs://ssggsm-seva-review-dev-exports/exports/2026-12-07T161906Z --count-unknown-as-heard
```

Tables are in `data/reference/review/eval/2026-12-07T161906Z/`. The stop rows add up to the
import's results for all ten lectures; the build refuses otherwise.

**Where the tables differ from section 4 as written** (the module's first lines are the reference):

- A stop row also carries `by_id`, `trial_answer` (from the id, list `TRIAL_IDS`),
  `timing_in_doubt`, `words_asked`, and `counts_in`: `lecturer`, `not-lecturer` or
  `timing-in-doubt`. A stop both in doubt and "not the lecturer" counts as in doubt.
- A lecture row keeps the import's totals (`words_heard`, `el_errors`, `pub_errors`) and adds
  `lecturer_` columns, which leave out "not the lecturer" and timing-in-doubt stops, with one
  rate, `lecturer_el_error_rate`, null under 100 words. `not_lecturer_`, `timing_in_doubt_` and
  `_owner_trial` columns hold the rest. `agreed_` columns count the lecturer's stops only.
- `confidence_min` and `confidence_mean` are log-probabilities, and null unless every word of
  the stop is found in ElevenLabs's file.

**Measured on this export:**

- The scorer's alignment and the cheapest one disagree at 7 of 9,104 settled stops, by 17 words.
- 38 of the 91 timing-in-doubt stops are in this export, 33 answered. 793 stops are "not the
  lecturer" (two more are in doubt).
- 2,385 counting answers come from the two proposed trial ids, 6,721 from the team.

**Still Mukul's to decide:**

- **Count `unknown` stops under the language heard: decided yes on 8 December (2c), and the
  tables are rebuilt that way.** It is the switch `--count-unknown-as-heard`, still off by
  default in the code. With it, 1,598 stops move: English lecturer's words 17,277 to
  23,611 and errors 1,086 to 1,340; Sanskrit 1,351 to 1,802 words; Bengali 236 to 688. At these
  stops the reviewer saw one text, ElevenLabs's.
- **The trial ids** (`mukul`, `mukul-dualite`): `TRIAL_IDS_CONFIRMED` is False in the code.
- Whether his own trial answers count for measuring (2a, point 3).

## 2c. Decisions of 8 December 2026: language is compulsory, and who fills it in

Decided by Mukul on 8 December in the discussion chat. **Nothing in this section is built.**

**His decisions, in his words:**

- "we then must make language option as compulsory means its reviewed of stop will not be 100%
  completed. So its upto reviewere whether he wants to review language in second round or in
  first round itself."
- "Yes i want that same rivewer should do the stops." Nobody fills in a language on another
  person's answer.
- The review app needs a "my stops missing a language" list, and: "if reviewer is forgetting
  language on 5 consecutive stops then review-assistance should nudge or popup do something."
- "Yes plan to built."

**Measured on export `2026-12-07T161906Z`, for these decisions:**

- 2,068 of the 9,764 stops are labelled `unknown`: 1,123 single-version stops and 945 word
  disagreements whose published side is empty. 1,971 are answered.
- 344 of those 1,971 have no language: `reviewer-02` 227 (it gave one on none), `reviewer-04` 54,
  `mukul` 50, `reviewer-01` 6, `reviewer-06` 6, `reviewer-07` 1. By lecture: arrival address 1,
  arrival class 113, BG 3.37 2, Cc. Ādi 3.19-21 46, 4.231-233 3, 4.256-258 4, 7.108-109 6,
  7.114 77, 9.46 50, evening darshan 42. So under the rule no lecture is complete today.
- Answering a stop again is already the second round. 548 of the 9,102 counting answers replaced
  an earlier one, every one by the same person (rule A3 of the format refuses anyone else). 255
  changed only the language, 206 changed the answer, 87 are identical.
- In 75 of them the newest answer has zero `clip_played_seconds` while an earlier one has some.
- 57 counting answers have no clip time in any of that person's answers to the stop, and nobody
  else answered those stops: `reviewer-04` 53, `reviewer-02` 2, `reviewer-01` 2; all in November;
  median 4 seconds spent; 29 typed fixes, 13 confirmed, 7 both right, 5 not the lecturer, 3 chose
  a version.

**To build:**

1. **The format** (this repository publishes it, ADR-0016). An answer on a stop labelled
   `unknown` is complete only when it carries a language. Today `spoken_language` is optional.
   A format change with its own version, tests first.
2. **The import and the results layer.**
    - Completeness as above. The tables' `complete` is the app's word today.
    - Listening is read from all of a reviewer's answers to a stop, by following `supersedes`,
      not from the newest alone. This recovers the 75.
    - Time per stop is the total over that chain. The first answer's time is kept beside it.
    - The stop row says which answer first gave the language and whether the clip was played
      then.
3. **The review app** (`review-assistance`; not changed from here). The list and the nudge. A
   note for that session was handed to Mukul on 8 December.

**Decided by Mukul on 8 December** (both asked with their context; his answer to the pair was
"yes"):

- **Count an `unknown` stop under the language the reviewer heard.** This is the switch in 2b,
  `--count-unknown-as-heard`. The tables in `data/reference/review/eval/2026-12-07T161906Z/`
  were rebuilt with it on, on 8 December, from commit `e3774f1`: the manifest's rule
  `unknown_stops_counted_as_heard` is true, and the tables have 49 lecture rows in 7 languages.
  A first rebuild from the discussion chat did not run, because `scripts/eval_tables.py` did
  not parse at 01:39 that night: an edit in the build chat had broken lines 96 to 98. It was
  repaired and committed within minutes. The switch is still off by default in the code;
  making it the default is not done.
- **Keep a stop nobody played out of the figures, in its own count**, and send it back to the
  same reviewer to listen. 57 stops today. Not built.

**Still Mukul's to decide:**

- Whether a "not the lecturer" answer is exempt from the language rule (31 of the 344).

## 2d. Update, 8 December 2026: the clips, and how the rest is divided

**Step 3 is built, tests passing, committed 8 December:** `scripts/eval_clips.py` (11 tests in
`tests/eval_clips/`). It runs in the existing `.venv`.

```
.venv/Scripts/python.exe -m scripts.eval_clips data/reference/review/exports/2026-12-07T161906Z
```

Clips are `data/reference/review/clips/<lecture>/<stop>.flac`, with `clips.json` beside them
naming the package, the audio's hash, and each clip's window and length. A lecture folder with
no `clips.json` is not finished: run the command again.

**Where it differs from section 5 as written, and why:**

- **Both channels are kept; the plan said mono.** Nine of the ten listening copies are stereo
  and the channels differ on eight. Mixed to mono, the 2 to 5 kHz band falls by 8.7 dB on the
  arrival address and 5.7 dB on the arrival class, 0.4 to 2.3 dB on six others, and not at all
  on the evening darshan (measured 8 December). A reviewer heard both channels.
- **One decode per lecture, not one `ffmpeg` run per clip.** `ffmpeg` decodes the whole file
  and the clips are sample ranges of it. Five real clips of the arrival address were compared
  with a per-clip `-ss`/`-to` cut of the same windows: identical, sample for sample.
- **Two more refusals:** audio whose decoded length is not the length the package states
  (within 50 ms), and a window past the end of the audio.

**Measured:**

- All ten lectures' listening copies and originals match the hashes their packages name.
- The ten lectures' clips are 20.0 hours of audio, because neighbouring windows overlap.
- All ten lectures are cut at the source's own rate (44.1 kHz, channels as they are): 9,764
  clips, 20.05 hours, **3.20 GB**. Every row of `stops.jsonl` has a clip with the same window
  and package version, and every clip is as long as its window.
- Smaller, if wanted: on the two lectures measured, 22.05 kHz came to 69 to 73% of that size
  and 16 kHz to 55 to 58% (`--sample-rate`, with `--replace`). **Mukul chose source quality
  on 8 December:** "best 3.20 GB at source quality."

**How steps 4 to 10 are divided** (proposed to Mukul on 8 December):

| Chat | Steps | Ends when |
|---|---|---|
| Fresh 1 | 0, 4, 5: `.venv-eval` and the two outside viewers | He filters stops by language and plays a clip; MeetEval opens a lecture or its fallback is recorded |
| Fresh 2 | 8: the estimator and its interval | A tested figure per language, with what is outside the claim |
| Fresh 3 | 6, 7: our app's Overview, Lectures, Stops and Errors pages | The pages open on the tables and the Overview shows the figure |
| Fresh 4 | 9, 10: Reviewers page; key terms, verses, timing | The remaining pages open |

Fresh 1 and Fresh 2 touch different files and may run at the same time. Section 2c's work
(compulsory language) is its own chat and comes before Fresh 4. **Each chat adds its own
section here with a small edit and never rewrites this file**: on 8 December one session's
save dropped another's note.

## 3. Rules that bind this work

From `AGENTS.md`, ADR-0017, the review contract and today's findings.

1. **English, Sanskrit and Bengali are measured apart.** No figure combines them.
2. **Accuracy is measured against what was said.** A figure against the published text is a
   distance from an edited text and is labelled that way.
3. **Only what a person heard is known.** A word no answered stop asks about counts toward the
   total and nothing else. Every table carries the share heard.
4. **No pooled accuracy until the estimator exists** (slice 8). Until then the archive table
   holds counts and a reason, and the screens say the reason instead of showing a number.
5. **Trial answers are marked on every row and every screen.** They are applied to no
   transcript.
6. **One definition of an error.** The stop table's count is the import's: wrong, missing and
   extra words, with a romanisation a reader accepts forgiven. Any second count shown anywhere
   (a strict count, a viewer's own rate) is labelled and tested against it.
7. **A silent fallback is worse than a crash.** A missing input, an audio file whose hash does
   not match, a stop whose words cannot be found: refuse and say why.
8. **Timings are checked, never assumed.** A clip is tested for landing where the stop says.
9. **Nothing leaves this machine.** Every server listens on 127.0.0.1. No page loads anything
   from the internet at view time.
10. **Never overwrite a result.** A new run writes a new folder, or refuses.
11. **Reviewers appear by role, never by name.**
12. **Small slices, tests first where it matters.** Strongest for the counting and for clip
    timing. Lightest for page layout. After each visible change, give manual steps.
13. **`review-assistance` is not changed from here, and the contract is not changed by this
    plan.**

## 4. The results layer: `scripts/eval_tables.py`

```
.venv/Scripts/python.exe -m scripts.eval_tables [export folder]      # default: newest local export
```

Writes `data/reference/review/eval/<export>/` (git-ignored). If the folder exists and its
manifest names different inputs or code, it refuses unless given `--replace`.

Built on the tested import. For each lecture it calls `review_import.import_lecture`, so its
per-language totals cannot disagree with the results files.

### 4.1 `stops.jsonl`: one row per stop, in package order

| Field | Meaning | From |
|---|---|---|
| `lecture`, `stop`, `package_version` | Identity; `stop` is the serial after `#` | Package |
| `kind` | `word-disagreement`, `agreement-sample`, `single-version`, `verse-check` | Package |
| `language` | The package's label | Package |
| `heard_language` | The reviewer's correction, or null | Answer `spoken_language` |
| `counted_as` | The language this stop counts under: `mixed` if heard as mixed, else `language` | Import's rule |
| `start`, `end`, `clip_start`, `clip_end` | Tape seconds; the clip is the stop's `context` | Package |
| `state` | `open`, `answered`, `checked`, `needs-decision`, `settled` | Accepted list |
| `answer` | The kind of the answer that counts, or null | Answer record |
| `by_role`, `active_seconds`, `answered_at` | Role only; never the id | Answer record |
| `trial` | True while the import calls the export a trial | Import |
| `published`, `elevenlabs`, `settled` | The three texts as written; `settled` is null when no text is settled, and empty when the answer is "not the lecturer" | Package versions; `review_import.checked_words` |
| `words_settled` | Tokens in the settled text after `normalise` and folding | Scorer |
| `el_errors` | ElevenLabs's errors, the import's count | `review_import.version_errors` |
| `el_errors_strict` | The scorer's own count with no romanisation forgiven: its wrong, missing, extra and near words added up | `transcript_accuracy.score` |
| `el_wrong`, `el_missing`, `el_extra` | Strict errors split three ways by minimum edit distance | New, §4.4 |
| `letters_settled`, `el_letter_errors` | Sanskrit and Bengali stops only: letters, and letters wrong, with spaces removed | New, §4.4 |
| `pub_errors` | How far the published text is from what was said | Import |
| `difference` | `grammar`, `disfluency` or `content`, for stops where the texts differ | `review_findings.classify` |
| `near_indic` | Words from this stop to the nearest Sanskrit or Bengali word; null if none | Package transcript |
| `confidence_min`, `confidence_mean` | ElevenLabs's `p` over its words in the stop; null if none found | Hosted file |

### 4.2 `lectures.jsonl`: one row per lecture and language

`lecture`, `title`, `minutes`, `language`, `stops_total`, `stops_done`, `complete`,
`words_total`, `words_heard`, `share_heard`, `el_errors`, `el_wrong`, `el_missing`, `el_extra`,
`pub_errors`, `agreed_stops`, `agreed_words`, `agreed_words_both_wrong`, `records_by_role`,
`trial`. The totals are the import's. A language whose words no stop asks about still gets a row.

### 4.3 `languages.json` and `manifest.json`

`languages.json`: per language, `lectures`, `lectures_complete`, `words_heard`, `el_errors`, and
`figure: null` with `reason: "estimator not built"`. Never a rate.

`manifest.json`: the export's name; the SHA-256 of every answers file, accepted list and package
read; the code revision and whether the tree was dirty; the time; row counts; and
`counters_disagree`, the number of stops where `el_wrong + el_missing + el_extra` (minimum edit
distance) is not `el_errors_strict` (the scorer's alignment). That number is printed. It is not
assumed to be zero.

### 4.4 New counting code: `scripts/word_errors.py`

- `align(reference, hypothesis)`: minimum edit distance over tokens, unit costs, with a
  backtrace. Ties broken in a fixed, documented order. The working numpy version is in the
  appendix of `research/docs/evaluation/instrument-checks-2026-11-29.md`.
- `split(reference, hypothesis)`: wrong, missing, extra from that alignment.
- `letter_errors(reference, hypothesis)`: the same over letters, after folding, spaces removed.
  Folding drops diacritics, so this is a folded-letter count. Say so wherever it is shown.

`review_import.version_errors` stays as it is. It uses `difflib.SequenceMatcher`, which is not a
minimum edit distance (check 1 in the research). On a few words the two should agree. The
manifest's `counters_disagree` measures whether they do.

**Tests first** (`tests/eval_tables/`, `tests/word_errors/`), on the contract's example export:

- `align` equals a plain textbook edit distance on random token lists;
- wrong + missing + extra is the distance, and correct + wrong + missing is the reference length;
- `mahan prakarah` against `mahanprakarah`: two word errors, no letter errors;
- an empty settled text ("not the lecturer") makes every ElevenLabs word an extra word, and the
  rate is null, never a division by zero;
- per lecture and language, the stop rows add up to the lecture row, and the lecture row equals
  the import's result for that language;
- a stop with no answer has null counts and still appears;
- a trial export marks every row;
- running twice gives the same bytes; running after an input changed is refused.

## 5. Clips: `scripts/eval_clips.py`

One audio file per stop, cut with `ffmpeg` from the same audio the reviewer heard.

- Source: the listening copy if its SHA-256 is the package's; otherwise the original if its
  SHA-256 is the package's; otherwise refuse.
- Window: the stop's `context` (`clip_start` to `clip_end`).
- Output: `data/reference/review/clips/<lecture>/<stop>.flac`, mono. A sidecar
  `clips.json` records the source file's hash and each clip's window and length.
- `ffmpeg` is asked to decode and cut (`-ss` and `-to` after `-i`), not to seek by container.

**Not known:** the size on disk for 7,000 stops. Cut one lecture, read the folder size, then
choose the sample rate.

**Tests first**, because timing is in the strict class: make a short tone file with clicks at
known times; cut a window; assert the clip's length within 20 ms and that the click sits where
the window says. Assert a wrong hash is refused.

## 6. Second viewer A: the Speech Data Explorer

A Dash app from NVIDIA NeMo: a table of utterances to filter and sort, with audio, waveform and
a marked difference between reference and prediction. Apache-2.0. One file,
`tools/speech_data_explorer/data_explorer.py`, read at commit `db3dce2031bd` (19 November 2026).

**What was read in its source, and what follows:**

| Fact | Line | Consequence |
|---|---|---|
| Its rates are `edit_distance(text.split(), pred.split())`: raw text split on spaces | 1122 | Give it **folded** text in `text` and `pred_text`. Its word errors are then our strict split, and can be tested against `el_wrong + el_missing + el_extra` |
| Every input field that is not a list or dict becomes a table column; numeric ones get a histogram | 1185, 1638 | Our counts and labels travel as extra fields |
| No per-row audio offset | none found | One clip file per stop (§5) |
| `app.run(host='0.0.0.0', ...)` | 2913 | Change to `127.0.0.1` before running it |
| Needs dash, dash_bootstrap_components, diff_match_patch, kaldialign, librosa, numpy, pandas, plotly, requests, SoundFile, tqdm (and lists boto3, braceexpand) | `requirements.txt` | A separate environment; see §10 |

**To build:**

1. `third_party/speech_data_explorer/`: the one file at that commit, its licence notice, and a
   `PROVENANCE.md` with the source address, the commit, the file's SHA-256 and the one-line
   change to the address it listens on.
2. `scripts/eval_export_sde.py`: writes `data/reference/review/eval/<export>/sde/manifest.json`,
   one line per answered stop whose settled text is not empty:

   | Field | Value |
   |---|---|
   | `audio_filepath`, `duration` | The clip and its length |
   | `text` | Settled text, folded tokens joined by spaces |
   | `pred_text`, `pred_text_elevenlabs` | ElevenLabs's words, folded |
   | `pred_text_published` | Published words, folded |
   | `said`, `elevenlabs`, `published` | The three texts as written, diacritics intact |
   | `lecture`, `stop`, `tape_time`, `kind`, `language`, `answer`, `by_role`, `trial` | For filtering |
   | `our_errors`, `our_wrong`, `our_missing`, `our_extra`, `letter_errors`, `near_indic`, `confidence_min`, `active_seconds` | For sorting |

   Stops settled as "not the lecturer" go to a second file, because the tool needs a reference
   text on every row. The command prints how many.
3. A launcher that starts the vendored file on the manifest with
   `--names_compared pred_text_elevenlabs pred_text_published`.

**Tests:** every row's clip exists and has the stated length; the edit distance between `text`
and `pred_text` split on spaces equals the stop's `el_wrong + el_missing + el_extra`; no row
carries a reviewer id.

**On its screen, say in the launcher's printed note:** its WER and CER columns are the strict
count with nothing forgiven; `our_errors` is the count the evaluation uses.

**Not known:** whether `kaldialign` installs on this machine; how the table behaves with ten
thousand rows; whether its statistics page copes with the short texts of one-word stops.

## 7. Second viewer B: MeetEval's visualisation

One file per lecture showing reference and hypothesis along the tape, with a map of errors over
time. MIT. `meeteval/viz/visualize.py`, read at commit `bd4e1a878dcd` (14 October 2026).

**What was read, and what follows:**

| Fact | Consequence |
|---|---|
| Input is a list of segments: `session_id`, `speaker`, `words`, `start_time`, `end_time`, any extra keys, shown in the detail view | Each stop is a segment; our counts ride as extra keys |
| It computes its own alignment, constrained by time | Its rate is its own. Label it. Ours stay in the extra keys |
| The package index holds version 0.4.3 as source only; it builds five Cython extensions | Installing on Windows needs a C++ compiler. **This is the main risk** |
| The page inlines its script; the code fetches one library from a public address once and caches it | Generating a page needs the internet the first time. Viewing does not |
| Sized for sessions over two hours | A 90-minute lecture is inside its range |

**To build:**

1. `scripts/eval_export_meeteval.py`: for one lecture writes
   `data/reference/review/eval/<export>/meeteval/<lecture>/`:
   - `ref.seglst.json`: one segment per answered stop with a settled text. `speaker` is
     `lecturer`. `words` is the folded settled text. Extra keys: `stop`, `language`, `kind`,
     `said`, `our_errors`, `audio_path`.
   - `hyp-elevenlabs.seglst.json`: ElevenLabs's words at the same stops, one segment per word
     with the word's own times. Stops settled as "not the lecturer" appear here and not in the
     reference, so they show as invented words on the tape.
   - `hyp-published.seglst.json`: the published words, the same way.
2. The command to make the page:
   `meeteval-viz html --alignment tcp -r ref.seglst.json -h hyp-elevenlabs.seglst.json -h hyp-published.seglst.json -o viz`

**Say on export:** the tape is only as complete as the review. An unanswered stretch is a gap,
not agreement. Print the share of the lecture's time the segments cover.

**Tests:** required keys present; times inside the lecture and in order; every reference
segment's stop is in the stop table with the same words.

**If it will not install** (give it thirty minutes): keep the export, which is useful anyway,
and try in this order: the project's in-browser notebook at <https://fgnt.github.io/meeteval_viz/>
after checking that it sends nothing out; the Linux subsystem; otherwise draw the tape view in
our own Errors page (slice 7).

## 8. Our own app: `scripts/eval_app/`

A Dash app on `127.0.0.1`, reading the tables. `views.py` holds plain functions from table rows
to what a page shows, and those are tested. `app.py` holds layout and callbacks, and is checked
by hand.

| Page | Shows | Says when empty |
|---|---|---|
| Overview | Per language: figure, interval, lectures behind it, share heard, trial label | "No figure yet: the estimator is not built" with the counts that exist |
| Lectures | Each lecture and language: progress, words heard, its own figure | "No answers yet" |
| Stops | A table to filter and sort. Open a stop: the three texts with differences marked, diacritics intact, and its clip | |
| Errors | Most-confused word pairs, key terms, invented and missing runs, errors along one lecture | |
| Reviewers | Answers by role, time per stop, spot checks, agreement between two reviewers | "No stop has been answered by two people" |
| Verses and timing | Verse identification outcomes; word timing | "No hand-marked onsets exist" |

No page loads a stylesheet or script from outside. Responses are not cached. The pattern is in
CloseWhispr's `evals/ui/dashboard.py`, which is Mukul's own code.

## 9. Order of work

Each slice ends with its tests passing and manual steps given.

| # | Slice | Done when |
|---|---|---|
| 0 | Probes and environment (§10) | Each unknown has an answer written down |
| 1 | `word_errors`: alignment, split, letter errors | Tests in §4.4 pass |
| 2 | `eval_tables`: stops, lectures, languages, manifest | Tests pass; run on the 3 November export; `counters_disagree` read and reported |
| 3 | `eval_clips` | Timing test passes; one lecture cut; folder size read |
| 4 | Speech Data Explorer: vendored file, export, launcher | Mukul filters stops by language and plays a clip. **First visible result** |
| 5 | MeetEval: export, and the page if it installs | One lecture's tape opens, or the fallback is chosen and recorded |
| 6 | Our app: Overview, Lectures, Stops | The three pages open on the tables; the Overview says why it has no figure |
| 7 | Errors page | |
| 8 | Estimator and interval (`research/docs/evaluation/index.md`, "How the figure should be computed") | The Overview shows a figure with its interval and what is outside the claim |
| 9 | Reviewers page | |
| 10 | Key terms, verses, timing | |

A realistic first day is slices 0 to 5.

## 10. The first hour: things to find out before writing code

| Question | How | If the answer is bad |
|---|---|---|
| May a new environment `.venv-eval` be made, with the packages in §6? | **Ask Mukul.** Nothing is installed without his word | Stop |
| Does `kaldialign` install on Windows with Python 3.11? | `pip install kaldialign` in `.venv-eval` | The explorer cannot run; keep the export and move to slice 5 and 6 |
| Does `meeteval` build? | `pip install "meeteval[cli]"`, thirty minutes at most | §7's fallbacks |
| Do the local listening copies match the packages' hashes? | Hash each, compare | Cut from the original, and say so in `clips.json` |
| Does the vendored explorer start on a ten-row manifest? | Make ten rows by hand | Read its error; it may need a field |
| Has the fresh export arrived? | List the bucket | Build on 3 November |

## 11. Decisions that are Mukul's

- **The new environment and its packages** (first thing).
- **Whether the outside tool's file is kept in this repository** under `third_party/`, or fetched
  by a script. The plan assumes kept, with its provenance.
- **Which answers are real.** Needs the review app's list of ids.
- **Who looks at the screens.** Everything here is for the owner, on this machine.
- **Clip format and how much disk it may take**, once slice 3 measures it.
- Still open from the research: the disfluency-forgiving second figure; which spellings count as
  equal; whether some stops may be reviewed twice.

## 12. What this plan does not cover

- Fixing the bake-off scorer so its per-language rates count extra words
  (`transcript_accuracy.score`). That is step 2 of the research's list and separate from this.
  The review tables do not need it, because each stop has one language and the import already
  counts extra words.
- Any change to the review format or to `review-assistance`.
- Putting the screens anywhere other than this machine.
- Listening to Melbourne's 121 stretches, and the known-answer test on Melbourne.

## Appendix: what to read in the code before starting

| Need | Where |
|---|---|
| How an answer becomes settled text | `scripts/review_import.py`, `checked_words`, lines 87 to 104 |
| The import's counts per language | `scripts/review_import.py`, `import_lecture`, lines 111 to 270 |
| Folding, the romanisation rule, text rules | `scripts/transcript_accuracy.py`: `fold` 160, `folded_with_marks` 170, `recognisable` 202, `normalise` 527 |
| Grammar, disfluency or content | `scripts/review_findings.py`, `classify` |
| The progress page, and how it calls the import | `scripts/review_dashboard.py` |
| The lecture-level interval already written | `scripts/span_score.py`, `bootstrap_interval` 128, `beats` 157 |
| A package's fields | `contracts/review/README.md`; a stop has `id`, `kind`, `language`, `start`, `end`, `context`, `versions` with `words` that each have `text`, `start`, `end` |
| Example export used by tests | `contracts/review/examples/valid/` |
