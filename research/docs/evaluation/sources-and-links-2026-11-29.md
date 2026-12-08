# Sources and links (2026-11-29)

What was read for the [evaluation topic](index.md), how fully, and what failed. All retrievals
were on 29 November 2026.

## How the research was done, and what was lost

The work was split into five branches read by separate research agents, plus the reading and
measuring done directly. Four branches were stopped by a usage limit at the moment they
reported back.

| Branch | Subject | State |
|---|---|---|
| A | `asr_eval` source review | Complete write-up saved; only its closing summary was lost |
| B | Another evaluation project's practices | Complete and delivered |
| C | Label Studio | Complete write-up saved; only its closing summary was lost |
| D | The statistics of an accuracy claim | Complete write-up saved; only its closing summary was lost |
| E | What to measure beyond one rate | **Stopped before its write-up.** Notes on all six of its questions and the downloaded paper texts were saved. Its list of every link it considered, and its own gaps list, were not written |

So for branch E this page lists only the sources its notes record.

!!! warning "Corrected the same day: this page is not the full list of links"
    This page lists the sources the research **used**. It leaves out links a search returned
    that nobody opened, and it first said branch E's unrecorded links could not be recovered.
    Both were wrong to leave standing. Mukul pointed out a forum thread the search had returned
    that appears nowhere here. The session's saved tool records hold every result, so the
    complete list has been rebuilt from them: [every link the tools returned](link-audit-2026-11-29.md),
    327 links, of which 54 had been written down nowhere and 194 only in working notes.

    The first version of that list, an hour earlier, said 331 links and 35 searches. Both were
    over-counts by the program that built it, found while it was being tested: a link met by two
    agents was counted twice, and the session records store some search results twice, which
    made four searches look as if they had been sent twice. 31 searches were sent. The list is
    now built by `link_audit.py` in the research skill, which has tests for both.

**Checked again at the source after the branches finished**, because a recommendation rests on
them:

- `asr_eval`: the reference-length rule, the tokenising pattern, the clipped average, the 100
  rounds, the 10% and 90% points, and the long-recording warning, each at the cited line.
- The other evaluation project: three passages of its evaluation guide.
- Label Studio: the edition table and the 30-minute limit, fetched again.
- S-D21: the 1.3% and 4.1 to 4.5% disagreement figures and the 50 times real-time cost.
- S-E1: the four rates quoted from its tables and both quotations, fetched again.
- S-E7, S-E9, S-E10, S-E16, S-E18, S-E22, S-E23, S-E24: the figures quoted, found in the saved
  paper texts.

Not checked again: every other figure, which rests on the branch's own reading.

## Where the working records are

The branch write-ups, the notes, the probe scripts and outputs, and the saved paper texts are in
`data/reference/analysis/evaluation-research-2026-11-29/`, which git ignores. Two reasons: the
paper texts are copyrighted, and the inventory of the other evaluation project describes it in
detail that does not belong in this repository's history. That folder holds the full ledgers,
including branch D's audit of 138 links.

## Local sources

| ID | Source | Read |
|---|---|---|
| S-H | Voice AI interview handbook, a local study file of Mukul's, 2,269 lines | All headings; in full: Q11, Q17 to Q19, Q27 to Q29, Q34, Q35, Q101 to Q103, Q107 to Q109, Q114, Q126, Q131, Q153, Q156, Q160, Q162 and the closing notes. Not read: speech synthesis, voice agents, serving, training, security |
| S-L | This repository at commit `e1d33dd` with uncommitted changes: ADR-0017; `where-every-word-stands.md`; the agreement-checking handoff; the method page; the first review answers; `contracts/review/README.md` lines 31 to 136; `docs/review-packages.md` lines 96 to 176; `scripts/transcript_accuracy.py`, `review_import.py` and `span_score.py` in full; `compare_hosted.py` lines 1 to 215 | As listed |
| S-L2 | `review-assistance/docs/requirements.md` | In full |
| S-B | Another evaluation project of Mukul's, working files read on 29 November 2026 | Its evaluation documents and code. None of its data was opened. No test was run |

## Branch A: `asr_eval`

