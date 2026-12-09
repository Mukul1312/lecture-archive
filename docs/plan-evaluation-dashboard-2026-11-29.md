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

- `research/docs/evaluation/insights-from-another-evaluation-2026-12-07.md`: what another
  evaluation project's research (frameworks, trackers, speech scoring tools, harnesses, statistics) carries over. It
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

Decided by Mukul on 8 December in the discussion chat. **Points 1 and 2 of "To build" are built in
chat B, 8 December: see 2c.1. Point 3 is not.**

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
  A second run later that night from the discussion chat, at commit `be8cfd4`, gave the same
  figures. No code changed between the two commits, and the manifest now names `be8cfd4`.
  A first rebuild from the discussion chat did not run, because `scripts/eval_tables.py` did
  not parse at 01:39 that night: an edit in the build chat had broken lines 96 to 98. It was
  repaired and committed within minutes. The switch is still off by default in the code;
  making it the default is not done.
- **Keep a stop nobody played out of the figures, in its own count**, and send it back to the
  same reviewer to listen. 57 stops today. Not built.

**Also decided by Mukul on 8 December, in the discussion chat** (his word to each: "Yes"):

- **A "not the lecturer" answer is exempt from the language rule.** It is complete without a
  language. 31 of the 344 today, which leaves 313 for their reviewers to revisit.
- **The three classes for a stop nobody played**, set out below, in place of keeping all 57 out.

Nothing in section 2c is left for him to decide.

**The review app's side answered on 8 December, and it changes two things above.**

- **Zero listening time does not prove a stop was not heard.** `clip_played_seconds` counts only
  audio played while that stop is on screen, and a clip runs a few seconds either side of its
  words, so the next stop is often heard in the clip before it. There is also a fault, not yet
  fixed: after the app renews the audio link, no clip plays by itself for the rest of that visit.
  By their count, answers with nothing played are 0.1 to 1.7% in the first 50 minutes of a
  sitting and 3 to 13% after.
- **Checked here on the 57, from the packages and the export:**

    | The stop lies | The clip before it was played | It shows zero too |
    |---|---:|---:|
    | Inside the clip of the stop that reviewer answered just before | 26 | 11 |
    | Within 10 s of that clip, not inside it | 13 | 5 |
    | Elsewhere | 1 | 1 |

    So 26 of the 57 were inside a clip the reviewer did play. For the other 31 no record shows
    the audio was played. The app side's own counts (37 inside, 55 within 10 s) match these.
- **So the never-played rule has three classes, not two** (Mukul's first "yes" was given
  before this was known; he confirmed the three classes later on 8 December): played on its own screen in any of the
  reviewer's answers; not played there but inside a neighbouring clip that reviewer played,
  counted and marked so; neither, kept out of the figures and sent back. The build should also
  check that enough of the neighbouring clip was played to reach the stop.
- **The app never required playing before saving.** Reading listening across all of a
  reviewer's answers to a stop is confirmed as the right reading.
- **"No language" is not always "forgot".** On an unknown stop the language menu offers "Not
  sure", which saves no language, so "not sure" and "never given" look the same in the export.
  The format has no value for it. Mukul asked, in that chat, for a value meaning "not sure of
  the language". Without it, a reviewer who honestly cannot tell stays incomplete for ever. So
  the format change in "To build" has two parts: that value, and the completeness rule. A stop
  marked not sure would be complete and stay under `unknown` in the tables.
- **On the app's side** the list and the nudge wait for Mukul's go-ahead there, and the progress
  change waits for the format change here.

### 2c.1 Chat B, 8 December 2026: the format change, the import and the tables

**Mukul's answers to the two questions 2g left him** (asked with the figures above):

- **A stop with no recorded listening: three classes, with a reach check.** (1) Played on its own
  screen in any of the answers in the chain of the answer that counts: counted. (2) Not played
  there, but it lies inside the clip of the stop that person answered just before, and that
  clip played at least as long as it takes to reach this stop's end from the clip's start:
  counted, and marked. (3) Neither: kept out of the figures in a count of its own, and sent back
  to the same reviewer. The reach check is a lower bound, since a replay also adds seconds.
- **A "not the lecturer" answer is exempt from the language rule.** It completes an `unknown`
  stop without a language.

**Mukul's answers after reading this record, 8 December** (in the chat that merged A and B):

- **The reach check stays strict.** The 8 stops inside a neighbouring clip that fail it, short
  by 0.18 to 5.96 s, stay `not-played` and go back to their reviewers. No tolerance is added.
- **D1 applies to every answer, as built:** records of every version and anyone's answer that
  counts, a supervisor's included. The 313 stops go back to their reviewers for a language.

**Built, tests passing, committed on `compulsory-language`, not pushed:** `dea52b8` (the format),
`8fbdfb3` (tables, estimator, import), `83c127f` (the reach check's boundary, the printout), and
the commit that adds this record. The 7 test modules that use this code pass (208 tests).

**1. The format: answers 1.2** (`contracts/review/`, README item 11).

- `spoken_language` gains `not-sure`, allowed only on a stop labelled `unknown` (rule A10),
  since the app's menu offers "Not sure" only there. Allowing it elsewhere later only adds.
- Rule D1: on a stop labelled `unknown` the answer that counts completes the stop only with a
  `spoken_language`, `not-sure` included; `not-lecturer` is exempt. It refuses no file, applies
  to records of every version and to anyone's answer that counts (a supervisor's too), and lives
  in `scripts/review_contract.py` as `stop_complete` and `language_missing`.
- Six examples: version 3 of the example package adds one `unknown` stop (#0179) for them to
  answer. The index's new `completes_its_stop` says what D1 gives each answer example.
- **The change order (README, Versioning) is at step 1.** Step 2: `review-assistance` re-pins
  `contracts/review/` at `dea52b8` or later; its tests then fail on the six new examples until
  it saves "Not sure" as `not-sure` in answers 1.2, checks A10 and counts progress by D1. No
  package uses anything new, so step 4 asks nothing here. The reader here already takes 1.2.

**2. The import and the tables (`eval-tables/0.2`).**

- A stop row reads every answer in the chain of the one that counts (`supersedes`):
  `answers_given`, `active_seconds_total` and `active_seconds_first` (`active_seconds` is still
  the counting answer's), `played_seconds`, `listening`, `heard_in_clip_of`, and
  `language_given_at` with `language_given_with_clip_played` (the first answer of the chain to
  name the language that counts, 1 being the first answer). `complete` and `language_missing`
  are D1's.
- `listening` takes the three classes. The neighbour is the record that person wrote just
  before any answer of the chain, ordered by parsed time (as text, `38.55Z` sorts before
  `38.5Z`). The reach is rounded to milliseconds: #0572 of Cc. Ādi 4.256-258 played 7.2 s
  against 7.2000000000000455. `not-played` is a new `counts_in`, after timing-in-doubt and
  before not-lecturer. An answer without `clip_played_seconds` is refused; none of the 10,064
  records in the three exports lacks it.
- A lecture row adds `stops_missing_language`, `not_played_stops`, `_words`, `_el_errors` and
  `neighbouring_clip_stops`; `complete` is D1 over every stop. The manifest adds `listening`
  and three rules. `not-sure` never moves a stop out of `unknown`.
- The import counts `not-sure` and the stops missing a language apart from corrections.
- The estimator keeps `not-played` stops outside its figure as counts, and now **refuses a
  `counts_in` it does not know**: before, any value other than the three it named fell through
  to the lecturer's figure.

**Measured on export `2026-12-07T161906Z`**, tables rebuilt in this worktree's copy from
`83c127f` with `--count-unknown-as-heard` (the main checkout's tables and estimate are
untouched):

- Of 9,106 answers that count: 9,049 played their own clip (75 of them only in an earlier
  answer of the chain), 18 were heard in the clip answered just before, 39 have no record of
  being played (`reviewer-04` 37, `reviewer-01` 2; one is also timing-in-doubt and counts
  there). Of the 26 that lie inside a neighbouring clip that played, 8 fail the reach check,
  short by 0.18, 0.34, 0.44, 0.5, 0.98, 1.1, 3.59 and 5.96 s.
- The lecturer's figures lose those 38 stops: English 23,611 words and 1,340 errors become
  23,473 and 1,329; Sanskrit 1,807 and 534 become 1,771 and 531; Bengali 688 and 154 become
  668 and 149. The estimator under 2f's settings: English 5.68% becomes 5.66% (3.34 to 9.60%),
  Sanskrit 29.63% becomes 30.07%, Bengali 22.38% becomes 22.31%. TRIAL export, these lectures.
- D1: 313 stops lack a language, the 344 above less the 31 "not the lecturer". By lecture as
  in 2c, except Cc. Ādi 7.108-109 5 and the evening darshan 12. No lecture is complete. Every
  one of the 313 settles text; none is a "can't tell".
- 548 answers that count replaced earlier ones. At 329 the language that counts arrived after
  the first answer, and at 77 of those no clip played on the answer that gave it.

**Left for the merge and after:**

- Tables 0.2 carry a `counts_in` value chat A's screens have not seen. Whoever merges this
  branch after A checks A's readers of `counts_in`.
- In this worktree's copy, `eval/2026-12-07T161906Z/sde/` was built from the 0.1 tables and is
  stale; make it again with `scripts.eval_export_sde` after the merge, with the main checkout's
  tables and estimate.
- The 39 stops to send back are the stop rows whose `listening` is `not-played`. Sending them
  back is the app's (point 3).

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

## 2e. Update, 8 December 2026: steps 0, 4 and 5 (Fresh 1)

**Decided by Mukul, 8 December:** `.venv-eval` may be made with section 6's packages; NVIDIA's
file may be kept under `third_party/`. Asked again once the file was read, because each went
beyond the one changed line first agreed: the player plays **both channels** (as fetched it played
their mean, measured on an arrival-address clip), and the stylesheet is **served from this
machine** (as fetched it came from `cdn.jsdelivr.net`, against rule 9). He chose both. Later the
same day, a third: the stops table **sorts and filters columns with empty values** (as fetched,
sorting `folded_letter_errors`, `near_indic`, `confidence_min` or `published` answered HTTP 500
and the table silently stayed as it was). All in `third_party/speech_data_explorer/PROVENANCE.md`.

**Step 0, section 10's questions answered:**

| Question | Answer, 8 December |
|---|---|
| May `.venv-eval` be made? | Yes. Made from Python 3.11.4, holding section 6's packages less boto3 and braceexpand (only its S3 paths use them): dash 4.5.2, dash_bootstrap_components 2.0.4, kaldialign 0.12.0, librosa 0.11.0, numpy 2.4.6, pandas 3.1.2, plotly 7.2.0 |
| Does `kaldialign` install? | Yes, from a wheel |
| Does `meeteval` build? | **No.** See step 5 |
| Do the listening copies match? | Yes: all ten hash to their `clips.json`, as in 2d. Cc. Ādi 7.108-109 is the one mono lecture |
| Does the explorer start on ten rows? | Yes, listening on 127.0.0.1 only, its page naming no outside address |
| A newer export? | No: `2026-12-07T161906Z` is still the newest in the bucket |

**Step 4 is built; tests pass (7, in `.venv`); nothing committed.**

- `third_party/speech_data_explorer/`: the file at NeMo commit `db3dce2031bd`, its Apache-2.0
  licence, Bootstrap 5.3.6's stylesheet and MIT licence, and `PROVENANCE.md`, which lists every
  changed line and the hashes before and after.
- `scripts/eval_export_sde.py` (`.venv`) writes `sde/` inside the tables folder.
  `scripts/eval_sde.py` (`.venv-eval`) starts the explorer, prints what its screen does not
  say, and refuses a file whose hash is not the recorded one.

```
.venv/Scripts/python.exe -m scripts.eval_export_sde
.venv-eval/Scripts/python.exe -m scripts.eval_sde                  # http://127.0.0.1:8050/
.venv-eval/Scripts/python.exe -m scripts.eval_sde --no-reference
```

**Where it differs from section 6 as written:**

- **Two files, split by reference text, not by answer.** 1,155 stops have a settled text with no
  words: 795 "not the lecturer", and **360 of the lecturer's stops where the reviewer settled no
  words**, every ElevenLabs word there invented. Both go to `no-reference.json` with
  `why_no_reference`; it opens with `--no-reference`.
- Names: `strict_wrong`, `strict_missing`, `strict_extra` for section 6's `our_wrong` and the
  rest, because they forgive nothing (rule 6); `folded_letter_errors` for `letter_errors`.
  `language` is the stop's `counted_as`; `package_language`, `trial_answer`, `counts_in`,
  `published_present` and `words_start_in_clip` are added.
- `pred_text_published` is empty at the 1,010 rows whose stop has no published words, so the
  explorer counts them missing from the published text where the tables count nothing.
- Section 6's "no per-row audio offset" is wrong at that commit: it reads `offset` (lines 2750,
  2870). One clip per stop is still the right input: an offset loads the whole lecture per click.

**Measured on export `2026-12-07T161906Z`:**

- 9,764 stops: 7,948 in `manifest.json`, 1,155 in `no-reference.json`, 660 settle no text (624
  open, 34 needing a decision, 2 verse answers), 1 verse check with no ElevenLabs version.
- The explorer's own `kaldialign` count of `text` against `pred_text` equals
  `strict_wrong + strict_missing + strict_extra` on all 7,948 rows. No row holds an id.
- Through the page's own callbacks on 127.0.0.1: filtering `{language} = sanskrit`, `bengali` and
  `english` returns only that language (80, 14 and 668 pages of ten); selecting a row sends its
  clip as two channels at 44.1 kHz, sample for sample the FLAC. Playback in a browser was not
  seen from this chat (the browser extension was not connected).
- **Its summary WER pools every row across languages**, which rules 1 and 4 forbid as a
  figure. The vendored file still shows it; the launcher's note says to read it as a count.

**Step 5: MeetEval does not build here; its fallback is recorded and nothing more was done.**
`pip install "meeteval[cli]"` in `.venv-eval` failed in 34 seconds: 0.4.3 is still source-only and
its Cython extensions need "Microsoft Visual C++ 14.0 or greater", which this machine lacks (no
`cl.exe`, no Visual Studio installer). `.venv-eval` was left unchanged. Section 7's fallbacks,
in its order, with what is known of each:

1. The in-browser notebook at <https://fgnt.github.io/meeteval_viz/>: not checked. It may be used
   only once it is shown to send nothing out.
2. The Linux subsystem: present, but with no distribution installed, and WSL2 cannot start
   because virtualisation is off in the firmware. A WSL1 distribution, or turning virtualisation
   on, is a change to this machine and Mukul's to make.
3. The tape view in our own Errors page (slice 7, Fresh 3). Needs nothing installed.

Microsoft's C++ Build Tools would make (or not) the native build; a multi-gigabyte install, not
tried. `scripts/eval_export_meeteval.py` is not written.

## 2f. Update, 8 December 2026: step 8, the estimator (Fresh 2)

**Built, tests passing, nothing committed:** `scripts/eval_estimate.py` (41 tests in
`tests/eval_estimate/`). It runs in the existing `.venv` and reads the tables only.

```
.venv/Scripts/python.exe -m scripts.eval_estimate data/reference/review/eval/2026-12-07T161906Z --owner-trial count --claim these-lectures
.venv/Scripts/python.exe -m scripts.eval_estimate --check-interval
```

It writes `estimate.json` beside the tables (`eval-estimate/0.1`), naming `stops.jsonl`,
`lectures.jsonl` and `manifest.json` by their hash; `languages.json` is not read. It refuses to
write over an estimate made from other tables, decisions or code without `--replace`. The
module's first lines are the reference for the method.

**Mukul's decisions, asked and answered in this chat on 8 December:**

- Count a stop labelled `unknown` under the language its reviewer heard: **yes** (as in 2c).
- The trial accounts are `mukul` and `mukul-dualite`: **yes.** `TRIAL_IDS_CONFIRMED` in
  `scripts/eval_tables.py` is still False and the tables' manifest still says so; changing it
  changes that file's hash, so it is left to whoever next rebuilds the tables.
- His own trial answers count for measuring: **yes.** 7,632 of the 23,611 English words in the
  figure rest on them.
- The first claim is about **these ten lectures**, not the archive. Asked for the archive, the
  estimator gives no rate and says the lectures were not a random draw.

**The method, in four lines.** The rate is total errors over total words, added up over lectures;
an error is the import's `el_errors`. Only `counts_in = lecturer` stops feed it. The interval
takes the lecture as the unit: the spread comes from leaving each lecture out in turn, with a t
value on lectures minus one, worked on the logarithm of the rate. No rate under 100 words; no
interval under 3 lectures (a choice, not a measured cliff).

**The interval on made-up lectures whose true rate is set** (2,000 sets a row; the table is in
every `estimate.json`). It claims 95% and held the true rate 91.4 to 94.7% of the time, lowest
where lectures are tiny and unequal. Without the logarithm: 89.0 to 94.4%. The usual interval
that takes the word as the unit: 18 to 45%.

**Lectures answered in part count for the words heard and are not scaled up.** Measured, and not
as assumed: two have an unheard end (Cc. Ādi 3.19-21 answered to minute 28 of 41, 7.108-109 to
minute 14 of 22), and two have holes only (4.231-233, 9 of 619 stops; the evening darshan, 2 of
1,687). On the six whole lectures the first 65% of the tape ran from 1.0 point under to 2.4
points over the whole lecture's English rate, so a first part is not the lecture.

**Figures, export `2026-12-07T161906Z` (a TRIAL export), ElevenLabs against what was said:**

| Language | Rate | Interval | Errors / words | Lectures | Share of the lectures' words in the figure | If "both are right" errors are taken off |
|---|---|---|---|---|---|---|
| English | 5.68% | 3.36 to 9.58% | 1,340 / 23,611 | 10 | 79.9% | 4.99% (162 errors) |
| Sanskrit | 29.63% | 23.11 to 38.00% | 534 / 1,802 | 9 | 55.7% | 22.64% (126 errors) |
| Bengali | 22.38% | 15.03 to 33.34% | 154 / 688 | 9 | 86.6% | 21.66% (5 errors) |

Whole lectures only: English 4.27% (6 lectures), Sanskrit 26.78% (5), Bengali 20.64% (5). Odia
(44 words) and `other` (2) have too few words; `mixed` (350 words) and `unknown` (1,133) get
counts and no rate. Sanskrit and Bengali carry no pass mark. English without the evening
darshan is 4.66%: that one lecture, answered by one reviewer, moves the figure a full point.

**Found by reading the stops, and not settled:**

- **"Both are right" is charged to ElevenLabs.** The import settles such a stop as the published
  words, so `Chaitanya` for `Caitanya` is an error although its reviewer accepted it. The figure
  keeps the import's count (rule 6); the last column above is the labelled second count. Which
  is the rate is Mukul's decision, the same one as "which spellings count as equal".
- 35 typed fixes are longer than the 12 words a stop may hold (127 errors, all languages; 31 by
  one reviewer). A fix that runs into the next stop's words charges ElevenLabs twice. Not measured.
- One trial answer is a note typed into the answer box (Cc. Ādi 9.46, stop 0046).

**Columns the tables do not have, which the estimator needs or should have:**

1. Each stop's chance of being asked, or one field per lecture saying whether every agreed piece
   was asked. All ten packages ask every piece, so no weight is needed today; the estimator
   refuses a lecture whose stop counts look like a sampling package, from the kinds alone.
2. Whether a stop was heard at all (2c). Such stops are in the figures today.
3. Why a published word is in no stop. `review_package.unasked_agreed` knows; the tables hold
   only the count (4,455 English words, 15%).

**Not built:** no screen shows the figure (Fresh 3). `languages.json` still says "estimator not
built", because the tables' columns were not to change in this chat.

## 2g. Update, 8 December 2026: Fresh 3 and section 2c run side by side, each in a worktree

**Decided by Mukul, 8 December:** Fresh 3 (chat A) and section 2c (chat B) run at the same time,
each in its own git worktree. Then a half-finished edit in one cannot break the other's tests (as
`eval_tables.py` was broken at 01:39 that night), and one chat's commit cannot sweep up the
other's files. Fresh 4 waits for both. Fresh 1 and Fresh 2 are committed (`927adcf`, `23e755b`).

