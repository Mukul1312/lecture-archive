# What the first review answers show (trial, 30 October 2026)

**A trial, not a result.** One lecture (the 8-minute arrival address from the USA) was answered by
one reviewer: Mukul, as owner, testing the review app in its dev project. Mukul: these answers
must not be applied to the published transcript. Everything below describes how the review
behaves, not how good the transcript is. Decisions wait until four or five lectures have been
reviewed (Mukul, 29 and 30 October 2026).

**Answer first.** The published transcript and what was said are different texts, on purpose:
the editor tidied the lecturer's grammar where it was irregular. Of the 139 places where the
published text and ElevenLabs disagree, the reviewer chose what was said (ElevenLabs) at 126.
Read one by one:

- 77 of those 126 are grammar or a false start only;
- 31 are the editor's choice of words;
- about **nine lose or change something with meaning**, one in sixteen, and one of the nine makes
  the published text wrong.

ElevenLabs's own 9 losses are real mishearings and dropped words, two of them spelling only.

## What was answered

- 143 stops: 139 word disagreements and 4 single-version stops.
- 161 records, every one an answer. Every clip was played, and "can't tell" and flags were never
  used.
- Answers that count: ElevenLabs 126, published 9, both are right 3, typed fix 1, confirmed 4.
- 22.7 active minutes. The median stop took 6.3 s for a word disagreement and 4.7 s for a
  single-version stop.

## What differs at the 139 word disagreements

`scripts/review_findings.py` sorts each stop by what differs between the two versions:

- *grammar*: only function words, or one word's inflection;
- *disfluency*: a false start or a repeated word;
- *content*: a word with meaning.

The sort is a reading aid, not a judgement: "their" heard as "there" counts as grammar.

| Answer that counts | Grammar | Disfluency | Content | Total |
|---|---:|---:|---:|---:|
| ElevenLabs (what was said) | 72 | 5 | 49 | 126 |
| Published | 5 | 0 | 4 | 9 |
| Both are right | 0 | 0 | 3 | 3 |
| Typed fix | 0 | 1 | 0 | 1 |

### Where the edited text differs in meaning

The 49 "content" stops where ElevenLabs was chosen were read in their context. This was text
only, without listening.

**Replaced words (31).** Almost all are the editor's word choice and change nothing that matters:
receive/get, conceive/think, powerful/potential, everywhere/every place. Three do change something:

- **#0046 (175 s): the edit made the published text wrong.**
    - Spoken: "as a cripple does the mountaineering and **a dumb** becomes an eloquent speaker".
    - Published: "As a cripple climbs mountains and **the lame** become eloquent speakers of the
      Vedas".
    - The verse is *mūkaṁ karoti vācālaṁ, paṅguṁ laṅghayate girim*: the dumb are made eloquent,
      and the lame cross mountains.
- **#0129 (428 s): the sense changes; needs listening.**
    - Spoken: "…material life? No life. That's real life".
    - Published: "…material life? I felt: that is real life".
- **#0092 (318 s):** the published text leaves out "So I'm coming now."

**Words left out (17), and one added ("to stay").** Most of the left-out words repeat a
neighbouring word (causeless, mercy, body, difficulties) or are part of a sentence the editor
rebuilt. These carry something the editor left out:

- **#0034:** "from this fallen self, soul", the lecturer's humility about himself;
- **#0086:** "I am ready.";
- **#0107:** "I don't know.";
- **#0066:** "There's no cause to it.", his own gloss of *ahaituki*;
- **#0131:** "hazardous" travelling;
- **#0085:** "life", in "Mahaprabhu's life movement". The lecture's own title says "Mahaprabhu's
  line", so this needs listening.

That is nine of 139 that lose or change meaning, consistent with Mukul's reading that almost
nothing important was lost.

### ElevenLabs's own mistakes (published chosen)

- **Mishearings:**
    - #0020: "their" heard as "there";
    - #0108: "Raghunatha Bhatta" heard as "Raghunatha Dasa";
    - #0124: "question of" heard as "personal".
- **Dropped small words:** #0015 *the*, #0025 *of*, #0101 *and*, #0126 *is*.
- **Spelling only:** #0089 Gour/Gaur and #0142 Jaya/Jai were answered "published" rather than
  "both are right". The three "both are right" answers are spelling differences too
  (acaryas/acharyas, kripa/krupa, jaya/jay). So 5 of 139 stops were spelling only.

## Language

The package labelled 68 stops `unknown`: words only ElevenLabs heard. The reviewer gave 67 of
them English. The 68th, #0076, is a false start ("cau-- It is").

This lecture is the easy case. Across the seven lectures with packages, 704 of 789 such stops
(89%) sit between English words. The real test is a Caitanya-caritāmṛta lecture, where ElevenLabs
writes Sanskrit without diacritics (*jnana*, *deha*, *kanda*). Labelling those from their
neighbours would call them English.

## How the app recorded the language corrections

16 of the 18 changed answers repeat the same choice and only add `spoken_language`: correcting
the language meant answering the stop again. That is valid in the format (a record that replaces
the earlier one). But it costs a second answer, and it makes "changed answers" look like changed
minds. Only #0063 changed its choice, from published to ElevenLabs.

## What the trial import measured

`scripts/review_import.py`:

- checked the pair: the package's bytes, the answers file's hash and its 161 records, rules A1-A9
  and C1-C3;
- applied all 143 stops;
- wrote results marked TRIAL to `data/reference/review/results/TRIAL-2026-10-30T135524Z/`.

| Stops labelled | Checked words | Published errors | ElevenLabs errors |
|---|---:|---:|---:|
| English | 749 | 180 (76.0% right) | 24 (96.8% right) |
| `unknown` | 123 | 110 | 0 |

These figures measure distance from what was said. The published text is deliberately edited, so
its 180 "errors" are mostly the editor's grammar, not mistakes: the figures are verbatim
fidelity, not quality. ElevenLabs's 24 are real errors.

## What the next four lectures should settle

None of this is decided here (Mukul's ruling: after four or five lectures).

1. **What the review is for.**
    - A verbatim record of what was said needs every one of these answers. Such a record is what
      grades recognisers and times the read-along.
    - Checking the published text needs only the one stop in sixteen that changes meaning. The
      other fifteen cost reviewers time and change nothing in it.
2. **Whether words only ElevenLabs heard take their neighbours' language.** The
   Caitanya-caritāmṛta lectures are the test.
3. **Whether spelling-only stops are worth asking.** Here they were 5 of 139.
4. **The working defaults.** At about 6 s a stop, the other four lectures (2,415 stops) are about
   four hours for a practised reviewer. A devotee new to the work may be slower.

To keep the four lectures comparable, reviewers should answer the way this one was answered.
That is the format's agreed meaning: choose the version that was actually said, and use "both are
right" only when the two differ in spelling. The sorting into grammar and meaning is done
afterwards, in this repository, so reviewers need not judge the editor's intent.

## Reproduce

```
.venv/Scripts/python.exe -m scripts.review_import gs://ssggsm-seva-review-dev-exports/exports/2026-10-30T135524Z --configuration ssggsm
.venv/Scripts/python.exe -m scripts.review_findings data/reference/review/exports/2026-10-30T135524Z
```