| ID | Source | Link | Read |
|---|---|---|---|
| S-A1 | `SibNN/asr_eval`, local clone at `b2f15a5` (9 March 2026) | <https://github.com/SibNN/asr_eval> | Alignment, parsing, matching, metrics, evaluator and dataset code, the guides and the tests. Not read: correction, CTC and model wrappers |
| S-A2 | Upstream state | GitHub API for the same repository | Commits, releases, contributors, pull requests, issues, test runs |
| S-A3 | Package index entry | <https://pypi.org/pypi/asr_eval/json> | Versions and requirements |
| S-A4 | Sedukhin and Kostin, "asr_eval: algorithms and tools for multi-reference and streaming speech recognition evaluation", version 1, 28 January 2026 | <https://arxiv.org/abs/2601.20992> | In full, with appendices A to C. Figures as captions only |
| S-A5 | Documentation site | <https://sibnn.github.io/asr_eval/> | Index only; the same text was read from the repository |
| S-A6 | Two probes run in an existing environment | Local | Tokenising, the notation, counts, flags, averaging and timing, on toy inputs |

Not run: the dashboard, streaming evaluation, the test suite. The company's own repository
host was not opened.

## Branch C: Label Studio

46 records. The ones the notes rest on:

| ID | Source | Link | Read |
|---|---|---|---|
| S-C1 | Compare Label Studio editions | <https://labelstud.io/guide/label_studio_compare> | Whole page; fetched twice |
| S-C2 to S-C4 | Audio, TextArea and Paragraphs tags | <https://labelstud.io/tags/audio> and siblings | Whole pages |
| S-C5 to S-C8 | Transcription templates, including the Enterprise one | <https://labelstud.io/templates/react_audio> and siblings | Whole pages; the Enterprise page was cut at 16,000 characters |
| S-C10, S-C11 | Importing predictions; exporting | <https://labelstud.io/guide/predictions>, <https://labelstud.io/guide/export> | Whole pages; one export section was not returned |
| S-C12, S-C13 | Storage; Google Cloud Storage | <https://labelstud.io/guide/storage>, <https://labelstud.io/guide/storage_gcp> | Whole pages |
| S-C14 | Adding users | <https://labelstud.io/guide/signup> | Whole page |
| S-C16, S-C17 | Agreement metrics; custom metrics | <https://docs.humansignal.com/guide/agreement_metrics>, <https://docs.humansignal.com/guide/custom_metric> | Whole; the second cut at 25,000 characters |
| S-C20 | Single sign-on | <https://docs.humansignal.com/guide/auth_setup> | Whole page |
| S-C22 | Labelling guide | <https://labelstud.io/guide/labeling> | Whole page |
| S-C29 | "Data is not shown on the labeling screen", updated 26 August 2026 | <https://support.humansignal.com/hc/en-us/articles/16373613347597-Data-is-not-shown-on-the-labeling-screen> | Whole article; fetched twice |
| S-C37, S-C38 | Releases and repository facts | GitHub API for `HumanSignal/label-studio` | 30 releases listed; four release notes read |
| S-C39 | Source at tag `1.23.2` | <https://github.com/HumanSignal/label-studio/tree/1.23.2> | 14 files, the audio loading and decoding code in full |
| S-C40 | Installed package 1.23.2 and SDK 2.1.2 | Local | Settings, project and task code, the converter, the built front end by string search |
| S-C42 | Seven issue threads: 10061, 9934, 7775, 9103, 3924, 7809, 5511 | <https://github.com/HumanSignal/label-studio/issues/10061> and siblings | Whole threads. Six more as search excerpts only |

Vendor blog and pricing pages (S-C21, S-C32 to S-C34) were read and are used only for prices,
never for a limit. No Label Studio instance was run on audio.

## Branch D: statistics

38 sources. Read in full: S-D1, S-D2, S-D3, S-D6, S-D17, S-D21, S-D24, the main text of S-D7 and
chapter 5 of S-D10.

