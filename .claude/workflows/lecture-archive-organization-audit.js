export const meta = {
  name: 'lecture-archive-organization-audit',
  description: 'Audit the lecture-archive repo layout (code, docs, data, git health, tooling) and produce a verified, sequenced reorganization plan',
  phases: [
    { title: 'Survey', detail: 'one agent per dimension: scripts, src+tests, docs, data, git health, tooling, duplication, web/site artifacts' },
    { title: 'Verify', detail: 'adversarially check each dimension\u2019s claims and proposals against the real repo' },
    { title: 'Research', detail: 'external best-practice research (Exa/Firecrawl) for Python research-pipeline tooling and data versioning' },
    { title: 'Critique', detail: 'completeness critic: what did the survey miss?' },
    { title: 'Synthesize', detail: 'single prioritized, sequenced reorganization plan' },
  ],
}

const REPO = 'C:/Users/Mukul/code/personal-projects/lecture-archive'

const SCOUT = `
REPO: ${REPO}  (git bash path: /c/Users/Mukul/code/personal-projects/lecture-archive)
This is a private research repo for Gour Govinda Swami lecture archive work: transcription,
audio enhancement, forced alignment, accuracy scoring, and superseded voice-clone experiments.

ALREADY ESTABLISHED BY THE INITIAL SCOUT (do not re-derive; verify only if your dimension depends on it):
- 1320 tracked files. By top dir: data 775, scripts 156, tests 99, docs 61, src 60, research 50, cloud 43, .agents 23.
- .git is 2.1 GB. 619 tracked .wav files remain (486 under data/out, 133 under data/lectures) even though
  .gitignore now excludes data/out/**/*.wav \u2014 the ignore rules were added AFTER those blobs were committed.
- scripts/ holds ~130 FLAT modules (scripts/*.py) plus 4 packages: hi/ (32), youtube_enhance/ (18),
  reference_editor/ (8), ggsm_transcription/ (7). Many flat scripts share prefixes: build_* (~25), score_* (~8),
  enhance_* (~8), calibrate_*, align_*, find_*, prep_*.
- src/heritage_production/ is a SHELVED DDD/hexagonal package (60 files) with 99 tests in tests/heritage_production.
  See src/heritage_production/SHELVED.md and ADR-0014.
- Dependency management: 7 requirements*.txt files (requirements, .lock, -enhance, -enhance-windows,
  -transcribe-windows, -transcribe-windows.lock, -heritage.lock) + pyproject.toml whose only runtime dep is
  cryptography. 5 local venvs on disk (.venv, .venv-1, .venv-api, .venv-indic, .venv-transcribe).
- NO CI (.github absent). No ruff/mypy/pre-commit/Makefile/justfile/tox/noxfile/.editorconfig.
  pyproject.toml has exactly ONE [tool.*] section (setuptools packages.find). No pytest config.
- docs/: decisions/ (14 ADRs + TEMPLATE + README), superpowers/plans/ + superpowers/specs/, aws-evaluation/,
  loose handoff-*.md and audit .md at the root of docs/, triage/*.png.
- research/: a separate MkDocs site (research/mkdocs.yml, research/docs/<topic>/index.md, its own venv + requirements).
- data/: lectures/ (100 dirs on disk, each audio.mp3 + meta.json + transcript.txt; only 41 transcript/meta pairs
  are tracked \u2014 ~59 dirs are new/untracked in the current working tree), out/ (519 tracked), narration/, hi/,
  diary/, enhance/, MIRROR.json, lecture_triage.tsv, english_words.txt.
- Root clutter on disk: a literal '%localappdata%' directory (bad Windows env expansion), _work/,
  .tmp-source-comparison/, voice_lab/, Haladhara-lecture.webm, __pycache__/, .hypothesis/, .superpowers/,
  .worktrees/, .firecrawl/, and three separate site dirs: site/, site-casting/, site-odia-check/ (+ vercel.json).
- Loose .md at repo root: voice-cloning-research.md, tts-dataprep-pipeline.md, spectrogram-triage.md,
  learning-path.md, finetune-plan.md (alongside README.md and AGENTS.md).

PROJECT RULES THAT CONSTRAIN ANY PROPOSAL (from AGENTS.md \u2014 you also received it directly):
- Preserve every existing test. Never delete, disable, skip or weaken tests to deliver faster.
- Research write-ups belong in the research/ MkDocs site, NOT docs/. docs/ keeps project state:
  handoffs, decision records, the AWS evaluation, implementation plans.
- Narration code moved to a separate narrator-voice repo (ADR-0013). Do not propose adding narration code here.
- Sanskrit and Bengali must be measured apart; transcripts carry unspoken editorial text that must be stripped
  before scoring/aligning; timings must be checked not assumed. These are correctness invariants, not layout.
- The owner is a TypeScript/Next.js SWE new to ML, who prefers simple consistent tooling over cleverness,
  wants measurable mechanisms over hit-and-trial, and wants to be told about problems rather than have them
  silently auto-fixed.

YOUR JOB: investigate YOUR dimension only, with real commands against the real repo. Every problem you report
must cite concrete evidence (a path, a count, a command output, a line). No speculation presented as fact.
Proposals must be specific enough to execute: name the exact directories/files, the exact tool, the exact command.
Prefer a small number of high-leverage changes over a long wish list.
`

