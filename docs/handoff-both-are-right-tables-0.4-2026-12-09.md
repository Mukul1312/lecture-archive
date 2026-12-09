# Handoff: "both are right" rules, tables 0.4 (9 December 2026, evening)

Read this first, then `docs/plan-evaluation-dashboard-2026-11-29.md` section 2l ("9 December
2026: 'both are right' decided") and `research/docs/evaluation/both-are-right-2026-12-09.md`.
Branch `import-counts-only-what-was-heard`. **Nothing is pushed, and pushing needs Mukul's word.**

> **Open conflict, check before going on.** At 19:49 another chat wrote to the memory note
> `production-eval-research` a "STRICT-FIRST DECIDED, 2026-12-09 evening" entry, attributed to
> Mukul in chat:
>
> - the review figures use no scorer romanisation allowance and no forgiving rule;
> - the only forgiveness is the word list, each pair accepted by a person;
> - tables 0.5, not built; windows kept for an identical word only;
> - measured: English 5.3%, Sanskrit 62%, Bengali 35.6%.
>
> If that stands, it replaces rule 2 and the charge-back below, and tables 0.4 as built here
> would never be written. This chat stopped before the gate and before any write under
> `data/reference`, and asked Mukul which decision stands.
The repo is public, so keep work projects generic. Commit only my own files, by name.

## 1. The brief (Mukul, verbatim core)

> Build only rules 1, 2, 3, 6 and 7, tests first, as tables 0.4, rebuilt the way 0.3 was. Put the
> word list's mechanism in place but leave it empty, with its version named in the manifest [...]
> Ask me before writing anything under data/reference. The app must read 0.4: it must know any
> new counts_in value (an unknown one raises a KeyError in views.py), and show the forgiven counts
> beside the figure, as rule 1 says. Check it in Chrome. Record it as a new section of the plan,
> commit only your own files by name, and don't push.

Then three more messages:

- **Step B, the English guard.** A pair the rule would take for one word stays charged, marked
  `held` with the English word, when either side holds an ordinary English word.
  - Strict doubling. The word list stays at `data/review/forgiven-words.json`.
  - `accepted_by` holds a role or reviewer id, never a real name.
  - Windows are guarded only where they forgive.
  - SCOWL 2020.12.07 at size 35.
  - `bona fide` stays forgiven, and no words are added to SCOWL.
- **In plan 2s, record the next step (not built): the LLM reader.**
  - It suggests "same word" or "different word" for a held pair, with a reason.
  - A person accepts each suggestion.
  - Only accepted pairs go on the word list, under rule 5's four conditions.
  - The LLM is never called when tables are built.
  - Measure it first on pairs whose answer is known: the 87 read pairs, the look-alikes and the
    six review pairs.
- **Latest (message 5): guard the scorer's allowance too.** Quoted:

  > Apply the guard there too, at every stop, in the review figures only, tests first. Where the
  > import's count accepts a romanisation (the scorer's rescue) and the written word is an
  > ordinary English word, charge it back, marked held, with the English word named. Don't change
  > the bake-off scorer (scripts/transcript_accuracy), so no bake-off figure moves. Expected from
  > your count: Sanskrit: +6 errors behind the figure, about 426 / 1,732 (24.6%); English and
  > Bengali: no change; Odia: 1, outside any figure. If the figures come out like that, go ahead:
  > do the three writes, check the app in Chrome, write 2s, commit by name, and don't push. If
  > anything else moves, stop and report first. [...] In 2s, record that the bake-off scorer has
  > the same allowance, and that changing it is a separate decision because it would move the
  > bake-off's figures.

## 2. Committed (on the branch, unpushed)

- `16a0938` **Rules 1, 2, 3, 6 and 7, the English guard, and tables 0.4.**
  - Files: `scripts/eval_forgiven.py`, `eval_tables`, `eval_estimate`, `eval_app` (views and
    app), `eval_export_sde`, their tests, `data/review/forgiven-words.json` (version 1, empty)
    and the plan 2l.
- `0684d4e` **Step B: SCOWL size 35.**
  - Files: `data/review/english-words/` (`words.txt`, `COPYRIGHT`, `source.json` with its hashes)
    and `.gitattributes` (`data/review/** text eol=lf`).

