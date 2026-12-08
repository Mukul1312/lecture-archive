# SSGGSM Reconstruction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (recommended for this tightly connected first delivery) or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Status update, 2026-10-21:** This technical plan was not approved for execution. Mukul chose to work through chat and requested the clean-ddd-hexagonal skill to improve the model and plan. The local `ssggsm-reconstruction` planning repository and skill installation now exist, but no application code has been written. Use the [domain and workflow discussion](../../../../ssggsm-reconstruction/docs/domain-and-workflow.md) to settle the revised model before replacing this plan. The flat module layout, global `Store` contracts and task order below are historical proposals, not current implementation instructions.

**Goal:** Process the eleven local recording sets into a persistent reconstruction workspace that prepares related-source and boundary proposals, preserves the reviewed 4 April work, and lets Mukul resolve remaining questions in batches.

**Later discussion, 2026-10-21:** Read the maintained [project guide](../../../../ssggsm-reconstruction/docs/index.md), [context map](../../../../ssggsm-reconstruction/docs/context-map.md) and [research topic](../../../research/docs/reconstruction/index.md). This plan predates the full-catalogue review and training discussion. Its eleven-file delivery and flat module layout remain historical proposals, not current execution instructions.

**Architecture:** One local Python application with pure label, comparison and timeline functions, SQLite persistence, FFmpeg audio operations, and a loopback review page. Store audio outside Git and retain raw evidence beside derived proposals. Reuse narrowly from the existing projects, with no runtime imports from either checkout.

**Tech Stack:** Python >=3.11, standard-library SQLite/unittest/HTTP server, FFmpeg/ffprobe, plain HTML/CSS/JavaScript. Targeted ASR uses the existing cached local faster-whisper environment only when requested by an analysis job; the first inventory needs no model installation.

**Spec:** [Scope approved on 2026-10-20](../specs/2026-10-19-lecture-reconstruction-design.md), subsequently clarified as described above. No application implementation steps have run; repository and skill setup were performed separately at the user's request on 2026-10-21.

## Global Constraints

- "Reconstruction and organization come first."
- "Dates and session labels are generally trusted, while contradictions remain visible."
- "Automated suggestions and human confirmations have separate statuses."
- "A join records continuation separately from overlap or missing audio; an unknown gap duration stays unknown."
- "Session time of day may remain unknown."
- "Source spans use integer sample positions with their decoder and sample rate recorded."
- "Preserve original channels and decoded timing."
- "No enhancement, generated replacement speech or invented silence duration in reconstruction."
- "Keep large original audio, derived audio and model caches outside Git."
- "Rebuild only affected outputs after a change."
- "Do not launch corpus-wide transcription, downloads or paid services as part of this first delivery."
- Preserve every existing test in the source projects. New tests follow their risk-based cadence: focused tests after each slice, the new repository suite at integration checkpoints.
- Originals, the existing 4 April package and both source repositories remain inputs. Record any extracted code's original path, revision/hash and adapted contract in `REUSE.md`; keep the corresponding relevant tests.

## Execution location and file map

Create a separate local Git repository at `C:/Users/Mukul/code/personal-projects/ssggsm-reconstruction` during Task 1. It provides its own isolation; it is not a worktree of lecture-archive. If the sandbox requires elevation for the sibling directory, request the narrow tool escalation for this already-approved destination. Do not publish a remote repository or relocate original audio as part of these tasks.

Copy this plan, the approved design and the small inventory audit into the new repository with working relative links. Record the reconstruction ownership exception to lecture-archive ADR-0014 in its own short decision record; do not rewrite the old archive architecture.

| Files in the new repository | Responsibility |
|---|---|
| `pyproject.toml`, `.gitignore`, `README.md`, `AGENTS.md`, `REUSE.md` | Installation, original-media exclusion, commands and project rules |
| `src/ssggsm_reconstruction/{__init__,__main__,cli}.py` | CLI entry and command routing |
| `models.py`, `labels.py`, `catalogue.py`, `inventory.py`, `subtitles.py` | Typed records, ordered label clauses, catalogue/local intake and raw cues |
| `store.py`, `schema.sql`, `review_import.py`, `decisions.py` | SQLite transactions, approved-review import and decision history |
| `compare.py`, `boundaries.py`, `media.py`, `asr_probe.py`, `jobs.py`, `analysis.py` | Evidence generation, bounded audio probes and resumable jobs |
| `review.py`, `server.py`, `static/{index.html,app.js,style.css}` | Batch views, playback and durable review actions |
| `timeline.py`, `exports.py`, `coverage.py` | Pure edit mapping, checked rendering and source accounting |
| `tests/test_*.py`, `tests/fixtures/` | Focused regression cases; small text metadata and synthetic audio only |