const SURVEY_SCHEMA = {
  type: 'object',
  properties: {
    dimension: { type: 'string' },
    summary: { type: 'string', description: 'Answer-first: the 2-4 sentence verdict on this dimension.' },
    observations: {
      type: 'array',
      description: 'Verified facts with the command/path that proves each.',
      items: {
        type: 'object',
        properties: {
          fact: { type: 'string' },
          evidence: { type: 'string', description: 'Exact command run and its salient output, or exact path:line.' },
        },
        required: ['fact', 'evidence'],
      },
    },
    problems: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          why_it_hurts: { type: 'string', description: 'Concrete cost to readability/maintainability/correctness today.' },
          evidence: { type: 'string' },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['title', 'why_it_hurts', 'evidence', 'severity'],
      },
    },
    proposals: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          change: { type: 'string', description: 'Exactly what to do: paths, tool, commands.' },
          rationale: { type: 'string' },
          tool_or_framework: { type: 'string', description: 'New tool/library/framework introduced, or "none".' },
          effort: { type: 'string', enum: ['S', 'M', 'L'] },
          risk: { type: 'string', enum: ['low', 'medium', 'high'] },
          reversible: { type: 'boolean' },
        },
        required: ['title', 'change', 'rationale', 'tool_or_framework', 'effort', 'risk', 'reversible'],
      },
    },
  },
  required: ['dimension', 'summary', 'observations', 'problems', 'proposals'],
}

const VERDICT_SCHEMA = {
  type: 'object',
  properties: {
    dimension: { type: 'string' },
    fact_checks: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          claim: { type: 'string' },
          verdict: { type: 'string', enum: ['CONFIRMED', 'WRONG', 'OVERSTATED', 'UNVERIFIABLE'] },
          note: { type: 'string', description: 'The command you ran to check, and what it actually showed.' },
        },
        required: ['claim', 'verdict', 'note'],
      },
    },
    surviving_proposals: {
      type: 'array',
      description: 'Only proposals that survive scrutiny, in corrected form.',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          corrected_change: { type: 'string' },
          why_it_survives: { type: 'string' },
          breaks_if: { type: 'string', description: 'What this would break, and the guard that prevents it.' },
          effort: { type: 'string', enum: ['S', 'M', 'L'] },
          value: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['title', 'corrected_change', 'why_it_survives', 'breaks_if', 'effort', 'value'],
      },
    },
    rejected_proposals: {
      type: 'array',
      items: {
        type: 'object',
        properties: { title: { type: 'string' }, why_rejected: { type: 'string' } },
        required: ['title', 'why_rejected'],
      },
    },
    missed: { type: 'array', items: { type: 'string' }, description: 'What the surveyor should have found in this dimension but did not.' },
  },
  required: ['dimension', 'fact_checks', 'surviving_proposals', 'rejected_proposals', 'missed'],
}