## 3. Uncommitted: the charge-back (message 5), tests passing

| File | Change |
|---|---|
| `scripts/eval_forgiven.py` | `_charged_blocks` also returns the scorer's rescued pairs. `forgive` makes a `Piece(None, "romanisation", checked, elevenlabs, 1, held=elevenlabs)` for each pair where ElevenLabs's word is in `english.words`, differs from the checked word and is not on the word list. These pieces are listed in `not_recognised` at **every** stop. `Forgiving` gains `forgiven_errors` and `charged_back`, and `errors = import - forgiven + charged_back`. `english=None` is refused at every stop. `SORTS` adds `"romanisation"`. |
| `scripts/eval_tables.py` | New row field `el_errors_charged_back`. `el_errors_forgiven` is now `forgiving.forgiven_errors`. Lecture rows and `LANGUAGE_SUMS` add `lecturer_el_charged_back`. The manifest adds `charged_back_errors`, and `rules.english_guard` gains the charge-back text. Docstring and `main()` print updated. |
| `scripts/eval_estimate.py` | `check_adds_up`: import - forgiven + charged_back = charged, and the romanisation pieces must equal `el_errors_charged_back`. `ADDS_UP` adds `lecturer_el_charged_back`. `not_recognised` gains `charged_back`. Rules text updated. |
| tests | The forgiving tests (48) gain the class `TheScorersAllowanceTests` and `CHARGED_BACK_IN_READINGS`. On the read stops: BG 3.37 #0229 `guna/gun`; #0320 `tri/three`; Cc 9.46 #0216 `bajars/bazaars`, a rest stop. The tables tests (86) gain `test_an_english_word_the_scorer_accepts_is_charged_back_and_counted`. The estimator tests (50) gain two tests. |

`held` counts **include** charged-back pieces: they are marked held too. `charged_back` is the
subset.

Run: `.venv/Scripts/python.exe -m unittest tests.eval_forgiven.test_eval_forgiven
tests.eval_tables.test_eval_tables tests.eval_estimate.test_eval_estimate`. pytest is not in
`.venv`, so use unittest.

## 4. What is left, in order

1. **The app and the Speech Data Explorer export.** Not yet touched for the charge-back.
   - [scripts/eval_app/views.py](../scripts/eval_app/views.py): add "romanisation" to the
     FIELD_HELP wording for "Not recognised, charged". The stop panel's "ElevenLabs's errors"
     line should mention charged back. Check whether any vocabulary check refuses an unknown sort.
   - [scripts/eval_app/app.py](../scripts/eval_app/app.py): the `forgiven_lines` near line 378
     adds ", N held for an English word". Add ", C of them charged back from the scorer's
     allowance" from `not_recognised["charged_back"]`.
   - [scripts/eval_export_sde.py](../scripts/eval_export_sde.py): add an
     `our_errors_charged_back` column.
   - Tests: `tests.eval_app.test_views` and `tests.eval_export_sde.test_eval_export_sde` (111
     before). Run views and the export with `.venv-eval/Scripts/python.exe` if `.venv` lacks
     Dash.
