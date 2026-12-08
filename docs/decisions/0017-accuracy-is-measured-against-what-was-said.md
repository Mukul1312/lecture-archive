# ADR-0017 — "95% in each language" means 95% of what was said; the published transcript shows where to look but is never the yardstick

**Date:** 2026-10-31 · **Status:** Accepted 2026-10-31 · **Governs:** the accuracy target in every
language; the meaning of every accuracy figure produced by `scripts/transcript_accuracy.py`,
`scripts/compare_hosted.py` and `scripts/review_import.py`
**Supersedes:** nothing · **Superseded by:** —

---

## In one paragraph

The archive's target is AI transcripts at about 95–100% accuracy **in each language separately**.
Mukul stated on 31 October 2026 what that means: measured against **what was heard**, each
language's word error rate is at most 5%. The published transcripts cannot be that yardstick,
because they are a processed text in which grammar and disfluencies were corrected. Mukul
confirmed this while reviewing the arrival address from the USA. In his words: although we will
use the published text to review our transcript, the published text will not become the perfect
yardstick. Its job is to show the review **where to listen**, by comparing it with the AI's
text. What reviewers hear at those places is recorded as what was said. That checked text, not
the published one, is what accuracy is measured against.

---

## 1. Context

`review-assistance`'s requirements set the target on 29 October 2026: "about 95–100% accuracy
in each language separately" (its `docs/requirements.md`, §7). They did not say what accuracy is
measured against. Two texts were available, and they differ on purpose.

- **The published transcripts** (taptajivanam.com, 100 lectures with audio). Every
  archive-wide figure so far was scored against them, including the replication's 11.7% English
  for ElevenLabs ([archive-replication](../../research/docs/transcription/archive-replication-2026-10-10.md)).
- **One verbatim reference:** the Melbourne lecture. Its subtitles were checked word for word
  against the audio by the owner. The listening brief calls it the only verbatim text in the
  corpus (`data/reference/MELBOURNE-LISTENING-BRIEF.md`, A1). The methodology already holds the
  archive to that standard: "this is a verbatim record of what he said"
  ([methodology](../../research/docs/transcription/methodology-2026-09-23.md), on rejecting
  semantic metrics).

On 30 October Mukul reviewed every stop of the 8-minute arrival address himself, as a trial in
the review app's dev project. He ruled that those answers must not be applied to the published
transcript and said he would give the reason later. This record gives it.

**Mukul's account, 31 October 2026:** the published transcripts are "a processed version of
original ASR"; in the processed version, grammar, disfluencies and similar are corrected; he
validated this while reviewing the arrival address. His conclusion: "although we will use the
published text for reviewing our transcript, the published text will not become the perfect
yardstick." How the original text was made is his account. This repository holds no record
of it.

## 2. Decision

1. **What the target means.** For each language, the AI transcript's word error rate against
   what was said is at most 5%. Accuracy is 1 − WER. Each wrong word, missing word and extra
   word counts as one error. English, Sanskrit, Bengali and Odia are measured apart, never
   combined (AGENTS.md).
2. **What counts as "what was said".** This is the scorer's existing definition, unchanged by
   this record:
    - **Not counted:** filler sounds (`um`, `uh`, `er`, `erm`, `mm`, `hmm`, `mhm`, `ah`, `eh`;
      [`transcript_accuracy.py:39`](../../scripts/transcript_accuracy.py)), and editorial notes
      such as speaker labels and bracketed text (`remove_written_only`, line 137).
    - **Counted, because they were said:** false starts and repeated words.
    - **No differences:** contractions and their expansions, and numbers written as digits or
      words (`normalise`, line 527).
    - **Accepted when a reader would recognise the word:** romanised Sanskrit words and names
      (`recognisable`, line 202). English stays strict, so `soles` for `souls` is an error.
3. **The published transcript is never the yardstick.** A figure scored against it measures
   **distance from an edited text**: AI errors plus the editor's changes, mixed together. It
   must be labelled that way, never as accuracy.
4. **The published transcript is the finder.** The review compares it with the AI's text, and a
   person listens where they differ. The reviewers' answers record what was said. Those answers,
   together with the agreement samples (places where both texts match, checked to see whether
   both are wrong), build the verbatim yardstick.
5. **The two texts stay separate.** Review answers are never applied to the published
   transcript, which keeps its edits for readers (Mukul, 30 October 2026). The checked verbatim
   text is a second text, kept for measuring.

## 3. Evidence

All figures are from the arrival address, `arrival-address-from-usa-no-question-of-disappointment-and-pessimism-in-mahaprabhu-s-line-bhubaneswar`,
unless stated otherwise.

