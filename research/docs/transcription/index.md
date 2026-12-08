# Transcription

**The question.** About 3,766 of Gour Govinda Swami's lectures need transcripts a devotee can
read while listening. The speech is trilingual — English, Bengali and Sanskrit, switching inside
single sentences — and someone has to correct whatever the machine produces. Which system, and
what will the correcting cost?

## The answer, as it stands on 2026-09-23

**Hosted services beat every local model, and there is no single winner.**

| | best system | what it gives |
| --- | --- | --- |
| English (≈88% of the words) | **ElevenLabs Scribe v2** | 10.5% wrong against Whisper's 17.6% |
| Sanskrit | **fused**, or ElevenLabs + keyterms | 36.8% and 42.6% — *see the correction below* |
| Bengali | **flex `bn mixed`, and nothing else** | 49.5%; every other system is over 55% |
| Fewest words lost | **all three combined** | 405 dropped against Whisper's 746 |
| Fewest corrections | **ElevenLabs alone** | **459 stops against Whisper's 627 — 27% less labour** |

The measure that matters is **edit sites**: the number of places a corrector must stop and type.
Every earlier improvement — a bigger model, turning off Whisper's no-speech skip rule, fusing two
local systems — moved *words* while leaving *stops* flat. ElevenLabs is the first change that
reduces the work itself.

**Read-along is no longer blocked on timing.** Two of the nine systems — flex and Sarvam —
emit no word times at all, so the transcript had no way to be followed while listening. Forced
alignment now supplies a start and end for every word, agreeing with the paid systems
[more closely than they agree with each other](forced-alignment-2026-09-23.md).

**Before transcribing at scale**, read
[what to settle first](before-scaling-2026-09-23.md) — the remaining risks are no longer
technical. Every figure on this page rests on **one 66-minute lecture**, and the one other
corpus ever tried reversed the ranking.

**Still open:** whether to spend ~$760 on ElevenLabs alone, or ~$2,000 for the three-way
combination that recovers the most speech. Before any spend: hand-mark ~100 word onsets so the
timings can be stated as accuracy rather than agreement, test the chosen route on a second
lecture, and measure the corpus's real average length, which every cost figure multiplies.

## What the work established

1. **Code-switching concentrates the errors.** An English word next to a Sanskrit word is wrong
   three to five times more often than one far from any — in *every* system tested. But half of
   all errors are still plain English, so a multilingual model fixes at most half the problem.
2. **More than half the remaining labour is single-word fixes in plain English**, not lost
   paragraphs and not Sanskrit. The Sanskrit is where the error *rate* is worst; the English is
   where the *hours* are.
3. **About 72% of the remaining errors are genuinely the model's.** Of the rest, 15% are the
   reference's own fault and 13% are nobody's — spelling and romanisation variants a corrector
   would never stop for. Mishearing chanted Sanskrit is the largest recoverable class, which is
   the measured case for combining systems rather than buying ElevenLabs alone.
4. **Keyterm prompting works only inside the recogniser.** Fifty Sanskrit names cut ElevenLabs'
   Sanskrit errors by 8 points. The same list failed as a Whisper prompt and as a post-correction
   pass.
5. **184 words a lecture are lost by every system** — Bengali songs and chanted verse. They are
   quotations, so the fix is retrieval from print, not a better recogniser.
6. **Never let a language model rewrite a transcript.** It degrades transcripts in every published
   study, and over-correction erases the verbatim speech this archive exists to preserve.
7. **Public benchmarks have mispredicted this corpus three times out of three** — `large-v3-turbo`,
   Indic-Transcribe-flex and Deepgram all ranked well elsewhere and did badly here.
8. **A transcript carries writing that was never spoken**, and forced alignment cannot decline a
   word — it finds a speaker label or an editorial `[verse]` anyway, in audio belonging to the
   words on either side, which are then placed wrongly too. 43 of 512 cues here open with a
   speaker label; the next lecture in the queue carries 60 phantom words in brackets.
9. **Measure the library, do not reason about it.** MMS_FA's output is already log-probabilities
   with the star at probability 1, so `exp()` sums to 2 — a second normalisation looks like a
   no-op, leaves every timestamp untouched, and silently halves every confidence score.
10. **Score the alphabet before you score the recogniser.** A system that writes Devanagari
    where the reference writes IAST is marked wrong on every word it got right: Deepgram's
    `multi` scores 94.5% Sanskrit error raw and **83.6%** once transliterated, with no change to
    the recogniser. Transliterate first, or reject a system for a fault it does not have. The
    same logic rules out semantic metrics here for the opposite reason — this archive is
    verbatim, so a metric that rewards preserved *meaning* rewards paraphrase, and a measured
    case exists where it would have hidden the most informative failure found all session.

