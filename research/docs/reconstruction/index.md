# Reconstructing SSGGSM sessions

We can combine catalogue labels, targeted transcription, audio comparison and segmentation to prepare reconstructions for review. **Mukul confirmed the initial transitions and edit points in T77 (29:30.000) and T83 (03:05.500), the Loknath Goswami discussion's continuation into T77, and the T82-to-T83 Evening Darshan continuation from the devotees' background Hare Krishna kirtan. The first local experiment also mapped two groups of shared passages and exposed missed boundaries in a simple acoustic baseline.** Other session bounds, assembly cuts and completeness remain unresolved; a complete reconstruction system and archive-wide performance remain unvalidated. The immediate objective is to reduce the steward's listening and repeated decisions while preserving every source and unresolved portion.

Updated 2026-10-24. This section contains measured research and evaluation proposals, labelled separately. Project decisions and the maintained workflow guide live in the sibling `ssggsm-reconstruction` repository, starting at `docs/index.md`.

The proposed ED beginning around 02:30–02:50 within T82 was reviewed as **uncertain**. It remains unresolved, neither confirmed nor rejected; no cut is approved. The earlier confirmed transitions and continuations are retained. Further evidence is needed before another listening request for this candidate.

## What the discussion established

- Reconstruction and organization come first. Existing AI transcripts are useful evidence despite errors; the estimated 15–20% inaccuracy was Mukul's estimate, not a measured error rate.
- Dates and session labels are generally reliable. Parsed spreadsheet columns are interpretations and can lose information from those labels.
- Search neighbouring CDs within the relevant series first. Mukul reports that these usually resolve continuations. Wider searches are an escalation for unresolved cases and possible recording reuse across visits; reuse is not established merely by a mixed-date label.
- Segmentation includes kirtan, prayers, teaching and Q&A as well as historical session boundaries. Training or fine-tuning models for this archive is an option to evaluate.
- Mukul initially works through chat. The assistant prepares evidence and focused listening questions; reviewed findings persist independently of the chat.

Mukul clarified that the READ ME expansion of **ACD** was guesswork. Preserve ACD as the raw label; explanatory code expansions and other derived interpretations need corroboration. This does not change his trust in raw dates/session labels.

## Catalogue evidence

The full local `All Tapes` CSV was processed: **5,934 data rows, 17 columns**, with contiguous spreadsheet row numbers 2–5935. The complete `READ ME - Caveats` tab was read from the XLSX: **93 populated rows**, ending at row 99. Other tabs were excluded at Mukul's request.

| Observation | Interpretation limit |
|---|---|
| 1,534 rows have `Sessions Detected > 1` | This field counts parsed dates. T80, row 1190, has value 1 despite containing the reviewed class and Evening Darshan. |
| 3,371 rows say `Likely Duplicate Copy = Yes` | READ ME says the grouping is heuristic and not verified by listening. |
| 75 rows have no parsed date; 110 have a partial date | Preserve uncertainty; absence from a parsed field is not absence from the recording. |
| Group G1314 contains 19 entries | Labels include morning/evening lectures, prayers, excerpts and an entire class. Group membership does not establish interchangeable audio. |
| Row 3488 mentions 1992, 1993 and 1995 | Some candidate searches must cross years; this does not establish how the recording was made. |

Sources in `C:/Users/Mukul/Downloads/`:

| Snapshot | Local modified date | SHA-256 |
|---|---|---|
| `SSGGSM_Tape_Catalog_1985-1996.xlsx` | 2026-07-31 | `a28e2945a94eda86660ba60ad34a4c2aaeb693bfc6a4d511aa2e70bdcfd3c0b3` |
| `SSGGSM_Tape_Catalog_1985-1996 - All Tapes.csv` | 2026-09-18 | `675a72fdae89ec001d8c0da165884cc618502a2cb139a80daabc541cff8ca3c1` |

The snapshots differ; do not combine their derived group counts as if they were one version. The separate cached archive.org index has 5,936 entries. These counts describe inventories, not verified unique sessions or physical CDs. Mukul confirmed that the Downloads copy may be used when the live sheet is inaccessible.

Audit artifacts are under `.firecrawl/ssggsm-workbook-2026-10-21/`, including `analysis-summary.json` and the extracted selected tabs. These local artifacts are evidence, not a public dataset or a new source of recording truth.

The [dense T77/MDR20 comparison](overlap-map-2026-10-23.md) now supports matching windows across 94.4% of T77 and 92.3% of MDR20, measured against each whole file. Their shared portions occur in reversed order. The approved T77 transition maps near MDR20 01:13:18.9; unresolved material and the unapproved MDR20 edit candidate remain explicit. These are coverage measurements, not accuracy or completeness claims.

