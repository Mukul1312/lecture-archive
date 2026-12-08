# Tools worth testing for reconstruction

**Compare audfprint, Olaf and Panako for shared-audio retrieval. Evaluate a separate trainable model for activity labels.** Matching recorded content, identifying speakers and identifying historical session boundaries are different tasks.

Date: 2026-10-21. Status: source-based shortlist; no candidate was installed, benchmarked or trained in this investigation. Recommendations below are hypotheses for the [evaluation](evaluation-2026-10-21.md).

## How this survey was made

Exa searched three angles: acoustic matching alternatives; trainable audio classification/event detection; and training support in the INA tools. Three searches requested 16 result slots, including overlaps and secondary results. Author repositories, implementation files and maintainer statements were then fetched directly through Exa. Search results were discovery material, not validation. Raw responses are saved under `data/research/reconstruction-2026-10/exa/`.

This is a focused shortlist, not an exhaustive survey or a performance ranking. Code licences reported below do not establish the terms of every checkpoint, dependency or training dataset. Pin and inspect the selected artifacts when building an experiment.

## Finding the same recorded passage

| Candidate | Published capability | Proposed role and unresolved work |
|---|---|---|
| [audfprint](https://github.com/dpwe/audfprint) | Python landmark fingerprinting, noisy excerpt queries, cached fingerprints and `--find-time-range` for matching intervals. Repository reports MIT. | Accessible baseline for partial overlap and alternate copies. Measure speed-drift sensitivity and decoding costs here; its match range is an estimate, not an approved cut. |
| [Olaf](https://github.com/JorenSix/Olaf) | C fingerprinting implementation; duplicate queries report fragment start/stop times; fragmented querying and cached indexing are documented. External decoding is required. Repository reports AGPL-3.0. | Compare indexing/query resources and partial matches. Verify long recordings and Windows/toolchain integration before choosing it. |
| [Panako](https://github.com/JorenSix/Panako) | Fingerprinting aimed at matching fragments despite speed, pitch or time-scale changes; Java/native dependencies and FFmpeg decoding. Repository reports AGPL-3.0. | Candidate for transfers with speed differences. The claim motivates a test, not an assumed result on old speech tapes. |

A content hash proves byte identity. A fingerprint match proposes shared recorded sound. Semantic similarity proposes related subject matter. None of these alone establishes a historical session boundary.

The [Panako author paper](https://github.com/JorenSix/Panako/blob/master/paper.md) explicitly discusses analogue playback-speed variation and audio-to-audio alignment. For J1/J2-style continuation with missing speech and no common audio, even a good fingerprint matcher may find nothing. Retain the label/context-based continuation pathway.

## Training and segmentation

| Candidate | What the inspected source establishes | What it does not establish |
|---|---|---|
| [PANNs](https://github.com/qiuqiangkong/audioset_tagging_cnn) | AudioSet training code, pretrained representations and framewise sound-event models. MIT code. | Ready-made devotional labels or measured accuracy here. |
| [PANNs transfer template](https://github.com/qiuqiangkong/audioset_tagging_cnn/blob/master/pytorch/finetune_template.py) | `Transfer_Cnn14` adds a configurable classification head and can freeze the base. | A complete custom-data training pipeline: the inspected `train()` prepares the model but supplies no data/optimization loop. Its output is clipwise and uses log-softmax; overlapping activity labels need an appropriate target/loss design. |
| [BEATs upstream](https://github.com/microsoft/unilm/tree/master/beats) and [NINA beats_trainer](https://github.com/NINAnor/beats_trainer) | Microsoft provides model code/checkpoints and inference examples. NINA separately documents custom training and timestamped long-form classification. NINA reports MIT code and separate weight terms. | A complete custom trainer in the inspected upstream BEATs directory, or exact event boundaries from window classifications. Inspect the NINA implementation before adopting its API. |
| [CPJKU DCASE 2024](https://github.com/CPJKU/cpjku_dcase24) | Research implementation with data loaders, multi-stage training, BEATs/ATST/fPaSST options, temporal labels, predictions and evaluation. | A small drop-in archive classifier. Its supplied datasets, class mappings and training setup require adaptation; a code/checkpoint licence audit remains open. |
| [pyannote training tutorial](https://github.com/pyannote/pyannote-audio/blob/main/tutorials/training_a_model.ipynb) | Training VAD, fine-tuning speaker segmentation and transfer to overlapped-speech detection are documented. | Identification of SSGGSM without reference evidence, or classification of Q&A/prayer from speaker turns alone. |
| [inaSpeechSegmenter](https://github.com/ina-foss/inaSpeechSegmenter) | Pretrained speech/music/noise segmentation; singing is treated as music. | A demonstrated custom-training workflow. Its maintainer's [training-code response](https://github.com/ina-foss/inaSpeechSegmenter/issues/62) is historical evidence from 2021, not proof that training is impossible today. |
| [inaVAMOS](https://github.com/ina-foss/inaVAMOS) | Separate speech/music decisions can produce overlapping `speech+music`; timed outputs and alternate model locations are documented. | A verified custom devotional-training recipe. Published package metadata identifies a research licence; it remains an inference comparison candidate pending artifact checks. |

An inference package and a trainable model are different deliverables. A model's ability to be fine-tuned does not establish the annotation effort, performance or boundary precision we will obtain.

## What training would mean for this archive

Mukul is open to training when it helps. Start by defining and reviewing the labels, then compare a pretrained feature extractor with a small learned classifier against fine-tuning and, if justified by measured failures, a more involved temporal model. Dataset size, GPU requirements and cost remain unmeasured.

Use separate annotation axes:

- **Activity:** kirtan, prayer, teaching, Q&A; mixed/uncertain is allowed. A sung prayer can belong to more than one category.
- **Speaker participation:** SSGGSM, questioner, group, unknown; inferred speaker clusters are not identified people.
- **Historical session:** which gathering a portion belongs to, including its date precision and type.

Acoustics may distinguish singing from ordinary speech while Q&A requires conversational context. Language and recognizer reliability should be recorded separately; Sanskrit and Bengali cannot be combined into one Indic accuracy figure.

Each reviewed annotation needs source identity, original-clock range, labels, annotator, revision and uncertainty. Preserve the difference between a human label and a model suggestion. Do not silently train on unreviewed pseudo-labels.

Keep all copies, excerpts and overlapping portions of the same underlying session in one dataset split. A random split of clips could put the same sound in training and testing. Hold out visits/recording conditions as an additional generalization test. The previously discussed 4 April answers are development/regression evidence.

## Reuse from the local projects

| Component inspected | Reuse opportunity | Adaptation required |
|---|---|---|
| `lecture-archive/scripts/ggsm_transcription/asr.py` | ASR/media adapters, source-bound evidence, configuration validation, span reruns | Its workflow/state prerequisites and default English model cannot become universal reconstruction assumptions. |
| `lecture-archive/scripts/spectral_inspect.py` | Mel-spectrogram and band-energy inspection | It averages stereo channels and estimates noise from quiet frames. Preserve channels and validate those assumptions before using its measurements. |
| `lecture-archive/scripts/propose_segments.py` | Pause candidates and comparison against reviewed boundaries | Targets 5–15-second clips and contains VAD fallbacks. It does not identify historical sessions or devotional activities. |
| `lecture-archive/scripts/landmark_align.py` | Transcript/recognizer word-match anchors | Shared words do not establish shared recorded audio. |
| `lecture-archive/scripts/odia_transcript_index.py` | Exact-byte hashing | Its fingerprint is SHA-256, not perceptual acoustic matching. |
| `narrator-voice/.../platform/storage/local_files.py` | File locking and verified publication patterns | Narration lifecycle, billing and voice policies remain owned by Narrator Voice. |

Source-clock mappings, channels, analysis preparation and model versions must travel with the result. No denoising or enhancement is introduced into transcription, and fingerprint/model preprocessing must not alter the preserved source or the final assembly.