| ID | Source | Link | Read |
|---|---|---|---|
| S-D1 | Bisani and Ney 2004, "Bootstrap estimates for confidence intervals in ASR performance evaluation" | DOI 10.1109/ICASSP.2004.1326009 | Full |
| S-D2 | Gillick and Cox 1989, "Some statistical issues in the comparison of speech recognition algorithms" | DOI 10.1109/ICASSP.1989.266481 | Full, from a re-typeset copy; some equations garbled |
| S-D3 | Liu and Peng 2020, "Statistical testing on ASR performance via blockwise bootstrap", version 2 | <https://arxiv.org/abs/1912.09508> | Full |
| S-D4 | Liu and Peng 2023, "Modeling dependent structure for utterances in ASR evaluation" | <https://arxiv.org/abs/2209.05281> | Most; tables complete |
| S-D6 | Pylkkönen, Drugman and Bisani 2016, "Optimizing speech recognition evaluation using stratified sampling" | <https://www.isca-archive.org/interspeech_2016/pylkkonen16_interspeech.pdf> | Full |
| S-D7 | Kossen and others 2021, "Active testing: sample-efficient model evaluation" | <https://arxiv.org/abs/2103.05331> | Main text full; later appendices not read |
| S-D10 | Lu, sampling course notes built on Lohr's textbook | <https://math.unm.edu/~luyan/stat472572/chapter5.pdf> | Chapter 5 full; chapters 4 and 7 in part. **Lohr's book itself was not read** |
| S-D11 | Ripley 2007, "Analysis of sampling plans" | <https://www.stats.ox.ac.uk/~ripley/StatMethods/Sampling.pdf> | Sampling sections; from a search excerpt |
| S-D12 | Karbalaie and others 2026, cross-model disagreement in medical transcription | <https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1829902/full> | Part: abstract, results sections, one table |
| S-D15 | Ali and Renals 2018, "Word error rate estimation for speech recognition: e-WER" | <https://aclanthology.org/P18-2004.pdf> | Nearly full |
| S-D17 | Chowdhury and Ali 2023, "Multilingual word error rate estimation: e-WER3" | <https://arxiv.org/abs/2304.00649> | Full |
| S-D18 | Yuksel and others 2023, "NoRefER" | <https://arxiv.org/abs/2306.12577> | Sections 1 to 4 |
| S-D21 | Glenn and others 2010, "Transcription methods for consistency, volume and efficiency" | <https://aclanthology.org/L10-1587.pdf> | Full; fetched twice. One passage was scrambled by two-column extraction |
| S-D22, S-D23 | Xiong and others 2016; Saon and others 2017 (human parity) | <https://arxiv.org/abs/1610.05256>, <https://arxiv.org/abs/1703.02136> | The human-performance sections only |
| S-D24 | Stolcke and Droppo 2017, "Comparing human and machine errors in conversational speech transcription" | <https://arxiv.org/abs/1708.08615> | Full |
| S-D26 | Hazen 2006, alignment and correction of human transcripts of lectures | <https://people.csail.mit.edu/hazen/publications/Interspeech2006-Hazen.pdf> | Part: abstract and section 2 |
| S-D27 | Kolkhorst and others 2012, user corrections for lecture transcription | <https://aclanthology.org/2012.iwslt-papers.10.pdf> | Part; co-authors not confirmed |
| S-D31 | Marge and others 2010, crowd transcription of meeting speech | <https://aclanthology.org/W10-0716.pdf> | Part |
| S-D32 | Guyon and others 1998, "What size test set gives good error rate estimates?" | DOI 10.1109/34.655649 | Part: the correlated-data derivation was not read in full |
| S-D34 | Aksënova and others 2021, "How might we create better benchmarks for speech recognition?" | <https://aclanthology.org/2021.bppf-1.4.pdf> | Two paragraphs here; more under S-E29 |

**Failed or missing.**

- NIST's own description of its matched-pairs test: two archived copies returned nothing.
- Lohr's textbook: contents page only.
- The second e-WER paper: not read. The three places that report e-WER's figures do not agree.
- No primary source was found for a chance-corrected agreement measure for free transcription.
- A known candidate on how recogniser accuracy affects transcribers (Gaur and others 2016) was
  not retrieved.

## Branch E: what to measure

30 sources, from notes. Read in full, or the full main text: S-E1, S-E3, S-E4, S-E5, S-E7, S-E8,
S-E9, S-E10, S-E18, S-E23, S-E28. The other 19 were read in the sections named.

