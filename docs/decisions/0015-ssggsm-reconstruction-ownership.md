# ADR-0015 — SSGGSM reconstruction has separate ownership

**Date:** 2026-10-21 · **Status:** Accepted scope, recording Mukul's 2026-10-20 agreement and 2026-10-21 clarifications.  
**Governs:** Ownership of SSGGSM session reconstruction; no relocation of existing transcription, enhancement or narration implementations.  
**Partially supersedes:** ADR-0013 decision 1's two-repository limit and ADR-0014 decision 2's repository placement, only for this reconstruction application.

## Context

Mukul requested a separate repository for reconstructing historical sessions from CD recordings. The local `ssggsm-reconstruction` planning repository now exists. The subsequent catalogue review and discussion broadened the model beyond the eleven local examples: mixed sessions, alternate copies, excerpts, continuation, gaps and reviewed decisions need archive-wide identity and provenance.

## Decision

Reconstruction requirements, the proposed domain model, review decisions and future assembly workflow belong to `ssggsm-reconstruction`. Its [project guide](../../../ssggsm-reconstruction/docs/index.md) and [ADR-0001](../../../ssggsm-reconstruction/docs/decisions/0001-reconstruction-ownership.md) are the maintained entry points.

Transcription, enhancement and archive research stay here. Narration stays in `narrator-voice`. Existing reconstruction evidence, especially the reviewed 4 April package, stays preserved at its current location; future import must retain attribution and revision history.

The user initially works through chat. Additional repositories, shared packages and trained models are options for evaluation, not implementations or approved dependency selections. The [proposed context map](../../../ssggsm-reconstruction/docs/context-map.md) separates evidence exchange from code reuse.

## Consequences and alternatives

Keeping reconstruction inside this repository was possible, but the user chose distinct ownership. A general archive rewrite is not restarted. Reuse is limited to components the actual workflow needs, with provenance and relevant tests. Code extraction and repository publication have not been performed by this documentation change.

Revisit integration choices when the first workflow needs a stable external contract, a second consumer needs a shared implementation, or model/data releases require independent ownership. The older implementation plan remains unapproved for execution; its eleven-file fixture set is not the whole project scope.
