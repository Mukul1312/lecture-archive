# Three checks on our own scorer (2026-11-29)

Before grading any recogniser, the scorer was checked against three things it is assumed to do.
Everything here is measured in this repository on 29 November 2026, read-only. The scripts are in
the appendix.

## The answer first

1. **Our word alignment is not the standard one, and the difference is small on Melbourne.** The
   scorer lines the two texts up with Python's `difflib.SequenceMatcher`. Every published word
   error rate uses the cheapest possible line-up instead (minimum edit distance). On the
   Melbourne reference ours counts 13 to 96 more errors per system, 0.2 to 1.5 points, and the
   order of the six systems does not change.
2. **Our per-language error rate leaves out invented words, and that is worth about 4 points of
   English on Melbourne.** ADR-0017 counts an extra word as an error. The scorer's English and
   Indic tracks do not, so "ElevenLabs 10.7% English" becomes 14.8% once the extra words that fall
   between English words are charged. What those words are is not settled: read in text, most look
   like things the lecturer said and the reference left out. Deciding needs listening.
3. **At places where both texts agree, the trial found 6 wrong words in 2,615.** That is the first
   measurement of "both wrong together". It comes from trial answers, almost all by one person,
   on the first part of four lectures, and it cannot yet say how often a reviewer shown one text
   confirms a wrong word without noticing.

None of the three changes a decision already made. All three change what a figure may be called.

## 1. The alignment is not minimum edit distance

**What was checked.** `scripts/transcript_accuracy.py` aligns the reference and the recogniser's
words with `SequenceMatcher(None, reference, hypothesis, autojunk=False)` (line 232).
`SequenceMatcher` finds the longest matching run, then repeats on each side of it. That is not
guaranteed to be the cheapest alignment. Word error rate, as every toolkit defines it, is the
cheapest one: the fewest replaced, missing and extra words that turn one text into the other.

**How.** Both alignments were run on the same tokens: the Melbourne reference (6,613 tokens,
5,937 English and 676 Indic) against six systems' output, with the forgiving of recognisable
romanisations turned off so only the alignment differs.

| System | Errors, ours | Errors, minimum | Extra | Rate, ours | Rate, minimum |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Scribe v2 | 1,434 | 1,408 | 26 | 21.7% | 21.3% |
| ElevenLabs + 50 keyterms | 1,439 | 1,398 | 41 | 21.8% | 21.1% |
| Sarvam Saaras v4 | 1,664 | 1,651 | 13 | 25.2% | 25.0% |
| flex en-native | 1,849 | 1,833 | 16 | 28.0% | 27.7% |
| Whisper medium | 1,927 | 1,888 | 39 | 29.1% | 28.6% |
| Deepgram Nova-3 en-IN | 2,219 | 2,123 | 96 | 33.6% | 32.1% |

The English track moves by at most 0.3 points, in either direction (ElevenLabs 10.70% against
10.66%; Whisper 17.57% against 17.89%). It can move up because several alignments tie for
cheapest and they pair different words.

**What this does and does not show.**

- The order of the six systems is the same under both alignments.
- The gap is largest for the system that drops the most text (Deepgram, 1,417 missing words).
  So the gap grows with how much is missing.
- It is one lecture, scored as one long text. Scoring stop by stop, as the review import does,
  compares a few words at a time, where the two methods can hardly differ. That was not measured.
- A figure from this scorer is therefore not strictly comparable with a figure from another
  toolkit, or from a paper, even with identical text rules.

## 2. Extra words are charged to no language

**What was checked.** ADR-0017, decision 1: "Each wrong word, missing word and extra word counts
as one error." In `score`, the English and Indic tracks count **reference** words that fall in a
non-matching stretch (lines 240 to 269). An extra word has no reference word, so it reaches the
overall rate and neither track. The review import is different: `version_errors` adds wrong,
missing and extra words (`scripts/review_import.py`, lines 80 to 84). So two of our own
instruments report "English error" under two definitions.

**How.** Each extra word on Melbourne was given the language of the place it fell: the reference
words it replaced, or its two neighbours.

| System | Extra words | Between English words | Between Indic words | At a boundary | English as reported | English with its extra words |
|---|---:|---:|---:|---:|---:|---:|
| ElevenLabs Scribe v2 | 285 | 246 | 20 | 19 | 10.7% | 14.8% |
| Sarvam Saaras v4 | 261 | 202 | 33 | 26 | 14.8% | 18.2% |
| Whisper medium | 296 | 205 | 51 | 40 | 17.6% | 21.0% |

**Read, not only counted.** For ElevenLabs the 285 extra words are 121 stretches where only
ElevenLabs has words (220 words) and 42 mismatched stretches where it has more words than the
reference (65 words). The commonest insertions are `do` (10), `the` (8), `of` (6),
`do you understand` (6), `huh` (5) and `you understand` (4). A random 20 of the 121 read mostly as
speech an editor drops:

