# Plan — ask every agreed piece in the review app (2026-10-31)

**For:** a new session that builds this. Read this file first, then
[the agreement-checking handoff](handoff-agreement-checking-2026-10-31.md) and
[ADR-0017](decisions/0017-accuracy-is-measured-against-what-was-said.md).

**Status:** planned, nothing built. Mukul decided on 31 October 2026 to do parts A and B below.
Every figure was measured on 31 October 2026.

---

## 0. The goal

Where the published transcript and ElevenLabs **agree**, nobody listens today, and both can be
wrong together. Mukul will listen to **every** agreed piece on seven lectures, so that we learn:

1. how often both texts are really wrong together, per language, on archive lectures;
2. where those errors sit (beside Sanskrit words, where ElevenLabs was unsure, near
   disagreements);
3. later: how small a sampled check on every other lecture can be and still give the right
   answer, and whether correcting every lecture is affordable or only measuring.

Melbourne cannot do this job. Its original subtitles differ from the verified text at only 21
of 6,505 words, and 16 of those are one unspoken "Do" in "Do you understand?".

## 1. Who does what (DDD)

Mukul's ruling, 31 October 2026: the review happens **in the review app**, not in this
repository. Using `scripts/reference_editor` (built for Melbourne before the app existed) would
put reviewing back into `lecture-archive`.

| Owner | Responsibility in this plan |
|---|---|
| `lecture-archive` (this repository) | Which pieces are asked (the packages), the format and its rules, and what answers mean (the import) |
| `review-assistance` (the app) | Showing questions, playing audio, recording answers, carrying answers over to a new package version. **Not changed from here.** |
| Mukul | Commits, uploading to the bucket, listening |

## 2. Facts this plan rests on

| Fact | Where |
|---|---|
| An agreement sample must carry **two versions with identical text**, punctuation included | schema `lecture-review-package.schema.json` (`minItems: 2`), rule P7 in `review_contract.py` line 192 |
| Agreed words whose text is exactly identical in both sources: **English 81%, Sanskrit 4%, Bengali 7%** (five published packages; approximate, whole-lecture matching) | measured 31 Oct |
| Today only agreed text more than 3 s from every other stop can be sampled: **19%** of agreed English | handoff §3.2; `out_of_earshot`, `review_package.py` line 455 |
| The schema already allows version 2 (`version` ≥ 1, id `…/v<n>`) | schema `package.version` |
| **Answers carry over** when a later version keeps a stop's id (agreed 29 Oct). Rule C3 lets the app's list name a record from an earlier version. `answer_rules` checks each record against the version it names | `contracts/review/README.md`, rule C3 and "Versioning"; `review_contract.py` line 229 |
| **The order for a change the app must newly support** (31 Oct): example and commit here → the app re-pins and its tests fail on the new example → the app ships → only then upload. A first republished package counts as such a change | `contracts/review/README.md`, "Versioning" |
| The builder can take a version (`build(slug, manifest_path, version=1)`, line 657), but `main` always writes `v1.json` (line 1003) | `review_package.py` |
| Publishing already names objects by version (`object_name`, line 37) and refuses to overwrite, but `main` only reads `v1.json` (line 119) | `review_publish.py` |
| The import gives `answer_rules` only the one package it was handed (line 119), so a carried-over v1 record on a v2 package would fail A1 | `review_import.py` |
| The import counts every stop-less published word in a finished span as **checked and correct** (lines 134–154) | `review_import.py` |
| The builder's "Stop ids" row says it will not make a v2 | `docs/review-packages.md`, "How the builder chooses stops" |
| The five published packages and their SHA-256 | `docs/review-packages.md`, "Published packages" |
| What the app understands is recorded in its `contracts/review.pin.json` (commit + every file's hash), not in any note | `../review-assistance/contracts/review.pin.json` |

How much text there is:

| Lecture | Published? | Audio in spans | Agreed words | Stops now |
|---|---|---:|---:|---:|
| Arrival address | yes | 8 min | 528 | 143 |
| BG 3.37 Brisbane | yes | 49 min | 4,180 | 640 |
| Cc. Ādi 7.114 | yes | 23 min | 2,215 | 276 |
| Cc. Ādi 9.46 | yes | 32 min | 2,242 | 726 |
| Evening darshan | yes | 39 min | 3,792 | 773 |
| Arrival class | no | 21 min | 1,730 | 420 |
| Cc. Ādi 4.256 | no | 21 min | 1,458 | 580 |
| **Total** | | **193 min** | **16,145** | **3,558** |

A rough guess at the new questions: about 81% of the English is exactly identical, in pieces of
about 5–6 words, so **about 2,300 new stops** in all. At about ten seconds each, that is roughly
six to seven hours of listening. The builder will report the exact counts.

## 3. The rule: what "every agreed piece" means

- **An agreed word** is a published word inside a trustworthy span, with a time, that belongs to
  no stop.
- **A piece** is a run of agreed words where both sources wrote exactly the same text (NFC,
  punctuation and case included). A piece:
  - holds at most 6 words;
  - is in one language, never `unknown`;
  - never crosses a span edge or a language change;
  - never includes a word, published or ElevenLabs, that belongs to another stop.

  The last piece of a run may be shorter. Every exactly-identical agreed word belongs to
  exactly one piece.
- **Every piece becomes an `agreement-sample` stop.** The kind is unchanged, so this is format
  1.0.
- **There is no 3-second rule in this mode.** Instead, a piece's `before` and `after` context
  words stop at the first word that belongs to a `word-disagreement` or `verse-check` stop, in
  both versions. This way the context never shows which version of a disagreement is the
  published one. Words of other agreement pieces may appear as context, because they are the
  same in both texts and reveal nothing. The clip is the usual `clip()` and may overlap other
  stops' clips. Audio does not reveal which text is published.
- **Left unasked, and reported as unchecked (§6), never as correct:**
  - agreed words that match only after folding (spelling, punctuation, case, contractions:
    English about 19%, Sanskrit about 96%);
  - untimed published words;
  - published words inside disagreements too long to ask (over `MAX_STOP_WORDS`).
- **Known limit, to write into the contract.** When every agreed piece is asked, a single-text
  stop inside a span is almost always agreed text, and reviewers may learn to confirm it too
  easily. This is not measured. Measuring it is later work (§7).

**Keep the old mode.** Random sampling with the 3-second rule stays the builder's default, and
its tests stay as they are, including
`test_an_agreement_sample_is_out_of_earshot_of_every_other_stop` and
`test_agreement_samples_come_only_from_exactly_identical_text`. The new mode is a separate
option. Do not delete, skip or weaken any test (AGENTS.md).

## 4. Part A — the two unpublished lectures

`arrival-class-only-a-dear-devotee-can-make-the-lord-appear-new-mayapur` and
`cc-adi-lila-4-256-258-krishna-becomes-a-disciple-of-radharani-bhubaneswar`. Neither was
published, so their ids were never used and they stay **version 1**.

1. **Test first:** a function that cuts pieces covers every exactly-identical agreed word
   exactly once. It splits at a language change, a span edge and another stop's words (on both
   sides). It holds no more than 6 words, never `unknown`, never untimed.
