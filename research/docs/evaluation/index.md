# Evaluation

**The question.** The archive's target is transcripts that are about 95% accurate in each
language, measured against what was said (ADR-0017). What has to be true before that sentence
can be written about any lecture, and which outside tools and methods help get there?

This topic was researched on 29 November 2026 from four inputs Mukul named (the Voice AI
interview handbook, the `asr_eval` library, Label Studio, and another evaluation project of
his), from 68 papers and reports, and from three measurements made on this
repository's own scorer. Nothing here is built. Every recommendation is a proposal.

## The answer, as it stands on 2026-11-29

**No accuracy figure can be published yet, and the scorer is no longer the main reason.** The
review already hears every disagreement, and since 31 October it can hear every agreed piece.
What is missing is four measurements and one definition:

| Missing | Why it blocks the claim | Evidence |
|---|---|---|
| **What a reviewer misses** when shown one text and asked "is this right?" | Agreed pieces are 86% of the English. The trial found 6 wrong words in 2,615 there, but that counts what was noticed, not what was there | [Check 3](instrument-checks-2026-11-29.md#3-places-where-both-texts-agree); no paper measures this for trained reviewers (S-D gap 5) |
| **Whether two reviewers agree** | Two careful professional transcribers differ on 1.3% of words on broadcast news and 4.1 to 4.5% on conversation. A 5% target sits beside that floor, and ours is unmeasured because no stop is reviewed twice | S-D21, checked at source |
| **What neither text wrote down** | Speech missing from both the published text and ElevenLabs is never put in front of anyone. An estimate cannot cover text that had no chance of being checked | S-D11, S-D7 |
| **Lectures chosen at random** | The ten published lectures were picked for availability and for Sanskrit and Bengali density. They support a claim about those ten, not about the archive | [Statistics](evidence-notes-2026-11-29.md#5-the-statistics-of-an-accuracy-claim) |
| **One definition of an error** | The bake-off scorer leaves extra words out of each language's rate, and the review import counts them. On Melbourne that is 10.7% against 14.8% for the same output | [Check 2](instrument-checks-2026-11-29.md#2-extra-words-are-charged-to-no-language) |

**What "production grade" means here.** A figure that someone outside the project could check:
the error is defined once, the share of words actually heard is stated, the figure carries an
interval, the disagreement between reviewers is printed beside it, and it can be recomputed
from inputs named by their hashes. The archive already has the last of these. The review
packages, answers and results are all bound by SHA-256.

## What to take from each of the four inputs

| Input | Take | Leave |
|---|---|---|
| **Handbook** | Its checklist of what an evaluation report holds. Of 20 items, the archive has 4, has 10 in part and lacks 6 ([the table](evidence-notes-2026-11-29.md#1-the-handbooks-terms-against-this-archive)) | Its numbers. The file says they are rules of thumb |
| **`asr_eval`** | Three ideas: a notation for "either spelling is right" and "this word is optional"; charging a wrong word to the reference word it most resembles; one table showing several systems against one reference | The package as the source of a headline number. It cannot align an hour-long lecture, divides by a non-standard word count, and has one maintainer |
| **Label Studio** | Nothing for the review team. Possibly a local, owner-only tool for transcribing short random windows from scratch | The free edition has no reviewer agreement, no review roles and no Google sign-in, and its vendor lists audio over 30 minutes as a known limit |
| **Another evaluation project** | Its controls: say "disagreement" until a reference is frozen; fix the list of cases before any output arrives; record which system seeded a reference; treat the recording as the independent unit | Its scale |

The detail and the sources are in [the evidence notes](evidence-notes-2026-11-29.md).

## What the evaluation should measure

One headline figure and six things reported beside it. Each row says what it needs that does
not exist yet.

| Measure | Definition | Why it earns a place | Needs |
|---|---|---|---|
| **Per-language word error rate** (headline) | Wrong, missing and extra words, divided by words spoken, pooled over lectures; one figure each for English, Sanskrit and Bengali | ADR-0017 | Extra words charged to a language; a standard alignment |
| **The same, forgiving false starts and repeats** | As above, with refrains, false starts and repeated words made optional | On two public sets the same recogniser moved from 8.0% to 12.3% and from 7.7% to 14.6% when only the reference style changed, and the ranking of two systems flipped (S-E1) | Mukul's decision: ADR-0017 keeps strict verbatim as the yardstick, and this would be a second, labelled figure |
| **Character error rate for Sanskrit and Bengali** | The same count over letters | A Sanskrit system scored 21.9% by words and 3.1% by letters on the same output; about 4 points were words joined or split (S-E10). Check 2 shows the same on Melbourne | A frozen table of spellings that count as equal |
| **Key-term error** | Error on a fixed list of names and terms, beside error on all other words, with wrongly inserted key terms counted | Rare words run 4 to 6 times the common-word error and vanish in the average (S-E20); person names ran 42 to 52% against 11 to 18% overall (S-E7). Recall alone rewards a system that sprays the supplied list (S-E21), and ElevenLabs is given a keyterm list | The list fixed before scoring |
| **Invention and omission** | Words written where a reviewer heard no lecturer speech, per audio minute; runs of missing words over a set length; repeated five-word runs | Papers count hallucination per clip, never per hour of long audio, and none covers chanting: the largest study removed all music (S-E18) | Nothing new: single-version stops and "not the lecturer" answers already hold the first |
| **Verse identification** | Each quoted verse is one item: found correctly, found wrongly, or missed | A verse is retrieved, not transcribed, so its words stand or fall together (S-D2); `verse_truth.json` is the test set | Nothing new |
| **Word timing** | Share of words within 50, 100, 200 and 500 ms of a hand-marked onset, with the median **and** the mean | On long recordings one aligner's mean error was 11.7 s while its median was 30 ms (S-E23). A median alone hides the drift that breaks a read-along page | About 100 hand-marked onsets, owed since September |

**Not adopted: any meaning-based score.** The best embedding metric explains about a third of
human judgement on ten-word English utterances (S-E27), and the one rubric with high agreement
forgives a wrong proper name that looks like a spelling variant (S-E28). None is validated on
long lectures or on quoted scripture. ADR-0017's rejection stands.

## How the figure should be computed

In plain terms, from the survey-sampling sources (S-D6, S-D10, S-D11) applied to stops:

1. **Every piece of a lecture has a known chance of being heard.** A disagreement stop has
   chance 1. An agreed piece has chance 1 where every piece is asked, and the sampling fraction
   where pieces are sampled. Text with no chance is outside the claim and is reported as a share
   of words, never counted as right.
2. **Errors and words are both weighted up** by one over that chance, lecture by lecture, and
   the rate is total errors over total words spoken. The word total comes from what reviewers
   heard, not from either transcript.
3. **The interval treats the lecture as the unit.** Words inside one lecture are one tape, one
   room and one day. Treating words as independent made published intervals 2 to 4 times too
   narrow (S-D1, S-D4). `scripts/span_score.py` already resamples lectures; with ten lectures a
   t-interval with the per-lecture figures shown is the safer form (S-D10; no source tests
   resampling with fewer than 20 units).
4. **Two claims need different amounts of work.**
    - *These lectures* are at most 5% wrong: possible with ten lectures once every piece is
      answered. What remains is reviewer error.
    - *The archive's transcripts* are at most 5% wrong: needs lectures drawn at random, and the
      number depends on how much lectures differ. If lectures differ by 2 points, about 13 are
      needed to certify 5% when 4% is observed; by 3 points, about 27 (S-D, worked note 6.4).
      That spread has not been measured for the finished text.
5. **Sanskrit and Bengali get counts and intervals, not a pass mark, for now.** Their words
   are few and arrive in verses, so the effective sample is closer to the number of quotations
   than the number of words.

## Where the review stands

As far as this repository can see, on 29 November 2026:

- **In the newest export, no lecture is completely reviewed.** That export is from 3 November.
  In it, 4 of 7 lectures are started and 1,259 of 7,302 stops are answered (17%).
- **The review app itself shows far more.** On 29 November Mukul's screen showed five of the ten
  lectures with every stop answered, a sixth at 1,244 of 1,247, and four in progress. None of
  that has been exported, so none of it is measured here yet.
- **Almost all of those answers are the owner's trial.** 1,320 of 1,389 answer records are the
  owner's, 68 are reviewers', 1 is a supervisor's.
- **What the team has answered since 3 November is not visible here.** Ten lectures are now
  published, and reviewers have been working in the app, but answers reach this repository only
  when the review app makes an export, and it has made none since.

## What to do first

Ordered so that each step is small and needs the least of anyone's time.

1. **Look at the results that exist.** *Added the same day, after Mukul pointed out that this
   list had no way to see results; a first version is built.* `scripts/review_dashboard.py`
   turns an export into one page: how far each lecture has got, the words heard in each
   language, the places where both texts agree, language corrections, and every stop where
   ElevenLabs was wrong, listed to be read. It shows counts and per-lecture figures and never one
   pooled accuracy. It needs a fresh export from the review app to show anything new.
   Mukul judged it far from the evaluation these docs define, which it is: it is a progress
   view. What the evaluation dashboard should be built on is decided in
   [a separate page](dashboard-options-2026-11-29.md): our own results layer and a local app,
   borrowing from existing tools and adopting none. Two of those tools are fed as second
   viewers. The build plan is `docs/plan-evaluation-dashboard-2026-11-29.md`. On 8 December
   MeetEval's viewer was seen working and judged the wrong fit for a whole-lecture view; a
   page of our own is proposed instead ([the page](lecture-view-2026-12-08.md)).
2. **Make the two instruments agree.** Charge extra words to a language in the bake-off
   scorer, and report a minimum-edit-distance rate beside the current one. Code and tests in
   this repository only.
3. **Listen to 30 of Melbourne's 121 "only ElevenLabs heard this" stretches.** About fifteen
   minutes. It decides whether Melbourne is verbatim enough to test anything against, and it
   yields the written rule for refrains, false starts and repeats.
4. **Run the review method on Melbourne with the answers already known.** Build a package from
   Melbourne's original subtitles and ElevenLabs, answer every stop from the verified text by
   program, and compare the estimate with the true figure. ADR-0017 proposed this; it is not
   built. It tests the estimator without a reviewer.
5. **Measure what reviewers miss and whether they agree.** Either the same stops go to two
   people for a share of each lecture, or Melbourne is reviewed blind in the app. Both need a
   change in `review-assistance`.
6. **Add the estimator and its interval to the import**, with the share of words outside the
   claim printed beside every figure. The results page then gains the per-language estimate.

## Decisions that are Mukul's

- **Which claim comes first:** these lectures, or the archive. The second needs a random draw of
  lectures before more are built.
- **Whether a second, disfluency-forgiving figure is published** beside the strict one.
- **Whether some stops may be reviewed twice.** The requirements say no stop is reviewed twice
  and one answer is accepted. Reviewer agreement cannot be measured under that rule.
- **Which spellings count as equal.** Open since ADR-0017, and **decided on 9 December 2026.** All
  191 "both are right" stops that charge ElevenLabs an error were read and sorted, with each
  language's figure under five rules. Mukul then chose a rule guarded by the verse finder at
  "both fine" stops, and a word list forgiven at every stop, with four conditions for an entry
  ([the page](both-are-right-2026-12-09.md#decided-9-december-2026)). Not built yet.
- **Which answers count as real.** The team is reviewing in the app's development project, and
  the import marks every answer from it as a trial.

## What this research does not establish

- **Nothing was measured on Indian-accented lecture speech with quoted Sanskrit by anyone else.**
  Every outside figure is carried over from other speech, and is labelled so in the notes.
- **The reviewer-miss rate is unknown everywhere.** No paper found measures how often a trained
  reviewer passes an error in text shown as agreed.
- **Label Studio was not run on archive audio.** Its limits are from documentation, source code
  and user reports.
- **`asr_eval` was run only on toy inputs.** Its cost on a full lecture is extrapolated from
  runs of 200 to 800 words.
- **One research branch stopped before assembling its write-up.** Its notes on all six of its
  questions were saved and are used here. See [sources and links](sources-and-links-2026-11-29.md).
- **Most links the searches returned were never opened.** Of 327 links returned or asked for,
  111 were opened. The rest were seen only as search excerpts, or not at all. All 327 are listed
  in [every link the tools returned](link-audit-2026-11-29.md).

## Pages

- [Three checks on our own scorer](instrument-checks-2026-11-29.md): measured here.
- [Evidence notes](evidence-notes-2026-11-29.md): what each source says, with locators.
- [Sources and links](sources-and-links-2026-11-29.md): what was read, how fully, and what failed.
- [Every link the tools returned](link-audit-2026-11-29.md): all 327, including those never opened.
- [What to build the evaluation dashboard on](dashboard-options-2026-11-29.md): three existing
  tools read at source, and why none is adopted. Its own
  [link list](link-audit-dashboard-2026-11-29.md) has 29 links.
- [What another evaluation project's research tells this evaluation](insights-from-another-evaluation-2026-12-07.md):
  added 7 December 2026. What a second project's research on frameworks, trackers, speech
  scoring tools and statistics carries over to this one. Second-hand, and labelled so.
- [Which AWS services could serve this evaluation](aws-services-2026-12-07.md): added
  7 December 2026. Eight services read at AWS's own pages; none can be the evaluation. Its
  [link list](link-audit-aws-2026-12-07.md) has 123 links, 52 of them opened.
- [A whole-lecture view: MeetEval or our own page](lecture-view-2026-12-08.md): added
  8 December 2026. What one stop measures, errors that exist only between stops, MeetEval seen
  working in Chrome, the Lecture page proposed instead, why forking MeetEval is not easier, and
  what evidence each open decision needs. Its
  [link list](link-audit-lecture-view-2026-12-08.md) has 11 links, 8 of them opened.
- [Evidence for the whole-lecture view](lecture-view-evidence-2026-12-08.md): added
  8 December 2026. Decisions 2 to 7 measured: stops overlapping in time and the double count
  (37 to 61 English errors charged twice to ElevenLabs), never-asked words (45% of the Sanskrit
  text), missing context, how other viewers lay out a recording, MeetEval's notebook (does not
  run), and where the audio is. Its [link list](link-audit-lecture-view-evidence-2026-12-08.md)
  has 21 links, all opened.
- ["Both are right": what differs, and what ElevenLabs is charged](both-are-right-2026-12-09.md):
  added 9 December 2026. All 191 "both fine" stops that charge ElevenLabs an error, read and
  sorted. 72 to 100% of those errors are spelling, joining or a word ElevenLabs wrote just
  outside the stop; the rest differ by more than spelling. Each language's figure under five
  rules, from English 4.72% to 5.41% and Sanskrit 22.83% to 29.97%. Mukul's decision, the same
  day, gives English 4.77% and Sanskrit 24.08%. Measured on this repository's tables; no outside
  sources.
