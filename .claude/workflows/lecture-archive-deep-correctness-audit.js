export const meta = {
  name: 'lecture-archive-deep-correctness-audit',
  description: 'Deep second-pass audit: measurement integrity, reproducibility, import graph truth, data integrity, and hidden risk in the lecture-archive repo',
  phases: [
    { title: 'Deep dive', detail: '16 investigations: read the live pipeline code, trace published figures, build the real import graph, audit data and tests' },
    { title: 'Verify', detail: 'perspective-diverse adversarial verification; 3 lenses on correctness findings, 1 on the rest' },
    { title: 'Critique', detail: 'completeness critic + cross-cutting hazard pass' },
    { title: 'Synthesize', detail: 'ranked findings with reproductions, and what to do about each' },
  ],
}

const REPO = 'C:/Users/Mukul/code/personal-projects/lecture-archive'

const BASE = `
REPO: ${REPO}  (git bash: /c/Users/Mukul/code/personal-projects/lecture-archive)
A private research repo for the Gour Govinda Swami lecture archive: transcription, forced alignment,
accuracy scoring, audio enhancement, and superseded voice-clone experiments. Solo developer on Windows.

=== A FIRST AUDIT ALREADY RAN. THESE FACTS ARE ESTABLISHED AND INDEPENDENTLY RE-VERIFIED. DO NOT REDO THEM. ===
- Layout: scripts/ = 153 modules / 30,472 lines (91 flat files / 16,368 lines + 4 packages: hi, youtube_enhance,
  reference_editor, ggsm_transcription). src/heritage_production is SHELVED. tests/ has 11 roots,
  615 active tests + ~655 shelved. No CI, no linter, no pytest config, 7 requirements files, 5 venvs.
- docs/decisions/0003-archive-research-scripts.md is the only ADR still "Proposed": it decides to archive
  85 files / 12,819 lines into scripts/_archive/ (which does not exist). ADR-0013 moved narration to a separate
  narrator-voice repo; 28 of 56 docs/ markdown files are that narration history.
- git: .git = 2.05 GiB. 528 tracked files match a current .gitignore rule (495 under data/out, 11 data/hi,
  2 data/lectures, 17 .firecrawl, 1 .pyc). data/out tracked content is ENTIRELY under data/out/lecture1/
  (486 .wav, 9 .jsonl, 9 .json, 5 .png, 4 .html, 3 .js, 2 .tsv, 1 .txt).
- Hazards found: 18 files under scripts/ call shutil.rmtree, 16 with a position-dependent
  ROOT = Path(__file__).resolve().parent.parent (hi/ uses parents[2]). Five modules load siblings via
  importlib spec_from_file_location (build_blind_clone_ab.py:43, build_clone_compare.py:34,
  build_pretest_gallery.py:28, eval_metrics.py:46, score_funnel.py:60), defeating grep-based census.
  scripts/youtube_enhance/gates.py:14 imports scripts.voice_quality; youtube_enhance/diagnostics.py:22
  imports scripts.enhance_diagnose. So the tested package depends on the flat tree.
- Environments: .venv has torchaudio 2.0.2 (no torchaudio.functional.forced_align);
  .venv-indic has 2.11.0 and is the ONLY env where tests/forced_align passes (63/63 vs 17 errors).
  .venv-indic is described by no requirements file.
- Data: 99 lecture dirs on disk, 100 MIRROR.json entries, 112 lecture_triage.tsv rows. MIRROR.json publishes
  usable:78, total_words:318571. TWO duplicate recordings confirmed by byte-identical audio:
  only-he-can-lead-you / only-he-can-lead-you-bhubaneswar (both 24,500,393 B, both aid 1143, identical transcript)
  and cc-adi-lila-9-49-51-...-chaitanya-... (aid 863, transcript 29,760 ch) /
  ccadi9-49-51-...-caitanya-... (aid 1652, transcript 45,901 ch) - both 108,967,377 B. So "78 of 100" is inflated.
- Secrets clean: .env.local and .hf_token both have 0 commits in git log --all. .hf_token is 0 bytes.
- Working tree right now: 38 untracked entries, 2 modified (data/lectures/MIRROR.json and one meta.json).

=== WHAT THIS SECOND PASS IS FOR ===
The first pass was breadth-first on LAYOUT. This pass is depth-first on CORRECTNESS, REPRODUCIBILITY and
HIDDEN RISK. Do NOT return directory-naming opinions, do not re-litigate tooling choices, do not propose
reorganizations. READ THE ACTUAL CODE, RUN IT WHERE YOU SAFELY CAN, AND TRACE REAL NUMBERS.

PROJECT CORRECTNESS RULES (from AGENTS.md, which you also received directly) - these are the invariants
that matter most, and a violation of one of them is a top-severity finding:
- Sanskrit and Bengali are DIFFERENT languages and must be measured apart. The Indic track counts any
  diacritic-marked word and Bengali transliteration carries as many as Sanskrit, so a combined figure hides
  which system is best. Getting this wrong once produced a COMPLETELY INVERTED result.
- A transcript carries writing that was never spoken (speaker labels like "Gour Govinda Swami:", bracketed
  editorial text like [verse], [?], [Srimad Bhagavatam 5.5.8]) and it MUST be removed before text is scored
  or aligned. Scoring charges them to the machine as errors it never made; forced alignment cannot decline a
  word so it finds them anyway in audio belonging to their neighbours, which are then placed wrongly too.
- Timings must be CHECKED, never assumed. A word placed before the word before it, or past the end of the
  recording, produces a read-along page that highlights the wrong line and reports nothing.
- Agreement with another system is NOT accuracy. Always say which one a figure is.
- Never gate on the _work/ 1985 transcripts - they cannot be reproduced by anyone.

SAFETY RULES FOR YOU:
- READ-ONLY on git history and on data. Never run git filter-repo, git rm, git clean, git checkout,
  git reset, git stash, or any push. Never delete or move a file. Never run a script that calls
  shutil.rmtree - 18 of them do; read them instead.
- You MAY run read-only analysis: python -c snippets, pytest on existing tests, reading files, git log/grep/show.
- If you must execute a repo script to verify behaviour, prefer importing its pure functions in a
  python -c snippet over running its __main__.
- Write any scratch files ONLY under the system temp scratchpad, never into the repo.

EVERY finding must carry a REPRODUCTION: the exact command or python snippet, and its actual output.
A finding without a reproduction will be thrown out by the verifier. Severity must reflect real consequence,
not tidiness. If a dimension turns out to be healthy, say so plainly and briefly - a clean bill of health
with evidence is a valuable result, and padding it with nitpicks is not.
`

