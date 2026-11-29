# Where every word stands (living page)

**A living page.** It is re-measured whenever the review packages, the import or the evidence
change, and every change is dated in the [change log](#change-log) at the bottom. Last measured
**31 October 2026**, on the five published review packages.

**The yardstick** is fixed by `docs/decisions/0017-accuracy-is-measured-against-what-was-said.md`
(ADR-0017): accuracy is measured against **what was said**, separately for each language. The
published transcript is an edited text, so it is never the yardstick. It only shows the review
where to listen.

## The answer, as it stands on 31 October 2026

- **We know only the words a person listened to.** In the five published tapes, those are the
  stops: every disagreement, every single-version stretch, 83 agreement samples and 22 verse
  checks. Everything else is assumed.
- **Most English is assumed.** 86% of English published words are places where the two texts
  agree. Only 498 of those 12,970 words (4%) are ever checked, all in agreement samples, and
  those come from the easiest part of the text.
- **About 5,700 words carry no language,** so they count toward none. These are words ElevenLabs
  heard that have no published counterpart.
- **So no per-language accuracy figure exists yet for any archive lecture.** The trial's 96.8%
  for ElevenLabs on the arrival address was an upper limit (see What follows, point 7): 540 of
  its 749 "checked" English words had never been heard. Since the import fix of 29 November the
  same answers give 88.5% over the 209 words a person did hear. Those are mostly places where the
  two texts differ, so that is not the lecture's figure either.

## How the words are grouped

A group says only **what the two texts hold at a place**, because that is all the package
builder can see. Whether the words there are right is a separate question, and only listening
answers it.

## The table

Counts are words in the five published packages: BG 3.37 Brisbane, Cc. Ādi 7.114, Cc. Ādi 9.46,
the evening darshan at the Bhubaneswar temple, and the arrival address from the USA. Words in a
stop take the stop's language; other words keep their own label.

| Group | English | Sanskrit | Bengali | No language | Stops | Checked by a person? |
|---|---:|---:|---:|---:|---:|---|
| **A1** Both texts agree, no stop | 12,472 | 458 | 27 | — | — | **No: assumed right** |
| **A2** Both agree, inside an agreement sample | 498 | 0 | 0 | — | 83 | Yes |
| **B** Both have words, and they differ (published / ElevenLabs words) | 1,614 / 1,810 | 414 / 573 | 25 / 32 | — | 1,012 | Yes, every one |
| **C** Only the published text has words | 346 | 23 | 3 | — | 291 | Yes, every one |
| **D** Only ElevenLabs has words, inside trusted spans | — | — | — | 1,344 | 602 | Yes, but they count toward no language |
| **V** Verse checks (published words) | — | 46 | 85 | — | 22 | Yes |
| **E1** Outside trusted spans: the published text has no words there | — | — | — | 2,684 | 548 single-version stops hold 4,204 of the 4,341 E1 + E2 words | Yes, with nothing to compare against |
| **E2** Outside trusted spans: published words cut as misplaced, or at span edges | — | — | — | 1,657 | (as above) | (as above) |
| **F** Published words with no time | 77 | 21 | 3 | — | — | **No** |
| **G** Disagreements over 12 words | not separated | | | | 16 places | **No.** Their published words are inside A1 (see A) |

## What each group means now

### A. Both texts agree (A1, A2)

**Agreement shows only that both texts match the edited version, not that they match what was
said.** The two texts are not independent witnesses:

- The published text was tidied toward correct grammar on purpose. By Mukul's account (ADR-0017)
  it also began as ASR output.
- ElevenLabs's own language model leans toward fluent English.

So both can be wrong the same way, for the same reason. The evidence cuts both ways. In the
arrival-address trial, ElevenLabs kept the spoken grammar at 77 places where the editor fixed it,
so it does not tidy like the editor as a rule. But wherever it did tidy the same way, the texts
agree and nobody listened. **How often that happens is unknown.**

The agreement samples cannot answer it yet. From the agreement-checking handoff
(`docs/handoff-agreement-checking-2026-10-31.md`):

- **Only English can be sampled.** Format 1.0 requires a sample's two versions to hold
  identical words (`contracts/review/README.md`, rule P7). ElevenLabs writes no diacritics, so
  its Sanskrit and Bengali never match exactly.
- **Only 19% of agreed English words can ever be sampled** (2,358 of 12,472). The rest are
  within 3 seconds of another stop, which the earshot rule excludes.
- **The sampled part is the easy part.** 15% of eligible words sit beside a Sanskrit or Bengali
  word, against 24% of all agreed words, and English errors cluster beside Sanskrit words.
- **The import counted every A1 word as checked and correct.** It did not use the samples at
  all. *Fixed 29 November 2026:* only the words at answered stops are checked now. An A1 word
  that no stop asks about counts toward the lecture's total and nothing else.

A1 also hides the published words of the **16 disagreements too long to ask (G)**. They have no
stop, so until 29 November the import counted them as agreed; it now counts them as unchecked.

### B. Both have words, and they differ

These are the real disagreements: ElevenLabs misheard, or the editor changed a word. Where both
have words, ElevenLabs has 2,415 words against the published text's 2,053, which is consistent
with an editor removing repetitions. In the trial, 126 of the 139 word disagreements went to
ElevenLabs's version, and 77 of those differed only in grammar or a false start
(`first-review-answers-2026-10-30.md`).

### C. Only the published text has words

Either ElevenLabs dropped a word, or the editor added one. In the trial, ElevenLabs dropped
small words (*the*, *of*, *and*, *is*), and the editor added "to stay" once.

### D. Only ElevenLabs has words, inside trusted spans

**This is mostly what the editor removed:** false starts, repeated words, the lecturer's "Do you
understand?". Sometimes it is a word ElevenLabs invented. In the trial, the reviewer called 67 of
68 such stops English, and ElevenLabs was right on all 123 words.

They are all labelled `unknown`, because ElevenLabs's spelling carries no diacritics to read a
language from. So they **count toward no language** until someone labels them. These words were
missing from the first, four-row version of this table (see the change log).

### V. Verse checks

A verse is looked up, not transcribed: the reviewer confirms the suggested printed verse and
ticks the words actually recited. One known wrong suggestion is published: Cc. Ādi 7.114 at
148.1 s.

### E. Outside the trusted spans (E1, E2)

- **E1** is audio the published text has no words for. **What it contains is not known.** The
  package deliberately never labels it, and calling it chanting would be a guess (AGENTS.md: do
  not infer what audio contains).
- **E2** has published words, but they could not be placed in time (cut as misplaced) or sit at
  the edge of a span.

Nearly all of it is asked, as single-version stops: 4,204 of the 4,341 words. The rest are words
ElevenLabs stretched over more than 5 s, or words that fold to nothing. A single-version stop
**rests entirely on the reviewer**, because there is no second version to compare. Questioner
speech falls here too; reviewers answer it with "not the lecturer".

### F and G. Not asked

Nobody listens here:
- **F:** 101 published words the aligner could not time.
- **G:** 16 disagreements over 12 words.
- **Sound neither text wrote down.** Its size is not measured.

## What follows

Each point is labelled with its standing:
- **follows from ADR-0017**: the logic leaves no choice;
- **measured**: a number someone checked;
- **proposal**: not agreed by Mukul.

1. **Only what a person heard is known.** Everything else is inference: today, 96% of agreed
   English words (12,472 of 12,970). And because the two texts lean the same way (A), it is weak
   inference. *Follows from ADR-0017; measured.*
2. **Checking agreed words is the main measurement, not a side check.** It needs a planned
   mechanism. Every agreed word, in every language, should have a known chance of being checked,
   higher where errors are likely, and the estimate should be weighted back by those chances.
   This is being designed in its own session. *Proposal.*
3. **Every word needs a language before it can count.** About 5,700 words (D plus E) carry none,
   so per-language accuracy is impossible until they are labelled. Today the route is the
   reviewer's language correction (`spoken_language`). *Follows from ADR-0017; measured.*
4. **The word total for accuracy must come from checked text, not from the published text.** The
   published text is shorter than what was said (B: 2,053 against 2,415 words; D: 1,344 words it
   lacks). The import already counts checked stops this way. Planning figures that use published
   word counts understate the total. *Follows from ADR-0017.*
5. **Single-version stops need their own measure of reviewer accuracy.** With nothing to compare
   against, the supervisor's spot checks are the only measure, so how many there are must be
   planned, just like agreement samples. *Proposal.*
6. **What nobody looked at must be reported, never assumed right.** That covers F, G and sound
   neither text wrote down. The import's `checked_share: 1.0` on the trial was wrong for this
   reason; since 29 November the same answers give 0.279. *Follows from ADR-0017.*
7. **The import's three faults must be fixed before any figure is quoted as accuracy:**
    - agreed words are counted as correct (*fixed 29 November 2026*);
    - unasked long disagreements are counted as agreed (*fixed 29 November 2026*);
    - a spelling difference is forgiven only when the published word has diacritics
      (`Kṛṣṇa`/`Krishna` costs nothing, `Gour`/`Gaur` costs one error). Still open: ADR-0017 §7
      leaves undecided which spellings count as equal.

   *Measured.*
8. **Melbourne can test an estimate, but cannot teach which signals predict joint errors.** Its
   original subtitles differ from the verified text at only 21 of 6,613 words, and 16 of those
   are one unspoken "do" in "Do you understand?". So there are at most 21 joint errors to learn
   from, almost all of one kind. *Measured.*

## What would change this table

- **More published packages:** re-measure.
- **Reviewed answers:** words move from "assumed" to "checked", and the table should gain right
  and wrong columns per group.
- **Fixes to the import, a new agreement design, or format 1.1:** the A rows and point 7 change.
- **Language corrections from reviewers:** words move out of "No language".

## How to update this page

1. Run the script in the appendix from the repository root, and replace the table and any
   figure it changes.
2. Add a dated line to the change log saying what changed and why.
3. If a decision record quotes a figure, do not silently overwrite it; say in the change log
   which record quoted the old value.
4. Keep the labels in "What follows" current. When Mukul agrees a proposal, change its label and
   date it.

## Change log

- **31 October 2026: first version.** It replaces a four-row table given in conversation the same
  day, which had two faults:
    - it counted **published** words only, so it missed group D, the 1,344 words only ElevenLabs
      heard inside spans;
    - it called the untranscribed stretches (E1) "chanting", which nobody had checked.

  Point 8 corrects the agreement-checking handoff's suggestion that Melbourne could teach signals.
- **29 November 2026: two of the import's three faults fixed** (plan of 31 October, §6). A word no
  stop asks about is no longer counted as checked or right, which covers both A1 and G. On the
  trial's arrival-address answers, English goes from 749 checked words (100%) to 209 (27.9%), and
  ElevenLabs from 96.8% to 88.5% right; the error counts are unchanged. Updated: the answer, A,
  G, and points 6 and 7. **The table itself is not re-measured.** It still describes the five
  version 1 packages of 31 October. Since then every exact-text agreed piece has become a stop
  (version 2), and five more lectures are published.

## Appendix: the script

Run from the repository root with any Python 3.11. It reads only the local packages under
`data/reference/review/packages/`.

```python
"""Where every word of the published review packages stands, by group and language."""
import collections, glob, json, os, re

PUB = ["bg-3-37", "cc-adi-lila-7-114", "cc-adi-lila-9-46", "evening-darshan-about", "arrival-address"]
LANGS = ["english", "sanskrit", "bengali", "unknown"]
words = collections.Counter()   # (row, language) -> words
stops = collections.Counter()   # row -> stops
long_unasked = 0
for path in sorted(glob.glob("data/reference/review/packages/*/v1.json")):
    if not any(os.path.basename(os.path.dirname(path)).startswith(x) for x in PUB):
        continue
    package = json.load(open(path, encoding="utf-8"))
    found = re.search(r"(\d+) disagreement\(s\) over 12 words", package["producer"]["notes"])
    long_unasked += int(found.group(1)) if found else 0
    for stop in package["stops"]:
        lang, kind = stop["language"], stop["kind"]
        versions = {v["source"]: v["words"] for v in stop["versions"]}
        published, heard = versions.get("published", []), versions.get("elevenlabs", [])
        if kind == "word-disagreement":
            row = ("B both have words, they differ" if published and heard else
                   "C only published has words" if published else
                   "D only ElevenLabs has words (inside spans)")
            stops[row] += 1
            words[(row + " [published words]", lang)] += len(published)
            words[(row + " [ElevenLabs words]", lang)] += len(heard)
        elif kind == "agreement-sample":
            stops["A2 agreement sample"] += 1
            words[("A2 agreement sample [words]", lang)] += len(published)
        elif kind == "verse-check":
            stops["V verse check"] += 1
            words[("V verse check [published words]", lang)] += len(published)
        elif kind == "single-version":
            stops["E single-version stop"] += 1
    untranscribed = [(s["start"], s["end"]) for s in package["untranscribed"]]
    for w in package["transcript"]["words"]:
        if w["source"] == "published":
            if w["start"] is None:
                words[("F published word with no time", w["language"])] += 1
            elif w["stop"] is None:
                words[("A1 agreed, no stop", w["language"])] += 1
        else:
            where = ("E1 outside spans, in an untranscribed stretch"
                     if any(a <= w["start"] < b for a, b in untranscribed)
                     else "E2 outside spans, elsewhere (cut as misplaced, edges)")
            words[(where, w["language"])] += 1
            if w["stop"] is not None:
                words[("E  ...of which inside a single-version stop", w["language"])] += 1

print(f"{'row':58s}" + "".join(f"{l:>10s}" for l in LANGS) + f"{'all':>10s}")
for row in sorted({r for r, _ in words}):
    counts = [words[(row, l)] for l in LANGS]
    print(f"{row:58s}" + "".join(f"{c:10d}" for c in counts) + f"{sum(counts):10d}")
print()
for row, n in sorted(stops.items()):
    print(f"{row:58s}{n:10d} stops")
print(f"{'G disagreements over 12 words, not asked':58s}{long_unasked:10d}")
```

The Melbourne figure in point 8 comes from comparing each cue's `original` and `text`, after the
scorer's `normalise` and `fold`, in the local file
`data/reference/MELBOURNE_vs_90-85_aligned-review.json`.