| ID | Source | Link | Read |
|---|---|---|---|
| S-E1 | McNamara and others 2024, "Style-agnostic evaluation of ASR using multiple reference transcripts" | <https://arxiv.org/abs/2412.07937> | Full; fetched twice |
| S-E2 | Radford and others 2022, Whisper | <https://arxiv.org/abs/2212.04356> | Sections 3.1, 3.2, 3.8, 3.9, 4.4, 4.5, 5, 6 and the normalisation appendix |
| S-E3 | Manohar, Pillai and Sherly 2024, "What is lost in normalization?" | <https://arxiv.org/abs/2409.02449> | Full; one table body did not extract |
| S-E4 | Wagner, Thallinger and Zusag 2024, "CrisperWhisper" | <https://arxiv.org/abs/2408.16589> | Full; curves not inspected |
| S-E5 | Srivastav and others, Open ASR Leaderboard, a later revision | <https://arxiv.org/abs/2510.06961> | Main text; version number not confirmed |
| S-E6 | Gandhi, von Platen and Rush 2022, "ESB" | <https://arxiv.org/abs/2210.13352> | Sections 3 and 5 and one appendix |
| S-E7 | Del Rio and others 2021, "Earnings-21" | <https://arxiv.org/abs/2104.11348> | Full |
| S-E8 | Ugan and others 2025, "PIER" | <https://arxiv.org/abs/2501.09512> | Full |
| S-E9 | Hamed and others 2022, "Benchmarking evaluation metrics for code-switching ASR" | <https://arxiv.org/abs/2211.16319> | Full text; two tables read with column uncertainty |
| S-E10 | Adiga and others 2021, "Automatic speech recognition in Sanskrit" | <https://arxiv.org/abs/2106.05852> | Main text and tables; Devanagari examples did not extract |
| S-E11 | Emond and others 2018, transliteration-based scoring | <https://research.google/pubs/transliteration-based-approaches-to-improve-code-switched-speech-recognition-performance/> | Part, substantial; author copy |
| S-E12 | Shi, Feng and Xie 2020, ASRU 2019 code-switching challenge | <https://arxiv.org/abs/2007.05916> | Section 3.4 |
| S-E13 | Javed and others 2023, "Svarah" | <https://arxiv.org/abs/2305.15760> | Sections 3 to 6 |
| S-E14 | Bhogale and others 2023, "Vistaar" | <https://arxiv.org/abs/2305.15386> | Sections 2, 4 and 5 |
| S-E15 | Javed and others 2024, "IndicVoices" | <https://arxiv.org/abs/2403.01926> | Sections 6 to 9 |
| S-E16 | Koenecke and others 2024, "Careless Whisper" | <https://arxiv.org/abs/2402.08021> | Sections 1 to 4 |
| S-E17 | Frieske and Shi 2024, hallucinations in neural ASR | <https://arxiv.org/abs/2401.01572> | Sections 1, 3.3 to 3.5, 4 to 6 |
| S-E18 | Barański and others 2025, Whisper hallucinations on non-speech audio | <https://arxiv.org/abs/2501.11378> | Full |
| S-E19 | Atwany and others 2025, hallucination in speech foundation models | <https://arxiv.org/abs/2502.12414> | Sections 3 to 7 in part |
| S-E20 | Le and others 2021, contextual biasing | <https://arxiv.org/abs/2104.02194> | Sections 2, 4 to 6 |
| S-E21 | Wang and others 2025, "ContextASR-Bench" | <https://arxiv.org/abs/2507.05727> | The metrics paragraph and two results paragraphs |
| S-E22 | Bain and others 2023, "WhisperX" | <https://arxiv.org/abs/2303.00747> | Section 3 |
| S-E23 | Rousso and others 2024, forced alignment compared | <https://arxiv.org/abs/2406.19363> | Full |
| S-E24 | McAuliffe and others 2017, "Montreal Forced Aligner" | <https://www.isca-archive.org/interspeech_2017/mcauliffe17_interspeech.pdf> | Section 3 in part |
| S-E25 | Kürzinger and others 2020, "CTC-segmentation" | <https://arxiv.org/abs/2007.09127> | Sections 3 and 4.1 |
| S-E26, S-E27 | Kim and others 2021 and 2022, semantic distance | <https://arxiv.org/abs/2104.02138>, <https://arxiv.org/abs/2110.05376> | Method and results sections |
| S-E28 | Parulekar and Jyothi 2025, "LASER" | <https://arxiv.org/abs/2510.07437> | Main text; correlation figures not inspected; venue not confirmed |
| S-E29 | Aksënova and others 2021, better benchmarks | <https://aclanthology.org/2021.bppf-1.4.pdf> | Sections 2.2, 3.1 to 3.3, 3.6 to 3.8, 5 |
| S-E30 | Szymański and others 2020, "WER we are and WER we think we are" | <https://arxiv.org/abs/2010.03432> | Sections 2 to 4 |

Two pieces of code were read for this branch: Whisper's normalisers at commit `26a7cacc`, and
the front page of `revdotcom/fstalign`. The Whisper probe ran a re-typed copy of two functions,
not the installed package.

**Seen only as search excerpts, and used nowhere as evidence:** four 2026 papers on judging
transcripts with a language model.

## Tools and cost

- Search and page reading: Exa. Papers in HTML form from arXiv where one existed.
- Firecrawl: one call recorded, in branch D, which returned nothing usable. Branches A and C
  recorded none. Branch E stopped before reporting its usage; its notes show plain downloads.
- No personal name, project name or email address was placed in any query.

## Counts

- Papers and reports: 68 (38 in branch D, 30 in branch E). Read in full or nearly so: 22
  (11 in each branch).
- Label Studio documents, code and issue threads: 46 records.
- `asr_eval`: 6 records.
- Local files: the handbook, this repository's evaluation code and records, and another
  evaluation project's working files.