Mukul subsequently reviewed the MDR20 interval between portions: approximately source 42:18?43:35 contains silence, with no words or background noise heard. He also reports silence after approximately source 1:29:48 in the physical-end excerpt and identifies ?Entering into? as the first audible opening words. The opening timestamp and preceding non-speech were not specified. These content findings are recorded separately from exact edits; internal discrepancies and assembly cuts remain unresolved.

Two [T77 draft recorded portions](first-batch-2026-10-21.md#t77-recorded-portions-exported-2026-10-23) now use the already approved 29:30 cut: the 1 April ED continuation (29:30) and the 2 April SB 8.5.23 portion (58:17.879). Audio and uncorrected AI transcript files are available; earlier-source joins and historical completeness remain open.

The [earlier recording's trim is approved and exported](first-batch-2026-10-21.md#approved-trim-exported-evening-darshan-start-review-ready) at **1:31:56.000**, retaining every recorded ending sound. The mixed-source MP3/FLAC and all 821 uncorrected AI cues are available, with the excluded 6:03.484 silent tail preserved separately. The two FLACs account for every decoded source frame. Mukul reports the same discussion continuing throughout the later 1:10:45–1:13:25 excerpt, so that proposed transition is not supported. The [earlier 46:50–48:35 excerpt is also reviewed](first-batch-2026-10-21.md#lecture-and-following-qa-confirmed-as-one-session): the lecture delivery ends at “thank you,” followed by Q&A belonging to the same lecture. Both questions are answered, with no new session cut. Mukul further clarified that this earlier lecture was delivered in the temple hall, followed by Q&A while walking toward the bhajan kutir; the background changes within the same lecture. The Evening Darshan start and remaining assembly edits are unresolved. The same-session continuation into T77 remains confirmed.

The [T83 exports](first-batch-2026-10-21.md#t83-portions-exported-next-comparison-is-t78-to-t79) use the approved 03:05.500 cut: a **3:05.500** 5 April ED continuation and **58:05.122** of 6 April class/labelled-ACD material kept together. All native frames and 455 AI cues are retained. The **3 April T78 → T79 continuation is now confirmed by Mukul**, based on the same song discussion. The [local KKSongs lookup](first-batch-2026-10-21.md#t78-to-t79-confirmed-through-manah-siksa) corroborates a Sanskrit **Manah Siksa verse-4 → verse-5** progression. The earlier setting-change observation stays attached to its own excerpt. Exact joins and full session bounds remain open.

The [T78 transition and cut are approved](first-batch-2026-10-21.md#t78-transition-approved-and-both-recorded-portions-exported): **2 April ED → 3 April SB 8.5.24 at 49:15.000**, with the background change confirmed by Mukul. The [two exports](http://127.0.0.1:8767/t78-drafts-001/) last **00:49:15.000** and **00:40:09.820**, preserving all source frames and 854 AI cues. The 3 April class continues into T79. The edit after its reported closing is approved at 14:20.000; the following discussion may still belong to the same session. Historical session extent and the exact cross-CD join remain unresolved. No repeat cut review is pending.

The [T79 follow-up and reassessment](first-batch-2026-10-21.md#t79-reassessment-an-approved-edit-is-not-a-historical-session-boundary) record **14:20.000 as an approved edit**, while session grouping remains unknown. Mukul identifies C as the same Manah Siksha topic and suggests it may be the same session. The [sequence review](http://127.0.0.1:8767/t79-sequence-001/) connects the specific mind/friend/enemy and verse-4 teachings across the acclamation. Class-following discussion and ED revisiting the teaching remain plausible. B’s ED finding is retained; its beginning remains unlocated. No repeat A/B/C or cut review is pending.

T79 is now **saved unresolved for later**, at Mukul’s request. The [next comparison](http://127.0.0.1:8767/continuation-004/) checks **T81’s ending → T82’s opening on 5 April** (about **3:33**), asking whether the class or its follow-up continues across the CDs. The earlier uncertain boundary inside T82 is not being repeated.

## Read next

- [T77 and MDR20 source map](overlap-map-2026-10-23.md): dense comparison, the corresponding session transition and unresolved material.
- [First local batch](first-batch-2026-10-21.md): 11 recordings, three human-confirmed transitions with approved cuts, three confirmed continuations, corpus-backed quotation evidence, reordered shared passages and acoustic misses.
- [Repository survey and training options](tool-survey-2026-10-21.md): what published implementations actually provide.
- [Evaluation design](evaluation-2026-10-21.md): how to compare approaches without learning the answers from duplicate recordings.

The reviewed 4 April package remains at `data/reference/reconstruction/1991-04-04/`. Its current reconstruction map is revision 9. It is a regression case with human listening findings, not a held-out demonstration of automation accuracy.