const FINDING_SCHEMA = {
  type: 'object',
  properties: {
    area: { type: 'string' },
    verdict: { type: 'string', description: 'Answer-first: is this area healthy, or what is wrong with it? 2-5 sentences.' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          severity: { type: 'string', enum: ['critical', 'high', 'medium', 'low', 'healthy'] },
          kind: { type: 'string', enum: ['correctness', 'measurement-integrity', 'reproducibility', 'data-integrity', 'security', 'performance', 'maintainability', 'dead-code'] },
          what: { type: 'string', description: 'The defect, stated precisely, with file:line.' },
          reproduction: { type: 'string', description: 'Exact command or python snippet AND its real output. Mandatory.' },
          consequence: { type: 'string', description: 'What goes wrong in the real world. If it corrupts a published number, say which.' },
          fix: { type: 'string', description: 'The smallest correct fix, concretely.' },
        },
        required: ['title', 'severity', 'kind', 'what', 'reproduction', 'consequence', 'fix'],
      },
    },
    healthy_aspects: { type: 'array', items: { type: 'string' }, description: 'What you checked and found genuinely sound, with the check.' },
    unanswered: { type: 'array', items: { type: 'string' }, description: 'What you could not determine and why.' },
  },
  required: ['area', 'verdict', 'findings', 'healthy_aspects', 'unanswered'],
}

const LENS_SCHEMA = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    rulings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          ruling: { type: 'string', enum: ['CONFIRMED', 'OVERSTATED', 'REFUTED', 'UNREPRODUCIBLE'] },
          evidence: { type: 'string', description: 'The command you ran yourself and what it actually printed.' },
          corrected_severity: { type: 'string', enum: ['critical', 'high', 'medium', 'low', 'healthy'] },
          correction: { type: 'string', description: 'If OVERSTATED or REFUTED, the accurate statement.' },
        },
        required: ['title', 'ruling', 'evidence', 'corrected_severity', 'correction'],
      },
    },
    missed_in_this_area: { type: 'array', items: { type: 'string' } },
  },
  required: ['lens', 'rulings', 'missed_in_this_area'],
}