Module paths in the following tasks are relative to `src/ssggsm_reconstruction/`. State root is an explicit CLI argument; SQLite, caches and exports live under it. Commands use `python -m ssggsm_reconstruction`. Development uses an isolated Python environment and editable install; tests use `python -m unittest`.

## Review Focus

- Same bytes under two labels, or one label on different bytes: retain both catalogue aliases; content identity must not erase contradictory labels. Task 1.
- Historical provisional notes coexist with later approval: import current revision-9 decisions without restoring revision-8 uncertainty or promoting unrelated unresolved facts. Task 2.
- Repeated prayers and shared verses resemble duplicate content: retain matches as evidence; do not auto-join or remove either source. Task 3.
- A stale browser or interrupted save can lose listening decisions: transactional saves reject stale revisions; restart preserves confirmed decisions. Task 4.
- Container duration, decoder timing, format differences and cues spanning a cut can silently damage an export: enforce decoded frame bounds and explicit unresolved-cut handling. Task 5.

## Shared contracts

Use frozen dataclasses for pure values and JSON-compatible dictionaries at SQLite/HTTP boundaries. Define these concrete records in `models.py` as tasks need them:

- `LabelClause(ordinal: int, raw: str, date: str | None, date_precision: str, session_code: str | None, scripture: str | None, part: str | None, issues: tuple[str, ...])`. Codes such as `ACD` retain their literal value without a guessed expansion.
- `Cue(number: int, start_ms: int, end_ms: int, raw: str)`; retain original subtitle words and overlapping speakers.
- `MediaFacts(sample_rate: int, channels: int, frames: int, decoder: str)`; `frames` is per channel, not interleaved scalar count.
- `SourceSpan(source_id: str, start_frame: int, end_frame: int)` uses a half-open interval.
- `Proposal(id: str, kind: str, source_ids: tuple[str, ...], evidence: dict, unresolved: tuple[str, ...])` is never a human decision.
- `ReviewDecision(id: str, subject_id: str, action: str, payload: dict, evidence_ids: tuple[str, ...], reviewer: str, supersedes: str | None)` supports `confirm`, `reject`, `correct` and `uncertain`. `payload` is validated by subject kind.
- `Assembly(parts: tuple[dict, ...], cues: tuple[dict, ...], frames: int, sample_rate: int, channels: int)` contains source and output coordinates, not synthesized missing time.

`Store(state_root: Path)` owns one database. Its public methods are `import_inventory(records: list[dict], catalogue: list[dict]) -> dict`, `import_review(bundle: dict) -> dict`, `recording(source_id: str) -> dict`, `snapshot() -> dict`, `upsert_proposals(proposals: list[Proposal]) -> None`, `save_decision(decision: ReviewDecision, expected_revision: int) -> int`, `session_plan(session_id: str) -> dict`, and `save_export(result: dict, expected_revision: int) -> None`. Add job operations in Task 3. None may overwrite raw inputs or silently replace confirmed decisions. A whole operation either commits or rolls back.

### Task 1: Useful inventory, label clauses and catalogue association

**Files:** Create project setup, `models.py`, `labels.py`, `catalogue.py`, `inventory.py`, `subtitles.py`, `store.py`, `schema.sql`, CLI files, `tests/test_inventory.py`, `tests/test_labels.py`, `tests/test_subtitles.py`.

**Interfaces:** `parse_label(label: str) -> list[LabelClause]`; `read_catalogue(path: Path) -> list[dict]`; `scan_sources(root: Path) -> list[dict]`; `parse_srt(text: str) -> list[Cue]`; `inventory(state: Path, catalogue: Path, sources: Path) -> dict` orchestrates the import.

- [ ] Create the separate repository and minimal project/test setup, including an `AGENTS.md` carrying the approved scope, risk-based testing and evidence rules. Track code and small fixtures; ignore audio, state, environments and secrets. Copy the approved documents with provenance.
- [ ] Write failing label tests with these assertions:

  ```python
  clauses = parse_label("91-04-04 ED PII & 91-04-05 CCAdi7.144 BBSR T81-91")
  assert [(c.date, c.session_code, c.scripture) for c in clauses] == [
      ("1991-04-04", "ED", None), ("1991-04-05", None, "CCAdi7.144")]
  assert parse_label("92-00-00 ED")[0].date is None
  assert parse_label("91-02-31 ED")[0].issues
  ```

  Include T79's `ED` before the next date, shared-date `ACD & ED`, and `31.3.91 ... & 1.4.91 ...` in this small table. A malformed date must not cause the following clause to inherit the preceding valid date silently.
