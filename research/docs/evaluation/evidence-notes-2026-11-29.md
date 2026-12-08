# Evidence notes (2026-11-29)

What each source says, with where it says it. Source numbers (S-A1, S-D21 and so on) are listed
with their links and read coverage in [sources and links](sources-and-links-2026-11-29.md).

Three labels are used throughout:

- **Read:** stated in a document or paper that was read.
- **In code:** read in source code, at a pinned commit.
- **Run:** executed here, on toy inputs unless stated.

Anything carried over from other kinds of speech to this archive is marked **carried over**.
Almost none of these sources studied romanised Sanskrit inside English.

## 1. The handbook's terms against this archive

The handbook is an interview guide (S-H). It says its own numbers "are rules of thumb from
practice, not fixed limits" (line 15), so it is used here as a checklist and for vocabulary,
never as evidence for a figure.

| What a report should hold | Handbook | This archive today | State |
|---|---|---|---|
| The same text rules applied to both sides | Q17, Q162 | `normalise` and `fold` run on reference and transcript alike | Has |
| Raw and normalised figures both logged | Q17 | `wer_strict` exists in one command line only | In part |
| Character error rate beside word error rate | Q17, Q153 | Recommended in September, not built | Lacks |
| Error per language for code-switched speech | Q29 | English, Sanskrit and Bengali are separate tracks | Has |
| One table of spellings that count as equal | Q29 | A fuzzy rule (`recognisable`, 0.8 similarity), never checked against judged cases, applied only when the published word has diacritics | In part |
| Language-identification accuracy | Q29 | Reviewers' language corrections are being collected as a test set; no figure yet | In part |
| Slices (by channel, noise, domain, length) | Q35, Q114 | By language and by distance from a Sanskrit word; not by lecture kind, decade, venue or audio quality | In part |
| Entity accuracy | Q35 | None, though keyterm lists exist | Lacks |
| Error types and the most-confused word pairs | Q35 | Wrong, missing, extra; grammar, disfluency, content. No confusion-pair table | In part |
| Hallucination rate on silence and music | Q28, Q35 | The answers that would give it exist; no metric | Lacks |
| Confidence checked for calibration | Q28 | Whisper's was (49.6% right in the lowest quarter, 98.5% in the highest); ElevenLabs's is untested | In part |
| Paired comparison by resampling | Q35, Q153 | `span_score.beats` resamples lectures, paired | Has |
| A locked test set, a separate development set, versions | Q109 | None. Melbourne has served as the development set for every decision. Published packages are fixed and hashed, which is the base for one | Lacks |
| Double annotation, adjudication, agreement as the floor | Q17, Q108, Q109 | Adjudication exists. No stop is reviewed twice, by decision | In part |
| Known-answer questions slipped in to check reviewers; a senior check of 5 to 10% | Q108 | A spot check is designed. The export of 3 November holds one supervisor record | Lacks |
| The bias from showing a draft measured | Q108 | Agreed pieces show one text. The contract names the risk and says it is not measured | Lacks |
| A written transcription guideline | Q107 | The scorer's rules say what counts. Reviewers are guided by a supervisor, with no written rule for refrains, false starts or spelling | In part |
| A regression set that a change must pass | Q101 | `verse_truth.json`, the placement gate and the contract's rules. No accuracy gate | In part |
| A fair bake-off: same audio, same rules, blind scoring | Q156 | Done for nine systems on Melbourne and two on six archive lectures, with audio preparation recorded | Has |
| A report that answers a product question and shows the worst errors | Q35, Q160 | Research pages do this unevenly | In part |

Three sentences from the handbook bear directly on the review's design:

- On pre-filling a draft for annotators: it "increases speed 2-3x but creates bias, so you must
  measure the difference" (Q108, line 1347).
- On the floor: "if two annotators disagree by 8%, the model won't meaningfully go below that"
  (Q17, line 238).
- On a reviewer who is fast and scores well on known answers while a checker finds many errors:
  "The gold set is exposed or easy, or they rely on the pre-fill without listening" (Q108,
  line 1351).

## 2. `asr_eval`

`SibNN/asr_eval` at commit `b2f15a5` (S-A1), its paper (S-A4), and two probes run in an
existing environment that already had it installed. Upstream has not moved since 9 March 2026
(S-A2).

**What it is.** A library for scoring a transcript against a reference written in a small
notation, with a viewer. The notation is its contribution:

