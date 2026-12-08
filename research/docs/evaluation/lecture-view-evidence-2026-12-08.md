# Evidence for the whole-lecture view, decisions 2 to 7 (2026-12-08)

**The question.** Mukul asked on 8 December that the open decisions about a whole-lecture page
rest on evidence, not on preference. [The decision page](lecture-view-2026-12-08.md#7-decisions-that-are-mukuls)
lists what each one needs, and section 2j of `docs/plan-evaluation-dashboard-2026-11-29.md`
turns that into six questions, E1 to E6. This page answers them. It decides nothing: the
decisions are Mukul's.

**What was measured.** The export `2026-12-07T161906Z` with tables `eval-tables/0.2` (built with
`--count-unknown-as-heard`), the ten lectures it holds and the package version each one uses.
It is a TRIAL export, and Mukul's trial answers count in it, as he decided. English, Sanskrit and
Bengali are counted apart; "cross" means a pair of stops in two different languages. Every figure
was measured by a script that is reproduced in the [appendix](#appendix-the-scripts), with the
command that runs it. Cases were read in the packages, not only counted.

## The answer

**Decision 2, the Tape page grows into a Lecture page or a separate page.** The lectures run 8.2
to 60.8 minutes, with 730 to 5,953 transcript words and 279 to 1,687 stops each. Seven of the ten
run 24 minutes or more. Four other tools were read, besides MeetEval, seen earlier:

- **The tools that show a recording's time and its text together keep them on one shared
  clock.** In ELAN, "all the other Viewers will immediately jump" to a point chosen in any one.
  In the BBC transcript editor, double-clicking a word plays from that word. In MeetEval, a
  stretch chosen on the strip sets the words shown below it.
- **Two draw a measure along a strip covering the whole recording.** MeetEval draws errors and
  lets a stretch be selected on the strip itself. ELAN draws how many annotations each moment
  has, but a stretch is selected in its zoomed view, not on the strip. ELAN also has a separate
  text-first mode.
- **The BBC editor shows the whole transcript as one scrolling text.** Its issue tracker reports
  it slowing with media over an hour, and one user saw it from about 25 minutes. Most fixes
  proposed draw only the visible part or page the text; the one written as code is not merged.
- **sclite and the Speech Data Explorer have no time overview at all.** They show utterances in
  tables and on separate pages or files.

Either layout has precedent. Where a tool shows time and text together, it keeps one clock, and
a long text is shown a part at a time or slows down. None of this settles where a page should
end. [Section 4](#4-e4-how-other-viewers-lay-out-an-overview-and-the-text).

**Decision 3, what was said as running text.** **One text can be built for most of each lecture,
but not by a mechanical rule everywhere.**

- **Overlap counts.** 782 pairs of answered English stops overlap in time (690 behind the
  figure), along with 4 Sanskrit pairs, 1 Bengali pair and 270 pairs in two languages.
- **Most overlaps are harmless.** Of 36 English pairs drawn at random and read, 32 overlap only
  because the published text's clock and ElevenLabs's differ by a fraction of a second, and each
  stop settles its own words. The other 4 settle the same words twice, and none were two readings.
  4 of 36 is 11% (95% interval 4.4% to 25.3%), so 34 to 198 of the 782 pairs.
- **The conflicts found and read.** Four searches found the conflicts, and every case they found
  was read. English has 23 pairs with 26 words settled twice: 16 of the pairs settle the same
  words twice and 7 are two readings of one moment. A further 37 tokens are settled twice because
  a typed fix reached into a neighbouring stop.
- **Which conflicts a rule can fix.** A fix that reaches into a neighbour can be resolved
  mechanically. The rest need either a person or a change in how stops are built.
  [Section 1](#1-e1-stops-that-overlap-in-time).

**Decision 7, the double count.** **ElevenLabs's English figure charges 37 to 61 errors twice,
and 22 more for words ElevenLabs wrote just outside the stop.** The 37 are exact; how many of the
24 above them count depends on which stop keeps the word. The published text is charged twice 33
to 45 times, plus 13 for words outside the stop. About 63 heard words are counted twice, out of
23,473. This replaces section 2h's range of 19 to 150. Removing these charges by simple
subtraction would move the English figure from 5.66% to about 5.3 to 5.4%. That is arithmetic,
not the estimator's output. In Sanskrit and Bengali the effect is 1 to 4 words.
[Section 1](#1-e1-stops-that-overlap-in-time).

> **Corrected later on 8 December 2026, when the exact part was fixed** (section 2l of
> `docs/plan-evaluation-dashboard-2026-11-29.md`). `e1b_reach.py` has three defects, found by
> reading the ten stops where it and `scripts/reaching_words.py` disagree:
>
> - it numbered published words by their place in a list, not in the transcript;
> - a second alignment over part of a stop misaligned;
> - its ElevenLabs walk jumped agreed words.
>
> Measured again, the exact part is 31 errors charged twice and 29 outside the stop for
> ElevenLabs, 27 and 19 for the published text, and 31 heard words counted twice, not 37 + 22,
> 33 + 13 and 37. The estimator, run again in memory on the same export and rules, gives English
> 5.41% (3.16% to 9.28%), 1,269 errors over 23,442 words. The other routes below are unchanged.

**Decision 4, never-asked words in grey.** **5,320 published words belong to no stop, and nearly
half of the Sanskrit text is among them.**

- **How many, by language.** English 4,262 of 24,448 published words (17%), Sanskrit 982 of
  2,160 (45%), Bengali 76 of 272 (28%).
- **Why they were never asked.** 4,543 of the 5,320 (85%) agree with ElevenLabs's word only once
  the scorer folds both. In a sample of 40, about 31 differed only in capitals, punctuation or
  diacritics ("Or," and "Or", "Vedānta" and "Vedanta"). An agreement stop needs the two texts to
  be identical, because the app shows it as one text.
- **Text and times.** All 5,320 have text, and 5,192 have times. The other 128 have no time and
  are counted nowhere.
- **Where they lie.** Most lie alone, one word between two stops: 2,205 of 3,402 runs are a
  single word. Eleven runs are longer than ten words.
- **The Arrival address's 149 against 151.** This is fully explained: 10 of the 149 have no time
  and are not counted, and 12 of the rest split into two tokens each (149 − 10 + 12 = 151).
- **ElevenLabs's own words.** It has 142 words in no stop, 131 of them in one lecture.

[Section 2](#2-e2-words-nobody-was-asked-about).

**Decision 5, context in the stop panel.** **No: a stop's own context words cannot be relied on.**

- **Every agreed piece is asked.** All ten packages in use were built in the mode that asks
  every agreed piece. Their agreement stops' context stops at the first word of a neighbouring
  disagreement or verse check, as the format requires.
- **How often context is missing.** 2,912 of 5,110 English agreement stops have no context on at
  least one side. In 633 of them, at least one of the two texts has none on either side. A
  word-by-word check found no other cause.
- **Other stop kinds keep their context.** Disagreements, verse checks and single-version stops
  carry context except at a lecture's start or end.
- **What reviewers saw.** The review app draws `… before` and `after …` only when there are
  words, so reviewers saw nothing on those sides.
- **Where context can come from.** The package transcript holds every published word in a
  trustworthy span in order, so a panel can take its context from there.

[Section 3](#3-e3-the-context-around-a-stop).

**Decision 6, seeing MeetEval with our data.** **Its in-browser notebook does not run today, so
it never read a file, made-up or real.**

- **What failed.** Every cell, including `1+1` after a restart, failed with the same error in the
  notebook's Python kernel.
- **What opening it contacted.** Three outside hosts: `fgnt.github.io` (the notebook itself),
  `cdnjs.cloudflare.com` (MathJax) and `cdn.jsdelivr.net` (Pyodide 0.24.1, named in the error's
  stack trace).
- **What could not be watched.** The kernel runs in a background worker, whose own traffic the
  browser tool cannot see.

So the notebook cannot be used now, and whether it sends data out is still unknown.
[Section 5](#5-e5-meetevals-in-browser-notebook).

**For the build, the whole lecture's audio.**

- **Listening copies on disk.** The five lectures on package version 2 have theirs under the
  review app's `data/media/listen/`. They are 7.9 to 58.4 MB, constant 128 kb/s MP3, and their
  lengths and SHA-256 match the packages.
- **Listening copies only in the bucket.** The other five lectures' copies (21.1 to 45.3 MB) are
  only in the media bucket.
- **Originals.** All ten are on disk, but they are variable-bit-rate MP3s, and the contract
  notes that browsers seek seconds off in those.

[Section 6](#6-e6-the-whole-lectures-audio).

## 1. E1: stops that overlap in time

### What an overlap is

A stop's time is the span of both versions' word times. The published text's times come from
forced alignment and ElevenLabs's from ElevenLabs, so the two clocks differ, often by 0.05 to
1 s. In all ten packages, no timed word of either text sits in two stops. The one exception is a
zero-length ElevenLabs "the" at 2016.766 s in the Bhagavad-gītā 3.37 lecture, held by both #1157
and #0327, and it does no harm. So an overlap in time never means one written word asked twice.
It means two stops whose words are close together, and whether the answers then settle the same
spoken words twice has to be read.

### How many overlap

`e1_overlaps.py`, pairs of answered stops whose times overlap (later start before earlier end):

| | English | Sanskrit | Bengali | Two languages |
|---|---:|---:|---:|---:|
| Overlapping pairs, answered | 782 | 4 | 1 | 270 |
| Of them, both stops behind the figure | 690 | 4 | 1 | 245 |

- **Pairs in two languages:** English with Sanskrit 147, English with unknown 76, Bengali with
  English 16, Sanskrit with unknown 9, Bengali with Sanskrit 8, English with mixed 8, mixed with
  Sanskrit 3, Bengali with mixed 3.
- **English pairs by stop kind:**

  | Stop kinds | Pairs |
  |---|---:|
  | Agreement and disagreement | 632 |
  | Agreement and agreement | 69 |
  | Disagreement and disagreement | 42 |
  | Single-version and disagreement | 28 |
  | Agreement and single-version | 11 |

### Read at random

Two seeded random samples of overlapping pairs were read in the packages.

- **First sample, seed 20261208, 25 pairs in all languages.** 19 no conflict, 5 the same words
  twice, 1 two readings:

  | Language | Pairs | No conflict | Conflicts |
  |---|---:|---:|---|
  | English | 16 | 13 | 3 the same words twice |
  | Two languages | 4 | 2 | 1 the same words twice, 1 two readings |
  | Sanskrit | 4 | 3 | 1 the same words twice |
  | Bengali | 1 | 1 | none |

  The six conflicts:
  - **R06**, evening darshan #0397/#0398: "So", at a span edge.
  - **R10**, evening darshan #0138/#0139: "you", a word-order split.
  - **R14**, Cc. Ādi 9.46 #0937/#0291: "that", a typed fix reaching into its neighbour.
  - **R19**, Cc. Ādi 9.46 #0128/#0129: "whole body", in two languages.
  - **R23**, Cc. Ādi 7.108-109 #0175/#0176: "gauṇa-vṛtti", in Sanskrit.
  - **R20**, Cc. Ādi 7.114 #0215/#0216: two readings of one moment. #0215 settled the published
    "haya sarva" and #0216 ElevenLabs's "sarvanasha.", from "haya sarva nāśa" against "ha-i
    sarvanasha".
- **Second sample, seed 42, 20 English pairs, none from the first sample.** 19 no conflict, and
  one pair settling the same words twice: **S12**, evening darshan #1668 typed "how can" and
  #0718 chose "how". None of the four searches below caught it.
- **English, both samples together.** 4 conflicts in 36 pairs (11%, Wilson 95% interval 4.4% to
  25.3%). Over 782 pairs that is about 34 to 198 conflicting pairs. All 4 settle the same words
  twice; no English pair drawn at random was two readings.
- **The no-conflict pairs.** Every one overlaps only because the two clocks differ. Each stop
  settles its own neighbouring words.

### Searched for, and every case read

Four searches look for the ways a word can be settled twice. They found 3 of the 4 English
conflicts in the random samples (not S12).

1. **A typed fix that reaches into its neighbour** (`e1b_reach.py`; its figures are corrected in
   [the answer](#the-answer), under decision 7). It matches each word of a
   typed fix to one word in the lecture's two texts, by position (the `Streams` class), and
   counts a word as settled twice only when two stops claim that same word. The first attempt
   matched by text and time, and the lecturer's own repetitions fooled it ("please give me" three
   times, "they are, they are"), so it was dropped.
   - **Checked on known cases first.** The search reproduces the two known ones exactly: Arrival
     address #0185 (3 tokens twice: "anything of" with #0040, "mine" with #0186; 3 charged to
     each text) and #0221 (2 tokens twice with #0080; 2 to each).
   - **English, behind the figure:**
     - Of 394 typed fixes, 40 reach past their stop's own words, with 56 reaching words.
     - 35 of those words land in another settled stop, which makes 37 tokens settled twice.
       The other 21 land in no stop, or in a stop not yet settled.
     - ElevenLabs is charged 59 errors more than a fair count: 37 for the tokens settled twice
       and 22 for words it wrote just outside the stop, in agreed text no stop asks about. The
       published text is charged 46 more (33 and 13).
   - **Sanskrit:** 4 reaching stops and 5 words, none settled twice. ElevenLabs +2 and published
     +4, all for words written outside the stop.
   - **Bengali:** 1 word, +1 to each.
   - **Read:** 14 of the 110 English typed fixes whose edge words matched nothing. 13 are
     corrections, and 1 may be a reach the matcher missed (evening darshan #0552, a different
     word order).
2. **A word missing in one stop and extra in its neighbour, for the same system**
   (`e1c_next_door.py`, strict alignment).
   - **Found:** English 11 published words in 10 pairs and 3 ElevenLabs words; Sanskrit 1
     ElevenLabs word.
   - **Read, all 14:** 9 real, 2 partly, 3 coincidences.
   - **What the real ones are:** word-order differences split over two stops ("ask for anybody"
     against "ask anybody for", "Only they" against "they only") and splits at a stop's edge.
3. **A word-order difference split into two disagreements** (`e1d_split.py`,
   `e1d_split_shared.py`). One stop has only ElevenLabs's words, the other only the published
   words, and the two share a word.
   - **English, 15 pairs:** the shared word was settled once in 8, twice in 6 and never in 1
     (both stops answered "not the lecturer", which is consistent).
   - **Two languages, 15 pairs:** 8 once, 4 twice, 3 not settled.
   - **Who answered:** in 8 of the 10 pairs settled twice, the same person answered both stops.
4. **The same word kept by both stops, one from each text's copy, within 1 s**
   (`e1e_cross_copy.py`).
   - **Found:** English 28 pairs (29 words); two languages, 8 pairs.
   - **Read, all 36:** of the English pairs, 21 are real, 4 are different moments (X13 "who",
     X27 "he", X31 "go", X35 "then") and 3 may be the lecturer really repeating himself (X09
     "with you, you see", X23 "consciousness", X28 "all, all"). All 8 two-language pairs are
     real.
   - **Span edge:** most real cases sit at a span edge. ElevenLabs's copy is in a single-version
     stop just outside a trustworthy span, and the published copy in a disagreement stop just
     inside it: X03, X04, X06, X08, X12, X14, X15, X16, X17, X20, X25, X29, X32, X33 and X36.
   - **Two readings, both accepted:** X22, where #0209 settled "him this tree." and #0210 "on
     this cheek … cheek,"; X01, "their darkness" against "there darkness be dispelled"; and X02,
     "how it is" against "how is it".

### What the conflicts cost each system

`e1f_consolidate.py` takes the 34 pairs read and confirmed outside the reach search, and scores
each one again with the duplicate taken out of either stop. The list of pairs, with each one's
route and reading, is in the script in the appendix.

| | English | Sanskrit | Two languages |
|---|---:|---:|---:|
| Pairs | 23 | 1 | 10 |
| Words settled twice | 26 | 2 | 15 |
| By route | span edge 12, word-order split 7, copy 4 | copy 1 | span edge 4, word-order split 3, copy 3 |
| Read as | same words twice 16, two readings 7 | same words twice 1 | same words twice 6, two readings 4 |
| ElevenLabs errors in these pairs now | 45 | 3 | 31 |
| ElevenLabs saving, best stop for it in each pair | 24 | 2 | 13 |
| Published errors now | 40 | 2 | 49 |
| Published saving, best stop for it in each pair | 12 | 2 | 18 |

- **Which stop keeps the word moves errors between the two systems.** Keeping every span-edge
  word in its single-version stop takes 12 errors off ElevenLabs and puts 12 on the published
  text. Keeping each word in the first stop of its pair saves ElevenLabs 6 and costs the
  published text 8; keeping it in the second costs ElevenLabs 3 and saves the published text 3.
- **The two best-case savings cannot both hold.** The two systems' best cases need different
  stops to keep the word. Only scoring the whole stretch as one is fair to both.

**Totals, English, behind the figure:**

| | ElevenLabs | Published |
|---|---:|---:|
| Charged twice: typed fix reaching into a neighbour (exact) | 37 | 33 |
| Charged twice: other routes, depending on which stop keeps the word | up to 24 | up to 12 |
| Charged for words written just outside the stop | 22 | 13 |
| Words heard and counted twice | 37 + 26 = 63 of 23,473 | |

- **What the English figure would become.** ElevenLabs's English figure is 1,329 errors over
  23,473 words (5.66%). Taking off 59 to 83 errors and 37 to 63 words gives 5.42% to 5.32%. This
  is simple subtraction; the estimator was not re-run.
- **Sanskrit and Bengali.** Sanskrit (531 over 1,766) moves by 2 to 4 words and Bengali (149
  over 668) by 1.
- **Pairs in two languages.** Their 15 words are split between two languages' figures.

### Rules for "what was said" that the cases allow

The rule is Mukul's. These are the rules the cases leave room for:

1. **A typed fix that reaches into a neighbour's words.** The word can be identified exactly, so
   a mechanical rule works: show it once, in the stop that owns it, and take it out of the
   reaching stop's count.
2. **A span edge.** The two stops hold the same spoken word, so it should be shown once. Which
   stop keeps it moves 12 English errors between the systems, so that choice is part of the rule.
3. **Each text's copy in a different stop.** Usually the same spoken word, but in 4 of the 28
   English pairs read the two copies were different moments, and in 3 more a real repetition
   cannot be ruled out. Joining them by text and time alone would be wrong about one time in
   seven, so these need a flag for a person.
4. **A word-order difference split into two stops, both answers keeping the word.** Seven of the
   English pairs read were two readings of one moment, both accepted (for example X22, and
   #0287/#0288 "Isn't" against "is"). No mechanical rule can say which is right: show both and
   flag them.
5. **Changes before the import.** The package builder could make a word-order difference one
   stop and give a span-edge word to one stop only, or the tables could score neighbouring stops
   together. Each removes one route at its source.

## 2. E2: words nobody was asked about

### How many, where, and with what

`e2_unasked.py` counts every package transcript word whose `stop` is null; `e2c_share.py`
compares them with each language's published words.

| Language | Published words | In no stop | In agreement stops | In disagreements | In verse checks |
|---|---:|---:|---:|---:|---:|
| English | 24,448 | 4,262 (17.4%) | 17,051 | 3,133 | 2 |
| Sanskrit | 2,160 | 982 (45.5%) | 34 | 1,083 | 61 |
| Bengali | 272 | 76 (27.9%) | 5 | 123 | 68 |

Per lecture (published and ElevenLabs words in no stop, by language, and the table's
`words_unasked` in tokens):

| Lecture | Package | Transcript words | In no stop | By language: words / table tokens | Runs | Longest run |
|---|---|---:|---:|---|---:|---|
| Arrival address | v2 | 730 | 149 | English 149 / 151 | 79 | 11 words at 332 s |
| Arrival class | v1 | 2,545 | 398 | English 329 / 351; Sanskrit 54 / 65; Bengali 15 / 14 | 262 | 9 words at 621 s |
| Bg. 3.37 | v2 | 5,953 | 925 | English 793 / 795; Sanskrit 123 / 152; Bengali 6 / 5; unknown 3 / 0 | 517 | 32 words at 1830 s |
| Cc. Ādi 3.19-21 | v1 | 3,660 | 607 | English 429 / 478; Sanskrit 168 / 196; Bengali 10 / 12 | 423 | 10 words at 2301 s |
| Cc. Ādi 4.231-233 | v1 | 1,889 | 378 | English 245 / 267; Sanskrit 123 / 132; Bengali 7 / 9; unknown 3 / 0 | 257 | 8 words at 1168 s |
| Cc. Ādi 4.256-258 | v1 | 3,789 | 371 | English 301 / 315; Sanskrit 67 / 75; Bengali 2 / 1; unknown 1 / 0 | 263 | 5 words at 1180 s |
| Cc. Ādi 7.108-109 | v1 | 2,165 | 325 | English 201 / 204; Sanskrit 109 / 133; Bengali 14 / 12; unknown 1 / 0 | 217 | 6 words at 1274 s |
| Cc. Ādi 7.114 | v2 | 2,662 | 450 | English 282 / 287; Sanskrit 160 / 197; Bengali 8 / 8 | 306 | 12 words at 1003 s |
| Cc. Ādi 9.46 | v2 | 5,281 | 838 | English 629 / 627; Sanskrit 71 / 78; Bengali 7 / 6; unknown 131 / 0 | 447 | 55 words at 0 s |
| Evening darshan | v2 | 5,819 | 1,021 | English 904 / 980; Sanskrit 107 / 130; Bengali 7 / 7; unknown 3 / 0 | 631 | 15 words at 1147 s |

- **Source and time.** Published, timed, inside a trustworthy span: 5,192. Published with no
  time: 128 (10, 4, 22, 9, 5, 8, 9, 16, 16 and 29 by lecture, in table order). ElevenLabs: 142,
  140 of them outside the spans.
- **The 128 words with no time.** They lie inside a span by position, but the import's rule
  (start ≤ t < end) cannot place them, so they are counted nowhere: not in `words_unasked`, not
  as errors and not as correct.
- **ElevenLabs's 142 words.** These are single-version words with no stop, labelled unknown and
  counted nowhere. 131 are in Cc. Ādi 9.46, written in Devanagari in runs of 55 words at 0.1 s,
  36 at 249 s and 27 at 323 s, apparently a prayer or song at the start. 2 of the 131 lie in a
  span. The rest: Bg. 3.37 3, Cc. Ādi 4.231 3, 4.256 1, 7.108 1, evening darshan 3.
- **Runs.** The never-asked words lie in 3,402 runs:

  | Run length (words) | Runs | Words in them |
  |---|---:|---:|
  | 1 | 2,205 | 2,205 |
  | 2 | 838 | 1,676 |
  | 3-5 | 311 | 1,072 |
  | 6-10 | 37 | 256 |
  | 11-30 | 8 | 130 |
  | more than 30 | 3 | 123 |

  The three runs over 30 words are ElevenLabs's Devanagari run in Cc. Ādi 9.46 and two in
  Bg. 3.37 (32 words at 1829.8 s, 28 at 1158 s).
- **The table's own count.** Rebuilt with `eval_tables.unasked_words`'s rule, it equals
  `lectures.jsonl`'s `words_unasked` in every lecture and language: English 4,455, Sanskrit
  1,158 and Bengali 74 tokens.

### The Arrival address's 149 against 151

The two figures count different things, and both are right:

- **149 transcript words** belong to no stop, all of them published English.
- **Of those, 10 have no time**, so the import cannot place them in a span and does not count
  them.
- **The other 139 make 151 scorer tokens**, because 12 of them fold into two tokens each.
- **So 149 − 10 + 12 = 151.**

The same rule explains every lecture, and in some a word that folds to nothing (punctuation alone)
counts as 0 tokens.

### Why they were never asked

The builder records its own reasons (`review_package.unasked_agreed`, in each package's
`producer.notes`). In every package, its count equals the published words with no stop.

| Lecture | Not asked | Written differently, agreed only after folding | Heard over 1 s apart, or no real time | No time | ElevenLabs's word in another stop | Inside a disagreement too long to ask |
|---|---:|---:|---:|---:|---:|---:|
| Arrival address | 149 | 117 | 14 | 10 | 8 | 0 |
| Arrival class | 398 | 323 | 46 | 4 | 21 | 4 |
| Bg. 3.37 | 922 | 738 | 78 | 22 | 58 | 26 |
| Cc. Ādi 3.19-21 | 607 | 551 | 38 | 9 | 4 | 5 |
| Cc. Ādi 4.231-233 | 375 | 319 | 34 | 5 | 9 | 8 |
| Cc. Ādi 4.256-258 | 370 | 323 | 36 | 8 | 3 | 0 |
| Cc. Ādi 7.108-109 | 324 | 287 | 16 | 9 | 4 | 8 |
| Cc. Ādi 7.114 | 450 | 408 | 23 | 16 | 3 | 0 |
| Cc. Ādi 9.46 | 707 | 622 | 40 | 16 | 25 | 4 |
| Evening darshan | 1,018 | 855 | 63 | 29 | 34 | 37 |
| **All** | **5,320** | **4,543** | **388** | **128** | **169** | **92** |

**What "written differently" means, read.** `e2b_sample.py` drew 40 never-asked words (seed 7)
and printed beside each the words ElevenLabs wrote within 0.6 s.

- **About 31 of the 40 differ only in capitals, punctuation or diacritics.** For example "Or,"
  against "Or", "Purī." against "Puri.", "When" against "when", "lust," against "lust.", and
  even "um," against "uh,".
- **The other 9 cannot be judged from this view.** Either the two clocks are offset, or the word
  sits beside another stop.
- **6 of the 8 Sanskrit words in the sample differ only in diacritics:** "Vedānta" and
  "Vedanta", "anādi," and "anadi,", "āsuraṁ" and "asuram", "īśvara," and "Isvara,", and two more.

The package format requires an agreement stop's two texts to be the same, punctuation included,
because the app shows them as one text. The published text writes Indic words in IAST and
ElevenLabs does not, so wherever the two agree on a Sanskrit word they write it differently. No
agreement stop can ask about it, and since the two agree, no disagreement stop asks either. That
is why 45% of the Sanskrit text is never asked.

## 3. E3: the context around a stop

### What the packages hold

`e3_context.py` counts, for every version of every stop in all 25 package files (19 lectures),
whether `words`, `before` and `after` are empty.

**Package version is the wrong way to divide them.** What matters is the mode a package was
built in:

- **Sample mode: 5 files.** These are the first versions of the Arrival address, Bg. 3.37,
  Cc. Ādi 7.114, Cc. Ādi 9.46 and the evening darshan, and none is in use. Context is missing
  only at a lecture's start or end (1 to 4 versions a file).
- **Every-agreed-piece mode: 19 files.** These are every version 2 and the newer version 1s,
  including all ten in use. Here agreement stops often have no context.

**The rule, from the builder:**

- **Disagreements, verse checks and single-version stops** (`make_version`) take up to six words
  on either side. Only the start or end of the text cuts them short.
- **Agreement pieces** (`piece_draft`) stop at the first word of a disagreement or verse check,
  in both versions. Otherwise the one text a reviewer sees would show which version of that
  disagreement is the published one. The contract says so in
  `contracts/review/README.md`, line 81.

**Checked case by case, not assumed:**

- **Published versions** (`e3b_why.py`). Every empty context of an agreement stop has a
  disagreement or verse word right next to it: 3,377 before and 3,474 after. The rest sit at the
  lecture's start or end (4 and 2). No other cause.
- **ElevenLabs versions, first try.** The first check used a time window: a disagreement or
  verse stop within 1 s. It left about 800 cases a side unexplained.
- **ElevenLabs versions, checked word by word** (`e3c_el_exact.py`). This check used the
  position in ElevenLabs's own word stream, rebuilt from the file the package names after
  checking its SHA-256. 3,758 empty `before` and 3,703 empty `after` have a disagreement or
  verse word right next to them, and 4 and 2 sit at the stream's edge. No other cause. So the
  800 were the time window's error, not the data's.

**The ten packages in use** (`e3d_in_use.py`, 9,764 stops):

| Stop kind | Language | Stops | A side with no context | A version with no context either side | A version with no words |
|---|---|---:|---:|---:|---:|
| Agreement | English | 5,110 | 2,912 | 633 | 0 |
| Agreement | Sanskrit | 31 | 16 | 1 | 0 |
| Agreement | Bengali | 5 | 5 | 0 | 0 |
| Disagreement | English | 1,607 | 7 | 0 | 545 |
| Disagreement | Sanskrit | 856 | 2 | 0 | 49 |
| Disagreement | Bengali | 65 | 0 | 0 | 7 |
| Disagreement | unknown | 945 | 0 | 0 | 945 |
| Verse check | Bengali and Sanskrit | 22 | 0 | 0 | 0 |
| Single-version | unknown | 1,123 | 12 | 0 | 0 |

Single-version stops have no published version at all.

### How the review app draws a stop

Read in `review-assistance` at commit `22e3dcc`:

- **The text sent to the browser.** `src/app/review.ts` `shownText` joins `before` and `after`
  into strings and marks each of the stop's words with whether it differs.
- **How a text is drawn.** `src/client/StopScreen.tsx` `TextCard` draws `… before` and
  `after …` only when they are not empty, so a missing side shows nothing, not even an ellipsis.
  - The stop's words are drawn as separate spans: `.w`, with `.diff` when the word differs and
    `.lit` while it is being spoken.
  - An empty version reads "(no words here)".
  - In `src/client/styles.css` (lines 647-695), context is drawn faint, differing words in a
    two-text stop are tinted and underlined, and on one-text stops the judged words are bold.
- **One text or two.** `src/domain/blindOrder.ts` `presentation` shows a disagreement as two
  texts, A and B, in a keyed-hash order. An agreement or single-version stop shows one text: the
  first in that order, which may be either source. So a reviewer saw that version's context, or
  none.
- **The clip bar.** `src/client/timeline.ts` draws the stretch asked about, and a block for
  every timed word in the clip (transcript words and the stop's own). It sends times only, never
  text.
- **The stop map.** `src/client/StopMap.tsx` shows every stop as a numbered tile coloured by
  state: not answered, answered, doubt, or checked. It has no text and no time axis.

The package transcript holds every published word inside a trustworthy span in order, with its
stop, so a panel that always shows context can take it from there rather than from `before` and
`after`.

## 4. E4: how other viewers lay out an overview and the text

Read at source or in their own documentation; none was run here except MeetEval earlier.

**MeetEval's viewer** was seen working in Chrome on 8 December; see
[the decision page](lecture-view-2026-12-08.md). It shows a whole-recording error strip with a
draggable selection, and the aligned words of that selection below it, on one page.

**The Speech Data Explorer**, read in `third_party/speech_data_explorer/data_explorer.py`
(NeMo commit `db3dce2`, kept here with five recorded changes):

- **Three separate pages.** Statistics, Samples and, when comparing two systems, a Comparison
  tool (lines 2592-2594).
- **Statistics.** Summary tiles, a 50-bin histogram for each numeric field (`plot_histogram`,
  line 1352), word accuracy, and a vocabulary table.
- **Samples.** A table of 10 rows a page (`DATA_PAGE_SIZE`, line 130) with filters and sorting.
  Under it are the selected row's fields, one per row, then a word-level difference between
  reference and hypothesis made by `diff_match_patch` (`show_diff`), one audio player, and the
  waveform and spectrogram of that one row (`plot_signal`).
- **No view of a whole recording.** The unit is the utterance, and nothing shows a whole
  recording along time.

**sclite**, the standard scoring tool (NIST SCTK documentation: `outputs.htm` read in full,
`options.htm`, `sclite.htm` and `st_out.htm` in part):

- **Report files, not a view.** It writes text or SGML report files: `-o sum | rsum | wws |
  pralign | all | sgml | stdout | lur | snt | spk | dtl | prf | none`.
- **How `pralign` shows an utterance.** An `id:` line, `Scores: (#C #S #D #I)`, then REF and HYP
  lines with errors in capitals and `***` on the empty side, and an `Eval:` row with S, D or I
  under each error.
- **Time.** `prf` adds word times as numbers beside the words, never as an axis.
- **Long text.** The only control is line wrapping, `-l width` (default 1000 characters).
- **No time overview.** Its graphs are confidence curves and ranges across speakers or
  systems. Summary tables and aligned text go to different files.

**The BBC react-transcript-editor** (README, feature list, QA scripts and layout source read,
issue #150 read with all its comments):

- **One page.** A header with the player controls, a full-width progress bar, then video in a
  narrow column beside the text in a wide one (`gridTemplateColumns: "1fr 3fr"`).
- **The overview is a plain range slider.** It has no waveform, no colour and no selection.
- **The text.** Prose paragraphs, each with a speaker and a timecode. Double-clicking a word
  plays from it, the current word is highlighted, and words already played turn grey.
- **Confidence.** Words at or below 0.6 get a dotted underline, in the text only.
- **Long recordings.** The text is one scrolling box (`max-height: 75vh`). Issue #150, still
  open, reports it slowing with media over an hour, and one user saw it at about 25 minutes.
  Most fixes proposed draw only the visible part or page the text, one suggests a plain text
  box instead, and the pull request that draws only the visible part (#217) is not merged.

**ELAN** (Max Planck Institute manual: sections 1.5.1, 1.5.3, 1.5.8, 1.5.13 and 1.5.28 in full,
1.6, 2.8.1 and 3.3 in part):

- **One window, one clock.** "Whenever you access a point in time in one of the Viewers, all the
  other Viewers will immediately jump to the corresponding point in time" (1.5.1).
- **The whole-file strip.** "The length of this viewer always corresponds to the whole media
  file". Its fill shows how many annotations each moment has, and the current selection appears
  on it "as a small grey bar" (1.5.3).
- **Selecting a stretch.** It is done in the zoomed waveform or timeline, not on the strip
  (2.8.1).
- **The text tab.** It shows one tier as running text, with the current annotation boxed.
- **A separate text-first mode.** Transcription mode lists one row per segment, has no strip,
  and offers a jump back to the time view (3.3, 3.3.9).

All of the helper agent's quotes that the summary above relies on were checked against its
downloaded copies.

## 5. E5: MeetEval's in-browser notebook

Done in Chrome on 8 December 2026, 18:55 to 18:59 local time, in a new tab.

1. **Finding it.** MeetEval's overview page <https://fgnt.github.io/meeteval_viz/> links its
   "JupyterLite Notebook" to <https://fgnt.github.io/meeteval_jupyterlite/lab?path=Demo.ipynb>.
2. **Opening it.** The browser tool's network record was cleared before opening, then read.
   Opening made 203 requests, all GET:
   - **`fgnt.github.io`:** the notebook itself, 196 resources by the page's own Resource Timing
     list.
   - **`cdnjs.cloudflare.com`:** MathJax 2.7.5, 5 files.
   - **`data:` addresses.**

   Later reads found 12 more, all GET, to `fgnt.github.io` and `data:` addresses. No POST or PUT
   was recorded.
3. **Its configuration.** The notebook's settings file (`jupyter-lite.json`) names two things:
   - **Packages:** a package index on its own site, `./pypi/all.json`.
   - **MathJax:** the MathJax address above.

   It sets no address for Pyodide. The page also registered a service worker. The console logged
   "Starting WebSocket" to an address under `fgnt.github.io/meeteval_jupyterlite/api/kernels/`,
   but the network record shows no request to it.
4. **Starting the kernel.** Running the notebook's install cell started the Python kernel. The
   kernel runs in a background worker, and the browser tool recorded none of its requests, nor
   do they appear in the page's own resource list. The error's stack trace names
   `https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.asm.js` and `.wasm`, so the worker
   loaded Pyodide from `cdn.jsdelivr.net`.
5. **The failure.** At 18:57:20 the install cell failed:
   - **Where:** `pyodide_kernel/kernel.py`, line 100, calling IPython's `should_run_async`.
   - **The error:** `TypeError: should_run_async no longer calls transform_cell automatically
     (this was deprecated since IPython 7.17)`.

   After a restart, a new cell holding only `1+1` failed the same way at 18:58:22. No code can
   run, so the made-up file of three segments was never given to it, and no data, made-up or
   real, entered the page. It was left there rather than retried again. The notebook's autosave
   kept the `1+1` cell in this browser's storage for that site.

**Outside addresses, in summary:**

- **Seen in the network record:** `fgnt.github.io` and `cdnjs.cloudflare.com`.
- **Named by the stack trace:** `cdn.jsdelivr.net`.
- **Not observable with this tool:** whatever the kernel's worker and the service worker fetch,
  including whether the package installer would fall back to PyPI.

## 6. E6: the whole lecture's audio

`e6_audio.py` measured these. Each package names its listening copy as an object
`listen/<SHA-256 of the original>-cbr128.mp3`, with its SHA-256 and length.

| Lecture | Package | Minutes | Listening copy on disk | Size | Original on disk |
|---|---|---:|---|---:|---:|
| Arrival address | v2 | 8.2 | yes | 7.9 MB | 10.7 MB |
| Arrival class | v1 | 24.3 | no, bucket only | 23.3 MB | 30.6 MB |
| Bg. 3.37 | v2 | 60.8 | yes | 58.4 MB | 74.2 MB |
| Cc. Ādi 3.19-21 | v1 | 41.0 | no, bucket only | 39.4 MB | 49.5 MB |
| Cc. Ādi 4.231-233 | v1 | 26.0 | no, bucket only | 24.9 MB | 31.9 MB |
| Cc. Ādi 4.256-258 | v1 | 47.2 | no, bucket only | 45.3 MB | 52.7 MB |
| Cc. Ādi 7.108-109 | v1 | 22.0 | no, bucket only | 21.1 MB | 19.5 MB |
| Cc. Ādi 7.114 | v2 | 24.1 | yes | 23.1 MB | 30.8 MB |
| Cc. Ādi 9.46 | v2 | 53.8 | yes | 51.6 MB | 66.1 MB |
| Evening darshan | v2 | 45.7 | yes | 43.9 MB | 33.9 MB |

- **The five copies on disk.** They are in `review-assistance/data/media/listen/`, the folder the
  app reads when no bucket is set (`src/server/config.ts`, line 70).
  - All five match the package's SHA-256.
  - ffprobe reads each as MP3 at 128 kb/s constant bit rate, 44.1 kHz, two channels, with the
    package's length.
- **The other five.** Their sizes come from the copy of the media manifest kept at
  `data/reference/review/manifests/media-v2.json`, and the copies themselves are in the media
  bucket.
- **The originals.** All ten are at `data/lectures/<slug>/audio.mp3`, and all match the
  package's SHA-256.
  - They are variable-bit-rate MP3s, from 98 to 173 kb/s. Cc. Ādi 7.108-109 is mono at 118 kb/s.
  - Their lengths equal the packages'.
  - The contract notes that browsers start clips seconds off when seeking in these, which is
    why listening copies exist.

Nothing was served.

## Limits

- **The data.** One TRIAL export and ten lectures. The figures are for these lectures only.
- **The random reading is small.** 36 English pairs, so its interval is wide (4.4% to 25.3%).
  The four searches found 3 of its 4 conflicts. The read cases are therefore a floor for the
  conflicts, and the sampling bounds are the ceiling.
- **Matching by position assumes the word order is right.** A lecturer repeating a word within a
  second can still mislead it. The cases read found 3 such possibilities among 28.
- **The reasons for never-asked words come from the builder's notes.** Those notes give a total
  per reason, not per language. They agree with my own count in every package.
- **E4 is read, not run.** The BBC demo was not opened, and its pull request #217's code and
  pull requests #160 and #181 were not read. ELAN figures 1.92 and 1.93 were not opened.
- **E5 could not see the kernel's own traffic.** Neither the browser tool nor the page's
  resource list sees the worker. The failure may be temporary, since it depends on package
  versions the site fetches, but that was not tested.
- **E6 did not check the five copies in the bucket.** Their sizes are the manifest's, not
  measured.

## How to rerun

Every script is in the [appendix](#appendix-the-scripts). Save each one under its name, then run
it from the repository root:

```
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <script>.py [export folder]
```

The export folder defaults to `2026-12-07T161906Z`. The scripts only read files, and they write
their own outputs beside themselves.

**The figures on this page were measured on tables 0.2, which are now in
`data/reference/review/eval-tables-0.2/2026-12-07T161906Z/`.** `data/reference/review/eval/` holds
tables 0.3 since the fix of section 2l of the plan, so to rerun these figures, change
`data/reference/review/eval` to `data/reference/review/eval-tables-0.2` in each script.

| Script | Answers | Output |
|---|---|---|
| `show.py`, `show_clusters.py` | prints stops, their versions, answers and settled text, for reading | screen |
| `e1_overlaps.py` | overlapping answered pairs, by language and kind | `e1_pairs.jsonl`, `e1_clusters.jsonl` |
| `e1b_reach.py` | typed fixes reaching into a neighbour, matched by position | `e1b_reach.jsonl` |
| `e1c_next_door.py` | missing in one stop, extra in its neighbour | `e1c_next_door.jsonl` |
| `e1d_split.py`, `e1d_split_shared.py` | word-order differences split into two stops | `e1d_split*.jsonl` |
| `e1e_cross_copy.py` | the same word kept from each text's copy | `e1e_cross_copy.jsonl` |
| `e1f_consolidate.py` | the read pairs, scored again | screen |
| `e1g_samples.py R`, `S`, `X` | the two random samples and the numbered cross-copy cases, for reading | screen |
| `e2_unasked.py` | never-asked words, runs, and the table's count rebuilt | `e2_out.json` |
| `e2b_sample.py` | a sample of never-asked words beside ElevenLabs's | screen |
| `e2c_share.py` | the never-asked share of each language | screen |
| `e3_context.py`, `e3b_why.py`, `e3c_el_exact.py`, `e3d_in_use.py` | empty context, its causes, and the ten in use | screen |
| `e4b_page_size.py` | minutes, words and stops per lecture | screen |
| `e6_audio.py` | where the audio is, its format and size | screen |

The builder's reasons table was printed from each package's `producer.notes` with a one-off
command, also in the appendix. The random samples are reproducible: `e1g_samples.py` draws them
with the seeds given above and numbers the cross-copy cases, and it gives the same R, S and X
lists as the readings above. `e1_overlaps.py` also computes a double count by joining
neighbouring stops' texts by text and time; that measure was dropped because the lecturer's
repetitions fooled it, and none of its figures is used here.

## Links

- **Link list.** [Every link the tools returned](link-audit-lecture-view-evidence-2026-12-08.md)
  was built by `link_audit.py` from this session's tool records. It holds 21 distinct links,
  every one opened, and none seen only as a search excerpt, because no search engine was used.
  Two are this session's Chrome visits; 19 are the helper agent's downloads.
- **Downloads it cannot list.** The helper fetched some files with addresses built in a script.
  The link list cannot see those, so they are named here:
  - **NIST SCTK documentation**, from `raw.githubusercontent.com/usnistgov/SCTK/master/doc/`:
    `outputs.htm`, `options.htm`, `sclite.htm`, `st_out.htm` and `align2html.pod` read;
    `sc_stats.htm` and `infmts.htm` downloaded and not read.
  - **BBC react-transcript-editor**, from
    `raw.githubusercontent.com/bbc/react-transcript-editor/master/`:
    - `README.md`, `docs/features-list.md`, `docs/qa/1-player-controls.md`,
      `docs/qa/2-timed-text-editor.md`, `docs/notes/2018-11-29-scroll-sync.md` and
      `docs/adr/2018-10-01-timed-editor-choice.md`;
    - from `packages/components/`: `transcript-editor/index.js` and `index.module.css`, and
      `timed-text-editor/index.js`, `index.module.css` and `Word.js`.

    Also issues #150 and #217 through `api.github.com`.
  - **The ELAN manual**, from `www.mpi.nl/corpus/html/elan/`: `ch01s05.html`, `ch01s05s03.html`,
    `ch01s05s06.html`, `ch01s05s08.html`, `ch01s05s13.html`, `ch01s05s20.html`,
    `ch01s05s28.html`, `ch01s06.html`, `ch01s06s05.html`, `ch02s08.html`, `ch03.html`,
    `ch03s03.html` and `ch03s03s03.html` to `ch03s03s09.html`, with figures `ElanWindow.png`,
    `figure54.png`, `figure62.png` and `TM_main_window01.png`.
- **Not opened.**
  - The BBC live demo, <https://bbc.github.io/react-transcript-editor/iframe.html?id=demo--default>.
  - Pull requests <https://github.com/bbc/react-transcript-editor/pull/160> and
    <https://github.com/bbc/react-transcript-editor/pull/181>.

## Appendix: the scripts

Each script as it was run, from the session's scratchpad. They read the export, the packages and,
where they say so, the hosted ElevenLabs files and the review app's media folder, and they write
nothing into `data/reference`.

??? note "One-off: the builder's reasons, from `producer.notes`"

    ```python
    import json, re
    from pathlib import Path
    rows = [json.loads(l) for l in open("data/reference/review/eval/2026-12-07T161906Z/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}
    keys = ["written differently", "heard over", "untimed", "another stop", "too long"]
    for lec, v in sorted(versions.items()):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{v}.json").read_text(encoding="utf-8"))
        m = re.search(r"Agreed words not asked, so unchecked: (\d+) \((.*?)\)\.", p["producer"]["notes"])
        parts = {}
        for chunk in re.split(r"; ", m.group(2)):
            num, rest = chunk.split(" ", 1)
            for k in keys:
                if k in rest:
                    parts[k] = int(num)
        print(lec[:30], v, m.group(1), [parts.get(k, 0) for k in keys])
    ```

??? note "`show.py`"

    ```python
    """Print stops of one lecture with their versions, timings, answers and counts.
    Usage: show.py <lecture-prefix> <stop> [<stop> ...]"""
    import json, sys
    from pathlib import Path
    REPO = Path.cwd()
    pre, stops = sys.argv[1], sys.argv[2:]
    rows = [json.loads(l) for l in open(REPO / "data/reference/review/eval/2026-12-07T161906Z/stops.jsonl", encoding="utf-8")]
    rows = [r for r in rows if r["lecture"].startswith(pre)]
    lecture, version = rows[0]["lecture"], rows[0]["package_version"]
    p = json.loads((REPO / "data/reference/review/packages" / lecture / f"v{version}.json").read_text(encoding="utf-8"))
    S = {s["id"].split("#")[1]: s for s in p["stops"]}
    R = {r["stop"]: r for r in rows}
    for k in stops:
        s, r = S[k], R[k]
        print(f"#{k} {s['kind']} {s['language']}->{r['counted_as']} [{s['start']}, {s['end']}] answer={r['answer']} by={r['by_role']} trial={r['trial_answer']} counts_in={r['counts_in']}")
        for v in s["versions"]:
            ws = " ".join(f"{w['text']}@{w['start']}" for w in v["words"])
            print(f"    {v['source'][:3]}: ...{' '.join(v['before'])} [[ {ws} ]] {' '.join(v['after'])}... differs={v['differs']}")
        print(f"    settled={r['settled']!r} words={r['words_settled']} el={r['el_errors']} pub={r['pub_errors']}")
    ```

??? note "`show_clusters.py`"

    ```python
    """Print clusters from e1_clusters.jsonl chosen by a filter expression over c (a cluster record).
    Usage: show_clusters.py "<python expression>" [limit]"""
    import json, subprocess, sys
    from pathlib import Path
    HERE = Path(__file__).parent
    expr, limit = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10
    C = [json.loads(l) for l in open(HERE / "e1_clusters.jsonl", encoding="utf-8")]
    chosen = [c for c in C if eval(expr)]
    print(f"{len(chosen)} clusters match")
    for c in chosen[:limit]:
        print("=" * 100)
        print(c["scope"], c["lecture"][:50], c["language"], "merged:", c["merged"])
        print("   words settled", c["words_settled"], "once", c["words_once"], "| EL", c["elevenlabs"], "| PUB", c["published"])
        sys.stdout.flush()
        subprocess.run([sys.executable, str(HERE / "show.py"), c["lecture"], *c["stops"]])
    ```

??? note "`e1_overlaps.py`"

    ```python
    """E1: stops that overlap in time, and the words they settle or charge twice.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Reads only: data/reference/review/eval/<export>/stops.jsonl and the package versions it names.
    Writes only to stdout and beside this file (e1_pairs.jsonl, e1_clusters.jsonl, e1_typed.jsonl).

    Definitions
    - An answered stop has an answer that counts (`answer` not null). A settled stop has settled text
      (`settled` not null; "not the lecturer" settles an empty text). Behind the figure: `counts_in` is
      `lecturer`.
    - Two stops overlap when max(start) < min(end): some stretch of tape lies in both.
    - Each settled word gets a time. Its words are lined up (difflib, on the scorer's folded form) with
      the stop's ElevenLabs words first, then with its published words; a word found takes that word's
      start ("el" or "pub" clock); a word found in neither is placed evenly between its found
      neighbours, or the stop's start and end ("guess").
    - Shared words: one stop's settled text lies whole inside the other's (nested), or the end of the
      earlier one is the start of the later one (chained), compared on the folded form, AND the first
      shared word is within TOLERANCE seconds in both stops. A repeated phrase at another moment is
      therefore not shared.
    - Words charged twice, per system: over a cluster of stops joined by overlap (and, in the wider
      measure, by a gap of at most GAP seconds with shared words), the import's errors added stop by
      stop, minus the import's errors (`review_import.version_errors`) for the cluster scored once: the
      settled texts joined in order of their first word's time with the shared words kept once, against
      the system's own words from those stops, each distinct word once, in its own time order.
    """
    from __future__ import annotations

    import difflib
    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens, version_errors  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"
    OUT = Path(__file__).parent
    TOLERANCE = 0.5
    GAP = 1.0


    def fold_word(word: str) -> str:
        return " ".join(tokens([word])[0])


    def load():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        by_lecture = defaultdict(list)
        for row in rows:
            by_lecture[row["lecture"]].append(row)
        packages = {}
        for lecture, lrows in by_lecture.items():
            version = lrows[0]["package_version"]
            package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
            packages[lecture] = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}
        return by_lecture, packages


    def timed_settled(row: dict, stop: dict) -> list[dict]:
        """The settled words of a stop, each with a time and the clock it came from."""
        if not row["settled"]:
            return []
        words = [w for w in row["settled"].split() if fold_word(w)]
        folded = [fold_word(w) for w in words]
        times: list[tuple[float, str] | None] = [None] * len(words)
        for source, clock in (("elevenlabs", "el"), ("published", "pub")):
            version = next((v for v in stop["versions"] if v["source"] == source), None)
            if not version:
                continue
            vwords = [w for w in version["words"] if fold_word(w["text"]) and w["start"] is not None]
            vfold = [fold_word(w["text"]) for w in vwords]
            matcher = difflib.SequenceMatcher(None, folded, vfold, autojunk=False)
            for block in matcher.get_matching_blocks():
                for k in range(block.size):
                    i, j = block.a + k, block.b + k
                    if times[i] is None:
                        times[i] = (vwords[j]["start"], clock)
        out = []
        for i, w in enumerate(words):
            if times[i] is not None:
                out.append({"text": w, "fold": folded[i], "time": times[i][0], "clock": times[i][1]})
                continue
            before = next(((j, times[j][0]) for j in range(i - 1, -1, -1) if times[j]), (-1, stop["start"]))
            after = next(((j, times[j][0]) for j in range(i + 1, len(words)) if times[j]), (len(words), stop["end"]))
            share = (i - before[0]) / (after[0] - before[0])
            out.append({"text": w, "fold": folded[i],
                        "time": before[1] + share * (after[1] - before[1]), "clock": "guess"})
        return out


    def find_run(big: list[dict], small: list[dict]) -> int | None:
        """Where `small` lies whole inside `big`, nearest in time to small's first word."""
        if not small or len(small) > len(big):
            return None
        fb, fs = [w["fold"] for w in big], [w["fold"] for w in small]
        hits = [i for i in range(len(fb) - len(fs) + 1) if fb[i:i + len(fs)] == fs]
        if not hits:
            return None
        best = min(hits, key=lambda i: abs(big[i]["time"] - small[0]["time"]))
        return best if abs(big[best]["time"] - small[0]["time"]) <= TOLERANCE else None


    def relation(a: list[dict], b: list[dict]) -> tuple[str, int, list[dict]]:
        """How settled text b (starting later) relates to a: (how, shared words, the two joined)."""
        if not a or not b:
            return "empty", 0, a + b
        if find_run(a, b) is not None:
            return "nested", len(b), a
        if find_run(b, a) is not None:
            return "nested", len(a), b
        for k in range(min(len(a), len(b)), 0, -1):
            if [w["fold"] for w in a[-k:]] == [w["fold"] for w in b[:k]] and \
                    abs(a[-k]["time"] - b[0]["time"]) <= TOLERANCE:
                return "chained", k, a + b[k:]
        # the same words at another moment: a repeated phrase, not shared
        for k in range(min(len(a), len(b)), 0, -1):
            if [w["fold"] for w in a[-k:]] == [w["fold"] for w in b[:k]]:
                return "repeat", 0, a + b
        if any(find_run_text(x, y) for x, y in ((a, b), (b, a))):
            return "repeat", 0, a + b
        return "none", 0, a + b


    def find_run_text(big, small):
        fb, fs = [w["fold"] for w in big], [w["fold"] for w in small]
        return any(fb[i:i + len(fs)] == fs for i in range(len(fb) - len(fs) + 1)) if fs else False


    def pairs_of(lrows, keep, gap=0.0):
        chosen = sorted((r for r in lrows if keep(r)), key=lambda r: (r["start"], r["end"]))
        out = []
        for i, a in enumerate(chosen):
            for b in chosen[i + 1:]:
                if b["start"] >= a["end"] + gap:
                    break
                overlap = min(a["end"], b["end"]) - max(a["start"], b["start"])
                out.append((a, b, overlap))
        return out


    def components(edges, rows):
        parent = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            parent[find(a["stop"])] = find(b["stop"])
        groups = defaultdict(list)
        for r in rows:
            if r["stop"] in parent:
                groups[find(r["stop"])].append(r)
        return [g for g in groups.values() if len(g) > 1]


    def system_words(stops: list[dict], source: str) -> list[str]:
        seen, words = set(), []
        for stop in stops:
            for version in stop["versions"]:
                if version["source"] != source:
                    continue
                for i, w in enumerate(version["words"]):
                    key = (w["text"], w["start"], w["end"]) if w["start"] is not None else (stop["id"], i)
                    if key in seen:
                        continue
                    seen.add(key)
                    at = w["start"] if w["start"] is not None else stop["start"] + i * 1e-4
                    words.append((at, w["text"]))
        return [text for _, text in sorted(words, key=lambda x: x[0])]


    def merged_text(members, timed):
        order = sorted(members, key=lambda r: (timed[r["stop"]][0]["time"] if timed[r["stop"]] else r["start"], r["start"]))
        merged: list[dict] = []
        for r in order:
            merged = relation(merged, timed[r["stop"]])[2] if merged else list(timed[r["stop"]])
        return merged


    def cluster_counts(group, package, timed):
        record = {"words_settled": sum(r["words_settled"] or 0 for r in group)}
        merged = merged_text(group, timed)
        record["words_once"] = len(tokens([w["text"] for w in merged])[0]) if merged else 0
        record["merged"] = " ".join(w["text"] for w in merged)
        for source, field in (("elevenlabs", "el_errors"), ("published", "pub_errors")):
            members = [r for r in group if r[field] is not None]
            if len(members) < 2:
                record[source] = {"per_stop": 0, "once": 0, "excess": 0}
                continue
            m = merged_text(members, timed)
            once = version_errors([w["text"] for w in m], system_words([package[r["stop"]] for r in members], source))
            per_stop = sum(r[field] for r in members)
            record[source] = {"per_stop": per_stop, "once": once, "excess": per_stop - once}
        return record


    def context_typed(row, stop):
        """Typed words that repeat the stop's own context words: (before words typed, after words typed)."""
        if row["answer"] != "typed-fix" or not row["settled"]:
            return None
        typed = [fold_word(w) for w in row["settled"].split() if fold_word(w)]
        best = (0, 0)
        for v in stop["versions"]:
            before = [fold_word(w) for w in v["before"] if fold_word(w)]
            after = [fold_word(w) for w in v["after"] if fold_word(w)]
            own = [fold_word(w["text"]) for w in v["words"] if fold_word(w["text"])]
            b = max((k for k in range(1, min(len(before), len(typed)) + 1) if before[-k:] == typed[:k]), default=0)
            a = max((k for k in range(1, min(len(after), len(typed)) + 1) if after[:k] == typed[-k:]), default=0)
            # a context word typed is only counted if the version's own words do not already start/end so
            if own and typed[:b] == own[:b]:
                b = 0
            if own and a and typed[-a:] == own[-a:]:
                a = 0
            best = max(best, (b, a), key=sum)
        return best


    def main():
        by_lecture, packages = load()
        answered = lambda r: r["answer"] is not None
        settled = lambda r: r["settled"] is not None
        figure = lambda r: settled(r) and r["counts_in"] == "lecturer"

        counts = Counter()
        pair_records, cluster_records, typed_records = [], [], []
        for lecture, lrows in sorted(by_lecture.items()):
            package = packages[lecture]
            timed = {r["stop"]: timed_settled(r, package[r["stop"]]) for r in lrows if settled(r)}
            for label, keep in (("answered", answered), ("settled", settled), ("figure", figure)):
                for a, b, overlap in pairs_of(lrows, keep):
                    if overlap <= 0:
                        continue
                    language = a["counted_as"] if a["counted_as"] == b["counted_as"] else "cross"
                    counts[(label, language)] += 1
                    if label != "settled":
                        continue
                    first, second = sorted((a, b), key=lambda r: timed[r["stop"]][0]["time"] if timed[r["stop"]] else r["start"])
                    how, shared, _ = relation(timed[first["stop"]], timed[second["stop"]])
                    counts[("how", language, how)] += 1
                    counts[("shared", language)] += shared
                    pair_records.append({
                        "lecture": lecture, "a": first["stop"], "b": second["stop"], "language": language,
                        "pair": "-".join(sorted((a["counted_as"], b["counted_as"]))),
                        "overlap": round(overlap, 3), "how": how, "shared": shared,
                        "kinds": [first["kind"], second["kind"]], "answers": [first["answer"], second["answer"]],
                        "settled": [first["settled"], second["settled"]],
                        "counts_in": [first["counts_in"], second["counts_in"]],
                        "figure": first["counts_in"] == "lecturer" and second["counts_in"] == "lecturer",
                        "clocks": [[w["clock"] for w in timed[first["stop"]]], [w["clock"] for w in timed[second["stop"]]]],
                    })
            # clusters behind the figure: by overlap alone, and by overlap or a short gap with shared words
            near = pairs_of(lrows, figure, gap=GAP)
            overlap_edges = [(a, b) for a, b, o in near if o > 0]
            adjacent_edges = []
            for a, b, o in near:
                if o > 0:
                    continue
                first, second = sorted((a, b), key=lambda r: timed[r["stop"]][0]["time"] if timed[r["stop"]] else r["start"])
                how, shared, _ = relation(timed[first["stop"]], timed[second["stop"]])
                if shared:
                    adjacent_edges.append((a, b))
                    counts[("adjacent-shared", a["counted_as"] if a["counted_as"] == b["counted_as"] else "cross")] += 1
            for scope, edges in (("overlap", overlap_edges), ("overlap+adjacent", overlap_edges + adjacent_edges)):
                for group in components(edges, lrows):
                    languages = {r["counted_as"] for r in group}
                    record = {"scope": scope, "lecture": lecture,
                              "language": languages.pop() if len(languages) == 1 else "cross",
                              "stops": sorted(r["stop"] for r in group)}
                    record.update(cluster_counts(group, package, timed))
                    cluster_records.append(record)
            for r in lrows:
                got = context_typed(r, package[r["stop"]]) if r["counts_in"] == "lecturer" else None
                if got and sum(got):
                    typed_records.append({"lecture": lecture, "stop": r["stop"], "language": r["counted_as"],
                                          "before": got[0], "after": got[1], "settled": r["settled"],
                                          "el": r["elevenlabs"], "pub": r["published"]})

        print("== overlapping pairs, by which stops and the pair's language ==")
        for label in ("answered", "settled", "figure"):
            print(label, {k[1]: n for k, n in sorted(counts.items()) if k[0] == label})
        print("== settled overlapping pairs: how their texts relate ==")
        for k, n in sorted(counts.items()):
            if k[0] in ("how", "shared", "adjacent-shared"):
                print(k, n)
        print("== clusters behind the figure ==")
        for scope in ("overlap", "overlap+adjacent"):
            totals = defaultdict(Counter)
            for c in cluster_records:
                if c["scope"] != scope:
                    continue
                t = totals[c["language"]]
                t["clusters"] += 1
                t["stops"] += len(c["stops"])
                t["words_settled"] += c["words_settled"]
                t["words_twice"] += c["words_settled"] - c["words_once"]
                for source, short in (("elevenlabs", "el"), ("published", "pub")):
                    e = c[source]["excess"]
                    t[f"{short}_excess"] += e
                    t[f"{short}_plus"] += max(0, e)
                    t[f"{short}_minus"] += min(0, e)
                    t[f"{short}_clusters_plus"] += e > 0
                    t[f"{short}_clusters_minus"] += e < 0
            print(scope)
            for language, t in sorted(totals.items()):
                print("  ", language, dict(t))
        print("== typed fixes that repeat the stop's own context words, behind the figure ==")
        t = defaultdict(Counter)
        for r in typed_records:
            t[r["language"]]["stops"] += 1
            t[r["language"]]["before_words"] += r["before"]
            t[r["language"]]["after_words"] += r["after"]
        for language, c in sorted(t.items()):
            print("  ", language, dict(c))

        for name, records in (("e1_pairs", pair_records), ("e1_clusters", cluster_records), ("e1_typed", typed_records)):
            with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
                for r in records:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1b_reach.py`"

    ```python
    """E1b: settled texts that reach past their own stop's words, and the words they settle twice.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Reads only stops.jsonl of the export and the package versions it names. Writes e1b_reach.jsonl
    beside this file.

    Method
    1. No written word sits in two stops: every timed word of every version belongs to one stop (checked
       by e1_overlaps' companion count; one zero-length ElevenLabs word in BG 3.37 is the exception). So
       a spoken word can be settled by two stops only if one stop's settled text holds words that are
       not its own.
    2. A settled text's words are lined up (difflib, on the scorer's folded form) with the stop's own
       ElevenLabs words, then the rest with its own published words. These are its own words.
    3. Words before its first own word and after its last are then matched outward, one by one and
       without skipping, against the lecture's ElevenLabs stream (every ElevenLabs word of every stop,
       in time order) and, separately, the published stream (the package transcript's published
       words, in order, including words no stop asks about). A word matched in either is a reaching
       word, and the matched word is its instance in that stream.
    4. A reaching word is settled twice when its instance in either stream is one another settled stop
       also settles (as one of its own words, or by reaching).
    5. Fair count, per system, for each stop with reaching words: the reaching words settled twice are
       taken out of its settled text (the other stop judges them); for the reaching words kept, the
       system's own matched word, when it has one, is added to its text in place. The import's
       `version_errors` is run on both. Charged twice = import's count minus fair count.
    """
    from __future__ import annotations

    import difflib
    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens, version_errors  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"
    OUT = Path(__file__).parent


    def fold(word: str) -> str:
        return " ".join(tokens([word])[0])


    def load():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        by_lecture = defaultdict(list)
        for row in rows:
            by_lecture[row["lecture"]].append(row)
        packages = {}
        for lecture, lrows in by_lecture.items():
            version = lrows[0]["package_version"]
            packages[lecture] = json.loads(
                (PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
        return by_lecture, packages


    class Streams:
        """The lecture's ElevenLabs words and published words, each in order, with owning stops."""

        def __init__(self, package: dict):
            el = {}
            for stop in package["stops"]:
                serial = stop["id"].rsplit("#", 1)[1]
                for v in stop["versions"]:
                    if v["source"] != "elevenlabs":
                        continue
                    for w in v["words"]:
                        key = ("el", w["start"], w["end"], w["text"])
                        el.setdefault(key, {"key": key, "text": w["text"], "start": w["start"], "stop": serial})
            self.el = sorted(el.values(), key=lambda w: (w["start"], w["key"][2]))
            self.el_at = {w["key"]: i for i, w in enumerate(self.el)}
            self.pub = []
            for i, w in enumerate(package["transcript"]["words"]):
                if w["source"] != "published":
                    continue
                self.pub.append({"key": ("pub", i), "text": w["text"], "start": w["start"],
                                 "stop": w["stop"].rsplit("#", 1)[1] if w["stop"] else None,
                                 "span": (w["start"], w["end"], w["text"])})
            self.pub_at = {}
            for j, w in enumerate(self.pub):
                self.pub_at.setdefault((w["stop"], w["span"]), j)


    def own_matches(settled: list[str], stop: dict, streams: Streams, serial: str):
        """For each settled word, its own instance (stream key), or None."""
        folded = [fold(w) for w in settled]
        found: list[tuple | None] = [None] * len(settled)
        for source in ("elevenlabs", "published"):
            version = next((v for v in stop["versions"] if v["source"] == source), None)
            if not version:
                continue
            vwords = [w for w in version["words"] if fold(w["text"])]
            free = [i for i in range(len(settled)) if found[i] is None and folded[i]]
            matcher = difflib.SequenceMatcher(None, [folded[i] for i in free],
                                              [fold(w["text"]) for w in vwords], autojunk=False)
            for block in matcher.get_matching_blocks():
                for k in range(block.size):
                    i, w = free[block.a + k], vwords[block.b + k]
                    if source == "elevenlabs":
                        found[i] = ("el", w["start"], w["end"], w["text"])
                    else:
                        j = streams.pub_at.get((serial, (w["start"], w["end"], w["text"])))
                        found[i] = ("pub", j) if j is not None else ("pub-own", w["start"], w["text"])
        return found


    def reach(settled, found, stop, streams: Streams, serial: str):
        """Instances in each stream for settled words before the first own word and after the last."""
        folded = [fold(w) for w in settled]
        own = [i for i, f in enumerate(found) if f is not None]
        out = {}  # settled index -> {"el": stream word or None, "pub": stream word or None}
        if not own:
            return out
        first, last = own[0], own[-1]
        # anchors: the stream positions of this stop's own words in each stream
        el_pos = [streams.el_at[f] for f in found if f and f[0] == "el" and f in streams.el_at]
        pub_pos = [f[1] for f in found if f and f[0] == "pub" and f[1] is not None]
        if not el_pos:
            mine = [i for i, w in enumerate(streams.el) if w["stop"] == serial]
            el_pos = mine
        if not pub_pos:
            pub_pos = [j for j, w in enumerate(streams.pub) if w["stop"] == serial]
        for stream_name, stream, positions in (("el", streams.el, el_pos), ("pub", streams.pub, pub_pos)):
            if not positions:
                continue
            lo, hi = min(positions), max(positions)
            j = lo - 1
            for i in range(first - 1, -1, -1):          # outward, before
                if not folded[i]:
                    continue
                if j < 0 or fold(stream[j]["text"]) != folded[i]:
                    break
                out.setdefault(i, {})[stream_name] = stream[j]
                j -= 1
            j = hi + 1
            for i in range(last + 1, len(settled)):      # outward, after
                if not folded[i]:
                    continue
                if j >= len(stream) or fold(stream[j]["text"]) != folded[i]:
                    break
                out.setdefault(i, {})[stream_name] = stream[j]
                j += 1
        # ElevenLabs words no stop holds (agreed text nobody was asked about) are in the package only
        # as the stop's context strings: match the reaching words that found no ElevenLabs word there.
        version = next((v for v in stop["versions"] if v["source"] == "elevenlabs"), None)
        if version:
            before = [fold(w) for w in version["before"] if fold(w)]
            after = [fold(w) for w in version["after"] if fold(w)]
            j = len(before) - 1
            for i in range(first - 1, -1, -1):
                if not folded[i]:
                    continue
                if j < 0 or before[j] != folded[i]:
                    break
                if "el" not in out.get(i, {}):
                    out.setdefault(i, {})["el"] = {"key": ("el-context", serial, i), "text": settled[i], "stop": None}
                j -= 1
            j = 0
            for i in range(last + 1, len(settled)):
                if not folded[i]:
                    continue
                if j >= len(after) or after[j] != folded[i]:
                    break
                if "el" not in out.get(i, {}):
                    out.setdefault(i, {})["el"] = {"key": ("el-context", serial, i), "text": settled[i], "stop": None}
                j += 1
        return out


    def main():
        by_lecture, packages = load()
        records = []
        tally = defaultdict(Counter)
        for lecture, lrows in sorted(by_lecture.items()):
            package = packages[lecture]
            streams = Streams(package)
            stops = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}
            claims = defaultdict(set)     # instance key -> stops that settle it
            per_stop = {}
            for r in lrows:
                if not r["settled"]:
                    continue
                words = [w for w in r["settled"].split() if fold(w)]
                found = own_matches(words, stops[r["stop"]], streams, r["stop"])
                reached = reach(words, found, stops[r["stop"]], streams, r["stop"])
                per_stop[r["stop"]] = (words, found, reached)
                for f in found:
                    if f and f[0] in ("el", "pub"):
                        claims[f if f[0] == "el" else ("pub", f[1])].add(r["stop"])
                for i, hit in reached.items():
                    for w in hit.values():
                        claims[w["key"]].add(r["stop"])
            for r in lrows:
                if r["stop"] not in per_stop:
                    continue
                words, found, reached = per_stop[r["stop"]]
                unmatched = [i for i, f in enumerate(found) if f is None and i not in reached]
                owned = [i for i, f in enumerate(found) if f]
                edge = [i for i in unmatched if not owned or i < owned[0] or i > owned[-1]]
                if not reached and r["answer"] != "typed-fix":
                    continue
                twice, kept = [], []
                for i, hit in sorted(reached.items()):
                    others = set()
                    for w in hit.values():
                        others |= claims[w["key"]] - {r["stop"]}
                    (twice if others else kept).append((i, hit, sorted(others)))
                drop = {i for i, _, _ in twice}
                fair_ref = [w for i, w in enumerate(words) if i not in drop]
                record = {"lecture": lecture, "stop": r["stop"], "language": r["counted_as"],
                          "counts_in": r["counts_in"], "answer": r["answer"], "kind": r["kind"],
                          "settled": r["settled"], "own": sum(1 for f in found if f),
                          "reached": len(reached), "unmatched": len(unmatched), "edge_unmatched": [words[i] for i in edge],
                          "twice": [(words[i], o) for i, _, o in twice],
                          "kept": [(words[i], sorted(hit)) for i, hit, _ in kept],
                          "reached_owners": sorted({(w["stop"] or "none") for hit in reached.values() for w in hit.values()}),
                          "words_twice": len(tokens([words[i] for i in drop])[0]) if drop else 0}
                for source, short, field in (("elevenlabs", "el", "el_errors"), ("published", "pub", "pub_errors")):
                    version = next((v for v in stops[r["stop"]]["versions"] if v["source"] == source), None)
                    if version is None or r[field] is None:
                        record[short] = None
                        continue
                    own_text = [w["text"] for w in version["words"]]
                    before = [hit[short]["text"] for i, hit, _ in kept if short in hit and i < min(
                        (k for k, f in enumerate(found) if f), default=0)]
                    after = [hit[short]["text"] for i, hit, _ in kept if short in hit and i > max(
                        (k for k, f in enumerate(found) if f), default=0)]
                    fair = version_errors(fair_ref, before + own_text + after) if fair_ref else (
                        len(tokens(own_text)[0]))
                    # the same, with only the words settled twice taken out (nothing added)
                    fair_twice = version_errors(fair_ref, own_text) if fair_ref else len(tokens(own_text)[0])
                    record[short] = {"import": r[field], "fair": fair, "excess": r[field] - fair,
                                     "from_twice": r[field] - fair_twice,
                                     "from_outside": fair_twice - fair}
                records.append(record)
                if r["counts_in"] != "lecturer":
                    continue
                t = tally[r["counted_as"]]
                t["typed_fix_stops"] += r["answer"] == "typed-fix"
                t["reaching_stops"] += bool(reached)
                t["reaching_words"] += len(reached)
                t["reached_into_settled_stop_twice"] += len(twice)
                t["reached_into_no_stop_or_unsettled"] += len(kept)
                t["words_settled_twice_tokens"] += record["words_twice"]
                t["typed_words_not_own_not_reached"] += len(unmatched)
                t["of_which_at_an_edge"] += len(edge)
                t["stops_with_no_own_word"] += not owned
                for short in ("el", "pub"):
                    if record[short]:
                        t[f"{short}_import"] += record[short]["import"]
                        t[f"{short}_fair"] += record[short]["fair"]
                        t[f"{short}_charged_twice"] += record[short]["excess"]
                        t[f"{short}_from_settled_twice"] += record[short]["from_twice"]
                        t[f"{short}_from_written_outside"] += record[short]["from_outside"]
                        t[f"{short}_negative"] += record[short]["excess"] < 0
        print("== behind the figure (counts_in lecturer), by language counted ==")
        for language, t in sorted(tally.items()):
            print(language, dict(t))
        with open(OUT / "e1b_reach.jsonl", "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1c_next_door.py`"

    ```python
    """E1c: words a system wrote in the neighbouring stop, charged as missing in one stop and extra in
    the other.

    Run from the repository root, after e1b_reach.py:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    For every pair of settled stops behind the figure (counts_in `lecturer`), counted in the same
    language, that overlap in time or lie within GAP seconds of each other: each stop's settled text,
    with the words e1b found settled twice taken out, is aligned strictly (`word_errors.align`, the
    scorer's folded tokens, no romanisation forgiven) with each system's own words in that stop. A
    token missing in one stop and extra, for the same system, in the other is a word written next
    door. Each such word costs 2 in the stop-by-stop count (missing here, extra there); scored as one
    stretch it costs 0 when the order agrees and at most 2 when it does not.
    """
    from __future__ import annotations

    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens  # noqa: E402
    from scripts.word_errors import align  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"
    HERE = Path(__file__).parent
    GAP = 0.5


    def main():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        twice = {}
        for line in open(HERE / "e1b_reach.jsonl", encoding="utf-8"):
            r = json.loads(line)
            twice[(r["lecture"], r["stop"])] = Counter(w for w, _ in r["twice"])
        by_lecture = defaultdict(list)
        for r in rows:
            by_lecture[r["lecture"]].append(r)
        tally = defaultdict(Counter)
        cases = []
        for lecture, lrows in sorted(by_lecture.items()):
            version = lrows[0]["package_version"]
            package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
            stops = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}
            chosen = sorted((r for r in lrows if r["settled"] is not None and r["counts_in"] == "lecturer"),
                            key=lambda r: (r["start"], r["end"]))

            def ops(r, source):
                version = next((v for v in stops[r["stop"]]["versions"] if v["source"] == source), None)
                if version is None:
                    return None
                drop = twice.get((lecture, r["stop"]), Counter()).copy()
                words = []
                for w in r["settled"].split():
                    if drop[w] > 0:
                        drop[w] -= 1
                        continue
                    words.append(w)
                ref = tokens(words)[0] if words else []
                hyp = tokens([w["text"] for w in version["words"]])[0]
                steps = align(ref, hyp)
                missing = Counter(ref[i] for kind, i, j in steps if kind == "missing")
                extra = Counter(hyp[j] for kind, i, j in steps if kind == "extra")
                return missing, extra

            for i, a in enumerate(chosen):
                for b in chosen[i + 1:]:
                    if b["start"] >= a["end"] + GAP:
                        break
                    if a["counted_as"] != b["counted_as"]:
                        continue
                    overlap = min(a["end"], b["end"]) - max(a["start"], b["start"])
                    for source, short in (("elevenlabs", "el"), ("published", "pub")):
                        oa, ob = ops(a, source), ops(b, source)
                        if oa is None or ob is None:
                            continue
                        matched = (oa[0] & ob[1]) + (ob[0] & oa[1])
                        n = sum(matched.values())
                        if n:
                            t = tally[a["counted_as"]]
                            t[f"{short}_words_next_door"] += n
                            t[f"{short}_pairs"] += 1
                            t[f"{short}_words_next_door_overlapping"] += n if overlap > 0 else 0
                            cases.append({"lecture": lecture, "a": a["stop"], "b": b["stop"],
                                          "language": a["counted_as"], "system": short,
                                          "words": sorted(matched.elements()), "overlap": round(overlap, 3)})
        for language, t in sorted(tally.items()):
            print(language, dict(t))
        with open(HERE / "e1c_next_door.jsonl", "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1d_split.py`"

    ```python
    """E1d: one difference split over two stops, and how the two answers read it.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    A split pair: two word-disagreement stops of one lecture that overlap in time or lie within GAP
    seconds, where one holds only ElevenLabs words (its published version is empty) and the other only
    published words (its ElevenLabs version is empty), and the two hold the same words after the
    scorer's folding. Typically a word order difference ("ask for anybody" / "ask anybody for"): the
    same word sits in each text at a different place, and each place became a stop.

    How the two answers read it, when both settle text:
    - once: exactly one of the two keeps its words (the word is said once);
    - twice: both keep their words (the word counted as said in both places);
    - never: neither keeps its words (the word counted as said nowhere).
    """
    from __future__ import annotations

    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"
    HERE = Path(__file__).parent
    GAP = 0.5


    def main():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        by_lecture = defaultdict(list)
        for r in rows:
            by_lecture[r["lecture"]].append(r)
        tally = defaultdict(Counter)
        cases = []
        for lecture, lrows in sorted(by_lecture.items()):
            version = lrows[0]["package_version"]
            package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
            stops = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}

            def side(r):
                v = {x["source"]: [w["text"] for w in x["words"]] for x in stops[r["stop"]]["versions"]}
                pub, el = v.get("published"), v.get("elevenlabs")
                if pub is None or el is None or r["kind"] != "word-disagreement":
                    return None
                if el and not pub:
                    return "el", Counter(tokens(el)[0])
                if pub and not el:
                    return "pub", Counter(tokens(pub)[0])
                return None

            chosen = sorted(lrows, key=lambda r: (r["start"], r["end"]))
            for i, a in enumerate(chosen):
                sa = side(a)
                if not sa:
                    continue
                for b in chosen[i + 1:]:
                    if b["start"] >= a["end"] + GAP:
                        break
                    sb = side(b)
                    if not sb or sb[0] == sa[0] or sb[1] != sa[1]:
                        continue
                    language = a["counted_as"] if a["counted_as"] == b["counted_as"] else "cross"
                    t = tally[language]
                    t["split_pairs"] += 1
                    t["words"] += sum(sa[1].values())
                    if a["settled"] is None or b["settled"] is None:
                        t["one_or_both_unsettled"] += 1
                        reading = "unsettled"
                    else:
                        keep_a = bool(a["settled"].strip())
                        keep_b = bool(b["settled"].strip())
                        reading = {2: "twice", 1: "once", 0: "never"}[keep_a + keep_b]
                        t[reading] += 1
                        t[f"words_{reading}"] += sum(sa[1].values())
                        both_figure = a["counts_in"] == b["counts_in"] == "lecturer"
                        t[f"{reading}_behind_figure"] += both_figure
                    cases.append({"lecture": lecture, "a": a["stop"], "b": b["stop"], "language": language,
                                  "words": " ".join(sorted(sa[1].elements())), "reading": reading,
                                  "answers": [a["answer"], b["answer"]], "settled": [a["settled"], b["settled"]],
                                  "by": [a["by_role"], b["by_role"]],
                                  "same_person": a["by_id"] == b["by_id"],
                                  "overlap": round(min(a["end"], b["end"]) - max(a["start"], b["start"]), 3)})
        for language, t in sorted(tally.items()):
            print(language, dict(t))
        same = Counter((c["reading"], c["same_person"]) for c in cases)
        print("reading by whether one person answered both:", dict(same))
        with open(HERE / "e1d_split.jsonl", "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1d_split_shared.py`"

    ```python
    """E1d: one difference split over two stops, and how the two answers read it.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    A split pair: two word-disagreement stops of one lecture that overlap in time or lie within GAP
    seconds, where one holds only ElevenLabs words (its published version is empty) and the other only
    published words (its ElevenLabs version is empty), and the two hold the same words after the
    scorer's folding. Typically a word order difference ("ask for anybody" / "ask anybody for"): the
    same word sits in each text at a different place, and each place became a stop.

    How the two answers read it, when both settle text:
    - once: exactly one of the two keeps its words (the word is said once);
    - twice: both keep their words (the word counted as said in both places);
    - never: neither keeps its words (the word counted as said nowhere).
    """
    from __future__ import annotations

    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"
    HERE = Path(__file__).parent
    GAP = 0.5


    def main():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        by_lecture = defaultdict(list)
        for r in rows:
            by_lecture[r["lecture"]].append(r)
        tally = defaultdict(Counter)
        cases = []
        for lecture, lrows in sorted(by_lecture.items()):
            version = lrows[0]["package_version"]
            package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
            stops = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}

            def side(r):
                v = {x["source"]: [w["text"] for w in x["words"]] for x in stops[r["stop"]]["versions"]}
                pub, el = v.get("published"), v.get("elevenlabs")
                if pub is None or el is None or r["kind"] != "word-disagreement":
                    return None
                if el and not pub:
                    return "el", Counter(tokens(el)[0])
                if pub and not el:
                    return "pub", Counter(tokens(pub)[0])
                return None

            chosen = sorted(lrows, key=lambda r: (r["start"], r["end"]))
            for i, a in enumerate(chosen):
                sa = side(a)
                if not sa:
                    continue
                for b in chosen[i + 1:]:
                    if b["start"] >= a["end"] + GAP:
                        break
                    sb = side(b)
                    if not sb or sb[0] == sa[0] or not (sb[1] & sa[1]):
                        continue
                    language = a["counted_as"] if a["counted_as"] == b["counted_as"] else "cross"
                    t = tally[language]
                    t["split_pairs"] += 1
                    t["words"] += sum((sa[1] & sb[1]).values())
                    if a["settled"] is None or b["settled"] is None:
                        t["one_or_both_unsettled"] += 1
                        reading = "unsettled"
                    else:
                        keep_a = bool(Counter(tokens(a["settled"].split())[0] if a["settled"] else []) & sa[1] & sb[1])
                        keep_b = bool(Counter(tokens(b["settled"].split())[0] if b["settled"] else []) & sa[1] & sb[1])
                        reading = {2: "twice", 1: "once", 0: "never"}[keep_a + keep_b]
                        t[reading] += 1
                        t[f"words_{reading}"] += sum((sa[1] & sb[1]).values())
                        both_figure = a["counts_in"] == b["counts_in"] == "lecturer"
                        t[f"{reading}_behind_figure"] += both_figure
                    cases.append({"lecture": lecture, "a": a["stop"], "b": b["stop"], "language": language,
                                  "words": " ".join(sorted((sa[1] & sb[1]).elements())), "a_words": " ".join(sorted(sa[1].elements())), "b_words": " ".join(sorted(sb[1].elements())), "reading": reading,
                                  "answers": [a["answer"], b["answer"]], "settled": [a["settled"], b["settled"]],
                                  "by": [a["by_role"], b["by_role"]],
                                  "same_person": a["by_id"] == b["by_id"],
                                  "overlap": round(min(a["end"], b["end"]) - max(a["start"], b["start"]), 3)})
        for language, t in sorted(tally.items()):
            print(language, dict(t))
        same = Counter((c["reading"], c["same_person"]) for c in cases)
        print("reading by whether one person answered both:", dict(same))
        with open(HERE / "e1d_split_shared.jsonl", "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1e_cross_copy.py`"

    ```python
    """E1e: one spoken word kept twice because each text's copy of it sits in a different stop.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    For every pair of settled stops of one lecture that overlap in time or lie within GAP seconds of
    each other, each settled word is first matched to the stop's own words (as in e1b: ElevenLabs words
    first, then published words), which gives it a text (`el` or `pub`) and that text's time for it. A
    candidate is a folded word kept by both stops where one stop's copy is ElevenLabs's and the other's
    is the published text's, and the two copies' times are within TOLERANCE seconds. Words settled
    twice by reaching (e1b) are a different route and are not counted here.

    The candidates include a speaker's real repetitions ("that, that"), so this is read before it is
    believed: see the write-up for the reading.
    """
    from __future__ import annotations

    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    HERE = Path(__file__).parent
    sys.path.insert(0, str(HERE))
    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from e1b_reach import Streams, fold, load, own_matches  # noqa: E402

    GAP = 0.5
    TOLERANCE = 1.0


    def copies(r, stop, streams):
        words = [w for w in r["settled"].split() if fold(w)]
        found = own_matches(words, stop, streams, r["stop"])
        out = []
        for w, f in zip(words, found):
            if not f:
                continue
            if f[0] == "el":
                out.append((fold(w), "el", f[1]))
            elif f[0] == "pub" and f[1] is not None:
                out.append((fold(w), "pub", streams.pub[f[1]]["start"]))
        return out


    def main():
        by_lecture, packages = load()
        tally = defaultdict(Counter)
        cases = []
        for lecture, lrows in sorted(by_lecture.items()):
            package = packages[lecture]
            streams = Streams(package)
            stops = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}
            chosen = sorted((r for r in lrows if r["settled"]), key=lambda r: (r["start"], r["end"]))
            cache = {r["stop"]: copies(r, stops[r["stop"]], streams) for r in chosen}
            for i, a in enumerate(chosen):
                for b in chosen[i + 1:]:
                    if b["start"] >= a["end"] + GAP:
                        break
                    ca, cb = cache[a["stop"]], cache[b["stop"]]
                    used_b = set()
                    shared = []
                    for wa, sa, ta in ca:
                        if ta is None:
                            continue
                        for k, (wb, sb, tb) in enumerate(cb):
                            if k in used_b or tb is None or wb != wa or sb == sa:
                                continue
                            if abs(ta - tb) <= TOLERANCE:
                                used_b.add(k)
                                shared.append((wa, sa, ta, sb, tb))
                                break
                    if not shared:
                        continue
                    language = a["counted_as"] if a["counted_as"] == b["counted_as"] else "cross"
                    figure = a["counts_in"] == b["counts_in"] == "lecturer"
                    t = tally[language]
                    t["pairs"] += 1
                    t["words"] += sum(len(w.split()) for w, *_ in shared)
                    t["pairs_behind_figure"] += figure
                    t["words_behind_figure"] += sum(len(w.split()) for w, *_ in shared) if figure else 0
                    overlap = min(a["end"], b["end"]) - max(a["start"], b["start"])
                    cases.append({"lecture": lecture, "a": a["stop"], "b": b["stop"], "language": language,
                                  "figure": figure, "overlap": round(overlap, 3),
                                  "shared": [[w, sa, round(ta, 3), sb, round(tb, 3)] for w, sa, ta, sb, tb in shared],
                                  "settled": [a["settled"], b["settled"]], "answers": [a["answer"], b["answer"]]})
        for language, t in sorted(tally.items()):
            print(language, dict(t))
        with open(HERE / "e1e_cross_copy.jsonl", "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")


    if __name__ == "__main__":
        main()
    ```

??? note "`e1f_consolidate.py`"

    ```python
    """E1f: words settled twice outside the reach route, from cases read and confirmed by hand, and what
    each system is charged for them.

    Run from the repository root, after e1b..e1e:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    READ lists the pairs read in the packages and judged to settle one spoken word twice (or, for
    "two readings", one moment two ways), with the words concerned. For each, per system, the import's
    errors for the two stops (`version_errors`) are compared with the same after taking the words out of
    the first stop, and after taking them out of the second. The fair count is one of the two, and
    which one is a rule nobody has decided, so both are reported: the smaller and larger reduction.
    """
    from __future__ import annotations

    import json
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens, version_errors  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"

    # (lecture prefix, stop a, stop b, words settled twice (folded), route, read as)
    READ = [
        ("arrival-class", "0255", "0256", ["darkness"], "copy", "two readings"),          # X01
        ("arrival-class", "0538", "0539", ["it"], "copy", "two readings"),                # X02
        ("bg-3-37", "0076", "0077", ["of"], "span edge", "same twice"),                   # X03
        ("bg-3-37", "0126", "0127", ["oh"], "span edge", "same twice"),                   # X04
        ("bg-3-37", "0414", "0415", ["only"], "order split", "two readings"),             # X05
        ("bg-3-37", "0417", "0418", ["krishna"], "span edge", "same twice"),              # X06
        ("bg-3-37", "0507", "0510", ["and"], "span edge", "same twice"),                  # X07
        ("bg-3-37", "0538", "0539", ["you"], "span edge", "same twice"),                  # X08
        ("cc-adi-lila-3-19", "0302", "0303", ["initiated"], "order split", "two readings"),  # X10
        ("cc-adi-lila-3-19", "0638", "0639", ["correct"], "order split", "two readings"),    # X11
        ("cc-adi-lila-4-231", "0433", "0434", ["here"], "span edge", "same twice"),       # X12
        ("cc-adi-lila-4-256", "0149", "0150", ["mad"], "span edge", "same twice"),        # X14
        ("cc-adi-lila-4-256", "0257", "0258", ["radharani"], "span edge", "same twice"),  # X15
        ("cc-adi-lila-4-256", "0469", "0470", ["now"], "span edge", "same twice"),        # X16
        ("cc-adi-lila-4-256", "0620", "0621", ["debt"], "span edge", "same twice"),       # X17
        ("cc-adi-lila-7-108", "0273", "0274", ["imperfect", "it s"], "copy", "same twice"),  # X18
        ("cc-adi-lila-7-114", "0004", "0005", ["lord", "sri", "krishna"], "order split", "two readings"),  # X19
        ("cc-adi-lila-9-46", "0109", "0110", ["who"], "span edge", "same twice"),         # X20
        ("cc-adi-lila-9-46", "0128", "0129", ["whole", "body"], "copy", "same twice"),    # X21
        ("cc-adi-lila-9-46", "0209", "0210", ["this"], "order split", "two readings"),    # X22
        ("cc-adi-lila-9-46", "0923", "0266", ["available"], "copy", "same twice"),        # X24
        ("cc-adi-lila-9-46", "0281", "0282", ["one"], "span edge", "same twice"),         # X25
        ("cc-adi-lila-9-46", "0584", "0585", ["you"], "span edge", "same twice"),         # X29
        ("evening-darshan-about", "0073", "0074", ["still"], "order split", "two readings"),  # X30
        ("evening-darshan-about", "0397", "0398", ["so"], "span edge", "same twice"),     # X32 / R06
        ("evening-darshan-about", "0451", "0452", ["you"], "span edge", "same twice"),    # X33
        ("evening-darshan-about", "0551", "0552", ["this", "evening", "time"], "copy", "same twice"),  # X34
        ("evening-darshan-about", "0678", "0679", ["manage"], "span edge", "same twice"),  # X36
        ("arrival-class", "0287", "0288", ["is"], "order split", "two readings"),         # e1d
        ("arrival-class", "0311", "0312", ["are"], "order split", "two readings"),        # e1d
        ("evening-darshan-about", "0138", "0139", ["you"], "order split", "same twice"),  # e1d / R10
        ("arrival-class", "0752", "0757", ["cannot", "hear", "understand"], "copy", "same twice"),  # e1d, a reach missed by e1b
        ("cc-adi-lila-7-114", "0215", "0216", ["sarva"], "order split", "two readings"),  # R20
        ("cc-adi-lila-7-108", "0175", "0176", ["gauna", "vrtti"], "copy", "same twice"),  # R23
    ]


    def without(settled: str, drop: list[str]) -> list[str]:
        """The settled words with the first occurrence of each dropped folded token removed."""
        words = settled.split()
        left = Counter(drop)
        out = []
        for w in words:
            toks = tokens([w])[0]
            if toks and all(left[t] > 0 for t in toks):
                for t in toks:
                    left[t] -= 1
                continue
            out.append(w)
        return out


    def main():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        find = {(r["lecture"], r["stop"]): r for r in rows}
        lectures = sorted({r["lecture"] for r in rows})
        packages = {}
        tally = defaultdict(Counter)
        for prefix, a, b, drop, route, reading in READ:
            lecture = next(l for l in lectures if l.startswith(prefix))
            if lecture not in packages:
                version = find[(lecture, a)]["package_version"]
                package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
                packages[lecture] = {s["id"].rsplit("#", 1)[1]: s for s in package["stops"]}
            ra, rb = find[(lecture, a)], find[(lecture, b)]
            language = ra["counted_as"] if ra["counted_as"] == rb["counted_as"] else "cross"
            t = tally[language]
            t["pairs"] += 1
            t[f"route {route}"] += 1
            t[f"read as {reading}"] += 1
            t["words settled twice"] += len(drop)
            t["both behind figure"] += ra["counts_in"] == rb["counts_in"] == "lecturer"
            for source, short, field in (("elevenlabs", "el", "el_errors"), ("published", "pub", "pub_errors")):
                now, if_a, if_b = 0, 0, 0
                for r, other_dropped in ((ra, "a"), (rb, "b")):
                    stop = packages[lecture][r["stop"]]
                    version = next((v for v in stop["versions"] if v["source"] == source), None)
                    if version is None or r[field] is None:
                        continue
                    written = [w["text"] for w in version["words"]]
                    full = r["settled"].split() if r["settled"] else []
                    cut = without(r["settled"], drop) if r["settled"] else []
                    e_full = r[field]
                    e_cut = version_errors(cut, written) if cut else len(tokens(written)[0])
                    now += e_full
                    if_a += e_cut if other_dropped == "a" else e_full
                    if_b += e_cut if other_dropped == "b" else e_full
                t[f"{short} now"] += now
                t[f"{short} saving, kept in the second stop"] += now - if_a
                t[f"{short} saving, kept in the first stop"] += now - if_b
                t[f"{short} saving, best of the two per pair"] += max(now - if_a, now - if_b)
                if route == "span edge":
                    t[f"{short} span-edge saving, kept in the single-version stop"] += (
                        now - (if_b if packages[lecture][a]["kind"] == "single-version" else if_a))
        for language, t in sorted(tally.items()):
            print(language, dict(t))


    if __name__ == "__main__":
        main()
    ```

??? note "`e1g_samples.py`"

    ```python
    """E1g: the reading lists - two random samples of overlapping pairs, and the cross-copy cases.

    Run from the repository root, after e1_overlaps.py and e1e_cross_copy.py:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [R|S|X]

    R: seed 20261208, 16 English, 4 two-language, 4 Sanskrit and 1 Bengali pair from e1_pairs.jsonl,
       numbered R01-R25 (reading_sample.txt).
    S: seed 42, 20 English pairs not in R, numbered S01-S20 (reading_sample2.txt).
    X: every row of e1e_cross_copy.jsonl in file order, numbered X01-X36 (cross_copy_read.txt).
    Each case is printed with show.py: both stops, their versions, answers and settled text.
    This is the code the session ran inline, gathered into one file; the samples are drawn the same way.
    """
    import json
    import random
    import re
    import subprocess
    import sys
    from pathlib import Path

    HERE = Path(__file__).parent
    SHOW = str(HERE / "show.py")
    P = [json.loads(l) for l in open(HERE / "e1_pairs.jsonl", encoding="utf-8")]


    def show(lecture, a, b, compact=False):
        out = subprocess.run([sys.executable, SHOW, lecture, a, b], capture_output=True, text=True,
                             encoding="utf-8").stdout
        if compact:
            out = re.sub(r" differs=\[[^\]]*\]", "", out)
            out = re.sub(r" trial=\w+", "", out)
        print(out)


    def first_sample():
        random.seed(20261208)
        pick = []
        for lang, n in (("english", 16), ("cross", 4), ("sanskrit", 4), ("bengali", 1)):
            pool = [p for p in P if p["language"] == lang]
            pick += [(lang, p) for p in random.sample(pool, min(n, len(pool)))]
        return pick


    which = sys.argv[1] if len(sys.argv) > 1 else "R"
    if which == "R":
        for k, (lang, p) in enumerate(first_sample(), 1):
            print("=" * 90)
            print(f"R{k:02d}", lang, p["pair"], p["lecture"][:45], "overlap", p["overlap"], "auto:", p["how"])
            show(p["lecture"], p["a"], p["b"])
    elif which == "S":
        seen = {(p["lecture"], p["a"], p["b"]) for _, p in first_sample()}
        random.seed(42)
        pool = [p for p in P if p["language"] == "english" and (p["lecture"], p["a"], p["b"]) not in seen]
        for k, p in enumerate(random.sample(pool, 20), 1):
            print("=" * 80)
            print(f"S{k:02d}", p["lecture"][:40], "overlap", p["overlap"])
            show(p["lecture"], p["a"], p["b"], compact=True)
    elif which == "X":
        C = [json.loads(l) for l in open(HERE / "e1e_cross_copy.jsonl", encoding="utf-8")]
        for k, c in enumerate(C, 1):
            print("=" * 80)
            print(f"X{k:02d}", c["language"], c["lecture"][:40], "shared", c["shared"])
            show(c["lecture"], c["a"], c["b"], compact=True)
    ```

??? note "`e2_unasked.py`"

    ```python
    """E2: the transcript words no stop asks about, per lecture and language.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Reads the package version each lecture's stops.jsonl rows name, and lectures.jsonl. For every
    transcript word whose `stop` is null: its source, whether it is timed, whether its start lies in a
    trustworthy span (start <= t < end, the import's rule), its language. Runs: consecutive transcript
    words (in transcript order) with no stop. Then the count `eval_tables.unasked_words` makes (the
    scorer's tokens of published, timed, in-span, stop-less words) is rebuilt and compared with
    lectures.jsonl's `words_unasked`, and the difference between "transcript words with no stop" and
    that count is taken apart term by term.
    """
    from __future__ import annotations

    import json
    import statistics
    import sys
    from collections import Counter, defaultdict
    from pathlib import Path

    REPO = Path.cwd()
    sys.path.insert(0, str(REPO))
    from scripts.review_import import tokens  # noqa: E402

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    TABLES = REPO / "data/reference/review/eval" / EXPORT
    PACKAGES = REPO / "data/reference/review/packages"


    def main():
        rows = [json.loads(line) for line in open(TABLES / "stops.jsonl", encoding="utf-8")]
        lectures = [json.loads(line) for line in open(TABLES / "lectures.jsonl", encoding="utf-8")]
        table = {(l["lecture"], l["language"]): l["words_unasked"] for l in lectures}
        versions = {r["lecture"]: r["package_version"] for r in rows}
        out = {}
        for lecture, version in sorted(versions.items()):
            package = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
            spans = package["trustworthy_spans"]
            words = package["transcript"]["words"]
            inspan = lambda w: w["start"] is not None and any(s["start"] <= w["start"] < s["end"] for s in spans)
            c = Counter()
            by_lang = defaultdict(Counter)
            for w in words:
                if w["stop"] is not None:
                    c["in a stop"] += 1
                    continue
                c["no stop"] += 1
                key = (w["source"], "timed" if w["start"] is not None else "untimed",
                       "in span" if inspan(w) else "outside spans")
                c[key] += 1
                lang = w["language"]
                b = by_lang[lang]
                b["words"] += 1
                b[w["source"]] += 1
                if w["source"] == "published" and w["start"] is not None and inspan(w):
                    b["counted words"] += 1
                    n = len(tokens([w["text"]])[0])
                    b["counted tokens"] += n
                    if n != 1:
                        b[f"words that make {n} tokens"] += 1
            # runs of stop-less words in transcript order
            runs, current = [], []
            for w in words:
                if w["stop"] is None:
                    current.append(w)
                elif current:
                    runs.append(current)
                    current = []
            if current:
                runs.append(current)
            lengths = [len(r) for r in runs]
            durations = []
            for r in runs:
                timed = [w for w in r if w["start"] is not None]
                if timed:
                    durations.append(round(timed[-1]["end"] - timed[0]["start"], 2))
            length_hist = Counter("1" if n == 1 else "2" if n == 2 else "3-5" if n <= 5 else "6-10" if n <= 10
                                  else "11-30" if n <= 30 else ">30" for n in lengths)
            words_in = Counter("1" if n == 1 else "2" if n == 2 else "3-5" if n <= 5 else "6-10" if n <= 10
                               else "11-30" if n <= 30 else ">30" for r in runs for n in [len(r)] for _ in r)
            compare = {lang: {"rebuilt": b["counted tokens"], "table": table.get((lecture, lang))}
                       for lang, b in by_lang.items()}
            out[lecture] = {
                "version": version, "transcript words": len(words), "counts": {str(k): v for k, v in c.items()},
                "by language": {k: dict(v) for k, v in by_lang.items()}, "compare": compare,
                "runs": len(runs), "run length median": statistics.median(lengths) if lengths else None,
                "run length max": max(lengths) if lengths else None,
                "runs by length": dict(length_hist), "words by run length": dict(words_in),
                "longest run seconds": max(durations) if durations else None,
                "longest runs": sorted(((len(r), r[0]["start"] if r[0]["start"] is not None else -1, " ".join(w["text"] for w in r)[:120]) for r in runs),
                                       reverse=True)[:3],
            }
        print(json.dumps(out, ensure_ascii=False, indent=1))


    if __name__ == "__main__":
        main()
    ```

??? note "`e2b_sample.py`"

    ```python
    """E2b: what an unasked published word looks like beside ElevenLabs's own words.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file>

    Seeded sample (7) of 40 published, timed words that no stop holds, in the ten lectures of export
    2026-12-07T161906Z. Beside each, the ElevenLabs words (from the hosted ElevenLabs file the package
    names as an input) whose middles lie within 0.6 s of the published word's middle. Read only.
    """
    import json, random
    from pathlib import Path

    rows = [json.loads(l) for l in open("data/reference/review/eval/2026-12-07T161906Z/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}
    cands = []
    for lec, v in sorted(versions.items()):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{v}.json").read_text(encoding="utf-8"))
        path = next(i["path"] for i in p["producer"]["inputs"] if i["role"] == "elevenlabs")
        el = json.loads(Path(path).read_text(encoding="utf-8"))["words"]
        W = [w for w in p["transcript"]["words"] if w["source"] == "published"]
        for i, w in enumerate(W):
            if w.get("stop") is None and w.get("start") is not None:
                cands.append((lec, i, w, el, W))
    random.Random(7).shuffle(cands)
    for lec, i, w, el, W in cands[:40]:
        mid = (w["start"] + w["end"]) / 2
        near = [e["w"] for e in el if e.get("s") is not None and abs((e["s"] + e["e"]) / 2 - mid) <= 0.6]
        ctx = " ".join(x["text"] for x in W[max(0, i - 3):i])
        nxt = " ".join(x["text"] for x in W[i + 1:i + 4])
        print(f"{lec[:22]:22} {w['start']:8.2f} [{w['language'][:2]}] {ctx} >>{w['text']}<< {nxt}  | EL: {' '.join(near)}")
    ```

??? note "`e2c_share.py`"

    ```python
    """E2c: the share of each language's published transcript words that no stop asks about.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Over the ten packages the export uses: published transcript words by language, how many belong
    to no stop, and (for those in a stop) the kind of stop. Read only.
    """
    import json, sys
    from collections import Counter, defaultdict
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}
    c = defaultdict(Counter)
    for lec, ver in sorted(versions.items()):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{ver}.json").read_text(encoding="utf-8"))
        kind = {s["id"]: s["kind"] for s in p["stops"]}
        for w in p["transcript"]["words"]:
            if w["source"] != "published":
                continue
            k = c[w["language"]]
            k["published words"] += 1
            k[kind[w["stop"]] if w["stop"] else "no stop"] += 1
    for lang, k in sorted(c.items()):
        n = k["published words"]
        print(f"{lang:9} {n:6,} published words: " + ", ".join(f"{key} {v:,} ({100 * v / n:.1f}%)"
              for key, v in k.most_common() if key != "published words"))
    ```

??? note "`e3_context.py`"

    ```python
    """E3: does every stop carry context words before and after, by package version?

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    For every package file under data/reference/review/packages (all lectures, all versions), and
    every version of every stop: whether `words`, `before` and `after` are empty, and how many context
    words there are (the builder's CONTEXT_WORDS is 6). Packages that the export's stops.jsonl names are
    marked "in use". Read only.
    """
    import json, sys
    from collections import Counter, defaultdict
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    in_use = {(r["lecture"], r["package_version"]) for r in rows}

    by_version = defaultdict(Counter)   # package version -> counts
    by_kind = defaultdict(Counter)      # (package version, kind, source) -> counts
    files = []
    for path in sorted(Path("data/reference/review/packages").glob("*/v*.json")):
        p = json.loads(path.read_text(encoding="utf-8"))
        lec, ver = path.parent.name, p["package"]["version"]
        use = (lec, ver) in in_use
        c = Counter()
        for s in p["stops"]:
            for v in s["versions"]:
                key = (ver, s["kind"], v["source"])
                k = by_kind[key]
                for counter in (k, c, by_version[ver]):
                    counter["versions"] += 1
                    counter["no words"] += not v["words"]
                    counter["before empty"] += not v["before"]
                    counter["after empty"] += not v["after"]
                    counter["both empty"] += not v["before"] and not v["after"]
                    counter["before short (<6)"] += len(v["before"]) < 6
                    counter["after short (<6)"] += len(v["after"]) < 6
            c["stops"] += 1
            c["stops missing a version"] += len(s["versions"]) < 2
        files.append((lec, ver, use, len(p["stops"]), c))

    cols = ["versions", "no words", "before empty", "after empty", "both empty", "before short (<6)", "after short (<6)"]
    print("Per package file")
    print("lecture | v | in use | stops | " + " | ".join(cols))
    for lec, ver, use, n, c in files:
        print(f"{lec[:40]} | {ver} | {'yes' if use else ''} | {n} | " + " | ".join(str(c[k]) for k in cols))
    print("\nBy package version")
    for ver, c in sorted(by_version.items()):
        print(f"v{ver}: " + ", ".join(f"{k} {c[k]}" for k in cols))
    print("\nBy package version, stop kind and source")
    for (ver, kind, src), c in sorted(by_kind.items()):
        print(f"v{ver} {kind:18} {src:10}: " + ", ".join(f"{k} {c[k]}" for k in cols))
    ```

??? note "`e3b_why.py`"

    ```python
    """E3b: why a stop's context is empty, by the package's agreement mode.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Mode: "every agreed piece" when producer.notes says "one for every agreed piece", else "sample".
    For each published version with an empty `before` (or `after`): the published word just before
    its first word (just after its last) in the package transcript, and the kind of the stop that word
    belongs to. Empty context is put down to: lecture start/end (no published word there), the
    neighbour being a word-disagreement or verse-check word (the contract's cut, line 81), or other.
    ElevenLabs versions are classified by the clip only: whether a disagreement or verse stop lies
    within 1 s on that side. Read only.
    """
    import json, sys
    from collections import Counter, defaultdict
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    in_use = {(r["lecture"], r["package_version"]) for r in rows}
    BLOCKING = {"word-disagreement", "verse-check"}

    modes = defaultdict(Counter)
    why = defaultdict(Counter)
    other = []
    for path in sorted(Path("data/reference/review/packages").glob("*/v*.json")):
        p = json.loads(path.read_text(encoding="utf-8"))
        lec, ver = path.parent.name, p["package"]["version"]
        mode = "every agreed piece" if "one for every agreed piece" in p["producer"]["notes"] else "sample"
        kinds = {s["id"]: s["kind"] for s in p["stops"]}
        pub = [w for w in p["transcript"]["words"] if w["source"] == "published"]
        pos = {}
        for i, w in enumerate(pub):
            if w["stop"] and w["stop"] not in pos:
                pos[w["stop"]] = [i, i]
            if w["stop"]:
                pos[w["stop"]][1] = i
        blocks = sorted((s["start"], s["end"]) for s in p["stops"] if s["kind"] in BLOCKING)
        modes[mode]["files"] += 1
        modes[mode]["in use"] += (lec, ver) in in_use
        for s in p["stops"]:
            for v in s["versions"]:
                for side in ("before", "after"):
                    if v[side]:
                        continue
                    key = (mode, s["kind"], v["source"], side)
                    if v["source"] == "published" and s["id"] in pos:
                        i = pos[s["id"]][0] - 1 if side == "before" else pos[s["id"]][1] + 1
                        if i < 0 or i >= len(pub):
                            why[key]["lecture start/end (no published word)"] += 1
                        elif kinds.get(pub[i]["stop"]) in BLOCKING:
                            why[key]["next word is a disagreement/verse word"] += 1
                        else:
                            why[key]["other"] += 1
                            other.append((lec[:30], s["id"][-5:], side, pub[i]["text"], kinds.get(pub[i]["stop"])))
                    else:
                        t = s["start"] if side == "before" else s["end"]
                        near = any((e <= t + 0.01 and e >= t - 1.0) if side == "before" else (b >= t - 0.01 and b <= t + 1.0)
                                   for b, e in blocks)
                        edge = (t < 2.0) if side == "before" else (t > p["lecture"]["duration_seconds"] - 2.0)
                        why[key]["lecture start/end" if edge else ("disagreement/verse stop within 1 s" if near else "other")] += 1
    for mode, c in modes.items():
        print(mode, dict(c))
    for key in sorted(why):
        print(" | ".join(map(str, key)), dict(why[key]))
    print("\nPublished 'other' cases:", len(other))
    for o in other[:25]:
        print("  ", o)
    ```

??? note "`e3c_el_exact.py`"

    ```python
    """E3c: the ElevenLabs side of E3b, exactly, by word position instead of a time window.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file>

    Rebuilds ElevenLabs's word stream as review_package.lecture_words does (the hosted file the package
    names, words with a start, sorted by start), after checking the file's SHA-256 against the one the
    package recorded. Each stop's ElevenLabs version is located in that stream by its words' text and
    times. For every ElevenLabs version with an empty `before` (`after`): is the word just before its
    first (after its last) at the stream's edge, a word of a word-disagreement or verse-check stop's
    ElevenLabs version, or something else? Every-agreed-piece packages only. Read only.
    """
    import hashlib, json
    from collections import Counter, defaultdict
    from pathlib import Path

    BLOCKING = {"word-disagreement", "verse-check"}
    why = defaultdict(Counter)
    other = []
    for path in sorted(Path("data/reference/review/packages").glob("*/v*.json")):
        p = json.loads(path.read_text(encoding="utf-8"))
        if "one for every agreed piece" not in p["producer"]["notes"]:
            continue
        inp = next(i for i in p["producer"]["inputs"] if i["role"] == "elevenlabs")
        raw = Path(inp["path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != inp["sha256"]:
            why["(file changed since build)"][path.parent.name] += 1
            continue
        heard = sorted((w for w in json.loads(raw)["words"] if w.get("s") is not None), key=lambda w: w["s"])
        index = defaultdict(list)
        for j, w in enumerate(heard):
            index[(w["w"], round(w["s"], 3), round(w["e"], 3))].append(j)
        ranges, kinds = {}, {}
        for s in p["stops"]:
            for v in s["versions"]:
                if v["source"] == "elevenlabs" and v["words"]:
                    w0, w1 = v["words"][0], v["words"][-1]
                    a = index.get((w0["text"], w0["start"], w0["end"]))
                    b = index.get((w1["text"], w1["start"], w1["end"]))
                    if a and b:
                        ranges[s["id"]] = (a[0], b[-1] + 1)
                        kinds[s["id"]] = s["kind"]
        owner = {}
        for sid, (lo, hi) in ranges.items():
            for j in range(lo, hi):
                owner[j] = sid
        for s in p["stops"]:
            if s["kind"] != "agreement-sample":
                continue
            for v in s["versions"]:
                if v["source"] != "elevenlabs" or s["id"] not in ranges:
                    continue
                lo, hi = ranges[s["id"]]
                for side, j in (("before", lo - 1), ("after", hi)):
                    if v[side]:
                        continue
                    if j < 0 or j >= len(heard):
                        why[side]["stream edge"] += 1
                    elif kinds.get(owner.get(j)) in BLOCKING:
                        why[side]["next word is a disagreement/verse word"] += 1
                    else:
                        why[side]["other"] += 1
                        other.append((path.parent.name[:28], s["id"][-5:], side, heard[j]["w"], heard[j]["s"],
                                      kinds.get(owner.get(j))))
            why["located"]["agreement EL versions located"] += 1
    for k, c in why.items():
        print(k, dict(c))
    print("other:", len(other))
    for o in other[:30]:
        print("  ", o)
    ```

??? note "`e3d_in_use.py`"

    ```python
    """E3d: empty context in the ten packages the export uses, by stop kind and language.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]
    """
    import json, sys
    from collections import Counter, defaultdict
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}
    c = defaultdict(Counter)
    for lec, ver in sorted(versions.items()):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{ver}.json").read_text(encoding="utf-8"))
        for s in p["stops"]:
            k = (s["kind"], s["language"])
            c[k]["stops"] += 1
            empties = [(v["source"], side) for v in s["versions"] for side in ("before", "after") if not v[side]]
            c[k]["any side empty"] += bool(empties)
            c[k]["a whole version bare (no before, no after)"] += any(not v["before"] and not v["after"] for v in s["versions"])
            c[k]["published before empty"] += ("published", "before") in empties
            c[k]["published after empty"] += ("published", "after") in empties
            c[k]["no published version"] += not any(v["source"] == "published" for v in s["versions"])
            c[k]["a version with no words"] += any(not v["words"] for v in s["versions"])
    tot = Counter()
    for k in sorted(c):
        print(" / ".join(k), dict(c[k]))
        tot.update(c[k])
    print("ALL", dict(tot))
    ```

??? note "`e4b_page_size.py`"

    ```python
    """E4b: how much a whole-lecture page would hold, per lecture in use.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    Per package the export uses: minutes, transcript words (all sources), stops, and the stops a
    minute. Read only.
    """
    import json, sys
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}
    total = [0, 0, 0]
    for lec, ver in sorted(versions.items(), key=lambda kv: kv[0]):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{ver}.json").read_text(encoding="utf-8"))
        minutes = p["lecture"]["duration_seconds"] / 60
        words, stops = len(p["transcript"]["words"]), len(p["stops"])
        total[0] += minutes; total[1] += words; total[2] += stops
        print(f"{lec[:45]:45} {minutes:5.1f} min  {words:6,} transcript words  {stops:5,} stops  {stops / minutes:4.1f} stops/min")
    print(f"{'all ten':45} {total[0]:5.1f} min  {total[1]:6,} transcript words  {total[2]:5,} stops")
    ```

??? note "`e6_audio.py`"

    ```python
    """E6: where each in-use package's whole-lecture audio is on disk, its format and size.

    Run from the repository root:
        PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe <this file> [export folder]

    For each of the export's ten packages: the listening copy as the package names it
    (audio.listening_copy.object, sha256, seconds), looked up under review-assistance/data/media/
    (the app's local MEDIA_DIR default, src/server/config.ts line 70); and the original the package was
    built from (data/lectures/<slug>/audio.mp3, the builder's `folder / "audio.mp3"`). For each file
    found: size, SHA-256 against the package, and ffprobe's codec, bit rate, sample rate, channels and
    duration. Locates and measures only; serves nothing.
    """
    import hashlib, json, subprocess, sys
    from pathlib import Path

    EXPORT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-07T161906Z"
    MEDIA = Path("../review-assistance/data/media")
    rows = [json.loads(l) for l in open(f"data/reference/review/eval/{EXPORT}/stops.jsonl", encoding="utf-8")]
    versions = {r["lecture"]: r["package_version"] for r in rows}


    def probe(path: Path) -> str:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                              "format=duration,bit_rate:stream=codec_name,sample_rate,channels",
                              "-of", "json", str(path)], capture_output=True, text=True)
        d = json.loads(out.stdout or "{}")
        s = (d.get("streams") or [{}])[0]
        f = d.get("format", {})
        return (f"{s.get('codec_name')} {int(f.get('bit_rate', 0)) // 1000} kb/s {s.get('sample_rate')} Hz "
                f"{s.get('channels')} ch {float(f.get('duration', 0)):.3f} s")


    def sha(path: Path) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()


    for lec, ver in sorted(versions.items()):
        p = json.loads(Path(f"data/reference/review/packages/{lec}/v{ver}.json").read_text(encoding="utf-8"))
        copy, orig = p["audio"]["listening_copy"], p["audio"]["original"]
        print(f"{lec} v{ver}  ({p['lecture']['duration_seconds']} s)")
        if copy:
            path = MEDIA / copy["object"]
            if path.exists():
                ok = "sha OK" if sha(path) == copy["sha256"] else "SHA MISMATCH"
                print(f"  listening copy: {path}  {path.stat().st_size / 1e6:.1f} MB  {ok}  {probe(path)}  (package says {copy['seconds']} s)")
            else:
                print(f"  listening copy: NOT on disk locally ({copy['object']}, {copy['seconds']} s)")
        else:
            print(f"  listening copy: none ({p['audio'].get('listening_copy_missing')})")
        src = Path("data/lectures") / lec / "audio.mp3"
        if src.exists():
            ok = "sha OK" if sha(src) == orig["sha256"] else "SHA MISMATCH"
            print(f"  original: {src}  {src.stat().st_size / 1e6:.1f} MB  {ok}  {probe(src)}")
        else:
            print(f"  original: not at {src}")
    ```