| Chat | Folder | Branch | Work |
|---|---|---|---|
| A | `C:\Users\Mukul\code\personal-projects\lecture-archive-eval-app` | `eval-app` | Steps 6 and 7: Overview, Lectures, Stops, Errors |
| B | `C:\Users\Mukul\code\personal-projects\lecture-archive-language` | `compulsory-language` | Section 2c: the format change, then the import and the tables |

Both branch from `import-counts-only-what-was-heard` at the commit that adds this section, and
merge back into it, A first.

**What a worktree lacks, and how it is given it.** Git ignores `data/reference/` and the
environments, so a new worktree has neither. Directory junctions supply them (no administrator
rights needed):

- Both: `.venv` and `.venv-eval` are junctions to the main checkout's. Run
  `python -m scripts.<name>` from the worktree's own folder, so that its own code is imported.
- A: `data/reference` is one junction to the main checkout's. A reads the tables, `estimate.json`
  and the clips, and writes nothing there.
- B: `data/reference` is a real folder. Every folder in it except `review` is a junction; the
  loose files at its top are bake-off material the review code does not read, and are left out.
  `review` is a copy (about 80 MB) except `review/clips`, which is a junction. So B can rebuild
  the tables in its own `review/eval/` without touching what A reads. The main checkout's tables
  are rebuilt only after B merges.
- Neither has the original lecture audio or the untracked lecture folders under `data/lectures/`.
  Only `eval_clips` reads them, and the clips are already cut.

**Rules for both chats:**

- Commit only your own files, by name. Never `git add -A`.
- Never run `git clean -x` and never delete a junction's contents: the target is the main
  checkout's data. When a worktree is finished, remove its junctions first (`cmd /c rmdir <link>`
  removes the link, not its target), then `git worktree remove`.
- Record your work in this file with a small edit, never a rewrite: A as a new section after this
  one, B inside section 2c under a heading of its own. The two then merge without a conflict.
- Do not push without Mukul's word.

**Chat B need not ask Mukul the two questions section 2c had left to him: he answered both on
8 December in the discussion chat.** Yes to the three classes for a stop nobody played (26 of
the 57 lie inside a neighbouring clip the reviewer did play), and yes to exempting a "not the
lecturer" answer from the language rule (31 of the 344). The "not sure of the language" value he
asked for is part of the format change.

## 2h. Update, 8 December 2026: steps 6 and 7, our app (Fresh 3, chat A)

**Built, tests passing, committed on `eval-app`, not pushed:** `scripts/eval_app/` with the
Overview, Lectures, Stops and Errors pages. `views.py` turns the tables into page content and has
38 tests (`tests/eval_app/`, run in `.venv` with `-m unittest`, as there is no pytest there).
`app.py` is the Dash layout and callbacks, checked by hand. Nothing is written to `data/reference`.

```
.venv-eval/Scripts/python.exe -m scripts.eval_app.app          # http://127.0.0.1:8060/
.venv/Scripts/python.exe -m unittest tests.eval_app.test_views
```

**What each page shows:**

- **Overview:** one card each for English, Sanskrit and Bengali. Each card gives the
  estimator's rate and 95% interval, errors and words, lectures, the share of the lectures' words in
  the figure, the words resting on the owner's trial answers, whole lectures only, and the "both
  are right" second figure, labelled. Then what stays outside the figure and what the claim
  leaves out, as `estimate.json` words them. Odia, `other`, `mixed` and `unknown` are listed with
  counts and the reason they have no rate. The page also gives how to read the figure, the
  interval check on made-up lectures, the rules the estimate was made under, and the checks. With
  no `estimate.json` the page says "No figure yet" and why, with the counts that exist.
- **Lectures:** each lecture and language: stops done, complete, whole or part, words heard and
  their share, the lecturer's words and errors, the lecture's own rate (no rate under 100 words,
  none for `mixed` and `unknown`, "No answers yet" with no answers), and the language's figure
  with that lecture left out.
- **Stops:** all 9,764 stops. Lists for language, lecture and where a stop counts; columns
  filter and sort in the browser. A click opens the stop: what was said, ElevenLabs's words and
  the published words, each written word marked against what was said with diacritics intact,
  its clip, and its facts, the import's count beside the strict split.
- **Errors**, per language, over the lecturer's stops behind the figure: most-confused word pairs
  (with "reader accepts" where the scorer's romanisation rule would forgive), invented and
  missing runs, each row opening its first stop. Then **errors along one lecture**, MeetEval's
  fallback: every stop at its place on the tape, the lecturer's stops by error count and
  coloured by language, and lanes below zero for "not the lecturer", "timing in doubt" and
  "nothing settled". Unanswered stretches are shaded and listed as gaps, the share of the tape the
  stops and the settled stops cover is given, and so is any stop past the end of the audio. A
  click opens the stop with three neighbours either side, ElevenLabs's words marked. Key terms are
  step 10 and are not here.

**Redesigned the same day, after Mukul found the first layout hard to use.** It now reads as a
monitoring console, not a report. A dark bar holds the four pages, the TRIAL mark and the
export. The pickers sit in one row above what they scope. Figures go in tiles, one chart answers
each question, and a stop opens in a panel on the right, so the list it came from stays in view.
Colours are the dataviz skill's checked palette (English blue, Sanskrit orange, Bengali aqua,
every other language grey), always beside the language's name.

