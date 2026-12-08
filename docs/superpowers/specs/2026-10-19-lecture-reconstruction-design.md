# SSGGSM reconstruction: proposed first version

Date: 2026-10-19. Status: initial scope approved by Mukul on 2026-10-20 ("Yes I agree"). On 2026-10-21 Mukul chose to work through chat and requested a DDD-based revision. The separate local planning repository now exists with the requested skill installed; application implementation has not started.

The current [domain and workflow discussion](../../../../ssggsm-reconstruction/docs/domain-and-workflow.md) carries those clarifications. The scope and source evidence below remain useful; its architecture details are being revised with the user. The earlier technical plan is not approved for execution.

## Outcome

**Later discussion, 2026-10-21:** The maintained [project guide](../../../../ssggsm-reconstruction/docs/index.md) now records the full-catalogue scope, neighbouring-CD search priority, adaptive transcription/acoustic-analysis proposal, trainable segmentation option and proposed context map. The eleven recordings below remain initial fixtures. See [ADR-0015](../../decisions/0015-ssggsm-reconstruction-ownership.md) for repository ownership and the [research topic](../../../research/docs/reconstruction/index.md) for evidence. No replacement implementation plan is approved.

Create a dedicated local repository, proposed name `ssggsm-reconstruction`, that turns recording collections into dated sessions with traceable source ranges. Reduce Mukul's listening and repeated explanations by doing catalogue matching, transcript comparison, candidate preparation and consistency checks before presenting a batch of uncertain decisions.

Reconstruction and organization come first. Raw AI transcripts are useful evidence even with errors. Dates and session labels are generally trusted, while contradictions remain visible. The existing 4 April work is a reviewed example, not an automation accuracy benchmark for the whole archive.

Success means less human review time per reconstructed session, with no lost source material or hidden uncertainty. Merely moving the current chat workflow into a website would not meet this requirement.

## Evidence inspected

The saved [inventory audit](../../../data/reference/reconstruction/planning/2026-10-19-inventory.json) records input hashes, methods and results.

- The local `audio-index.json`, generated 2026-09-18, contains **5,936 distinct item/filename entries**, with **7,377.85 hours** in its duration metadata. These are audio-file entries, not a verified count of unique CDs or sessions. The user's roughly 3,000 CD entries may represent another selection; its exact mapping is not established.
- **1,954 filenames contain `&`**; **1,515 records contain more than one distinct full date** in the parsed label. These are filename properties, not measured session counts.
- All **11 local MP3s** have an exact filename and size match in this snapshot. Their bytes were not hashed against the remote catalogue in this audit. Each has an SRT and TXT companion.
- The snapshot's 4 April date candidates are T79, T80 and T81. Its 5 April candidates are T81, T82 and T83. This is a search of cached metadata, not a fresh remote search.
- The older recovered lecture database contains **429 rows**; it is a separate transcription catalogue, not the full recording inventory.
- Across all **55 pairs** of local SRT files, T77/MDR20 share **4,012 distinct contiguous twelve-word windows** after the audit's English-text normalization. T78/MM4 share none under that method and have different transcript openings. The first pair merits audio overlap comparison; the second merits checking the label/transcript association. Neither result proves audio identity or difference.

One concrete catalogue defect matters: T81's independent `date` and `verse` fields pair 4 April with CC Adi 7.144. Its label actually assigns that class to 5 April. Import ordered session clauses; do not join a file's first date to its first scripture reference.

## Options and recommendation

1. **Dedicated reconstruction repository — recommended.** Own the recording-to-session workflow and reuse small proven pieces from the existing repositories. It gives this work a clear entry point and keeps transcription experiments and narration policy outside its implementation.
2. **Extend lecture-archive.** Less initial extraction, but the reconstruction workflow would share an already broad research workspace. Feasible if a separate repository is not desired.
3. **Build a general archive platform now.** Would combine transcription, enhancement, fine segmentation and publishing before reconstruction has been measured. Defer this approach.

The proposed new repository follows the present user direction. Earlier ADR-0014 preferred incremental archive work inside `lecture-archive`; record the narrower reconstruction ownership decision when this proposal is accepted. Retain its useful principle: extract only code the first real workflow needs.

## Workflow

1. **Import once.** Read the cached catalogue and local recording/transcript files. Preserve raw labels, source paths and metadata provenance. Distinguish files, physical CD identifiers when present, and reconstructed sessions.
2. **Group related material.** Parse ordered date/session/reference/part clauses. Search all dates on a CD, alternate sources and adjacent catalogue entries. Ambiguous clauses stay unresolved rather than acquiring an invented date or session code expansion.
3. **Prepare proposals automatically.** Read relevant transcript passages, compare tails/heads and alternate copies, and examine candidate audio transitions. Silence and background changes locate candidates; neither proves a session change. A repeated verse alone cannot prove continuity. Use short local ASR probes only where existing transcripts are insufficient, keeping their output provisional.
4. **Review a batch of exceptions.** Show the suggested decision, evidence, uncertainty, synchronized transcript and adjustable audio context together. Group related questions so the reviewer can approve or correct a day's reconstruction in one sitting. Retain corrections; do not ask the same resolved question again unless new evidence conflicts.
5. **Assemble and check.** Export approved source ranges, retimed subtitles and a source-to-output map. First preview the source ranges without re-encoding the full day. Rebuild only affected outputs after a change.

