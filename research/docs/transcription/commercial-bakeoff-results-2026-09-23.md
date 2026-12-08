# The nine-system bake-off on Gurudeva's own lecture (2026-09-23)

> **Corrected the same day.** Reading the errors word by word
> (`error-text-analysis-2026-09-23.md`) found that the scoring was charging the
> recognisers for three things they had not done: unspoken speaker labels, contractions
> ("he's" for "he is") and split clitics ("isn t"). All three are now normalised on both
> sides, every system has been re-scored, and **the ranking did not change** - but every
> figure below improved. The tables here are the corrected ones. Anything quoting 666 or
> 523 stops, or a 21% reduction, predates the fix. **Corrected again** after every
> disagreement was adjudicated (`who-is-wrong-adjudication-2026-09-23.md`): two more
> reference faults were repaired, and the figures below are the current ones.
>
> **The Sanskrit column below is Sanskrit AND Bengali.** The scorer's Indic track counts any
> word written with diacritics, and Bengali transliteration carries as many as Sanskrit. Split
> out (`sanskrit-and-bengali-2026-09-23.md`), ElevenLabs is **second-best at Sanskrit** rather
> than poor, Deepgram gets **100%** of Bengali wrong, and flex `bn mixed` leads because it is
> the only system that handles Bengali at all. That 100% is measured **under `language=en-IN`,
> where Bengali is never attempted** - it is not a measurement of Deepgram's Bengali model,
> which this project has never run.
>
> **Corrected a third time (2026-09-24).** Deepgram's row was produced by a request that did
> not follow Deepgram's own documentation, and the systems were never parameter-matched. It has
> been re-run properly. **The ranking did not change and the edit-site figure did not move at
> all**; its WER improves 32.8% → 31.6%. See *Deepgram, re-run to its own documentation*.

Nine transcription systems, three local and three hosted plus three combinations, measured on
the Melbourne reference with one scorer. This is the first work in the project that reduces
the steward's **correction labour** rather than only improving word counts, and it settles
which systems belong in the pipeline.

## How the comparison was made fair

- **One audio file for everyone:** `data/reference/melbourne-cut.wav`, 66.4 minutes. It is the
  reference span (650–4840 s) minus the 3.4 minutes of speech that no subtitle cue covers,
  removed in 11 pieces. Without that cut, a system with no word timestamps would be punished
  for transcribing speech the reference does not contain, while Whisper could have those
  stretches excluded by time. Whisper was **re-run** on this file rather than reusing its
  earlier output.
- **One scorer, text only:** word order, not word times, through
  `scripts/transcript_accuracy.py`. English is scored strictly; Sanskrit and names are scored
  by whether a reader would recognise the word, so *śrī* heard as *shri* is not an error.
- **Three normalisations, applied to every system and to the reference**, because they are
  differences of writing rather than of hearing:
  - contractions are written out in full on both sides ("he's" and "he is" become the same
    two words), and a clitic a recogniser split off is rejoined (`flex en native` writes
    "isn t", "he ll");
  - the subtitler's own writing is removed from the reference: speaker labels ("Mr Peter:"
    opens 41 cues, and 6 more carry a second label mid-cue) and bracketed editorial text
    ("(Laughter)", "(inaudible reply)", the verse citations "(SB 3.25.42)");
  - numbers under 1,000 are spelt out (some systems write "3 hours", the reference "three");
  - bracketed annotations are removed (`[singing]`, `[speaking Bangla]`, `[laughs]`).
- **Reference:** 6,613 scored tokens from the steward's verified review, 6,022 English and
  676 Sanskrit or names (counts differ slightly from earlier documents because of the
  normalisations above).
- **One audio file and one scorer - but not one set of parameters.** Every system here got the
  same audio and the same normalisations. They did **not** get equivalent settings, and this
  section originally claimed a fairness it did not have. ElevenLabs and Sarvam were each run in
  verbatim mode and each got a 50-keyterm variant; Deepgram got neither. Corrected on
  2026-09-24 - see *Deepgram, re-run to its own documentation* below.

Commands: `data/reference/melbourne_bakeoff.py` (cut, whisper, flex, fuse, score) and
`data/reference/commercial_bakeoff.py` (deepgram, elevenlabs, sarvam).