const DIMENSIONS = [
  {
    key: 'scripts-layout',
    prompt: `DIMENSION: the scripts/ tree \u2014 code organization, entry points, and shared-module structure.

Investigate:
- List every scripts/*.py with line counts. Group them by prefix and by what they actually DO
  (pipeline stage? one-off experiment? gallery/HTML builder? scoring? dead?).
- Which are imported by other modules vs only run as __main__? (grep for "from scripts" / "import scripts").
- How do they share code today? Look at scripts/repo_paths.py, lexicon.py, verse_cache.py, eval_metrics.py.
- How is CLI arg parsing done \u2014 argparse boilerplate repeated? sys.argv? Count the duplication.
- Which scripts are still referenced by tests/, .agents/skills/, docs/, research/, or README? Which are orphaned?
- Are the 4 packages (hi, youtube_enhance, reference_editor, ggsm_transcription) importable as packages,
  or do they rely on sys.path hacks? Check for sys.path manipulation across the tree.

Propose a concrete target layout for scripts/ (e.g. a real installable package under src/ with subpackages per
programme + a single CLI entry point, vs. keeping flat scripts with a thin shared core). Name the tool if you
propose one (argparse vs typer vs click), and say honestly what it costs to migrate 130 files.`,
  },
  {
    key: 'src-and-tests',
    prompt: `DIMENSION: src/heritage_production (shelved DDD package) and the tests/ tree.

Investigate:
- Read src/heritage_production/SHELVED.md and docs/decisions/0014-*.md. What is the stated status?
- Run the test suite counts: how many tests are in tests/heritage_production vs tests/forced_align,
  tests/ggsm_transcription, tests/youtube_enhance, and any others. Use pytest --collect-only -q.
- How long does the full suite take? Is the shelved package's suite the bulk of the runtime?
- Does anything OUTSIDE tests/heritage_production import heritage_production? Check scripts/, cloud/, .agents/.
- Which of the ACTIVE modules (scripts/forced_align.py, transcript_accuracy.py, taptajivanam_mirror.py,
  ggsm_transcription/, youtube_enhance/) have tests, and which have none? Map module -> test file coverage.
- Is there a pytest config anywhere (pyproject, pytest.ini, setup.cfg, conftest.py)? How are markers/slow tests handled?

AGENTS.md forbids deleting or weakening tests. So do NOT propose deleting the shelved suite. Propose how to
ORGANIZE it so it stays green and preserved but does not dominate the day-to-day loop \u2014 e.g. pytest markers,
a separate test path, testpaths config, a documented "active vs archived" split. Also propose where the coverage
gap on ACTIVE code is worst and what minimal regression coverage would close it.`,
  },
  {
    key: 'docs',
    prompt: `DIMENSION: documentation \u2014 docs/, research/ (MkDocs), root .md files, README, AGENTS.md, .agents/skills/.

Investigate:
- Full inventory of docs/ with sizes and last-modified dates (git log -1 --format=%ad per file is best).
  Which docs are stale (describe things that moved to narrator-voice, or the shelved package, or superseded work)?
- Read README.md fully. Does it still describe the repo accurately given the scout facts? List every
  statement in it that is now wrong or points at something that moved/was superseded.
- docs/superpowers/plans and docs/superpowers/specs: what is "superpowers"? Is that directory name meaningful
  to a reader today, or an artifact of a tool that is gone? Check .superpowers/ and skills-lock.json.
- research/: read research/mkdocs.yml nav and research/docs/ structure. Is every topic dir in the nav?
  Are there orphan pages? Does the answer-first index.md rule hold in every topic?
- The 5 loose root .md files (voice-cloning-research, tts-dataprep-pipeline, spectrogram-triage, learning-path,
  finetune-plan): what are they, are they research (=> research/) or project state (=> docs/) or dead?
- .agents/skills/ and .claude/skills/: what operational docs live there, and do they duplicate docs/ or research/?
- Is there any index/map of the repo for a newcomer? How long would it take someone to find "how do I score a transcript"?

Propose a concrete documentation information architecture that respects the AGENTS.md rule
(research => research/ MkDocs; docs/ => project state). Include exact file moves. Consider whether docs/ should
ALSO become a MkDocs (or single) site, and whether a top-level map/index is the highest-value single addition.`,
  },
  {
    key: 'data',
    prompt: `DIMENSION: the data/ tree \u2014 dataset layout, naming, provenance, and what is versioned vs regenerable.

Investigate:
- Map data/ fully (directories, file counts, on-disk sizes with du). Distinguish tracked vs untracked vs ignored.
- data/lectures/: read MIRROR.json and 3 different meta.json files. What is the schema? Is it consistent?
  Is there a schema definition or validator anywhere in the repo? Are slugs stable/derived or hand-made?
  Note the current working tree has ~59 NEW untracked lecture dirs \u2014 check whether their meta.json matches
  the schema of the tracked 41 (git status / git diff will show the modified ones).
- Look for near-duplicate lecture slugs (the scout saw both 'cc-adi-lila-9-49-51-merciful-glances-of-sri-chaitanya-mahaprabhu-bhubaneswar'
  and 'ccadi9-49-51-merciful-glances-of-sri-caitanya-mahaprabhu-bhubaneswar'). How many collisions/duplicates exist?
- data/out/: 519 tracked files. What are they? Which are genuinely inputs vs regenerable outputs that escaped
  .gitignore? Same question for data/narration, data/diary, data/enhance.
- Provenance: for any given number in a research write-up, can you trace which data file and which script produced it?
  Is there a manifest, a run log, or nothing?
- Is there any separation between SOURCE data (fetched, immutable), DERIVED data (regenerable), and
  REVIEW artifacts (galleries, HTML)? Or is data/out a junk drawer?

Propose a concrete data layout with a source/derived/review split, a documented schema for lecture meta.json
(name the tool: pydantic? jsonschema? a plain dataclass + test?), a naming/slug rule, and a way to record
provenance for derived artifacts. Be specific about what moves where.`,
  },
  {
    key: 'git-health',
    prompt: `DIMENSION: git repository health \u2014 the 2.1 GB .git, large blobs, tracked-but-should-be-ignored files.

Investigate (READ-ONLY \u2014 do not rewrite history, do not run filter-repo, do not delete anything):
- Confirm .git size and find the largest objects in history. Use:
  git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)'
  | awk '$1=="blob"' | sort -k3 -n -r | head -40
  Attribute the top blobs to paths and to the commits that introduced them.
- Which currently-tracked files are matched by a .gitignore rule (i.e. committed before the rule existed)?
  Use: git ls-files -i -c --exclude-standard  (and cross-check the 619 .wav).
- Total size of tracked working-tree files vs .git \u2014 how much of the 2.1 GB is history-only?
- Check the remote: git remote -v, and whether the published baseline is shared (README/docs say history
  predates the no-media policy and "this branch does not add more media or rewrite the published baseline").
- Check for large files in the CURRENT index that will keep growing (data/lectures/*/words.json? train.jsonl?).
- Is git-lfs configured or used anywhere? Check .gitattributes.
- How many untracked files does git status report, and is .gitignore keeping up with the working tree?

Propose options HONESTLY with their tradeoffs, given the stated policy of not rewriting the published baseline:
(a) leave history alone and only stop the bleeding (git rm --cached + shallow/partial clone guidance),
(b) git-lfs for future media, (c) a real history rewrite (BFG/git-filter-repo) and exactly what it would cost
and break. Do NOT recommend a rewrite as if it were free. Also quantify: what would a fresh clone cost a new
machine today, and what would each option reduce it to?`,
  },
  {
    key: 'tooling',
    prompt: `DIMENSION: Python tooling, dependency management, environments, and developer workflow.

Investigate:
- Read all 7 requirements*.txt and pyproject.toml. Build a table: which file, which workflow it serves,
  which venv it installs into, whether it is pinned, and where it is documented. Find overlaps and conflicts
  (same package, different versions across files).
- Find how each workflow is actually run today: grep README, AGENTS.md, .agents/skills/*, docs/ for the
  literal commands (.venv-transcribe\\Scripts\\python.exe etc). How many distinct invocation styles exist?
- Is there any linting/formatting/type checking happening at all? Check for inline noqa/type: ignore as a hint.
- Check Python version constraints (requires-python >=3.11) vs what the venvs actually are.
- Are there Windows-specific vs cross-platform splits (the -windows suffixed files)? Why?
- Look at cloud/ and colab/ \u2014 how do remote/GPU runs get their dependencies? Is it reproducible?

Propose a concrete modern toolchain for a SOLO researcher on Windows who is a TS/Next.js dev new to Python
tooling and who values SIMPLE CONSISTENT tooling over cleverness. Evaluate honestly:
- uv (astral) for env + dependency management replacing 7 requirements files + 5 venvs \u2014 including uv's
  dependency-groups / optional-extras story for the multiple workflow profiles, and uv.lock.
- ruff for lint+format (one tool, replaces black/isort/flake8), and whether to add it in --fix-nothing warn mode first.
- Whether to add type checking at all (ty/mypy/pyright) given the repo's stage, or skip it.
- A task runner so every workflow has ONE documented command. Compare: uv run scripts, a justfile, a Makefile,
  or python -m package CLIs. Pick one and defend it.
- Minimal CI (GitHub Actions) running the active tests + ruff, and whether CI is even worth it for a private solo repo.
Give the exact config file contents you would add, not just names.`,
  },
  {
    key: 'duplication',
    prompt: `DIMENSION: duplication, dead code, and near-identical modules across the whole repo.

Investigate with real evidence:
- The ~25 scripts/build_*.py gallery builders: diff several against each other. How much is copy-pasted
  HTML/CSS/JS templating? Quantify (e.g. "build_qa_gallery.py and build_probe_gallery.py share ~N identical lines").
- The scoring family (score_*.py, eval_metrics.py, transcript_accuracy.py, ecapa_score.py, voice_quality.py):
  is the same metric implemented more than once? Do any disagree?
- The enhance family (enhance_*.py at scripts/ root vs scripts/youtube_enhance/): is the flat set superseded
  by the package? Check git log dates on both.
- calibrate_gate.py vs calibrate_gate2.py, predictiveness.py vs predictiveness2.py,
  build_hi_review.py vs build_hi_review_v3.py \u2014 map every *2/*_v2/*_v3 pair and determine which is live.
- Repeated audio I/O, resampling, WAV read/write, path-building, and JSON-load boilerplate across the tree.
- Dead code: modules no test, doc, skill, or other module references AND whose git log shows no touch in months.
- Check for the same constant/threshold (sample rates, SIG/OVRL thresholds, model names) hardcoded in many files.

Propose: which shared modules to extract (name them and list their functions), which superseded files to
retire and HOW to retire them honestly (an archive/ dir with a README naming what superseded each, vs deletion),
and whether a shared gallery/report renderer (e.g. Jinja2 templates, or a tiny report module) pays for itself.
Give the top 5 extractions ranked by lines-of-duplication removed.`,
  },
  {
    key: 'web-artifacts',
    prompt: `DIMENSION: the generated web artifacts and deployment surface \u2014 site/, site-casting/, site-odia-check/,
voice_lab/, vercel.json, .vercelignore, the HTML-building scripts, and scripts/reference_editor/.

Investigate:
- What is each of site/, site-casting/, site-odia-check/? Read their tracked files and the scripts that build
  them (build_odia_check_site.py, build_narration_site.py, and the build_*gallery* family).
- Read vercel.json and .vercelignore. What actually deploys? Is more than one site deployed from one repo?
  Is there a deploy command documented anywhere?
- scripts/reference_editor/: read it. Is it a static page, a local server, a Flask/FastAPI app? What are its deps?
- How is HTML produced \u2014 f-strings? string concatenation? a template engine? Find the pattern and quantify.
- Are any of these review UIs genuinely long-lived tools (the reference editor, the read-along page) vs one-off
  galleries for a single experiment? Separate the two.
- Is any of this checked by a test? Does any of it break silently when the data format changes?

The owner is a TypeScript/Next.js developer. Propose honestly whether the long-lived review UIs should
(a) stay as generated static HTML but share ONE templating layer (Jinja2) and one CSS,
(b) become a small local Vite/Next app reading JSON from data/, or
(c) stay exactly as they are because they work and the churn is not worth it.
Defend the choice with the actual maintenance cost you measured, not with taste.`,
  },
]