## The pages

**The method** — everything assembled, and what is still missing.

- [The method, and what is still missing](methodology-2026-09-23.md) — the five-stage pipeline,
  what each stage is measured to buy, and the three structural gaps that would stop it working.

- [Where the verses come from](verse-corpus-sourcing-2026-09-23.md) — GRETIL is the answer for
  Sanskrit and there is no answer for Bengali; plus what an LLM may and may not do here.

**Measured findings** — what was actually run and scored.

- [What the eight purposes measured](melbourne-reference-eight-point-findings-2026-09-22.md) —
  accuracy, model choice, correction workload, the Sanskrit glossary, where the errors are, timing
  for the read-along, the correction workflow, and the regression check.
- [The nine-system bake-off](commercial-bakeoff-results-2026-09-23.md) — nine systems on one
  66-minute cut of the same lecture, one scorer, with costs and practical notes. **The main
  result.**
- [Reading the mistakes, not the rates](error-text-analysis-2026-09-23.md) — printing the errors
  word by word, which found three faults in the scoring itself and moved where the labour is.
- [Does Whisper support Sanskrit?](whisper-sanskrit-2026-09-23.md) — **zero hours** of Sanskrit
  transcription data; `sa` is a token, not a capability. Why turbo was worse, and why verse
  retrieval is the established answer.
- [Should we fine-tune on his voice?](speaker-adaptation-2026-09-23.md) — speaker adaptation,
  its three failure modes for a verbatim archive, and the one finding worth more than it.
- [The "Sanskrit" column was two languages](sanskrit-and-bengali-2026-09-23.md) — 676 Indic words
  are 486 Sanskrit and 190 Bengali, and no system is best at both. **Corrects several earlier
  claims.** Itself corrected on 30 October 2026: 460 and 216, after the classifier was measured
  on text of known language.
- [The first review answers (trial)](first-review-answers-2026-10-30.md) — one lecture, one
  reviewer, never applied. The published text is deliberately edited, so the reviewer chose what
  was said at 126 of 139 disagreements; about nine of them lose or change meaning, and one edit
  made the published text wrong.
- [Are the models wrong, or our reference?](who-is-wrong-adjudication-2026-09-23.md) — all 483
  remaining disagreements judged one at a time, with every claim against the reference put to
  a sceptic. **72% are genuinely the model's mistake.**
- [Giving every word a time](forced-alignment-2026-09-23.md) — `flex` and Sarvam emit no
  timestamps at all, and read-along needs one per word. Forced alignment supplies them, and
  agrees with three commercial systems **more closely than they agree with each other**.
- [The whole archive, timed](archive-alignment-2026-09-23.md) — the official archive has **100
  lectures with audio and a published transcript**, so the one-lecture dependency need not stand.
  Their prose has no timings and no diarisation, which makes placing it the harder test.
- [Preparing found audio to measure on](data-preparation-2026-09-24.md) — what stands between
  downloaded lectures and a number worth deciding on. Includes the finding that **a known-correct
  alignment scores worse than the suspect ones**, so alignment confidence is not a quality gate.
- [Does Melbourne's ranking hold on the archive?](archive-replication-2026-10-10.md) — five
  lectures, both hosted systems, scored only where the transcript can be trusted. **English
  replicates** (ElevenLabs 11.7% against Melbourne's 10.5%, and the gap over Sarvam survives
  resampling). **Sanskrit cannot be tested here at all**: the archive's Indic words are names in
  English sentences, with only 6.0% in runs of five or more against Melbourne's 24.6%.

**Surveys** — what exists, before anything was run.

- [Beyond Whisper: open ASR models](open-asr-model-survey-2026-09-22.md)
- [Commercial speech-to-text services](commercial-asr-survey-2026-09-22.md)
- [The steward's Indic links, read and judged](indic-links-survey-2026-09-22.md)
- [What language models can and cannot do](llm-roles-for-transcription-2026-09-22.md)

**Ground truth** — what can be trusted as a reference.

- [The 1985 transcripts are not reproducible](ggsm-transcript-reproducibility-2026-08-27.md) —
  and never were, so nothing may be gated on matching them.

## Reading order

New to this topic: start with the [bake-off](commercial-bakeoff-results-2026-09-23.md) for the
decision, then [reading the mistakes](error-text-analysis-2026-09-23.md) for what the numbers
mean. The [eight purposes](melbourne-reference-eight-point-findings-2026-09-22.md) explains why
these particular things were measured.
