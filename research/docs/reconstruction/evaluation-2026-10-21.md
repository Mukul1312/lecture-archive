# Evaluate reduced review effort and correct reconstruction

The proposed experiment asks whether targeted transcription plus whole-recording acoustic analysis reduces human review while retaining session boundaries and finding useful continuations. It also measures whether trainable activity models add useful information. This is an evaluation design, not a claim that a pipeline exists.

Date: 2026-10-21. An [initial local batch](first-batch-2026-10-21.md) now reports exploratory transcript/signal measurements and two transitions confirmed by Mukul's listening. Exact edit points and further associations remain unresolved. It does not complete the controlled comparisons below. See also the [tool survey](tool-survey-2026-10-21.md).

## Start with representative cases

Use the complete catalogue for candidate discovery. Select audio cases that cover ordinary adjacent continuations, internal class/darshan changes, quiet closing phrases, repeated verses, alternate transfers, partial overlaps, different visits, partial dates and uncertain material. The eleven local recordings are immediately available fixtures; they are not the project's scope or a representative sample by themselves.

The 4 April revision-9 decisions must survive every run. Known checks include retaining post-class Q&A after the first thank-you, the approved T80 cut at 36:27.900, J1/J2 continuation with uncertain missing duration, and unknown class time of day. These answers are already known, so report regression results separately from results on newly reviewed cases.

## Compare approaches on the same cases

| Arm | Evidence available | Purpose |
|---|---|---|
| A | Labels, neighbouring candidates, short head/tail ASR | Baseline for continuation proposals |
| B | A plus acoustic scan of the entire recording, ASR around candidate changes, adaptive expansion | Test whether internal changes can be found with less transcription |
| C | Full raw transcript plus the same labels and audio analysis | Measure added value and compute cost of full transcription |
| Matching comparison | Same query/reference intervals for audfprint, Olaf and Panako | Compare actual shared-audio retrieval, timing estimates and false matches |
| Activity comparison | Generic labels, frozen features with a trained head, then fine-tuning if needed | Measure kirtan/prayer/teaching/Q&A support, separately from session decisions |

Three-minute head/tail windows are an initial parameter to vary, not an accepted rule. Extend a window when it contains no useful context. Preserve opening music even when the analysis seeks later speech. A label implying several sessions triggers additional investigation if the acoustic scan finds none. Unanalysed and unresolved ranges remain visible.

## Reference labels and leakage

Write annotation guidance before training: what qualifies as prayer, kirtan, teaching, Q&A, mixed and unknown; how to mark an uncertain boundary; and how recording gaps differ from pauses. Use original-source time ranges and preserve label revisions.

Split by the underlying session and its related copies/excerpts. Avoid sharing overlapping audio across training, validation and test. Withhold a visit or recording condition where sufficient examples exist. Keep unresolved identity groups together conservatively until reviewed. Unreviewed automatic suggestions are not ground truth.

For a subset, have a second listening pass assess ambiguous annotations. Report disagreements and the reference's uncertainty. No fixed number of required training hours is asserted before seeing learning curves and class coverage.

## Report useful measures

- Continuation precision and recall, with false joins inspected individually. A correct association may still contain a gap.
- Internal session-boundary recall and spurious boundaries per recording hour, including quiet closures and continuous-speech transitions. Report timing error against reviewed points or acceptable intervals; do not hide misses in an average.
- Shared-audio retrieval precision/recall and coverage, with real and synthetic speed/noise tests reported separately. No fingerprint hit is not proof that a passage is absent.
- Per-activity precision/recall and confusion, including mixed/unknown handling. Exact cut accuracy is a separate measure from window classification.
- Human review minutes and corrections per session, audio minutes transcribed, compute time, storage and any actual cost. Separate one-time indexing/training from per-recording inference.

Report how much source material remains unresolved. A high automatic acceptance rate is not success if difficult portions disappear from the denominator.

## Durable results

Store source hash, decoded clock, channel/preparation choices, analysed interval, tool/model/checkpoint revision, parameters, outputs and the reviewed finding. Cache only against that complete identity. Recover interrupted work without silently redoing completed expensive stages.

Choose tools and any automatic decision thresholds from held-out measurements. A score imported from another dataset does not become a confidence percentage here. A model update may create a new proposal; it cannot silently replace a reviewed decision.

The next concrete output is a comparison of proposals and review effort on the selected cases, with an error catalogue. That evidence should determine the implementation plan and whether a separate model-training repository is useful.