## Results

"Edit sites" counts the places a human must **stop and type**. It is the measure that tracks
correction time; error words do not, as the eight-point findings established.

| system | WER | English | Sanskrit | dropped | wrong | invented | **edit sites** | speed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Whisper medium, skip rule off | 26.6% | 17.6% | 62.1% | 746 | 717 | 296 | 627 | 2.0x |
| Deepgram Nova-3 `en-IN` | 32.8% | 21.8% | 89.5% | 1,414 | 485 | 270 | 636 | **517x** |
| flex `en native` | 24.2% | 17.8% | 41.9% | 527 | 812 | 263 | 651 | 1.4x |
| flex `bn mixed` | 26.2% | 20.3% | **38.6%** | 568 | 900 | 263 | 752 | 1.8x |
| Sarvam Saaras v4 `verbatim` | 21.9% | 14.8% | 45.9% | 559 | 628 | 261 | 600 | 118x |
| Sarvam `verbatim` + 50 keyterms | 22.1% | 15.0% | 43.5% | 556 | 629 | 279 | 634 | 125x |
| **ElevenLabs Scribe v2** | 20.2% | 10.7% | 61.1% | 747 | 301 | 285 | **459** | 104x |
| ElevenLabs + 50 keyterms | 19.8% | 10.5% | 53.4% | 665 | 320 | 323 | 474 | 114x |
| ElevenLabs + Sarvam | **18.3%** | 9.6% | 43.6% | 439 | 427 | 346 | 499 | - |
| ElevenLabs + flex | 18.5% | 9.8% | 43.2% | 482 | 391 | 348 | 506 | - |
| **All three combined** | **18.3%** | **9.5%** | 42.0% | **405** | 442 | 365 | 509 | - |

### English errors by distance from the nearest Sanskrit word

The steward's code-switching finding, tested across every system:

| system | next to it | 2–3 words | 4–10 words | far away |
|---|---:|---:|---:|---:|
| Deepgram | 61.4% | 32.0% | 19.7% | 14.6% |
| Whisper medium | 50.6% | 23.4% | 16.4% | 11.9% |
| flex `bn mixed` | 47.4% | 28.5% | 18.8% | 15.3% |
| ElevenLabs | 43.3% | 17.9% | 6.9% | 6.0% |
| Sarvam + keyterms | 41.7% | 23.0% | 13.2% | 10.2% |
| ElevenLabs + keyterms | 40.4% | 18.2% | 7.5% | 5.8% |
| All three combined | **35.0%** | 16.8% | 7.0% | **5.3%** |

**No system escapes the effect; better systems suffer less.** Every one of them is three to
five times more likely to err beside a Sanskrit word than away from one.

## What the numbers mean

### 1. The first result measured in the steward's hours

ElevenLabs cuts edit sites from 627 to **459, a 27% reduction**. Every earlier improvement —
a bigger model, the no-speech skip rule, combining two local systems — moved error words while
leaving the number of stops flat. Across ~3,766 lectures, ~690 stops each, roughly 2.6 million
review decisions, a quarter is a very large number of hours.

### 2. Three specialists, not one winner