- [ ] Run `python -m unittest tests.test_labels -v`; confirm the named behavior fails, then implement ordered date/session/reference clauses with calendar validation. Carry an explicitly established date only within the applicable label sequence; ambiguous punctuation produces an issue.
- [ ] Add inventory tests: eleven synthetic MP3/SRT/TXT sets produce 33 file references; repeated import is idempotent; two identical files retain two aliases; the same label with different hashes remains distinct; a missing companion is recorded as missing, never synthesized. Retain original label and cached catalogue row separately. Name-and-size matches are candidates until local content is checked.
- [ ] Extract the subtitle parser and its relevant existing tests. Add only any missing test for source cues with overlapping speakers and bracketed notes preserved. Matching text may remove editorial labels; exports may not.
- [ ] Implement streaming SHA-256 intake, explicit catalogue/local association, transactional SQLite storage and `inventory --catalogue PATH --sources PATH --state PATH`. Detect a source changed during hashing; report failure rather than cache a mixed read. Keep all catalogue rows even when their media are not local.
- [ ] Run `python -m unittest tests.test_labels tests.test_inventory tests.test_subtitles -v`. Manually run inventory on the eleven sets and confirm the report distinguishes catalogue entries, local recording aliases, local unique content and transcript availability. Save the report without claiming session completion.
- [ ] Commit the slice with explicit file paths: `feat: import reconstruction sources and ordered session labels`.

### Task 2: Preserve the approved 4 April work across restart

**Files:** Create `review_import.py`, `decisions.py`, `tests/test_review_import.py`, `tests/test_decisions.py`, a small `tests/fixtures/april4-reviewed.json`; extend store/schema/CLI.

**Interfaces:** `load_review_package(directory: Path) -> dict`; `validate_decision(decision: ReviewDecision, snapshot: dict) -> None`; Store's review/decision methods above. CLI: `import-review --package PATH --state PATH`.

- [ ] Write the import regression using a fixture derived from revision 9, retaining the contradictory historical draft notes:

  ```python
  assert result["approved_cuts_ms"] == {"B1": 4396760, "B2B": 2187900, "B3": 243360}
  assert result["rejected_boundaries"] == ["B2A"]
  assert result["class_time_of_day"] is None
  assert result["J1"]["gap_status"] == "possible"
  assert result["J2"]["gap_status"] == "reported_missing"
  assert result["J2"]["gap_duration_ms"] is None
  ```

  Also assert two reviewed assemblies, retention of evidence 001–008, no change of raw transcript `here` into `hear`, and an unknown preceding Q&A identity. A separate correction note retains the user's `hear` finding.
- [ ] Run `python -m unittest tests.test_review_import tests.test_decisions -v` and observe the missing behavior. Implement import from current boundaries, joins and `reviewed_assemblies`, using the build manifest only for actual source ranges. Hash/source mismatches fail visibly; unsupported package revisions require an adapter, not guessed field mappings.
- [ ] Test close/reopen and repeated import; both retain decisions and counts. A proposed replacement may open a conflict but cannot overwrite approval. Preserve prior decisions with an explicit `supersedes` reference when the reviewer corrects one.
- [ ] Re-run these two test modules. Manually import the real package and reopen state; confirm the 36:27.900 edit is current while 36:27.890 and the earlier 27:50.780 proposal remain historical.
- [ ] Commit: `feat: carry forward reviewed reconstruction evidence`.

### Task 3: Prepare explainable candidates with resumable analysis

**Files:** Create `compare.py`, `boundaries.py`, `media.py`, `asr_probe.py`, `jobs.py`, `analysis.py`; extend store/CLI; tests `test_compare.py`, `test_boundaries.py`, `test_jobs.py`, `test_asr_probe.py`.

**Interfaces:** `compare_transcripts(left: list[Cue], right: list[Cue]) -> dict`; `probe_media(path: Path) -> MediaFacts`; `detect_boundaries(path: Path, facts: MediaFacts, configuration: dict) -> list[dict]`; `transcribe_probe(path: Path, start_ms: int, end_ms: int, configuration: dict) -> dict`; `propose(snapshot: dict, evidence: list[dict]) -> list[Proposal]`; `run_analysis(store: Store, configuration: dict) -> dict`.