phase('Survey')
log('Surveying 8 dimensions, each verified adversarially as it completes; external tooling research runs alongside.')

const RESEARCH = [
  {
    key: 'python-repo-tooling-2026',
    prompt: `Research the CURRENT (2026) state of Python tooling for a SOLO researcher's data/ML pipeline repo on Windows.
Use web search to get facts newer than your training data. Load tools with ToolSearch first:
  ToolSearch("select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa")
Prefer Exa for search. Firecrawl (via Bash: npx -y firecrawl-cli) costs credits \u2014 use it only if Exa fails,
and never crawl a whole site.

Answer with citations (URL + date):
1. uv \u2014 current status, whether it is the default recommendation now, how dependency-groups vs optional-dependencies
   work for a repo with several disjoint workflow profiles (transcribe / enhance / indic / api), uv.lock, uv run,
   and Windows support quality. Does uv replace the need for multiple venvs, or do you still need several?
2. ruff \u2014 current formatter maturity vs black, recommended pyproject config for a repo that is mostly scripts,
   and whether ruff format is safe to run over 300 existing files in one go.
3. Type checking in 2026: mypy vs pyright vs Astral's ty. Is any of them worth adding to a solo research repo?
   Be honest if the answer is "not yet".
4. Task runners: just vs make vs uv run vs poethepoet on WINDOWS specifically. Which has the least friction
   for someone on PowerShell?
Return concrete, copy-pasteable config snippets where you found them, and flag anything you could not verify.`,
  },
  {
    key: 'data-versioning',
    prompt: `Research how a solo ML/audio research repo should version and organize DATA in 2026, when the git repo
has already grown to 2.1 GB from committed audio.
Load tools first: ToolSearch("select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa").
Prefer Exa; Firecrawl (npx -y firecrawl-cli) costs credits \u2014 last resort only.

Answer with citations (URL + date):
1. DVC vs git-lfs vs "just rclone + a manifest in git" vs LakeFS/Oxen for a SINGLE developer with ~4 GB of
   re-fetchable audio and ~1 MB of precious transcripts. What does each actually cost in daily friction?
   Be concrete about the failure modes of DVC for a solo user.
2. Current best practice for repo data layout: raw/interim/processed conventions (cookiecutter-data-science
   and its successors) \u2014 what does the 2026 version look like, and is it still recommended?
3. Recording provenance for derived artifacts WITHOUT adopting a heavy orchestrator: lightweight run manifests,
   content-hash-addressed outputs, or a tool like Hamilton/Ploomber/Snakemake/Prefect. For a repo of ~130
   standalone Python scripts, which of these (if any) is worth introducing, and which are overkill?
4. Schema/validation for small JSON metadata records (lecture meta.json): pydantic v2 vs jsonschema vs
   dataclasses + a test. Current recommendation and why.
Flag clearly anything where the honest answer is "do nothing new".`,
  },
  {
    key: 'research-repo-patterns',
    prompt: `Research how successful open research repositories organize CODE, DOCS and EXPERIMENTS \u2014 specifically
repos that, like this one, accumulated many one-off experiment scripts alongside a few long-lived pipelines.
Load tools first: ToolSearch("select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa").
Prefer Exa; use Firecrawl (npx -y firecrawl-cli) only as a fallback \u2014 it costs credits.

Answer with citations and, where possible, NAMED real repos you can point at:
1. The "library core + thin experiment scripts" pattern: how do real ASR/audio/speech research repos
   (e.g. whisper-adjacent, espnet, NeMo, speechbrain, or smaller academic repos) split reusable code from
   one-off scripts? What directory names do they actually use?
2. How do they retire superseded experiments \u2014 delete, archive/ directory, git tags, a separate branch?
   What does a reader actually benefit from?
3. Documentation: how do research repos keep an answer-first research site separate from engineering docs?
   Real examples of MkDocs/Quarto/Jupyter Book setups that pair a docs site with a research site in one repo.
   Is one site with sections better than two sites?
4. CLI ergonomics: real examples of research repos exposing ~100 operations. Do they use one CLI with
   subcommands (typer/click), or many scripts? What do maintainers say in retrospect?
Give opinions grounded in what the cited repos actually do, and note where practice is genuinely split.`,
  },
]

