# T77 and MDR20: a dense source comparison

**T77 and MDR20 contain extensively matching audio in two portions recorded in different order: T77 has A then B; MDR20 has B then A.** A dense waveform comparison supports 94.4% of T77 and 92.3% of MDR20 under the experiment's matching rule. The approved T77 session transition at 29:30.000 maps near **MDR20 01:13:18.9**. Unresolved intervals remain visible; neither recording has been declared an interchangeable whole-file duplicate.

Date: 2026-10-23. Status: local comparison completed; source relationships measured, between-portions and ending silence reviewed by Mukul, and the first audible opening words identified. No new exact trim or session export. Mukul authorized extending the six earlier sampled comparisons across the pair. The uncertain T82 Evening Darshan beginning remains open.

The [source map and optional excerpts](http://127.0.0.1:8767/overlap-002/) are also available locally at `data/research/reconstruction-2026-10/batch-001/review/overlap-002/index.html`. The page displays the two recordings on separate timelines, with supported windows coloured by portion and waveform-unsupported intervals in grey. The human silence finding is displayed separately. It works as a local file as well as through the review server.

## What the result lets us do

Use the map to locate an alternate recording of a passage and keep related sources together. The labels, matched passages and previously reviewed T77 transition support this interpretation:

- A contains the recorded end of 1 April Evening Darshan followed by the beginning of the 2 April SB 8.5.23 class.
- B contains later material from that class.
- The A/B change near T77 45:44–45:48 is a change in where the counterpart occurs in MDR20. It is not an established historical session boundary.

A single shared portion can cross a session boundary. Conversely, one class can occupy portions in different file order. The matching results do not establish why that ordering arose, cassette-side order, original opening completeness, or time of day.

## Measured support

The comparison used 2,632 four-second T77 windows with two-second spacing. Around the known A/B change, both candidate MDR20 portions were searched, producing 2,683 fits in total. Of these, 2,314 met the pair-local score and neighbouring-clock criteria.

| Recording | Whole duration on analysis clock | Union of supported windows | Coverage of whole file |
|---|---:|---:|---:|
| T77 | 5,267.880 s | 4,972.000 s | 94.383% |
| MDR20 | 5,433.2875 s | 5,015.76875 s | 92.316% |

These are **coverage figures under this instrument's rule**, not estimated matching accuracy, recall, spoken-word coverage or historical completeness. Both denominators include their whole decoded files. Overlapping windows count once; unsupported gaps are not filled from enclosing endpoints.

| Portion | T77 outer extent of supported windows | MDR20 outer extent of supported windows | Supported union: T77 / MDR20 |
|---|---|---|---:|
| A | 00:08.000–45:44.000 | 43:34.813–1:29:50.146 | 2,664.000 / 2,702.180 s |
| B | 45:48.000–1:27:46.000 | 00:17.045–42:21.416 | 2,308.000 / 2,313.589 s |

**The outer extents contain unsupported gaps and are not edit bounds.** There are 63 supported unions on T77's clock and 113 on MDR20's clock. Local scale fits can leave small spaces on the latter clock even where query windows touch. Complete intervals and individual mapping points remain in the raw evidence.

## The approved transition, located in MDR20

T77's approved cut is 1,770.000 seconds. Seven nearby waveform fits, using audio on both sides of it, project this time to MDR20 between 4,398.85625 and 4,398.88280 seconds. The median is **4,398.87375 seconds**, or **01:13:18.874** rounded to milliseconds.

The 0.02655-second spread measures internal agreement between local fits. It is not independently verified word-onset or boundary accuracy. One additional fit spanning the low-level transition region did not meet the two-channel score criterion and was excluded from that projection summary.

The page provides an optional **24-second** preview: a 12-second ending and 12-second opening divided at **01:13:18.900**. They preserve the native channels, sample rate and decoded level. This MDR20 edit point is a candidate; approval remains unset. The T77 cut and session identity already approved by Mukul are not reopened.

## Reviewed silence between the portions

Mukul reviewed the 1:43 excerpt from MDR20 source 42:05?43:48. He reports:

| Approximate player interval | Corresponding source interval | Listening finding |
|---|---|---|
| 00:00?00:13 | 42:05?42:18 | Speech about pure intelligence coming from Krishna, praying to Krishna and choosing the right person. |
| 00:13?01:30 | 42:18?43:35 | Complete silence: no words or background noise heard. |
| 01:30?01:43 | 43:35?43:48 | The passage about making the place nice and Loknath Goswami. |

This resolves the content question for the interval between B and A: **about 77 seconds of silence as heard by Mukul**, with approximate endpoints. It is not a measurement of digital zero, an exact silence mask or approval to trim. His verbatim reply, clip/source hashes and approximate source conversion are in `review/listening-findings-006.json`; that finding was recorded at review revision 6; the two later edge findings below bring current status to revision 7. The raw AI transcript remains unchanged.

The 73.396-second waveform-unsupported interval below falls inside this approximate listening interval. Some matching windows extend into what Mukul hears as silence: waveform support is not a speech-content detector. The original support measurements remain unchanged. The later physical-end and opening findings are recorded below. Exact assembly cuts and missing historical material remain unresolved.

## Ending and opening reviewed

Mukul also reviewed the existing physical-end excerpt (source 1:29:32 through EOF) and replied: ?after 00:16 then silence comes.? This places the reported start of silence at **approximately source 1:29:48**, about **45 seconds** before the decoded file end. The start is approximate; the physical EOF is measured. No exact trim or historical session-ending decision is implied. His exact reply and media provenance are in `review/listening-findings-007.json`.

For the first 32 seconds of MDR20, Mukul replied: ?no frst hearng word s Entering into?. This identifies **?Entering into? as the first audible words**, with no earlier words reported. He supplied no onset time and did not explicitly describe preceding non-speech sound. Do not turn this into a claim that the complete first 17 seconds are silent or can be removed: that is a waveform-support limit, not a speech boundary. The exact reply is in `review/listening-findings-008.json`.

All three outer-interval content questions have now received listening responses. Current review status is revision 7; the six prior cases remain unchanged. No repeat content review is pending. Exact edits, the small internal discrepancies and whole-file interchangeability remain unresolved.

## Waveform gaps and remaining questions

The largest MDR20 intervals outside dense support are:

| Interval | Duration | What is established |
|---|---:|---|
| 42:21.416–43:34.813 | 73.396 s | Between B and A; now within Mukul?s approximate silence finding above. Exact endpoints unapproved. |
| 1:29:50.146–1:30:33.288 | 43.141 s | Falls within the tail reported as silent after approximately source 1:29:48; exact trim unapproved. |
| 00:00.000–00:17.045 | 17.045 s | First audible words confirmed as Entering into; onset time and preceding non-speech remain unspecified. Not a silence interval. |

The raw MDR20 transcript has no cues between 42:15.790 and 43:36.330, an 80.540-second gap. That is a **transcript gap**, not a measurement of silence or missing audio. It differs from the unsupported waveform interval because those instruments measure different properties. Mukul?s separate listening now identifies approximate silence inside that transcript gap; the transcript timings are not substituted for his observation. The original-level context clip retains the entire region and surrounding speech. Physical-end previews retain every decoded native sample through EOF.

The largest internal unsupported T77 interval is 53:16–53:36 (20 seconds). Other unsupported intervals are listed in the source map. Two-second diagnostic queries were run at the centres of all eleven internal gaps at least eight seconds long, with their own known-location and displaced controls. Three gap-centre scores exceeded the minimum of those shorter known-location checks. This demonstrates that some gaps in dense support still contain matchable material. It does not fill any complete gap; the published coverage remains unchanged.

A local timing discrepancy also remains near T77 08:58–09:04: consecutive supported four-second fits differ by about 0.166 seconds from their local speed prediction. Shorter checks retain a discrepancy across that region. Its cause and any effect on speech have not been established; it is not a measured missing-word duration. Transcript context on both sources contains the same question about meeting one's spiritual master in a later life, followed by the same answer.

No unique extra speech, exact omitted words, repeat-free assembly or seamless join is established by these unresolved ranges. No full reverse search of all unmatched MDR20 audio against all T77 positions was performed. The method searches near the two known transcript-derived relationships; its failure to match is not proof of absence elsewhere.

## Instrument and controls

Original MP3s were decoded through FFmpeg to separate stereo float channels at 800 Hz for this exploratory waveform comparison. There was no downmix, gain normalization of source audio, denoising or enhancement. Matching internally centres and normalizes windows for correlation. Duration scaling is searched locally from 0.95 to 1.05, then refined. The native previews use 44.1 kHz stereo PCM, separate from the analysis resampling.

The earlier 404 text anchors predict local search regions, not accepted audio matches. Each candidate searches within twelve seconds of its predicted counterpart. Channel 0 selects time and duration scaling; channel 1 is checked at that same alignment. The smaller absolute channel correlation supplies the support score.

Six previously supported locations had a minimum four-second score of **0.43036**. Twenty-four displaced controls had a maximum of **0.36019**. Their midpoint, **0.39527**, is a pair-local triage threshold only. A supported window must also have a neighbouring overlapping window above this threshold whose predicted clock progression agrees within 100 ms. No recording is filtered or discarded by this rule.

The timing condition matters: low-level T77 opening windows at 0, 2 and 4 seconds scored highly while matching the same MDR20 location. They failed clock progression and were excluded. A good correlation alone would have produced false chronological support. Fixed secondary-channel alignment also weakens some otherwise plausible matches; channel phase and local speed variation remain limitations.

The dense run took 944.6 seconds on this machine. That excludes preparation, diagnostics, native preview extraction and human review. It is not a measured end-to-end archive throughput estimate. No new ASR, paid provider call, model training or fingerprint-package benchmark was performed.

## Preservation and verification

Three focused synthetic tests exercise known speed change with channel inversion, interval unions that preserve gaps, and rejection of invalid matching inputs. The speed-change fixture is generated independently with polyphase resampling. A JSON serialization failure in the first run was reproduced and fixed; its failed artifacts remain under `overlap-001`, and the completed run is separately preserved under `overlap-002`.

The preview builder independently decodes each whole original at native rate and hashes the selected PCM interval against its saved WAV. Eight excerpts retain channels, rate, level and, for the two tail clips, the exact physical end. The adjacent MDR20 transition previews partition their source interval without adding a gap. Source MP3/SRT hashes, earlier review evidence, current review status and the 4 April revision-9 map are checked unchanged. The review index has a retained previous version.

Manual check: open the source map and verify the recorded between-portions silence finding. The ending and opening findings are also displayed, with the original clips retained. No repeat content review of these three intervals is pending; first-word onset and exact trims remain unspecified. If reviewing the candidate MDR20 edit, play the ending and opening and report whether quiet closing words and first verse sounds are retained. Page playback does not save a decision; findings are returned in chat.

## Local artifacts

Paths below are relative to `lecture-archive/data/research/reconstruction-2026-10/batch-001/`:

| Artifact | Purpose |
|---|---|
| `overlap_map.py`, `test_overlap_map.py` | Disposable timing and coverage primitives and focused synthetic checks |
| `run_overlap_001.py` | Dense runner; writes successful run `overlap-002` |
| `overlap-002/instrument.json`, `calibration.json` | Parameters, decoder commands, code/source hashes and controls |
| `overlap-002/forward.json`, `coverage.json` | Every fitted window and exact supported interval unions |
| `overlap-002/targeted-001/` | Transition projection and portion-edge diagnostics |
| `overlap-002/gap-checks-001.json` | Shorter-window gap diagnostics; coverage unchanged |
| `review/overlap-002/source-map.json` | Portable relationship summary, support/gap intervals and provenance |
| `review/overlap-002/clip-manifest.json`, `verification.json` | Native preview provenance, decoded-interval checks and preservation results |
| `review/listening-findings-006.json`, `listening-update-006-verification.json` | Human silence finding, approximate timing and checks that 95 protected files remain unchanged |
| `review/overlap-002/tail-review-question-001.json` | Original tail question, now answered; retained as proposal history |
| `review/listening-findings-007.json`, `listening-findings-008.json` | Tail-silence and first-audible-word findings |
| `review/listening-update-007-008-verification.json` | Preservation checks for 101 protected files and six prior cases |
| `review/overlap-002/outer-interval-reviews-001.json` | References to all three listening findings and their limits |

This instrument remains a research spike in `lecture-archive`. It is not the proposed reconstruction application's implementation or approval of its older plan. The result strengthens the requirement to represent portion-level copy relationships separately from session decisions and source completeness.