2. **Test first:** context words stop at a disagreement's or a verse check's words.
3. **Build the option** (for example `--every-agreed-piece`) and a test that a small package
   with pieces next to disagreements passes the schema and P1–P10.
4. **Before overwriting:** note the SHA-256 of the two existing local `v1.json` files in the
   session report, and confirm neither is in the bucket.
5. **Build both and report:** pieces, words covered by language, and words left unchecked, by
   reason.

## 5. Part B — the five published lectures, as version 2

**Never rebuild v1.** The code has changed since `213f1d4`, so a rebuild could produce different
stops. Start from the published bytes.

1. **Read** `data/reference/review/packages/<slug>/v1.json`. Refuse unless its SHA-256 equals the
   README table.
2. **Check the inputs are unchanged.** Re-hash every input v1 names in `producer.inputs`, and
   refuse if any differs. Otherwise the new pieces' text and times might not fit v1's
   transcript.
3. **Make v2 = v1 plus new agreement stops:**
   - every v1 stop kept **byte for byte**, under its id, including its random agreement samples;
   - one new `agreement-sample` stop for every exactly-identical agreed piece (§3) not already in
     a v1 stop;
   - new ids continue after v1's highest serial. Ids are then no longer in timeline order. The
     `stops` array still is (P4);
   - transcript words identical, except that `stop` goes from null to the new id on the words a
     new piece covers;
   - `package.version` 2, id `<lecture>/v2`, a new `published_at`, `producer.revision` at
     HEAD;
   - `producer.notes` say: "Republishes v1 (SHA-256 …), keeping its N stops unchanged; adds M
     agreement stops, one for every agreed piece where both texts are exactly the same";
   - audio, spans, `untranscribed`, `alignment_check` and `lecture` identical to v1.