const research = parallel(RESEARCH.map(function (r) {
  return function () {
    return agent(r.prompt, { label: 'research:' + r.key, phase: 'Research' })
  }
}))

const surveyed = pipeline(
  DIMENSIONS,
  function (d) {
    return agent(SCOUT + '\n\n' + d.prompt, { label: 'survey:' + d.key, phase: 'Survey', schema: SURVEY_SCHEMA })
  },
  function (result, d) {
    if (!result) return null
    return agent(
      SCOUT +
        '\n\nYou are an ADVERSARIAL VERIFIER for the dimension "' + d.key + '".\n' +
        'Another agent surveyed this dimension and produced the JSON below. Your job is to try to REFUTE it.\n\n' +
        '1. FACT-CHECK every observation and every piece of evidence by running the commands yourself against the\n' +
        '   real repo at ' + REPO + '. Mark anything you cannot reproduce as WRONG or OVERSTATED. Default to\n' +
        '   skepticism: a count you cannot reproduce is not CONFIRMED.\n' +
        '2. STRESS-TEST every proposal. For each, ask: does it break an existing test, an .agents/ skill, a\n' +
        '   documented command in README/AGENTS.md, a docs/ reference, or a research/ page? Does it violate an\n' +
        '   AGENTS.md rule? Does it create more churn than value for a SOLO developer? Is the named tool real,\n' +
        '   maintained, and actually good on Windows? Kill proposals that are fashion rather than leverage.\n' +
        '3. A proposal that touches files referenced elsewhere must state the guard (grep for references first,\n' +
        '   update them in the same change) in its corrected_change. If the surveyor omitted that, add it.\n' +
        '4. Report what the surveyor MISSED in this dimension \u2014 go look for it yourself.\n\n' +
        'Be specific and harsh. It is more useful to return 2 bulletproof proposals than 9 plausible ones.\n\n' +
        'SURVEY JSON:\n' + JSON.stringify(result, null, 2),
      { label: 'verify:' + d.key, phase: 'Verify', schema: VERDICT_SCHEMA, effort: 'high' }
    ).then(function (v) {
      return { dimension: d.key, survey: result, verdict: v }
    })
  }
)