const AREAS = [
  {
    key: 'scoring-integrity',
    critical: true,
    prompt: `AREA: the accuracy scorer - scripts/transcript_accuracy.py (438 lines), scripts/lexicon.py (167),
scripts/eval_metrics.py (199), and every other place a WER/CER/similarity metric is computed.

READ THE CODE LINE BY LINE. Then:
1. Map the scoring pipeline exactly: normalisation, tokenisation, what counts as a word, what is stripped,
   how the English track and the Indic track are separated, and how indic_language() decides Sanskrit vs Bengali.
   Show the real code path, not a summary.
2. TEST the Sanskrit/Bengali split against real data. Build inputs yourself from data/lectures transcripts
   and from any Bengali material in the repo. Does indic_language() actually separate them, or does it
   mis-assign? Construct cases that would expose the "completely inverted result" AGENTS.md describes.
   Quantify the error rate on real words, not invented ones.
3. Is the editorial-text stripping (speaker labels, [verse], [?], [Srimad Bhagavatam 5.5.8]) applied on BOTH
   sides - reference AND hypothesis? Find a real transcript in data/lectures with these markers and run the
   scorer's own strip function over it. Show what survives. Anything that survives is charged to the machine.
4. Count every independent implementation of the same metric across scripts/ and cloud/. For each pair,
   feed BOTH the same input and report whether they agree numerically. Disagreement between two
   implementations of "the same" metric is a top-severity measurement-integrity finding.
5. Check for any metric that compares against another ASR system's output while being reported as accuracy.

Be concrete. I want numbers from real repo data.`,
  },
  {
    key: 'alignment-integrity',
    critical: true,
    prompt: `AREA: forced alignment and timing - scripts/forced_align.py (409), scripts/align_lecture.py (96),
scripts/timing_check.py (234), scripts/flex_timed.py, and tests/forced_align/*.

Note: only .venv-indic can import torchaudio.functional.forced_align. You may run the tests there:
  .venv-indic/Scripts/python.exe -m pytest tests/forced_align -q   (read-only, safe)

READ THE CODE, then:
1. Map forced_align.py fully: chunking, the star token, spoken_words(), the span model, and problems().
   Where exactly can a word get a timestamp that violates ordering or exceeds audio duration?
2. AGENTS.md says one-pass, cue-by-cue and segment-by-segment alignment "each have their own way of going
   wrong and the same way of looking fine". Find all three modes in the code. Does problems() actually run on
   ALL of them, or only on some paths? Trace each call site.
3. Read tests/forced_align/test_invariants.py in full. Which invariants are asserted and which of the failure
   modes AGENTS.md names are NOT covered? Try to construct an input that passes problems() but is wrong.
4. Chunk boundaries: when a long audio is chunked, how are timestamps rebased into global time? Read
   test_long_audio.py and test_chunking.py. Look hard for an off-by-one or a dropped/duplicated word at seams.
   Write a python snippet that exercises the rebasing arithmetic directly with hand-computable values.
5. Does spoken_words() genuinely share rules with the scorer, as AGENTS.md requires ("reuses the scorer's rules
   so both agree on what counts as speech")? Prove it by importing both and feeding identical text. If they
   diverge on any input, that is a top finding.`,
  },
  {
    key: 'published-figure-repro',
    critical: true,
    prompt: `AREA: reproducibility of the figures this repo has PUBLISHED.

Pick the figures from the last five commits and from research/docs/ that make a numeric claim - e.g.
MIRROR.json's usable:78 / total_words:318571, the "78 of 100" in commit bfd0853, the accuracy numbers in
research/docs/transcription/*, and whatever commit c7c62d9 ("Replace a control that excluded what it was
meant to detect") and cf4f3f7 ("Measure what the transcripts account for, not what we could place") changed.

For EACH figure:
1. Identify the exact script + data that produced it. git log -p the relevant files to see how it was computed.
2. Try to RECOMPUTE it today from the repo as it stands. Say plainly: reproducible / not reproducible / only
   with gitignored local data. Show the command and the number you got.
3. Where it does not reproduce, say precisely why: missing input, nondeterminism, a changed code path,
   a gitignored dependency, or an environment that no requirements file describes.
4. Read scripts/align_archive.py (316 lines) closely - especially audio_accounted_for(:225), stops_early(:244)
   and report(:260) - since it produces the newest published figures and has NO test.
   Hand-compute its outputs for small inputs and check the code agrees.
5. Read the two most recent commits' diffs in full. c7c62d9's message says a control EXCLUDED what it was
   meant to detect. Verify the fix is correct and complete, and check whether the same bug pattern exists
   elsewhere in the repo.

The deliverable is a table: figure -> where published -> reproducible? -> the number you got vs the published one.`,
  },
  {
    key: 'import-graph-truth',
    critical: false,
    prompt: `AREA: the real dependency graph, and an INDEPENDENT test of ADR-0003's 85-file archive census.

1. Build the actual import graph of scripts/ + cloud/ + src/ + tests/ + .agents/workflows/*.js.
   Use Python's ast module over every .py file - do not grep. Capture: plain imports, from-imports,
   importlib.spec_from_file_location loads (5 known sites), __import__, and subprocess/os.system invocations
   of other scripts. Write the analyser to the temp scratchpad and run it.
2. Also capture NON-python references: every .md, .js, .json, .yaml, .sh and SKILL.md that names a script
   by path or bare filename. AGENTS.md-adjacent docs and .agents/skills/*/references/workflow.md matter here.
3. Produce: the true LIVE set (reachable from a test, a documented entry point, a skill, or a workflow),
   the true ORPHAN set, and any import CYCLES.
4. Now independently evaluate ADR-0003: read it, take its list of 85 archive / 10 live / 16 special, and
   check each against YOUR graph. How many of its 85 does your graph say are actually still referenced?
   How many of its 10 "live" are in fact dead? Report the disagreements file by file - this is the point of
   the exercise. ADR-0003 built its census by reading imports and documents in August; the tree has moved since.
5. Flag every script that is referenced ONLY by a superseded document, since that is a false positive for "live".`,
  },
  {
    key: 'data-integrity',
    critical: true,
    prompt: `AREA: exhaustive integrity pass over data/lectures (99 dirs) and the corpus indexes.

Do the FULL sweep, not a sample. Write the analyser to the temp scratchpad.
1. Hash every data/lectures/*/audio.mp3 (sha256, or size+first/last 1MB hash if full hashing is too slow -
   say which you used). Report EVERY group of duplicate recordings, not just the two already known.
2. For every lecture dir: does it have all of audio.mp3, meta.json, transcript.txt? List every incomplete one.
3. Validate meta.json across all 99: key set, types, slug == dirname, aid uniqueness, any null/empty fields.
   Include the ~38 currently-untracked new dirs - they are the ones most likely to be malformed.
4. Reconcile the three censuses exactly: which slugs are in MIRROR.json but not on disk, on disk but not in
   MIRROR.json, and what the 112 lecture_triage.tsv rows are relative to both. Name the specific slugs.
5. Transcript sanity across all 99: how many carry speaker labels, bracketed editorial text, or other unspoken
   writing? Give per-file counts of each marker type. Estimate what fraction of total words is unspoken text -
   this directly bounds how much any unstripped score is wrong by.
6. Check MIRROR.json's total_words against a direct recount from the transcripts. Does its own arithmetic hold,
   independent of the duplicate question?
7. Look at the 2 modified files in the working tree (MIRROR.json, one meta.json): git diff them and say what
   changed and whether it is consistent.`,
  },
  {
    key: 'test-quality',
    critical: true,
    prompt: `AREA: whether the 615 active tests actually TEST anything, as opposed to merely passing.

This is a quality audit, not a count. AGENTS.md forbids deleting or weakening tests, so propose only additions
and corrections.
1. For each of the correctness invariants AGENTS.md names (Sanskrit vs Bengali apart; unspoken text stripped
   before scoring AND alignment; timings checked not assumed; agreement is not accuracy), find the tests that
   cover it and quote the assertions. Which invariants have NO test at all?
2. Hunt for AGREEMENT-NOT-ACCURACY tests: any test whose expected value was captured from a previous run of
   the same code (golden/snapshot files, "assert result == <long literal>" with no derivation, fixtures
   generated by the code under test). These pass forever while the code is wrong. List every one you find
   with file:line.
3. Hunt for tests that cannot fail: no assertion, assertion inside a conditional that is never true,
   try/except swallowing, assertTrue(True)-shaped, or a test body that returns early. Run a check over the AST.
4. The 19 skipTest/skipUnless sites: which ones are ALWAYS skipped on this machine? A permanently-skipped test
   is a coverage claim that is not being honoured. Run the suite with -ra and report what actually skipped.
5. Mutation-style spot check WITHOUT installing a mutation tool (the owner has explicitly rejected mutation
   testing as a practice): for the 5 most important pure functions in the live scorer/aligner, reason about
   whether the existing assertions would catch an off-by-one or an inverted comparison. Say which would not.
6. Report coverage honestly per live module: which live modules have zero tests.`,
  },
  {
    key: 'ggsm-transcription-pkg',
    critical: false,
    prompt: `AREA: deep read of scripts/ggsm_transcription/ (7 modules) and its 5 test files, plus the
.agents/skills/transcribing-ggsm-lecture/ skill that drives it.

1. Read every module. Map the job lifecycle: intake -> ASR -> inspection -> review delivery. Where is state
   stored, and what happens on interruption or a rerun? Is it idempotent? Prove it or find where it is not.
2. store.py is the biggest module. An earlier measurement found _assert_safe_directory (:557) walks every
   lexical ancestor up to C:\\ on every call - 50,329 calls / 2,279,730 nt.stat calls in one test module.
   VERIFY that independently with cProfile, then judge: is the reparse-point/junction check CORRECT as written?
   What attack or accident is it actually preventing on Windows? Would bounding it at data_root preserve the
   security property? Reason about Windows junctions and symlinks specifically.
3. Does the skill (SKILL.md + references/workflow.md + editorial-rules.md) match what the code does today?
   Walk the skill's steps against the code and report every divergence - a skill that drifts from its code
   silently produces bad transcripts.
4. editorial-rules.md defines what a human transcriber should write. Cross-check it against the scorer's and
   aligner's stripping rules: if the skill tells a human to write markers the scorer does not strip, that is a
   measurement bug with a human in the loop. This is a high-value cross-check - do it carefully.
5. Error handling: what happens on a partial ASR failure, a corrupt audio file, or a disk-full? Read for it.`,
  },
  {
    key: 'enhancement-pkg',
    critical: false,
    prompt: `AREA: deep read of scripts/youtube_enhance/ (17 modules, 17 test files) - the one well-tested
subsystem - plus the flat enhance_*.py scripts and .agents/skills/enhancing-lecture-audio/.

1. Read gates.py closely. It is described as a fail-closed enhancement veto and it imports vq_feats from
   scripts.voice_quality, which in turn imports from build_graveness. Trace that chain fully. Is the veto
   genuinely fail-closed - i.e. does an exception, a NaN, or a missing model cause it to REJECT rather than
   silently pass? Construct the failure cases and check the code's behaviour.
2. Memory says naturalness beats noise-removal and "SIG is a veto". Find where SIG/OVRL/BAK thresholds are
   defined. Are they defined ONCE or hardcoded in several files with different values? List every occurrence
   with its value. Divergent thresholds mean the veto differs by entry point.
3. manifest.py implements canonical JSON + sha256 cache keys. Read it and its test. Is the cache key complete -
   i.e. does it cover every input that changes the output (model version, parameters, source bytes)? Find an
   input that changes the result but NOT the key. That is a stale-cache correctness bug.
4. Resumability: the design claims resumable, timeline-preserving enhancement. Read the resume path. What
   happens if the process dies mid-write? Is any output written non-atomically (open/write directly over a
   final path rather than write-temp-then-rename)? Audio corruption is called out in AGENTS.md as high risk.
5. Timeline preservation: find the code that guarantees output duration equals input duration, and the test
   that proves it. Is any resampling or trimming able to drift it?`,
  },
  {
    key: 'corpus-ingestion',
    critical: false,
    prompt: `AREA: how the corpus gets in - scripts/taptajivanam_mirror.py (222), scripts/fetch_lecture.py,
scripts/kksongs_mirror.py, scripts/odia_transcript_index.py, scripts/triage_lectures.py,
scripts/transcript_select.py, and data/lecture_triage.tsv.

1. Read each fetcher. What is the source, what is the slug rule, and is the slug DERIVED deterministically
   from source metadata or partly hand-made? Two near-duplicate slugs already exist
   (cc-adi-lila-9-49-51-...-chaitanya-... vs ccadi9-49-51-...-caitanya-...) - find the code path that allowed
   the same recording in twice under different slugs. That is the root cause of the inflated published figure.
2. fetch_lecture.py writes a 3-key meta.json; taptajivanam_mirror.py writes an 8-key one. Confirm, and find
   which lecture dirs were written by which. Are any of the 99 currently 3-key?
3. Is fetching idempotent and resumable? What happens on a partial download - is there a .part handling path,
   and can a truncated audio.mp3 end up looking complete? .gitignore mentions *.part, so check.
4. triage_lectures.py + lecture_triage.tsv (112 rows, 13 columns): what does each column mean, how is it
   produced, and why does it have 13 more rows than MIRROR.json has entries? Name the extra rows.
5. Licensing/provenance: what is the source of this material, and does the repo record terms anywhere?
   .gitignore says data/reference/ is "archive.org content, CC BY-NC / BY-NC-ND; not ours to redistribute" -
   check whether data/lectures/ content is under the same constraint and whether anything records that.
   This matters because site/ deploys to Vercel.`,
  },
  {
    key: 'deploy-security',
    critical: true,
    prompt: `AREA: what actually leaves this machine - the Vercel deployment surface, and secret/PII exposure.

1. Read vercel.json and .vercelignore character by character. .vercelignore reportedly excludes /* and
   re-includes only /site and /vercel.json with a comment containing "NEVER expose thi...". Determine exactly
   what WOULD be uploaded by a "vercel deploy" from the repo root today. Simulate the ignore semantics
   carefully - Vercel's ignore rules are not identical to .gitignore's, and a leading-slash negation pattern
   is easy to get wrong. If you can, verify the rule semantics rather than assuming.
2. Inventory what is in site/ (6.7 MB) right now: does it contain any transcript text, audio, personal data,
   API keys, absolute local paths, or internal notes? grep the built HTML/JS for 'C:\\\\Users', 'Mukul',
   'api_key', 'token', 'sk-', and for any URL pointing at a local or private host.
3. Do the same for site-casting/ and site-odia-check/, and for scripts/reference_editor/ - the latter is a
   local web tool; determine whether it binds to 0.0.0.0 or localhost and whether it has any auth or file-read
   path traversal (it reads audio and subtitle files by request parameter - check that).
4. Secrets: .env.local holds five live third-party API keys. Confirm again that it has never been committed
   (git log --all --full-history -- .env.local, and search all of history for the key VALUES' prefixes with
   git grep over all refs - a key can be committed in a DIFFERENT file). Check .agents/workflows/*.js,
   colab/*.ipynb output cells, and any .json under data/ for embedded keys. Notebook output cells are a
   classic leak site - check colab/ carefully.
5. Report anything that would be bad to publish: a devotee's name, an email, a private URL, an unreleased
   transcript. Be specific but do NOT paste any secret VALUE into your output - name the file and the kind.`,
  },
  {
    key: 'cloud-repro',
    critical: false,
    prompt: `AREA: cloud/ (43 tracked files, 553 MB on disk) and colab/ - the remote GPU workflows.

1. Read the four docs (HANDOFF.md, LIGHTNING_SETUP.md, RUNPOD_SETUP.md, TRAINING.md) and every .sh.
   Reconstruct the actual end-to-end training/inference workflow. Is it runnable today by someone following
   the docs, or has it decayed? cloud/TRAINING.md:37 and :49 reportedly name two scripts that do not exist -
   verify, and find every other broken reference in cloud/.
2. extract_hindi.py / _v2 / _v3 and the seven voxcpm_lora_*.yaml configs: which is current? What distinguishes
   n35/n70/n105/n140 (dataset sizes?) and is that documented anywhere? Map each config to the experiment and
   the result it produced, if the repo records it.
3. Dependency reproducibility: how do the pod scripts install dependencies? Pinned or floating? If floating,
   the experiments are not reproducible - say so and show the line.
4. Hardcoded paths: find every /workspace/, absolute Windows path, pod IP, or session-scoped temp path in
   cloud/ and .agents/workflows/. An earlier pass found .agents/workflows/ssggsm-*.js hardcode a session-scoped
   Claude scratchpad UUID under AppData/Local/Temp - verify and find all similar cases.
5. This work is superseded (the 2026-07-10 voice pivot, then ADR-0013). Say honestly which parts are history
   and which are still load-bearing for current transcription/enhancement work. Do not propose deletion -
   propose only what a reader needs to be told.`,
  },
  {
    key: 'portability-paths',
    critical: false,
    prompt: `AREA: portability and path handling across the whole repo - what breaks on a new machine.

1. Find EVERY hardcoded absolute path in tracked files (.py, .js, .sh, .md, .json, .yaml): C:\\Users\\,
   /home/, /workspace/, /content/, AppData, and any drive letter. Classify each: fatal on a new machine,
   documentation-only, or already guarded.
2. Path handling: count os.path string concatenation vs pathlib. Find every place a path is built with
   '/' or '\\\\' string joins that would break on the other OS. Find every open() without an explicit
   encoding= - on Windows that silently uses cp1252 and will mangle the Sanskrit/Bengali diacritics this
   project depends on. THIS IS THE ONE I MOST WANT COUNTED: list every file that reads or writes transcript
   text without encoding='utf-8', because it is a silent data-corruption path for exactly the characters
   the accuracy measurement turns on.
3. Case sensitivity: find any import or path that would break on Linux due to case, and any two files whose
   names differ only by case.
4. Line endings: is there a .gitattributes? What happens to the .tsv/.jsonl data files under autocrlf?
   Could a CRLF round-trip alter a transcript or a hash?
5. Subprocess calls: find every subprocess/os.system invocation and check for shell=True with interpolated
   paths (breaks on spaces, and the current repo path has none but a future path might).`,
  },
  {
    key: 'duplication-deep',
    critical: false,
    prompt: `AREA: deep duplication analysis - not a line count, but which duplicated code can DISAGREE.

The first pass claimed "the ECAPA reference-centroid recipe is hand-copied" and called duplication a
measurement-integrity issue. Go deeper and make it precise.
1. Write a near-duplicate detector to the temp scratchpad (AST-normalised function bodies, or token-level
   shingling) and run it over scripts/ + cloud/ + src/. Report clusters of functions that are >=80% identical,
   ranked by cluster size. Name the files and function names.
2. For each cluster that computes a NUMBER (a score, threshold, feature, distance, duration, word count),
   determine whether the copies are semantically identical or have DRIFTED. Feed each copy the same input in a
   python snippet and compare outputs exactly. Any numeric disagreement is the headline finding.
3. Find every hardcoded constant that appears in more than one file: sample rates, SIG/OVRL/BAK thresholds,
   ECAPA/model identifiers, chunk lengths, window sizes, seed values. For each, list every file and value and
   flag the ones that disagree.
4. Specifically check the *2 / *_v2 / *_v3 pairs (calibrate_gate/calibrate_gate2, predictiveness/predictiveness2,
   build_hi_review/build_hi_review_v3, extract_hindi/_v2/_v3): what changed between versions, and is the older
   one still referenced anywhere? A stale version still being called is a silent-wrong-result bug.
5. Rank the top 5 extractions by NUMBER-CORRECTNESS RISK REMOVED, not by lines saved.`,
  },
  {
    key: 'research-site-claims',
    critical: true,
    prompt: `AREA: fact-check the research/ MkDocs site's own claims against the repo and the data.

research/ was judged well-maintained structurally (48 nav entries, 0 orphans). This is about whether its
CONTENT is true.
1. Read research/docs/index.md and every topic index.md. Extract every NUMERIC or FACTUAL claim (WER figures,
   corpus sizes, costs, model comparisons, "X beats Y" conclusions).
2. For each claim, find its source: which script, which data, which run. Classify: (a) traceable and checkable,
   (b) traceable to gitignored local data only, (c) untraceable.
3. Check the AGENTS.md-flagged failure mode specifically: does ANY page report a combined Sanskrit+Bengali
   figure, or label an Indic figure "Sanskrit"? AGENTS.md says this error once produced a completely inverted
   result, so search every page for it. Also check whether any page reports agreement with another ASR system
   as if it were accuracy, and whether any quotes a WER against the taptajivanam published transcripts without
   the qualification that they omit questioner turns (memory says never to quote that unqualified).
4. Check for claims that are now stale: narration content that moved to narrator-voice, voice-clone conclusions
   superseded by the 2026-07-10 pivot, or provider/pricing facts with a date older than a few months.
   Does each superseded page carry its warning banner?
5. Verify a sample of at least 5 specific numbers by recomputing them. Report the published vs recomputed value.`,
  },
  {
    key: 'hi-and-superseded',
    critical: false,
    prompt: `AREA: scripts/hi/ (32 modules) and the superseded voice-clone/Hindi work still in the live tree.

1. Read scripts/hi/ fully enough to map it: what is the Hindi pipeline, what are its entry points, and which
   of the 32 modules are reachable from any of them. This subpackage is bigger than ggsm_transcription and
   youtube_enhance combined but is barely mentioned in README - establish what it actually is.
2. Memory says the Hindi clone work was SUPERSEDED on 2026-07-10 by the voice pivot, and narration moved out
   under ADR-0013. So: is anything in scripts/hi/ still load-bearing for current work, or is all 32 modules
   history? Check by import graph AND by whether any current doc/skill/test references it.
3. scripts/hi/build_floor_set.py uses parents[2] and rmtree - already flagged. Audit ALL of scripts/hi/ for
   destructive operations and position-dependent roots, and report each with its exact target path resolved
   from the CURRENT location. I want to know precisely what each would delete if run today.
4. scripts/hi/clone_test.py and markup_test.py match pytest's default *_test.py glob, contain no def test_,
   and reportedly call VoxCPM.from_pretrained at MODULE level. Verify. A bare pytest run from the repo root
   would import them - determine what that would actually do (download a model? fail? hang?).
5. Say honestly what a reader needs to be told about this directory, in one paragraph.`,
  },
  {
    key: 'performance',
    critical: false,
    prompt: `AREA: where this repo actually spends time, measured not guessed.

1. Profile the active test suite properly. Run with durations reporting:
     .venv/Scripts/python.exe -m pytest tests --ignore=tests/heritage_production -q --durations=40
   (and use .venv-indic for tests/forced_align, which only passes there). Report the real slowest tests and
   the total. Attribute the time.
2. The store.py ancestor-walk finding (294.4s -> 123.3s claimed): re-measure it yourself with cProfile and
   report the real numbers. Do not take the earlier figure on trust.
3. Profile the live pipeline on real data where you can do so READ-ONLY and cheaply: score one lecture with
   transcript_accuracy, and time forced_align on the SHORTEST lecture you can find. Report wall-clock and the
   top cumulative functions. If an operation is too expensive to run, say so and estimate from the code.
4. Find algorithmic problems by reading: O(n^2) loops over words or spans, repeated file reads inside loops,
   re-loading a model per call instead of once, recomputing a hash or a normalisation per comparison.
   Cite file:line and say what input size makes it matter (e.g. a 45,901-character transcript).
5. Rank fixes by seconds-saved-per-line-changed, and be honest about which are not worth doing.`,
  },
]