| Measurement | Value | Where |
|---|---|---|
| ElevenLabs against the **published** text, English | 140 errors in 733 words (19.1%) | `data/reference/analysis/hosted-comparison.json` |
| ElevenLabs against **what the reviewer heard**, English | 24 errors in 749 checked words (3.2%) | `data/reference/review/results/TRIAL-2026-10-30T135524Z/` |
| The published text against what the reviewer heard, English | 180 errors in the same 749 words | the same |
| Words only ElevenLabs heard (the published text left them out) | 123: the published text misses 110, ElevenLabs 0 | the same |
| Word-disagreement stops where the reviewer chose ElevenLabs's version | 126 of 139 | [first review answers](../../research/docs/transcription/first-review-answers-2026-10-30.md) |
| …of those, grammar or a false start only | 77 (72 grammar, 5 disfluency) | the same |
| …of those, a word with meaning | 49: 31 replaced, mostly the editor's word choice; 17 left out; 1 added | the same |
| Edits that lose or change meaning | about 9 of 139; one (#0046) makes the published text wrong ("the lame become eloquent speakers"; the verse says the dumb) | the same |
| Stops where the reviewer chose the published version | 9: real ElevenLabs mishearings and dropped words, 2 of them spelling only | the same |
| ElevenLabs against Melbourne's **verbatim** reference, English | 10.7% WER | [commercial bake-off](../../research/docs/transcription/commercial-bakeoff-results-2026-09-23.md) |

**What the evidence does not show, and what argues against generalising it:**

- **The trial is one 8-minute lecture, reviewed by one person (the owner), in the app's dev
  project.** Its answers are a TRIAL and are applied nowhere.
- **24 errors is a floor, so 3.2% is a lower limit.** The import counts every word where the
  two texts agree as checked and correct. This lecture had no agreement samples to test that.
  Disagreements longer than 12 words are never asked, and the import counts them as agreed
  too.
- **Not every human transcript is edited.** Melbourne's original subtitles were right on 495 of
  512 lines before checking (`review-assistance` `docs/requirements.md`, §1).
- **How much each published transcript was edited is not measured.** ElevenLabs's English
  distance from the published text ranges from 5.5% (Cc. Ādi 7.114) to 19.1% (the arrival
  address) across seven lectures (`hosted-comparison.json`). That suggests the amount of
  editing varies, but it does not show it, because each figure mixes AI errors with edits.

## 4. Alternatives rejected

| Alternative | Why it lost |
|---|---|
| Score against the published transcript, as every archive-wide figure has so far | On the arrival address it charges ElevenLabs 140 errors where the reviewer found 24. It measures the editor as much as the AI. |
| A "clean verbatim" yardstick that forgives false starts and repetitions, as an editor would | It moves the yardstick toward the editor, so a recogniser that tidies speech scores better for writing what was not said. The archive's standard is a verbatim record (methodology). |
| A meaning-based metric (BERTScore and similar) | Already rejected in the [methodology](../../research/docs/transcription/methodology-2026-09-23.md). It rewards paraphrase: Deepgram's fluent English "translation" of a Bengali song would score well. |
| Apply review answers to the published transcript, making it verbatim | The published text is edited on purpose for readers. Mukul ruled on 30 October that review answers are not corrections to it. |
| Leave "accuracy" undefined until more lectures are reviewed | Every figure produced meanwhile would be read as accuracy. The arrival address already shows what that does to the numbers. |

## 5. Consequences

- **Existing figures change meaning, not value.** Every figure scored against a published
  transcript is a distance from an edited text. That includes the archive replication's 11.7%
  English and 15.6% Indic, and the per-lecture figures in `hosted-comparison.json`. Research
  pages that call these WER or accuracy need a dated note. Not yet done.
- **"The English ranking replicates" needs re-examining.** It sets Melbourne's 10.5% (verbatim
  yardstick) beside the archive's 11.7% (edited yardstick). Under this record those are not the
  same measurement. The ElevenLabs-over-Sarvam gap is less affected, because both systems were
  scored against the same edited text. Even so, a system that tidies speech the way an editor
  does would be favoured by it.
- **ElevenLabs alone may not meet the target in English.** Against the one verbatim reference
  it scores 10.7% WER, about 89% accuracy. If the archive's lectures behave like Melbourne, the
  AI transcripts need correction to reach 95%, not only measurement. This is not yet shown on
  any archive lecture.
- **The review's results are the only accuracy figures for archive lectures.** Until the
  import's known faults are fixed, they are upper limits:
    - agreed words are counted as correct;
    - unasked long disagreements are counted as agreed;
    - the scorer forgives a spelling difference only when the published word has diacritics
      (`Kṛṣṇa`/`Krishna` costs nothing, `Gour`/`Gaur` costs one error).
- **What is known about every word, group by group, is kept on a living page:**
  `research/docs/transcription/where-every-word-stands.md`. This record stays fixed. That page
  changes as packages, answers and fixes arrive.
- **Melbourne remains the only verbatim text that can test the measuring method itself.** Run
  the stop method on Melbourne's original subtitles, answer every stop from the verbatim text,
  and compare the result with the known 10.7%. This is proposed, not built.

## 6. Revisit trigger

A lecture whose review is complete, where reviewers chose the **published** version at more
than half of its word-disagreement stops. The arrival address is at 9 of 139. Such a published
transcript is close to verbatim, and could serve as a yardstick for that lecture alone. A new
record would then say which lectures qualify and how that was measured.

## 7. What this record does not decide

- Whether the review's job is to **measure** the AI's accuracy (check enough to know) or to
  **correct** every lecture (check everywhere the AI may be wrong). This is open with Mukul.
- How stops are built: ADR-0016, decision 3, is still open.
- Which spelling the checked text keeps, and which spellings count as equal for names without
  diacritics.
- Whether filler sounds should count. The scorer's current rule is kept.
- Whose speech counts toward the lecturer's transcript. Questioner turns are question 6 in
  `review-assistance`'s requirements.
- How Bengali and Odia are to be measured at all. The five published review packages hold 126
  Bengali words and none labelled Odia.