const [dimResults, researchResults] = await Promise.all([surveyed, research])

const kept = dimResults.filter(Boolean)
const notes = researchResults.filter(Boolean)
log('Surveyed+verified ' + kept.length + '/' + DIMENSIONS.length + ' dimensions; ' + notes.length + '/' + RESEARCH.length + ' research briefs returned.')

phase('Critique')
const critique = await agent(
  SCOUT +
    '\n\nYou are a COMPLETENESS CRITIC. Eight dimensions were surveyed and adversarially verified, and three\n' +
    'external research briefs were produced. The combined output is below.\n\n' +
    'Go look at the real repo at ' + REPO + ' and answer ONE question: WHAT IS MISSING?\n' +
    'Specifically hunt for:\n' +
    '- A whole area of the repo nobody examined (cloud/, colab/, .agents/, .claude/, fastbook/, _work/, voice_lab/,\n' +
    '  the loose root .md files, .env.local / .hf_token secret handling, skills-lock.json).\n' +
    '- Cross-cutting problems that only show up BETWEEN dimensions (e.g. a docs page documenting a script that\n' +
    '  a duplication proposal wants to delete; a data move that breaks a hardcoded path in 20 scripts).\n' +
    '- Hardcoded absolute paths, Windows-only assumptions, and secrets committed or at risk.\n' +
    '- Anything that would make a reorganization DANGEROUS: scripts that write to paths outside data/,\n' +
    '  destructive operations, or irreproducible artifacts that would be lost in a move.\n' +
    '- Ordering hazards: which proposed change must happen before which other one.\n\n' +
    'Return prose. Be concrete, cite paths and commands. Name anything the eight dimensions got WRONG as a set.\n\n' +
    'COMBINED OUTPUT:\n' +
    JSON.stringify(kept.map(function (k) { return { dimension: k.dimension, verdict: k.verdict } }), null, 2) +
    '\n\nRESEARCH BRIEFS:\n' + notes.join('\n\n---\n\n').slice(0, 60000),
  { label: 'critic:completeness', phase: 'Critique', effort: 'high' }
)