- `{Kṛṣṇa|Krishna}`: either is right (`align/parsing.py:201-205`, `247-275`).
- `{uh}`: optional, may be present or absent (`parsing.py:277-279`).
- `<*>`: anything, including nothing (`align/transcription.py:31-41`).
- `[sa! bhakti-yoga]`: a flag on these words, such as a language (`parsing.py:374-448`).

**Findings that decide its use here.**

1. **It cannot align a whole lecture.** The aligner builds a full table of Python objects.
   Run: 47 to 80 microseconds and about 375 bytes per cell. Carried to 10,000 by 10,000 words
   that is 1.3 to 2.2 hours and about 37 GB for one lecture and one system (extrapolated, not
   run). Its own guide warns of "long recordings (10+ minutes of speech)"
   (`docs/source/guide_alignment_wer.rst:129-135`). There is no chunking, and word times play no
   part in scoring.
2. **Its word count is not the standard one.** The reference length is the shortest
   alternative in every block, and wildcards count zero (`align/alignment.py:505-516`), while
   errors are counted on the alternative that matched. Run: reference `{a|b c d}`, transcript
   `b x y` gives 2 errors over 1 word, a rate of 200%. Adding a shorter alternative lowers the
   count for every system. The guide's view is that "choosing a correct denominator is not
   crucial", which holds for ranking and not for a claim against 5%.
3. **Its tokeniser handles composed IAST and nothing else in this archive.** There is no
   Unicode normalisation anywhere in the package. Run: `Kṛṣṇa` in composed form is one token;
   the same word in decomposed form is seven; Devanagari `कृष्ण` is five. Hyphens always split.
   The shipped normalisers are all Russian (`normalizing/`).
4. **Its notation collides with ours.** Run: `He said [Haribol! Jaya] prabhu` turns `Haribol`
   into a flag name and drops it from the text; a stray `}` silently drops the words before it.
   Bracketed editorial text must be removed before this parser sees a transcript.
5. **Its statistics are thin.** One resampling of recordings, 100 rounds, with the 10% and 90%
   points as the default band (`align/metrics.py:143-147`, `231-232`). The averaged rate is
   clipped to 100% (`metrics.py:116-121`). No significance test exists in code, although the
   documentation mentions "statistical testing".
6. **It is early.** One contributor, 52 commits in 24 days, version 0.4.0 not on the package
   index, Python 3.12 or newer, and no unit tests on the metric code. A defect was read in
   code: the two-system comparison builds its second word list from the first system's errors
   (`bench/evaluator.py:540-545`).

**One use that needs no adoption.** With a plain reference and default options its error
count equals edit distance; its tests assert that against `nltk` (`tests/test_align.py:17-32`).
On span-sized inputs it is an independent check of our own counts. Not run against our scorer.

**A warning its own paper gives.** Alternatives added because models wrote them bias the
reference toward those models: "Failing to do this may occasionally result in a biased
dataset" (S-A4, Appendix C).

## 3. Another evaluation project's practices