- the lecturer's refrain: `nice children nice relatives [do you understand] among them you are`;
- false starts: `children are there my [k] kith and kin`, `you [lo] lose all your knowledge`,
  `the sun gives [li heat and] light and heat`;
- repeats: `there is [no other way huh there is no other way] no other way`.

The mismatched stretches add a different kind: one word written as two (`alright` against
`all right`, `mahamantra` against `maha mantra`) and Sanskrit cut at different places
(`durdaivam īdṛśam ihājani nānurāgaḥ` against `durdaiva drsi miha jani nanu raga`).

**What this does and does not show.**

- It shows the two definitions differ by about 4 points of English on this lecture.
- It does **not** show that ElevenLabs invents 246 English words. This was text reading, with no
  listening. If the lecturer said those words, the fault is in the reference, which would then
  be less verbatim than its name. The earlier adjudication already judged the reference wrong at
  72 of 483 disputed places.
- Either way, 10.7% is not the figure ADR-0017 defines. Against that definition ElevenLabs's
  English at Melbourne lies somewhere between 10.7% and about 15%, depending on how many of
  those words were spoken.
- The spacing cases show why a word-level rate is harsh on Sanskrit: one sandhi boundary placed
  differently costs two or three "errors" with every letter right.

## 3. Places where both texts agree

**What was checked.** The living page [Where every word stands](../transcription/where-every-word-stands.md)
says nobody knows how often the published text and ElevenLabs are wrong together. Since
31 October the packages can ask every agreed piece. The export of 3 November 2026 holds answers
to 690 such stops.

**How.** `scripts.review_import.import_lecture` was run on the local copy of that export and its
summary printed. Nothing was written.

| Lecture | Agreed stops answered | Of how many | Words | Words both got wrong |
|---|---:|---:|---:|---:|
| Arrival address | 33 | 136 | 106 | 2 |
| BG 3.37 Brisbane | 455 | 896 | 1,783 | 4 |
| Cc. Ādi 7.114 | 16 | 525 | 66 | 0 |
| Cc. Ādi 9.46 | 187 | 543 | 661 | 0 |
| **All four** | **691** | **2,100** | **2,616** | **6** |

One of BG 3.37's stops is a single Sanskrit word; the other 690 stops and 2,615 words are
English. Six wrong words in 2,615 is 0.23%. The import record of 29 November notes that four of
the six are a reviewer typing the context words at one stop, leaving two that look real
(`have`, `spend`), which is 0.08%.

**What this does and does not show.**

- It is the first measured figure for the term the agreement-checking handoff called decisive.
  Agreed words are 86% of the English, so at 0.1% to 0.2% of them this term would move a
  lecture's English accuracy by 0.1 to 0.2 of a point.
- **These are trial answers**, from the review app's development project. 1,320 of the export's
  1,389 answer records are the owner's.
- **The answered stops are the first part of each lecture**, in time order, not a random sample:
  BG 3.37 stops at 1,671 s, Cc. Ādi 9.46 at 1,103 s.
- **It measures what reviewers noticed, not what was there.** A reviewer is shown one text and
  asked whether it is right. How often a person confirms a wrong word in that setting is not
  measured anywhere, and the contract already names the risk: reviewers "may learn to confirm it
  too easily. This is not measured yet" (`contracts/review/README.md`, line 79). Until it is
  measured, 0.1% is a floor.
- Only English can be asked this way. Sanskrit and Bengali agreement is still unsampled.

## What follows for the evaluation

| Finding | Standing | What it asks for |
|---|---|---|
| The alignment is non-standard | Measured, one lecture | Report a minimum-edit-distance rate beside ours, or replace the aligner, before any figure is compared with an outside one |
| Per-language tracks omit extra words | Measured, one lecture | One definition of per-language error, used by the bake-off scorer and the import alike |
| The Melbourne reference may omit spoken words | Suspected from reading | Listen to a sample of the 121 stretches; settle a written rule for refrains, false starts and repeats |
| Joint errors in agreed English look rare | Measured on trial answers | A measure of what reviewers miss, before the figure is used |

## Appendix: reproduce

Run from the repository root with `.venv`. The scripts read
`data/reference/melbourne_bakeoff.py`, the Melbourne review file and
`data/reference/bakeoff/*.txt`, all local and gitignored. They need `numpy` only.

