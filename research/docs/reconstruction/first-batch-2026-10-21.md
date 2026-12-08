# First local batch: useful proposals, an inadequate acoustic baseline

**Mukul has confirmed both proposed session transitions in T77 and T83, identifying verse recitation in the temple hall after the closing thank-you. The first pass also found evidence of shared material appearing in a different order in T77 and MDR20. A simple spectral-change ranking missed two of the three already reviewed 4 April transitions.** It is useful as supplementary evidence, but this result does not support relying on that ranking to find session boundaries.

Date: 2026-10-21. Status: exploratory local measurements completed; R1/R2 session transitions and edit points, the continuation into T77, and the T82-to-T83 continuation confirmed by Mukul. R3, the proposed T82 ED beginning, was reviewed as uncertain. Capture completeness, exact assembly cuts and other session bounds remain unresolved. Mukul authorized this evaluation after discussing the working understanding in chat. This is not an implementation of the proposed reconstruction system or approval of the older implementation plan.

The [local listening packet](http://127.0.0.1:8767/) now displays two confirmed transitions and two confirmed continuations, retaining the reviewed clips as evidence. The initial transition clips total **3:05**; the continuation pairs total **2:35** into T77 and **2:55.215** from T82 to T83. These durations are not measured review time. Its durable local entry point is `data/research/reconstruction-2026-10/batch-001/review/index.html`; it also works when opened directly in a browser. Findings are returned in chat and recorded separately by the assistant. The page itself does not persist decisions.

## What was actually run

| Work | Measured scope |
|---|---|
| Source inventory and byte hashes | All 11 MP3s and their 11 existing SRTs in the Downloads working set |
| Whole-recording signal analysis | 15.05965 decoded hours; channels measured independently |
| Text comparison | All 55 recording pairs; exact normalized 12-word sequences, with ambiguous repeated anchors excluded |
| Waveform comparison | Six eight-second queries from T77 against text-selected MDR20 intervals; six displaced comparison windows |
| Known-case checks | Revision-9 source hashes, decisions and approved assemblies retained; acoustic candidates compared with three reviewed cuts |
| New review packet | Nine source-traceable clips, including two priority transition clips |
| Fresh ASR, model downloads, training, paid calls | None |

The inventory, source hashing, decoding, feature scan and text comparisons took **159.97 seconds** on this machine. The separate sampled waveform checks took **30.21 seconds**. These timings exclude investigation, clip generation, documentation, human listening and development. They are not archive throughput or an end-to-end completion estimate.

The eleven recordings cover a narrow local period. They are convenient initial fixtures, not a representative evaluation of the full 5,934-row catalogue.

## Two transitions confirmed by Mukul

| Case | Initial evidence | Mukul's listening finding |
|---|---|---|
| R1: T77, 1 April ED → 2 April SB 8.5.23 | Label lists both sessions. AI cue 316 ends “All right, thank you” at 29:25.930; cue 317 begins verse text at 29:32.770; translation follows. | Confirmed: after thank-you, verse recitation and a new class begin. The background identifies the following class as taking place inside the temple hall. |
| R2: T83, 5 April ED → 6 April SB 8.5.25 | Label lists ED part II and the next day's class. Closing cues end at 03:01.830; invocation begins at 03:07.530; the transcript explicitly announces Eighth Canto, Chapter Five, Text Twenty Five. | Confirmed: after thank-you, the background changes and verse recitation begins, with the following class in the temple hall. |

Those intervals are **brackets between AI subtitle cues, not approved cuts**. R1's 105-second clip includes context before and after the proposed change. R2's clip is 80 seconds. The amount of supplied audio is measurable; actual review time and effort saved remain unknown.

“Opening completeness” means whether everything originally said or sung at the start was recorded. Mukul's initial replies establish session transitions and the temple-hall setting; they do not settle that completeness or the classes' time of day. Those remain unknown. His subsequent review approved the exact edit points below, with no repeat request to confirm the session identities. Dates and scripture identities come from the labels interpreted with his listening.

Mukul subsequently clarified the usual opening convention: kirtan or prayers to guru-parampara normally precede the class. He reports these absent from the reviewed openings, but emphasizes that the recording may simply have missed them. Therefore their presence is useful evidence, not a prerequisite for recognizing a class or confirming a transition. Omission remains possible rather than proven; no missing duration or replacement material is inferred. This clarification is preserved in `review/opening-convention-001.json`.

The verbatim replies, source/clip hashes and scoped findings are recorded in `review/listening-findings-001.json`. Current status is in `review/review-status.json`; the initial `review-questions.json` remains unchanged as historical proposal evidence. The assistant did not independently listen to establish these findings.

T82 → T83 was a separate label-supported continuation proposal, subsequently confirmed by Mukul from the continuing background kirtan (see below). R2 alone did not establish that association, and join completeness remains unknown. Other material named on these recordings, including ACD, remains to be mapped; this batch does not claim to close either day.

## T77 and MDR20: compare portions, not whole-file labels

The normalized transcripts share **3,940 distinct 12-word sequences**, yielding 404 distinct cue-pair anchors after discarding ambiguously repeated sequences and consolidating anchors beginning in the same pair of cues. These counts differ from the earlier inventory's ASCII-only result because this pass removes editorial writing and numeric speaker labels and uses the archive scorer's normalization. They are not transcript-accuracy measurements.

The anchors form two differently placed groups. Six waveform samples independently support that pattern:

| T77 query start | MDR20 matched start | Channel-0 waveform correlation |
|---|---|---:|
| 10:02.730 | 53:36.056 | 0.391 |
| 25:04.890 | 1:08:50.163 | 0.530 |
| 40:04.150 | 1:24:05.024 | 0.408 |
| 50:04.250 | 04:30.819 | 0.450 |
| 1:06:34.850 | 21:04.248 | 0.396 |
| 1:23:24.490 | 37:59.076 | 0.389 |

Queries were compared against 45-second reference windows, allowing a local duration ratio between approximately 0.95 and 1.05. Eight-second queries were chosen to check the text associations, not to establish complete overlap extents. The fitted ratios varied across samples; a single fixed offset should not be assumed. Both source channels were retained; fitting used channel 0 and an additional check used channel 1 at the fitted location.

The six displaced comparison windows scored **0.056–0.146 in absolute correlation**, compared with **0.389–0.530** for the text-selected samples. These are instrument observations on six pairs, not calibrated probabilities, a validated threshold or general retrieval precision. This experiment supports the shared-passage interpretation, while full overlap boundaries, omissions, recording order and historical session order remain to be established.

The practical implication is already useful: a recording-level “duplicate” flag cannot describe this relationship adequately. Reconstruction needs ordered source portions and explicit evidence of which portions correspond. Neither entire file has been discarded or selected as the definitive copy.

### Descriptive map of the shared passage groups

The 404 cue-pair anchors fall into two clearly separated offset bands. Grouping those observed bands gives the following **matched subtitle extents**, supported by the six waveform samples above:

| Group | T77 matched cue extent | MDR20 matched cue extent | Cue-pair anchors |
|---|---|---|---:|
| A | 00:09.490–45:39.890 | 43:36.330–1:29:45.990 | 225 |
| B | 45:45.490–1:27:21.670 | 00:14.630–41:56.910 | 179 |

The order of these matched groups is **T77: A → B; MDR20: B → A**. This is a description of this pair's evidence, not a trained matching algorithm. It does not establish the reason for the ordering, physical tape-side order, continuous shared-audio coverage or exact copy endpoints. The envelopes can include material between anchors that has not been verified. No interval was approved for export from this mapping.

The reviewed R1 transition lies inside group A. Thus the shared passage group crosses a session boundary; a copy-matching block must not be treated as a historical session. At this first pass, R1's corresponding point in MDR20 had not been located or reviewed. The [23 October follow-up](overlap-map-2026-10-23.md) locates it near 01:13:18.9 using a dense waveform comparison; an exact MDR20 edit remains unapproved. The break between groups A/B in T77 is not established as a session boundary. Full anchors, source hashes, sampled waveform checks and explicit limits are preserved in `review/shared-portions-001.json`.

This was a local normalized-waveform check, **not** the planned audfprint/Olaf/Panako comparison. Those tools have not been installed or evaluated by this batch.

## The simple acoustic ranking missed quiet transitions

FFmpeg 8.1 decoded each recording to 8 kHz float PCM while preserving channels. One-second feature blocks contain per-channel RMS level and seven relative spectral-band energies. Four short spectra contribute to each block. Ten seconds before and after each time are compared, scaled by within-recording median absolute deviation with a floor. The eight largest changes are selected with 45-second separation and a 30-second edge exclusion.

These settings were recorded before running the scan and were not changed after seeing the reference results. The features describe level and spectrum; they do not identify speech, kirtan, prayer, Q&A, speakers or sessions. The final fraction of a second has a separate level measurement and no full-window spectral score.

| Reviewed source cut | Nearest selected candidate | Distance | Within a 15-second review neighbourhood? |
|---|---|---:|---|
| T79 1:13:16.760 | 1:13:24 | 7.240 s | Yes |
| T80 36:27.900 | 25:46 | 641.900 s | No |
| T81 04:03.360 | 26:45 | 1,361.640 s | No |

The 15-second neighbourhood describes coarse candidate coverage, not edit accuracy. This is a known-case diagnostic, not held-out performance. The remaining candidates were not adjudicated, so their false-positive rate is unknown. In particular, the scan did not recover the quiet T80 transition Mukul established by listening.

After Mukul's replies, the unchanged scan output was checked against both reviewed clips. Neither T77's 28:55–30:40 region nor T83's 02:20–03:40 region contains any of that source's eight selected candidates. This is a missed-region observation on two human-confirmed transitions, not exact-cut accuracy or a representative estimate of recall. Labels and transcript context led to both successful proposals. Increasing a rank cutoff until known answers appear would not validate a detector. Next methods should be compared against a fixed reviewed reference, including pauses within sessions and spoken changes without obvious silence.

## Coverage and timing issues remain visible

The 31 March/1 April recording lasts **1:37:59.484** on the 8 kHz decoded clock, but its last SRT cue ends at **1:31:53.430**: a **6:06.054** tail without subtitle coverage. Its measured levels are low. The content is unknown; low level does not establish silence, kirtan or absence of relevant audio.

That last subtitled passage describes service to Loknath Goswami, while T77 opens with the continuation of the same story. **Mukul confirmed, “Yes, the same discussion continues,”** after reviewing the two clips. Together with the source labels, this establishes the 1 April Evening Darshan association and order into T77. The finding applies to the reviewed story portions, not the entire earlier multi-session file. It does not establish a seamless physical file join or authorize removal of the uncovered tail. The packet identifies the earlier excerpt accurately and includes an optional sample from the physical end.

The reviewed 80-second last-subtitled-passage excerpt and T77's first 75 seconds total **2:35**. The continuation finding is saved in `review/listening-findings-002.json`, with the verbatim answer, question identifier, source/clip hashes and unresolved tail/gap fields. The initial question and previous review status remain preserved as history. No repeat association review is needed; exact cut positions and missing/repeated material remain unknown.

A recheck of T82's ending and T83's opening found label support for ED continuation, but less direct textual continuity: the former discusses satisfying Krishna/Guru and Gauranga, while the latter discusses giving and distributing spiritual wealth. The broad thematic relationship alone was insufficient to confirm it. Mukul subsequently confirmed the association through listening to the background kirtan.

The [T82-to-T83 comparison](http://127.0.0.1:8767/continuation-002/) now displays the confirmed finding. Its two main clips total **2:55.215**: T82 from 57:00 through its physical decoded end, then T83 from 00:00 to 01:30. T82's native 44.1 kHz decoded end is **58:25.214694**, including approximately **4.185 seconds** after its final subtitle; T83's opening includes **10.75 seconds** before its first subtitle. Uncovered audio is retained without inferring its contents. An optional **2:12** of preceding T82 context is provided separately.

All three clips were compared byte-for-byte with their intervals from independent full-source PCM decodes, preserving both channels, rate and level. Source audio/transcript hashes and prior approvals were checked unchanged. The existing exact-text scan found no shared normalized 12-word anchors between T82 and T83; that neither confirms nor disproves continuation. The listening question concerned session association using the background and conversation, leaving missing/repeated material, gap duration and assembly cuts unresolved. It did not reopen the approved T83 03:05.500 transition.

Question, raw labels, subtitle coverage, source/clip hashes and verification are saved in `review/continuation-002/`; `prepare_continuation_002.py` reuses the existing clip helper. The assistant has not independently listened to these clips.

**Mukul confirms that devotees' background Hare Krishna kirtan continues from T82 into T83.** Together with the labels, this establishes the 5 April Evening Darshan association and source order. His verbatim answer and the reviewed clip provenance are saved in `review/listening-findings-004.json`; this finding was recorded at revision 4. The initial question/proposal and prior page/status are preserved as history. No repeat association review is needed.

This finding does not assign all of T82 to ED: its label includes ACD and ED, and the ED start within T82 remains unlocated. It also does not establish a seamless file join, quantify missing/repeated material, or close 5 April. The background observation is attributed to Mukul, without exact activity annotation bounds or an independent waveform alignment. It supports retaining background sound under speech as useful reconstruction evidence; it is not a rule that recordings containing the same chant belong to one session.

### T82 Evening Darshan beginning: reviewed, uncertain

Mukul replied **“Uncertain”** to the [two-minute review clip](http://127.0.0.1:8767/t82-boundary-001/) covering T82 **02:00–04:00**, with a candidate region at **02:30–02:50** (player **00:30–00:50**). The AI transcript shifts from cleaning/deity-care instructions into addressing devotees, and the original acoustic scan selected a nearby change at **02:33**. These observations prioritized a region for listening; the review did not establish that ED begins there, prove a background-kirtan onset, or identify an exact edit point. Uncertainty neither confirms nor rejects the candidate.

Two alternatives were considered without treating either as ruled out. The AI “thank you so much” at **04:40.290** has surrounding text continuing advice about Krishna and maintaining the family. The strongest original acoustic candidate at **30:16**, following a 10.18-second subtitle gap, lies within the transcript's continuing Kamadhenu/goat analogy. Neither a closing phrase nor the highest signal-change score is sufficient to select a session boundary. The original candidate ranking remains unchanged.

An optional **30-second T83 reference**, from **00:35–01:05**, lies inside the previously reviewed ED opening where Mukul identified continuing background Hare Krishna kirtan. It is supplied only for comparison. Both new clips were checked byte-for-byte against their source intervals from independent full-source decodes, retaining channels, sample rate and level. Source hashes and revision-4 approvals remain unchanged. No new ASR, model, paid call, accepted boundary or session export was introduced.

The question, raw cue context, original candidates, per-channel feature measurements and clip provenance are retained in `review/t82-boundary-001/`; the disposable preparation script is `prepare_t82_boundary_001.py`. The verbatim reply is in `review/listening-findings-005.json`, and current status is revision 5. The initial proposal and previous pages/status remain preserved. Exact cut, missing material and session completeness remain unknown. This finding must not become a positive or negative boundary label for evaluation/training. No repeat listening request is pending; stronger evidence is needed first. The assistant has not independently listened to the clips.

Follow-up inspection checked the wider neighbouring transcript context and the local catalogue/index. Both cached inventories identify only T81, T82 and T83 with the explicit 5 April date; the literal verse 7.144 search additionally finds BTM218 and MM5 labelled 11/12 April. Those different dates do not establish matching audio or resolve this boundary. None of the ten existing local T82 transcript comparisons yielded an unambiguous 12-word cue-pair anchor; this does not exclude shared audio or continuation. The neighbouring T81 ending and T82 opening did not establish an exact boundary or a new association. These are bounded local checks, not an exhaustive search for differently labelled copies. The evidence and limits are saved in `review/t82-boundary-001/followup-after-uncertain-001.json`; no new download, ASR or audio-identity comparison was performed.

MM4 also has **5:42.453** after its final subtitle and an out-of-order cue start at cue 416. The source subtitles were preserved and the issue recorded. None of this proves that MM4 and the similarly labelled T78 contain identical audio; the absence of a distinctive exact-text match is also insufficient to prove that they differ completely.

Three-minute beginning/end windows taken from existing transcripts were the intended cheap baseline. The uncovered tails show why window expansion and explicit coverage matter. This pass used full existing transcripts for discovery, so it was **not a blinded A/B/C comparison** of short-ASR and full-ASR methods. No fresh-ASR cost or quality comparison is claimed.

## Approved edit points for the confirmed transitions

Mukul reviewed the four previews and replied: **“Both cuts retain the closing and opening sounds.”** These two edit points are now approved:

| Case | Approved source cut | Reviewed material |
|---|---|---|
| R1 / T77 | **29:30.000**, native frame 78,057,000 at 44.1 kHz | 12-second ending and 12-second opening |
| R2 / T83 | **03:05.500**, native frame 8,180,550 at 44.1 kHz | 12-second ending and 12-second opening |

Both were proposed inside measured low-level stretches within the original AI cue brackets. The surrounding 250 ms per-channel RMS measurements are retained in `review/cut-previews-001/proposals.json`. No original subtitle cue crosses either cut. Low level and lack of a crossing subtitle did not establish absence of quiet speech; the approval comes from Mukul's listening. The original proposal file remains unchanged as historical evidence.

The [cut review page](http://127.0.0.1:8767/cut-previews-001/) retains **48 seconds total** of reviewed ending/opening previews and now displays the approvals. No repeat listening is needed. A browser-player pause between previews is not an inserted recording gap. Earlier kirtan/prayers that may not have been recorded remain a separate completeness issue.

These previews copy PCM frames from the existing source-traceable WAV clips, retaining channels, native sample rate and level. Each pair concatenates byte-for-byte to the selected 24-second parent interval. All four saved WAVs were read back and checked for exact content, 12-second duration, channel count and sample rate. Two synthetic tests cover stereo partition integrity and invalid/partial-frame bounds. Original clips, source audio/transcripts and earlier findings remain unchanged. No full-session export has been made.

The verbatim approval, question identifier, source/preview hashes and approved shared frame boundaries are in `review/listening-findings-003.json`. Each preceding portion ends exclusively at the same frame where the following portion begins inclusively. The cut approval was recorded at revision 3 of `review/review-status.json`, before the revision-4 T82-to-T83 association finding; prior status and pages are retained in `review/history/`. Recording the cut approval checked 35 protected files, including source audio/transcripts, earlier evidence, previews and the unchanged 4 April reconstruction map. The cut approval itself does not establish the separate joins, full session bounds or day completeness.

## T77 recorded portions exported - 2026-10-23

The approved 29:30.000 T77 cut is now used for two draft source portions. [Open the audio drafts](http://127.0.0.1:8767/t77-drafts-001/). Each has a 24-bit FLAC copy of its decoded source range, a 160 kbps MP3 listening copy, uncorrected AI SRT/text, and a cue-provenance CSV.

| Draft | T77 source range | Playback duration | Remaining scope |
|---|---|---|---|
| 1 April Evening Darshan - T77 continuation | 00:00 to 29:30.000 | 29:30.000 | Earlier material is in the 31 March/1 April recording; its bounds and join remain unresolved. |
| 2 April SB 8.5.23 - recorded T77 portion | 29:30.000 through physical EOF | 58:17.879 | Historical opening/ending completeness and time of day remain unknown. |

These are usable recorded parts, not declarations of complete historical sessions or day closure. No MDR20 cut, inferred silence trim or unresolved CD join is introduced. Every original T77 decoded frame and AI cue is retained exactly once across the two parts. The earlier source's six-minute uncovered tail is still preserved; the prior continuation confirmation does not settle its content or justify dropping it.

The runner reuses the existing 4 April `build.py` media helpers and `timeline.py` cue mapping, redirecting their output and decoder-log directories to the new draft folder. It never invokes their historical assembly entry points or writes to the 4 April map. Two focused tests exercise rejection of unapproved/inconsistent cuts and a real FFmpeg FLAC partition of synthetic stereo PCM, including overwrite refusal. The existing two PCM-cut tests and three timeline tests also pass.

Real-file verification independently compares each FLAC's decoded 24-bit PCM with its native source interval. The two FLACs decoded in order must hash to the entire decoded T77 source, and MP3 listening copies must retain the exact frame counts. SRT text and mapped times are read back; all original cue IDs must occur once. This checks export integrity, not AI transcript accuracy or timing against spoken words.

The files are under `data/research/reconstruction-2026-10/batch-001/review/t77-drafts-001/`, with `drafts.json` for ranges, source/approval/code hashes and remaining uncertainties, and `verification.json` for exact decoded-audio comparisons. The generator refuses to overwrite an existing draft directory. Manual check: play either part from the draft page or download its MP3; the class part starts at the already reviewed transition.

## Earlier recording tail investigation — 2026-10-24

The confirmed 1 April Evening Darshan continuation into T77 still needs an edit decision at the earlier recording's end. A new [local listening packet](http://127.0.0.1:8767/earlier-tail-001/) contains the entire earlier-source interval from **1:31:30 through physical EOF**, plus three focused excerpts totalling **1:23.484**. The previous association confirmation is retained; it is not being asked again.

The native 44.1 kHz decoder reaches EOF at **1:37:59.484082**, leaving **6:06.054082** after the final original SRT cue at 1:31:53.430. Both channels have a sharp level drop after that cue and another change near **1:32:42**. Nonzero samples remain throughout the inspected one-second windows: this is not digital-zero padding. Levels and absence of subtitles do not establish the contents.

A cached `faster-whisper-base.en` model ran locally on the complete 6:29.484 context excerpt, separately on each channel. Preparation used explicit channel selection and 16 kHz resampling, with no gain change, enhancement or stereo averaging. VAD was disabled. The recognizer recovered the preceding Loknath Goswami story, but disagreed with the old transcript's final words and emitted repeated punctuation plus an isolated “You” near the physical end. These outputs are preserved as hypotheses, with unverified timestamps; they do not establish speech or silence. No paid provider or model download was used. An initial import failed because the transcription environment lacks SciPy; the runner was isolated from that unused analysis dependency before the successful run.

The focused listening question asks for the last audible words and speech-stop time in **A (1:31:30–1:32:10)**, and the presence of words, chanting or other activity in **B (1:32:38–1:33:02)** and **C (1:37:40–EOF)**. The full excerpt remains available. A short-clip review covers only those intervals; the intervening audio remains unreviewed unless Mukul explicitly reviews the full excerpt. No new trim, assembly cut or gap duration is approved, and the 1 April ED beginning inside the earlier multi-session file is still unresolved.

`prepare_tail_001.py` reuses the existing native-PCM excerpt and independent full-decode verification helpers. Three generated WAVs match their source intervals exactly at PCM16; C is an exact sample subset of the verified full-tail WAV. Both channels and native sample rate are retained in listening clips. Original audio, transcripts, review revision 7 and the 4 April revision-9 map were checked unchanged. The local page and four audio files returned HTTP 200, with all nine relative links resolving.

Artifacts are under `review/earlier-tail-001/`: `measurements.json` records 390 contiguous channel-level windows including the final partial second; `offline-asr.json` retains raw output, model snapshot/file hashes, options and input preparation; `review-question.json` records the pending question and clip provenance; `verification.json` records the independent source checks. `transcribe_tail_001.py` and `publish_tail_001.py` are disposable experiment runners, not reconstruction product implementation. Manual review: open the packet, play A/B/C, and state separately if the full excerpt was also reviewed.

### Listening reply: A/B/C reviewed

Mukul subsequently reported: **“A. MAR31-APR01  last word was cleanes st.... around 0:24”; “B. MAR31-APR01  total silence clip”; “C. MAR31-APR01  total silence clip.”** The verbatim reply, original question identifier, source identity and clip provenance are retained in `review/listening-findings-009.json`.

- A places the reported final fragment around source **1:31:54**, approximately. It does not establish an exact speech endpoint, which word is incomplete, or what non-speech sound follows the words. The original transcript is preserved separately.
- B establishes a human report of silence over **1:32:38–1:33:02**.
- C establishes a human report of silence over **1:37:40–physical EOF**. The recognizer's isolated “You” falls within this reviewed silent excerpt and is contradicted by the listening finding; its raw output remains preserved.

The full tail was not reported reviewed. Its intervening intervals **1:32:10–1:32:38 (28 seconds)** and **1:33:02–1:37:40 (4:38)** total **5:06**. They are now provided as separate D/E players on the [same review page](http://127.0.0.1:8767/earlier-tail-001/#remaining), extracted as exact PCM subsets of the independently verified full-tail WAV. No artificial join is presented. The next question asks about their contents and, if recalled, whether A remained silent after the final words. Those questions remain open.

Review status is now **revision 8**, adding the scoped tail finding while retaining all eight previous cases unchanged. `record_tail_001.py` saved the previous status and pages as history and checked **142 protected files** unchanged, including the original sources, all prior findings, raw analysis and the 4 April revision-9 map. New clip bytes match their corresponding verified-parent samples; the updated page and both D/E audio requests returned HTTP 200, with 12 relative links resolving. No full-tail silence conclusion, new cut, transcript edit or source edit follows from the excerpt findings.

### Tail content settled; exact trim proposed

Mukul answered the remaining check: **“D. complete silence. E. complete silence”** and **“Yes A was also complete silence after 00:24 till end at 00:40.”** The exact reply, including its original spacing and question identifier, is retained in `review/listening-findings-010.json`.

Together with finding 009 for B/C, these replies cover the tail continuously: A after approximately source **1:31:54**, D, B, E, then C through native physical EOF at **1:37:59.484082**. There are no remaining unreviewed intervals between these excerpts. The result is approximately **6:05.484 of human-reported audible silence**. Its onset remains approximate; it is neither digital-zero padding nor a measured duration of missing historical speech between CDs. The finding does not claim a single uninterrupted listen to the full file.

Review revision **9** updates the tail case while retaining the first eight cases unchanged and preserving finding 009 and the earlier pages/status as history. `record_tail_002.py` checked 151 protected files unchanged and asserted that the reviewed intervals meet without gaps through EOF. The earlier question is answered; no repeat tail-content review is needed.

The next decision is a proposed trim at **1:31:56.000**, native frame **243,255,600** at 44.1 kHz. It is two seconds after the approximate final-word time, within the reviewed silent tail. The [24-second preview](http://127.0.0.1:8767/earlier-tail-cut-001/) contains the retained 12-second ending and the immediately following 12 seconds. It asks whether all recorded sounds of the final fragment are retained; it does not ask whether the original word or historical sentence was complete.

`prepare_tail_cut_001.py` reuses the tested `split_pcm` helper on the independently verified A excerpt. The preview pair exactly reproduces its contiguous 24-second source interval, preserving rate, channels and level. Both existing helper tests pass. All 159 pre-existing protected files remained unchanged during preview generation; the updated evidence page, preview page and both preview WAVs returned HTTP 200, and their relative links resolved. The proposal and checks are under `review/earlier-tail-cut-001/`.

The candidate would exclude **6:03.484** of reviewed silence from a future listening copy while retaining the original. It is still **unapproved**. It sets neither a T77 edit nor the earlier Evening Darshan start, and it establishes no seamless join, missing-speech duration, complete session or complete day.

### Approved trim exported; Evening Darshan start review ready

Mukul approved the exact preview: **“Yes. 1. Retained ending has preserve all the recorded sounds. and 2. Immediately after the proposed cut is completely silence.”** Finding `review/listening-findings-011.json` records that reply against the proposal and preview hashes. The approved cut is **1:31:56.000**, native frame **243,255,600** at 44.1 kHz. Review revision **10** records the approval; the original proposal, earlier findings and prior pages/status remain preserved. No further ending review is pending.

The [trimmed mixed-source copy](http://127.0.0.1:8767/mar31-apr01-trim-001/) is now exported:

| Output | Source interval | Duration | Scope |
|---|---|---|---|
| Retained recording: MP3 and 24-bit FLAC | Frame 0 to 243,255,600 exclusive | **1:31:56.000** | Original mixed 31 March / 1 April sessions remain unsplit. |
| Preserved silent tail: 24-bit FLAC | Frame 243,255,600 to 259,285,248 exclusive | **6:03.484** | Human-reviewed silence excluded from the listening copy, retained as source evidence. |

Each FLAC's decoded 24-bit PCM matches its independently decoded source interval. Concatenating their PCM reproduces the full source hash and all **259,285,248 native frames** exactly once. The MP3 decodes to the retained part's exact frame count. All **821 original AI cues** retain their words and timestamps, with text, SRT and cue provenance supplied. Raw transcript wording remains uncorrected, including the old final phrase; the human report is separate evidence. Original audio and transcript hashes remain unchanged.

`make_mar31_trim_001.py` reuses the existing media and timeline helpers, redirecting output and decoder logs to the new directory. Its new approval gate first failed a focused test, then passed after rejecting unapproved, inconsistent, wrong-source and out-of-bounds cuts. That test, both existing lossless-export tests and all three timeline tests pass (**six focused tests**). The output directory refuses overwrite. Evidence is under `review/mar31-apr01-trim-001/`, with `export.json` and `verification.json`. Manual check: play or download the retained copy; its end is the approved trim. The separate preserved tail is available as FLAC.

The next review concerns the earlier Evening Darshan start. The AI transcript has a thank-you at **47:20.91** followed by more questions, and another at **1:11:10.09** followed by brief exchanges and later discussion of the relationship with guru. These provide a candidate region, not a confirmed boundary. The new [2:40 excerpt](http://127.0.0.1:8767/mar31-ed-start-001/) covers **1:10:45–1:13:25** and asks whether a separate Evening Darshan begins or the earlier class/Q&A continues, using background/setting and approximate player time. Its PCM16 samples match the corresponding interval from an independent full-source decode. `prepare_mar31_ed_start_001.py` reuses the existing excerpt and verification helpers; source provenance, raw cues and the pending question are under `review/mar31-ed-start-001/`.

The export and review pages, downloadable media and transcript requests returned HTTP 200, with relative links verified. The approved ending and same-session continuation into T77 remain accepted. The Evening Darshan start, remaining join edits and missing/repeated historical material remain unresolved; this export does not assemble a complete session or close a day.

## Preservation, checks and next decisions

Original audio hashes were checked before and after analysis. The generated listening excerpts preserve native sample rate and channel count, use PCM16 WAV, and apply no gain adjustment or enhancement. Excerpt durations were checked against requested source ranges to within two native samples. The approved 4 April sources match their revision-9 hashes, and the reconstruction map was unchanged. No new reconstructed-session export was made.

Four focused instrument checks cover editorial removal with raw cue preservation, out-of-order cue reporting and invalid bounds, opposite-phase stereo handling, synthetic change localization, and locating a gain-changed inverted waveform copy. They test the instrument; they do not validate historical findings. Local page/audio requests returned HTTP 200 and all relative packet links resolved.

R1/R2 are retained as human-confirmed transitions with approved edit points; the continuations into T77 and from T82 to T83 are confirmed session associations with unresolved completeness. Next work should locate the ED start within T82, investigate remaining assembly cuts and copy extents, and compare improved acoustic/fingerprint methods on these cases and additional recording conditions. The observation of a closing phrase, changed background and verse recitation is useful context; a thank-you alone still does not establish a new session, as the 4 April class/Q&A case showed. Trainable devotional activity classification remains an open evaluation option. These findings are scoped observations, not exhaustive activity annotations or model-selection evidence.

## Reproducibility and artifact locations

All private artifacts live under `data/research/reconstruction-2026-10/batch-001/`:

- `probe.py`, `audio_checks.py`, `make_review.py`: disposable evaluation instruments, not product modules or interfaces.
- `test_probe.py`: focused synthetic instrument checks, run with the existing `.venv` Python and standard-library `unittest`.
- `run-001/instrument.json`: parameters, tool versions and reused-code hashes.
- `run-001/<source>.json` and `<source>.npz`: source hashes, probe metadata, raw cues, timing issues, subtitle gaps and per-channel features.
- `run-001/text-pairs.json`, `waveform-checks.json`, `regression-checks.json`, `summary.json`: measurements and preserved reference decisions.
- `review/clip-manifest.json`, `review-questions.json`, `verification.json`, `index.html`: source-traceable listening packet.
- `listening-reply-001.json`, `review/listening-findings-001.json`, `review/review-status.json`: verbatim R1/R2 replies, preserved evidence and current review status.
- `review/listening-update-001-verification.json`: original questions, all nine clips, source audio/transcripts and 4 April reference checked unchanged after recording the findings. The pre-review page is preserved under `review/history/`.
- `review/listening-findings-002.json`, `review/listening-update-002-verification.json`: continuation confirmation and checks that previous findings, raw matching evidence, original media and the 4 April reference are retained.
- `review/shared-portions-001.json`: descriptive two-group mapping of all 404 cue-pair anchors with six existing waveform samples; exact shared-audio boundaries remain unverified.
- `cut_previews.py`, `test_cut_previews.py`, `review/cut-previews-001/`: disposable exact-cut audition generator, two focused integrity tests, four 12-second previews, per-channel measurements, proposal provenance and verification. Proposed points are not automatically promoted to approved decisions.
- `record_cuts_001.py`, `review/listening-findings-003.json`, `review/listening-update-003-verification.json`: one-off recording of Mukul's explicit R1/R2 cut approval, with shared frame boundaries and preservation checks.
- `record_continuation_002.py`, `review/listening-findings-004.json`, `review/listening-update-004-verification.json`: T82-to-T83 association confirmed from Mukul's background-kirtan observation; 52 protected files checked unchanged, with prior approvals retained.
- `record_uncertain_001.py`, `review/listening-findings-005.json`, `review/listening-update-005-verification.json`: R3 reviewed as uncertain; 67 protected files checked unchanged, with no new accepted/rejected boundary or cut.

The experiment reuses `scripts.transcript_accuracy` for text normalization and `scripts.reference_editor.review.parse_time` for timestamp parsing. Numeric `Speaker N:` labels are removed separately from matching inputs. Source transcripts are unchanged. Spectral inspection informed the feature approach, but the old script's stereo averaging and quiet-frame semantic assumptions were not reused. Narrator Voice has no runtime dependency in this experiment.

The run refuses to overwrite its output directory. Repeating it requires a new run identifier; do not delete evidence to rerun it. The local player can be reopened directly or served with `python -m http.server 8767 --bind 127.0.0.1 --directory data/research/reconstruction-2026-10/batch-001/review`.


### Later candidate ruled out within the reviewed excerpt

Mukul reports that the discussion continues throughout source **1:10:45–1:13:25**, including after the thank-you around player 00:25. He did not report reviewing what follows. Finding `review/listening-findings-012.json` preserves his verbatim reply. Review revision **11** retains all nine previous cases and records no transition in this excerpt. This does not establish which session the excerpt belongs to or place the Evening Darshan start after it.

The later transcript continues the guru-disciple discussion. Its strongest subsequent acoustic change near **1:20:35** falls within the lotus-stem example in the AI text. That does not rule out an untranscribed transition; it provides no strong new session-boundary proposal by itself.

An earlier unreviewed candidate combines a transcribed thank-you at **47:20.91**, a **13.48-second interval without AI cues**, an acoustic change near **47:34**, and renewed questions. The cue gap is not a silence measurement. Questions could continue after a class or belong to a separate darshan, so their presence alone cannot settle the boundary.

The [next 1:45 listening packet](http://127.0.0.1:8767/mar31-ed-start-002/) covers source **46:50–48:35** and asks about the background and setting before and after player 00:31–00:45. This passage has not been reviewed; the candidate remains unconfirmed and no cut is proposed. `investigation.json` retains the raw transcript context, measured acoustic scores and source/cache hashes. `prepare_mar31_ed_start_002.py` reuses the existing excerpt and independent full-source PCM verification helpers.

Recording finding 012 checked 186 protected files unchanged. The new native-rate stereo clip matches its independently decoded source interval, and preparation preserves prior decisions, transcripts, exports and the 4 April map. Manual check: open the next packet, listen once, and describe a setting change, continuing discussion, or uncertainty. The approved source ending at **1:31:56** and confirmed continuation into T77 remain accepted; the Evening Darshan beginning is still unresolved.


### Lecture and following Q&A confirmed as one session

Mukul reviewed source **46:50–48:35**: the initial part is lecture delivery, it ends at “thank you,” and the following Q&A belongs to that lecture as well. Finding `review/listening-findings-013.json` preserves his exact reply and the question identifier. This confirms an **activity change within one session**, not an Evening Darshan start. The AI cue near **47:20.91** is a navigation reference; Mukul did not approve an exact activity timestamp or an edit point. The lecture's date and verse were not independently identified in this reply.

Review revision **12** retains the earlier 1:10:45–1:13:25 continuity finding alongside this result. It does not infer that the intervening audio belongs to one uninterrupted session. All nine other cases remain unchanged. The review page now marks this question answered, with no repeat listening pending. Originals, transcripts, exports, prior findings and the 4 April map were checked unchanged across **199 protected files**.

Both thank-you candidates found in this AI transcript now have listening findings that establish no separate ED start. Untranscribed transitions may still exist. A bounded search of the cached audio index and the workbook's All Tapes tab, using the exact parsed 1 April date or literal T75/T76 identifiers, returned the already known mixed source, T77, MDR20 and 30 March T75. It identified no additional source for this question; this is not an archive-wide absence claim. Query criteria, raw rows, source hashes and the local MP3 inventory are preserved in `review/mar31-ed-start-evidence-003.json`.

The Evening Darshan beginning remains unresolved. No new listening packet or cut is proposed from the present evidence. The approved source ending at **1:31:56** and continuation into T77 remain accepted. Manual check: open the [reviewed excerpt page](http://127.0.0.1:8767/mar31-ed-start-002/) and confirm that lecture delivery and its Q&A are recorded together, with no outstanding question there.


### T83 portions exported; next comparison is T78 to T79

The already approved **T83 03:05.500** cut now produces two [downloadable recorded portions](http://127.0.0.1:8767/t83-drafts-001/), without requesting another listening decision:

| Portion | Duration | Scope |
|---|---|---|
| 5 April Evening Darshan: T83 continuation | **03:05.500** | Retains the physical opening through the approved closing cut. The T82 association is confirmed; the exact cross-CD join and earlier ED start remain unresolved. |
| 6 April SB 8.5.25 and labelled ACD: unsplit remainder | **58:05.122** | Begins with the confirmed class and retains all remaining source audio. ACD stays as the raw label; its meaning and relationship to the class are unverified. |

Each portion has an MP3 listening copy, 24-bit FLAC, uncorrected AI SRT/TXT and cue-provenance CSV. The **161,874,432 native stereo frames** partition into 8,180,550 and 153,693,882 frames. Each FLAC matches its independently decoded source interval, and concatenating their PCM reproduces the original decoded-source hash. MP3 frame counts match. All **455 original AI cues** are retained once (36 and 419), with words unchanged and times shifted only. Original audio/transcript hashes remain unchanged; historical completeness and transcript accuracy are not established by export checks.

`make_t83_drafts.py` configures the existing exporter in `make_t77_drafts.py`. The exporter now accepts the expected source identity and rejects an approval belonging to another source. A focused test failed before this change, then passed; the three exporter tests, three existing timeline tests and existing tail-trim gate test pass (**seven focused tests**). The runner refuses existing output destinations. Export checks preserve 210 pre-existing files except the review-index projection, whose previous version is saved. Human review status remains revision 12; no new approval or source join was created.

**README correction:** the assistant initially presented “After-Class Darsan” as the definition of ACD after reading the legend. Mukul corrected this: the README interpretation was guesswork and must not be relied on as recording truth. `review/readme-acd-correction-001.json` preserves his message and the referenced row. ACD remains unexpanded in the exports. Derived README explanations require corroboration; Mukul's trust in raw dates/session labels is unchanged.

The next [listening comparison](http://127.0.0.1:8767/continuation-003/) concerns **T78 → T79, 3 April SB 8.5.24**. T78 names the class; T79 names the same class PII. Their raw transcripts suggest related discussion addressing the mind, but do not establish a direct sentence join. The clips contain T78 from **1:28:20 to physical EOF at 1:29:24.819592**, followed by T79's first **1:40**, totalling **2:44.819592**. Unsubtitled opening/tail audio is included without inferring its content. Both native-rate stereo excerpts match independent full-source PCM decodes. The question asks whether the background and flow support the same class continuing; association, missing/repeated material and exact edits remain separate. No answer is recorded yet.

Manual check: play or download the two T83 portions, then use the T78/T79 comparison for the new association question. All prior approvals, the unresolved ED beginnings, and the 4 April revision-9 reconstruction remain preserved.


### Clip reference clarified: temple class followed by walking Q&A

Mukul's reply to the T78/T79 question described “thank you” near player 00:31, lecture delivery in the temple hall, and Q&A while SSGGSM walks toward the bhajan kutir. He also identified PII as part 2 of the preceding SB 8.5.24 class. The reply was preserved in `review/listening-findings-014.json` with its audio observation unassigned, because the time and description also matched the earlier excerpt.

Mukul clarified that the setting observation refers to the **earlier source 46:50–48:35 excerpt**, not either T78/T79 player. Finding `review/listening-findings-015.json` records that clarification and links both replies. It supplements finding 013: lecture delivery in the temple hall ends at “thank you,” followed by Q&A while walking toward the bhajan kutir, with both belonging to the same lecture. The changed background is therefore an activity/setting change within that session. Player 00:31 corresponds approximately to source **47:21**; no exact activity timestamp or edit point is approved, and this reply does not identify that lecture's date or verse.

Review revision **14** preserves the nine unrelated cases, the earlier same-lecture association and all source/edit approvals. Recording the clarification checked **238 protected files** unchanged. The initial ambiguous reply and intermediate projection remain in history. The [earlier review page](http://127.0.0.1:8767/mar31-ed-start-002/) now shows the correctly attributed setting information.

The explicit PII interpretation supports the T78/T79 association, but this reply supplies no attributed listening observation about that pair. The [T78/T79 comparison](http://127.0.0.1:8767/continuation-003/) therefore remains pending for audio review. It contains only T78's 1:04.820 ending and T79's 1:40 opening. No new join, session cut or historical completeness claim follows from the clarification. Manual check: the earlier page should show temple-hall delivery followed by walking Q&A; the T78/T79 page should keep that observation separate from its unanswered audio comparison.


### T78 to T79 confirmed through Manah Siksa

**Mukul confirms that T78 and T79 continue the same 3 April SB 8.5.24 class. His reason is the song under discussion, not a claim about matching background sound.** He identifies the garbled T79 opening as part of the work beginning “gurau goṣṭhe goṣṭhālayiṣu sujane bhūsura-gaṇe” and asks us to use the existing local KKSongs corpus. Finding `review/listening-findings-016.json` preserves his exact reply.

The local `data/reference/kksongs/songs.jsonl` entry **Gurau Gosthe Gosthalayisu** has official title **Manah Siksa**, language **Sanskrit**, and numbered stanzas. Reading the stanza markers and corresponding transcript text establishes a more specific textual connection:

| Source | Existing AI cue interval | Correspondence in the local entry |
|---|---|---|
| T78, cues 808 and 811 | **1:23:42.270–1:24:10.850** | Verse **4**: “Asadabarta Beshya…” and the subsequent mukti-vyaghra, Lakshmipati and Radha-Krishna lines. The explanation continues toward the CD's end. |
| T79, cues 1–2 | **00:12.390–00:37.830** | Verse **5**: “Astrashta Kasaprada…” and the following verse lines. |

The T78 quotation precedes the retained ending comparison clip. These are raw AI cue times, not verified quotation endpoints. The work's opening line is its identifier; T79 is reciting a later verse within that work. The song sequence corroborates Mukul's listening finding and the matching class/PII labels. It does not itself prove a seamless file join, because the same work can be quoted in different sessions.

`check_t78_t79_kksongs_001.py` reuses `scripts.verse_runs.song_windows` and its damage filtering, `scripts.verse_match.VerseIndex.rank`, and `scripts.forced_align.spoken_words` (with numeric AI speaker labels removed separately, as in the existing batch parser). It inspects **53,214 lyric windows** from the **1,437-record local mirror**. All three Sanskrit queries rank **Gurau Gosthe Gosthalayisu** first: T78 cue 808 scores 1.000; T79 cues 1 and 2 score approximately 0.706 and 0.741. These are ranking scores, not recognition accuracy or calibrated confidence. No threshold was lowered or new acceptance rule introduced. The user supplied the song identity first, so this is corroboration rather than a blind detector evaluation.

Sanskrit and Bengali evidence are kept apart. T78's explanatory wording also appears in the separately located Bengali entry **Krsna Varta Vina Ara**. However, the automatic query using T78 cue 849 returns an unrelated entry containing English translation text, and is **not accepted as a match**. Relevant lines in the intended Bengali entry contain replacement characters and are excluded by the existing damage filter. The full raw results and the manually inspected limitation remain in `kksongs-evidence-001.json` and `kksongs-evidence-001-inspection.json`; the mirror, raw transcripts and authorship fields have not been repaired. The Sanskrit verse-5 first word is also retained exactly as stored, without claiming it is a verified word-for-word transcription.

Review revision **15** marks J3 as `continuation_confirmed_completeness_unresolved`, with song identification/discussion continuity as its basis. The earlier temple-to-bhajan-kutir finding remains attached to MAR31-APR01. Recording this decision checked **250 protected files** unchanged, including original media, transcripts, the corpus, previous approvals/exports and the 4 April map. No repeat association review is pending. Full session bounds, exact join edits and missing/repeated material remain unresolved.

For future candidates involving recited material, inspect the existing corpus before requesting broad human comparison: preserve the raw query, identify the work and exact stanza, compare the sequence across sources, and explain that evidence alongside labels and listening. A repeated quotation alone is insufficient. This case demonstrates useful reuse of existing components, not archive-wide automation performance or a new reconstruction product implementation. Manual check: open the [confirmed review page](http://127.0.0.1:8767/continuation-003/#song-evidence) and inspect the verse-4/verse-5 evidence and its source references.


### T78: proposed transition into the 3 April class

The next [review packet](http://127.0.0.1:8767/t78-boundary-001/) checks the **2 April Evening Darshan ? 3 April SB 8.5.24** transition named on T78. Existing AI cue 563 contains ?All right, Thank you? at **49:09.970?49:12.710**; cues 564?569 announce Chapter Five, Text 24 and recite the verse. These observations prioritize a listening question; they do not independently confirm a session transition.

Following the T78/T79 lesson, `prepare_t78_boundary_001.py` checks the quotation against the existing local scripture corpus before presenting the candidate. It reuses `VerseIndex.rank` and `spoken_words`, removing numeric speaker labels only from query inputs. Both the combined cues 565?567 and cue 569 rank **SB 8.5.24** first among **68,378 windows from 20,270 corpus records**. The full verse and matching ajitasya/jagama lines were inspected. Scores are approximately 0.606 and 0.615, not accuracy or calibrated confidence. The label and announcement supplied the expected address before retrieval, so this is corroboration rather than a blind evaluation. Raw queries, top-five results, the corpus record/hash and limits are saved in `review/t78-boundary-001/corpus-evidence.json`.

The context excerpt is **48:50?50:15 (1:25)**. Two further eight-second previews end and begin at the proposed **49:15.000** cut, for **1:41 total**. This lets Mukul assess the transition and preservation of closing/opening sounds in one review, while allowing either answer to remain uncertain. The preview point falls between AI cues; no silence or safe edit is inferred from their gap. All three native-rate stereo clips match their intervals from independent full-source PCM decodes. Concatenating the two cut previews also reproduces the corresponding 16 seconds in the context excerpt exactly.

The script checked **257 pre-existing files** unchanged other than the review-index projection, whose previous version is preserved. Review revision **15**, the confirmed T78/T79 association, prior exports and the 4 April map remain unchanged. No transition or exact cut is yet approved. Source opening completeness and class time of day remain unknown. The page and three audio links return HTTP 200; question/provenance, verification and final checks are saved with the packet. No new ASR or provider call was used. Manual review: play the context, then the two cut previews, and answer the two questions in chat.


### T78 transition approved and both recorded portions exported

**Mukul confirms the 2 April Evening Darshan → 3 April SB 8.5.24 transition and approves source 49:15.000 as the cut.** He hears the closing “thank you,” the following chapter/text announcement and the usual background change. His exact reply and the reviewed clip/source references are preserved in `review/listening-findings-017.json`. The background observation is attributed to Mukul; its precise acoustic onset is not separately annotated. Review revision **16** adds this approval and preserves all eleven previous cases.

The [two T78 outputs](http://127.0.0.1:8767/t78-drafts-001/) use the approved cut without another review request:

| Recorded source portion | Duration | Bounds |
|---|---|---|
| 2 April Evening Darshan — T78 | **00:49:15.000** | Physical source beginning to the approved closing cut. |
| 3 April SB 8.5.24 — T78 portion | **00:40:09.820** | Approved class opening through the physical end of T78. |

Both have MP3 listening copies, 24-bit FLAC masters, original-word AI SRT/TXT and cue-provenance CSV. The **236,588,544 native stereo frames** partition into **130,315,500 + 106,273,044**, with the shared boundary at frame 130315500 (44.1 kHz). Each FLAC matches an independent decode of its source range, and their concatenated PCM matches the complete decoded source hash. MP3 frame counts match. All **854 AI cues** occur exactly once (563 and 291), with words unchanged and times shifted only. The output checks preserve 275 pre-existing files except the review-index projection, whose prior version is retained.

The existing exporter previously read only the R1/R2 approval file. It now resolves a selected approval against the current case and recorded evidence hash, checks the source and cut fields, and records the approval filename/hash in export provenance. Two new synthetic regression tests failed before this change and passed afterward; all **five focused exporter tests** pass, including the existing native-stereo FLAC partition test and source/cut rejection tests. This is a small extension of the disposable exporter, not implementation of the proposed reconstruction architecture. Existing exports were not regenerated.

T78/T79 continuation remains confirmed from the Manah Siksa discussion. The 3 April class now has an approved beginning within T78, while its ending within T79 and exact cross-CD join remain unresolved. Full historical opening completeness, class time of day and complete-day claims remain unknown. Original audio, raw transcripts, previous decisions and the 4 April package are preserved. Manual check: open either exported part or download its audio/subtitles; the [approved review page](http://127.0.0.1:8767/t78-boundary-001/) retains the context and cut previews as evidence and has no pending repeat question.


### T79 class or Evening Darshan: two passages awaiting review

The [next listening packet](http://127.0.0.1:8767/t79-boundary-001/) asks what changes within two T79 passages, rather than treating a pause or “thank you” as a session boundary. Together they contain **3:25** of original-level stereo audio:

| Clip | Source interval | Reason to inspect, and uncertainty |
|---|---|---|
| A, 1:40 | **13:40–15:20** | A song explanation is followed by an interval without AI subtitles near 14:15, low measured levels and a signal change, then more discussion of the mind. A pause, class-to-Q&A activity change and separate session remain possible. |
| B, 1:45 | **27:25–29:10** | The AI text contains “Thank you so much” near 27:55, followed by other voices; the Bali Maharaja/yoga-kshema explanation occurs on both sides. The phrase and session interpretation remain unverified. |

Before preparing the clips, the assistant inspected the source transcript, existing per-channel measurements and local quotation corpora. Four broad text queries returned unrelated top candidates, including English translation contamination and a mismatched Sanskrit result for Bengali wording; none was accepted. Selecting the exact quoted substring of cue 174, without correcting its spelling, retrieves **BG 9.22** first from the local scripture corpus. This supports the yoga-kshema reference, not a boundary. The Bengali **Atma Nivedana Tuwa Pade** entry was manually located as context for cue 163; its damaged lines remain visible and unmodified. Corpus, query selection and rejected outputs are retained in `t79-investigation-001/investigation.json` and the packet's `inspection.json`.

A cached offline **base.en** transcription ran on the two passages with each original channel processed independently, without gain changes, channel summing, enhancement, model downloads or paid calls. Both B runs produce unreliable repeated hypotheses around the disputed phrase. Three segments extend beyond their input duration. These issues are recorded, not silently repaired, and the output is not used to validate a closing phrase, exact timing or silence. An English-only model is not used to grade Sanskrit or Bengali. The original AI transcript remains untouched.

The two listening clips match independent full-source PCM decodes at their native rate and stereo layout. **297 pre-existing files** remain unchanged except the review-index projection, whose previous version is preserved. Review revision **16**, all earlier decisions and exports, and the approved start of the 4 April class later in T79 remain unchanged. No new cut is proposed. Both clips and their evidence links return HTTP 200.

Mukul is asked to answer **A and B separately**, describing the setting/background and any actual closing sounds. Questions following the class may still belong to it; a new voice or related topic alone does not determine session identity. Answers will apply to the reviewed intervals without treating the unreviewed audio between them as continuous. Manual review: open A and B, use the marked player-time ranges, and reply with a description or “uncertain” for each.


### T79 A/B reviewed: class ending and continuing Evening Darshan

**Mukul reports the class ending at A and identifies B as Evening Darshan already in progress.** These are distinct findings. A does not establish the identity of the following portion, and B does not locate the Darshan beginning. Both exact replies, raw cues and clip provenance are preserved in `review/listening-findings-018.json`; current review revision is **17**.

At **source 14:11.330**, Mukul hears “Sri srimad gour swami ki jay,” marking the class ending. He reports a new class immediately afterward, with the **same temple-hall background**, and says A is not Q&A. Its identity remains unknown: no date, verse or ED identity is assigned to that following portion. The timestamp identifies the reported acclamation, not its exact end or an approved cut. The correction to AI cue 96 (“National Group of the Maharaj”) is an attributed annotation; the raw transcript is retained.

At B, the same Evening Darshan discussion continues. Mukul says there is **no thank-you** and reports **Odia speech at 27:53.730–28:27.270**, after “Sutala, Bira Swarga,” which he references at **27:39.830**. Those are his source references, not a new word alignment. The proposed transition based on AI cue 211 is rejected; the raw cue and a separate human correction remain available. The ED date follows the trusted source label. No unreviewed surrounding audio is assigned automatically.

This demonstrates both why an unchanged background cannot establish an unchanged session and why an AI closing phrase requires listening. The closing acclamation was obscured by ASR, while a supposed thank-you was actually Odia. These examples are scoped observations, not a new boundary-detection rule or a language accuracy estimate. The two replies also do not require a third historical session or another boundary between A and B: the relationship of the unidentified following class/portion to the later ED remains unresolved.

The assistant inspected the intervening transcript and existing channel measurements. The two subtitle gaps at 15:36.470–15:42.550 and 17:00.290–17:11.270 do not provide a defensible new session boundary. A bounded check of existing exact 12-word comparisons with ten other local sources found no T79 anchors starting inside source 14:14–29:10; that does not exclude shared audio. The scoped check is saved in `review/t79-followup-001/local-text-check.json`.

The [next packet](http://127.0.0.1:8767/t79-followup-001/) contains two **12-second previews** around a **proposed 14:20.000 cut**, followed by **2:20 of new context at source 15:20–17:40**. The latter starts exactly where A ended and is intended to help identify the following portion. Total supplied audio is **2:44**. The cut is after the reported acclamation, within the AI cue gap, and remains unapproved; its sound-preservation question is independent of session identity.

All three excerpts match independent native-rate stereo source decodes. The cut previews concatenate to the corresponding 24 seconds of the previously reviewed A clip byte-for-byte. Recording the findings preserved 299 other files; preparing the follow-up preserved 306 existing files except the review-index projection, whose previous version is retained. All twelve earlier cases, exports and the 4 April map remain unchanged. Pages and audio links return HTTP 200. Manual check: review the two cut previews, then C's new context, answering each separately; no repeat A/B classification is requested.


### T79 reassessment: an approved edit is not a historical session boundary

**The 14:20.000 edit is approved, but the following material is not confirmed as a different session.** In finding 019, Mukul approves both 12-second previews, identifies C as the same Manah Siksha discussion, clarifies “Same topic; session identity still unknown,” and then adds “maybe same session.” The exact replies and their order are preserved; current review revision is **18**. Finding 018 retains the earlier description of a new class as history. The current interpretation remains open.

The [whole-sequence reassessment](http://127.0.0.1:8767/t79-sequence-001/) finds more than a shared song title. T79 cues 57–58, before the closing, discuss making the mind a friend and resisting its promptings. Cues 97–108 return to that teaching after the acclamation. At 15:54, a question about the purified mind leads to the Lakshmipati/Vaikuntha versus Radha-Krishna/Vraja distinction from **Manah Siksha verse 4**. That precise distinction was already explained in T78 cues 845–849 and is corroborated by the local Sanskrit stanza. C is a return to the earlier teaching, not evidence of a new scripture class.

The initial A excerpt ended at **15:20**, before the explicit question at **15:54** shown in C. Asking A alone to establish what followed the class closing omitted useful question-answer context. The later transcript links questions about Vaikuntha and chanting to taking shelter, the Atma Nivedana song, Bhagavad-gita 9.22 and the Bali Maharaja example heard in B. This is a content relationship inferred from the uncorrected transcript and supported by Mukul’s topic identification; it is not proof of uninterrupted recording or one historical session.

Two interpretations remain plausible. The formal class may end at the acclamation and continue into related discussion within the same session. Alternatively, Evening Darshan may revisit the class teaching. The trusted ED label and Mukul’s identification of B must still be accounted for: if C belongs to the earlier class, the change to ED remains unlocated; if C is already ED, the teaching is a recap. No third newly identified class is needed, and no numerical confidence is invented.

A fresh native 44.1-kHz stereo float32 decode of source 13:50–14:50, without gain, resampling or enhancement, measures low-level audio and a level excursion within the subtitle gap. No simultaneous exact-zero run longer than 0.25 seconds occurs in that decoded interval. This does **not** establish recording continuity, a splice, historical elapsed time or the audible event. Six spaced peaks from the existing acoustic-change ranking between 17:40 and B were inspected against their transcript context; none supplies positive session identification. These measurements are evidence for the limits of the instruments, not a silence or activity classifier.

Operationally, retain the approved point as a **section edit** and keep the following discussion linked as related material for review. Do not use it to publish two complete sessions, close the full class/day, or override B’s finding. There is no further short-clip review request from this reassessment. The source files, AI transcripts, song corpus, all previous findings and exports remain unchanged. The 317 files protected while recording finding 019 were checked unchanged; the reassessment separately preserves the current review state and prior evidence. Manual review: open the sequence page and compare the source-specific argument links and the two interpretations; the retained A/B/C audio remains available.


### T79 saved unresolved; next comparison is T81 to T82

**At Mukul’s request, T79 is saved for later and the next review moves to 5 April.** `review/t79-defer-001.json` preserves “Yes better save and move forward.” Revision **19** leaves all T79 findings and the approved 14:20 section edit intact, adds a deferred-review disposition, and retains unknown session grouping. A new setting, continuity, timing or alternate-source clue is needed before repeating that review; this is not a completed reconstruction or a retracted edit.

The [T81 → T82 comparison](http://127.0.0.1:8767/continuation-004/) contains **T81 source 55:30 through physical EOF** (about 1:43) and **T82 source 00:00–01:50**, approximately **3:33 total**. T81 ends an explanation of engaging the senses in Krishna’s service; T82 opens with devotional practices and practical Deity-worship instructions. Their neighbouring CD numbers and 5 April labels justify checking the pair. The thematic link is broad, and no direct sentence join, same-session membership or exact assembly cut is claimed.

The question is whether T82 continues the same occasion, possibly as discussion following the class, or is a separate occasion. **ACD’s meaning remains unverified.** The previous uncertain T82 review used source 02:00–04:00; the new opening clip ends before it and does not repeat the proposed internal transition around 02:30–02:50. T82’s confirmed continuation into T83 remains accepted.

Both clips preserve native 44.1-kHz stereo channels and match independently decoded source intervals. The ending includes the physical tail beyond the last subtitle, without assuming its contents. Original recordings, transcripts, previous evidence and exports are retained. Manual review: play the two excerpts in order and describe the setting, background or interaction supporting a shared or separate occasion; “uncertain” remains valid. No new edit approval is requested.
