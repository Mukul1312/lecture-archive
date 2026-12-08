# Handoff — checking the words where both texts agree (2026-10-31)

**For:** a new session that designs how the review checks *agreed* words, meaning places where the
published transcript and ElevenLabs say the same thing. Read this file first, then
[ADR-0017](decisions/0017-accuracy-is-measured-against-what-was-said.md).

**Status:** design not started. Nothing here is built or decided. Every figure was measured on
31 October 2026, with the source given for each, and the two scripts that produced the new ones
are in the appendix.

**Corrections made after writing (31 October 2026):**

- **Melbourne cannot teach which signals predict "both wrong".** §4 and §5B suggest it can. Its
  original subtitles differ from the verified text at only 21 of 6,613 words, and 16 of those are
  one unspoken "do". That leaves at most 21 joint errors to learn from. Melbourne can still check
  whether an estimate lands on the known answer.
- **§1 counts published words only,** and treats the two texts as if they were independent. The
  current view of every word group is kept on a living page:
  `research/docs/transcription/where-every-word-stands.md`. It includes the 1,344 words only
  ElevenLabs heard inside spans, and why agreement between an edited text and ElevenLabs is weak
  evidence. Read it alongside this file.

---

## 0. The question, and Mukul's requirement

The review only sends a person to listen where the published text and ElevenLabs **disagree**.
Where they **agree**, nobody listens, and both can be wrong together. Today a handful of
"agreement samples" are the only check on that.

Mukul, 31 October 2026:

> "It should be a robust mechanism not a random check. Because over archive it will become very
> large."

So the job is to design a mechanism that tells us, with stated confidence, how many errors hide
in agreed text, for every language. If Mukul decides the goal is to correct every lecture rather
than only measure, it must also say where those errors probably are (§6).

## 1. Why this matters more than anything else in the review

ADR-0017 fixes the target: for each language, the AI transcript's word error rate against **what
was said** is at most 5%. An AI's errors in one language add up from three places:

> errors = errors counted at disagreement stops
> \+ errors counted at single-version stops (words only ElevenLabs has)
> \+ (rate at which both texts are wrong together × number of agreed words)

The third term is what this handoff is about, and it covers most of the text. In the five
published review packages, English words inside trustworthy spans split like this:

| Group | English words | Share | How its errors are found today |
|---|---:|---:|---|
| Agreed (no stop) | 12,472 | 83% | **assumed correct** |
| Agreed, inside an agreement sample | 498 | 3% | checked by a reviewer |
| Disagreement stops | 1,953 | 13% | every one checked |
| Published words with no time | 77 | 0.5% | not asked |

So 86% of English words are agreed, and 96% of those (12,472 of 12,970) are never looked at.
How sensitive accuracy is to this, using illustrative numbers: suppose disagreements leave about
262 ElevenLabs errors in 15,000 English words. Then:

| Both texts wrong together at this share of agreed words | English accuracy |
|---:|---:|
| 0% | 98.3% |
| 1% | 97.4% |
| 3% | 95.7% |

**Whether a lecture passes 95% can depend entirely on this term.**

Checking every agreed word is not an option. It would mean reviewing whole transcripts again,
and the review exists to avoid that. When the Melbourne subtitles were checked line by line,
495 of 512 lines were already right, so about 97% of the effort went into confirming correct
text (`review-assistance` `docs/requirements.md`, §1).

## 2. The mechanism as it stands

**The builder** ([`scripts/review_package.py`](../scripts/review_package.py)):

| Rule | Value | Where |
|---|---|---|
| Sample size | 6 consecutive words | `AGREEMENT_WORDS`, line 99 |
| How many | one per 20 word disagreements, at least 3 | `AGREEMENT_EVERY`, `MIN_AGREEMENT`, lines 100–101, used at 805 |
| What qualifies | both sources wrote **exactly** the same text, punctuation and spelling included; all words timed; one language, not `unknown` | `agreement_windows`, line 487 |
| Where | more than 3 s from every other stop, so neither clip plays the other's words | `out_of_earshot`, line 455 (`CONTEXT_SECONDS`, line 84) |
| Choice | random among qualifying windows, with a seed taken from the lecture id | line 807 |