Jobs expose `analysis_key(source_hashes: tuple[str, ...], configuration: dict, version: str) -> str`, `Store.claim_job(key: str) -> dict`, and `Store.finish_job(key: str, result: dict | None, error: str | None) -> None`. Completed evidence is reusable only after its artifact checks pass. A stopped local worker's unfinished job is shown as interrupted and can be resumed explicitly by `analyze`.

- [ ] Write failing tests: a long shared passage produces an overlap candidate with cue coordinates; a shared verse alone produces no approved continuation; poor/no text match stays unresolved. Compare all local pairs for this small batch; use catalogue date/reference/part groups for larger batches, retaining unresolved sources for review.
- [ ] Add a synthetic audio case with a digital gap between signals. Assert only that the interval is detected and remains a candidate. It must not become `Evening Darshan`, `kirtan`, or a confirmed session split. Nearby excerpt text and the expected label sequence accompany the proposal. Keep left/right channel measurements distinct.
- [ ] Run `python -m unittest tests.test_compare tests.test_boundaries -v`, then implement transcript match locations and configurable FFmpeg silence analysis. Retain parameter values, decoder version and raw timestamps. Rank explicit conflicts and plausible joins using stated evidence rules, without presenting heuristic scores as accuracy probabilities.
- [ ] Add restart/cache tests: a completed job is reused; changing its source or analysis settings changes its key; editing a review note does not; a truncated cache artifact is rejected; failed/interrupted jobs cannot mark sessions complete. Implement `analyze --state PATH` with one local worker, progress and cancellation.
- [ ] Extract the existing cached-model, short-span ASR mechanics. Test with a fake runner that the requested start/end are used, original timeline offset is restored, and absence of the local environment/model yields `probe_unavailable` without downloading or falling back silently. Live probe execution is explicit via `probe --state PATH --source ID --start-ms N --end-ms N --python PATH --model PATH`; it does not run in automated tests.
- [ ] Run `python -m unittest tests.test_compare tests.test_boundaries tests.test_jobs tests.test_asr_probe -v`. Manually analyze the eleven sources and inspect the actual proposed evidence, especially T77/MDR20 and T78/MM4. Confirm the known 4 April decisions do not return as unresolved approval requests.
- [ ] Commit: `feat: prepare cached reconstruction evidence and review candidates`.

### Task 4: One persistent batch review page

**Files:** Create `review.py`, `server.py`, static files, `tests/test_review.py`, `tests/test_server.py`; extend CLI/decision validation.

**Interfaces:** `build_review(snapshot: dict) -> dict`; `save_review(store: Store, payload: dict, expected_revision: int) -> int`; `build_server(store: Store, port: int = 8771)` binds `127.0.0.1`. CLI: `review --state PATH [--port N]`. Routes: `GET /api/review`, `GET /media/<registered-source-id>` with byte ranges, `POST /api/decisions` with revision and process token. No arbitrary file-path route.

- [ ] Write failing workflow tests: a batch contains proposed decisions, evidence and adjustable source time windows; saving confirmed or uncertain findings survives restart; a stale revision receives conflict status and loses no decision. A new conflicting proposal links to the prior confirmation rather than clearing it.
- [ ] Run `python -m unittest tests.test_review tests.test_server -v`. Reuse cue navigation and playback patterns from `reference_editor`, adapting to boundaries and joins. Let the reviewer set an edit point, confirm/reject a proposal, or leave it uncertain. Show ordered source ranges for virtual session playback before full export.
- [ ] Add minimal route regressions for registered-source range playback, escaped transcript/label text, unknown source/path traversal refusal and rejected cross-origin mutation. Save decisions transactionally before updating the UI; report failed saves visibly.
- [ ] Add review-session counters for elapsed active review time, questions resolved, proposal corrections and remaining uncertainties. Pause the timer on explicit stop or page hide; label it browser-measured review time, not an exact measure of human attention. Preserve aggregates across restart.
- [ ] Run the two focused modules. Manually open the page, play/seek both sides of a join, change context length, save an uncertain decision, close/reopen and confirm it persists. Check desktop and narrow-screen usability and that reviewed 4 April remains clearly distinguished from pending days.
- [ ] Commit: `feat: review reconstruction exceptions in one local workspace`.

### Task 5: Sample-checked assembly and complete source accounting

**Files:** Create `timeline.py`, `exports.py`, `coverage.py`, `tests/test_timeline.py`, `tests/test_exports.py`, `tests/test_coverage.py`; extend media/store/CLI.

**Interfaces:** `assemble(parts: tuple[SourceSpan, ...], cues: dict[str, list[Cue]], facts: dict[str, MediaFacts]) -> Assembly`; `coverage(snapshot: dict) -> list[dict]`; `export_session(store: Store, session_id: str, destination: Path) -> dict`. CLI: `export --state PATH --session ID --output PATH`.

