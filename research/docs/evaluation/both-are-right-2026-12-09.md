# "Both are right": what differs, and what ElevenLabs is charged (2026-12-09)

**The question.** At a word disagreement a reviewer may answer "both are right". The import
settles such a stop as the published words, so ElevenLabs is charged for whatever it wrote
differently, although the reviewer accepted it. Section 2f of
`docs/plan-evaluation-dashboard-2026-11-29.md` left this open, and section 2l carried it
forward unchanged: on tables 0.3, 103 English stops add 162 ElevenLabs errors to the figure,
393 Sanskrit stops add 126 and 26 Bengali stops add 5. This page asks how the two versions
actually differ at those stops, and gives each language's figure under each rule that could be
adopted. The page itself decides nothing: the rule is Mukul's, and he decided it on the same
day, after reading it ([Decided](#decided-9-december-2026)).

**What was measured.** The export `2026-12-07T161906Z`, tables `eval-tables/0.3`, under the 0.3
estimate's decisions: stops labelled `unknown` counted under the language heard, the owner's
trial answers counted, the claim about these ten lectures only. It is a TRIAL export.

- **All 191 stops that charge an error were read,** in their two texts and in the words either
  side of them in the package.
- **Nobody listened to audio.** Where the texts differ by more than spelling, what was said is
  not known.
- **The figures come from `scripts.eval_estimate.estimate`,** run in memory on copies of the
  tables that each rule changes. Rule A reproduces the 0.3 estimate exactly, and rule B
  reproduces the estimator's own `figure_if_not_errors`, so the harness changes nothing but the
  rule.
- **Nothing under `scripts/` or `data/` was changed.** The scripts are in the
  [appendix](#appendix-the-scripts).

## The answer

**What the reviewers were told, and what the import does.**

- The button reads **"Both fine: spelling only"**, and has done since the review app's first
  version on 30 October 2026. The lectures page tells reviewers "'Both fine' is only for a
  difference in spelling."
- The review format, agreed on 29 October 2026, says: **"Neither version counts as wrong for
  that stop."**
- The import does otherwise. It settles the stop as the published words, so the published text
  is never charged at these stops: all 522 behind the three figures have `pub_errors` 0.
  ElevenLabs is charged for every difference the scorer does not already forgive.

**Most of these stops charge nothing.** 522 "both fine" stops feed the three figures. 331 of them
charge ElevenLabs no error: 309 of the 393 Sanskrit stops and 22 of the 26 Bengali. They hold
differences the scorer already forgives, such as `Kṛṣṇa` / `Krishna`. Every English one charges
an error, because the scorer is strict with any word the published text writes without
diacritics. The 191 stops that charge errors hold 293 errors.

**What the 293 charged errors are.** Errors, with the stops holding them in brackets. A stop can
hold more than one kind, so the stops in a column add up to more than its total.

| What the difference is | English | Sanskrit | Bengali |
|---|---:|---:|---:|
| **Spelling** of the same word: `Caitanya` / `Chaitanya`, `haya` / `hoy`, `jaya` / `jay` | 58 (47) | 21 (20) | 2 (2) |
| **Joined or split:** `mad man` / `madman`, `mahājana` / `maha jana`, `Alright` / `All right` | 50 (25) | 30 (16) | 0 |
| **Written just outside the stop:** ElevenLabs wrote `Krishna prema`, and `prema` fell after the stop's end | 9 (8) | 46 (39) | 3 (2) |
| *Not a mishearing, together* | ***117 (72%)*** | ***97 (77%)*** | ***5 (100%)*** |
| **In one text only:** `Do you understand?` / `You understand?`, a missing `the`, a repeat | 33 (26) | 19 (14) | 0 |
| **Another form of an English word:** `beasts` / `beast`, `instructions` / `instruction` | 8 (8) | 0 | 0 |
| **A different word:** `must` / `should`, `pāṣaṇḍīs` / `passed on this` | 4 (4) | 10 (4) | 0 |
| *More than spelling, together* | ***45 (28%)*** | ***29 (23%)*** | ***0*** |
| All | 162 (103) | 126 (84) | 5 (4) |

**Should ElevenLabs be charged?**

- **For spelling, joining and words written just outside the stop: no, on every ground found.**
  That is 72% of the English errors, 77% of the Sanskrit and all of the Bengali.
  - It is what the format says, what the button says, and what the scorer already does for the
    same words when the published text writes them with diacritics.
  - The scorer charges `Caitanya` / `Chaitanya` only because the transcripts write that name
    without them.
  - It charges `Kṛṣṇa-prema` / `Krishna` only because the stop's window cut off the `prema`
    that ElevenLabs did write.
- **For the rest, the texts cannot say.** That is 45 English errors in 38 stops and 29 Sanskrit
  errors in 18.
  - There the answer contradicts its own label: the two texts differ by more than spelling, and
    nothing on record says which of them matches the audio.
  - **Charging ElevenLabs** lets the published text win every such stop by default, including
    the 10 where the published text has the `Do` of "Do you understand?" and ElevenLabs does not.
  - **Not charging it** trusts an answer given for something else, and forgives 14 errors that
    are plainly different words, such as `pāṣaṇḍīs` heard as `passed on this`.

**Each language's figure under each rule.** The rate, its 95% interval, and errors over words.

| Rule | English | Sanskrit | Bengali |
|---|---|---|---|
| **A.** Charge every difference (the import today) | 5.41% (3.16 to 9.28%), 1,269 / 23,442 | 29.97% (23.98 to 37.46%), 529 / 1,765 | 22.16% (14.77 to 33.24%), 148 / 668 |
| **B.** Charge nothing at a "both fine" stop (the format's sentence) | 4.72% (2.48 to 8.98%), 1,107 / 23,442 | 22.83% (16.82 to 31.00%), 403 / 1,765 | 21.41% (13.99 to 32.75%), 143 / 668 |
| **C.** Forgive spelling, joining and words written just outside; charge the rest | 4.91% (2.65 to 9.13%), 1,152 / 23,442 | 24.48% (18.80 to 31.86%), 432 / 1,765 | 21.41% (13.99 to 32.75%), 143 / 668 |
| **D.** As C, and send the stops that differ by more than spelling back to be heard again | 4.73% (2.49 to 9.00%), 1,107 / 23,382 | 23.27% (17.20 to 31.48%), 403 / 1,732 | 21.41% (13.99 to 32.75%), 143 / 668 |
| **E.** As C, and the same spelling rule at every other stop, by machine | 4.85% (2.60 to 9.04%), 1,137 / 23,442 | 22.89% (17.58 to 29.81%), 404 / 1,765 | 20.96% (13.97 to 31.44%), 140 / 668 |

- **English moves by 0.7 points at most, Sanskrit by 7.** A quarter of the Sanskrit errors sit at
  these stops (126 of 529), against an eighth of the English (162 of 1,269).
- **Bengali hardly moves.** All five of its errors here are spelling or a word written just
  outside, so B, C and D agree on it.
- **The intervals overlap under every rule.** For these ten lectures the rate is a count, and
  the rule changes the count. The interval says how far the figure would move had other
  lectures been reviewed. It says nothing about which rule is right.
- **Whole lectures only**, English: A 4.01%, B 3.36%, C 3.49%, D 3.37%, E 3.42%.
  [Section 4](#4-the-rules-and-each-languages-figure) has all three languages.

**The decision comes down to two questions, both Mukul's.**

1. **At a "both fine" stop, is the answer the rule (B), or evidence to check against the two
   texts (C or D)?**
   - B and D charge the same errors. D also sets 56 stops aside: 38 English and 18 Sanskrit,
     holding 93 words.
   - They differ in what they trust. B trusts the click everywhere. D trusts it only where the
     texts show it can be true, and sends the rest to be heard again.
2. **Does "which spellings count as equal" belong to the answer, or to the scorer?**
   - Under C, `Caitanya` / `Chaitanya` is forgiven where a reviewer pressed Y and charged where
     one pressed A. E makes it the scorer's rule at every stop.
   - Measured by machine, E moves English a further 0.06 points. Reviewers pressed Y almost
     exactly where the difference was spelling alone.

The labelled pairs in the [appendix](#appendix-every-stop-read) are a first list for the table of
equal spellings that ADR-0017 left open.

## Decided, 9 December 2026

Mukul answered in five rounds of questions. His answers go beyond the five rules above: D, with
the spelling rule made stricter, and a word list forgiven at every stop. The full record, with
what is still to build, is in `docs/plan-evaluation-dashboard-2026-11-29.md`, at the end of
section 2l. **Nothing is built yet**; the figures below were computed in memory, as in
[section 4](#4-the-rules-and-each-languages-figure).

1. **Forgiven means recognised.** Each forgiven word keeps its kind and both its spellings, and
   is counted per lecture and language beside the figure.
2. **At a "both fine" stop, a rule in code forgives spelling and joined or split words, only where
   the verse finder sees both spellings as the same.**
   - Vowel changes such as `bīja / beja` and `mumukṣu / mumukhyo` are left out.
   - The verse-finder test keeps out pairs such as `jīveta yāvata / jivetajavata`, where `y` is
     written as `j`. Forgiving those could hide a difference that finding a verse relies on.
   - A difference the rule does not recognise stays charged and is listed for a person to read.
     From these readings that is 30 errors: English 14, Sanskrit 15, Bengali 1.
3. **A word list of accepted spellings is forgiven at every stop, whatever the answer,** in the
   review figures only.
   - It starts from the archive's 100 key terms, each with every spelling of it in the 100
     published transcripts, plus six pairs from these readings: `cetana / chetana`, `mahājana /
     maha jana`, `vikacita / vikachita`, `bona fide / bonafide`, `alright / all right`, `mad man
     / madman`.
   - Look-alikes that are other words are kept out: an English `may` is not a Sanskrit `māyā`.
   - `sraddha` becomes two entries, `śrāddha` (the rite) and `śraddhā` (faith).
4. **A pair goes on the list only if all four hold:** the verse finder sees both spellings as
   the same; neither is an ordinary English word; the word appears in at least 2 of the 100
   published lectures; and a supervisor or Mukul accepts it, with who, when and the evidence
   recorded. Each set of figures names the list version it used.
5. **Words written just outside the stop are forgiven now, labelled `window`.** The stop edges
   are fixed later, at every stop.
6. **The 56 stops that differ by more than spelling go back to the same reviewer,** and sit out
   of the figure until answered again.

| Rule | English | Sanskrit | Bengali |
|---|---|---|---|
| A. Today | 5.41% (3.16 to 9.28%), 1,269 / 23,442 | 29.97% (23.98 to 37.46%), 529 / 1,765 | 22.16% (14.77 to 33.24%), 148 / 668 |
| **Decided** | **4.77% (2.52 to 9.04%), 1,116 / 23,382** | **24.08% (18.17 to 31.90%), 417 / 1,732** | **21.56% (14.31 to 32.46%), 144 / 668** |
| D, for comparison | 4.73% (2.49 to 9.00%), 1,107 / 23,382 | 23.27% (17.20 to 31.48%), 403 / 1,732 | 21.41% (13.99 to 32.75%), 143 / 668 |

- **The decided figure sits just above D.** The verse-finder test leaves 30 errors charged, and
  the word list forgives 6 that D charges, at stops not answered "both fine".
- **The word list moves today's figures little.** It forgives 26 errors, 24 of them `Caitanya /
  Chaitanya`, and 20 of those sit at "both fine" stops that are forgiven anyway. Its value is the
  next export, and consistency: the published transcripts write `Caitanya` 273 times and
  `Chaitanya` 43, `bhajana` 93 and `bhajan` 58, `all right` 125 and `alright` 102.

## 1. What a reviewer was asked

**What the app shows.** A word disagreement appears as two texts, A and B, in random order. The
answers are:

- A or B (`chose-version`);
- **"Both fine: spelling only"** (`both-right`, key Y, shown as the main choice);
- a typed fix;
- can't tell, not the lecturer, or "I don't know this language".

`review-assistance/src/client/keys.ts` has held this label since the app's first slice (`e1c655c`,
30 October 2026). The lectures page has said "'Both fine' is only for a difference in spelling"
since the same day (`1e0ea11`). Every answer in this export was given under that wording.

**The format's rule.** `contracts/review/README.md`, agreed on 29 October 2026:

> **Spelling-only differences get "both are right"** (agreed 29 October 2026). The two versions
> may differ only in spelling, such as Kṛṣṇa and Krishna, or Śrīla and Srila. The app cannot tell
> which differences are spelling only, because it does no language processing, so the answer is
> offered on every word disagreement and the reviewer judges. `lecture-archive` decides which
> spelling goes into the checked text. Neither version counts as wrong for that stop.

**What the import does.** `review_import.checked_words` returns the published version's words
for `both-right`, and the stop is then scored like any other.

- **So the published text counts no error there, by construction.** In the 0.3 tables all 522
  such stops behind the figures have `pub_errors` 0, and their settled text is their published
  text.
- **ElevenLabs is charged for every difference the scorer does not forgive.** The scorer forgives
  a word only where the published text wrote it with diacritics and ElevenLabs's word is close
  to it (`transcript_accuracy._rescue_near_matches`). Every other word is strict.
- **The estimator keeps those charges** in the figure, and shows the figure without them beside
  it (§2f). The format's last sentence was therefore never implemented. Nothing on record says
  that was decided; the plan calls it open.

## 2. The 522 stops, and the 191 that charge an error

| Language | "Both fine" stops behind the figure | Charging an error | Errors | Of which from the owner's trial answers |
|---|---:|---:|---:|---|
| English | 103 | 103 | 162 | 36 stops, 69 errors |
| Sanskrit | 393 | 84 | 126 | 111 stops, 62 errors |
| Bengali | 26 | 4 | 5 | 6 stops, 1 error |

- **All 522 are word disagreements.** None reaches into a neighbouring stop: `reached` is empty
  on every one.
- **The import's count is reproduced on all 522** from each row's own texts. So the differences
  sorted below are exactly what the figure charges.
- **The 331 that charge nothing are what the button was made for.** A random fifteen were read,
  ten Sanskrit and five Bengali. Fourteen are spellings:
  - `Kṛṣṇa` / `Krishna` (four times), `Kṛṣṇa's` / `Krishna's`, `puruṣa` / `Purusha`;
  - `Vaiṣṇava` / `Vaishnava`, `Vaiṣṇava ācārya` / `Vaishnava acharya`, `Vaiṣṇava Ṭhākura` /
    `Vaishnava Thakur`;
  - `Caitanya-caritamṛta` / `Chaitanya Charitamrita`, `Vṛndāvana` / `Vrindavan`, `kṣatriyas` /
    `kshatriyas`;
  - `kṛṣṇera ‘nitya-dāsa’` / `krishner nitya das`, `pravartāila` / `pravartailo`.

  The fifteenth, `nendriya-prītir` / `nendra prithiv`, is a mishearing that the scorer's own
  forgiveness lets through ([section 5](#5-the-same-spellings-at-other-stops)). The words of all
  331 stay in the figure as heard and right under every rule.
- **Every English "both fine" stop charges an error.** An English stop gets strict scoring for
  any word the published text writes without diacritics, and the names and terms in these
  English stops mostly have none: `Caitanya`, `acaryas`, `cetana`, `haya`.

**How the stops were sorted.**

1. **The charged differences come from the scorer's own alignment.** The pairs it already
   forgives are taken out, so that each stop's differences add up to its count.
2. **A rule made a first sorting:**
   - the same romanisation skeleton (`transcript_accuracy.skeleton`) is spelling;
   - the same letters across a different number of words is joined or split;
   - a word with no partner in the stop, which the other text wrote among the three words
     either side more often than the stop's own text did there, is written just outside;
   - any other word with no partner is in one text only;
   - the rest are different words.
3. **All 191 stops were then read, and 72 were corrected by hand.** The corrections are marked ✎
   in the [appendix](#appendix-every-stop-read) and listed in `overrides.json`. The rule cannot
   tell:
   - `later` / `latter` (two words) from `kroddha` / `krodha` (one word);
   - a Bengali `haya` / `hoy` from an English `beasts` / `beast`.

   It also misjudged repeated chants, and a word too short to match (`Rāma` / `Ram`).
4. **An error that could belong to two kinds went to the one still charged if the other were
   forgiven.** Cc. Ādi 3.19-21 #0261 has `The pastimes` against `tara. Pastimes`, and the scorer
   charges one error. `tara` is the previous verse's `tār`, which the published text has just
   before the stop. With it set aside, `The` is still missing, so the error is "in one text only".
5. **"Spelling" means that a reader who knows the word would recognise ElevenLabs's text as it.**
   That is looser than the scorer's closeness ratio of 0.8. The borderline cases are named in
   [section 3](#spelling).

## 3. What the differences are

### Spelling

58 English errors, 21 Sanskrit, 2 Bengali.

- **`Caitanya` / `Chaitanya` alone is 20 errors in 20 stops** (13 English, 7 Sanskrit), with
  `caitanyera` / `Chaitanyera` once more. The transcripts write the name without diacritics, so
  the scorer reads it as English. Where it carries them, as in `Caitanya-caritamṛta` /
  `Chaitanya Charitamrita`, the same difference costs nothing.
- **Other romanisation:** `acaryas` / `acharyas`, `cetana` / `chetana`, `vikacita` / `vikachita`,
  `sisya` / `shishya`, `pravacan` / `pravachan`, `acintya` / `Achintya`, `Yudhisthira` /
  `Yudhishtra`, `Yamuna` / `Jamuna`, `kripa` / `krupa`.
- **A final `a` written or not:** `jaya` / `jay`, `eka` / `ek`, `Bharata` / `Bharat`, `uttama` /
  `uttam`, `Kaviraj` / `Kaviraja`, `Gaurasundara` / `Gaurasundar`, `bhajana` / `bhajan`.
- **Bengali `a` written `o`:** `haya` / `hoy` (twice), `kaile` / `koile`, `labe` / `lobe`, `bhelo` /
  `bhela`, `haite` / `hoite`.
- **Sandhi and other forms of one word:** `namo` / `namah`, `vedyaḥ` / `vedyo`, `rajo` / `raja` and
  `rajas`, `manava` / `manavāḥ`, `’nādṛta` / `anādṛto`.
- **English:** `"O king, O` / `"Oh, King. Oh,`.
- **Borderline, counted as spelling here:** `mumukṣu` / `mumukhyo` (three stops), `bīja` / `beja`,
  `Samvit` / `Samvitta`, `nāre` / `nari`, `ta’` / `to`, `mi’` / `ami`.
  - Each is close to the published word, and none is a word in its own right, except perhaps
    Bengali `to`.
  - Counted as different words instead, they would add 6 Sanskrit and 2 English errors under
    rules C and E: Sanskrit 24.82% (438 / 1,765) and English 4.92% (1,154 / 23,442) under C.

### Joined or split

50 English errors, 30 Sanskrit.

- **The scorer counts words, so a word written as two costs two errors:** one wrong and one
  missing.
  - English words: `mad man` / `madman` (three stops), `bona fide` / `bonafide` (both ways
    round, four stops), `Alright` / `All right` (two), `girl friend`, `post-graduate`,
    `any more`, `upto`, `guesthouse`.
  - Sanskrit words, in stops of either language: `mahājana` / `maha jana` (four stops,
    9 errors), `jagat guru` / `Jagadguru`, `tamo-guṇa` / `tamagun`, `sarva-jña` / `Sarvajna`,
    `Hari-kathā` / `Harikatha`, `gītāmṛtaṁ` / `gita amruta`, `lābho jīveta yāvatā` /
    `Labha jivetajavata`.
- **Hyphens count as breaks between words,** because `fold` splits on them. So the published
  text's hyphenated compounds and ElevenLabs's joined ones never meet.
- This is the difference the evaluation's index gives as the reason for a letter error rate on
  Sanskrit and Bengali. The figure here counts words.

### Written just outside the stop

9 English errors, 46 Sanskrit, 3 Bengali.

**ElevenLabs wrote the word, but it lies outside the stop's time window.** The scorer charges it
as missing, and the word then sits in no stop at all. Two examples:

- **Cc. Ādi 9.46 #0154:** the published `Kṛṣṇa-prema,` stands against ElevenLabs's `Krishna`,
  and ElevenLabs's next word, just after the stop, is `prema`.
- **BG 3.37 #0366:** ElevenLabs's `mukulita` lies just before the stop.

**34 of the 39 Sanskrit stops of this kind (40 of the 46 errors) hold a hyphenated published
compound.**

- They include `Kṛṣṇa-prema` 9 times, `pūrṇa-vikacita-cetana` 4, `Śyāma-Kuṇḍa` 3 and `nāma-bhajana` 2.
- Five stops of this kind were read in their package with times: Cc. Ādi 9.46 #0154 and
  #0197, and BG 3.37 #0472, #0348 and #0366. In each, the compound is one published word,
  ElevenLabs's halves are timed apart, and one half falls outside the stop.

**The same happens the other way round.** At Cc. Ādi 3.19-21 #0142 the published text has
`spiritual master` just after the stop, and ElevenLabs has it inside.

**This belongs to the stop-building class that §2l leaves open** ("the span-edge, copy and
word-order routes"), and it happens at stops answered any way.

- Here the reviewer's "both fine" was right, which is why rules C and D forgive these errors.
- Some of the 9 English ones may be among the "up to 24" that §2l counts.
- At Cc. Ādi 3.19-21 #0540 the misplaced words also throw off the scorer's alignment inside the
  stop. With ElevenLabs's `nama prema` inside the window, all 4 errors would go.

### In one text only

33 English errors, 19 Sanskrit.

**`Do` in "Do you understand?" accounts for 10 stops.**

- Nine are on Cc. Ādi 3.19-21, all answered by one supervisor. The tenth is on Cc. Ādi 7.114.
- The published text has `Do`, and ElevenLabs's next words are `You understand?`.
- Whether he says "Do" is a question for the audio. At five of the ten the aligner gave the
  published `Do` 40 ms, which is a hint, not a measurement. The ten clips last 63 seconds
  together.

**Words only ElevenLabs has, where the published text has nothing at the stop:**

- single words: `thing`, `So`, `is`, `this`, `he`, `Uh-huh`, `Huh?`, `rūpa`;
- repeats: `Gauranga Mahaprabhu`, `surrendered to` and `eighteen` each appear twice in
  ElevenLabs's text and once in the published.

These may be words the transcript left out, or repeats it tidied away. Charging ElevenLabs for
them treats the published text's tidying as what was said.

**Words only the published text has:** `the`, `a`, `by`, `That is`, `with you`, `The one`,
`of`.

**Who answered these.** Of the 52 errors of this kind, 21 come from the one supervisor on
Cc. Ādi 3.19-21, and 18 from the owner's trial answers.

### Another form of an English word

8 English errors:

- `beasts` / `beast`, `intelligence` / `intelligences`, `economics` / `economic`;
- `blasphemes` / `blasphemies`, `obeisances` / `obeisance`, `instructions` / `instruction`;
- `activity` / `activities`, and the reverse.

A final `s` is the whole difference in six of them. It may be inaudible in his speech, which
would make both versions acceptable; or one of them is wrong. Either way, these are not spelling.

### A different word

4 English errors, 10 Sanskrit.

- **English:** `later` / `latter`, `laying` / `lying`, `must` / `should`, and `catur` / `chatvaś`
  in a verse inside an English stop.
- **Sanskrit:**
  - `śuśrūṣubhis` / `Su-sthu su-vi`, 4 errors;
  - `pāṣaṇḍīs` / `passed on this`, 3;
  - `suhṛdaṁ sarva` / `srnvatam sva`, 2;
  - `Kṛṣṇa` / `Godhead`, 1.
- These are mishearings or a different wording, and "spelling only" is not true of them. Rule B
  forgives them; rules C and E charge them; rule D sends them back.
- 7 of the 10 Sanskrit errors come from the owner's trial answers.

### Who answered the differences that are more than spelling

| | English errors | Sanskrit errors |
|---|---:|---:|
| Owner's trial answers | 13 | 19 |
| Supervisors | 24 | 5 |
| Reviewers | 8 | 5 |

No role kept Y for spelling alone. The owner's trial answers hold 69 of the 162 English errors at
these stops, and 62 of the 126 Sanskrit errors.

## 4. The rules, and each language's figure

**What each rule does at a "both fine" stop:**

- **A. The import today.** Every difference the scorer finds is charged to ElevenLabs.
- **B. The format's sentence.** Every error at a "both fine" stop is taken off. The stop's words
  stay in the figure as heard. This is the estimator's `figure_if_not_errors`.
- **C. The button's meaning.** Errors read as spelling, joined or split, or written just outside
  are taken off. Errors read as in one text only, another form, or a different word stay.
- **D. As C, and the doubtful stops are sent back.** A stop holding any error of the last three
  kinds leaves the figure, its words and its errors together, the way a stop where nothing is
  settled does. That is 38 English stops (60 words) and 18 Sanskrit stops (33 words). They would
  go back to be heard again; the supervisor's "Needs a decision" page is the app's place for
  that.
- **E. As C, and the spelling rule at every stop.** At every other stop behind the figure, two
  words with the same romanisation skeleton count as equal, and so do words joined or split
  with the same letters or the same skeleton. Done by machine ([section 5](#5-the-same-spellings-at-other-stops)).

**The figures.** Rate and 95% interval, then the same for whole lectures only (six English
lectures, five Sanskrit, five Bengali).

| Rule | English | English, whole lectures | Sanskrit | Sanskrit, whole lectures | Bengali | Bengali, whole lectures |
|---|---|---|---|---|---|---|
| A | 5.41% (3.16 to 9.28%) | 4.01% (2.40 to 6.71%) | 29.97% (23.98 to 37.46%) | 27.40% (18.99 to 39.54%) | 22.16% (14.77 to 33.24%) | 20.27% (12.18 to 33.76%) |
| B | 4.72% (2.48 to 8.98%) | 3.36% (1.69 to 6.70%) | 22.83% (16.82 to 31.00%) | 18.64% (13.34 to 26.05%) | 21.41% (13.99 to 32.75%) | 19.88% (11.24 to 35.16%) |
| C | 4.91% (2.65 to 9.13%) | 3.49% (1.83 to 6.65%) | 24.48% (18.80 to 31.86%) | 20.90% (15.39 to 28.39%) | 21.41% (13.99 to 32.75%) | 19.88% (11.24 to 35.16%) |
| D | 4.73% (2.49 to 9.00%) | 3.37% (1.69 to 6.71%) | 23.27% (17.20 to 31.48%) | 19.06% (13.69 to 26.53%) | 21.41% (13.99 to 32.75%) | 19.88% (11.24 to 35.16%) |
| E | 4.85% (2.60 to 9.04%) | 3.42% (1.81 to 6.44%) | 22.89% (17.58 to 29.81%) | 19.77% (14.17 to 27.60%) | 20.96% (13.97 to 31.44%) | 19.30% (11.67 to 31.90%) |

| Rule | English errors / words | Sanskrit errors / words | Bengali errors / words | Share of the lectures' words in the figure (English, Sanskrit, Bengali) |
|---|---|---|---|---|
| A | 1,269 / 23,442 | 529 / 1,765 | 148 / 668 | 79.4%, 54.6%, 84.1% |
| B | 1,107 / 23,442 | 403 / 1,765 | 143 / 668 | the same |
| C | 1,152 / 23,442 | 432 / 1,765 | 143 / 668 | the same |
| D | 1,107 / 23,382 | 403 / 1,732 | 143 / 668 | 79.2%, 53.6%, 84.1% |
| E | 1,137 / 23,442 | 404 / 1,765 | 140 / 668 | the same as A |

**Reading the tables.**

- **B and D charge the same errors.** D has 60 fewer English words and 33 fewer Sanskrit words in
  the figure, so its rates are a little higher.
- **C sits between A and B.** It keeps the 45 English and 29 Sanskrit errors that the texts show
  to be more than spelling.
- **E differs from C only at stops not answered "both fine".** Section 5 measures how much.
- **5% lies inside every English interval.** The English figure is above 5% under A and below
  it under B to E. Over whole lectures only it is below 5% under every rule.
- **None of these figures is quoted outside the project.** It is a trial export, and §2l's
  remaining routes are not fixed.

## 5. The same spellings at other stops

Rule E asks whether the spelling rule should belong to the scorer rather than to the answer. It
needs a rule a machine can apply, since the other stops were not read.

**The machine rule.** Two words with the same romanisation skeleton count as equal, and so do
words joined or split with the same letters or the same skeleton. It never uses the closeness
ratio, and it never looks outside the stop.

**Checked against the reading at the 191 stops:**

- **It is precise.** It forgives 75 errors, and 74 of them were read as spelling or joining. The
  one wrong is `later` / `latter`: the skeleton collapses doubled letters.
- **It finds less than half.** It catches 74 of the 161 errors read as spelling or joining. A
  Bengali `o`, a dropped final `a` and `bīja` / `beja` are beyond a table of letter swaps.

**Applied at the stops answered any other way** (a version chosen, a typed fix, a verse
confirmed):

| Language | Stops | Errors forgiven |
|---|---:|---:|
| English | 9 | 15 |
| Sanskrit | 14 | 28 |
| Bengali | 2 | 3 |

- **All 9 English stops were read,** with a random 8 of the Sanskrit and both Bengali. Every one
  is spelling or joining:
  - `vaisnava acaryas` / `Vaishnava acharyas`, `Caitanya` / `Chaitanya` (three stops);
  - `Gargamuni` / `Garga Muni`, `non-senses` / `nonsenses`, `Alright` / `All right`;
  - `mṛga-mada` / `Mrgamada` (twice), `Pañca-tattva` / `Panchatattva`, `gaura aṅga` /
    `Gauranga`, `brajete` / `vrajete`.
- **The true amount is probably about twice this,** since the machine finds less than half of
  what reading finds. Even so it is small. Reviewers pressed Y nearly every time the difference
  was spelling alone. At other stops, spelling shows up mostly beside a real difference, or where
  a reviewer chose a version instead.

**The scorer's existing forgiveness is looser than any table would be.** It uses a closeness
ratio on words with diacritics, and two cases show how far that reaches:

- **A zero-error stop:** it passes `nendriya-prītir` / `nendra prithiv`.
- **Cc. Ādi 7.114 #0078:** it passes ElevenLabs's `akritrim` for the published `kṛtrima`. But
  akṛtrima ("not artificial") is the opposite of kṛtrima ("artificial"), and the published text
  has `akṛtrima` in its very next words. Which one he said here is not known without listening.

A frozen table of equal spellings would pass neither.

## Limits

- **Read, not heard.** Spelling, joining and "written just outside" are judged from the texts,
  and the texts are enough for them. "In one text only", "another form" and "a different word"
  are differences whose right side is not known.
- **One reader.** The sorting is one reading. The 72 corrections are marked and listed so another
  reader can check them, and the borderline spellings are named in section 3.
- **The window check looks at three words either side,** in the package's own context words. A
  word further away counts as "in one text only".
- **A trial export.** The owner's trial answers count, as decided. They hold 69 of the 162
  English errors at these stops.
- **Rule E rests on a machine rule** checked against the 191 stops read here, and on 19 stops
  read at other stops.
- **The interval is the estimator's.** It knows nothing of reviewer error, and this page shows
  that reviewer error is real at these stops: 74 errors where "spelling only" is not what the
  texts show.

## How to rerun

From the repository root, with the scripts below saved in one folder (`$S`):

```
.venv/Scripts/python.exe $S/both_right.py data/reference/review/eval/2026-12-07T161906Z --dump $S/both_right.jsonl
.venv/Scripts/python.exe $S/classify.py data/reference/review/eval/2026-12-07T161906Z $S/labels.jsonl $S/overrides.json
.venv/Scripts/python.exe $S/elsewhere.py data/reference/review/eval/2026-12-07T161906Z $S/labels.jsonl $S/elsewhere.jsonl
.venv/Scripts/python.exe $S/rules.py data/reference/review/eval/2026-12-07T161906Z $S/labels.jsonl $S/elsewhere.jsonl
.venv/Scripts/python.exe $S/stop_context.py cc-adi-lila-9-46 0154 0197
```

`classify.py` without `overrides.json` gives the rule's first sorting. `stop_context.py` prints a
stop's two versions, with times, beside its neighbours. On Windows, set
`PYTHONIOENCODING=utf-8` first, or the console fails on the first diacritic.

## Appendix: every stop read

Every "both fine" stop behind the three figures that charges ElevenLabs an error. ✎ marks the 72
whose first sorting by rule was corrected by reading. The words in the last column are folded,
as the scorer reads them.

??? note "English: 103 stops, 162 errors"

    | Lecture | Stop | Answered by | Published | ElevenLabs | Errors | What the difference is |
    |---|---|---|---|---|---:|---|
    | Arrival address | #0064 | owner (trial) | `the previous acaryas` | `previous acharyas` | 2 | in one text only 1: the; spelling 1: acaryas / acharyas |
    | Arrival address | #0065 ✎ | owner (trial) | `kripa is ahaituki` | `krupa, the mercy is ahetuki, is` | 5 | spelling 2: kripa / krupa; ahaituki / ahetuki; in one text only 3: the mercy; is (ElevenLabs only) |
    | Arrival address | #0143 ✎ | owner (trial) | `jaya!` | `jay!` | 1 | spelling 1: jaya / jay |
    | Arrival class | #0285 ✎ | owner (trial) | `moho 'yam` | `mohaya` | 2 | joined or split 2: moho yam / mohaya |
    | Arrival class | #0374 | owner (trial) | `upata rupayo` | `upatarupaya` | 2 | joined or split 2: upata rupayo / upatarupaya |
    | Arrival class | #0376 ✎ | owner (trial) | `namo namo"` | `namon namah.` | 2 | spelling 2: namo namo / namon namah |
    | Arrival class | #0395 | owner (trial) | `upata rupaya"` | `Upatarupaya.` | 2 | joined or split 2: upata rupaya / upatarupaya |
    | Arrival class | #0578 ✎ | reviewer | `Jayantakrt."` | `Jayantakrita.` | 1 | spelling 1: jayantakrt / jayantakrita |
    | Arrival class | #0580 ✎ | reviewer | `Jayantakrt.` | `Jayantakrita.` | 1 | spelling 1: jayantakrt / jayantakrita |
    | Arrival class | #0695 | reviewer | `a question of love. The one` | `question of love.` | 3 | in one text only 1: a; in one text only 1: the; in one text only 1: one |
    | Arrival class | #0750 ✎ | reviewer | `sisya, sisya sravan` | `shishya. Shishya shravana` | 3 | spelling 3: sisya sisya sravan / shishya shishya shravana |
    | Arrival class | #0769 | reviewer | `by his mere will. That is` | `his mere will.` | 3 | in one text only 1: by; in one text only 1: that; in one text only 1: is |
    | BG 3.37 | #0014 ✎ | owner (trial) | `later` | `latter` | 1 | a different word 1: later / latter |
    | BG 3.37 | #0036 ✎ | owner (trial) | `ca,` | `tascah.` | 1 | joined or split 1: itaratas ca / itarasc tascah |
    | BG 3.37 | #0108 ✎ | owner (trial) | `a bona fide` | `bonafide` | 3 | joined or split 2: bona fide / bonafide; in one text only 1: a |
    | BG 3.37 | #0212 ✎ | owner (trial) | `"O king, O` | `"Oh, King. Oh,` | 2 | spelling 2: o / oh, twice |
    | BG 3.37 | #0223 ✎ | owner (trial) | `beasts` | `beast` | 1 | another form 1: beasts / beast |
    | BG 3.37 | #0238 | owner (trial) | `"Alright,` | `"All right,` | 2 | joined or split 2: alright / all right |
    | BG 3.37 | #0239 | owner (trial) | `"Alright,` | `"All right,` | 2 | joined or split 2: alright / all right |
    | BG 3.37 | #0255 ✎ | owner (trial) | `intelligence` | `intelligences` | 1 | another form 1: intelligence / intelligences |
    | BG 3.37 | #0291 ✎ | owner (trial) | `The mahajanas` | `Maha janas` | 2 | joined or split 1: mahajanas / maha janas; in one text only 1: the |
    | BG 3.37 | #0292 | owner (trial) | `Mahajana means sadhu-mahajana, a bona fide` | `Maha jana means sadhu maha jana. A bonafide` | 6 | joined or split 2: mahajana / maha jana; joined or split 2: mahajana / maha jana; joined or split 2: bona fide / bonafide |
    | BG 3.37 | #0300 ✎ | owner (trial) | `Yudhisthira` | `Yudhishtra` | 1 | spelling 1: yudhisthira / yudhishtra |
    | BG 3.37 | #0317 ✎ | owner (trial) | `mi',` | `ami?` | 1 | spelling 1: mi / ami |
    | BG 3.37 | #0348 ✎ | owner (trial) | `mukulita-cetana, vikacita-cetana,` | `chetana, vikachita chetana,` | 4 | written just outside 1: mukulita; spelling 3: cetana vikacita cetana / chetana vikachita chetana |
    | BG 3.37 | #0361 ✎ | owner (trial) | `mukulita-cetana, vikacita-cetana,` | `chetana, vikachita chetana,` | 4 | written just outside 1: mukulita; spelling 3: cetana vikacita cetana / chetana vikachita chetana |
    | BG 3.37 | #0366 | owner (trial) | `Mukulita-cetana` | `chetana` | 2 | spelling 1: cetana / chetana; written just outside 1: mukulita |
    | BG 3.37 | #0369 | owner (trial) | `vikacita-cetana` | `vikachita chetana` | 2 | spelling 1: vikacita / vikachita; spelling 1: cetana / chetana |
    | BG 3.37 | #0373 ✎ | owner (trial) | `catur laksani manava,` | `chatvaś lakṣāṇi manavāḥ.` | 2 | a different word 1: catur / chatvas; spelling 1: manava / manavah |
    | BG 3.37 | #0440 ✎ | owner (trial) | `economics` | `economic` | 1 | another form 1: economics / economic |
    | BG 3.37 | #0465 | owner (trial) | `girl friend,` | `girlfriend,` | 2 | joined or split 2: girl friend / girlfriend |
    | BG 3.37 | #0488 | owner (trial) | `moho 'yam` | `mohayaṁ` | 2 | joined or split 2: moho yam / mohayam |
    | BG 3.37 | #0498 | owner (trial) | `kroddha` | `krodha` | 1 | spelling 1: kroddha / krodha |
    | BG 3.37 | #0526 ✎ | owner (trial) | `blasphemes` | `blasphemies` | 1 | another form 1: blasphemes / blasphemies |
    | Cc. Ādi 3.19-21 | #0128 | supervisor | (none) | `thing` | 1 | in one text only 1: thing |
    | Cc. Ādi 3.19-21 | #0142 | supervisor | (none) | `spiritual master` | 2 | written just outside 1: spiritual; written just outside 1: master |
    | Cc. Ādi 3.19-21 | #0168 | supervisor | (none) | `So` | 1 | in one text only 1: so |
    | Cc. Ādi 3.19-21 | #0218 | supervisor | `with you,` | (none) | 2 | in one text only 1: with; in one text only 1: you |
    | Cc. Ādi 3.19-21 | #0247 | supervisor | `Caitanya.` | `Chaitanya.` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0259 ✎ | supervisor | `bhelo` | `bhela` | 1 | spelling 1: bhelo / bhela |
    | Cc. Ādi 3.19-21 | #0261 ✎ | supervisor | `The pastimes of Caitanya` | `tara. Pastimes of Chaitanya` | 2 | in one text only 1: the; spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0269 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0281 | supervisor | `Caitanya,` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0290 | supervisor | `caitanyera` | `Chaitanyera` | 1 | spelling 1: caitanyera / chaitanyera |
    | Cc. Ādi 3.19-21 | #0295 | supervisor | (none) | `he initiated` | 2 | in one text only 1: he; written just outside 1: initiated |
    | Cc. Ādi 3.19-21 | #0299 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0317 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0329 ✎ | supervisor | `Do you understand? namo` | `You understand? Nama` | 2 | in one text only 1: do; spelling 1: namo / nama |
    | Cc. Ādi 3.19-21 | #0333 ✎ | supervisor | `obeisances` | `obeisance` | 1 | another form 1: obeisances / obeisance |
    | Cc. Ādi 3.19-21 | #0337 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0363 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0367 | supervisor | `Caitanya,` | `Chaitanya,` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0376 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0396 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0402 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0419 ✎ | supervisor | `instructions` | `instruction` | 1 | another form 1: instructions / instruction |
    | Cc. Ādi 3.19-21 | #0448 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0460 ✎ | supervisor | (none) | `Eighteen` | 1 | in one text only 1: eighteen (ElevenLabs has it twice) |
    | Cc. Ādi 3.19-21 | #0462 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0493 | supervisor | `a` | (none) | 1 | in one text only 1: a |
    | Cc. Ādi 3.19-21 | #0499 | supervisor | (none) | `is` | 1 | in one text only 1: is |
    | Cc. Ādi 3.19-21 | #0501 | supervisor | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0503 | supervisor | (none) | `Uh-huh.` | 1 | in one text only 1: huh |
    | Cc. Ādi 3.19-21 | #0521 ✎ | supervisor | `activity.` | `activities.` | 1 | another form 1: activity / activities |
    | Cc. Ādi 3.19-21 | #0552 ✎ | supervisor | `Gaurasundara?` | `Gaurasundar?` | 1 | spelling 1: gaurasundara / gaurasundar |
    | Cc. Ādi 3.19-21 | #0559 | supervisor | `do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 3.19-21 | #0708 ✎ | reviewer | `kaile` | `koile` | 1 | spelling 1: kaile / koile |
    | Cc. Ādi 3.19-21 | #0712 ✎ | reviewer | `ta’` | `to` | 1 | spelling 1: ta / to |
    | Cc. Ādi 3.19-21 | #0738 ✎ | reviewer | `haya` | `hoy` | 1 | spelling 1: haya / hoy |
    | Cc. Ādi 3.19-21 | #0772 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0778 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0798 ✎ | reviewer | `haya` | `hoy` | 1 | spelling 1: haya / hoy |
    | Cc. Ādi 3.19-21 | #0809 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 4.231-233 | #0007 | reviewer | `post-graduate` | `postgraduate` | 2 | joined or split 2: post graduate / postgraduate |
    | Cc. Ādi 4.231-233 | #0237 | reviewer | `acintya` | `Achintya` | 1 | spelling 1: acintya / achintya |
    | Cc. Ādi 4.231-233 | #0280 ✎ | reviewer | `mada.` | `Mrgamada.` | 1 | joined or split 1: mrga mada / mrgamada |
    | Cc. Ādi 4.256-258 | #0007 ✎ | reviewer | `Bharata` | `Bharat` | 1 | spelling 1: bharata / bharat |
    | Cc. Ādi 4.256-258 | #0030 | reviewer | `jagat guru,` | `Jagadguru.` | 2 | joined or split 2: jagat guru / jagadguru |
    | Cc. Ādi 4.256-258 | #0035 | reviewer | `jagat guru,` | `Jagadguru.` | 2 | joined or split 2: jagat guru / jagadguru |
    | Cc. Ādi 4.256-258 | #0167 | reviewer | `mad man` | `madman` | 2 | joined or split 2: mad man / madman |
    | Cc. Ādi 4.256-258 | #0204 ✎ | reviewer | `mad man's activities.` | `madman's activity.` | 3 | joined or split 2: mad man / madman; another form 1: activities / activity |
    | Cc. Ādi 4.256-258 | #0228 | reviewer | `mad man.` | `madman.` | 2 | joined or split 2: mad man / madman |
    | Cc. Ādi 7.108-109 | #0142 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 7.114 | #0077 | reviewer | `bonafide` | `bona fide` | 2 | joined or split 2: bonafide / bona fide |
    | Cc. Ādi 7.114 | #0081 | reviewer | `bonafide` | `bona fide` | 2 | joined or split 2: bonafide / bona fide |
    | Cc. Ādi 7.114 | #0090 | reviewer | `Do` | (none) | 1 | in one text only 1: do |
    | Cc. Ādi 7.114 | #0215 ✎ | reviewer | `haya sarva` | `ha-i` | 2 | joined or split 1: haya / ha i; written just outside 1: sarva |
    | Cc. Ādi 7.114 | #0239 | reviewer | `upto` | `up to` | 2 | joined or split 2: upto / up to |
    | Cc. Ādi 9.46 | #0029 | owner (trial) | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 9.46 | #0142 ✎ | owner (trial) | `uttama,` | `uttam` | 1 | spelling 1: uttama / uttam |
    | Cc. Ādi 9.46 | #0187 ✎ | owner (trial) | `Kaviraj` | `Kaviraja` | 1 | spelling 1: kaviraj / kaviraja |
    | Cc. Ādi 9.46 | #0196 ✎ | owner (trial) | `labe.` | `lobe.` | 1 | spelling 1: labe / lobe |
    | Cc. Ādi 9.46 | #0198 ✎ | owner (trial) | `laying` | `lying` | 1 | a different word 1: laying / lying |
    | Cc. Ādi 9.46 | #0199 ✎ | owner (trial) | `anye dibe` | `anya dive` | 2 | spelling 2: anye dibe / anya dive |
    | Cc. Ādi 9.46 | #0224 | owner (trial) | `any more."` | `anymore."` | 2 | joined or split 2: any more / anymore |
    | Cc. Ādi 9.46 | #0350 ✎ | reviewer | `Yamuna` | `Jamuna` | 1 | spelling 1: yamuna / jamuna |
    | Cc. Ādi 9.46 | #0431 ✎ | reviewer | `hari-bhajana,` | `bhajan.` | 2 | spelling 1: bhajana / bhajan; written just outside 1: hari |
    | Cc. Ādi 9.46 | #0432 ✎ | reviewer | `hari-bhajana.` | `bhajan.` | 2 | spelling 1: bhajana / bhajan; written just outside 1: hari |
    | Cc. Ādi 9.46 | #0559 ✎ | reviewer | `ho'bo` | `habo.` | 2 | joined or split 2: ho bo / habo |
    | Evening darshan | #0005 | supervisor | `guesthouse,` | `guest house,` | 2 | joined or split 2: guesthouse / guest house |
    | Evening darshan | #0180 | supervisor | `pravacan` | `pravachan` | 1 | spelling 1: pravacan / pravachan |
    | Evening darshan | #0328 | supervisor | (none) | `this,` | 1 | in one text only 1: this |
    | Evening darshan | #0464 | supervisor | `must` | `should` | 1 | a different word 1: must / should |

??? note "Sanskrit: 84 stops, 126 errors"

    | Lecture | Stop | Answered by | Published | ElevenLabs | Errors | What the difference is |
    |---|---|---|---|---|---:|---|
    | Arrival class | #0010 | owner (trial) | `Kṛṣṇa` | `Krishna is,` | 1 | in one text only 1: is |
    | Arrival class | #0027 ✎ | owner (trial) | `eka` | `ek` | 1 | spelling 1: eka / ek |
    | Arrival class | #0087 | owner (trial) | `para-duḥkhe duḥkhī.` | `dukhe dukhi.` | 1 | written just outside 1: para |
    | Arrival class | #0284 ✎ | owner (trial) | `gṛha kṣetra suta āpta vittaiḥ` | `graha-ksetra-sutapta-vita-janasya` | 2 | joined or split 1: suta apta / sutapta; written just outside 1: janasya |
    | Arrival class | #0338 ✎ | owner (trial) | `You—prapaṇa. O Śyāma-sundara!` | `Surrendered to you. Prapanna. O Shyama` | 3 | in one text only 2: surrendered to (ElevenLabs has it twice); written just outside 1: sundara |
    | Arrival class | #0340 | owner (trial) | `Śyāma-sundara!` | `Shyama` | 1 | written just outside 1: sundara |
    | Arrival class | #0390 | owner (trial) | `Śyāma-sundara` | `Shyama Sundar rupa` | 1 | in one text only 1: rupa |
    | Arrival class | #0782 ✎ | reviewer | `rāja-nīti, artha-nīti,` | `of rajneeti, arthaneeti,` | 4 | joined or split 3: raja niti artha niti / rajneeti arthaneeti; in one text only 1: of |
    | BG 3.37 | #0048 | owner (trial) | `mukha-nisṛta` | `nisruta` | 1 | written just outside 1: mukha |
    | BG 3.37 | #0054 | owner (trial) | (none) | `Gauranga Mahaprabhu.` | 2 | in one text only 1: gauranga; in one text only 1: mahaprabhu |
    | BG 3.37 | #0055 | owner (trial) | `patita-pāvana,` | `pratita` | 1 | written just outside 1: pavana |
    | BG 3.37 | #0103 ✎ | owner (trial) | `śuśrūṣubhis` | `Su-sthu su-vi` | 4 | a different word 4: susrusubhis / su sthu su vi |
    | BG 3.37 | #0128 | owner (trial) | `lābho jīveta yāvatā.` | `Labha jivetajavata.` | 2 | joined or split 2: jiveta yavata / jivetajavata |
    | BG 3.37 | #0133 | owner (trial) | `lābho jīveta yāvatā,` | `labha jivetajavata.` | 2 | joined or split 2: jiveta yavata / jivetajavata |
    | BG 3.37 | #0175 | owner (trial) | `śreya` | `shreya-labha,` | 1 | written just outside 1: labha |
    | BG 3.37 | #0221 ✎ | owner (trial) | `tamo-guṇa,` | `tamagun. It's a` | 4 | joined or split 1: tamo guna / tamagun; in one text only 3: it is a (ElevenLabs only) |
    | BG 3.37 | #0226 | owner (trial) | `tamo-guṇa` | `tamagun` | 2 | joined or split 2: tamo guna / tamagun |
    | BG 3.37 | #0229 | owner (trial) | `rajo-guṇa, tamo-guṇa,` | `raj gun, tamagun,` | 2 | joined or split 2: tamo guna / tamagun |
    | BG 3.37 | #0257 | owner (trial) | `aviśuddha-buddhayaḥ, aviśuddha-buddhi,` | `Avishuddha buddhaya, avishuddha` | 1 | written just outside 1: buddhi |
    | BG 3.37 | #0303 | owner (trial) | `mahājanas.` | `maha janas.` | 2 | joined or split 2: mahajanas / maha janas |
    | BG 3.37 | #0320 | owner (trial) | `tri-tāpas:` | `three` | 1 | written just outside 1: tapas |
    | BG 3.37 | #0321 | owner (trial) | `ādhidaivika,` | `adidaivika, and` | 1 | in one text only 1: and |
    | BG 3.37 | #0333 | owner (trial) | `mahājana,` | `maha jana,` | 2 | joined or split 2: mahajana / maha jana |
    | BG 3.37 | #0349 | owner (trial) | `pūrṇa-vikacita-cetana.` | `vikachita chetana."` | 1 | written just outside 1: purna |
    | BG 3.37 | #0362 | owner (trial) | `pūrṇa-vikacita-cetana.` | `vikachita chetana.` | 1 | written just outside 1: purna |
    | BG 3.37 | #0370 | owner (trial) | `pūrṇa-vikacita-cetana` | `vikachita chetana` | 1 | written just outside 1: purna |
    | BG 3.37 | #0376 | owner (trial) | `pūrṇa-vikacita-cetana,` | `vikachita chetana,` | 1 | written just outside 1: purna |
    | BG 3.37 | #0393 ✎ | owner (trial) | `rajo-guṇa,` | `raja-guna,` | 1 | spelling 1: rajo / raja |
    | BG 3.37 | #0408 | owner (trial) | `vibhāga` | `guna-traya-vibhāg` | 2 | written just outside 1: guna; written just outside 1: traya |
    | BG 3.37 | #0442 | owner (trial) | `Kṛṣṇa-katha.` | `Krishna` | 1 | written just outside 1: katha |
    | BG 3.37 | #0472 | owner (trial) | `Kṛṣṇa-prema.` | `Krishna` | 1 | written just outside 1: prema |
    | BG 3.37 | #0477 | owner (trial) | `Kṛṣṇa-prema,` | `Krishna` | 1 | written just outside 1: prema |
    | BG 3.37 | #0480 ✎ | owner (trial) | `bīja-pradaḥ` | `beja-prada` | 1 | spelling 1: bija / beja |
    | BG 3.37 | #0506 ✎ | owner (trial) | `Rāma` | (none) | 1 | written just outside 1: rama (ElevenLabs's Ram is just after) |
    | BG 3.37 | #0535 ✎ | owner (trial) | `rajo-guṇa.` | `rajas` | 2 | spelling 1: rajo / rajas; written just outside 1: guna |
    | Cc. Ādi 3.19-21 | #0107 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0120 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0343 | supervisor | `Kṛṣṇa. Kṛṣṇa-prema,` | `Godhead. Krishna` | 2 | a different word 1: krsna / godhead; written just outside 1: prema |
    | Cc. Ādi 3.19-21 | #0349 | supervisor | `Kṛṣṇa...I` | `Krishna,` | 1 | written just outside 1: i |
    | Cc. Ādi 3.19-21 | #0395 | supervisor | `Kṛṣṇa-prema.` | `Krishna` | 1 | written just outside 1: prema |
    | Cc. Ādi 3.19-21 | #0468 | supervisor | `sarvopaniṣado` | `Huh? Sarvopanishado` | 1 | in one text only 1: huh |
    | Cc. Ādi 3.19-21 | #0488 | supervisor | `gītāmṛtaṁ` | `gita amruta` | 2 | joined or split 2: gitamrtam / gita amruta |
    | Cc. Ādi 3.19-21 | #0505 ✎ | supervisor | `Gopāla-nandana Kṛṣṇa,` | `Huh? Gopalanandana Krishna` | 2 | joined or split 1: gopala nandana / gopalanandana; in one text only 1: huh |
    | Cc. Ādi 3.19-21 | #0507 ✎ | supervisor | `suhṛdaṁ sarva-bhūtānāṁ,` | `srnvatam sva-bhutanam` | 2 | a different word 2: suhrdam sarva / srnvatam sva |
    | Cc. Ādi 3.19-21 | #0540 ✎ | supervisor | `nāma-prema-pracāra, nāma kṛṣṇa,` | `prachar, nama Krishna` | 4 | written just outside 4: nama prema just before the stop; the scorer's alignment then misses pracara / prachar too |
    | Cc. Ādi 3.19-21 | #0629 | reviewer | `Kṛṣṇa, giving cārī-bhāva-bhakti.` | `Krishna, giving chari` | 2 | written just outside 1: bhava; written just outside 1: bhakti |
    | Cc. Ādi 3.19-21 | #0745 | reviewer | `Dvāpara-yuga?` | `Dvapar` | 1 | written just outside 1: yuga |
    | Cc. Ādi 3.19-21 | #0765 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 3.19-21 | #0799 ✎ | reviewer | `aṁśa haite` | `ansha hoite,` | 2 | spelling 2: amsa haite / ansha hoite |
    | Cc. Ādi 3.19-21 | #0800 ✎ | reviewer | `vinā anye nāre` | `bina anye nari` | 1 | spelling 1: nare / nari |
    | Cc. Ādi 4.231-233 | #0347 | reviewer | `Śyāma-Kuṇḍa,` | `Shyama` | 1 | written just outside 1: kunda |
    | Cc. Ādi 4.231-233 | #0357 | reviewer | `Śyāma-Kuṇḍa.` | `Shyama` | 1 | written just outside 1: kunda |
    | Cc. Ādi 4.231-233 | #0372 | reviewer | `Śyāma-Kuṇḍa.` | `Shyama` | 1 | written just outside 1: kunda |
    | Cc. Ādi 4.231-233 | #0459 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 4.256-258 | #0047 | reviewer | `Kṛṣṇa.` | `Krishna. Krishna,` | 1 | in one text only 1: krishna |
    | Cc. Ādi 7.108-109 | #0079 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 7.108-109 | #0091 | supervisor | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 7.114 | #0006 | reviewer | `māyayāpahṛta-jñāna,` | `mayaya apahrta-jnana,` | 2 | joined or split 2: mayayapahrta / mayaya apahrta |
    | Cc. Ādi 7.114 | #0009 | reviewer | `prakṣepātmikā-śakti,` | `Prakrapatmika` | 1 | written just outside 1: sakti |
    | Cc. Ādi 7.114 | #0040 | reviewer | `sarva-jña,` | `Sarvajna` | 2 | joined or split 2: sarva jna / sarvajna |
    | Cc. Ādi 7.114 | #0047 | reviewer | `māyayāpahṛta-jñāna,` | `mayaya apahrta-jnana` | 2 | joined or split 2: mayayapahrta / mayaya apahrta |
    | Cc. Ādi 7.114 | #0049 | reviewer | `Caitanya` | `Chaitanya` | 1 | spelling 1: caitanya / chaitanya |
    | Cc. Ādi 7.114 | #0066 ✎ | reviewer | `’nādṛta-yuṣmad-aṅghrayaḥ.` | `anādṛto` | 3 | spelling 1: nadrta / anadrto; written just outside 2: yusmad anghrayah |
    | Cc. Ādi 7.114 | #0076 | reviewer | `Śiva,` | `Shiva, uh, uh, just,` | 1 | in one text only 1: just |
    | Cc. Ādi 7.114 | #0078 ✎ | reviewer | `kṛtrima-bhāṣya.` | `akritrim` | 1 | written just outside 1: bhasya |
    | Cc. Ādi 7.114 | #0137 ✎ | reviewer | `vedyaḥ,` | `vedyo.` | 1 | spelling 1: vedyah / vedyo |
    | Cc. Ādi 7.114 | #0146 | reviewer | `aviśuddha-buddhayaḥ,` | `avishuddha` | 1 | written just outside 1: buddhayah |
    | Cc. Ādi 7.114 | #0161 | reviewer | `. Vyāsadeva` | `Vyasa dev` | 2 | joined or split 2: vyasadeva / vyasa dev |
    | Cc. Ādi 7.114 | #0192 ✎ | reviewer | `mumukṣu.` | `mumukhyo.` | 1 | spelling 1: mumuksu / mumukhyo |
    | Cc. Ādi 7.114 | #0197 ✎ | reviewer | `mumukṣu,` | `mumukhyo,` | 1 | spelling 1: mumuksu / mumukhyo |
    | Cc. Ādi 7.114 | #0202 ✎ | reviewer | `mumukṣu,` | `the mumukhyo,` | 2 | spelling 1: mumuksu / mumukhyo; in one text only 1: the |
    | Cc. Ādi 7.114 | #0256 ✎ | reviewer | `saudhaḥ,` | `soudha,` | 1 | spelling 1: saudhah / soudha |
    | Cc. Ādi 9.46 | #0154 | owner (trial) | `Kṛṣṇa-prema,` | `Krishna` | 1 | written just outside 1: prema |
    | Cc. Ādi 9.46 | #0183 | owner (trial) | `vaiṣṇava.` | `Vaishnava. Then here,` | 2 | in one text only 1: then; in one text only 1: here |
    | Cc. Ādi 9.46 | #0192 | owner (trial) | `Kṛṣṇa-prema,` | `Krishna` | 1 | written just outside 1: prema |
    | Cc. Ādi 9.46 | #0197 | owner (trial) | `nāma-bhajana,` | `bhajan,` | 1 | written just outside 1: nama |
    | Cc. Ādi 9.46 | #0206 | owner (trial) | `nāma-bhajana-kāri,` | `bhajan` | 2 | written just outside 1: nama; written just outside 1: kari |
    | Cc. Ādi 9.46 | #0216 ✎ | owner (trial) | `bajārs, pāṣaṇḍīs` | `bazaars, passed on this,` | 3 | a different word 3: pasandis / passed on this |
    | Cc. Ādi 9.46 | #0384 | reviewer | `-Kṛṣṇa-prema` | `Krishna` | 1 | written just outside 1: prema |
    | Cc. Ādi 9.46 | #0399 | reviewer | `Kṛṣṇa'.` | `Krishna. No,` | 1 | in one text only 1: no |
    | Cc. Ādi 9.46 | #0437 | reviewer | `Kṛṣṇa-prema,` | `Krishna` | 1 | written just outside 1: prema |
    | Cc. Ādi 9.46 | #0517 | reviewer | `Kṛṣṇa-prema,` | `Krishna` | 1 | written just outside 1: prema |
    | Evening darshan | #0197 | supervisor | `Hari-kathā` | `Harikatha.` | 2 | joined or split 2: hari katha / harikatha |
    | Evening darshan | #0405 ✎ | supervisor | `Samvit,` | `Samvitta,` | 1 | spelling 1: samvit / samvitta |

??? note "Bengali: 4 stops, 5 errors"

    | Lecture | Stop | Answered by | Published | ElevenLabs | Errors | What the difference is |
    |---|---|---|---|---|---:|---|
    | Cc. Ādi 3.19-21 | #0171 | supervisor | `rādhā-priya-śakhi,` | `sakhin,` | 2 | written just outside 1: radha; written just outside 1: priya |
    | Cc. Ādi 3.19-21 | #0291 ✎ | supervisor | `dāse` | `dasa` | 1 | spelling 1: dase / dasa |
    | Cc. Ādi 9.46 | #0195 ✎ | owner (trial) | `hañã` | `haiyā` | 1 | spelling 1: hana / haiya |
    | Cc. Ādi 9.46 | #0454 | reviewer | `Caitanya-līlā.` | `Chaitanya` | 1 | written just outside 1: lila |

## Appendix: the scripts

Run from the repository root with the existing `.venv`. They read the tables and the packages and write only into their own folder.

??? note "`both_right.py`: the "both fine" stops behind the figures, and a check that each count is reproduced"

    ```python
    """Scratch: every "both are right" stop behind the three figures, with the differences charged.

    Run from the repo root:  .venv/Scripts/python.exe <this file> <tables folder> [--dump out.jsonl]
    Nothing in the repo is written.
    """
    import json
    import sys
    from difflib import SequenceMatcher
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))
    from scripts.review_import import tokens, version_errors  # noqa: E402
    from scripts.transcript_accuracy import _rescue_near_matches  # noqa: E402

    FIGURES = ("english", "sanskrit", "bengali")


    def blocks(settled: str, elevenlabs: str) -> list[dict]:
        """The scorer's mismatching blocks, after its own romanisation rescue: what it charges."""
        ref, marks = tokens(settled.split())
        hyp = tokens(elevenlabs.split())[0]
        out = []
        for tag, i1, i2, j1, j2 in SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            rescued = _rescue_near_matches(ref, marks, hyp, i1, i2, j1, j2) if tag == "replace" else set()
            left_ref = (i2 - i1) - len(rescued)
            left_hyp = (j2 - j1) - len(rescued)
            charged = max(left_ref, left_hyp)
            if charged == 0:
                continue
            out.append({"said": ref[i1:i2], "el": hyp[j1:j2], "indic": marks[i1:i2],
                        "rescued": len(rescued), "charged": charged})
        return out


    def main() -> None:
        folder = Path(sys.argv[1])
        rows = [json.loads(line) for line in (folder / "stops.jsonl").open(encoding="utf-8")]
        picked = [r for r in rows if r["answer"] == "both-right" and r["counted_as"] in FIGURES
                  and r["counts_in"] == "lecturer" and r["settled"] is not None
                  and r["el_errors"] is not None]
        mismatch = 0
        dump = []
        for r in picked:
            again = version_errors(r["settled"].split(), r["elevenlabs"].split())
            mismatch += again != r["el_errors"]
            bl = blocks(r["settled"], r["elevenlabs"])
            if sum(b["charged"] for b in bl) != r["el_errors"]:
                print("BLOCK SUM DIFFERS", r["lecture"], r["stop"], r["el_errors"], bl)
            dump.append({k: r[k] for k in ("lecture", "stop", "kind", "language", "heard_language",
                                           "counted_as", "by_id", "by_role", "trial_answer",
                                           "published", "elevenlabs", "settled", "reached",
                                           "el_errors", "difference", "start", "end",
                                           "played_seconds", "active_seconds")} | {"blocks": bl})
        by = {}
        for d in dump:
            s = by.setdefault(d["counted_as"], {"stops": 0, "charging": 0, "errors": 0})
            s["stops"] += 1
            s["charging"] += d["el_errors"] > 0
            s["errors"] += d["el_errors"]
        print("stops whose recomputed count differs from el_errors:", mismatch)
        print(json.dumps(by))
        if "--dump" in sys.argv:
            out = Path(sys.argv[sys.argv.index("--dump") + 1])
            out.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in dump) + "\n",
                           encoding="utf-8")
            print("wrote", out)


    if __name__ == "__main__":
        main()
    ```

??? note "`classify.py`: the first sorting by rule, and the reader's corrections applied"

    ```python
    """Scratch: sort each charged difference at a "both fine" stop by what it is.

    A first pass by rule, written out for reading; `overrides.json` holds the reader's corrections.
    .venv/Scripts/python.exe classify.py <tables folder> <out.jsonl> [overrides.json]
    """
    import json
    import sys
    from difflib import SequenceMatcher
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))
    from scripts.review_import import tokens  # noqa: E402
    from scripts.transcript_accuracy import _rescue_near_matches, recognisable, skeleton  # noqa: E402

    PACKAGES = Path("data/reference/review/packages")
    FIGURES = ("english", "sanskrit", "bengali")
    EDGE = 3   # words of the other text's context, either side, a window word may sit in


    def package_stops(lecture: str, version: int) -> dict:
        data = json.loads((PACKAGES / lecture / f"v{version}.json").read_text(encoding="utf-8"))
        return {s["id"].split("#")[1]: s for s in data["stops"]}


    def fold_words(words: list[str]) -> list[str]:
        return tokens(words)[0]


    def near(a: str, b: str) -> bool:
        # Exact, or the same romanisation skeleton, or close on the raw letters for longer words.
        return (a == b or skeleton(a) == skeleton(b)
                or (min(len(a), len(b)) >= 4 and SequenceMatcher(None, a, b).ratio() >= 0.8))


    def outside(t: str, edges: dict, other: str, mine: str) -> bool:
        """The other text wrote `t` just outside the stop, more often than this text did there."""
        theirs = sum(near(t, o) for side in ("before", "after") for o in edges[other][side])
        ours = sum(near(t, o) for side in ("before", "after") for o in edges[mine][side])
        return theirs > ours


    def label(said: list[str], marks: list[bool], el: list[str], ctx: dict) -> list[tuple[str, int, str]]:
        """Labels for one charged block, as (label, errors, words), adding up to what it charges."""
        def surplus(words: list[str], other: str) -> list[tuple[str, int, str]]:
            # A word with no partner in the stop: the other text wrote it just outside, or not at all.
            mine = "pub" if other == "el" else "el"
            return [("window" if outside(t, ctx, other, mine) else "one-text", 1, t) for t in words]

        def pair(a: str, b: str) -> tuple[str, int, str]:
            kind = ("spelling" if skeleton(a) == skeleton(b) else
                    "spelling?" if recognisable(a, b) else "different")
            return (kind, 1, f"{a} / {b}")

        if not said:
            return surplus(el, "pub")
        if not el:
            return surplus(said, "el")
        if len(said) == len(el):
            return [pair(a, b) for a, b in zip(said, el)]
        js, je = "".join(said), "".join(el)
        if js == je or skeleton(js) == skeleton(je) or recognisable(js, je):
            return [("joined", max(len(said), len(el)), f"{' '.join(said)} / {' '.join(el)}")]
        # Unequal lengths: pair the shorter side's words in order with near words of the longer.
        short, long_, short_is_said = (said, el, True) if len(said) < len(el) else (el, said, False)
        taken, unpaired_short, last = {}, [], -1
        for t in short:
            hit = next((k for k in range(last + 1, len(long_))
                        if skeleton(t) == skeleton(long_[k]) or recognisable(t, long_[k])), None)
            if hit is None:
                unpaired_short.append(t)
            else:
                taken[hit] = t
                last = hit
        rest = [long_[k] for k in range(len(long_)) if k not in taken]
        out = [pair(t, long_[k]) if short_is_said else pair(long_[k], t) for k, t in taken.items()]
        for t in unpaired_short:
            other = rest.pop(0)
            out.append(("different", 1, f"{t} / {other}" if short_is_said else f"{other} / {t}"))
        out += surplus(rest, "pub" if short_is_said else "el")
        return out


    def charged_blocks(settled: str, elevenlabs: str):
        ref, marks = tokens(settled.split())
        hyp = tokens(elevenlabs.split())[0]
        for tag, i1, i2, j1, j2 in SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            rescued = _rescue_near_matches(ref, marks, hyp, i1, i2, j1, j2) if tag == "replace" else set()
            # Take the rescued pairs out of the block, as the scorer does.
            taken, said, said_marks, el = set(), [], [], []
            for i in range(i1, i2):
                if i in rescued:
                    for j in range(j1, j2):
                        if j not in taken and recognisable(ref[i], hyp[j]):
                            taken.add(j)
                            break
                else:
                    said.append(ref[i])
                    said_marks.append(marks[i])
            el = [hyp[j] for j in range(j1, j2) if j not in taken]
            if said or el:
                yield said, said_marks, el


    def main() -> None:
        folder, out = Path(sys.argv[1]), Path(sys.argv[2])
        overrides = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else {}
        rows = [json.loads(line) for line in (folder / "stops.jsonl").open(encoding="utf-8")]
        cache, result = {}, []
        for r in rows:
            if not (r["answer"] == "both-right" and r["counted_as"] in FIGURES
                    and r["counts_in"] == "lecturer" and r["settled"] is not None
                    and r["el_errors"]):
                continue
            key = (r["lecture"], r["package_version"])
            if key not in cache:
                cache[key] = package_stops(*key)
            stop = cache[key][r["stop"]]
            versions = {v["source"]: v for v in stop["versions"]}
            pub, ele = versions["published"], versions["elevenlabs"]
            ctx = {"el": {"before": fold_words(ele.get("before", [])[-EDGE:]),
                          "after": fold_words(ele.get("after", [])[:EDGE])},
                   "pub": {"before": fold_words(pub.get("before", [])[-EDGE:]),
                           "after": fold_words(pub.get("after", [])[:EDGE])}}
            labels = []
            for said, marks, el in charged_blocks(r["settled"], r["elevenlabs"]):
                labels += label(said, marks, el, ctx)
            ident = f"{r['lecture'][:24]}#{r['stop']}"
            if ident in overrides:
                labels = [tuple(x) for x in overrides[ident]]
            total = sum(n for _, n, _ in labels)
            if total != r["el_errors"]:
                print("LABELS DO NOT ADD UP", ident, total, r["el_errors"], labels)
            result.append({"id": ident, "lecture": r["lecture"], "stop": r["stop"],
                           "language": r["counted_as"], "by_id": r["by_id"],
                           "published": r["published"], "elevenlabs": r["elevenlabs"],
                           "el_errors": r["el_errors"], "words_settled": r["words_settled"],
                           "labels": labels, "overridden": ident in overrides,
                           "pub_edge": " ".join(ctx["pub"]["before"]) + " | " + " ".join(ctx["pub"]["after"]),
                           "el_edge": " ".join(ctx["el"]["before"]) + " | " + " ".join(ctx["el"]["after"])})
        out.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in result) + "\n", encoding="utf-8")
        tally = {}
        for x in result:
            for name, n, _ in x["labels"]:
                t = tally.setdefault(x["language"], {}).setdefault(name, [0, 0])
                t[1] += n
            for name in {lab for lab, _, _ in x["labels"]}:
                tally[x["language"]][name][0] += 1
        print(json.dumps(tally, indent=1))


    if __name__ == "__main__":
        main()
    ```

??? note "`overrides.json`: the 72 corrections made by reading"

    ```json
    {
     "arrival-address-from-usa#0065": [["spelling", 2, "kripa / krupa; ahaituki / ahetuki"], ["one-text", 3, "the mercy; is (ElevenLabs only)"]],
     "arrival-address-from-usa#0143": [["spelling", 1, "jaya / jay"]],
     "arrival-class-only-a-dea#0027": [["spelling", 1, "eka / ek"]],
     "arrival-class-only-a-dea#0284": [["joined", 1, "suta apta / sutapta"], ["window", 1, "janasya"]],
     "arrival-class-only-a-dea#0285": [["joined", 2, "moho yam / mohaya"]],
     "arrival-class-only-a-dea#0338": [["one-text", 2, "surrendered to (ElevenLabs has it twice)"], ["window", 1, "sundara"]],
     "arrival-class-only-a-dea#0376": [["spelling", 2, "namo namo / namon namah"]],
     "arrival-class-only-a-dea#0578": [["spelling", 1, "jayantakrt / jayantakrita"]],
     "arrival-class-only-a-dea#0580": [["spelling", 1, "jayantakrt / jayantakrita"]],
     "arrival-class-only-a-dea#0750": [["spelling", 3, "sisya sisya sravan / shishya shishya shravana"]],
     "arrival-class-only-a-dea#0782": [["joined", 3, "raja niti artha niti / rajneeti arthaneeti"], ["one-text", 1, "of"]],
     "bg-3-37-the-duty-of-a-hu#0014": [["different", 1, "later / latter"]],
     "bg-3-37-the-duty-of-a-hu#0036": [["joined", 1, "itaratas ca / itarasc tascah"]],
     "bg-3-37-the-duty-of-a-hu#0103": [["different", 4, "susrusubhis / su sthu su vi"]],
     "bg-3-37-the-duty-of-a-hu#0108": [["joined", 2, "bona fide / bonafide"], ["one-text", 1, "a"]],
     "bg-3-37-the-duty-of-a-hu#0212": [["spelling", 2, "o / oh, twice"]],
     "bg-3-37-the-duty-of-a-hu#0221": [["joined", 1, "tamo guna / tamagun"], ["one-text", 3, "it is a (ElevenLabs only)"]],
     "bg-3-37-the-duty-of-a-hu#0223": [["form", 1, "beasts / beast"]],
     "bg-3-37-the-duty-of-a-hu#0255": [["form", 1, "intelligence / intelligences"]],
     "bg-3-37-the-duty-of-a-hu#0291": [["joined", 1, "mahajanas / maha janas"], ["one-text", 1, "the"]],
     "bg-3-37-the-duty-of-a-hu#0300": [["spelling", 1, "yudhisthira / yudhishtra"]],
     "bg-3-37-the-duty-of-a-hu#0317": [["spelling", 1, "mi / ami"]],
     "bg-3-37-the-duty-of-a-hu#0348": [["window", 1, "mukulita"], ["spelling", 3, "cetana vikacita cetana / chetana vikachita chetana"]],
     "bg-3-37-the-duty-of-a-hu#0361": [["window", 1, "mukulita"], ["spelling", 3, "cetana vikacita cetana / chetana vikachita chetana"]],
     "bg-3-37-the-duty-of-a-hu#0373": [["different", 1, "catur / chatvas"], ["spelling", 1, "manava / manavah"]],
     "bg-3-37-the-duty-of-a-hu#0393": [["spelling", 1, "rajo / raja"]],
     "bg-3-37-the-duty-of-a-hu#0440": [["form", 1, "economics / economic"]],
     "bg-3-37-the-duty-of-a-hu#0480": [["spelling", 1, "bija / beja"]],
     "bg-3-37-the-duty-of-a-hu#0506": [["window", 1, "rama (ElevenLabs's Ram is just after)"]],
     "bg-3-37-the-duty-of-a-hu#0526": [["form", 1, "blasphemes / blasphemies"]],
     "bg-3-37-the-duty-of-a-hu#0535": [["spelling", 1, "rajo / rajas"], ["window", 1, "guna"]],
     "cc-adi-lila-3-19-21-gopi#0259": [["spelling", 1, "bhelo / bhela"]],
     "cc-adi-lila-3-19-21-gopi#0261": [["one-text", 1, "the"], ["spelling", 1, "caitanya / chaitanya"]],
     "cc-adi-lila-3-19-21-gopi#0291": [["spelling", 1, "dase / dasa"]],
     "cc-adi-lila-3-19-21-gopi#0329": [["one-text", 1, "do"], ["spelling", 1, "namo / nama"]],
     "cc-adi-lila-3-19-21-gopi#0333": [["form", 1, "obeisances / obeisance"]],
     "cc-adi-lila-3-19-21-gopi#0419": [["form", 1, "instructions / instruction"]],
     "cc-adi-lila-3-19-21-gopi#0460": [["one-text", 1, "eighteen (ElevenLabs has it twice)"]],
     "cc-adi-lila-3-19-21-gopi#0505": [["joined", 1, "gopala nandana / gopalanandana"], ["one-text", 1, "huh"]],
     "cc-adi-lila-3-19-21-gopi#0507": [["different", 2, "suhrdam sarva / srnvatam sva"]],
     "cc-adi-lila-3-19-21-gopi#0521": [["form", 1, "activity / activities"]],
     "cc-adi-lila-3-19-21-gopi#0540": [["window", 4, "nama prema just before the stop; the scorer's alignment then misses pracara / prachar too"]],
     "cc-adi-lila-3-19-21-gopi#0552": [["spelling", 1, "gaurasundara / gaurasundar"]],
     "cc-adi-lila-3-19-21-gopi#0708": [["spelling", 1, "kaile / koile"]],
     "cc-adi-lila-3-19-21-gopi#0712": [["spelling", 1, "ta / to"]],
     "cc-adi-lila-3-19-21-gopi#0738": [["spelling", 1, "haya / hoy"]],
     "cc-adi-lila-3-19-21-gopi#0798": [["spelling", 1, "haya / hoy"]],
     "cc-adi-lila-3-19-21-gopi#0799": [["spelling", 2, "amsa haite / ansha hoite"]],
     "cc-adi-lila-3-19-21-gopi#0800": [["spelling", 1, "nare / nari"]],
     "cc-adi-lila-4-231-233-un#0280": [["joined", 1, "mrga mada / mrgamada"]],
     "cc-adi-lila-4-256-258-kr#0007": [["spelling", 1, "bharata / bharat"]],
     "cc-adi-lila-4-256-258-kr#0204": [["joined", 2, "mad man / madman"], ["form", 1, "activities / activity"]],
     "cc-adi-lila-7-114-why-lo#0066": [["spelling", 1, "nadrta / anadrto"], ["window", 2, "yusmad anghrayah"]],
     "cc-adi-lila-7-114-why-lo#0078": [["window", 1, "bhasya"]],
     "cc-adi-lila-7-114-why-lo#0137": [["spelling", 1, "vedyah / vedyo"]],
     "cc-adi-lila-7-114-why-lo#0192": [["spelling", 1, "mumuksu / mumukhyo"]],
     "cc-adi-lila-7-114-why-lo#0197": [["spelling", 1, "mumuksu / mumukhyo"]],
     "cc-adi-lila-7-114-why-lo#0202": [["spelling", 1, "mumuksu / mumukhyo"], ["one-text", 1, "the"]],
     "cc-adi-lila-7-114-why-lo#0215": [["joined", 1, "haya / ha i"], ["window", 1, "sarva"]],
     "cc-adi-lila-7-114-why-lo#0256": [["spelling", 1, "saudhah / soudha"]],
     "cc-adi-lila-9-46-a-true-#0142": [["spelling", 1, "uttama / uttam"]],
     "cc-adi-lila-9-46-a-true-#0187": [["spelling", 1, "kaviraj / kaviraja"]],
     "cc-adi-lila-9-46-a-true-#0195": [["spelling", 1, "hana / haiya"]],
     "cc-adi-lila-9-46-a-true-#0196": [["spelling", 1, "labe / lobe"]],
     "cc-adi-lila-9-46-a-true-#0198": [["different", 1, "laying / lying"]],
     "cc-adi-lila-9-46-a-true-#0199": [["spelling", 2, "anye dibe / anya dive"]],
     "cc-adi-lila-9-46-a-true-#0216": [["different", 3, "pasandis / passed on this"]],
     "cc-adi-lila-9-46-a-true-#0350": [["spelling", 1, "yamuna / jamuna"]],
     "cc-adi-lila-9-46-a-true-#0431": [["spelling", 1, "bhajana / bhajan"], ["window", 1, "hari"]],
     "cc-adi-lila-9-46-a-true-#0432": [["spelling", 1, "bhajana / bhajan"], ["window", 1, "hari"]],
     "cc-adi-lila-9-46-a-true-#0559": [["joined", 2, "ho bo / habo"]],
     "evening-darshan-about-bh#0405": [["spelling", 1, "samvit / samvitta"]]
    }
    ```

??? note "`rules.py`: each rule applied to a copy of the tables, and the estimator run on it"

    ```python
    """Scratch: each language's figure under each rule for "both are right", run through the estimator.

    .venv/Scripts/python.exe rules.py <tables folder> <labels.jsonl>

    Nothing is written. The tables are copied in memory, each rule changes the copy's stop rows and
    the lecture rows they add up to (so `eval_estimate.check_adds_up` still guards every change), and
    `eval_estimate.estimate` is run on the copy exactly as the command line runs it.
    """
    import copy
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))
    from scripts import eval_estimate as E  # noqa: E402

    FIGURES = ("english", "sanskrit", "bengali")
    SPELLING = ("spelling", "joined", "window")       # what a "both fine" answer can be right about
    NOT_SPELLING = ("one-text", "form", "different")  # what the button does not cover


    def in_figure(stop: dict) -> bool:
        return (stop["counts_in"] == "lecturer" and stop["settled"] is not None
                and stop["el_errors"] is not None and stop["counted_as"] in FIGURES)


    def apply(tables: dict, labels: dict, rule: str, elsewhere: dict | None = None) -> dict:
        t = copy.deepcopy(tables)
        rows = {(r["lecture"], r["language"]): r for r in t["lectures"]}
        for stop in t["stops"]:
            if not in_figure(stop):
                continue
            row = rows[(stop["lecture"], stop["counted_as"])]
            mine = labels.get((stop["lecture"], stop["stop"]), [])
            if stop["answer"] != "both-right":
                if rule == "E" and elsewhere:
                    off = elsewhere.get((stop["lecture"], stop["stop"]), 0)
                    stop["el_errors"] -= off
                    row["lecturer_el_errors"] -= off
                continue
            if rule == "A":
                off = 0
            elif rule == "B":
                off = stop["el_errors"]
            elif rule in ("C", "E"):
                off = sum(n for kind, n, _ in mine if kind in SPELLING)
            elif rule == "D":
                if any(kind in NOT_SPELLING for kind, _, _ in mine):
                    # Sent back: the answer does not settle what was said, so nothing is settled.
                    row["lecturer_el_words"] -= stop["words_settled"]
                    row["lecturer_el_errors"] -= stop["el_errors"]
                    stop["settled"] = None
                    continue
                off = sum(n for kind, n, _ in mine if kind in SPELLING)
            stop["el_errors"] -= off
            row["lecturer_el_errors"] -= off
        return t


    def show(figure: dict) -> str:
        if figure["rate"] is None:
            return f"no rate ({figure['errors']}/{figure['words']})"
        interval = (f"{100 * figure['low']:.2f} to {100 * figure['high']:.2f}%"
                    if figure["low"] is not None else "no interval")
        return f"{100 * figure['rate']:.2f}% ({interval}), {figure['errors']:,} / {figure['words']:,}"


    def main() -> None:
        tables = E.read_tables(Path(sys.argv[1]))
        labels = {}
        for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
            x = json.loads(line)
            labels[(x["lecture"], x["stop"])] = [tuple(lab) for lab in x["labels"]]
        elsewhere = {}
        if len(sys.argv) > 3:
            for line in Path(sys.argv[3]).read_text(encoding="utf-8").splitlines():
                x = json.loads(line)
                elsewhere[(x["lecture"], x["stop"])] = x["forgiven"]
        out = {}
        for rule in ("A", "B", "C", "D") + (("E",) if elsewhere else ()):
            result = E.estimate(apply(tables, labels, rule, elsewhere), owner_trial="count",
                                claim="these-lectures")
            for entry in result["languages"]:
                if entry["language"] not in FIGURES:
                    continue
                f, w = entry["figure"], entry["whole_lectures_only"]
                out.setdefault(entry["language"], {})[rule] = {
                    "figure": f, "whole": w, "share": entry["words"]["share_in_the_figure"],
                    "nothing_settled_words": entry["words"]["in_stops_with_nothing_settled"]}
                print(f"{rule} {entry['language']:8} {show(f):48} whole: {show(w):44} "
                      f"share {entry['words']['share_in_the_figure']:.1%}")
        Path(sys.argv[2]).with_name("rules_out.json").write_text(json.dumps(out, indent=1),
                                                                 encoding="utf-8")


    if __name__ == "__main__":
        main()
    ```

??? note "`elsewhere.py`: the machine spelling rule, checked against the reading and applied at other stops"

    ```python
    """Scratch: the spelling rule by machine, checked against the reading, then applied at every stop.

    .venv/Scripts/python.exe elsewhere.py <tables folder> <labels.jsonl> <out.jsonl>

    The machine rule forgives only what a fixed table of equal spellings could hold: two words whose
    romanisation skeletons are equal (`transcript_accuracy.skeleton`: sh/s, ch/c, th/t, aa... and
    doubled letters), and words joined or split with the same letters or the same skeleton. It never
    uses the closeness ratio, and it never looks outside the stop.
    """
    import json
    import random
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))
    sys.path.insert(0, str(Path(__file__).parent))
    from classify import charged_blocks  # noqa: E402
    from scripts.transcript_accuracy import skeleton  # noqa: E402

    FIGURES = ("english", "sanskrit", "bengali")


    def machine(settled: str, elevenlabs: str) -> list[tuple[str, int, str]]:
        """What the machine rule forgives in one stop, block by block."""
        out = []
        for said, _, el in charged_blocks(settled, elevenlabs):
            if not said or not el:
                continue
            if len(said) == len(el):
                for a, b in zip(said, el):
                    if skeleton(a) == skeleton(b):
                        out.append(("spelling", 1, f"{a} / {b}"))
            elif "".join(said) == "".join(el) or skeleton("".join(said)) == skeleton("".join(el)):
                out.append(("joined", max(len(said), len(el)), f"{' '.join(said)} / {' '.join(el)}"))
        return out


    def main() -> None:
        folder, labels_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
        read = {}
        for line in labels_path.read_text(encoding="utf-8").splitlines():
            x = json.loads(line)
            read[(x["lecture"], x["stop"])] = x["labels"]
        rows = [json.loads(line) for line in (folder / "stops.jsonl").open(encoding="utf-8")]
        figure = [r for r in rows if r["counts_in"] == "lecturer" and r["settled"] is not None
                  and r["el_errors"] and r["counted_as"] in FIGURES]

        # 1. Against the reading, at the "both fine" stops.
        agree = {"machine_forgives": 0, "of_which_read_as_spelling_or_joined": 0,
                 "read_as_spelling_or_joined": 0, "of_which_machine_forgives": 0}
        wrong = []
        for r in figure:
            if r["answer"] != "both-right":
                continue
            by_machine = sum(n for _, n, _ in machine(r["settled"], r["elevenlabs"]))
            by_reading = sum(n for kind, n, _ in read[(r["lecture"], r["stop"])]
                             if kind in ("spelling", "joined"))
            agree["machine_forgives"] += by_machine
            agree["read_as_spelling_or_joined"] += by_reading
            agree["of_which_read_as_spelling_or_joined"] += min(by_machine, by_reading)
            agree["of_which_machine_forgives"] += min(by_machine, by_reading)
            if by_machine > by_reading:
                wrong.append((r["lecture"][:24], r["stop"], r["published"], r["elevenlabs"],
                              machine(r["settled"], r["elevenlabs"])))
        print("against the reading, at 'both fine' stops:", json.dumps(agree))
        for w in wrong:
            print("  machine forgives more than the reading:", w)

        # 2. Everywhere else.
        tally, forgiven = {}, []
        for r in figure:
            if r["answer"] == "both-right":
                continue
            found = machine(r["settled"], r["elevenlabs"])
            n = sum(k for _, k, _ in found)
            if not n:
                continue
            t = tally.setdefault(r["counted_as"], {}).setdefault(r["answer"], [0, 0])
            t[0] += 1
            t[1] += n
            forgiven.append({"lecture": r["lecture"], "stop": r["stop"], "language": r["counted_as"],
                             "answer": r["answer"], "el_errors": r["el_errors"], "forgiven": n,
                             "published": r["published"], "elevenlabs": r["elevenlabs"],
                             "settled": r["settled"], "found": found})
        print("elsewhere, by language and answer (stops, errors forgiven):", json.dumps(tally))
        out_path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in forgiven) + "\n",
                            encoding="utf-8")
        sample = random.Random(20261209)
        for lang in FIGURES:
            pool = [x for x in forgiven if x["language"] == lang]
            for x in sample.sample(pool, min(len(pool), 8 if lang != "bengali" else 4)):
                print(f"  {lang[:3]} {x['lecture'][:24]}#{x['stop']} {x['answer']:10} e{x['el_errors']} "
                      f"-{x['forgiven']} S[{x['settled']}] E[{x['elevenlabs']}] {x['found']}")


    if __name__ == "__main__":
        main()
    ```

??? note "`stop_context.py`: a reading aid: one stop's versions with times, beside its neighbours"

    ```python
    """Scratch: print one stop's versions with times, and the neighbouring stops' ElevenLabs words.

    .venv/Scripts/python.exe stop_context.py <lecture-prefix> <stop> [<stop> ...]
    """
    import json
    import sys
    from pathlib import Path

    PACKAGES = Path("data/reference/review/packages")


    def package(prefix: str) -> dict:
        folder = next(p for p in sorted(PACKAGES.iterdir()) if p.name.startswith(prefix))
        newest = sorted(folder.glob("v*.json"), key=lambda p: int(p.stem[1:]))[-1]
        return json.loads(newest.read_text(encoding="utf-8"))


    def words(version: dict) -> str:
        return " ".join(f"{w['text']}@{w['start'] if w['start'] is None else round(w['start'], 2)}"
                        for w in version["words"])


    def main() -> None:
        pkg = package(sys.argv[1])
        stops = pkg["stops"]
        index = {s["id"].split("#")[1]: k for k, s in enumerate(stops)}
        ordered = sorted(range(len(stops)), key=lambda k: stops[k]["start"])
        for serial in sys.argv[2:]:
            k = index[serial]
            here = ordered.index(k)
            print(f"===== #{serial}")
            for j in ordered[max(0, here - 2): here + 3]:
                s = stops[j]
                mark = ">>" if j == k else "  "
                print(f"{mark} #{s['id'].split('#')[1]} {s['kind'][:5]} {s['language'][:4]} "
                      f"{s['start']:.2f}-{s['end']:.2f}")
                for v in s["versions"]:
                    extra = ""
                    if j == k:
                        extra = f"\n        before={' '.join(v.get('before', []))} | after={' '.join(v.get('after', []))}"
                    print(f"     {v['source'][:3]}: {words(v)}{extra}")


    if __name__ == "__main__":
        main()
    ```
