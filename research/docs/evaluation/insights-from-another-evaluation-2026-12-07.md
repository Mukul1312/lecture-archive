# What another evaluation project's research tells this evaluation (2026-12-07)

**The question.** Another evaluation project of Mukul's, outside this repository, researched
evaluation frameworks, run trackers, speech scoring tools, harnesses and statistics between
26 November and 1 December 2026. Which of its findings carry over to this archive, where a
recording is an hour long and the reference is what reviewers heard?

**How to read this page.** Every finding here is second-hand. It was read on 7 December 2026 in
that project's research notes. It was not re-checked at its source, and nothing was run on this
archive. Tool versions are those of 1 December 2026. The notes say how each finding was
reached, and the tables keep that label:

| Label | Meaning |
|---|---|
| probe | Run there, on made-up data |
| code | Read there in source at a pinned commit; not run |
| docs | Taken from the tool's own documentation |
| search | Seen only in a search result |

Nothing about that project's own data or results is repeated here. Only what it found out about
public tools and methods.

## The answer

Six things carry over, and none of them needs a framework.

1. **An evaluation feels unstandardised when its own contracts are missing, and no tool fixes
   that.** The contracts: every result names the scorer that made it, one report shape, a schema
   for each system under test, an uncertainty on every figure, models run from the code. This
   archive lacks two of them. It has two scorers with two
   definitions of an error ([check 2](instrument-checks-2026-11-29.md#2-extra-words-are-charged-to-no-language)),
   and no review figure carries an interval. It already has part of the first contract: a review
   result names the git revision and the SHA-256 of its inputs (seen on 7 December in
   `results/TRIAL-2026-12-07T161906Z`). Whether a result made with uncommitted scorer changes is
   refused or marked was not checked.

2. **The unit is the cluster, and ten clusters are few.** Here the cluster is the lecture. In a simulation with 12 clusters of 5 cases (probe, made-up
   numbers), intervals that treated cases as independent covered the truth 68 to 77% of the time
   where 95% was claimed. Resampling whole clusters and taking percentiles covered 91 to 93%. A
   t-interval on cluster totals and an exact sign-flip test held 95 to 96%.
   **`scripts/span_score.py` uses the middle one**: `bootstrap_interval` and `beats` resample
   lectures and take percentiles (read 7 December). So its intervals are probably a little
   narrow at ten lectures, and a "separated" verdict from `beats` is a little easy to get. How
   many lectures each published verdict used was not checked. The recipe is
   [below](#the-statistics-recipe).

3. **The aligner decides which word is blamed.** Two aligners gave identical error counts on
   seven made-up sentences, and blamed different words in three of them (probe). One breaks ties
   by unit cost, the other by how alike the letters are. In this archive an error is charged to a
   language, so the tie-break can move an error between English and Sanskrit without changing the
   total. That is an inference from their probe, not a measurement here. Slice 1 of the build
   plan (`word_errors`) should carry a test for it.

4. **Missing, wrong, inconclusive and excluded are four different things.** Several published
   harnesses turn the last three into scores (code): one scores an empty transcript as zero
   errors, one drops failed predictions from the denominator, one counts a failed judge call as a
   fail, one silently compares only the cases two systems share. This archive has its own entry in
   that list: a stop answered "not the lecturer" is settled as empty text, and every word there is
   charged as an invented word. On the evening darshan that is 729 of 1,685 answers. It is
   excluded speech counted as wrong. The stop table needs the four states and a coverage figure
   beside every rate.

5. **Three tool verdicts change details of our plan.**
    - **MeetEval** ships no Windows build. Its install failed without Microsoft's C++ build
      tools (probe). Slice 5 will land on its fallback unless those are installed.
    - **`texterrors`** has keyword precision and recall and Windows builds (probe ran). It is a
      candidate for the key-term measure. **`fstalign`** tags reference words with accepted
      alternative wordings and reports an error rate per class (docs). It is the closest
      published design for the open question of which spellings count as equal. Neither was
      tried here.
    - **The trackers and frameworks that send data out** (promptfoo, DeepEval, Weave, Braintrust)
      break this evaluation's rule that nothing leaves the machine.

6. **Inspect AI is the one framework that passed that review, and it would fit only part of
   this archive.** It suits a bake-off: several recognisers, the same recordings, stored outputs, one
   scorer. It does not supply what the review figures need: which words were heard, sampling
   weights, trial answers, reviewer error. It has no paired comparison, no error for a ratio such
   as a word error rate, and no hash of the dataset (code). It was only ever run on made-up
   20-second cases. By default it copies the audio into every log, about 1.9 MB per minute per
   case (probe, extrapolated). An hour-long lecture would add about 114 MB to each system's log
   unless the path is passed instead (our arithmetic).

## Everything that research checked

### Evaluation frameworks for language models

| Tool | What was found | How | Verdict in that review |
|---|---|---|---|
| Inspect AI 0.3.293 | Scores stored outputs with no model call and keeps string grades per fact. No telemetry, viewer on 127.0.0.1, no outbound connection. No paired comparison. About 140 releases in twelve months, breaking changes shipped as patch releases | probe, code | Fits; pin one exact version |
| promptfoo 0.126 | Needs Node 22. With telemetry switched off it still sends one event. Bought by OpenAI, announced March 2026 | probe, code, search | No |
| DeepEval 4.3.6 | One number per metric; the per-fact detail is not saved. Usage tracking on by default. Uploads whole runs when a vendor key is in the environment | probe, code | No |
| OpenAI Evals | Last package release May 2024. The hosted service shut down on 30 November 2026 | docs | No |
| lm-evaluation-harness 0.4.13 | Built to call models; scoring stored text needs a fake model class | code | No |

### Run trackers

None was installed or run.

| Tool | What was found | How | Verdict in that review |
|---|---|---|---|
| MLflow 3.18 | Runs on a local SQLite file with no account. The only tracker with paired tests and intervals, marked experimental. Grades other than numbers and yes/no are left out of its totals. Usage tracking on by default, metadata only in the code read | code, docs | Possible later, as a local run browser |
| Arize Phoenix 22.1 | One local process. Versioned datasets, runs that cannot be overwritten. Source-available licence. Its documentation and its code disagree on default analytics | code, docs | Not now |
| Langfuse 4.90 | The best native fit for categorical grades. Self-hosting is seven services and about 25 GiB of memory at the documented minimum | code, docs | Not now |
| W&B Weave | Forces a login and a remote server. Its default error reports can carry content | code, docs | No |
| Braintrust | The control plane is always the vendor's cloud. A score is a number from 0 to 1 | code, docs | No |

### Speech scoring tools

| Tool | What was found | How | Verdict in that review |
|---|---|---|---|
| `asr_eval` (one pinned commit) | The only tool surveyed whose alignment keeps character positions. One maintainer, no commit since March 2026 | code, probe | Keep the pin |
| jiwer 4.0 | Same error counts as `asr_eval`; different words blamed in 3 of 7 cases. Word positions only | probe | A cross-check in tests at most |
| MeetEval 0.4.3 | Made for meetings with several speakers. No Windows build | probe | Not relevant to short recordings |
| Hugging Face `evaluate` | A thin wrapper over jiwer. Its own page says it is in maintenance mode | code | Not relevant |
| Open ASR Leaderboard normaliser | Deletes "mm", "er", "em" and "hum" as fillers. Counts a word split in two as no error. The leaderboard reports no intervals | code, traced by hand | An extra labelled column at most |
| NVIDIA NeMo evaluator | Scores stored outputs. Heavy: PyTorch, Lightning, Python 3.12 or later | code | Not relevant |
| `texterrors` 1.1.9 | Letter-aware alignment, several systems against one reference, keyword precision and recall, Windows builds | probe | Optional diagnostic |
| `fstalign` | Tagged reference words with accepted alternative wordings; error rate per class. C++ build, no Windows route documented | docs | Design reference |
| NIST SCTK `sc_stats` | The reference definition of paired tests between two recognisers. Archived in 2023 | code | Definition only |
| MedWER, medical-jiwer, KARMA's metrics, a cookbook recipe | Each scores a list of terms. One matched "0.5" with "05" | code, one probe | None adopted |
| Six entity-error tools (ie-eval, agwer, nlptutti, semanticwer, NEER, ContextASR-Bench) | Named in results | search | Not read |

### Harnesses and benchmarks looked at as models to copy

None was run.

| Tool | What was found | How | Verdict in that review |
|---|---|---|---|
| AU-Harness | Calls a model endpoint. A failed judge call scores 0.0. Its results carry no commit or hash | code | Borrow ideas |
| lmms-eval | Replays only its own logs. Has clustered standard errors, a paired t-test and a power calculation | code | Borrow ideas |
| Kimi-Audio-Evalkit | Predicting and scoring are separate steps with a file between them. Drops empty predictions from the denominator | code | Borrow one idea |
| UltraEval-Audio | Records each stage per case, so rescoring needs no second run | code | Borrow ideas |
| VoiceBench | The same items in text and in audio, as a control | code, docs | Borrow one idea |
| AudioBench, lighteval | A non-commercial licence; no audio. lighteval now runs on Inspect | docs, code | Not relevant |
| KARMA | Pins each dataset by commit and each prompt by name and version. A judge reply it cannot parse counts as "not met" | code | Borrow ideas |
| HELM, MedHELM | In maintenance mode since June 2026 and pointing to Inspect. Scores an empty transcript as zero errors | code, docs | Borrow ideas |
| ACI-Bench, PriMock57 | Designs for scoring speech and the note written from it. One pairs outputs to references by row position | code, papers read in full | Borrow ideas |
| Three later studies | The same writer is given a perfect transcript and the recogniser's transcript, so the two kinds of error can be told apart | papers, read in part | Borrow ideas |

### General tooling and annotation

| Tool | What was found | How | Verdict in that review |
|---|---|---|---|
| DVC 3.67 | Hashes declared inputs and reruns only what changed. No case log, viewer or interval. 98 packages, usage tracking on by default, a new owner since November 2025, no release since March 2026 | code, docs | Not now |
| Hydra | Composes configuration files | docs | Skip; plain TOML is enough |
| Golden-file tests (syrupy, or plain JSON) | Freeze the scorer's output on made-up cases, so a scorer change shows as a difference | docs | Adopt whichever route |
| `just`, Snakemake | A task runner; a workflow engine | docs, search | Optional; too heavy |
| Label Studio, free edition | Audio regions and links between marks. Reviewer assignment and agreement figures are in the paid edition only | docs | Not for reviewer agreement |
| Argilla 2.8 | Text spans. No workflow for audio regions was established | docs | Not chosen |

## The statistics recipe

From that research's statistics notes, which read Miller (2024) and Cameron and Miller
(2015) in full and ran the simulation above. It is a recommendation there, not a finding, and it
is proposed here, not adopted.

- **Per system.** The rate is total errors over total words, `W = ΣE / ΣN`. Its standard error
  comes from the lectures: for each lecture `r = E − W·N`, then
  `SE = sqrt(G/(G−1) · Σr²) / ΣN` for `G` lectures. The interval uses the t distribution with
  `G − 1` degrees of freedom, not 1.96. Print the number of lectures beside every figure.
- **Between two systems on the same lectures.** The difference is
  `ΔW = Σ(E_A − E_B) / ΣN`, with the same standard error taken on the per-lecture differences.
  The test is an exact sign-flip: swap the two systems' labels within each lecture, in all `2^G`
  ways. With six lectures that is 64 patterns, and the smallest two-sided p-value is 2/64, or
  0.031 (our arithmetic). All six lectures must agree in direction to get there.
- **A resampling interval stays as a second display only**, and says that it is optimistic with
  this few lectures.
- **Rare errors are counts with exact bounds**, never a rate alone and never a resampled rate.
  Zero events in 60 independent cases still allows a rate up to 4.9%. Words inside one lecture
  are not independent, so a bound computed over words is optimistic and must say so.
- **Repeating a run adds nothing when stored outputs are replayed.** The score is the same
  every time.
- **Fewer than 20 to 50 clusters counts as few** (Cameron and Miller). With ten clusters and
  the usual 1.96, a test that claims a 5% error rate is wrong about 12% of the time.

The archive's own index already says the lecture is the unit and prefers a t-interval. What this
adds is the formula for a ratio, the exact test for two systems, and the measured size of the
shortfall in the method `span_score.py` uses today.

## Practices worth copying whichever route is taken

- **Golden-file tests of the scorers** on made-up cases.
- **A run manifest**: git revision, a flag for uncommitted changes, and the hash of each scorer
  file, beside the input hashes our results already record.
- **Predicting and scoring as separate steps with a plain file between them**, so a hosted
  service's output, a colleague's run and a local model all arrive in one shape.
- **Compare two systems only on the cases both have, and list the cases left out.**
- **Write down, before the final scoring run**, the comparison, the measures, the denominators,
  the unit, the tests, and how missing outputs are handled.
- **A four-page dashboard** (overview, every wrong item, one case, totals and scoring) maps
  onto ours as overview, every wrong stop, one lecture, totals and scoring.

## What does not carry over

- **The shape of the problem.** That research was done for short recordings scored against
  written answer keys, across several systems. This one estimates an error rate from what
  reviewers heard, on hour-long recordings, mostly for one recogniser. Its hard parts are
  sampling, coverage and reviewer error. No tool in the tables addresses them.
- **The judge.** Inspect's natural place is a language-model judge added as a checked second
  layer. Here ADR-0017 rejects any meaning-based score, so that place does not exist.
- **A semantic error rate** beside the word error rate. Bringing one here would reopen
  ADR-0017.

## What this would change in the build plan

Proposals. Nothing is built, and the plan stays on hold as its section 2a says.

| Where | Change |
|---|---|
| Slice 1, `word_errors` | A test that the language an error is charged to does not depend on an arbitrary tie-break |
| Slice 2, `eval_tables` | Four states per stop (missing, wrong, inconclusive, excluded) and a coverage figure beside every rate. "Not the lecturer" is excluded |
| Slice 2, the manifest | Add the uncommitted-changes flag and the scorer-file hashes |
| Slice 5, MeetEval | Decide before starting whether to install the C++ build tools or go straight to the fallback |
| Slice 8, the estimator | The recipe above. Re-run any verdict that came from `span_score.beats` and see whether it holds |
| The bake-off | The one piece that could move onto Inspect AI later |

## Decisions that are Mukul's

- Whether the bake-off moves onto Inspect AI later.
- Whether a semantic figure is wanted here at all, given ADR-0017.
- Whether to install Microsoft's C++ build tools for MeetEval.
- Whether the statistics recipe replaces the resampling interval as the main one.

## What is not validated

- **Nothing on this page was checked at its source by this repository.** A tool may have
  changed since 1 December 2026.
- **Nothing was run on this archive's data.** The simulation used made-up numbers and balanced
  clusters. Our lectures differ in length, which makes few-cluster methods do worse.
- **The effect of tie-breaking on language attribution is an inference.**
- **Inspect AI was never run on an hour-long recording or on ten thousand cases.**
- **The trackers were read, not run.** The harness precedents were read, not run.

## Where this came from

Read on 7 December 2026 in the research notes of another evaluation project of Mukul's, outside
this repository: its reviews of frameworks, run trackers, speech scoring tools, harnesses and
statistics, mostly at their summary pages and findings. What exactly was read is recorded in the
git-ignored working records, `data/reference/analysis/evaluation-research-2026-12-07/`.

No search or page-reading tool was used for this page, so it has no link audit of its own. That
project's recordings, transcripts and results were not opened.