A separate evaluation project of Mukul's, outside this repository. Its evaluation documents and
code were read; none of its data was opened. What was read is recorded outside this
repository's history, because it describes another project
(see [sources](sources-and-links-2026-11-29.md#where-the-working-records-are)).

**Practices that carry over**, all of them about the control around evidence:

| Practice | What it does | Here |
|---|---|---|
| Name the claim before the number | Separate each claim from the evidence it needs. Label results "disagreement" until a reference is frozen | ADR-0017 does this in prose. The results file could carry the label |
| Sign-off bound to a hash | Approval names the SHA-256 of the exact text; any edit voids it | Already the rule for packages and answers |
| Record what seeded a reference | A reference that began as one system's output keeps that fact, and the report states the anchoring risk | Agreed pieces show reviewers one text. Not recorded as a risk in results |
| The list of cases is fixed first | Missing outputs cannot shrink the denominator | The import does this per lecture; a refused lecture drops out silently from comparisons |
| The recording is the unit | Repeats and segments are not cases | `bootstrap_interval` resamples lectures |
| Run each system twice | A change seen once can also appear without the intervention | Not done. "Scribe v2" is a name, not fixed weights |
| Counts, never a fuzzy credit | Each named item is found, wrongly found or missed; an empty list needs an explicit "none here" | Fits verse identification |
| Never overwrite a result | New directory each time, with the script beside it | The import rewrites `results/<export>/` |

**About `asr_eval`**, confirmed here in the source: the averaged rate is clipped, the
resampling defaults to 100 rounds, and the summary uses the 10% and 90% points. The rate is
better computed, unclipped, from the raw counts.

## 4. Label Studio

Version 1.23.2 (29 September 2026). Official documentation, the upstream source at that tag,
the installed package, and seven issue threads (S-C1 to S-C46). Nothing was run on audio.

| Question | Finding | Source |
|---|---|---|
| Can the free edition measure agreement between two annotators? | No. "Agreement metrics" is marked unavailable for Community, as are assigning reviewers, overlap settings, ground-truth marking and role-based access | S-C1, checked at source |
| Is the paid agreement measure a word error rate? | No. It is edit-distance similarity, by character or word. A word-error measure needs a custom metric, Enterprise only | S-C16, S-C17 |
| Can volunteers sign in with Google? | Not in Community: email and password only. Single sign-on is Enterprise only | S-C14, S-C20 |
| Does it handle a 60 to 90 minute file? | Its vendor lists "Audio length longer than 30 minutes" as a known limit. The waveform path downloads and decodes the whole file in the browser | S-C29, checked at source; S-C39 `MediaLoader.ts:217-281` |
| Can a reviewer split or merge segments? | Only in the Enterprise transcription interface | S-C8 |
| Can it show a machine transcript to correct? | Yes: timed predictions import as editable regions | S-C10 |
| Does audio have to be public? | No: signed links or a server proxy from a private bucket | S-C12, S-C13 |
| Is its export stable? | No version field and no promise found | S-C11 |
| Does it phone home? | Yes by default: usage analytics and error reporting are on until switched off | S-C40 `core/settings/base.py:731` |

Users report the playback cursor drifting on long files, 250 to 500 ms in one report and about
3 seconds in another (S-C42, issues 10061 and 3924).

**What follows for the four possible roles.**

- **A verbatim reference of whole lectures:** only by cutting lectures into pieces of 20 to 30
  minutes, with no split or merge. The review app's fully answered packages already produce a
  checked text.
- **Two reviewers and their agreement:** the free edition stores both people's work but cannot
  hide one from the other and computes nothing. The contract already says which program owns
  this: adding a second reviewer "touches only the app" (`contracts/review/README.md`, line 102).
- **Settling disagreements:** the app has a page for it.
- **Tagging error types:** generic span labelling only.

One narrow use remains: transcribing short random windows from scratch, by one person on one
machine, to find speech that neither text wrote down. Label Studio can be run this way with
reporting switched off.

## 5. The statistics of an accuracy claim

**Words are not independent trials.** "W is really a rate ... and not a probability ... error
events do not occur independently" (S-D1, section 1). Measured cost of ignoring it:

| Data | Interval treating sentences as the unit | Treating speakers as the unit | Source |
|---|---|---|---|
| Three sets of 7,400 to 8,300 words, 20 speakers, 90% | ±1.1 to 1.3 points | ±2.1 to 2.9 points | S-D1, Table 1 |
| LibriSpeech test-other, 33 speakers, rate 10.1%, 95% | 9.66 to 10.53 | 8.40 to 12.20 | S-D4, Table 3 |
| Simulation with dependence inside blocks | The usual interval held the truth 41 to 77% of the time instead of 95% | 94 to 96% | S-D3, Table 1 |

**Carried over:** a lecture plays the part a speaker plays in these papers.

**A review of disagreements alone cannot give an absolute rate.** "No information about the
relative performance of A1 and A2 is available from utterances on which they are both right or
both wrong" (S-D2, section 3). It is the right design for comparing two systems and not enough
for a rate. Counting agreed words as right lowers the rate by the agreed share times the error
inside agreed text.

**How rare are errors where systems agree?** Where at least 7 of 8 recognisers agreed, 0.6% of
tokens were wrong; 78 of 4,914 verified errors sat where all 8 agreed (S-D12, partly read).
That is eight-way agreement on clean English. Nothing measures one edited transcript agreeing
with one recogniser, except [check 3](instrument-checks-2026-11-29.md#3-places-where-both-texts-agree).

**The estimator.** Word error rate from a stratified sample is a ratio of weighted totals, not
an average of rates (S-D6, equations 8 to 11). With pieces sampled inside lectures, the
variance has a between-lecture part and a within-lecture part, and the interval uses a t value
with lectures minus one degrees of freedom (S-D10, chapter 5). A unit with no chance of being
sampled has no estimate (S-D11). Choosing what to check by the model's own uncertainty, without
weighting back, overstates error (S-D7, figure 8a).

**Sorting by confidence saves work.** Grouping utterances by the recogniser's own confidence
cut the labelling needed by about 30% for the same precision; grouping by noise level did not
help (S-D6, section 5).

**Machine estimates of error cannot stand in for people.** Set-level misses of 1 to 5 points on
sets whose true rate was 7 to 28% (S-D15, S-D17), and a correlation of 0.16 with real error on
non-native English meetings (S-D18).

**The human floor.**

| Condition | Two transcribers differ by | Source |
|---|---|---|
| Careful transcripts, broadcast news | 1.3%; 81% of it punctuation | S-D21, checked at source |
| Careful transcripts, telephone conversation | 4.1 to 4.5%; 95% judgment calls on contractions, fast speech and disfluencies | S-D21, checked at source |
| Quick transcripts, English, five kinds of speech | 3.5 to 9.6% | S-D21, Table 3 |
| Commercial transcripts of three university lectures against a careful verbatim text | 7.7 to 12.0%, mostly words left out | S-D26, partly read |
| Four annotators, code-switched Arabic and English | 17.4% by words, 8.2% by letters, put down to spelling with no standard | S-E9, checked at source |

Careful transcription with checks costs about 50 times real time (S-D21, Table 1).

**Carried over:** a lecture by one practised speaker is nearer broadcast news than telephone
talk, so two careful reviewers might differ by 1 to 4% on the English. For Sanskrit and Bengali
in transliteration the floor may sit above 5% unless one spelling is fixed. Neither is measured
on this kind of audio by any source.

**Confirming a shown text is not transcribing.** Every human figure above comes from people
producing a transcript. Two studies of untrained people correcting shown text found many errors
left in (S-D27, S-D31). No source measures trained reviewers.

**How many lectures.** A 1998 paper gives the one worked argument found: about 100 divided by
the error rate in independent examples, multiplied by about 10 when examples cluster by writer
or speaker, with at least 100 speakers (S-D32, partly read). A later survey notes the field has
not redone this for speech (S-D34).

## 6. What to measure beyond one rate

### Reference style

Two public sets were transcribed twice by the same service, once verbatim and once lightly
edited (S-E1, read in full, tables checked at source):

| System | Against verbatim | Against edited | Either accepted |
|---|---:|---:|---:|
| Rev, verbatim model (podcasts) | 8.03 | 12.33 | 5.43 |
| Rev, edited model (podcasts) | 12.47 | 7.06 | 5.24 |
| OpenAI (podcasts) | 11.21 | 9.62 | 5.45 |
| Rev, verbatim model (earnings calls) | 7.74 | 14.57 | 6.35 |

"If we had only gotten one style-version of the transcript, Rev's model would always look
better if the style matched." Removing fillers, stutters and repeats by rule did not close the
gap: 11.21 fell only to 9.23. This is the same effect as ADR-0017's 19.1% against 3.2%, measured
by someone else.

Two public benchmarks from one group take opposite positions: one scores punctuation and case
(S-E6), the other strips them, and removes fillers, before scoring (S-E5). The second names
verbatim scoring as future work.

Indian-language speech has a precedent for keeping both texts: one large corpus transcribes
"exactly as spoken" first, then standardises in a second pass by experts (S-E15, section 6).

### Text rules and Indic text

Whisper's rules for non-English text delete combining marks, which in Indic scripts are vowel
signs. On a standard test set that alone moved Malayalam by 152 points and Hindi by 22
(S-E3). Latin letters with diacritics survive if they are in composed form. **Run, on a
re-typed copy of Whisper's two functions:** under its English rules `Kṛṣṇa` becomes `krsna` and
`Krishna` stays `krishna`, so the two are not made equal, and `Vedānta-sūtras` becomes two
words.

### Code-switched and transliterated words

| Method | What it does | Result | Source |
|---|---|---|---|
| Transliterate both sides to one script, then score | Removes script choice as an error | Hindi 31.5% to 20.6%; Bengali 48.1% to 36.5%. It also invents errors where two transliterations are both acceptable | S-E11 |
| Score only the embedded words (PIER) | Errors at tagged words over the number of tagged words | Training on single-language data improved the overall rate by 5% and worsened the embedded words by 39% | S-E8 |
| Letters after transliteration | | Agreed best with human correction effort: 0.80, against 0.55 for the word rate and 0.67 for a meaning-based score | S-E9 |
| Mixed units | Characters for one language, words for the other, errors split by the language of the reference word | Extra words have no reference word; the paper does not say where they go | S-E12 |

The last row is the gap [check 2](instrument-checks-2026-11-29.md#2-extra-words-are-charged-to-no-language)
found in our own scorer.

**Sanskrit.** One 78-hour corpus of read prose: 21.94% by words and 3.10% by letters on the
same output, and 17.79% once joined and split words were set aside (S-E10). The corpus has no
verse: "modelling ASR systems for verses would require additional resources". A live lecture
outside its training data scored 51.5%. Two Indian benchmarks report Sanskrit by words only
(S-E14, S-E15). No source states that letters are the preferred unit; the Sanskrit paper uses
both.

### Invention and omission

Three working definitions exist, and all count per clip:

| Definition | How it is found | Rate reported | Source |
|---|---|---|---|
| Text where there is no speech | Feed audio with no speech | 40.3% of 301,317 clips for Whisper large-v3; "thank you" was a quarter of them | S-E18 |
| Phrases never spoken, appended to accurate text | Run twice, compare, review by hand | 1.4% of transcriptions of 10-second clips; none for six other vendors on the same clips | S-E16 |
| Fluent text unrelated in meaning | Thresholds, or a language model reading both texts | The threshold rule agreed with people 0.00; people agreed with each other 0.71 | S-E17, S-E19 |

Padding real speech with non-speech raised the rate from 0% to 44.5% as the padding grew to 30
seconds (S-E18, Table IV). The largest study "removed all music", so nothing measures
chanting. For long recordings two cheap signals are used: the rate of extra words and the count
of repeated five-word runs (S-E22).

### Names and rare words

| Measure | Definition | Finding | Source |
|---|---|---|---|
| Biased and unbiased rate | Error on words in a list, and on all others; an extra word counts toward the list if it is on it | 14.1% against 2.4% on a set scoring 3.65% overall | S-E20 |
| Entity rate | The rate restricted to tagged entities | Person names 42 to 52% against 11 to 18% overall, the worst class for every system | S-E7 |
| Entity miss rate | One minus entities found over entities present | Given the list, some systems emit the entities everywhere: the miss rate falls while the overall rate does not | S-E21 |

### Word timing

| Measure | Reference needed | Finding | Source |
|---|---|---|---|
| Share of boundaries within 10, 25, 50 and 100 ms | Hand-corrected boundaries | 33, 68, 88 and 97% for a classic aligner; two annotators differ by about 26 ms | S-E24 |
| The same, on words recognised correctly | The same | On recordings averaging 531 s: mean error 11.7 s, median 30 ms for one aligner. After dropping words over 500 ms out: 36 ms and 24 ms | S-E23 |
| A word counts if its text matches and it falls within a collar | Hand-verified word times | Recall only 45 to 65% at 200 ms, because recognition and timing are mixed | S-E22 |

### Meaning-based scores

| Score | Checked against | Agreement | Source |
|---|---|---|---|
| Embedding distance | 73,000 human ratings of ten-word English utterances | 0.59 at best, against 0.36 for the word rate | S-E27 |
| A rubric applied by a language model | People applying the same rubric to 172 Hindi sentences | 0.94 | S-E28 |

The rubric gives no penalty for proper-noun spelling, which would also forgive a wrong name.
Neither reads the audio.

## 7. Where sources disagree

- **Resampling speakers: right, or too cautious?** One paper presents it as the valid choice
  (S-D3); the same authors later argue it can be too wide and offer narrower intervals that rest
  on a model (S-D4).
- **"Human error" moves with effort.** The same audio gave 5.9% and 11.3% from one vendor and
  5.1% and 6.8% from selected transcribers with many passes; "the human error rate on this task
  must themselves be considered a moving target" (S-D24).
- **Scoring with or without punctuation** (S-E5, S-E6, above).
- **`asr_eval`'s paper, guide and code** give three different rules for the reference length
  and two orders for breaking ties (S-A1, S-A4).
- **Label Studio's guide** tells Community users to set annotations per task in "Quality
  settings", a page documented only for paid editions (S-C22 against S-C1).