- **Overview** leads with the finding as its title. Under it are the three language tiles, an
  interval chart (each figure, its 95% interval and every lecture's own rate on one axis) and a
  segmented bar per language. Each bar shows where the language's words went: in the figure, in
  no stop, in stops nobody settled, timing in doubt, no ElevenLabs version, or the owner's trial
  left out. `views.coverage` refuses parts that do not add up to the lectures' words.
- **Lectures** is one row per lecture with a column per language. Each cell gives the rate, a
  bar, errors in words, and how many points the lecture moves its figure. Links open the
  lecture's stops and its tape. The full per-language table is kept below, folded.
- **Stops** gains filters for the answer and for stops with errors. Lecture names are short
  (`BG 3.37`, `Cc. Ādi 3.19-21`), and `?lecture=` preselects one.
- **Errors** has tiles for stops, the import's errors, and the wrong, missing and invented words.
  The tiles span every lecture. The lecture picker sits in the tape panel's own header, because
  it scopes the tape alone.

**Every label explains itself.** Mukul asked for this after reading the stop panel. A dotted
underline marks a label or code that explains itself on hover or keyboard focus. This covers every
fact, chip, text line and mark in the stop panel, the Overview tiles, the Lectures headings, the
Stops columns and the Errors tiles. The wording lives in `views.FIELD_HELP`, `CODE_HELP` and
`STOP_COLUMNS`, and the codes follow `contracts/review/README.md`. `load` refuses tables holding a
kind, state, answer or role with no explanation, and a test holds `CODE_HELP` to the review
contract's whole vocabulary. A new answer kind from section 2c therefore stops the app with a
message naming it, rather than showing an unexplained code.

**Where it differs from section 8 as written, and why:**

- **Every mark, pair and run comes from the strict alignment** (`word_errors.align` over the
  import's tokens), because the import's own count (`score`, `difflib`) gives a total, not a
  word-by-word account. Pages say "strict" wherever this is shown. On start-up the app works out
  every settled stop's strict split from the texts the tables store, and refuses to start if one
  is not the tables' `el_wrong`, `el_missing`, `el_extra`.
- **The app refuses an estimate not made from these tables:** the three tables' hashes, the
  export's name, and every lecture's errors and words against `lecturer_el_errors` and
  `lecturer_el_words`.
- **A clip plays only if its window in `clips.json` is the stop's window** (within 1 ms).
- **The exported reviewer id appears nowhere**, as rule 11 says: `mukul` is a name. Roles, and
  "owner's trial" or "team" per stop, are shown.
- `languages.json` is not read; its "estimator not built" is out of date, and the estimate is
  the source.

**Measured on export `2026-12-07T161906Z`:**

- The strict split from the stored texts equals the tables' on all 9,103 settled stops that have
  an ElevenLabs version. The check takes about 3 s.
- The estimate's per-lecture errors and words equal the lecture table's in every language, and
  all 9,764 clip windows equal their stops'.
- 27 texts (20 settled, 4 ElevenLabs, 3 published) cannot be marked word by word, because the
  text rules work across words there (a bracketed verse reference, `s-` read as `is`). Those
  lines are shown as counted, folded, and say so.
- English: 6,973 stops behind the figure; 581 wrong words in 475 different pairs, which is the
  table's strict wrong count; the most frequent pair is `caitanya` written `chaitanya` (19 times).
- Through the app's own callbacks on the real tables, every page and click answers. The full
  stop list is 5.4 MB and comes back in 0.3 s. The English Errors page takes about 4 s the first
  time and is then kept. A clip comes back as `audio/flac` with range requests. Every response
  carries `no-store` and a policy allowing nothing from outside, and the page names no outside
  address. plotly.js is served from this machine. The outside addresses inside it belong to map
  and Chart Studio features these pages do not use, and the policy blocks them.
- **Seen in Chrome** after the redesign: all four pages, a stop opened from a row and from a tape
  dot (with its neighbours), and a clip loaded in the page (FLAC, range request answered 206,
  7.3 s). The console showed no errors on any page.

**Found and fixed before commit:** the "both are right" line gave the second figure's remaining
errors as the errors taken off (English said 1,178; it is 162). A test now pins both numbers.

**Manual check:**

1. Run the first command above; it prints the agreement check, then the address.
2. Overview: English 5.68%, interval 3.36% to 9.58%; Sanskrit 29.63%; Bengali 22.38%. The orange
   TRIAL line is at the top of every page.
3. Stops: pick Sanskrit, click a row; the stop opens on the right with the three texts marked,
   and the clip plays.
4. Errors: pick a lecture in the header of "Errors along the tape", click a dot; the stop and
   its neighbours open on the right.
5. With a stop open, click another row: the panel moves to it. Click empty page, press Esc or
   click the x: the panel closes. Click the same row again: it reopens, with the player at full
   width.

**Found on the tape, measured, not fixed: missing words a neighbouring stop also counts.** Stop
0185 of the Arrival address (158.78 to 160.13 s) is settled "it is not anything of mine". Stop
0040 (159.62 to 160.18 s) lies inside it and is settled "anything of", and 0186 starts 0.1 s
later with "mine". ElevenLabs wrote those words in 0040 and 0186, so they count as correct there
and as three missing words in 0185. This is the double charge 2f names for fixes over 12 words,
and here it happens with a fix of six. 1,443 of the 6,973 English stops behind the figure overlap
another such stop in time. How many of the figure's missing words are counted twice in this way
lies between two measurements, neither exact:

- **At most 150 English, 15 Sanskrit, 0 Bengali.** These are missing words that ElevenLabs wrote
  in a stop overlapping or within 0.5 s. This is a ceiling, because a common word in a neighbour
  matches by chance too.
- **At least 19 English.** These are runs of two or more missing words found in the same order in
  one stop that overlaps in time. It misses 0185 itself, whose run is split over two neighbours.

English has 1,340 errors, so the share is between about 1% and 11%. The import's count is the
figure's (rule 6), so the app shows the count as it is. Whether the import should stop counting
these words twice is Mukul's decision, along with "both are right".

**Still open:** two of the three decisions in 2f (which "both are right" figure is the rate,
which spellings count as equal); `TRIAL_IDS_CONFIRMED` is now set (2i). Whether the stop list
should be sent in pages from the server once later exports hold far more stops.

## 2i. Update, 8 December 2026: chat A and chat B merged

Merged on a branch of its own, `eval-merge`, in chat A's worktree: `eval-app` (2h) first, then
`compulsory-language` (2c.1). Git merged the two without a conflict. Two commits follow the
merge.

- **The app reads tables 0.2.** It had refused them by their format, and the guard 2h built
  would have stopped it on `not-played`. `not-played` now reads "nobody played it", with its
  explanation. It has a lane on the tape and its own part ("nobody played them") in where a
  language's words went, without which that breakdown would not add up and the Overview would
  refuse. The stop panel gains a "Heard" line: its own clip, only inside a named neighbouring
  stop's clip (counted, and marked so), or nobody. A heard language of `not-sure` reads as the
  reviewer's doubt. The app keeps its own copy of `DONE`, since `review_contract` needs
  `jsonschema`, which `.venv-eval` lacks; a test holds the two equal as sets. 40 tests.
- **`TRIAL_IDS_CONFIRMED` is True:** Mukul confirmed the list on 8 December.

**Rebuilt from the committed merge, not a dirty tree**, into the main checkout's
`data/reference` (the worktree reaches it by a junction): the tables with
`--count-unknown-as-heard`, the estimate with `--owner-trial count --claim these-lectures`, and
`sde/`. They agree with 2c.1 number for number:

| | English | Sanskrit | Bengali |
|---|---|---|---|
| Figure (95% interval) | 5.66% (3.34 to 9.60%) | 30.07% (24.01 to 37.65%) | 22.31% (14.81 to 33.61%) |
| Errors over words | 1,329 / 23,473 | 531 / 1,766 | 149 / 668 |
| Words nobody played | 138 | 36 | 20 |

Listening: 9,049 own clip, 18 a neighbouring clip, 39 not played (38 counted so, one is timing
in doubt). 313 stops lack a language, and no lecture is complete. The explorer's rows carry
`counts_in` as a field, so its 38 `not-played` stops are there and labelled. Every lecture's
tape builds with no timing problem. The 0.1 tables were copied aside before the rebuild, outside
the repository.

**Then, with Mukul's word for each step:** the discussion chat's edit to 2c and 2g was committed
unchanged (`7973cf8`), and `eval-merge` merged into `import-counts-only-what-was-heard` without a
conflict (`909f85d`); the text joins where 2g ends and 2h begins. The 15 affected test folders
pass there. Both worktrees are removed: their 17 junctions were unlinked first, with the main
checkout's linked data counted before and after (unchanged). Chat B's folder is left empty,
held open by a process, and can be deleted once that is closed. The app now runs from the main
checkout. Pushed at Mukul's word.

## 2j. Update, 8 December 2026: a whole-lecture view, and MeetEval seen working (chat A)

Mukul asked four things while using the app. The full write-up, with every table, is the
research page `research/docs/evaluation/lecture-view-2026-12-08.md`. In short:

- **A stop measures only its bold words.** Stop 0083 of the Arrival address settles one word,
  "disheartened". The sentence around it is settled by seven neighbouring stops. The stop panel
  says neither, and drops the context the reviewer saw.
- **Some errors exist only between stops.** At 4:41 of the same lecture, stops 0080, 0081 and
  0221 count "you have" twice: ElevenLabs is charged 2 words it wrote, and the published text 5
  where 2 is fair. This is a second case of the double count found in 2h. Its fix is in the
  tables and stays Mukul's decision.
- **The panel's "Its neighbours on the tape" list does not work** as a view of the lecture: one
  row per stop, ElevenLabs's words only, no answers, and its rows open nothing.
- **MeetEval's viewer was seen working in Chrome**, on its own examples, and its source and
  `setup.py` were read. It is the wrong fit for a lecture view: it re-matches words itself,
  counts any word with no reference beside it as an error, and shows one word per box and one
  system per page. Installing it needs a C++20 compiler on Windows. Section 7 stands as
  written, but its viewer is no longer the planned whole-lecture view.

**Proposed instead: a Lecture page of our own.** The Tape page grows into it: the tape becomes a
strip at the top with a draggable selection, and below it the lecture runs as text. The text is
what was said, each stop's words outlined, one system's errors marked by a switch, words never
asked in grey, overlapping stops outlined in red. Clicking a word opens the stop panel. Three
ideas come from MeetEval (MIT): the selection strip, the view held in the page address, and lines
joining words where the order differs. The stop panel's own fix is to show the bold words in
their context and say which stops settle the words around them.

Mukul agreed with this reading on 8 December and asked for it to be written down first.
**Nothing is built.** Decisions for him, as listed in the research page:

1. our own Lecture page rather than MeetEval (to confirm);
2. whether the Tape page grows into it, or it gets a button of its own;
3. what was said as the running text, with a switch for whose errors are marked;
4. never-asked words shown in grey;
5. the stop panel shows the bold words in context, and the neighbours list goes;
6. whether to still see MeetEval with our data, and how;
7. the double count itself, open from 2h.

**Later the same day.** Forking MeetEval was looked at and is not easier: its viewer is a
JavaScript file as large as the whole app, on a data model we would replace, and its C++ serves
only its own word matching, which a one-speaker lecture with stops already lined up does not
need. We build in Python (Dash) with a little JavaScript. The research page's section 8 has the
reasoning. Mukul asked that decisions 2 to 7 rest on evidence rather than preference; the
research page's section 7 says what evidence each needs.

### How to proceed

Four steps, each in its own chat, in this order. Nothing is pushed until Mukul says so; before
any push, check the commits for the names of other projects (the repository is public).

**Step 1. Written down (this chat, done).** The research page and this section, committed.

**Step 2. Gather the evidence (a fresh chat).** Paste:
"Read `docs/plan-evaluation-dashboard-2026-11-29.md` section 2j, 'Step 2', and
`research/docs/evaluation/lecture-view-2026-12-08.md`. Then do Step 2."
That chat uses the `evidence-backed-research` skill and answers these questions, measuring
English, Sanskrit and Bengali apart, and reading cases rather than trusting a count alone:

- **E1, for decisions 3 and 7: stops that overlap in time.** Over the ten lectures, count the
  pairs of answered stops whose times overlap, and among them those whose settled texts conflict
  or settle the same words twice. Read at least twenty cases in the packages and sort them:
  the same words counted twice, two different readings of one moment, or no conflict. Give the
  words charged twice to each system, which replaces 2h's range of 19 to 150. Say what rules for
  "what was said" the cases allow; the rule is Mukul's.
- **E2, for decision 4: words nobody was asked about.** Per lecture and language: the package
  transcript's words that belong to no stop, their source, whether they have times, and where
  they lie (runs and their lengths). Explain any difference from `lectures.jsonl`'s
  `words_unasked` (the Arrival address has 149 against 151); do not assume one.
- **E3, for decision 5: the context around a stop.** Whether every stop in every package carries
  words before and after, counted by package version. How the review app draws a stop, read in
  its own code.
- **E4, for decision 2: how other viewers lay out an overview and the text.** MeetEval (already
  seen), the Speech Data Explorer in `third_party/`, the alignment report of the standard scoring
  tool (`sclite`), and one or two transcript editors with a timeline. Read at source or in their
  documentation.
- **E5, for decision 6: MeetEval's in-browser notebook.** Open it in Chrome, give it a made-up
  file of three segments (never real data), and list every outside address it contacts.
- **E6, for the build: the whole lecture's audio.** Where each package's listening copy is on
  disk, its format and size. Locate and measure only; serving it is building.

Rules for that chat: write nothing into `data/reference`; keep measuring scripts in the
scratchpad and put each one's code or command in the write-up, so the numbers can be rerun; at
most two helper agents at once; leave the app on port 8060 alone; commit only its own files, by
name. It writes `research/docs/evaluation/lecture-view-evidence-<date>.md`, answer first, with
its link list from `link_audit.py`, lists both in the evaluation index and the site's nav, and
adds a pointer under this section.

**Step 3. Mukul decides** decisions 1 to 7 from that evidence, in the research chat or the
discussion chat. The answers are recorded here.

**Step 4. Build (a fresh chat).** It reads the research page, the evidence page, this section
and Mukul's answers, loads the `ui-ux-design` skill, runs the app on port 8061, writes tests
first in `views.py`, keeps the existing 40 app tests passing, and records its work as a new
section. Slices, smallest first:

1. The stop panel shows the judged words in their context and names the stops that settle the
   words around them; the neighbours list goes.
2. `views.py`: the lecture as running text, with each stop's words, one system's marks,
   never-asked words and overlaps, by the rules decided in Step 3.
3. The page: the text under the strip, the switch for whose errors are marked, and a click that
   opens the stop panel.
4. The strip's drag selection, and the view held in the page address.
5. The whole lecture's audio, with the highlight following it.
6. Lines joining words where the order differs: tried, and kept only if they read better.

**Separately, if Mukul decides to fix the double count:** that changes the figures, so it is
its own chat, tests first. The Lecture page shows whatever the tables count, before or after
that fix.

**Step 2 done, 8 December 2026: the evidence is in
`research/docs/evaluation/lecture-view-evidence-2026-12-08.md`.** In short, on the TRIAL
export `2026-12-07T161906Z`:

- **E1, decisions 3 and 7.** 782 English pairs overlap, and 4 of 36 read at random conflict.
  ElevenLabs's English figure charges 37 to 61 errors twice, plus 22 for words it wrote just
  outside the stop; this replaces 2h's 19 to 150. About 63 heard words are counted twice.
  - Only a typed fix that reaches into a neighbour can be resolved mechanically.
  - Span-edge and copy cases need a flag for a person.
  - A word-order split can be two readings of one moment.
- **E2, decision 4.** 5,320 published words belong to no stop: 17% of English, 45% of Sanskrit
  and 28% of Bengali.
  - 85% of them agree with ElevenLabs's word only after the scorer's folding: capitals,
    punctuation, diacritics.
  - 128 have no time and are counted nowhere.
  - The Arrival address's 149 against 151 is explained.
- **E3, decision 5.** Context cannot be relied on: 2,912 of 5,110 English agreement stops lack it
  on at least one side, by the contract's own rule. The app then shows nothing on that side.
- **E4, decision 2.** The viewers that show time and text together keep one clock, and a long
  text is shown a part at a time or slows down. They do not settle where a page should end.
- **E5, decision 6.** MeetEval's notebook does not run today: every cell fails in its kernel. It
  read no file, and its kernel's own traffic could not be watched.
- **E6.** The listening copies are on disk for the five lectures on package version 2 only.
  **Corrected in 2q:** all ten are on disk and match their packages' SHA-256.

**Step 3 done, 8 December 2026: Mukul's decisions.** A decision sheet put each decision with
its evidence, its choices and a recommendation. He reviewed it in Plannotator, approved it
with no changes, and confirmed in this chat that he accepts every recommendation. The decisions:

1. **Our own Lecture page, not MeetEval.**
2. **The Tape page grows into the Lecture page.**
   - The tape becomes the strip at the top.
   - The text below shows only the stretch selected on the strip, never the whole lecture at
     once. Long text slowed the other tools down: the BBC editor slowed from about 25 minutes,
     and seven of our ten lectures run 24 minutes or more.
3. **The running text is what was said**, each word taken from the stop that settled it. The
   page counts nothing itself: counting is decision 7. The rules, by the routes found in E1:
   - A typed fix that reaches into a neighbouring stop: the word is shown once, in the stop
     that owns it. This is mechanical.
   - The same word at a span edge, in a stop just outside the span and a stop just inside it:
     shown once, and the place marked as settled by two stops.
   - Each text's copy of a word in a different stop, and a word-order difference split over two
     stops: both readings shown, outlined in red, for a person to look at.
   - The switch marks ElevenLabs's errors by default, and the published text's when turned.
4. **Never-asked words are shown in grey**, with a hover that says "never asked" and shows
   ElevenLabs's word. Whether they should have been asked is a later decision about how review
   packages are built, not part of this work. That includes 45% of the Sanskrit text.
5. **The stop panel takes its context from the package transcript**, not from the stop's own
   context words, which are missing on at least one side in 2,912 of 5,110 English agreement
   stops. It names the stops that settle the words around it. The neighbours list goes.
6. **MeetEval is not tried with our data.** The Lecture page takes its three ideas: the
   selection strip, the view held in the page address, and lines joining words where the
   order differs.
7. **The double count is fixed, the exact part first, in its own chat with tests first.**
   - The exact part covers typed fixes that reach into a neighbour, and words written just
     outside the stop. In English that is 37 + 22 errors for ElevenLabs and 33 + 13 for the
     published text.
   - The span-edge and copy routes come later. They need stops built differently, or
     neighbouring stops scored together.
   - By subtraction alone, ElevenLabs's English figure goes from 5.66% to about 5.42%. The real
     figure is whatever the estimator gives when it is run again.
   - Until the fix is in, the English figure is not quoted outside this project.

**Two build notes. These are not new decisions.** They follow from decisions 3 and 4, and the
build chat should check them with Mukul if the data disagrees:

- A span-edge word whose two stops settled *different* text is not "the same word twice". It is
  shown like the red cases.
- The 128 never-asked words with no time have text, so they are placed in text order between
  their neighbours. They cannot appear on the strip.

**Next: two fresh chats, one at a time in the main folder, the build first.** Both commit to
this branch, so running them one after the other keeps their commits apart.

- **Step 4, the build.** Paste: "Read `docs/plan-evaluation-dashboard-2026-11-29.md` section 2j,
  'Step 3' and 'Step 4', then `research/docs/evaluation/lecture-view-2026-12-08.md` and
  `research/docs/evaluation/lecture-view-evidence-2026-12-08.md`. Then do Step 4, slice 1
  first."
- **The double count.** Paste: "Read `docs/plan-evaluation-dashboard-2026-11-29.md` sections 2h
  and 2j ('Step 3', decision 7), and section 1 of
  `research/docs/evaluation/lecture-view-evidence-2026-12-08.md`. Then fix the exact part of the
  double count, tests first."
  - This changes the counting, so the tests come first and must cover both known cases: the
    Arrival address #0185 and #0221.
  - Before writing anything under `data/reference`, that chat asks Mukul two things: how the
    tables are rebuilt (a new version, not over 0.2), and whether the app moves to the new
    tables.

## 2k. Update, 8 December 2026: Step 4, slice 1, the stop panel's context (build chat)

**Built, tests passing, seen in Chrome.** The stop panel now opens with a line "In the
transcript": the stop among the package transcript's words around it, up to six a side, as many
as a reviewer saw. Each run of words has the stop it belongs to written under it. The stop's own
words are bold over "this stop", words no stop asks about are grey over "never asked", and
ElevenLabs's words (outside the trustworthy spans) are italic. A sentence under the line says
what the stop settles and names the stops around it. A neighbour's run is a button: hover says
how it was answered and what was said there, and a click moves the panel to it. The neighbours
list is gone, in the app and in `views` (`tape_window`).

For #0083 of the Arrival address the line reads "it; therefore | you feel #0224 | + #0082 |
disappointed and #0225 | **pessimistic.** this stop | But there is no question of #0226", and
the sentence: "This stop settles the words in bold only. The words before them belong to
#0224, #0082 and #0225, the words after them to #0226. 2 words here were never asked."

**Where the context comes from (decision 5).** The package transcript, never the stop's own
`before` and `after`. The transcript is the published text inside the trustworthy spans and
ElevenLabs's words outside them, every word with its stop. `views.package` reads it only once
its SHA-256 is the one the tables' manifest records, and the panel says why when it cannot.

**A stop the transcript holds no word for.** 945 stops in the ten packages, all word
disagreements where only ElevenLabs wrote words (published empty). Each is shown as a "+" where
it falls. Its place is found from its published version's own neighbouring words, which are the
published text's words either side of it. Measured on the ten packages before choosing:

- 943 of the 945 line up 6 or more of their 12 neighbouring words, each at a single place; one
  lines up 4.
- One, Cc. Ādi 4.231-233 #0462, lines up 1: the published words after it are not where it is.
  Its panel says its place is not known, and its neighbours' sentences name it ("#0462 lies near
  here and could not be placed"). The rule needs 3 words lined up, at one place only.
- Placing by time instead would have put 256 of the 945 somewhere else, mostly one word off,
  because ElevenLabs's clock and the published one differ.

**Also found:** nine stops' own words are split by a word of another stop at a span edge, where
published and ElevenLabs words interleave (Cc. Ādi 4.231-233 #0463 is one). The line shows
each of the stop's words in bold wherever it falls, with the other word between.

**Tests:** 47 in `tests/eval_app`, the 40 before and 7 new, written first and seen failing. They
cover the six-word window and the stop named under each run, the sentence, how each run says its
stop was answered, a stop placed by its published neighbours, a stop that cannot be placed, and a
package that is not the tables' (changed, unrecorded, missing).

**Measured on the real tables (export `2026-12-07T161906Z`):** every one of the 9,764 stops gets
its context except #0462, which says why. In the two longest lectures the first panel takes 0.2
to 0.35 s (reading and checking the package), and later ones 3 ms.

**Seen in Chrome, on port 8061:** #0083 and its neighbours; a run's bubble near the panel's right
edge (it hangs under the whole line and is not cut off); a click on #0082 and #0224 moving the
panel; the same list cell reopening its stop after that; Escape and reopening; a tape dot on
Errors opening the panel with no neighbours list; #0462 and #0463; an ElevenLabs-only stretch
(BG 3.37 #0002); a run opened with the keyboard (Tab, Enter). The panel never scrolls sideways,
and the console showed no errors. One slip was caught there and fixed: the class `context`
was already the top bar's, so the block is `stop-context`.

**Manual check:**

1. `.venv-eval/Scripts/python.exe -m scripts.eval_app.app`, then Stops, lecture "Arrival
   address", type 0083 in the Stop column's filter and click the row 0083.
2. The panel opens with "In the transcript" above "What was said". Hover "+" over #0082: it says
   only ElevenLabs wrote "yourself" there. Click it: the panel moves to #0082.
3. Click the row 0083 again: the panel comes back. Try 0221 for the 4:41 case.
4. Errors, click a dot on the tape: the panel opens, with no neighbours list at its foot.

**Found by Mukul after the commit, and fixed: the Overview was blank.** It drew the top bar and
nothing else, not even the page tabs. Since `074e5a0` (2i), `views.COVERAGE` has had a part
"nobody played them" (`not_played`) that `app.PARTS` gave no fill, so the Overview's callback
stopped with a KeyError. This chat's Chrome check had begun on Stops and never opened the
Overview. The part is now hatched grey, and a test holds every part of `views.COVERAGE` to a
fill in `app.PARTS` (48 tests). All four pages were then opened in Chrome, with no errors in the
console or the server's log.

**Not done:** slices 2 to 6. The 4:41 case now shows itself in the panel (#0221 asks about
"just" and settled "you have just" over #0080's place), but the panel counts nothing: the double
count stays the separate chat's.

## 2l. Update, 8 December 2026: the exact part of the double count (its own chat)

**Built, committed and rebuilt; the app reads the new tables.** Mukul answered the two questions
at the end of this section, and the tables were then rebuilt as 0.3.

**The 0.2 tables of the export `2026-12-07T161906Z` are now in
`data/reference/review/eval-tables-0.2/2026-12-07T161906Z/`**, with their estimate and Speech
Data Explorer export. The evidence page's figures were measured on them.

**The rule.** A settled text can hold words beyond its stop's own words: a typed fix types what
the clip played, and the clip runs past the stop. For each such word:

- **Another settled stop also holds it:** it is taken out of this stop's settled text and
  counted once, in the stop that owns it. Arrival address #0185 typed "it is not anything of
  mine", so "anything of" are left to #0040 and "mine" to #0186. #0221 typed "you have just", so
  "you have" are left to #0080.
- **No other settled stop holds it:** it stays, and each text's own word for it (the word that
  text wrote just outside the stop) is counted beside that text's words. A system is no longer
  charged as missing a word it did write. Arrival address #0206 typed "of it" and keeps "it",
  which both texts wrote just after the stop and no stop asks about.
- **Every settled text goes through the rule**, not only typed fixes. Two verse-confirmed stops
  reach: Cc. Ādi 7.114 #0219 (Bengali) and Cc. Ādi 9.46 #0499 (Sanskrit).

**Where the code is.**

- **`scripts/reaching_words.py`, new.** It uses only the standard library and
  `scripts.transcript_accuracy`, and it imports in `.venv-eval`, so `views.py` can use it.
  - `lecture_reach(package, settled)` gives each stop its `Reached` words: the word's place in
    the answer (`at`), its `side`, the word it stands for in each text (text, the stops holding
    it, index in the package transcript, times), and `settled_by`.
  - `counted()` gives the texts that are counted. `Reached.as_row()` and `from_row()` convert
    to and from the tables' row.
  - **For slice 2:** show a reached word in the stop that `settled_by` names, or in the reaching
    stop when that list is empty. `published.transcript` is the word's place in the package
    transcript. A kept word can be one no stop asks about; it is then heard, in the reaching
    stop.
- **`scripts/review_import.py`.** `reached_words` and `counted_stop`; the import scores the
  counted texts. The results format stays `review-results/0.2`: the contract leaves how the
  numbers are computed to this repository.
- **`scripts/eval_tables.py`, tables `eval-tables/0.3`.** A row's `settled`, `elevenlabs` and
  `published` are now the counted texts. So `views.check_strict` and the Speech Data Explorer
  export agree with the counts by construction. A new field, `reached`, holds the rows above;
  `difference` and the confidences still describe the stop's own words (§4.1).
  `scripts/reaching_words.py` is in `CODE_FILES`.

**How a reached word is found.** This is the method of the evidence page's `e1b_reach.py`, with
three of its defects fixed:

1. **Own words.** The stop's own words are matched to the answer's words, against each text
   separately.
2. **Walking outward.** The answer's words before the first match and after the last are walked
   outward one word at a time, in two streams:
   - the ElevenLabs stream: every stop's ElevenLabs words and the transcript's, in time order;
   - the published stream: the package transcript's published words.

   No word is skipped. The walk stops at a word that differs, or at a word of the stop itself.
3. **Agreement stops.** An agreement stop's ElevenLabs context stops short of a word of a
   word-disagreement or verse-check stop. This is how the package builder cut it
   (`review_package.piece_draft`), so the walk stops there too.
4. **Naming published words.** A published word is named by its index in the package transcript.
   A stop whose published version is not its transcript words is refused.

**The evidence script's three defects.** Each was found by reading the ten stops where the
script and the module disagree. All ten were read, and the module is right in each.

1. **It numbered published words by their place in a list,** which collided with transcript
   numbers. Evening darshan #1483 was called settled twice ("21") and is not. Four stops missed
   the published stop that owns the word, or named the wrong one: BG 3.37 #0232, Cc. Ādi 9.46
   #0267 (the owner is #0923, not #0384) and #0499, and evening darshan #0412.
2. **A second alignment over part of the stop misaligned:** evening darshan #1215 and #0665,
   and BG 3.37 #1364.
3. **The ElevenLabs walk jumped agreed words** in a gap between two ElevenLabs words. BG 3.37
   #0788 ("All can understand it.") was called settled twice with #0084, and Cc. Ādi 9.46 #1051
   was too.

**Measured on the TRIAL export `2026-12-07T161906Z`, in memory, nothing written.** These are the
0.2 tables' rules: unknown stops counted as heard, Mukul's trial answers count, the claim is
these lectures. 66 words reach, in 48 stops: 33 are settled by a neighbour and 33 are kept. No
word is kept by two stops. The build's check against the import passes in all ten lectures,
48 rows change, and the counters still disagree at 7 stops, as before.

| English, behind the figure | ElevenLabs | Published | Evidence page said |
|---|---:|---:|---|
| Errors charged twice, taken off | 31 | 27 | 37 and 33 |
| Errors for words written just outside the stop, taken off | 29 | 19 | 22 and 13 |
| Words heard and counted twice, taken off | 31 | | 37 |

Other languages: Sanskrit, ElevenLabs 0 + 2 and published 2 + 2; Bengali, 1 each, both for a
word written outside; mixed, ElevenLabs 1 + 2 and published 1 + 1.

The estimator, run again in memory:

| Figure | Tables 0.2 | With the fix |
|---|---|---|
| English | 5.66% (3.34% to 9.60%), 1,329 / 23,473 | **5.41% (3.16% to 9.28%), 1,269 / 23,442** |
| English, whole lectures only | 4.24%, 708 / 16,709 | 4.01%, 669 / 16,683 |
| Sanskrit | 30.07%, 531 / 1,766 | 29.97%, 529 / 1,765 |
| Bengali | 22.31%, 149 / 668 | 22.16%, 148 / 668 |

The evidence page's subtraction said about 5.42%. "Both are right" is unchanged: 103 English
stops and 162 errors, still Mukul's to decide (2f); he decided it on 9 December, at the end of
this section. The English figure is still not quoted outside this project. It is a trial export,
and the routes below remain.

**What this does not fix.**

- **A reach that skips or changes a word on the way** stays charged. Evening darshan #1215
  typed "it. You do it here everyday?". In the published text "here." of #0326 stands between
  "it" and "You do it here?", so the walk stops at once.
- **The span-edge, copy and word-order routes:** up to 24 more ElevenLabs errors and 12
  published ones in English (evidence page). They need stops built differently, or neighbouring
  stops scored together.

**Tests.**

- `tests/reaching_words`: 15 tests on real words. They cover #0185 and #0221 with their
  neighbours, kept words, an edge correction that reaches nothing, the #1483 numbering collision,
  BG 3.37 #0788's repeated words, the row round trip, and the refusal. Written before the
  module, but first run once it existed.
  - **Seen failing afterwards, at Mukul's request.** They were run once against a finder that
    returns no reached words, its last line cut to `return {}`. 13 of the 15 failed: 3 at an
    assertion and 10 at a `KeyError` for the reaching stop.
  - **The 2 that passed are right to:** an edge correction that reaches nothing, and the refusal,
    which happens before the cut.
  - The file was then restored from git and matches `be5ff04`.
- `tests/review_import`: 2 new tests, seen failing first, on the BG 3.37 example package of
  `contracts/review/examples/valid`: #0088's answer retyped to reach "lābho" of #0089, and
  #0175's agreement retyped.
- `tests/eval_tables`: 5 new tests, seen failing first: #0088's row texts, `reached` and counts,
  the strict split given back by every row's stored texts, the lecture row against the import,
  and format 0.3.
- Run after the change: these three modules (103 tests) and `eval_app`, `eval_clips`,
  `eval_estimate`, `eval_export_sde`, `review_contract`, `review_dashboard`, `review_findings`,
  `review_package`, `review_publish`, `review_republish` and `word_errors` (226 tests), all
  passing.

**Two questions, asked of Mukul before anything was written under `data/reference`, and his
answers:**

1. **How the tables are rebuilt.** As a new version, not over 0.2.
   - **His answer:** yes, as proposed. Move the 0.2 folder to
     `data/reference/review/eval-tables-0.2/`, keeping the export's folder name inside it, so
     `app.py` can still open it by path. It goes outside `eval/` because the estimator and the
     app take the newest folder there.
   - **Then:** write 0.3, the estimate and the Speech Data Explorer export in the usual place.
2. **Whether the app moves to 0.3.** **His answer:** yes. The Chrome check is on port 8061;
   8060 belongs to another chat and is left alone.

**Done that way, 8 December 2026:**

- **The 0.2 folder was moved,** and all 8 of its files are identical before and after.
- **Tables 0.3** were written from clean code at `cc553ad` with the 0.2 build's command
  (`--source gs://ssggsm-seva-review-dev-exports/exports/2026-12-07T161906Z
  --count-unknown-as-heard`). Then the estimate was run (`--owner-trial count --claim
  these-lectures`), and then `scripts.eval_export_sde`. The written figures are the in-memory
  ones above: English 5.41% (3.16% to 9.28%), Sanskrit 29.97%, Bengali 22.16%.
- **The app reads 0.3,** and still opens 0.2 when given its folder, as Mukul asked:
  `views.OLDER_TABLES`.
  - Both folders carry the same export name, so the top bar names the tables: "tables 0.3", or
    an orange "tables 0.2" whose hover says what 0.2 counts twice.
  - Anything else is refused.
  - 51 app tests pass, the 48 before and 3 new, seen failing first.
- **Seen in Chrome, on port 8061 (restarted):**
  - The Overview gives 5.41%.
  - Arrival address #0185 is "typed-fix, 0 errors, 3 words", and its panel's "What was said
    (settled)" reads "it is not".
  - The console showed no errors.
  - The 0.2 folder, opened by path on a short-lived 8062, gives 5.66% with the orange chip and
    its explanation. That server was then stopped.
- **The panel does not show what was typed.** It shows the text as counted, so the reviewer's
  "anything of mine" is not on it. Only the transcript line shows those words, under #0040 and
  #0186. Showing a reached word once, in the stop that owns it, is slice 2's.

### 9 December 2026: "both are right" decided

**Decided by Mukul in five rounds of questions, after all 191 "both fine" stops that charge an
error were read** (`research/docs/evaluation/both-are-right-2026-12-09.md`). **Nothing is built
yet.** The tables are still 0.3 and the app still shows 5.41%. The figures below were computed
in memory, from the page's readings of the stops.

**The rules.**

1. **Forgiven means recognised.** Nothing is forgiven silently.
   - Each forgiven word keeps its kind (`spelling`, `joined`, `window` or `listed`) and both its
     spellings.
   - It is counted per lecture and language, and the count stands beside the figure.
2. **At a "both fine" stop, a rule in code forgives the safe kinds,** spelling and words joined
   or split, and only where the verse finder (`scripts.verse_match.skeleton`) sees both
   spellings as the same.
   - Vowel changes are left out: `bīja / beja`, `mumukṣu / mumukhyo`, `nāre / nari`,
     `kripa / krupa`, `ahaituki / ahetuki`.
   - The verse-finder test answers Mukul's concern that forgiving such words could make verses
     harder to find. It keeps out `jīveta yāvata / jivetajavata` (`y` against `j`), `manava /
     manavah` (a final `h`) and `jagat / jagad`. Of the 87 pairs read or found, 71 look the same
     to it (121 of 141 times) and 16 do not.
   - It is built test-first from the page's readings. It must recognise them, and must forgive
     none of the 74 errors in "the rest" (rule 7).
3. **A difference the rule does not recognise stays charged, and is listed** as "both fine, not
   recognised", with both spellings, for a person to read.
   - From the readings, 30 spelling and joined errors stay charged this way: English 14,
     Sanskrit 15, Bengali 1. The exact list comes out when the rule is built.
   - The vowel changes among them are 4 Sanskrit errors: BG 3.37 stop 0480, Cc. Ādi 7.114 stops
     0192 and 0197, and Cc. Ādi 3.19-21 stop 0800. Two more stops hold one, Arrival address 0065
     (`kripa / krupa`) and Cc. Ādi 7.114 0202, but they also differ by more than spelling and go
     back with "the rest".
   - A reader may accept a pair from this list onto the word list (rule 4), under rule 5.
4. **A word list of accepted spellings is forgiven at every stop, whatever the answer.** Mukul
   asked for "a group of words which can be forgiven at any point of time".
   - **Review figures only.** The bake-off scorer (`scripts/transcript_accuracy`) is not changed,
     so no earlier figure moves.
   - **Each word it forgives is labelled `listed`.**
   - **It starts from a draft:** the archive's 100 key terms (`data/reference/keyterms-100.txt`,
     hyphenated ones split, 101 words), each with every spelling of it in the 100 published
     transcripts. 38 have a published spelling that is charged today and 63 do not.
   - **Six pairs from the reviews** are added: `cetana / chetana`, `mahājana / maha jana`,
     `vikacita / vikachita`, `bona fide / bonafide`, `alright / all right`, `mad man / madman`.
   - **Removed as other words that only look alike:** `may` (matched to `māyā`), `bed` (`Veda`),
     `bābā` (`bhāva`), `sang` and `saṅgha` (`saṅga`), `bhagavattā`, `seeks`, `we'd`. Mukul: an
     English `may` and a Sanskrit `māyā` are different words.
   - **`sraddha` becomes two entries,** `śrāddha` (the rite) and `śraddhā` (faith), because an
     entry names one word.
5. **A pair goes on the list only if all four hold** (Mukul chose all four):
   1. the verse finder sees both spellings as the same;
   2. neither is an ordinary English word. An English word list warns and the person decides.
      The verse finder cannot catch this: to it `may` and `māyā` are both `m`. This needs a
      public English word list in the repository, its licence checked first;
   3. the word appears in at least 2 of the 100 published lectures;
   4. a supervisor or Mukul accepts it, and the entry records who, when and the evidence (times,
      lectures, the verse finder's result). Removing an entry is recorded the same way.

   Each set of figures names the list version it used, in the tables' manifest, as the text
   normalisation is recorded now.
6. **Window errors are forgiven now, labelled `window`.** A text wrote the word just outside the
   stop: ElevenLabs wrote `Krishna prema`, and `prema` fell after the stop's end. English 9,
   Sanskrit 46, Bengali 3. The stop edges are fixed later, at every stop, and that fix replaces
   the label.
7. **"The rest" goes back to the same reviewer.**
   - These are the 56 "both fine" stops whose texts differ by more than spelling: 38 English and
     18 Sanskrit, 93 words, 74 errors.
   - Until they are answered again they sit out of the figure, in their own count, like the
     stops missing a language.
   - They were answered by Mukul (trial) 20, reviewer-06 25, reviewer-02 6, reviewer-04 4 and
     reviewer-01 1.

**The figures, in memory, on tables 0.3.** Rate, 95% interval, errors over words. A TRIAL export.

| Rule | English | Sanskrit | Bengali |
|---|---|---|---|
| Today: every difference charged | 5.41% (3.16 to 9.28%), 1,269 / 23,442 | 29.97% (23.98 to 37.46%), 529 / 1,765 | 22.16% (14.77 to 33.24%), 148 / 668 |
| **The rules above** | **4.77% (2.52 to 9.04%), 1,116 / 23,382** | **24.08% (18.17 to 31.90%), 417 / 1,732** | **21.56% (14.31 to 32.46%), 144 / 668** |
| Every spelling read forgiven, no verse-finder test, no list (rule D on the page) | 4.73% (2.49 to 9.00%), 1,107 / 23,382 | 23.27% (17.20 to 31.48%), 403 / 1,732 | 21.41% (13.99 to 32.75%), 143 / 668 |
| Not chosen: the rule only suggests list entries | 5.08% (2.86 to 9.01%), 1,187 / 23,382 | 25.40% (19.52 to 33.06%), 440 / 1,732 | 21.71% (14.37 to 32.79%), 145 / 668 |

- **The list barely moves today's figures.** It forgives 26 errors, 24 of them `Caitanya /
  Chaitanya`, and 20 of the 26 sit at "both fine" stops that are forgiven anyway. Only
  one-for-one word pairs were counted.
- **Its value is the next export, and consistency.** The published transcripts spell one word
  many ways: `Kṛṣṇa` 3,227 times and `Krishna` 634, `Caitanya` 273 and `Chaitanya` 43,
  `bhajana` 93 and `bhajan` 58, `Ṭhākura` 140 and `Thakur` 24. English too: `bona fide` 106 and
  `bonafide` 30, `all right` 125 and `alright` 102. Whether ElevenLabs is charged depends on
  which spelling that transcript happened to use.
- **The English figure is still not quoted outside this project.**

**To build, each a separate step with Mukul's OK, tests first:**

1. the rule, the list file with each entry's record, and the labels and counts in the tables, as
   a new tables version, the way 0.3 was;
2. the English word list, after its licence is checked;
3. a "sent back to you" list of the 56 stops. It belongs in the review app, and
   `review-assistance` is not changed from here (§3 rule 13).

**A separate discussion, not started here:** Mukul noted that the corpus could become a
repository of its own, with a retrieval (RAG) system.

## 2m. Update, 8 December 2026: Step 4, slice 2, the lecture as running text (build chat)

**Built, tests passing, committed and not pushed. No page shows it yet: that is slice 3.**

`views.lecture_text(tables, lecture, marks="elevenlabs", start=None, end=None)` gives a lecture
as running text: what was said, each word from the stop that settled it, in the package
transcript's order. Each item has its text, its state, its stops, its marks against one system,
its times, its flags and a hover text. With `start` and `end` it gives only that stretch, as the
Lecture page will (decision 2). `views.said_marked(said, version)` marks what was said against
one text: it is `marked` seen from the other side. `transcript_items` now also gives each word's
end and its index in the transcript.

**The rules, as built (decisions 3 and 4).**

- **Each stop's words** are its counted settled text, marked against the chosen system by the
  strict alignment: correct, wrong (with the word that system wrote), missing, or extra. An
  extra word sits after the word it follows.
  - A stop not yet settled shows the transcript's words, as unsettled.
  - A stop that is not the lecturer's shows its words as outside.
  - A stop settled as saying nothing keeps an empty place, so a system's extra words there
    still have somewhere to sit.
- **The switch.** `marks="elevenlabs"` by default, `"published"` when turned. Anything else is
  refused.
- **Rule 1, a typed fix that reaches into a neighbour.** It comes from `scripts.reaching_words`,
  through the tables' `reached` rows. The word is shown in the stop that `settled_by` names,
  never in the reaching stop, and both stops' notes say so. #0221's reads: 'Its answer typed
  "you have just". "you have" belong to #0080, which settles them too, so they are shown and
  counted there only.' A kept word that no other stop settles is shown in the reaching stop
  instead of in grey: 20 words, 2 of them untimed.
- **Rule 2, the same word at a span edge.** This covers two stops within 0.5 s:
  - one just outside a trustworthy span, with only ElevenLabs's version, and one just inside
    it, with only the published text's;
  - ElevenLabs's word and the published word fold to the same word within 1 s;
  - both answers keep it.

  The word is shown once, in the outside stop's place, marked "settled by two stops", and it
  carries both stops' marks. The tables count it in both, and the hover says so.
- **Rule 3, two readings of one moment.** Both readings are shown, flagged for a person:
  - *copy:* both answers of a pair keep a folded word, one taken from ElevenLabs's version
    and the other from the published text's, within 1 s;
  - *word-order:* two word disagreements, each with words from only one text, the two texts
    on different sides; they share words, and both answers keep a shared word.

  The 0.5 s pairing window and the 1 s are the evidence page's (e1d, e1e).
- **Never-asked words are grey** (decision 4). The hover says "Never asked" and gives
  ElevenLabs's word there.
  - That word comes from the hosted ElevenLabs file the package was made from. The file is
    read only once its SHA-256 matches the package's `producer.inputs`; otherwise the hover
    says the word cannot be shown, and why.
  - It is lined up token by token between the nearest stops on either side. So a contraction
    lines up ("There's" for "There is"), and so does a hyphenated word ("jñāna-kāṇḍa," for
    "jnana kanda,").
  - A punctuation mark that the scorer drops says so.
  - ElevenLabs's own words outside the spans say they are counted nowhere.
- **Untimed never-asked words** sit in text order between their neighbours. They say they
  cannot be placed on the strip. With a window, an untimed word goes with the word before it.
- **Each stop has a hover** with its number, kind, times and answer, and who answered by role
  (with "the owner's trial" where it applies). The exported id is never shown. It also gives
  the stop's errors against the chosen system.
- **Tables 0.2 are refused.** Only 0.3 record the reached words, and without them rule 1
  cannot be kept.

**The first build note, checked against the data: the data disagrees. Mukul confirmed on
8 December: "leave the six unflagged".** The note said that a span-edge word whose two stops settled *different* text is
shown like the red cases. The first build did that, and found 6 such pairs on the export of
7 December. All six were read, and none is two readings of one moment:

- **BG 3.37 #0510/#0511 and Cc. Ādi 3.19-21 #0803/#0804:** one stop dropped a word, which the
  cheapest alignment reads as a word replaced.
- **Evening darshan #0304/#0305, "Thank you for your coming":** #0304 settled "for" and #0305
  "your", and the two agree.
- **Arrival class #0777/#0778, and Cc. Ādi 9.46 #0239/#0240 and #0249/#0250:** different
  moments whose words happen to match.

So the span-edge rule now joins only a word that both answers keep, and it flags nothing. The
test was changed first and seen failing.

**Measured on the real tables 0.3 (export `2026-12-07T161906Z`), in memory, nothing written.**

- **Every stop's marks add up to its strict split,** under both systems: 0 of the 9,764 stops
  differ.
- **Every stop is shown** except Cc. Ādi 4.231-233 #0462, which is listed as unplaced (2k).
- **Speed:** 0.2 to 1.7 s per lecture the first time, to read and check the package and the
  ElevenLabs file, and cached after that.
- **Items:** 26,587 said words, 2,809 outside, 1,890 unsettled, 335 extra, 304 empty places and
  5,442 never asked.
- **Never asked:** 5,300 published words and 142 ElevenLabs words outside the spans.
  - 5,300 is the evidence page's 5,320 less the 20 shown in a reaching stop.
  - Of the 5,300, 4,998 show ElevenLabs's word, 140 are a mark the scorer drops, and 162 line
    up with no word of ElevenLabs's.
  - 126 have no time. The evidence page's 128 includes the 2 kept ones.
- **17 span-edge words are shown once:** the 16 span-edge pairs the evidence page read, and BG
  3.37 #0340/#0341 "tattva-jijñāsā", a verse at a span edge settled by both stops.
- **24 flags:** 14 copy and 10 word-order. Of the 34 pairs the evidence page read (its
  `e1f_consolidate.py`), 32 are joined or flagged.

**Limits, found by reading.**

- **Two pairs the evidence page read are missed:** the two texts spell the word differently, so
  no folded word matches.
  - Cc. Ādi 7.114 #0215/#0216: one stop kept the published "sarva", the other ElevenLabs's
    "sarvanasha.".
  - Cc. Ādi 7.108 #0175/#0176: ElevenLabs's "gauna vritti" is in #0175 and the published
    "gauṇa-vṛtti" in #0176. After folding, "vritti" is not "vṛtti".
- **BG 3.37 #0340/#0341 is joined only in part,** at "jijñāsā". "tattva" lies 1.08 s apart in
  the two texts, and "nārtho" and "nartha" fold differently.
- **8 flags are on pairs the evidence page did not read.** Each rests on a common word that
  both answers keep: "you", "Who", "consciousness", "that", "he", "all", "go" or "then".
  - Their texts look more often like a word said twice close together than like two readings,
    so some are likely false alarms.
  - Nobody has listened to them. A flag asks a person to look, so a false one costs a look.
- **ElevenLabs's word is lined up by text,** so where a word repeats nearby it can pick the
  neighbouring one. At 4:41 in the Arrival address, the published text's "You" (never asked)
  lines up with ElevenLabs's "you." from "hanging for you.". ElevenLabs's own "You" belongs to
  #0080, so the text reads "You You have just". The two may be one spoken word that the two
  texts timed differently.
- **162 never-asked words line up with no word.**
  - In 53 of them, ElevenLabs wrote no word of its own between the stops on either side.
  - In 16, a short stretch lies between those stops; in 93, a long one. Examples: BG 3.37
    around 30:33, evening darshan around 17:41, and a Bengali verse in Cc. Ādi 4.231-233 around
    19:37.
  - The hover says nothing lines up and shows the stretch, up to 12 words.
  - Why the stops on either side lie so far apart there was not looked into.

**Tests:** 63 in `tests/eval_app`, the 51 before and 12 new, written first and seen failing:

- 11 on `lecture_text`, in a small made-up lecture with its package and its hosted ElevenLabs
  file;
- 1 on `said_marked`.

Two were changed after the real data was read, and each was seen failing before the code
changed:

- the span-edge test: #0017/#0018 are not flagged;
- the never-asked test: "There's" lines up with "There is".

**Not done here.**

- No page changed, so the `ui-ux-design` skill was not loaded and nothing was checked in
  Chrome. Slice 3 does both.
- The app was started on port 8063 from the current code, because 8060 and 8061 were in use;
  8062 was left alone. Its four pages answer.
- Nothing was written under `data/reference`.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 63 tests, OK.
2. The 4:41 case, both ways. In PowerShell from the repository root, with
   `$env:PYTHONIOENCODING = 'utf-8'`, pipe this to `.venv-eval\Scripts\python.exe -`:

   ```python
   from scripts.eval_app import views
   tables = views.load(views.newest())
   lecture = next(l for l in tables.titles if l.startswith("arrival-address"))
   for marks in ("elevenlabs", "published"):
       found = views.lecture_text(tables, lecture, marks=marks, start=279.5, end=284.5)
       print(found["marks_label"], "marked:")
       print(" ", " ".join(f"{i['text'] or '()'}[{'+'.join(i['stops']) or 'never asked'}"
                           f"{' ' + i['mark'] if i['mark'] else ''}]" for i in found["items"]))
   for stop in ("0080", "0221"):
       print(f"#{stop}:", found["stops"][stop]["notes"])
   ```

   - "you have" is shown once, under #0080, and #0221 shows only "just".
   - The notes of #0080 and #0221 say why.
   - Under the published text, #0081 shows "have" as extra.
3. Open `http://127.0.0.1:8063/`: the four pages work as before. The running text is not on
   any page yet.

**Next: slice 3,** the page: the text under the strip, the switch, and a click that opens the
stop panel. Paste: "Read `docs/plan-evaluation-dashboard-2026-11-29.md` section 2j ('Step 3'
and 'Step 4'), then sections 2k, 2l and 2m. Then do Step 4, slice 3 only."

## 2n. Update, 8 December 2026: Step 4, slice 3, the Lecture page (build chat)

**Built, tests passing, checked in Chrome, committed and not pushed.** Mukul confirmed 2m's
span-edge reading first: "leave the six unflagged".

**The page.** The app has a fifth page, **Lecture** (`/lecture?lecture=<key>`), between
Lectures and Stops. It has three parts:

- **The picker and the switch.** "Errors marked" chooses ElevenLabs or the published
  transcript. Both the strip and the text follow it.
- **"Errors along the tape", the strip.** This is the tape that was on the Errors page, grown
  into the Lecture page (decision 2).
  - Each of the lecturer's stops sits at its time, at its errors against the chosen text, in its
    language's colour. Hollow dots are the owner's trial.
  - Stops that count nowhere sit in lanes below zero, and only the lanes present are drawn:
    "not the lecturer", "timing in doubt", "nobody played it", "nothing settled", and "no
    version in this text". The last is new, for a stop the chosen text has no version of.
  - Grey bands are stretches nobody answered. A blue band is the stretch shown below.
  - Hovering a dot says, for example, "ElevenLabs: 1 error in 1 word".
- **"What was said", the running text** of 2m, two minutes at a time (`views.STRETCH`).
  - Earlier and Later step by two minutes, and the header says where the text is ("4:00 to 6:00
    of 8:13").
  - Clicking a dot outside the band moves the text there, a quarter of the way in, and opens
    the stop. A dot inside the band opens the stop and leaves the text where it is.
  - Changing the lecture starts the text at 0:00 again.

**The text, as drawn.** `views.text_runs` groups the running text into runs: one stop's words
together, never-asked words together, an empty place, or one word two stops settle.

- **A stop's words** sit in one light box. Clicking it opens that stop in the side panel, and so
  do Enter and Space when it has focus. The panel stays open when another stop is clicked.
- **Marks**, the styles the Stops page already used:
  - a wrong word is amber with a wavy underline, and its hover gives the chosen text's word;
  - a word said and not written is blue, italic and starts with "+";
  - a word written where nothing was said is red and struck through.

  Never-asked words are grey and have no box.
- **An empty box** is a stop settled as saying nothing.
- **A double outline** is one word settled by two stops at a span edge (2m rule 2).
- **A red outline**, with one "two readings" chip on the first run, is a flag (2m rule 3).
- **Shading** is a stop outside the figure, and a dashed box is one not settled. A chip names
  where such a stretch starts ("nothing settled", "not the lecturer").
- **Every word's hover** says how it fared and which stop settled it, then gives that stop's
  help. Each run's hover gives its stops' help and notes.
- **A key** under the text names every one of these.

**Moved and renamed.**

- The Errors page no longer has the tape. Its lede points to the Lecture page.
- The Lectures page's "Tape" link is now "Lecture", and it opens this page.
- `views.tape` takes `marks` and refuses an unknown text.

**Checked in Chrome (`ui-ux-design` skill loaded), on port 8063.** Each of these was done in the
browser and seen working:

- the switch;
- Earlier and Later;
- dot clicks inside and outside the band;
- clicking words, and Enter on a focused run;
- closing the panel by clicking outside it, by Escape and by the ×;
- the lecture picker;
- the Lectures page's link;
- the Errors, Overview and Stops pages.

The browser console showed no errors, and neither did the server log. Two cases were looked at
closely:

- **The 4:41 case of 2m** under the published text.
- **BG 3.37 at 40:40 to 42:40.** The word-order flag #0414/#0415 has one chip and red outlines,
  and "Krishna." (#0418/#0417) has the double outline.

**Found in Chrome and fixed.**

| Found | Fix |
|---|---|
| The boxes were heavy enough to hide the words | Lighter border, less padding, more line height |
| The key had no entry for the empty box | Entry added |
| The chosen switch label was purple on black: Dash 4 colours `.selected` itself | White, by a rule after Dash's |
| At 12 errors the lanes below zero were squeezed flat | Lane depth grows with the tallest dot |
| The stop panel scrolled sideways on long texts: #0075 put 11 spans on one line, 23 px past the edge | Spaces between the word spans |
| A missing word's "+" could end one line with its word on the next | A no-break space in the mark |
| Hovers said "1 errors in 1 words" | The singular, here and in slice 1's stop help |

The sideways scroll was **not new**: `words()` in `app.py` never put spaces between word spans,
so the Stops page's panel had it too. After the fix #0075's panel is 544 px wide and scrolls
544 px.

**Limits.**

- **The page address does not follow the view.** It names the lecture only when a link opened
  it, and a reload returns to 0:00. That is slice 4, with dragging on the strip.
- **The stop that is open is marked only while its words have focus.** A click anywhere else
  drops the mark and keeps the panel.
- **The 8 flags 2m could not vouch for** are drawn like the others: nobody has listened to them.
- **About 130 KB per two minutes.** The Arrival address at 4:00 to 6:00 is 106 runs. That is
  quick on this machine but was not measured further.
- **Typing in the lecture picker's search box** did not reach it from the browser tool. Clicking
  a lecture works, and the search box was not checked by hand.

**Tests:** 70 in `tests/eval_app`, the 63 before and 7 new, written first and seen failing:

- 5 on `text_runs` and the strip in the made-up lecture of 2m;
- 2 on `stretch` and `stretch_at`.

The singular was added to the strip test and seen failing before the code changed.

**Not done here:** nothing was written under `data/reference`, and nothing was pushed. Ports
8060, 8061 and 8062 were left alone.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 70 tests, OK.
2. Open `http://127.0.0.1:8063/lecture`. The Arrival address shows its strip, with the blue band
   at 0:00 to 2:00 and the text below.
3. Click "The published transcript". The dots rise, and a "no version in this text" lane
   appears.
4. Press Later twice. The band and the header move to 4:00 to 6:00.
5. Click any boxed words. The stop opens on the right; click other words and it changes.
6. Pick BG 3.37 and click the dot near minute 41. The text moves there, and you can see the red
   "two readings" flag and the double-outlined "Krishna.".
7. Open Lectures and click "Lecture" on any row. That lecture's page opens.

**Next: slice 4,** the strip's drag selection and the view held in the page address. Paste:
"Read `docs/plan-evaluation-dashboard-2026-11-29.md` section 2j ('Step 3' and 'Step 4'), then
sections 2k, 2l, 2m and 2n. Then do Step 4, slice 4 only."

## 2o. Update, 9 December 2026: Step 4, slice 4, the drag and the address (build chat)

**Built, tests passing, checked in Chrome, committed and not pushed.** Slice 3's first limit is
gone: the address now follows the view.

**The drag.** Dragging across the strip chooses the stretch the text shows.

- It is plotly's own select mode, across only (`dragmode="select"`, `selectdirection="h"`). The
  box runs the strip's full height in the stretch's blue, and no dot dims while it is drawn.
  Clicking a dot still opens its stop: plotly's default click mode, `"event"`.
- `views.dragged` turns the range into seconds: the start rounded down, the end rounded up,
  both inside the tape. A drag of no width chooses nothing.
- **Ten minutes at most** (`views.LONGEST`; decision 2: never the whole lecture). A longer drag
  keeps its start and is cut, and a note above the text says so: "5:00 to 50:00 was chosen. The
  text shows 10 minutes at most at once, so it runs 5:00 to 15:00."
  - Measured on the three longest lectures before choosing it: ten minutes is at most 436 KB of
    runs and 424 runs, made in 12 ms.
  - In Chrome, the 5:00 to 15:00 text of BG 3.37 (353 runs) was on screen about 1.5 s after the
    mouse was let go, the round trip to the server included.
- Earlier and Later step by the stretch's own length (`views.step`), and a dot outside the
  stretch moves it there keeping its length. So after a four-minute drag, the text moves four
  minutes at a time.

**The address.** `/lecture?lecture=<key>&marks=elevenlabs|published&from=m:ss&to=m:ss`.

- `views.address` writes it and `views.view_from_address` reads it. `to` is written rounded up to
  the second, so an address read back gives the same view.
- A missing part takes its default: the first lecture, ElevenLabs, two minutes from `from` (or
  ending at `to`).
- A bad part is refused by name, in red above the picker, with what is shown instead: an
  unknown lecture (its `from` and `to` are then dropped), unknown marks, a time that is not one
  (`"abc"`, `"4:61"`), a start past the end, an end before the start. An address the page refused
  stays as it was typed until the view moves.
- A link or a reload opens the same view. **Only another lecture adds a step to the browser's
  history**; a drag, Earlier and Later, a dot and the switch replace the step, so Back goes to
  the lecture before (Mukul's decision, after this slice's first commit; see "History steps"
  below).
- **Two callbacks, on purpose.** `lecture_moved` writes the view into the `lecture-window`
  store, and `address_follows` works out the address from it. Dash runs a callback whose output is
  outside the page when the page appears. Its "no change" then held back the strip and the text,
  which wait on the view, and the first try loaded an empty page.

**The panel no longer covers the strip.** While the stop panel is open, the Lecture page narrows
to sit beside it, and the strip redraws to the narrower width. Every dot can be clicked with the
panel open. This is a CSS rule on `body:has(#drawer.open)`, at 1100 px wide and over; below that
the panel lies over the page, as on the other pages.

**Plotly's select mode was dropped, tested, and restored.** This is recorded because this chat
first described it wrongly.

- Mid-slice, two clicks failed in Chrome with select mode on. A click on the rightmost dot, with
  the panel open, was taken as a drag "41:12 to 58:18". Later, clicks on dots stopped reaching
  the page at all. Select mode was replaced by a script of our own (`assets/strip.js`), with the
  note that plotly's select mode misbehaved in Chrome.
- Mukul asked whether select mode had been used as its documentation says. It had:
  `dragmode="select"`, `selectdirection="h"` and the default `clickmode="event"`, which plotly's
  reference says sends `plotly_click` (and, in select mode, an empty `plotly_selected`).
- Then it was tested, three ways:
  1. A bare page with the same plotly.js (4.1.1) and the same settings, narrowing and redrawing
     on each click as the panel makes the strip do. Every click arrived, the rightmost dot
     included, and a drag gave its range.
  2. The app, with select mode switched back on from the browser and every event logged. The
     same sequences, the one that had failed included, all worked.
  3. The app with the code restored, in the check below.
- So the note was wrong. Neither plotly nor the settings was shown to be at fault, and **the
  two failures are not explained**. They did not come back in about 10 clicks and 4 drags in
  the app with select mode on.
- What plotly's code does show: in select mode, a click waits for plotly's selection throttle
  before `plotly_click` is sent, and `Plotly.purge` clears every plot's throttles without
  releasing what waits on them. That would lose a click, but it was not seen to happen. If
  clicks on the strip stop opening stops, look there first, and note what was done just before.
- `strip.js` was deleted, and the strip uses select mode as documented.

**Checked in Chrome (`ui-ux-design` skill loaded), on port 8061, after the restore.** Each of
these was done in the browser and seen working:

- a link with `from` and `to` opens that view, and the address follows every move;
- clicking a dot: the panel opens, the strip narrows to 744 px beside it, the text moves;
- the rightmost dot with the panel open (the case slice 3's check found);
- the same dot twice: no move and no step in the history;
- a drag with the panel open: 10:00 to 14:00 gave 9:57 to 14:01;
- a click after a drag, and a click after Escape (the strip widens back to 1308 px);
- a drag from 5:00 to 50:00: cut, with the note above the text; Later from there gave 15:00 to
  25:00 and the note went;
- the lecture picker: the new lecture at 0:00 to 2:00, the switch kept;
- a bad address (`lecture=nowhere&marks=whisper&from=abc`): both refused by name, the first
  lecture shown;
- the Lectures page's "Lecture" link, and the bare Lecture tab;
- a dot's hover at the strip's right edge with the panel open: it opens to the left, clear of
  the panel.

The browser console showed no errors from the app. Back, reload, Earlier and the switch keeping
the stretch were checked earlier in this chat, also with select mode, and not again after the
last changes.

**Found in Chrome and fixed.**

| Found | Fix |
|---|---|
| The page loaded empty | The address is written by its own callback (above) |
| With the panel open, the right part of the strip lay under it | The page narrows beside the open panel |
| The cut note sat under ten minutes of text, about 2,000 px down | It sits above the text |

**History steps, at Mukul's word (9 December).** As first committed, every move added a step,
so Back walked through each drag and click. Mukul: "Replace the current history step for drags,
Earlier/Later, dot clicks and the switch. Add a new step only when the lecture changes."

- `views.history_step` decides: nothing when the address already asks for the view, else the
  new query and whether it adds a step, which it does only for another lecture. A bare
  `/lecture`, or one naming a lecture the tables lack, is replaced by the first move in the
  lecture it showed.
- `dcc.Location` can only add steps when a callback writes it, so `address_follows` puts the step
  in a `lecture-address` store, and a few lines of clientside JavaScript call
  `history.replaceState` or `history.pushState`. They then give the same query to `url`;
  as it already matches the browser's address, `dcc.Location` adds nothing.
- **Found in Chrome and fixed:** Back to the lecture before landed there and was at once pushed
  forward again. Back makes the page again, and Dash keeps the same `dcc.Store` when the page
  has the same shape; a store the new page gives no data then takes back the value it held
  (`componentDidUpdate` in `dcc.Store`), so the last step was written again. The page now gives
  `lecture-address` an explicit `None`. Seen with every history call and popstate logged.
- **Checked in Chrome on 8061:** from the Lectures page's link (adds a step), the switch, Later,
  a drag and a dot click each replaced the step and the history's length stayed put; picking
  BG 3.37 added one; Later there replaced it. Back went to Arrival class at its last view
  (published, 2:00 to 4:00) with no history written; Forward came back to BG 3.37 at 2:00 to
  4:00; Back twice reached the Lectures page; a move after Forward replaced again. No console
  errors.
- **Test:** one, written first and seen failing (`history_step` did not exist): a stretch move
  and the switch replace, another lecture adds, and a bare or refused address is replaced.

**Limits.**

- **The two click failures above are not explained.**
- **The cut note is not in the address.** A reload of a cut stretch shows the stretch without
  the note.
- **There is no way back to two minutes** after a drag, except dragging two minutes or picking
  the lecture again: the stretch keeps its length on purpose.
- **Touch** was not checked.
- **Typing in the lecture picker's search box** is still not checked (2n).
- The callbacks and the select mode have no automated test. They were checked in Chrome only.

**Tests:** 78 in `tests/eval_app`: the 70 before, 7 new with the slice and 1 with the history
steps, all written first. The first run of the 9
`Stretch` and `Address` tests had 7 errors and 1 failure, because the functions did not exist.

- 3 new in `Stretch`: `step`, `dragged`, and the cut of a long drag. The two older ones gained
  cases (a stretch at the tape's end; `stretch_at` with a length).
- 4 in the new `Address`: an address read back, partial addresses, a long stretch cut with its
  note, and the refusals.
- One test expected the wrong thing and was corrected. A drag inside one second (300.1 to 300.4)
  chooses 300 to 301; only a drag of no width chooses nothing.

**Not done here:** nothing was written under `data/reference`, and nothing was pushed. Ports
8060, 8062 and 8063 were left alone; the app ran on 8061.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 78 tests, OK.
2. Start the app: `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8061`.
3. Open `http://127.0.0.1:8061/lecture?lecture=bg-3-37-the-duty-of-a-human-being-brisbane&from=40:00&to=42:00`.
   The text shows 40:00 to 42:00, and the blue band sits there on the strip.
4. Drag across the strip from about minute 10 to minute 14. The band, the text and the address
   move to about 9:57 to 14:01.
5. Click the dot near minute 45. The panel opens and the strip narrows beside it. Click the
   rightmost dot, near minute 58: its stop opens without the panel closing.
6. Reload: the same view. Pick another lecture, press Later, then Back: you are back in BG 3.37
   where you left it, not one move earlier.
7. Drag from minute 5 to minute 50. The text runs 5:00 to 15:00, with a note above it saying
   why.
8. Open `http://127.0.0.1:8061/lecture?lecture=nowhere&from=abc`. A red note names the lecture
   it does not hold, and the first lecture is shown.

**Next: slice 5,** the whole lecture's audio, with the highlight following it. Paste: "Read
`docs/plan-evaluation-dashboard-2026-11-29.md` section 2j ('Step 3' and 'Step 4'), then sections
2k to 2o. Then do Step 4, slice 5 only."

## 2p. Update, 9 December 2026: every lecture's errors, language by language, on Errors (its own chat)

**Built, tests passing, checked in Chrome, committed and not pushed.**

**The need, in Mukul's words:** "It's difficult to comprehend the error analytics of all
lectures grouped by language." Slice 3 (2n) moved the tape chart to the Lecture page, and the
Errors page was left with no chart. Nothing showed the errors of every lecture, one language at
a time.

**The question the page must answer.** "In each language, which lectures does ElevenLabs get
most wrong? Is it wrong words, missing words or invented words? Then take me there." The design
was chosen from that question, with the `ui-ux-design` skill and the dataviz skill's guide to
choosing a form. Three readings were offered:

1. **Every lecture's tape, for one language.** Rejected. A tape answers "where in this lecture",
   and a minute in one lecture has no counterpart in another, so ten tapes stacked cannot be
   compared. Each tape is already on its own lecture's page.
2. **For each lecture, the languages side by side, split into wrong, missing and invented.**
   Chosen.
3. **The old one-lecture chart back.** Rejected. It shows one lecture, and the need is all of
   them.

**What was built.** At the top of the Errors page is a panel, "Every lecture, language by
language". It is a grid with one row per lecture and one column per language.

- **Each cell is a bar of that lecture's errors per word in that language,** split into wrong,
  missing and invented. Its rate is printed beside it, and the counts are written under it
  ("64 wrong, 17 missing, 4 invented").
- **Each language has its own scale,** with round ticks: English 0 to 15%, Sanskrit 0 to 100%,
  Bengali 0 to 40%. You compare lectures down a column, never across a row; the panel's note says
  so. One scale for all three would squash English's whole range, 2.6% to 12.6%, into the first
  eighth of the bar, where the split cannot be read. The Overview's chart already sets the
  languages on one axis, with intervals.
- **The bar is the strict alignment's count. The figure's count is a tick on the same bar,**
  with its rate under the bar. Only the strict alignment splits errors into wrong, missing and
  invented. The figure's count forgives a romanisation a reader accepts, so the two are far
  apart in Sanskrit and Bengali, and the chart shows both rather than picking one:

  | Language | Strict count (the bar) | Figure's count (the tick) | Words |
  |---|---|---|---|
  | English | 1,294 | 1,269 | 23,442 |
  | Sanskrit | 1,122 | 529 | 1,765 |
  | Bengali | 232 | 148 | 668 |

  The figure's counts and words are the Overview's exactly, in all three languages (checked).
- **A click opens the Lecture page on that lecture,** with ElevenLabs's errors marked, at the
  two minutes holding the most errors in that language. So a click on BG 3.37's Sanskrit cell
  lands on its verse, at 15:07 to 17:07. A lecture with no errors in the language opens at its
  start, and the lecture's name opens it at its start. The cell's hover says where the click
  goes and why.
- **The hover on each cell** names both counts, the split, the owner's trial and where a click
  goes. BG 3.37's Sanskrit cell: "By the strict alignment, nothing forgiven: 183 errors in 345
  words (53.0%): 130 wrong, 24 missing, 29 invented. The figure's count, which forgives a
  romanisation a reader accepts: 99 (28.7%). 114 of 116 stops rest on the owner's trial. Click
  to open it on the Lecture page at 15:07 to 17:07, the stretch with the most Sanskrit errors
  (32).
- **The kinds' colours** are the ones the app already uses for those marks in the text: amber
  for wrong, blue for missing, red for invented. Languages are not coloured on this page, so the
  blue of "missing" does not clash with English's blue elsewhere. The dataviz validator passed
  the three, adjacent and all pairs. Its contrast warning for amber is answered by the counts
  printed in every cell. The Wrong, Missing and Invented tiles below now carry the same keys.
- The language picker, the tiles and the tables below are unchanged. Their row of controls now
  says that they cover one language, and the chart does not move when the picker changes.

**The rules that are not design choices, and how each is met.**

- **English, Sanskrit and Bengali are never combined.** Each cell is one lecture in one
  language, and each scale is one language's. No figure on the chart adds two languages. A test
  checks that each language's cells add up to that language's own counts on the Errors page.
- **The chart says which count it shows.** The note under the title says the bars are the
  strict alignment's count and the tick is the figure's. The legend names both, and every cell's
  hover gives both.
- **Too few words for a rate: a count instead, by the Overview's rule.** The minimum is read
  from the tables (`rules.minimum_words_for_a_rate`, 100), not written into the app. Such a cell
  reads "8 in 31 words, too few words for a rate", with no bar. Seven Bengali cells are counts;
  only Cc. Ādi 4.256-258 (36.9%) and Cc. Ādi 9.46 (26.1%) have enough Bengali for a rate.
- **A click leads to that lecture on the Lecture page**, through the address of 2o
  (`/lecture?lecture=…&marks=elevenlabs&from=…&to=…`).
- **No reviewer id reaches the chart** (tested), as on the rest of the page.

**What it shows on today's tables (0.3).**

- **English:** strict 2.6% (BG 3.37) to 12.6% (Evening darshan). The figure's count equals the
  strict one in 7 lectures and is 1 below it in 2. The exception is Cc. Ādi 4.256-258: 210
  strict against 187.
- **Sanskrit:** strict 53.0% to 86.4%, figure 16.7% to 43.8%, in 9 lectures. Arrival address has
  no Sanskrit stops. Of the 1,122 strict errors, 831 are wrong words, 207 missing and 84
  invented.
- **Bengali:** 175 wrong, 45 missing and 12 invented strict errors. Arrival address has no
  Bengali stops.

**Code.**

- `views.lecture_errors(tables)` builds the whole chart as data: the languages with their scales,
  the rows, the minimum and the note. Each cell has its state, text, counts, rates, segments,
  tick, hover and link. `app.py` only lays it out, as HTML bars rather than a plotly figure, so
  each cell can be a link with a hover that also opens on keyboard focus.
- `views.scale` picks the round scale: at most four steps of 1, 2, 5, 10, 20, 25, 50, 100, 200 or
  500 points.
- `views.behind_the_figure` is the test of whether a stop is one the figure counts. It was taken
  out of `figure_stops` so that the chart and the figure share it.
- `_thickest` finds the two minutes with the most errors, as described below.

**A defect, found by checking against brute force.** The first `_thickest` tried only the
stretches the Lecture page's dots move to, a quarter of the way in. On Evening darshan's English
it reported 74 errors as the most in two minutes, where another stretch held 81. A test was
changed to reproduce it, seen failing, and the code fixed.

- The most errors in a fixed length are always reached by a stretch that starts at an erring
  stop, so those are the candidates, counted with prefix sums and `bisect`.
- The winner is then centred on the errors it holds, if that keeps them all.
- After the fix, a brute force over every whole-second start matched every cell of the real
  tables, with 0 mismatches.

**Checked in Chrome** (the Claude in Chrome extension, on port 8062, `ui-ux-design` skill
loaded). Each of these was done in the browser and seen working:

- the page renders with 10 rows, 63 segments and 21 ticks;
- hovers on a Sanskrit cell, a Bengali cell at the right edge and the legend: the last two open
  to the left, inside the panel;
- a click on BG 3.37's Sanskrit cell opened the Lecture page at 15:07 to 17:07, with the band
  over the cluster of Sanskrit stops and the text on the verse; Back returned to Errors;
- a lecture's name opened it at 0:00 to 2:00;
- Tab moves through the 28 cell links, each with an outline and its hover;
- the picker set to Sanskrit: the tiles equal the Sanskrit column's sums, and the chart does not
  change;
- the stop panel still opens from a confused-words row and closes on Escape;
- the page at 720 px wide: the grid scrolls inside its panel, not the page;
- the Overview, Lectures and Stops pages still render, with no console errors on any page. The
  chart's figures match the Lectures page (Arrival class: English 4.7%, Sanskrit 20.8%, Bengali
  "8 in 31 words").

**Found in Chrome and fixed.**

| Found | Fix |
|---|---|
| Sanskrit's scale, in steps of 20, crowded "80%" into "100%" | At most four steps (test first) |
| The hover had a doubled colon after the rate | Reworded (test first) |
| The legend said the figure's count is never above the strict one. It is, at 5 stops, where the scorer lines the words up differently | The legend now says it forgives romanisation, without that claim |
| The note under the title was long | Cut down |
| The tiles for Wrong, Missing and Invented had no key to the chart's colours | Each carries its key |
| At 720 px the lecture names wrapped to five lines, and "75%" ran into "100%" | The name column keeps 170 px, and a scale under 180 px shows only its ends |

**Limits.**

- **The scales differ by language on purpose.** A Sanskrit bar as long as an English one is not
  as bad or as good; the note says so, but a reader skimming may still compare across.
- **The two minutes are a fixed length.** A cluster longer than two minutes is opened at its
  densest two minutes, not whole.
- The Chrome extension was first not connected. A headless Chrome was tried and dropped at
  Mukul's word ("No lets stay on chrome"), and every check above was then done with the
  extension.
- **Touch** was not checked. The layout is laid out by eye; only the data has tests.

**Tests:** 86 in `tests/eval_app`, the 78 before and 8 new in `ErrorsByLecture`. All were
written first and seen failing (`lecture_errors` did not exist), as were the two fixes from
Chrome. `write_tables` in the tests now writes the minimum into the manifest's rules.

**Not done here:** nothing was written under `data/reference`, and nothing was pushed. The app
ran on 8062; 8061 and 8063 were left alone. This does not change the order of work: next is
still Step 4, slice 5 (2o).

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 86 tests, OK.
2. Start the app: `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8062`.
3. Open `http://127.0.0.1:8062/errors`. The first panel is the grid: ten lectures down the side,
   English, Sanskrit and Bengali across, each with its own scale at the top.
4. Hover BG 3.37's Sanskrit cell. The bubble gives the strict count with its split, the figure's
   count, and where a click goes.
5. Click it. The Lecture page opens at 15:07 to 17:07, with the blue band over the cluster of
   Sanskrit stops on the strip and the text on the verse. Press Back.
6. Look at Arrival class in the Bengali column: "8 in 31 words, too few words for a rate", no
   bar. The Lectures page says the same.
7. Set the Language picker to Sanskrit. The tiles change and the grid does not.

## 2q. Update, 9 December 2026: Step 4, slice 5, the whole lecture's audio (build chat)

**Built, tests passing, checked in Chrome, committed and not pushed.**

**What the page does now.** A player sits over the text on the Lecture page. It sticks under the
page's header while the text scrolls, and it plays the whole lecture.

- **Outlined in the text:** what the player is saying. A stop's run gets an ink ring, and a word
  timed on its own (never asked) gets an ink underline.
- **Marked on the strip:** a line at the player's position. It moves with the strip when the
  stop panel narrows it and when the panel closes.
- **The status beside the player** gives the time and the stops being said, as in
  "40:03.3 · #0396, #1262". Stops overlap in time, so two can be lit at once.
- **The highlight follows the read-along page's rule** (Mukul's choice there, 12 October). A word
  is lit while the player is inside its times, and for 1.5 s after. Then it waits, shown as
  waiting, until the next timed word starts, so it never claims the voice is still there.
- **The text turns with the player.** Once the player leaves the stretch, the text shows the
  stretch that holds it, at the same length (`views.follow`), and the address follows. In Chrome
  the new text arrived about 0.5 to 1 s after the voice crossed the edge.
- **A move by the reader moves the player.** Each of these sends the player to the stretch's
  start: a drag, Earlier, Later, a dot outside the stretch, another lecture, a link or a reload.
  A dot inside the stretch and the switch leave it where it is.
- **One sound at a time.** Playing a stop's clip in the panel pauses the lecture, and the other
  way round.
- **Following the voice.** The page keeps the lit words in view only while the reader can see
  them. Scroll away by any means (wheel, scroll bar, keyboard, or going up to work the strip) and
  the page stays where it was put. "Follow the voice" then appears in the player's bar and
  brings the words back. Nothing scrolls when the page loads.

**Which audio: the listening copy, never the original.** `views.lecture_audio` checks the copy and
`/audio/<lecture>.mp3` serves it.

- **The copy:** `data/reference/read-along/audio/<lecture>.mp3`, constant bit rate, the file
  every clip was cut from. A test holds `views.LISTENING` equal to `eval_clips.LISTENING`.
- **It is served only once its SHA-256 is the one the package names.** The check is cached per
  file size and modification time.
- **Refused, with the reason.** The route answers 404 with it, and the player's bar shows it in
  red, in these cases:
  - the package names no listening copy;
  - the file is not on this machine;
  - its SHA-256 differs;
  - the lecture is not in the tables.
- **The original is never played instead.** It is variable bit rate, and browsers seek in it 4.4
  to 8.6 s short (read-along measurement, Edge, 12 October).
- **Range requests get 206** (Flask's `send_file(conditional=True)`), and `Cache-Control:
  no-store`. Seen with curl: a 16-byte range of BG 3.37 came back as `206`, `audio/mpeg`,
  `Content-Range: bytes 0-15/58385358`, and the bytes at offset 30,000,000 matched the file.
- **Correction to E6 (2j):** the listening copies of **all ten lectures** are on disk, not five.
  All ten match their packages' SHA-256, each checked in 0.05 to 0.23 s. Each copy's length is
  the strip's tape.

**Times: only the text's own, never made up** (`views.text_runs`, as `data-start` and
`data-end`).

- A settled stop's words have no times of their own, so its run lights as a whole over the
  stop's times.
- A never-asked word carries the transcript's time.
- A word that two stops settle takes its run's times.
- Over the ten lectures, 36,936 of the 37,063 words on the page carry a time. **127 have none
  and never light.** No time ends before it starts or runs past the tape.

**Timing, measured in Chrome (rule 8).** The question: does the audio heard match the
position the player reports?

- **Capture.** On BG 3.37, at 5:00, 25:00 and 50:00, the player's output was captured through a
  Web Audio `MediaElementSource` and `ScriptProcessor`, in 1024-sample buffers at 48 kHz, with
  `currentTime` read at each buffer. Each run lasted 4.5 s; a muted gain kept it silent.
- **Reference.** ffmpeg decoded the same file from its start (output seeking, so no seek is
  trusted), mono at 48 kHz.
- **Match.** The 10 ms loudness envelopes were matched over the steady part of each run. Runs 2
  and 3 stalled for about 0.2 s after the seek while the range arrived.
- **Result.** The audio matched the file 45, 50 and 21 ms before the reported position.
  Correlation was 0.992, 0.999 and 0.971; the best match more than 0.1 s away was 0.67 at most.
- So in Chrome, **the player is where it says to within about 50 ms.** That is finer than the
  text's times, and the same as Edge's 0.04 s in October.
- The measurement's own resolution is one buffer (21 ms) plus the delay before the page's
  thread reads the clock.
- The script was kept in the scratchpad, which is not durable; the method above is enough to
  rerun it.

**Found in Chrome and fixed.**

| Found | Fix |
|---|---|
| After a reload, the status read "no timed word here" and nothing was lit, if the text arrived after the audio was ready | A change to the text, or plotly drawing the strip again, triggers a fresh look on the next frame. The watcher sees the text and its times, never the marks, so marking cannot set it off |
| While the lecture played, the page kept pulling the reader down to the text from the strip and the switch. A click meant for the lecture picker landed on a word and opened its stop | Following stops whenever the lit words are out of sight (below) |
| An unknown lecture's refusal read "the tables give nowhere the package versions [], not one" | It names the lecture (test first) |

The first version of following copied the read-along page's rule: stop following when the mouse
wheel turns. That page is text only. Here the strip and the controls sit above the text, and
scrolling there by bar or keyboard never stopped it. The rule now in place is the usual one for
transcript players and chat views: follow while the current item is in sight, and otherwise
offer a button to jump back.

**Checked in Chrome, on 8064, with the extension.** Each of these was done in the browser and
seen working:

- **Play.** From 40:00 the ring moved word by word (#0396 with #1262, then #0397).
- **The turn at 42:00.** Played from 41:56.5, the text turned to 42:00 to 44:00 and the
  address followed, with no jump in the audio.
- **Moves by the reader.**
  - Later went to 44:00 and Earlier back to 42:00, the player with them.
  - A seek on the native bar to 14:20 turned the text to 14:00 to 16:00.
  - A dot inside the band opened stop #0108 and left the player alone.
  - A dot near 53 min (#0538) moved the text to 53:14 to 55:14, and the player with it.
  - A drag from about 5 to 8 min gave 5:00 to 8:01, and the player went to 5:00.
- **The strip's line with the panel open** read 14.586 min against the player's 14.587. After
  the panel closed it read 15.164 against 15.165.
- **The clip and the lecture pause each other**, both ways. Each case was run from both
  paused, since a 6 s clip that ends looks the same as one that was paused.
- **The switch** kept playing with no seek. Done from the top of the page, the page stayed at
  the top.
- **Following.**
  - The voice jumped below the fold while in sight, and the page followed and centred it.
  - Scrolled up to the strip, the page stayed put, and the text turned at 42:00 without
    pulling it down.
  - Scrolled past the voice, "Follow the voice" appeared, and pressing it brought the words
    back to mid-screen.
- **Another lecture** (Cc. Ādi 3.19-21) got its own file, paused at 0:00. Back returned BG 3.37's
  file at 42:00.
- **A reload** did not scroll the page.
- **The console showed no errors** on the Lecture page or on Overview, Lectures, Stops and
  Errors, each opened again.

**Limits.**

- **A settled stop lights as a whole.** Its words have no times of their own, so the ring
  covers the stop, not the word.
- **The turn is not instant.** For about 0.5 to 1 s after the voice leaves the stretch, the old
  text is still shown (the round trip to the server).
- **The timing was measured in one browser, on one lecture, at three points.**
- **`listen.js` and the new callbacks have no automated test.** They were checked in Chrome
  only.
- **The refusal in the player's bar was not seen in Chrome.** Every lecture has its copy, so
  only the route's 404 was seen (curl, an unknown lecture) and the refusals' wording is tested.
- **Touch** was not checked.
- **A narrow bar wraps.** With the panel open at about 1,400 px, "Which audio" moves to a second
  line of the player's bar.

**Tests:** 93 in `tests/eval_app`, the 86 before and 7 new, all written first and seen failing:

- 1 in `LectureText`: each word carries the times the highlight follows;
- 1 in `Stretch`: `follow`;
- 5 in the new `LectureAudio`: served when the SHA-256 matches; refused when it does not; no
  copy named, and no file; a package that is not the tables', and a lecture the tables lack; the
  same folder as `eval_clips`.

**Not done here:** nothing was written under `data/reference`, and nothing was pushed. 8061, 8062
and 8063 were busy, so the app ran on 8064, and 8060 to 8063 were left alone.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 93 tests, OK.
2. Start the app: `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8064`.
3. Open `http://127.0.0.1:8064/lecture?lecture=bg-3-37-the-duty-of-a-human-being-brisbane&from=40:00&to=42:00`.
   Scroll down to "What was said". The player reads 40:00 and a line sits at 40 on the strip.
4. Press play. The ring moves through the text with the voice, and the status names the stop.
5. Drag the player's own bar to near 41:55 and let it play. At 42:00 the text turns to 42:00 to
   44:00 by itself.
6. Press Earlier. The player goes back to 40:00.
7. Scroll up to the strip while it plays. The page stays there. Scroll back down past the
   voice: "Follow the voice" appears; press it.
8. Click a dot far from the band. Its stop opens, and the player jumps to the new stretch. Play
   the clip in the panel: the lecture pauses.

**Next: slice 6,** lines joining words where the order differs, tried and kept only if they read
better. Paste: "Read `docs/plan-evaluation-dashboard-2026-11-29.md` section 2j ('Step 3' and
'Step 4'), then section 2k and every lettered section after it. Then do Step 4, slice 6 only."

## 2r. Update, 9 December 2026: Step 4, slice 6, lines joining words where the order differs (build chat)

**Tried, judged in Chrome, and not kept.** The trial is commit `ed0341e`, and the commit after it
takes it out. Reverting that second commit brings the lines back. With this, Step 4's six slices
are done: five built, one tried and left out.

**Where the order differs, measured before building.** There are two places.

- **Inside one stop.** A text wrote a word, but out of place: the strict alignment leaves a said
  token and a written token unmatched, and they are the same folded word.
  - ElevenLabs: 13 tokens in 11 stops over the ten lectures (English 5 in 5 of 5,687 stops,
    Sanskrit 1, heard as unknown 7 in 5, Bengali 0).
  - The published text: 43 tokens in 36 stops (English 36 in 30).
  - All 47 stops were read. Most are a common word that recurs ("is", "that", "the", "a") or an
    alignment tie (BG 3.37 #0070, "The all-devouring" against "It's all"). Few are a real
    reordering: Evening darshan #0423, published "must first be" for "should be first"; #0652,
    ElevenLabs "so sweet, nectarean" for "so nectarean, sweet".
  - Under ElevenLabs's marks, 10 of the 13 are two amber "wrong" words. Their written words show
    only on hover, so a line would join two words that both read as said. **Not drawn.**
- **Between two stops.** These are the pairs flagged as two readings (2m rule 3): 10 word-order
  and 14 copy. Both answers keep a word, and the two texts put it in different stops. The
  research page's example ("You have just" against "You just have") was of this kind. **These
  were tried.**

**What the trial built.**

- **`views._joins`.** For each word a flag's two answers both keep, one line runs from its copy in
  one stop to its copy in the other. `text_runs` gives each word its lines and drops a line whose
  other end is outside the stretch. Two tests, written first and seen failing (a `KeyError`).
- **`assets/joins.js`.** It draws connectors over flowing text the standard way:
  - one SVG beside the text, not inside it, because Dash rebuilds the text's children;
  - each line placed from its two words' `getBoundingClientRect`;
  - redrawn by a `MutationObserver` on the text and a `ResizeObserver` on its width;
  - it takes no clicks.

  On one line, a thin red arc rises into the space between lines. Across a line break, it runs
  from under the first word to over the second.
- **A key entry** for the line.

**Measured in Chrome, on 8065.** The check list was written first, and every check read the page
through its elements, never through screen positions.

- **Every line's ends lay on its two words, 0 px off,** in four stretches:
  - BG 3.37, 41:00 to 42:00 ("only");
  - Evening darshan, 4:30 to 5:30 ("still");
  - Cc. Ādi 7.114, 0:10 to 1:00 ("Lord", and "Sri" with "Śrī");
  - Arrival class, 20:40 to 21:40 ("hear.", across a line break).
- **The space between one line's boxes and the next is 6.8 px.** A curve peaking 6 px up touched
  the box above. At 4.5 px it clears it by 2.75 px.

**Why the lines were not kept.** This was judged with the `ui-ux-design` skill and the design
guide's rule that a mark must carry something the page does not already say.

1. **Little that is new.** With one shared word a few words apart (BG 3.37, Evening darshan),
   three things already show the word twice: the red outline, the "two readings" chip and the
   "+". The arc repeats them.
2. **Worse with two words.** At Cc. Ādi 7.114, the two arcs run flat and nearly parallel over "in
   Bhagavad-gītā" and merge into one streak. You cannot see which arc goes to which word.
3. **Misleading on a long repeat.** At Arrival class, the two readings repeat "cannot hear.
   Understand?", and only "hear." gets a line. A flag's shared words come from the one-sided
   versions, so the line says one word is shared.
4. **No room.** The arcs live in the 6.8 px between lines, 2.75 px under the line above, and make
   the text look cramped.
5. **The idea does not carry over.** The research page's case for lines was "two lines
   crossing", which needs two rows, as in MeetEval's columns. The running text is one row, so
   nothing crosses: the lines become arcs over neighbouring words.

Mukul was shown the screenshots before and after, at the first three stretches above, and the
fourth after.

**Not checked, because the lines are not kept:** the panel opening and closing, the switch,
Earlier and Later, clicks through a line, the hover, and playing. They are the rest of the check
list, to run if the lines come back.

**After the revert:**

- 93 tests pass.
- On 8065, BG 3.37 at 41:00 to 42:00 renders as before: 31 runs, 2 of them flagged, no joined
  words, no line layer and no console errors.

**Not done here:** nothing was written under `data/reference`, and nothing was pushed. 8061 to
8064 were busy and were left alone; the app ran on 8065.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_app.test_views`: 93 tests, OK.
2. To see the trial:
   - run `git switch --detach ed0341e`;
   - start the app: `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8065`;
   - open `http://127.0.0.1:8065/lecture?lecture=bg-3-37-the-duty-of-a-human-being-brisbane&from=41:00&to=42:00`
     and scroll to "two readings";
   - stop the app, then `git switch import-counts-only-what-was-heard`.

## 2s. Update, 9 December 2026: tables 0.5, strict first (its own chat)

**Tables 0.4 was built and never written.** Its charge-back (commit `6d1dcc9`) passed its tests,
and then Mukul decided strict first. That commit stays as a tested checkpoint; the 0.4 format is
refused by the app.

**What Mukul decided, 9 December, evening (review figures only).**

- **No scorer allowance.** Every difference left after the scorer's normalisation is charged. The
  bake-off is untouched: `scripts/transcript_accuracy.py` did not change, and its 69 tests pass.
- **No forgiving rule.** Spelling, joined and English are labels a sorter gives, not rules that
  forgive. The SCOWL list stays, to name the English words.
- **The word list is the only forgiveness**, at every stop. Each entry is accepted by a person,
  with who, when and evidence. The verse finder's check stays, an English word gives a warning,
  and the condition "in at least 2 of the 100 lectures" is dropped. The list is empty.
- **A window** forgives only an identical word said just outside the stop.
- **Rule 7 stands:** the 56 stops sent back to their reviewer sit out of the figure.
- **Beside every figure:** the errors awaiting review, their distinct pairs, and the lowest the
  figure could go if every pair were accepted. A figure never appears without that line.

**How 0.5 counts.**

- `el_errors_strict`: each of SequenceMatcher's unequal blocks, charged at its longer side. It is
  the bake-off's count with the Indic marks off.
- `el_errors`, the figure's: strict, less what is forgiven (listed and window).
  `el_errors_import`, the import's own count with the allowance, is kept only to check the
  import's results against.
- Each charged piece gets one label: `spelling`, `joined`, `english` (either of those with an
  ordinary English word on one side, named), `different` or `one-text`.
- **Awaiting review:** a spelling, joined or english piece with words on both sides that the
  verse finder reads as the same. Only these could ever go on the word list. The lowest is
  (errors − awaiting) / words.

**The figures.** Export 2026-12-07T161906Z, unknown counted as heard, the owner's trial counted,
the claim "these ten lectures":

| | Strict, before windows | Figure | 95% interval | Awaiting review | Lowest, every pair accepted |
|---|---|---|---|---|---|
| English | 1,238 / 23,382 (5.29%) | 1,231 (5.26%) | 2.98% to 9.29% | 223 errors in 116 pairs, 157 stops | 4.31% (2.24% to 8.29%) |
| Sanskrit | 1,073 / 1,732 (61.95%) | 1,034 (59.70%) | 49.19% to 72.45% | 642 in 185 pairs, 507 stops | 22.63% (18.01% to 28.45%) |
| Bengali | 238 / 668 (35.63%) | 235 (35.18%) | 23.55% to 52.56% | 120 in 79 pairs, 62 stops | 17.22% (11.75% to 25.23%) |

- **Forgiven:** windows only, 49 (English 7, Sanskrit 39, Bengali 3). Nothing is listed, because
  the list is empty.
- **Charged by label:**

  | | spelling | joined | english | different | one-text |
  |---|---|---|---|---|---|
  | English | 127 | 37 | 158 | 301 | 608 |
  | Sanskrit | 595 | 148 | 15 | 102 | 174 |
  | Bengali | 115 | 12 | 17 | 47 | 44 |

**Against what the brief expected.**

- **The strict counts are the brief's exactly.** The figures are a little lower because the
  brief's numbers come before windows, which forgive 7, 39 and 3.
- **"About 266 distinct pairs, krsna/krishna 225"** describes what the import's allowance
  forgave. Measured, it is 246 distinct pairs and 697 errors, krsna/krishna 223.
- **What awaits review in the three figures is wider:** 337 distinct pairs and 985 errors (358
  and 1,017 over every language heard). It includes 172 pairs and 378 errors that the import
  charged too: caitanya/chaitanya written without marks, joins, and pairs labelled english such
  as alright/all right, it is/this and these/this.
- **93 of the allowance's errors do not await review.** The verse finder reads them as different,
  mostly a dropped visarga (gatah/gata, radhayah/radhaya), so the word list would refuse them; or
  the sorter put them into a wider piece.
- **The verse finder reads yaś and yasya as the same** ("s"). That is why a person accepts each
  entry, and nothing is accepted automatically.

**What was built.**

- `scripts/eval_tables.py`: format 0.5.
  - The pairs file `awaiting-review.tsv` sits beside the tables. It has one row per distinct pair
    (spellings, errors, times, label, the verse finder's reading, any English word, languages,
    lectures, stops, and one example in its sentence).
  - The manifest's rules and totals give what is forgiven by kind, charged by label and awaiting
    review.
- `scripts/eval_forgiven.py`: the sorter and its labels; the word-list loader, at version 2 with
  the lecture-count condition gone and English words warned of; windows.
- `scripts/eval_pieces.py` (new, standard library only): `describe` and `awaiting_pairs`, so the
  pages load in `.venv-eval`.
- `scripts/eval_estimate.py`: awaiting review beside every figure, with its own lowest and
  interval, withheld whenever the figure is. The checks that the tables add up now include the
  strict count and the awaiting errors.
- `scripts/eval_export_sde.py`: each manifest row carries strict, import, forgiven, awaiting and
  charged.
- `scripts/eval_app/`, page by page:
  - **Overview:** a line under the headline, a box in each tile, and each figure's lowest on the
    forest (see choice 6 below).
  - **Stop panel:** charged, forgiven, charged by label, and awaiting review.
  - **Lecture page:** awaiting review per language beside its counts.
  - **Lectures:** awaiting review and the lowest in each cell. Under 100 words, the lowest is the
    count the figure could fall to.
  - **Errors:** a line under each lecture's figure, the "Errors charged" tile, and an "Awaiting"
    column in the most-confused words.

  Tables 0.3 still load and say awaiting review is not counted; 0.4 is refused.
- `data/review/forgiven-words.json`: version 2, empty.

**Found on the way, and fixed.**

- **At 0.4 the app could not start in `.venv-eval`.** The views imported `eval_forgiven`, which
  needs the import, which needs `jsonschema`. `eval_pieces` fixes it, and a test now starts the
  pages without `jsonschema`.
- **The Errors page said the figure forgives "a romanisation a reader accepts".** Under 0.5 it
  does not, so the page's text now follows the tables' format.
- **The pairs file named a stop twice** when a pair came twice in it ("#0033 #0033"). Fixed, with
  a test.
- **The Stops page said "Errors" is the import's count**, less what the "both are right" rules
  forgive. It now says what the figure charges in the tables' own format (`views.stops_errors`),
  with a test.

**Choices made where the brief was silent.** Mukul confirmed 1 to 5 the same evening and asked
for 6 to be fixed.

1. Windows apply only at "both fine" stops that were not sent back. **Confirmed.**
2. The `english` label covers every look-alike with an English word on one side: a spelling, a
   join, or a join with a word just outside the stop. **Confirmed.**
3. The word list applies at sent-back stops too, though those sit out of the figure.
   **Confirmed.**
4. The word list went to version 2, because its conditions changed. **Confirmed.**
5. An entry whose two sides are both English words (it is/this) loads with a warning, not a
   refusal. **Confirmed.**
6. On the Overview's forest, English's lowest (4.31%) hid under its figure's dot (5.26%). **Fixed**
   (his words: "the lowest value must be visible even when it sits close to the figure").
   - **The cause.** One axis runs to past 80% for all three languages, so 0.95 points is about
     7 px there, inside the 14 px dot. Any mark on the dot's own row hides, a line to the dot
     included.
   - **What was chosen, with the `ui-ux-design` and dataviz skills.** A figure and its lowest are
     a before-and-after pair, which dataviz draws as a dumbbell: one hue, two marks and a line.
     Where marks collide it uses a leader line, never a mark moved off its value.
   - **So each language now has a sub-row just under its figure.** A tick sits at the lowest's
     true x, labelled "lowest 4.31%" under the line. A 2 px line in the language's hue runs from
     the tick to under the dot and up into it. The vertical offset keeps it visible however close
     the two values are, and x stays exact.
   - **The ring went.** Hollow dots already mean "the owner's trial" on the Lecture page.
   - **The label moved under the line.** To the tick's left, English's label ran across the 0%
     axis.
   - The legend key is a tick with its line.

**Tests:** 329 pass (`eval_forgiven` 59, `eval_tables` 91, `eval_estimate` 54, `eval_export_sde`
8, `eval_app` 117), and `transcript_accuracy`'s 69.

**Written under `data/reference`, with Mukul's yes, in this order.** The folder is git-ignored,
so nothing of it is committed.

1. `_work/both-are-right-2026-12-09/sent-back-2026-12-09.tsv` copied to
   `data/reference/review/sent-back-2026-12-09.tsv`: 56 stops, SHA-256 `ad468425…4e61`, the same
   bytes. This came first because it is the default `--sent-back` of `scripts.eval_tables`.
2. Tables 0.3, with their `sde/`, moved to `review/eval-tables-0.3/2026-12-07T161906Z/`.
   `review/eval/` was then empty.
3. Tables 0.5 built into `review/eval/2026-12-07T161906Z/` with the handoff's three commands
   (`eval_tables` with `--source` and `--count-unknown-as-heard`; `eval_estimate --owner-trial
   count --claim these-lectures`; `eval_export_sde`). The manifest records revision `c509801`,
   clean, and the sent-back list's hash. The figures are the scratch build's to the error: 1,231
   / 1,034 / 235 charged; 1,017 errors in 358 pairs awaiting review, over every language heard.

**Checked in Chrome** on 8061, first on the scratch build and then on these tables:

- Overview: the headline's line, the tiles, the others table, and the forest's lowest with its
  hover;
- Lectures, and the Lecture page's summary and tape;
- Errors: every cell's line, the tiles, the most-confused words;
- Stops: the lede, and Arrival class #0284 ("both are right", a window, 3 errors in 2 pairs
  awaiting review), opened and closed with Escape;
- no console errors.

All 28 Errors cells with a figure carry the line, and none overflows.

**Not done here:** nothing was pushed.

**Manual check.**

1. `.venv/Scripts/python.exe -m unittest tests.eval_forgiven.test_eval_forgiven tests.eval_tables.test_eval_tables tests.eval_estimate.test_eval_estimate tests.eval_export_sde.test_eval_export_sde tests.eval_app.test_views`
   should report 329 tests, OK.
2. Start the app with `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8061` and
   open `http://127.0.0.1:8061/`. The top bar says "tables 0.5". Under the headline, a line gives
   each language's awaiting review and lowest. Each tile has a grey "Awaiting review" box. On the
   forest, each language has a tick labelled "lowest …%" under its row, joined to the dot,
   English's included.
3. Open Errors. Under every lecture's figure, a muted line reads "awaiting N in P pairs, lowest
   X". The "Errors charged" tile gives the same for the language picked.
4. Open a stop from Stops whose answer is "both are right". Its panel lists "Charged, by label"
   and "Awaiting review".

## 2t. Update, 9-10 December 2026: review round 1 of the pairs awaiting review

**What was asked.** The 50 pairs awaiting review that hold the most errors (568 of 1,017, over
every language heard), one Plannotator card each: "is it the same word, only spelled another
way?" Each card showed the pair, its example stop in its sentence, up to two more places, how
many errors it settles and the code's label. The cards carried no recommendation, so nothing
anchored the answer. The sheet, its generator and the raw answers are in the git-ignored
`_work/review-round-1-2026-12-09/`.

**Mukul answered all 50** (9 December 2026, late):

| Answer | Pairs | Errors |
|---|---|---|
| Same word | 36 | 486 |
| Wait: "it requires more data, review after 10 more lectures; till then not forgiven" | 9 | 53 |
| Different word | 5 | 29 |

Different: huh / ha, it is / this, mahajano yena / maha janena, pranaya mahima / pranayama hima,
these / this. Held: ba he / bahe, govindanandini / govinda nandini, cari / chari, mayayapahrta /
mayaya apahrta, mrga mada / mrgamada, haya / ha i, haya / hoy, vina / bina, gaura anga / gauranga.

**Recorded, at his yes in chat ("yes please do these 3", 10 December):**

1. `data/review/forgiven-words.json` version 3, schema `forgiven-words/2`: the 36 entries, and
   two new lists, `different` and `held`. Every decision records `decided_by` or `accepted_by`
   as the role `steward` (the repository is public), the date, and the card, places and example
   stop as evidence; a held pair also records `until` (10 more lectures reviewed after this
   export).
2. The code (`scripts/eval_forgiven.py`, f0c4bc7): a pair decided `different` stays charged and
   no longer awaits review, in either order (`this / it is` at Cc. Ādi 9.46 stop 0481 went with
   `it is / this`); a `held` pair still awaits review and nothing forgives it; a pair decided
   twice, or a version 1 list holding decisions, is refused. Two entries warn as English, as
   designed, and he accepted both: alright / all right and mad man / madman.
3. Tables 0.5, the estimate and the explorer's files rebuilt in place, `--replace`, from revision
   f0c4bc7, clean. The tables before round 1 are kept in
   `_work/review-round-1-2026-12-09/tables-0.5-before-round-1/`.

**The figures** (TRIAL export 2026-12-07T161906Z, these 10 lectures):

| Language | Before | After | Awaiting review before | After | Lowest before | After |
|---|---|---|---|---|---|---|
| English | 5.26% | **4.95%** (2.70-9.07%) | 223 in 116 pairs | 133 in 92 | 4.31% | 4.38% |
| Sanskrit | 59.70% | **37.76%** (29.95-47.60%) | 642 in 185 | 249 in 151 | 22.63% | 23.38% |
| Bengali | 35.18% | **30.69%** (21.40-44.02%) | 120 in 79 | 88 in 66 | 17.22% | 17.51% |

The list forgives 74, 380 and 30 errors. Over every language heard, 498 errors in 316 pairs
await review. The lowest figures rose because the 5 different pairs can no longer be forgiven.
At BG 3.37 stop 0292 "bona fide" sat inside a longer piece: the list forgave that word alone
(2 errors), and `mahajana mahajana / maha jana maha jana` now awaits review as its own pair.

**Tests.** The five evaluation suites, 336 tests, and `tests/transcript_accuracy`, OK. One test
held "the real list is empty, version 2"; it now holds round 1 (version 3, 36 entries, 5
different, 9 held, the two warnings). Two tables tests name the manifest's new counts.

**Next round.** The generator in `_work/review-round-1-2026-12-09/make_cards.py` takes the top
of `awaiting-review.tsv`; round 2 must leave out the `held` pairs (`WordList.held_pairs()`).

**Manual check.** Open `http://127.0.0.1:8061/`. The headline reads 5.0% in English, 37.8% in
Sanskrit and 30.7% in Bengali; each tile's "Forgiven" line says "listed 74", "listed 380" and
"listed 30". (Superseded by round 2, section 2u.)

## 2u. Update, 10 December 2026: review round 2

**What was asked.** The next 50 pairs awaiting review with the most errors, the 9 pairs held in
round 1 left out: 122 of the 445 errors still to ask, 2 to 4 a pair. Same cards as round 1; the
guide now says what he decided in round 1 about endings (nayane / nayana is one word) instead of
calling another grammatical form a different word. One card came pre-set: guna / gun to
"different", quoting his words in chat on 9 December ("gun is english word while guna is
sanskrit term"); he left it as is. Sheet, generator and answers in the git-ignored
`_work/review-round-2-2026-12-10/`.

**His answers:** 27 the same word (67 errors), 21 held until 10 more lectures are reviewed (50),
2 different (5): acha acha acha / chacha, and guna / gun.

**Recorded, at his yes in chat ("yes please do", 10 December):** word list version 4 (50621ea):
63 entries, 7 different, 30 held. Tables, estimate and explorer files rebuilt in place from
50621ea, clean; the tables before round 2 are in
`_work/review-round-2-2026-12-10/tables-0.5-before-round-2/`. A "same" answer covers both
orders, so `kaviraja / kaviraj` went with card 40's `kaviraj / kaviraja`.

| Language | After round 1 | After round 2 | Awaiting review | Lowest |
|---|---|---|---|---|
| English | 4.95% | **4.88%** (2.64-9.03%) | 133 → 114 errors | 4.38% → 4.39% |
| Sanskrit | 37.76% | **35.39%** (27.79-45.08%) | 249 → 204 | 23.38% → 23.61% |
| Bengali | 30.69% | **29.34%** (19.89-43.27%) | 88 → 79 | 17.51% |

Over every language heard, 425 errors in 286 pairs await review; 103 of those errors are in the
30 held pairs.

**Rounds stop here for now (recommended, 10 December).** Without the held pairs about 322 errors
remain, about 1.3 a pair, so a third round of 50 would settle some 70-80. The next round is worth
holding until more lectures are reviewed: pairs then gather more errors, and the 30 held pairs
come due at the same time.

**Manual check.** Open `http://127.0.0.1:8061/`. The headline reads 4.9% in English, 35.4% in
Sanskrit and 29.3% in Bengali; each tile's "Forgiven" line says "listed 90", "listed 421" and
"listed 39".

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
| `published`, `elevenlabs`, `settled` | The three texts as counted (0.3, §2l): the settled text less words another stop settles, and each version's words with its own word for each reached word kept here. `settled` is null when no text is settled, and empty when the answer is "not the lecturer" | Package versions; `review_import.counted_stop` |
| `reached` | Words the settled text holds beyond the stop's own (0.3, §2l): `at`, `side`, `settled_by`, and the word in each text. Empty when nothing reaches, null when nothing is settled | `scripts.reaching_words` |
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

**8 December 2026:** the viewer was seen working on its own examples and is the wrong fit for a
lecture view. A Lecture page of our own is proposed instead. See 2j.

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
a dashboard of Mukul's own, in another project.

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
- Still open from the research: the disfluency-forgiving second figure; whether some stops may
  be reviewed twice. Which spellings count as equal was decided on 9 December 2026 (end of 2l).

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