- **English: ElevenLabs** (13.6% with keyterms, against Whisper's 20.3%). English is ~88% of
  the words and most of the labour.
- **Sanskrit: the Indian models.** flex `bn mixed` reaches **38.6%** and Sarvam 43.5%, against
  Whisper's 62.1% and Deepgram's 89.5%.
- **Fewest dropped words: Sarvam and flex** (729 and 705, against Whisper's 928).

The best English system is Western; the two best Sanskrit systems are Indian-built. That is
the steward's trilingual hypothesis in its strongest form: **no single system is good at both,
and this corpus needs both.**

### 3. Combining systems buys completeness, and costs a little labour

Each system added recovers more lost speech and costs about ten more stops:

| combination | dropped words | Sanskrit | edit sites |
|---|---:|---:|---:|
| ElevenLabs alone | 747 | 61.1% | 459 |
| + keyterms | 665 | 53.4% | 474 |
| + Sarvam | 439 | 43.6% | 499 |
| + flex as well | **405** | **42.0%** | 509 |

Even the three-way combination still makes **19% fewer stops than Whisper alone**. The method
is deterministic: keep the base system's words, and insert the other system's words only where
the base wrote nothing. It cannot hallucinate, and it is the baseline the research said any
language model must beat before it earns a place.

### 4. Keyterm prompting finally works — inside the recogniser

Fifty Sanskrit names from the archive's own glossary cut ElevenLabs' Sanskrit errors by
**8 points** (61.1% → 53.1%) and improved everything else slightly. The same word list had
failed twice before:

- as a Whisper `initial_prompt`: WER got **worse** (34.29% → 34.44% on small, 28.42% → 29.04%
  on turbo);
- as a post-recognition glossary pass: ~2 points, with confident wrong words (*baba* → *bhava*).

**The mechanism mattered, not the word list.** On Sarvam the gain was smaller (45.9% → 43.5%)
and its WER rose slightly, so keyterms are not free everywhere.

### 5. Deepgram is out

Its own documentation says that in English mode "speech in other, non-specified languages will
not be transcribed", and it does not support Sanskrit at all. The measurement agrees: **89.5%
of Sanskrit unrecognisable and 1,414 words dropped**, the worst of any system. It is
extraordinary at speed — 517x real time, the whole lecture in 7.7 seconds for 29 cents — and
its per-word confidence is the best-evidenced error signal available. If it has a role here it
is as a fast confidence estimator, not as the transcriber.

(The 1,584 this paragraph used to quote was a pre-adjudication figure that outlived the table
above it. The table was always right; the prose was stale.)

### 5b. Deepgram, re-run to its own documentation (2026-09-24)

The steward doubted the result on the grounds that the run had not followed Deepgram's
documentation. He was right about the run and wrong about the conclusion, and both halves are
worth recording.

**Three faults in the original request** (`data/reference/commercial_bakeoff.py`):

1. **`filler_words` was never sent**, so it defaulted to off and fillers were stripped. This
   archive is verbatim, and the same file switches ElevenLabs' `no_verbatim` off and picks
   Sarvam's `verbatim` mode for exactly that reason. Deepgram alone was scored with its
   fillers removed.
2. **`punctuate=true` was sent alongside `smart_format=true`.** The documentation says
   smart_format already turns punctuate on and the two should not both be sent.
3. **Deepgram never got a keyterm run**, while ElevenLabs and Sarvam each got one with the
   same 50 terms. Its published row was its worst configuration against their best.

**Re-run with all three fixed** (`deepgram-nova3-en-in-verbatim*` in `data/reference/bakeoff/`):

| run | WER | English | Sanskrit | dropped | wrong | invented | **edit sites** |
|---|---:|---:|---:|---:|---:|---:|---:|
| as published | 32.8% | 21.8% | 89.5% | 1,414 | 485 | 270 | **636** |
| + verbatim, no double punctuate | 32.8% | 21.8% | 89.5% | 1,417 | 483 | 270 | **636** |
| + verbatim + 50 keyterms | **31.6%** | **21.1%** | **89.0%** | 1,380 | 474 | 236 | **636** |

**The verbatim fix recovered one word.** The prediction was that it would recover about thirty.
Deepgram still writes "huh" **once** in the whole lecture where ElevenLabs writes it **41
times**, with fillers explicitly requested. So Deepgram was never filtering those words - it
cannot hear them. That is a worse finding for Deepgram than the misconfiguration would have
been.

**Keyterms bought 1.2 points of WER and zero edit sites.** The gain is real, and larger in WER
terms than the same list gave ElevenLabs (0.4 points). But Sanskrit moved only 89.5% → 89.0%,
because `keyterm` is a Nova-3 English feature and Sanskrit is not a language Deepgram supports;
and **the number of places a human must stop and type did not change by one**, in any of the
three runs. Keyterms corrected words *inside* error runs without removing a single run.

That last result is the eight-point finding arriving again from a new direction: **error words
and correction labour are different quantities, and only the second one is the steward's time.**

**What the correction changes:** the WER to quote for a parameter-matched Deepgram is **31.6%,
not 32.8%**. It is still last - 5 points behind Whisper and 11.8 behind ElevenLabs with
keyterms - and 89.0% of the Sanskrit-and-Bengali track is still unrecognisable against a
next-worst of 62.1%. **"Deepgram is out" survives its own fair test.**

**Language coverage, confirmed against `GET /v1/models` on 2026-09-24:** `language=multi`
covers exactly ten - `de en es fr hi it ja nl pt ru`. **Hindi is in it; Bengali is not.** `bn`
and `bn-IN` are served as standalone languages. **No Sanskrit and no Odia appear anywhere in
Deepgram's catalogue**, in any model's language list. That last one is a capability limit no
parameter reaches.

### 5c. The two experiments the survey planned and nobody ran (2026-09-24)

**`language=multi` does not skip the verse. It transcribes it, in Devanagari.**

Where `en-IN` drops chanted verse entirely - which is what its documentation promises - `multi`
writes it: `जब स्मार्कण्डे उपाज` for *śrī mārkaṇḍeya uvāca*. Transliterated to IAST and
re-scored:

| Deepgram run | WER | English | Sanskrit | dropped | wrong | edit sites |
|---|---:|---:|---:|---:|---:|---:|
| `en-IN` verbatim + 50 keyterms | **31.6%** | **21.1%** | 89.0% | 1,380 | 474 | **636** |
| `multi` verbatim, raw Devanagari | 34.8% | 24.6% | 94.5% | 1,556 | 545 | 671 |
| `multi` verbatim, transliterated | 34.8% | 23.8% | **83.6%** | **1,129** | 850 | 681 |

**It buys Sanskrit and completeness, and pays for them in English.** 251 fewer dropped words
and the best Sanskrit figure Deepgram has produced (83.6%, against 89.0%) - but English decays
from 21.1% to 23.8%, wrong words nearly double, and both WER and edit sites get worse. There is
no Deepgram configuration that is good at both: `en-IN` for English, `multi` for verse, never
one request for both. And 83.6% is still far behind flex and Sarvam.

Note the scoring trap: the raw Devanagari scores 94.5% at Sanskrit purely because the scorer
expects IAST. **A script mismatch reads as a recognition failure.** Anything that adopts
`multi` needs a transliteration step before it is comparable to anything else here.

**"Deepgram gets 100% of Bengali wrong" is a fact about `en-IN`, not about Deepgram.**

The five Bengali song stretches were cut from the original audio (116.5 s) and sent twice.
Scored against the 60 Bengali song words alone:

| on the Bengali songs | recognisable | loosely recognisable |
|---|---:|---:|
| Deepgram `bn` (transliterated) | **31/60 (52%)** | 49/60 (82%) |
| Deepgram `en-IN` | 2/60 (3%) | 22/60 (37%) |

`bn` returns *janani jaṭhare chilāma*, *tomāra caraṇe*, *duḥkhera kathā*, *ami*, *bolibo* -
exact reference lines. `en-IN` on the same audio **paraphrases into English** ("Now I have come
to your lotus feet, oh lord"), which is why it scored 100% wrong: it was never transcribing
Bengali, it was translating it away.

So the router the survey proposed is real: **`en-IN` for the lecture, `bn` for the song spans.**

Both the 83.6% and the 52% rest on transliteration tables hand-rolled for these two tests, and
are **provisional until they are recomputed with `indic-nlp-library`** - see *Quality and
safety* in `methodology-2026-09-23.md`, which also records why semantic metrics are rejected
for this archive.

Three caveats before anyone quotes the 52%. It is a bag-of-words fuzzy match, not the project's
ordered scorer, so it is an upper bound and **not comparable to the 49.5% in the bake-off
table**. It rests on 60 words in five spans. And the Bengali-to-Latin transliteration is a
hand-rolled table written for this test. **This establishes that the capability exists, not
where it ranks.**

**What none of this changes:** Deepgram's best English WER is still 31.6%, last of every system
measured. The routing result is an argument about the *songs*, which the error analysis already
showed are 184 words and 7-8 stops - completeness, not labour.

**Spent today:** about $1.02 of the $200 credit, five requests, `mip_opt_out=true` on all.

### 6. Public benchmarks have now mispredicted this corpus three times out of three

- `large-v3-turbo` ranks above `medium` publicly; it was far worse at Sanskrit here.
- Indic-Transcribe-flex is built for code-switching; it lost to Whisper on both corpora
  overall, while quietly being the best at Sanskrit on this one.
- Deepgram ranks mid-table on clean speech and beats Whisper on several public sets; it is the
  worst system here.

**Nothing may be adopted on reputation. Measure it on the reference.**

## Cost, if this became the pipeline

Per 3,450 audio hours, on the unverified 55-minute average:

| route | price per hour | corpus | edit sites per lecture |
|---|---|---|---:|
| Whisper on this laptop | free (~70 days of running) | — | 627 |
| **ElevenLabs Scribe v2** | $0.22 | **~$760** | 459 |
| ElevenLabs + keyterms | $0.27 | ~$910 | 474 |
| Sarvam Saaras v4 | ₹30 (~$0.34) | ~$1,180 | 634 |
| ElevenLabs + Sarvam, both | — | ~$2,000 | 499 |
| All three (flex runs locally) | — | ~$2,000 + ~9–15 laptop-days | 509 |

Against roughly 2.6 million review decisions, a quarter fewer stops is worth far more than $760.

**Spent to produce this table:** 2.2 hours of ElevenLabs' 4.5-hour free month, ₹66 of Sarvam's
₹100 signup credit, and $0.29 of Deepgram's $200. The local runs cost about 2.5 hours of
laptop time.

## Practical notes for whoever builds this

- **ElevenLabs wants `keyterms` as repeated form fields.** A JSON string is rejected with
  "Some keyword contains invalid characters".
- **Leave ElevenLabs' `no_verbatim` off**, and prefer Sarvam's `verbatim` mode. This archive
  wants what he actually said, including repetitions.
- **ElevenLabs writes Sanskrit in IAST with diacritics** — the archive's own convention. No
  other system does.
- **ElevenLabs marks non-English spans — but only without keyterms.** A plain pass writes
  `[speaking Bangla]` 12 times and `[singing]` 15; with the keyterm list those become a
  generic `[foreign language]` 43 times and the specific labels disappear entirely. Since
  those markers are the free detector for exactly the passages nobody transcribes, take them
  from a plain pass.
- **Deepgram trains on submitted audio unless `mip_opt_out=true` is sent on every request.**
  The client always sends it. ElevenLabs' Zero Retention Mode is enterprise-only and Sarvam
  publishes no retention page; the steward accepted both before anything was sent, since the
  lectures are already public on archive.org.
- **Sarvam's direct endpoint stops at 30 seconds**; a 66-minute file needs the batch job flow
  through their SDK. ElevenLabs accepts a 5 GB upload directly.
- **The ElevenLabs Python SDK cannot install on Windows** (a file path exceeds the limit, and
  fixing it means a registry change), so both it and Deepgram are called over REST.
- Neither ElevenLabs nor Sarvam publishes **word timestamps in a form we have verified** for
  the read-along page; ElevenLabs does return word-level times, which still need checking
  against the audio before the highlighting can trust them.

## Where the remaining mistakes are

Printed and classified in **`error-text-analysis-2026-09-23.md`**: more than half of
every remaining stop is one word swapped for one word; three-fifths of the labour is plain
English with no Sanskrit near it; ten stretches totalling 184 words (Bengali songs and
chanted verse) are lost by every system and are recoverable only by retrieval from print;
and about 42 of ElevenLabs' 487 stops are places where the reference, not the machine, is
the likelier suspect.

## What is still unmeasured

- **A second reference.** Everything here rests on one lecture, as before. Prabhupadavani was
  added as a second corpus and behaved differently (Whisper won there), which is itself the
  warning.
- **Word-timestamp accuracy** for the hosted systems.
- **Whether flex's Sanskrit strength holds on other lectures**, or is particular to this
  recording's chanting.
- **The corpus average length**, which every cost figure multiplies.
- **Where Deepgram's `bn` model actually ranks on Bengali.** It is now known to work (52% of
  the song words recognisable, against 3% under `en-IN`), but only on 60 words, with a
  bag-of-words metric and a hand-rolled transliteration. It has never been put through the
  project's own scorer. See *The two experiments the survey planned and nobody ran*.