??? note "Check 1: `SequenceMatcher` against minimum edit distance"

    ```python
    import importlib.util, json, sys
    from pathlib import Path
    import numpy as np

    REPO = Path(".").resolve()
    sys.path.insert(0, str(REPO))
    spec = importlib.util.spec_from_file_location("mb", REPO / "data/reference/melbourne_bakeoff.py")
    mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
    from scripts.transcript_accuracy import score


    def levenshtein(ref, hyp):
        """Unit-cost edit distance with a backtrace: (distance, hit flag per reference word)."""
        vocab = {t: k for k, t in enumerate(sorted(set(ref) | set(hyp)))}
        r = np.array([vocab[t] for t in ref], dtype=np.int32)
        h = np.array([vocab[t] for t in hyp], dtype=np.int32)
        n, m = len(r), len(h)
        d = np.zeros((n + 1, m + 1), dtype=np.int16)
        d[0] = np.arange(m + 1)
        cols = np.arange(m + 1, dtype=np.int32)
        for i in range(1, n + 1):
            prev = d[i - 1].astype(np.int32)
            cand = np.empty(m + 1, dtype=np.int32)
            cand[0] = i
            cand[1:] = np.minimum(prev[:-1] + (h != r[i - 1]), prev[1:] + 1)
            d[i] = (cols + np.minimum.accumulate(cand - cols)).astype(np.int16)
        i, j, hit = n, m, [False] * n
        while i > 0 or j > 0:
            here = int(d[i, j])
            if i > 0 and j > 0 and r[i - 1] == h[j - 1] and here == int(d[i - 1, j - 1]):
                hit[i - 1] = True; i -= 1; j -= 1
            elif i > 0 and j > 0 and here == int(d[i - 1, j - 1]) + 1:
                i -= 1; j -= 1
            elif i > 0 and here == int(d[i - 1, j]) + 1:
                i -= 1
            else:
                j -= 1
        return int(d[n, m]), hit


    ref, indic = mb.reference()
    english = sum(1 for x in indic if not x)
    for name in ("elevenlabs-scribe-v2", "elevenlabs-scribe-v2-keyterms50",
                 "sarvam-saaras-v4-verbatim", "flex-en-native", "whisper-medium-noskip",
                 "deepgram-nova3-en-in-verbatim"):
        hyp = mb.hypothesis(name)
        tally = score(ref, indic, hyp)
        ours = tally["wrong"] + tally["missing"] + tally["inserted"] + tally["near"]
        minimum, hit = levenshtein(ref, hyp)
        print(name, ours, minimum, ours - minimum,
              round(1 - tally["english"]["exact"] / english, 4),
              round(1 - sum(1 for k, x in enumerate(hit) if x and not indic[k]) / english, 4))
    ```

??? note "Check 2: extra words by the language of the place"

    ```python
    import importlib.util, sys
    from difflib import SequenceMatcher
    from pathlib import Path

    REPO = Path(".").resolve()
    sys.path.insert(0, str(REPO))
    spec = importlib.util.spec_from_file_location("mb", REPO / "data/reference/melbourne_bakeoff.py")
    mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
    from scripts.transcript_accuracy import _rescue_near_matches, score

    ref, indic = mb.reference()
    english = sum(1 for x in indic if not x)
    for name in ("elevenlabs-scribe-v2", "sarvam-saaras-v4-verbatim", "whisper-medium-noskip"):
        hyp = mb.hypothesis(name)
        tally = score(ref, indic, hyp)
        extra_at = {"english": 0, "indic": 0, "boundary": 0}
        for tag, i1, i2, j1, j2 in SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            rescued = (_rescue_near_matches(ref, indic, hyp, i1, i2, j1, j2)
                       if tag == "replace" else set())
            extra = max(0, (j2 - j1 - len(rescued)) - (i2 - i1 - len(rescued)))
            if not extra:
                continue
            around = ([indic[i] for i in range(i1, i2)]
                      or [indic[i] for i in (i1 - 1, i1) if 0 <= i < len(ref)])
            place = "indic" if all(around) else "english" if not any(around) else "boundary"
            extra_at[place] += extra
        reported = tally["english"]["errors"]
        print(name, tally["inserted"], extra_at, round(reported / english, 4),
              round((reported + extra_at["english"]) / english, 4))
    ```

??? note "Check 3: agreed stops in the export of 3 November"

    ```python
    import json
    from scripts.review_import import EXPORTS, import_lecture
    from scripts.review_package import OUT, git

    folder = EXPORTS / "2026-11-03T041210Z"
    for accepted_path in sorted(folder.glob("*.accepted.json")):
        lecture = accepted_path.name.removesuffix(".accepted.json")
        answers = folder / f"{lecture}.jsonl"
        if not answers.read_bytes().strip():
            continue
        version = json.loads(accepted_path.read_text(encoding="utf-8"))["package"]["version"]
        _, summary = import_lecture(
            answers, accepted_path, OUT / lecture / f"v{version}.json",
            earlier=[OUT / lecture / f"v{n}.json" for n in range(1, version)],
            revision=git("rev-parse", "HEAD"), source="gs://x-dev-x")
        print(lecture, summary["applied"], summary["stops"], summary["agreement"])
    ```