phase('Synthesize')
const plan = await agent(
  SCOUT +
    '\n\nYou are the SYNTHESIZER. Produce the final reorganization plan for this repository.\n\n' +
    'INPUTS: eight adversarially-verified dimension reports, three external research briefs, and a completeness\n' +
    'critique. Only proposals in "surviving_proposals" are eligible; treat "rejected_proposals" as already dead\n' +
    'unless the critic resurrects one with a reason.\n\n' +
    'WRITE THE PLAN AS MARKDOWN, answer-first, for the repo owner (a TS/Next.js SWE, new to Python tooling,\n' +
    'solo, on Windows/PowerShell, who values simple consistent tooling and honest calibration over cleverness).\n\n' +
    'REQUIRED STRUCTURE:\n' +
    '## The verdict \u2014 3-5 sentences: what is actually wrong with this repo today, ranked.\n' +
    '## What is already good \u2014 name it honestly; do not propose churn on things that work.\n' +
    '## The plan \u2014 sequenced phases. For EACH phase give: the goal, the exact moves/commands, the new tool\n' +
    '   (if any) with the exact config file contents, the guard that stops it breaking something, how to verify\n' +
    '   it worked, and rough effort. Order phases so nothing breaks something a later phase depends on.\n' +
    '   Phase 0 must be the reversible, zero-risk wins.\n' +
    '## Target layout \u2014 an ASCII tree of the repo AFTER the plan, annotated.\n' +
    '## Tools introduced \u2014 a table: tool, what it replaces, why it is worth it, what it costs. Include tools you\n' +
    '   CONSIDERED AND REJECTED with the reason \u2014 that is as useful as the ones you chose.\n' +
    '## What I would NOT do \u2014 tempting changes that are not worth it here, with reasons.\n' +
    '## Open questions for the owner \u2014 decisions only they can make (e.g. history rewrite vs not).\n\n' +
    'RULES:\n' +
    '- Respect AGENTS.md: preserve every test; research=>research/ MkDocs, docs/=>project state; no narration code.\n' +
    '- Never present a claim as fact unless a verifier CONFIRMED it. If a number is disputed, say so.\n' +
    '- Be explicit about what is irreversible (history rewrite, deletions) and flag it for owner approval.\n' +
    '- Prefer few high-leverage changes. A plan the owner will actually finish beats a perfect one they abandon.\n' +
    '- Do not pad. No filler sections.\n\n' +
    'DIMENSION REPORTS:\n' + JSON.stringify(kept, null, 2).slice(0, 220000) +
    '\n\nRESEARCH BRIEFS:\n' + notes.join('\n\n---\n\n').slice(0, 70000) +
    '\n\nCOMPLETENESS CRITIQUE:\n' + critique,
  { label: 'synthesize:plan', phase: 'Synthesize', effort: 'max' }
)

return { plan: plan, critique: critique, dimensions: kept, research: notes }