phase('Deep dive')
log('16 deep investigations; correctness areas get 3 independent verification lenses, the rest get 1.')

const LENSES = {
  critical: [
    'REPRODUCTION lens: ignore the reasoning entirely. Run every reproduction command yourself, verbatim. If a command does not produce the stated output, the finding is UNREPRODUCIBLE no matter how plausible it sounds.',
    'CONSEQUENCE lens: assume each finding reproduces. Is the stated consequence real? Does the code path actually get reached in normal use, or is it dead/guarded/unreachable? A true defect on an unreachable path is severity low, not high. Check whether a caller already compensates for it.',
    'DOMAIN lens: judge against the project own correctness rules in AGENTS.md (Sanskrit vs Bengali apart; unspoken text stripped before scoring AND alignment; timings checked not assumed; agreement is not accuracy). Does the finding correctly apply the rule, or has the investigator misunderstood the domain? Also check the FIX would not itself violate a rule.',
  ],
  normal: [
    'ADVERSARIAL lens: run every reproduction yourself and try to refute the finding. Check the consequence is real and the path is reachable. Default to REFUTED when you cannot reproduce it. Then check the proposed fix is actually correct and minimal.',
  ],
}

const results = await pipeline(
  AREAS,
  function (a) {
    return agent(BASE + '\n\n' + a.prompt, {
      label: 'deep:' + a.key,
      phase: 'Deep dive',
      schema: FINDING_SCHEMA,
      effort: 'high',
    })
  },
  function (report, a) {
    if (!report) return null
    const lenses = a.critical ? LENSES.critical : LENSES.normal
    return parallel(
      lenses.map(function (lens, i) {
        return function () {
          return agent(
            BASE +
              '\n\nYou are VERIFIER ' + (i + 1) + ' for the area "' + a.key + '".\n\n' +
              lens +
              '\n\nRule the findings below one by one. Run commands yourself against the real repo at ' + REPO + '.\n' +
              'Be harsh: an unreproducible finding is worse than no finding, because it wastes the owner time\n' +
              'and teaches them to distrust the whole report. Also report anything IMPORTANT this investigator\n' +
              'missed in this specific area - go look yourself, do not just review their text.\n\n' +
              'FINDINGS TO RULE ON:\n' + JSON.stringify(report, null, 2).slice(0, 120000),
            { label: 'verify:' + a.key + ':' + (i + 1), phase: 'Verify', schema: LENS_SCHEMA, effort: 'high' }
          )
        }
      })
    ).then(function (votes) {
      const good = votes.filter(Boolean)
      const byTitle = {}
      good.forEach(function (v) {
        ;(v.rulings || []).forEach(function (r) {
          if (!byTitle[r.title]) byTitle[r.title] = []
          byTitle[r.title].push(r)
        })
      })
      const adjudicated = Object.keys(byTitle).map(function (t) {
        const rs = byTitle[t]
        const refuted = rs.filter(function (r) { return r.ruling === 'REFUTED' || r.ruling === 'UNREPRODUCIBLE' }).length
        const confirmed = rs.filter(function (r) { return r.ruling === 'CONFIRMED' }).length
        return { title: t, survives: refuted === 0 && confirmed >= 1, refuted: refuted, confirmed: confirmed, rulings: rs }
      })
      return { area: a.key, critical: !!a.critical, report: report, adjudicated: adjudicated, lensCount: good.length }
    })
  }
)