The assistant owns candidate preparation and evidence comparison. The user reviews unresolved listening judgments and conflicts. Automated suggestions and human confirmations have separate statuses. Initially no numerical confidence threshold promotes a suggested boundary into a human-confirmed one.

## Small local implementation

Use Python for catalogue, analysis and assembly, a local SQLite database for searchable state and resumable work, and a local browser review page. Export portable JSON decisions and edit maps. Keep large original audio, derived audio and model caches outside Git.

Persist five distinct kinds of record: source recording, session, source span, join, and decision. A join records continuation separately from overlap or missing audio; an unknown gap duration stays unknown. Decisions cite the actual source and analysis version and retain superseded evidence. Source spans use integer sample positions with their decoder and sample rate recorded. Session time of day may remain unknown.

Cache work by source content and processing configuration. A transcript note should not trigger audio decoding again. Interrupted work resumes from completed artifacts. Failure must remain visible and must not advance the recording to complete. This needs one local process and a small job table, not a distributed workflow platform.

## Reuse map

| Existing code or evidence | Intended reuse | Limit |
|---|---|---|
| `data/research/ssggsm-2026-09/transcript-check/build_index.py` and `audio-index.json` | Date/reference parsing ideas and initial catalogue | Script has top-level work; extract pure functions and add ordered session-clause parsing rather than importing it wholesale |
| `data/reference/reconstruction/1991-04-04/work/timeline.py` and verified assembly artifacts | Source ranges, cue retiming, frame checks and reviewed decisions | Current builder is tied to one date and map revision; generalize through focused cases |
| `scripts/ggsm_transcription/intake.py` and `asr.py` | Media probing, source identity, cached local Whisper and targeted spans | Existing ASR adapter supports a pinned small model and is coupled to its job store; use only needed mechanics |
| `scripts/reference_editor/` | Playback, cue navigation and saving review work | Reconstruction reviews joins and boundaries, not every transcript word |
| `scripts/forced_align.py` | Spoken-word filtering and timing invariants where alignment is needed | Forced alignment is not a session detector and should not be a prerequisite for all recordings |
| `data/research/ssggsm-2026-09/refprep/boundary/` | Earlier exploratory boundary measurements | One-tape experiments, not a validated archive-wide classifier |
| `narrator-voice/.../platform/storage/local_files.py` | Atomic saves and protection against overwriting artifacts | Extract narrowly with provenance and relevant tests; do not import narration policy |
| `narrator-voice/.../infrastructure/pcm_audio.py` | Sample-offset and dry-assembly validation patterns | Its contract is mono PCM16 at 44.1 kHz and inserts specified gaps; do not apply that contract to original stereo lectures |

Preserve original channels and decoded timing. No enhancement, generated replacement speech or invented silence duration in reconstruction. Detailed kirtan/prayer/teaching/Q&A segmentation remains later work; known human labels can already be stored.

## First delivery and acceptance

The first delivery processes **all eleven local recordings as one batch**. It imports the full cached catalogue for finding related sources without downloading it all, carries forward the reviewed 4 April state, and produces a prioritized list of remaining source associations, boundaries and joins. Use 5 April as the next prospective review case; the exact output is established by its evidence, not assumed from 4 April.

Acceptance checks:

- All 11 sources and 33 files accounted for; no material silently discarded or counted as reconstructed solely because a label parsed.
- T81's class assigned to 5 April; partial/unknown dates remain explicit.
- Existing 4 April decisions survive import, restart and regenerated proposals, including the 36:27.900 cut, possible J1 loss, reported J2 loss and unknown class time of day.
- T77/MDR20 overlap and T78/MM4 association uncertainty appear as distinct review tasks, not automatic duplicate deletion.
- Reviewed assembly preserves approved frames and original transcript words; cuts crossing subtitle cues require an explicit resolution.
- Each source span is assigned, identified as an alternate, or visibly pending. Every output range traces back to a source.
- Record human review minutes, decisions requested, corrections to proposals, unresolved cases and compute time. Measure the next batch before promising a throughput or autonomous acceptance rate.

Use focused tests for these actual cases and synthetic audio for cut/assembly integrity. Preserve existing tests when extracting code. Do not launch corpus-wide transcription, downloads or paid services as part of this first delivery.

## Current delivery status

Completed: repository inspection, catalogue recount, local file matching, all-pairs transcript comparison, initial scope approval, and creation of the separate local planning repository with a verified copy of the requested DDD skill. No application code, commits, model runs or audio changes were made. The [earlier implementation plan](../plans/2026-10-20-ssggsm-reconstruction.md) is retained as historical planning material; discussion now follows the shorter domain and workflow guide linked above.