The exact-text and earshot rules exist for one reason. The app shows an agreement sample as a
single text, looking just like a single-version stop. The reviewer must not be able to tell the
two apart ([`contracts/review/README.md`](../contracts/review/README.md), "Keeping the order
blind").

**The reviewer** sees one text and can answer `confirmed` (correct as heard), give a typed fix,
"can't tell", "not the lecturer", or "I don't know this language".

**The import** ([`scripts/review_import.py`](../scripts/review_import.py)):
- counts a typed fix on an agreement sample as "both wrong" (line 172);
- reports `agreement_sample: {stops, both_wrong}` beside each language (line 201);
- **never uses that rate**: every agreed word in a finished span is counted as checked and
  correct for both sources (lines 134–154).

What the five published packages contain:

| Package | Agreement samples |
|---|---:|
| BG 3.37 Brisbane | 23 |
| Cc. Ādi 7.114 | 13 |
| Cc. Ādi 9.46 | 22 |
| Evening darshan, Bhubaneswar temple | 25 |
| Arrival address from USA | **0** |
| **Total** | **83, all English** |

## 3. What is wrong with it (measured)

1. **Only English can ever be sampled.** ElevenLabs writes no diacritics, so its Sanskrit and
   Bengali never match the published IAST exactly. There are 458 agreed Sanskrit words and 27
   agreed Bengali words, and no sample can come from any of them. Odia has no labelled words at
   all.

2. **The sample is not random over the text it is meant to describe.** Only agreed stretches
   more than 3 s from every other stop qualify:

   | Lecture | Agreed English words | Eligible | Eligible share |
   |---|---:|---:|---:|
   | Arrival address | 528 | 20 | 4% |
   | BG 3.37 | 4,058 | 1,183 | 29% |
   | Cc. Ādi 7.114 | 2,044 | 575 | 28% |
   | Cc. Ādi 9.46 | 2,166 | 259 | 12% |
   | Evening darshan | 3,676 | 321 | 9% |
   | **All five** | **12,472** | **2,358** | **19%** |

   The eligible 19% is also the **easy** part. 24% of all agreed English words sit within three
   words of a Sanskrit or Bengali word, against 15% of eligible ones (352 of 2,358). That matters
   because at Melbourne, ElevenLabs's English errors run at 43.3% right next to a Sanskrit word
   and 6.0% far from one ([bake-off](../research/docs/transcription/commercial-bakeoff-results-2026-09-23.md)).
   A sample drawn from the easy part will **under-count** how often both texts are wrong. The
   size of that bias is not measured.

3. **"Agreed" means two different things in two places.** Disagreement stops compare text after
   the scorer's `normalise` and folding: contractions, punctuation and recognisable romanisations
   are forgiven. So "agreed" in the import means **equal after folding**. A sample, though, needs
   **exactly equal** text. The population being estimated and the population being sampled are
   different sets.

4. **The rate is never used.** Even with samples, the import still counts agreed words as
   correct. So every accuracy it reports is an upper limit. The trial's 96.8% for ElevenLabs on
   the arrival address is one.

5. **Unasked long disagreements are counted as agreed.** Disagreements over 12 words
   (`MAX_STOP_WORDS`) become no stop, and their published words keep `stop: null`, so the import
   treats them as agreed and correct (`review_package.py`, lines 759–765 and 885–891).

6. **Unmeasured risk: what a reviewer misses when shown one text.** Shown a single text, a
   reviewer may tend to confirm it, and may not notice a word that was said but is missing from
   both texts. No measurement exists. Spot checks by the supervisor would be the way to measure
   it.

7. **The unit is unclear.** "Both wrong" counts stops of 6 words, while accuracy counts words.
   The conversion between the two is not defined.

## 4. Facts the design can build on

| Fact | Value | Where |
|---|---|---|
| ElevenLabs gives a per-word log-probability | field `p` on every word, e.g. `{"w": "Srimad", "s": 0.92, "e": 1.18, "p": -0.0004}` | `data/reference/analysis/hosted/elevenlabs/*.json`; `data/reference/bakeoff/elevenlabs-scribe-v2.jsonl` (Melbourne) |
| Whether that signal predicts "both wrong" | **untested** | none yet |
| The same kind of signal works for Whisper | lowest-confidence quarter 49.6% correct, highest quarter 98.5% | [methodology](../research/docs/transcription/methodology-2026-09-23.md), "1b. Confidence works" |
| Errors cluster beside Sanskrit words (ElevenLabs, English) | 43.3% next to one, 17.9% at 2–3 words, 6.9% at 4–10, 6.0% far | [bake-off](../research/docs/transcription/commercial-bakeoff-results-2026-09-23.md) |
| Joint failure is not rare | 656 of 6,698 Melbourne words (9.8%) are wrong in all four systems (Whisper, ElevenLabs, Sarvam, flex) | [error-text analysis](../research/docs/transcription/error-text-analysis-2026-09-23.md) |
| A third opinion exists for 8 lectures | Sarvam output for 8 archive lectures, but in **segments, not words** (`"unit": "segment"`), so a word-level comparison needs alignment first | `data/reference/analysis/hosted/sarvam/`; `hosted-comparison.json` |
| Lectures differ a lot | ElevenLabs's English distance from the published text runs from 5.5% to 19.1% across 7 lectures (SD 5.8 pts); this mixes AI errors with editing | `data/reference/analysis/hosted-comparison.json` |
| Even a checked reference has errors | Melbourne's verified reference was judged wrong at 72 of 483 disputed places (14.9%) | [who-is-wrong adjudication](../research/docs/transcription/who-is-wrong-adjudication-2026-09-23.md) |

### Melbourne: the one lecture where the true rate can be measured without a reviewer

All of these are local and gitignored, under `data/reference/`:

- **`MELBOURNE_vs_90-85_aligned-review.json`** is the final verification. It has 512 cues, each
  holding both `original` (the archive subtitles) and `text` (verified against the audio).
  Statuses: 495 `ok`, 17 `fixed`. The older `MELBOURNE_vs_90-85_synced-review.json` stopped at
  cue 21 and is **not** the reference.
- **`bakeoff/elevenlabs-scribe-v2.jsonl`** holds ElevenLabs's words with times and `p`. They are
  timed on the **cut** audio (`melbourne-cut.wav`), which keeps 3,984.4 s. The stretches kept
  are listed in `melbourne-cut.json`; map times through it before comparing with cue times.
- **`melbourne_bakeoff.py`** is how the bake-off reads the reference (`REVIEW`, line 39) and
  scores it.

On Melbourne every word is checked, so for every place where the subtitles and ElevenLabs
agree, we can see whether both are wrong, and test which signals predict it.

**Caveat:** Melbourne's subtitles were nearly verbatim (17 of 512 cues fixed). The archive's
published texts are edited. Coincidences between editor and ElevenLabs, such as both dropping
the same false start, will be rarer at Melbourne than in the archive. Melbourne can teach which
signals work. It cannot by itself give the archive's rate.

## 5. Directions to evaluate (none decided)

**A. Risk-weighted sampling with known chances.** This is the standard way to make sampling
both robust and efficient. Every agreed word gets a **known** chance of being checked: higher
where risk is higher, never zero anywhere. For example: 1 in 10 beside a Sanskrit word or at
low `p`, 1 in 100 elsewhere. When estimating, each checked word stands for 1 ÷ its chance words:
a word checked at 1 in 10 counts for 10, one checked at 1 in 100 counts for 100. The estimate
stays fair, because nothing is excluded, while most of the effort goes where errors are. This
answers "a robust mechanism, not a random check": the randomness stays, but it is planned and
weighted. To evaluate: which risk signals to use, what chances, and how the reweighting is
tested.

**B. Learn the signals on a known truth first.** On Melbourne, measure which signals separate
"both wrong" from "both right": distance to a Sanskrit word, ElevenLabs `p`, Sarvam
disagreeing, speaker turns. Do this **before** any signal steers sampling. AGENTS.md forbids
trusting a proxy that has not been checked against the property it stands for.

**C. Size by arithmetic, not a fixed count.** If none of n samples fails, the true failure rate
is very likely below 3 ÷ n (the rule of three). Decide the target precision per language and
derive n from it. Because lectures differ (SD up to 5.8 pts), archive-wide claims need enough
**lectures**, not only enough words. A rough figure, assuming the spread above: lectures ≈
(2 × spread ÷ margin)², which is about 9 to 32 lectures for ±2 points.

**D. Decide whether blindness is worth its price.** The exact-text and 3-second rules keep
samples indistinguishable from single-version stops. They also shrink the eligible pool to 19%,
and to 4% on the arrival address, and push it toward easy text. Options include:
- relaxing the earshot rule;
- making samples non-blind and measuring what that costs;
- folding agreement checks into the clips of nearby stops.
Mukul decides, from evidence.

**E. Define agreement the same way everywhere.** Use "equal after the scorer's folding" for both
the population and the sample, and show the reviewer the published spelling. This alone makes
Sanskrit and Bengali agreement samplable.

**F. Close the import's gaps.**
- Use the measured rate in the accuracy figure, with its uncertainty.
- Stop counting unasked long disagreements as agreed.
- Report the unchecked share honestly instead of `checked_share: 1.0`.

## 6. What depends on Mukul

1. **Measure or correct?** Open since 30 October. If the review only **measures** accuracy, a
   weighted sample (A) is enough. If it must **correct** every lecture, sampling cannot find
   each hidden error. Targeting by risk signal (B) then becomes the main tool, and some errors
   will stay unfound. That residue must be estimated, which again needs (A). This is the first
   thing to settle in the new session.
2. Whether samples must stay blind (D).
3. The precision wanted per language, e.g. "95%, give or take 2 points, with 95% confidence".

## 7. Rules that bind the design

- **ADR-0017.** Accuracy is measured against what was said, per language. The published text is
  never the yardstick, and review answers are never applied to it.
- **AGENTS.md.** Measure, don't infer from a proxy. Sanskrit and Bengali are measured apart.
  "Agreement with other systems is not accuracy: say which one a figure is."
- **The five published packages cannot change**, because answers name them by their bytes.
  Changes go into new packages. Republishing a lecture (v2, carrying answers over) is not built.
- **The format is frozen at 1.0.** A change follows the versioning rules in
  `contracts/review/README.md` (a minor version only adds), and `review-assistance` must update
  first. This repository does not change `review-assistance`.
- **Trial answers** (`by.id = mukul`, dev project) are never applied to any text.
- **Working discipline:** DDD + TDD only (no mutation testing or extra review rounds). Ask Mukul
  before going beyond the agreed step.

## 8. Suggested first steps for the new session

1. Settle with Mukul: measure or correct (§6.1).
2. **Melbourne, no reviewer, no API:**
   - find every place where the subtitles' `original` and ElevenLabs agree after folding;
   - score both against the verified `text`;
   - report the true "both wrong together" rate, overall and by risk group (beside a Sanskrit
     word or not; quarters of `p`).
3. Draft design A with the signals that survive step 2. Simulate it on Melbourne: draw many
   samples at the planned chances, and check that the estimates centre on the true rate. Measure
   how widely they spread.
4. Only then propose changes to the builder, the import, and (if needed) the format.

## 9. Where the other threads of the 30–31 October session stand

| Thread | State |
|---|---|
| ADR-0017 (what 95% means) | Written, **not committed** |
| Dated notes on research pages that call distance-from-published-text "WER" | Not done |
| The three import faults (agreed words counted as correct; long disagreements counted as agreed; spelling forgiven only for words with diacritics) | Found, **not fixed**, no tests yet |
| Melbourne test of the whole stop method | Proposed, not built |
| Stop-building questions (ADR-0016 decision 3) | Open; the "decide after 4–5 tapes" rule was questioned as a wait, not a test |
| Two built-but-unpublished packages (arrival class, Cc. Ādi 4.256) and the unbuilt taṭastha-śakti tape | Waiting on Mukul |

## Appendix — reproducing the new figures

Run from the repository root with any Python 3.11. Both scripts only read the local packages
in `data/reference/review/packages/`.

**Word groups by stop kind (§1):**

```python
import collections, glob, json, os
PUB = ["bg-3-37", "cc-adi-lila-7-114", "cc-adi-lila-9-46", "evening-darshan-about", "arrival-address"]
total = collections.Counter()
for p in glob.glob("data/reference/review/packages/*/v1.json"):
    if not any(os.path.basename(os.path.dirname(p)).startswith(x) for x in PUB):
        continue
    d = json.load(open(p, encoding="utf-8"))
    kind = {s["id"]: s["kind"] for s in d["stops"]}
    for w in d["transcript"]["words"]:
        if w["source"] != "published":
            group = "elevenlabs-only"
        elif w["start"] is None:
            group = "untimed published"
        else:
            group = kind.get(w["stop"], "agreed (no stop)") if w["stop"] else "agreed (no stop)"
        total[(group, w["language"])] += 1
for key, n in sorted(total.items()):
    print(key, n)
```

**Agreed English words eligible for a sample, and their nearness to Indic words (§3.2):**

```python
import collections, glob, json, os
PUB = ["bg-3-37", "cc-adi-lila-7-114", "cc-adi-lila-9-46", "evening-darshan-about", "arrival-address"]
CONTEXT = 3.0   # review_package.CONTEXT_SECONDS
total = collections.Counter()
for p in glob.glob("data/reference/review/packages/*/v1.json"):
    if not any(os.path.basename(os.path.dirname(p)).startswith(x) for x in PUB):
        continue
    d = json.load(open(p, encoding="utf-8"))
    taken = [(s["start"], s["end"]) for s in d["stops"] if s["kind"] != "agreement-sample"]
    words = d["transcript"]["words"]
    for i, w in enumerate(words):
        if (w["source"] != "published" or w["stop"] is not None or w["start"] is None
                or w["language"] != "english"):
            continue
        far = not any(w["start"] - CONTEXT < e and s < w["end"] + CONTEXT for s, e in taken)
        near = any(words[j]["language"] in ("sanskrit", "bengali")
                   for j in range(max(0, i - 3), min(len(words), i + 4)) if j != i)
        total["agreed"] += 1
        total["eligible"] += far
        total["near Indic"] += near
        total["eligible and near Indic"] += far and near
print(dict(total))
```

This approximates the builder's earshot rule from the published stops, so it slightly overstates
eligibility. The builder also requires six consecutive exactly-equal words in one language, and
this script does not.