const kept = results.filter(Boolean)
const survivors = kept.flatMap(function (k) {
  return k.adjudicated.filter(function (x) { return x.survives }).map(function (x) { return k.area + ' :: ' + x.title })
})
log('Completed ' + kept.length + '/' + AREAS.length + ' areas. ' + survivors.length + ' findings survived all verification lenses.')

phase('Critique')
const critique = await agent(
  BASE +
    '\n\nYou are the COMPLETENESS CRITIC for a deep correctness audit. Sixteen areas were investigated and\n' +
    'every finding was ruled on by 1-3 independent verification lenses. The adjudicated output is below.\n\n' +
    'Go look at the real repo yourself and answer three questions:\n' +
    '1. WHAT WAS MISSED? Name specific defects the sixteen areas should have found and did not. Go hunting:\n' +
    '   read code none of them read. Areas nobody owned: src/heritage_production internals, tests/heritage_production,\n' +
    '   scripts/reference_editor internals, fastbook/, _work/, voice_lab/, data/narration, data/diary,\n' +
    '   .claude/, skills-lock.json, the root .md files.\n' +
    '2. WHERE DO FINDINGS CONTRADICT EACH OTHER? Two areas may have measured the same thing and disagreed.\n' +
    '   Adjudicate those directly by running the measurement yourself.\n' +
    '3. WHAT IS THE SINGLE MOST DANGEROUS THING in this repo that nobody named? Consider: silent data\n' +
    '   corruption, a published number that is wrong, an irreversible operation reachable by accident,\n' +
    '   or a measurement whose error inverts a conclusion the owner has already acted on.\n\n' +
    'Return prose with reproductions. Be specific and do not pad.\n\n' +
    'ADJUDICATED OUTPUT:\n' +
    JSON.stringify(kept.map(function (k) {
      return { area: k.area, verdict: k.report.verdict, adjudicated: k.adjudicated, healthy: k.report.healthy_aspects }
    }), null, 2).slice(0, 200000),
  { label: 'critic:deep', phase: 'Critique', effort: 'max' }
)