2. **The gate: rebuild in memory, before writing anything.**
   - Adapt `_work/both-are-right-2026-12-09/report_b.py`: point its `SP` sent-back path at
     `_work/...`, and add the `charged_back` counts by language and `counts_in`.
   - Previous figures, with the guard and without the charge-back (`report_b.txt`):

     | Language | Figure | Errors / words | Forgiven | Not recognised |
     |---|---|---|---|---|
     | English | 4.91% | 1,148 / 23,382 | 64 (spelling 42, joined 15, window 7) | 41 (22 held) |
     | Sanskrit | 24.25% | 420 / 1,732 | 72 | 17 (1 held) |
     | Bengali | 21.56% | 144 / 668 | — | 0 held |

     Two Bengali errors are held at timing-in-doubt stops.
   - **Expected now:** Sanskrit 426 / 1,732 (24.6%), with not recognised 23 and held 7, of
     which 6 are charged back. English and Bengali unchanged.
     - The 6 behind the figure: `rajo-guṇa/gun` ×2, `tri-tāpas/three`, `Rāya/ray`, `māna/man`
       and `Rāma/ram`.
     - The 7th Sanskrit one is `bajars/bazaars` at a sent-back stop, outside the figure.
     - Odia: `śata/sat`, 1, outside any figure.
   - Also check that forgiven counts and rule-held pieces are identical to `report_b.txt`. **If
     anything else moves, stop and report to Mukul before any write.**
   - Optional: say whether checking both sides (the guard's usual either-side test) would count
     differently from "ElevenLabs's word is English". Built as his words say: the written word.
3. **The three writes under `data/reference`** (approved only if step 2 matches):
   1. Move tables 0.3, with its estimate and Speech Data Explorer files:
      `data/reference/review/eval/2026-12-07T161906Z/` to
      `data/reference/review/eval-tables-0.3/2026-12-07T161906Z/` (0.2 already lives in
      `eval-tables-0.2/`).
   2. Save `_work/both-are-right-2026-12-09/sent-back-2026-12-09.tsv` (56 rows, sha256
      `ad468425…`) as `data/reference/review/sent-back-2026-12-09.tsv`. The tables' `main()`
      refuses to run without it.
   3. Build 0.4:

      ```
      .venv/Scripts/python.exe -m scripts.eval_tables data/reference/review/exports/2026-12-07T161906Z --source gs://ssggsm-seva-review-dev-exports/exports/2026-12-07T161906Z --count-unknown-as-heard
      .venv/Scripts/python.exe -m scripts.eval_estimate --owner-trial count --claim these-lectures
      .venv/Scripts/python.exe -m scripts.eval_export_sde
      ```

   Then update the older-tables example path in the `app.py` docstring from `eval-tables-0.2` to
   `eval-tables-0.3`, if it names one.
4. **Chrome.**
   - Load the `ui-ux-design` and `chrome-browser` skills first.
   - Start the app in the background:
     `.venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8061`. Port 8060 belongs to
     another chat.
   - Work in a new tab. Check:
     - the Overview's forgiven, held and charged-back line beside each figure;
     - the Stops panel at a forgiven stop, a held stop (`jaya/jay` at arrival-address #0143) and
       a charged-back stop (BG 3.37 #0229 `guna/gun`);
     - a sent-back stop, the Lecture page, the Errors page and the console.
   - Then stop the server and close the tab.
5. **Plan section 2s**, after 2r and before `## 3. Rules that bind this work`. Record:
   - what was built: rules 1, 2, 3, 6 and 7; the empty word list; sent-back; tables 0.4;
   - step B: SCOWL 35, its source, licence and hashes, and the Indic words each size holds
     (35: guru, yoga, jay, pundit; 50 adds karma, mantra, dharma, swami, ashram, avatar,
     nirvana, mi; 60 adds sadhu, ta, tapas; none holds guna, maya, raja, rama, katha, veda,
     sena, sanga or bhajan; bona and fide are in no size up to 60; mi enters at 40);
   - the charge-back and its figures, and the differences from the plan's rules row, explained;
   - strict doubling (`alright`, `kroddha`, `samvit`);
   - the #0065 rest difference;
   - the #0204 fix: held pieces now cost what they would cost forgiven, so the guard changes no
     sorting;
   - that `bona fide` stays forgiven;
   - **that the bake-off scorer has the same allowance, and changing it is a separate decision**;
   - the LLM-reader next step, as in section 1;
   - files, tests and manual testing steps.
6. **Commit my files by name. Don't push.** Then update the memory note
   `production-eval-research`.

## 5. Practical notes

- **Line endings.** Working-tree files are CRLF (`core.autocrlf=true`), and the Edit tool copes.
  For scripted edits, `_work/both-are-right-2026-12-09/tools/subst.py FILE EDITS.py` applies
  exact replacements and keeps the line endings. Never write with `Path.write_text`: on Windows
  it turns `\n` into CRLF.
- **Unicode in the console.** Prefix Python one-liners that print diacritics with
  `PYTHONIOENCODING=utf-8`, or cp1252 fails.
- **The bake-off scorer** `scripts/transcript_accuracy.py` must not change.
- **Copies of the scratchpad work** are in the git-ignored
  `_work/both-are-right-2026-12-09/`: the sent-back TSV, the report and trial scripts, the
  SCOWL zip and the edit files.