4. **A new rule, test first** (for example P11, `republish_rules(previous, current)` in
   `review_contract.py`):
   - same lecture;
   - version is the previous version plus 1;
   - every earlier stop is present and unchanged under its id;
   - no new id was used before;
   - the transcript differs only in `stop`, and only on words that had none.

   Break each condition once in a test. Add one valid and one invalid republished example to
   `contracts/review/examples/` (the README says none exists yet).
5. **Write** `packages/<slug>/v2.json`; `v1.json` is never touched. Use a new entry point (a
   `--republish` option or `scripts/review_republish.py`), so `main`'s v1 path is unchanged.
6. **Publishing:** let `review_publish` publish a named local version. It already refuses
   overwrites.
7. **The documents.** Since 31 October 2026 the contract README holds only the agreement, and
   `lecture-archive`'s own notes are in `docs/review-packages.md`.
   - The contract README (`contracts/review/`) gets:
     - the new rule;
     - the known limit from §3, under "Keeping the order blind";
     - the republished examples. These are step 1 of the change order in "Versioning", and
       they are the handoff to the app.
   - `docs/review-packages.md` gets:
     - the "Stop ids" row: new stops in a later version take serials after the previous
       version's highest;
     - the "every agreed piece" mode, in the builder table;
     - v2 rows in the published table, after upload.

## 6. The import (needed by both parts)

1. **Test first:** an export holding a v1 record carried over onto a v2 package imports. The
   import loads every local version of the lecture's package and passes them all to
   `answer_rules`.
2. **Test first:** a stop-less published word is never counted as checked or as correct. This
   makes `checked_share` honest. It also stops counting too-long disagreements as agreed and
   correct.
3. **Test first:** for agreement stops, report per language the words checked and the word
   errors, using `version_errors` against the settled text, beside today's
   `{stops, both_wrong}`. Those word errors are "both wrong together", because both versions
   are the same text.
4. **Not in scope:** the spelling-forgiveness fault (`Gour`/`Gaur` costs 1, `Kṛṣṇa`/`Krishna`
   costs 0). ADR-0017 §7 leaves undecided which spellings count as equal.

## 7. Later, not in this session

- A **format 1.1 proposal** so that pieces matching only after folding can be asked too (19% of
  English, about 96% of Sanskrit), for example an agreement stop that carries only the published
  version. `lecture-archive` drafts it; `review-assistance` adopts it before any package uses it.
- When answers arrive:
  - the real "both wrong together" rate per lecture and language;
  - which signals predict it;
  - simulated sampling plans, to size the cheap check for every other lecture;
  - then measure-or-correct, decided from that evidence.
- A second reviewer on a random subset, to measure what a reviewer misses when shown one text.
- Re-measure `research/docs/transcription/where-every-word-stands.md` and add a change-log line.

## 8. Rules that bind

- ADR-0017: accuracy is measured against what was said, per language. The published text is
  never the yardstick, and answers are never applied to it.
- AGENTS.md: risk-based TDD in small vertical slices; run only the affected test modules
  (`tests/review_package`, `tests/review_contract`, `tests/review_import`); give simple manual
  testing steps; report design, code, passing tests and commits as separate kinds of progress.
  DDD + TDD only, with no mutation testing or extra review rounds.
- The five published v1 packages never change.
- Trial answers (`by.id = mukul`, dev project) are never applied to any text.
- Commits and uploads only with Mukul's OK. Packages built from uncommitted code are DRAFT, and
  the upload refuses them.
- `review-assistance` is not changed from this repository.

## 9. Checkpoints with Mukul

1. Part A built as DRAFT. Show the counts, then ask before committing and rebuilding.
2. Part B's five v2 packages built and passing the republish rule. Show the counts, then ask
   before committing.
3. Write a short note for the `review-assistance` session. It needs to:
   - re-pin the contract folder at the commit holding this work. On 31 October its pin was
     `d95d285`, and its schemas were identical to this repository's; only the README differed;
   - update its own `docs/data-from-lecture-archive.md`. It says the published hashes are "in
     the table at the top of the pinned README" and points at "How lecture-archive builds a
     package" there. Both moved to `lecture-archive`'s `docs/review-packages.md` on 31 October,
     and the README now points there;
   - make its tests pass on the new republished examples;
   - load v2 packages;
   - carry answers over by stop id, as agreed on 29 October.
4. Ask before uploading (an outward-facing step), in this order:
   - Part A's two packages may go up at any time;
   - **Part B's v2 packages go up only after the app has shipped v2 loading and carry-over.**
     Before that, reviewers might be asked the v1 questions a second time. Confirm it from
     the app's `contracts/review.pin.json` (pinned at this work's commit or later), not from a
     note.