phase('Synthesize')
const report = await agent(
  BASE +
    '\n\nYou are the SYNTHESIZER for a deep correctness audit of this repository. Write the final report.\n\n' +
    'ONLY findings marked survives:true are eligible. A finding any lens marked REFUTED or UNREPRODUCIBLE is\n' +
    'DEAD - do not resurrect it unless the critic independently reproduced it. Where lenses disagreed on\n' +
    'severity, take the LOWEST and say a lens disputed it.\n\n' +
    'Write MARKDOWN for the repo owner: a TS/Next.js SWE, new to ML, solo, on Windows, who pressure-tests\n' +
    'claims and values honest calibration over confident overclaiming. He will act on this himself.\n\n' +
    'REQUIRED STRUCTURE:\n' +
    '## The answer - what this deep pass found that the layout pass could not, in 4-6 sentences. Lead with\n' +
    '   the single most consequential thing.\n' +
    '## Findings that change a number - anything that makes a published or acted-upon figure wrong. For each:\n' +
    '   what, the reproduction with its real output, which figure it corrupts, and the fix. This section is the\n' +
    '   heart of the report; put the most consequential first.\n' +
    '## Correctness defects - real bugs that have not yet corrupted a published number but can.\n' +
    '## Integrity of the measurement system - does the scorer agree with itself and with the aligner?\n' +
    '   Does the test suite actually test the invariants AGENTS.md names? Answer both directly.\n' +
    '## Reproducibility - the table: figure | where published | reproducible? | recomputed value.\n' +
    '## Risk and exposure - secrets, deployment surface, licensing, irreversible operations reachable by accident.\n' +
    '## Verified healthy - what was checked hard and found genuinely sound. Be specific; this section is what\n' +
    '   makes the rest credible, and the owner should not re-audit these.\n' +
    '## What to do, in order - a short ranked list. Each item: the fix, the guard, how to verify. No phases,\n' +
    '   no project plan - just the ordered list of what actually matters.\n' +
    '## Open questions - what only the owner can decide, and what could not be determined.\n\n' +
    'RULES:\n' +
    '- Every claim carries its reproduction. No reproduction, no claim.\n' +
    '- Say "reproducible" / "not reproducible" plainly. Never imply verification that did not happen.\n' +
    '- Where the honest answer is "this is fine", say it in one line and move on.\n' +
    '- Respect AGENTS.md: preserve every test; research=>research/, docs/=>project state; no narration code.\n' +
    '- Do not repeat the first audit layout/tooling conclusions. This report is about correctness.\n' +
    '- Do not pad. A shorter report that is entirely true is the goal.\n\n' +
    'ADJUDICATED FINDINGS:\n' + JSON.stringify(kept, null, 2).slice(0, 320000) +
    '\n\nCOMPLETENESS CRITIQUE:\n' + critique,
  { label: 'synthesize:deep', phase: 'Synthesize', effort: 'max' }
)

return { report: report, critique: critique, survivorCount: survivors.length, areas: kept }