- [ ] Port all three existing pure timeline tests, adapting their call signatures but preserving their assertions: words and speaker overlaps survive, out-of-bounds parts fail, and a cue crossing a cut is refused. Add the real 4 April source-frame fixture and assert the two output frame totals and exact once-only partition of T80.
- [ ] Run `python -m unittest tests.test_timeline -v`. Generalize the small verified timeline function. Use current approved cuts from Store; historical candidates must not influence output. Mixed sample rates/channel layouts produce an explicit unsupported-format review item in v1; never downmix or resample silently.
- [ ] Write synthetic stereo export tests: output FLAC decodes to the exact concatenated source frames in both channels; a non-frame-aligned MP3 container duration cannot change cuts; source mutation or a stale plan aborts export; an existing output is never overwritten. Use full decoding and sample trimming with the same recorded FFmpeg decoder; container milliseconds alone cannot prove bounds.
- [ ] Implement export as staged FLAC, optional MP3 derivative, SRT/TXT and source-to-output JSON/CSV. Verify FLAC PCM against source slices and MP3 decoded frame count before publication. Unknown join loss is documented without filling silence. A crossing cue stays unresolved until the reviewer supplies an explicit, traceable correction/split; do not automatically clip its text or audio.
- [ ] Implement coverage as a partition of each source's full decoded frame range. Every interval is assigned, an explicitly identified alternate, or pending. Unexpected overlapping assignments are conflicts; pending intervals are visible and retained. Session completion and source-file completion are separate fields.
- [ ] Run `python -m unittest tests.test_timeline tests.test_exports tests.test_coverage -v`. Manually export the approved 4 April plans to a new destination and compare their decoded source maps and PCM with the preserved originals; do not overwrite or require another listening pass on unchanged verified material.
- [ ] Commit: `feat: export traceable sessions with audio and coverage checks`.

### Task 6: Run the eleven-recording acceptance batch

**Files:** Create `tests/test_batch.py`, `docs/first-batch.md`; update README command examples. Keep generated reports under the external state root.

**Interfaces:** Compose the previous CLI commands. `batch_report(store: Store) -> dict` in `coverage.py` reports catalogue/local counts, source allocation, proposal/decision counts, job elapsed times, failures and recorded review time.

- [ ] Add one synthetic end-to-end regression: inventory -> approved-review import -> analysis -> decision -> restart -> export -> coverage. Assert an uncertain join remains pending and cannot silently enter a completed export. Run `python -m unittest tests.test_batch -v` before and after implementing the report composition.
- [ ] Run the full new repository suite once at this integration checkpoint: `python -m unittest discover -s tests -t . -v`. Record passed/failed/skipped counts accurately. Any extracted source tests remain intact in their original repositories.
- [ ] Run the real batch with these explicit inputs: the cached `audio-index.json`, `C:/Users/Mukul/Downloads/SSGGSM-lectures`, and `lecture-archive/data/reference/reconstruction/1991-04-04`. Expect 5,936 cached catalogue rows and 11 local recording aliases/33 files, while unique audio-content and session counts are measured rather than assumed.
- [ ] Inspect and save a prioritized review batch for the remaining dates. Carry 4 April as reviewed; start prospective day review with 5 April. Include unresolved T78/MM4 association and T77/MDR20 overlap work. A later catalogue or acoustic clue can reopen a specific conflict, with the old finding retained.
- [ ] Report separately: implemented functionality, automated test results, real-file smoke checks, and questions still needing human listening. Include measured compute/review counts; do not extrapolate a corpus-wide speed or error rate from this batch.
- [ ] Commit: `test: verify the first reconstruction batch workflow`. Native execution ends with one independent whole-change review; fix any material findings and run the affected tests. No remote publication is implied.

## Plan self-review and handoff

Coverage: catalogue/clauses (Task 1), existing evidence (Task 2), proposed matches/transitions and targeted ASR (Task 3), durable batch review and human-time measurement (Task 4), exact exports/coverage (Task 5), real eleven-file delivery (Task 6). Fine activity segmentation and full transcript correction stay deferred as in the approved design.

The first runnable checkpoint is Task 1's inventory, followed by preserved review state in Task 2. No implementation task depends on a remote service, a new model download, or a decision about every original recording.

Recommended execution: the primary agent implements these six dependent slices in this session, with focused checks after each and one independent review at the end. Subagent-driven execution is the alternative if Mukul prefers a separate implementation/review handoff per task. Await review of this plan and the execution choice before Task 1.
