# Every link the research tools returned

This lists **everything** the search and page-reading tools returned or were asked for in this research, including links nobody opened. A list of the sources a report used is a different thing.

Built by `link_audit.py` from the saved tool calls of session `75a399ea-62a5-4164-adaf-7518d6ba5ef0`. Those records are on the machine that ran the research, so this page cannot be rebuilt without them.

**327 distinct links; 111 were opened.** A link returned but not opened was not judged worthless. Nobody looked.

## What the columns mean

- **How it reached us.** *Search hit*: a search returned it. *Asked for*: a page fetch was sent for it. *Downloaded*: fetched by a shell command.
- **Opened.** A search hit that was never fetched was seen only as the excerpt the search returned. *Page fetched* means the tool returned text for that address. It does not mean the text was the page that was wanted, or that it was read: the source list says that.
- **Recorded in.** *Report*: the link, or its paper number, is named in the report. *Working notes*: named only in working notes. *Nowhere else*: written down nowhere but here.

## Counts

| Agent | Searches (distinct) | Links returned by searches | Distinct links | Opened | Asked for, not returned | Named in the report | In working notes only | Nowhere else |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Main session | 0 (0) | 0 | 4 | 4 | 0 | 4 | 0 | 0 |
| Review asr_eval source code | 1 (1) | 8 | 20 | 15 | 0 | 5 | 9 | 6 |
| Research Label Studio capabilities | 11 (11) | 84 | 112 | 41 | 6 | 13 | 65 | 34 |
| Literature: what an ASR eval measures | 3 (3) | 20 | 58 | 39 | 0 | 34 | 10 | 14 |
| Literature: WER statistics and sampling | 16 (16) | 128 | 137 | 16 | 1 | 27 | 110 | 0 |
| **All** | 31 (31) | 240 | 327 | 111 | 7 | 79 | 194 | 54 |

4 link(s) were met by more than one agent, so the rows add up to more than the total. The total counts each link once.

## What is not listed

- **Links that only appear inside the text of a page that was read**, such as menus, reference lists and footers.
- **Downloads whose address a script built from a variable.** Name those sources in the report by hand.
- **Two addresses for one paper are two rows**, unless both carry the paper's number.

## Main session

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://aclanthology.org/L10-1587.pdf> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/html/2412.07937> |  | downloaded | Yes, downloaded | Report |
| <https://labelstud.io/guide/label_studio_compare> |  | asked for | Yes, page fetched | Report |
| <https://support.humansignal.com/hc/en-us/articles/16373613347597-Data-is-not-shown-on-the-labeling-screen> |  | asked for | Yes, page fetched | Report |

## Review asr_eval source code

Searches sent, in order:

1. asr_eval Python library multi-reference wildcard MWER alignment speech recognition evaluation SibNN

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://arxiv.org/abs/2601.20992> | asr eval: Algorithms and tools for multi-reference and streaming speech recognition evalua... | search hit; asked for | Yes, page fetched | Report |
| <https://arxiv.org/html/2601.20992> |  | asked for | Yes, page fetched | Report |
| <https://github.com/SibNN/asr_eval> | SibNN/asr eval | search hit; asked for | Yes, page fetched | Report |
| <https://pypi.org/pypi/asr_eval/json> |  | downloaded | Yes, downloaded | Report |
| <https://sibnn.github.io/asr_eval/> | asr eval — asr eval 0.4.0 documentation | search hit; asked for | Yes, page fetched | Report |
| <https://api.github.com/repos/SibNN/asr_eval> |  | downloaded | Yes, downloaded | Working notes |
| <https://github.com/SibNN/asr_eval/commits/main> |  | asked for | Yes, page fetched | Working notes |
| <https://github.com/SibNN/asr_eval/releases> |  | asked for | Yes, page fetched | Working notes |
| <https://github.com/SibNN/asr_eval/tags> |  | asked for | Yes, page fetched | Working notes |
| <https://sibnn.github.io/asr_eval/_modules/asr_eval/align/alignment.html> | asr eval.align.alignment — asr eval 0.4.0 documentation | search hit | No, search excerpt only | Working notes |
| <https://sibnn.github.io/asr_eval/_modules/asr_eval/align/solvers/dynprog.html> | asr eval.align.solvers.dynprog — asr eval 0.4.0 documentation | search hit | No, search excerpt only | Working notes |
| <https://sibnn.github.io/asr_eval/asr_eval.align.html> | asr eval.align — asr eval 0.4.0 documentation | search hit | No, search excerpt only | Working notes |
| <https://sibnn.github.io/asr_eval/guide_alignment_wer.html> | Alignments and WER — asr eval 0.4.0 documentation | search hit | No, search excerpt only | Working notes |
| <https://sibnn.github.io/asr_eval/overview_alignment.html> | Alignment features — asr eval 0.4.0 documentation | search hit | No, search excerpt only | Working notes |
| <https://api.github.com/repos/SibNN/asr_eval/actions/runs?per_page=6> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/SibNN/asr_eval/commits?per_page=3> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/SibNN/asr_eval/contributors?per_page=20> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/SibNN/asr_eval/issues?state=all&per_page=20> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/SibNN/asr_eval/pulls?state=all&per_page=20> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/SibNN/asr_eval/releases> |  | downloaded | Yes, downloaded | Nowhere else |

## Research Label Studio capabilities

Searches sent, in order:

1. Label Studio templates gallery Audio/Speech Processing: automatic speech recognition, speaker segmentation, conversational analysis, multi-channel audio transcription
2. Label Studio documentation Google Cloud Storage source storage setup presigned URLs CORS service account credentials
3. Label Studio Enterprise built-in agreement metrics reference TextArea edit distance transcription agreement metric
4. HumanSignal blog "A New Audio Transcription UI for Speed and Quality at Scale" Label Studio Enterprise transcription interface
5. Label Studio evaluate ASR model transcription errors word error rate human review workflow tutorial
6. Label Studio pre-annotations predictions JSON audio regions "labels" and "textarea" same id start end transcription per region example whisper segments
7. Label Studio documentation "Compare All" view all annotations side by side task summary predictions annotators Quick View
8. Label Studio troubleshooting audio files not loading waveform CORS large audio wav "audio" decoder ffmpeg webaudio browser memory
9. Label Studio telemetry analytics data collection opt out COLLECT_ANALYTICS environment variable documentation
10. Label Studio API versioning policy backward compatibility JSON export format breaking changes SDK 2.0 migration "label-studio-sdk"
11. Label Studio Starter Cloud sign in with Google account login app.humansignal.com authentication options

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://docs.humansignal.com/guide/agreement_metrics> | Built-in agreement metrics reference | search hit; asked for | Yes, page fetched | Report |
| <https://docs.humansignal.com/guide/auth_setup> | Set up SSO authentication for Label Studio | search hit; asked for | Yes, page fetched | Report |
| <https://docs.humansignal.com/guide/custom_metric> | Add a custom agreement metric to Label Studio | search hit; asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/export> |  | asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/label_studio_compare> |  | asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/labeling> |  | asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/predictions> | Label Studio Documentation — Import pre-annotated data into Label Studio | search hit; asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/signup> |  | asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/storage> |  | asked for | Yes, page fetched | Report |
| <https://labelstud.io/guide/storage_gcp> | Label Studio Documentation — Set up Google Cloud Storage | search hit; asked for | Yes, page fetched | Report |
| <https://labelstud.io/tags/audio> | Label Studio — Audio Tag for Audio Labeling | search hit; asked for | Yes, page fetched | Report |
| <https://labelstud.io/templates/react_audio> | Label Studio — Template for multi-channel audio transcription | search hit, 2 times; asked for | Yes, page fetched | Report |
| <https://support.humansignal.com/hc/en-us/articles/16373613347597-Data-is-not-shown-on-the-labeling-screen> | Data is not shown on the labeling screen | search hit; asked for | Yes, page fetched | Report |
| <http://labelstud.io.s3-website-us-east-1.amazonaws.com/guide/stats.html> | Label Studio Documentation — Data Labeling Statistics | search hit | No, search excerpt only | Working notes |
| <https://api.github.com/repos/HumanSignal/label-studio> |  | downloaded | Yes, downloaded | Working notes |
| <https://api.github.com/repos/HumanSignal/label-studio/releases?per_page=30> |  | downloaded | Yes, downloaded | Working notes |
| <https://api.labelstud.io/api-reference/api-reference/import-storage/gcs/create.mdx> | Create import storage | search hit | No, search excerpt only | Working notes |
| <https://api.labelstud.io/api-reference/api-reference/projects/update> |  | asked for | Yes, page fetched | Working notes |
| <https://api.labelstud.io/api-reference/introduction/getting-started> | N/A | search hit | No, search excerpt only | Working notes |
| <https://app.humansignal.com/user/trial> | Label Studio | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/evaluating-an-automatic-speech-recognition-service/> | Evaluating an automatic speech recognition service / Artificial Intelligence | search hit | No, search excerpt only | Working notes |
| <https://deepwiki.com/HumanSignal/label-studio/9.6-telemetry-and-analytics> | Telemetry and Analytics / HumanSignal/label-studio / DeepWiki | search hit | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/guide/admin_auth> | SSO, LDAP & SCIM | search hit | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/guide/plugins> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.humansignal.com/guide/project_settings_lse> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.humansignal.com/guide/quality> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.humansignal.com/guide/release_notes> | On-Premises Release Notes for Label Studio Enterprise | search hit, 2 times | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/guide/stats> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.humansignal.com/guide/stats.html> | Task agreement in Label Studio Enterprise | search hit | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/guide/storage_gcp> | Set up Google Cloud Storage | search hit | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/guide/troubleshooting> | Troubleshooting Label Studio | search hit | No, search excerpt only | Working notes |
| <https://docs.humansignal.com/tags/reactcode> |  | asked for | Yes, page fetched | Working notes |
| <https://github.com/HumanSignal/label-studio-examples/blob/main/smol-docling/SmolDocling-LabelStudio-example.ipynb> | smol-docling/SmolDocling-LabelStudio-example.ipynb | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio-frontend/pull/1166> | fix: LSDV-4532: Audio v3 visual data is offset to sound playback · Pull Request #1166 · Hu... | search hit; asked for | Yes, page fetched | Working notes |
| <https://github.com/HumanSignal/label-studio-sdk> | HumanSignal/label-studio-sdk | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio-sdk/issues/120> | Pre-annotations of TextArea | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio-sdk/releases> | Releases · HumanSignal/label-studio-sdk · GitHub | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio/issues/8872> | Image doesn't save to google cloud storage when connect to google cloud storage | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio/pull/9271> | feat: FIT-1191: Improve discoverability of Summary and Compare tabs | search hit | No, search excerpt only | Working notes |
| <https://github.com/HumanSignal/label-studio/releases> | Releases · HumanSignal/label-studio · GitHub | search hit | No, search excerpt only | Working notes |
| <https://huggingface.co/learn/audio-course/en/chapter5/evaluation> | Evaluation metrics for ASR · Hugging Face | search hit | No, search excerpt only | Working notes |
| <https://humansignal.com/blog/building-a-better-ui-for-audio-transcription-at-scale/> | A New Audio Transcription UI for Speed and Quality at Scale / HumanSignal | search hit | No, search excerpt only | Working notes |
| <https://humansignal.com/changelog/> | Changelog / HumanSignal | search hit | No, search excerpt only | Working notes |
| <https://humansignal.com/platform/starter-cloud/> | Label Studio Starter Cloud—Collaborative Data Labeling / HumanSignal | search hit | No, search excerpt only | Working notes |
| <https://humansignal.com/pricing> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/blog/implementing-audio-classification-for-machine-learning-projects-using-label-studio/> | Implementing Audio Classification for Machine Learning Projects Using Label Studio / Label... | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/blog/improve-amazon-transcribe-audio-transcriptions-with-label-studio/> | Improve Audio Transcriptions with Label Studio / Label Studio | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/blog/label-studio-1-23-vector-annotation-interactive-task-source-and-data-manager-improvements/> | Label Studio 1.23: Vector Annotation and more / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/blog/label-studio-sdk-2-0-0-released-your-migration-guide/> | Label Studio SDK 2.0.0 Release and Migration Guide / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/blog/new-release-major-update-to-our-sdk/> | New Release: Major Update To Our SDK / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/guide/enterprise_features> | Label Studio Documentation — Label Studio Enterprise Features | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/guide/frontend> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/install> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/ml> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/security> | Label Studio Documentation — Secure Label Studio | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/storage_gcs> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Working notes |
| <https://labelstud.io/guide/storedata> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/tasks> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/guide/troubleshooting> | Troubleshooting Label Studio | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/integrations/cloud-storage/gcs-with-workload-identity-federation/> | GCS with Workload Identity Federation / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/label-studio-oss/> | Open Source Data Labeling / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/learn/categories/tutorials/> | Tutorials | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/learning-center/how-to-build-a-labeling-tool-for-asr-hypothesis-selection/> | How to build a labeling tool for ASR hypothesis selection / Label Studio | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/learning-center/how-to-build-a-labeling-tool-for-multi-channel-call-center-transcript-qa/> | How to build a labeling tool for multi channel call center transcript QA / Label Studio | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/learning-center/the-complete-guide-to-evaluations-in-ai/> | AI Model Evaluation Guide / Label ... | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/tags/paragraphs> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/tags/textarea> | Label Studio — Textarea Tag for Text areas | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/templates> | Label Studio — Gallery of Labeling Templates | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/templates/asr_hypotheses> | Label Studio — Choose the most accurate Automatic Speech Recognition (ASR) hypotheses | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/templates/automatic_speech_recognition_segments> | Label Studio — Automatic Speech Recognition using Segments Data Labeling Template | search hit; asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/templates/contextual_scrolling> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/templates/gallery_asr> | Label Studio — Gallery of Audio/Speech Processing Labeling Templates | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/templates/gallery_audio> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Working notes |
| <https://labelstud.io/templates/intent_classification> | Label Studio — Intent Classification Data Labeling Template | search hit | No, search excerpt only | Working notes |
| <https://labelstud.io/templates/transcribe_audio> |  | asked for | Yes, page fetched | Working notes |
| <https://labelstud.io/tutorials/> | Tutorials | search hit | No, search excerpt only | Working notes |
| <https://support.humansignal.com/hc/en-us/articles/22298010499213-What-is-Review-score> | What is: Review score? – Label Studio Support | search hit | No, search excerpt only | Working notes |
| <https://www.youtube.com/watch?v=GwKiPvtEv5U> | Demo: Audio Transcription Interface in Label Studio Enterprise | search hit | No, search excerpt only | Working notes |
| <https://api.github.com/rate_limit> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://docs.humansignal.com/guide/label_studio_compare> | Compare Label Studio Editions | search hit | No, search excerpt only | Nowhere else |
| <https://docs.humansignal.com/guide/predictions> | Import pre-annotated data into Label Studio | search hit | No, search excerpt only | Nowhere else |
| <https://docs.humansignal.com/guide/storage> | Sync data from external storage | search hit | No, search excerpt only | Nowhere else |
| <https://docs.humansignal.com/tags/audio> | Audio | search hit | No, search excerpt only | Nowhere else |
| <https://docs.humansignal.com/templates/automatic_speech_recognition_segments> | Automatic Speech Recognition using Segments | search hit | No, search excerpt only | Nowhere else |
| <https://docs.humansignal.com/templates/transcribe_audio> | Automatic Speech Recognition | search hit, 2 times | No, search excerpt only | Nowhere else |
| <https://github.com/heartexlabs/label-studio/issues/2348> | Audio Waveform not displayed | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio-sdk/releases/tag/2.0.0> | 2.0.0 | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio-sdk/releases/tag/2.0.9> | 2.0.9 | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/blob/93e17c2b/label_studio/core/settings/base.py> | label studio/core/settings/base.py | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/blob/ffd4fb8d/docs/source/guide/security.md> | docs/source/guide/security.md | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/blob/ffd4fb8d/web/libs/editor/src/components/AnnotationsCarousel/ViewAllToggle.tsx> | web/libs/editor/src/components/AnnotationsCarousel/ViewAllToggle.tsx at ffd4fb8d · HumanSi... | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/commit/19ae27c2c0bf8ea9490fddf5399a3914cb7ac274> | chore: OPTIC-1337: Update live tooltips content (#9720) · 19ae27c · HumanSignal/label-stud... | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/4138> | Pre-signed urls problem with GCS · Issue #4138 · HumanSignal/label-studio | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/5343> | Error loading uploaded audio file · Issue #5343 · HumanSignal/label-studio | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/6430> | Sentry (Collect Analytics) can not be disabled in Open Source Version · Issue #6430 · Huma... | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/7043> | The local intranet environment is unavailable due to the need to call the CDN. | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/7103> | CORS and URL Resolution Issue in Audio File Loading | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/HumanSignal/label-studio/issues/8084> | Getting an error with status code 0 when loading an audio on labeling interface widget | search hit | No, search excerpt only | Nowhere else |
| <https://humansignal.com/blog/> | Data Labeling Platform for Machine Learning / HumanSignal | search hit | No, search excerpt only | Nowhere else |
| <https://humansignal.com/blog/categories/product-updates/> | Product Updates / HumanSignal | search hit | No, search excerpt only | Nowhere else |
| <https://humansignal.com/changelog/page/3/> | Changelog / HumanSignal | search hit | No, search excerpt only | Nowhere else |
| <https://labelstud.io/blog/labeling-audio-data-with-label-studio/> | Labeling Audio Data With Label Studio / Label Studio | search hit | No, search excerpt only | Nowhere else |
| <https://labelstud.io/learning-center/how-to-evaluate-ai-models-effectively/> | How to Evaluate AI Models Effectively | search hit | No, search excerpt only | Nowhere else |
| <https://labelstud.io/tags/audio.html> | Label Studio — Audio Tag for Audio Labeling | search hit | No, search excerpt only | Nowhere else |
| <https://labelstud.io/templates/audio_regions> |  | asked for | Yes, page fetched | Nowhere else |
| <https://labelstud.io/templates/audio_transcription> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Nowhere else |
| <https://labelstud.io/templates/conversational_analysis> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Nowhere else |
| <https://labelstud.io/templates/gallery_audio.html> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Nowhere else |
| <https://labelstud.io/templates/speech_transcription> |  | asked for | Asked for, not returned (CRAWL_NOT_FOUND) | Nowhere else |
| <https://labelstud.io/tutorials/how_to_embed_evaluation_workflows_in_your_research_stack_with_label_studio> | Label Studio — How to Embed Evaluation Workflows in Your Research Stack with Label Studio | search hit | No, search excerpt only | Nowhere else |
| <https://raw.githubusercontent.com/HumanSignal/label-studio/1.23.2/web/libs/editor/src/utils/feature-flags.ts> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://support.humansignal.com/hc/en-us/articles/17014666936333-How-to-Reset-a-Password> | How to Reset a Password – Label Studio Support | search hit | No, search excerpt only | Nowhere else |

## Literature: what an ASR eval measures

Searches sent, in order:

1. paper evaluating large language model judged severity of speech recognition errors, agreement with human annotators, beyond word error rate
2. Emond, Ramabhadran, Roark, Moreno, Ma 2018 "Transliteration based approaches to improve code-switched speech recognition performance" paper PDF transliteration-optimized WER
3. contextual speech recognition benchmark paper defining named entity WER (NE-WER) and named entity false negative rate (NE-FNR) with formulas

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://aclanthology.org/2021.bppf-1.4.pdf> |  | downloaded | Yes, downloaded | Report |
| <https://aclanthology.org/2021.bppf-1.4/> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2007.05916> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2007.09127> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2010.03432> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2104.02138> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2104.02194> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2104.11348> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2106.05852> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2110.05376> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2210.13352> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2211.16319> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2212.04356> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2303.00747> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2305.15386> |  | downloaded | Yes, downloaded | Report |
| <https://ar5iv.labs.arxiv.org/html/2305.15760> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/abs/2510.07437> | LASER: An LLM-based ASR Scoring and Evaluation Rubric | search hit | No, search excerpt only | Report |
| <https://arxiv.org/html/2401.01572> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2402.08021> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2403.01926> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2406.19363> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2408.16589> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2409.02449> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2412.07937> |  | asked for; downloaded | Yes, page fetched | Report |
| <https://arxiv.org/html/2501.09512> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2501.11378> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2502.12414> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2507.05727> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2510.06961> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/html/2510.07437> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/pdf/2106.05852> |  | downloaded | Yes, downloaded | Report |
| <https://arxiv.org/pdf/2211.16319> |  | downloaded | Yes, downloaded | Report |
| <https://research.google/pubs/transliteration-based-approaches-to-improve-code-switched-speech-recognition-performance/> | Transliteration based approaches to improve code-switched speech recognition performance | search hit; downloaded | Yes, downloaded | Report |
| <https://www.isca-archive.org/interspeech_2017/mcauliffe17_interspeech.pdf> |  | downloaded | Yes, downloaded | Report |
| <https://aclanthology.org/2026.iwsds-1.39.pdf> | WER is Unaware: Assessing How ASR Errors Distort Clinical Understanding in Patient Facing ... | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2604.21928> | Evaluation of Automatic Speech Recognition Using Generative Large Language Models | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2608.25574> | Generative vs. Encoder Large Language Models for ASR Evaluation: A Comparative Study | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2609.21663> | Rethinking Human-Aligned Evaluation: An Analysis of Semantic Metrics Beyond WER | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2610.21440> | SITAR: A Situational Distortion Metric for Automatic Speech Recognition Evaluation | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2609.32082v1> | MU-BENCH: A MULTILINGUAL UTTERANCE TRANSCRIPTION BENCHMARK | search hit | No, search excerpt only | Working notes |
| <https://ieeexplore.ieee.org/document/8639699> | Transliteration Based Approaches to Improve Code-Switched Speech Recognition Performance /... | search hit | No, search excerpt only | Working notes |
| <https://raw.githubusercontent.com/openai/whisper/main/whisper/normalizers/basic.py> |  | downloaded | Yes, downloaded | Working notes |
| <https://storage.googleapis.com/gweb-research2023-media/pubtools/4916.pdf> |  | downloaded | Yes, downloaded | Working notes |
| <https://www.isca-archive.org/interspeech_2015/jannet15_interspeech.pdf> | How to evaluate ASR output for named entity recognition? | search hit | No, search excerpt only | Working notes |
| <https://api.github.com/repos/openai/whisper/commits?path=whisper/normalizers/basic.py&per_page=1> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://api.github.com/repos/revdotcom/fstalign/commits?per_page=1> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://arxiv.org/pdf/2510.08618> | VAPO: End-to-end Slide-Enhanced Speech Recognition with Omni-modal Large Language Models | search hit | No, search excerpt only | Nowhere else |
| <https://discovery.researcher.life/article/transliteration-based-approaches-to-improve-code-switched-speech-recognition-performance/fa6f7aa3f02a344aa1de7205b0391d0a> | Transliteration Based Approaches to Improve Code-Switched Speech Recognition Performance -... | search hit | No, search excerpt only | Nowhere else |
| <https://doi.org/10.1109/slt.2018.8639699> | Transliteration Based Approaches to Improve Code-Switched Speech Recognition Performance | search hit | No, search excerpt only | Nowhere else |
| <https://doi.org/10.21437/interspeech.2022-10931> | Qualitative Evaluation of Language Model Rescoring in Automatic Speech Recognition | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/MrSupW/ContextASR-Bench> | MrSupW/ContextASR-Bench | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/NVIDIA-NeMo/Skills/blob/main/nemo_skills/evaluation/evaluator/contextasr.py> | nemo skills/evaluation/evaluator/contextasr.py | search hit | No, search excerpt only | Nowhere else |
| <https://raw.githubusercontent.com/openai/whisper/26a7cacc83c2cfbbf743022da8331b29702ceedc/whisper/normalizers/english.py> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://raw.githubusercontent.com/revdotcom/fstalign/develop/README.md> |  | downloaded | Yes, downloaded | Nowhere else |
| <https://research.google/people/min-ma/> | Min Ma | search hit | No, search excerpt only | Nowhere else |
| <https://www.emergentmind.com/topics/contextasr-bench> | ContextASR-Bench: Evaluating Contextual ASR | search hit | No, search excerpt only | Nowhere else |
| <https://www.emergentmind.com/topics/contextasr-speech> | ContextASR-Speech: Context-Aware ASR | search hit | No, search excerpt only | Nowhere else |
| <https://www2.securecms.com/SLT2018/Papers/ViewPapers.asp?PaperNum=1124> | SLT 2018 • Technical Program • 2018 IEEE Workshop on Spoken Language Technology (SLT) / 18... | search hit | No, search excerpt only | Nowhere else |

## Literature: WER statistics and sampling

Searches sent, in order:

1. Bisani Ney "Bootstrap estimates for confidence intervals in ASR performance evaluation" ICASSP 2004 full paper PDF
2. "Statistical Testing on ASR Performance via Blockwise Bootstrap" Liu Interspeech 2020 arXiv
3. Gillick Cox 1989 "Some statistical issues in the comparison of speech recognition algorithms" ICASSP full text PDF matched-pairs test
4. NIST SCTK sc_stats documentation Matched Pair Sentence Segment Word Error MAPSSWE test description segments bounded by two correct words
5. paper on confidence intervals for word error rate in speech recognition evaluation, bootstrap by speaker or session, 2022 2023 2024 2025
6. estimating word error rate from a small labeled sample using stratified sampling or importance sampling, efficient ASR evaluation with limited human transcription
7. Glenn Strassel Lee Maeda Zakhary Li "Transcription Methods for Consistency, Volume and Efficiency" LREC 2010 inter-annotator agreement careful transcription quick transcription WER
8. lecture notes survey sampling ratio estimator variance cluster sampling unequal sizes Horvitz-Thompson estimator stratified sampling Lohr "Sampling: Design and Analysis"
9. Ali Renals 2018 "Word Error Rate Estimation for Speech Recognition: e-WER" ACL results Pearson correlation RMSE estimated WER per file
10. Guyon Makhoul Schwartz Vapnik "What size test set gives good error rate estimates?" IEEE PAMI 1998
11. two speech recognizers agree on a word but both are wrong: how often does agreement between independent ASR systems predict correctness, common errors across systems
12. "WER we are and WER we think we are" Szymański benchmark word error rate real-world conversations versus reported, test set problems
13. inter-transcriber agreement word error rate between human transcribers on lectures, accented English or code-switched speech; human transcription disagreement study
14. word-level confidence scores of end-to-end ASR are overconfident; calibration study expected calibration error Whisper word confidence reliability
15. inter-annotator agreement transcription code-switched speech Hindi-English or Mandarin-English corpus transcriber disagreement word error rate between annotators
16. human transcript error rate of academic lecture recordings; manual transcripts of lectures are not verbatim, word error rate of human-generated lecture transcripts versus careful reference

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://aclanthology.org/2012.iwslt-papers.10.pdf> | Evaluation of interactive user corrections for lecture transcription | search hit | No, search excerpt only | Report |
| <https://aclanthology.org/L10-1587.pdf> | Transcription methods for consistency, volume and efficiency | search hit; asked for | Yes, page fetched | Report |
| <https://aclanthology.org/L10-1587/> | Transcription Methods for Consistency, Volume and Efficiency - ACL Anthology | search hit | No, search excerpt only | Report |
| <https://aclanthology.org/P18-2004.pdf> | Word Error Rate Estimation for Speech Recognition: e-WER | search hit | No, search excerpt only | Report |
| <https://aclanthology.org/P18-2004/> | Word Error Rate Estimation for Speech Recognition: e-WER - ACL Anthology | search hit | No, search excerpt only | Report |
| <https://aclanthology.org/W10-0716.pdf> | Using the Amazon Mechanical Turk to Transcribe and Annotate Meeting Speech for Extractive ... | search hit | No, search excerpt only | Report |
| <https://arxiv.org/abs/1610.05256> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/abs/1703.02136> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/abs/1708.08615> | Comparing Human and Machine Errors in Conversational Speech Transcription | search hit; asked for | Yes, page fetched | Report |
| <https://arxiv.org/abs/1912.09508> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit | No, search excerpt only | Report |
| <https://arxiv.org/abs/2010.03432> | (2010.03432) WER we are and WER we think we are | search hit | No, search excerpt only | Report |
| <https://arxiv.org/abs/2103.05331> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/abs/2304.00649> | Multilingual Word Error Rate Estimation: e-WER3 | search hit; asked for | Yes, page fetched | Report |
| <https://arxiv.org/abs/2306.12577> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/html/2209.05281v2> | Modeling Dependent Structure for Utterances in ASR Evaluation | search hit | No, search excerpt only | Report |
| <https://arxiv.org/pdf/1912.09508> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit | No, search excerpt only | Report |
| <https://arxiv.org/pdf/1912.09508v2> |  | asked for | Yes, page fetched | Report |
| <https://arxiv.org/pdf/1912.09508v2.pdf> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit | No, search excerpt only | Report |
| <https://doi.org/10.1109/34.655649> | What size test set gives good error rate estimates? | search hit | No, search excerpt only | Report |
| <https://doi.org/10.1109/icassp.1989.266481> | Some statistical issues in the comparison of speech recognition algorithms | search hit | No, search excerpt only | Report |
| <https://doi.org/10.1109/icassp.2004.1326009> | Bootstrap estimates for confidence intervals in ASR performance evaluation | search hit | No, search excerpt only | Report |
| <https://doi.org/10.3389/frai.2026.1829902> | From Black Box to Glass Box: Cross-Model ASR Disagreement to Prioto Review in Ambient AI S... | search hit | No, search excerpt only | Report |
| <https://math.unm.edu/~luyan/stat472572/chapter5.pdf> |  | asked for | Yes, page fetched | Report |
| <https://people.csail.mit.edu/hazen/publications/Interspeech2006-Hazen.pdf> | Automatic Alignment and Error Correction of Human Generated Transcripts for Long Speech Re... | search hit | No, search excerpt only | Report |
| <https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1829902/full> | Frontiers / Cross-model disagreement as a reference-free signal for prioritizing human rev... | search hit | No, search excerpt only | Report |
| <https://www.isca-archive.org/interspeech_2016/pylkkonen16_interspeech.pdf> | Optimizing Speech Recognition Evaluation Using Stratified Sampling | search hit; asked for | Yes, page fetched | Report |
| <https://www.stats.ox.ac.uk/~ripley/StatMethods/Sampling.pdf> | Analysis of Sampling Plans | search hit | No, search excerpt only | Report |
| <http://congres.cran.univ-lorraine.fr/2004/ICASSP_2004/pdfs/0100409.pdf> | BOOTSTRAP ESTIMATES FOR CONFIDENCE INTERVALS IN ASR PERFORMANCE EVALUATION | search hit; asked for | Yes, page fetched | Working notes |
| <http://hdl.handle.net/10251/39552> | Assisted Transcription of Video Lectures | search hit | No, search excerpt only | Working notes |
| <http://labrosa.ee.columbia.edu/~dpwe/papers/GilC89-signif.pdf> | SOME STATISTICAL ISSUES IN THE COMPARISON OF SPEECH RECOGNITION ALGORITHMS | search hit | No, search excerpt only | Working notes |
| <http://www-i6.informatik.rwth-aachen.de/PostScript/InterneArbeiten/Bisani_BootstrapEstimatesForConfidenceIntervalsInASRPerformanceEvaluation_ICASSP_2004.pdf> | { bisani,ney} | search hit | No, search excerpt only | Working notes |
| <http://www.interspeech2020.org/uploadfile/pdf/Mon-2-3-3.pdf> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit | No, search excerpt only | Working notes |
| <https://acl2018.org/paper/898/> | ACL 2018: Word Error Rate Estimation for Speech Recognition: e-WER | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/2020.findings-emnlp.295.pdf> | WER we are and WER we think we are | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/2020.findings-emnlp.295/> | WER we are and WER we think we are - ACL Anthology | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/2022.lrec-1.640.pdf> | Please, Don't Forget the Difference and the Confidence Interval when ... | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/2024.icnlsp-1.15.pdf> | Probing Whisper Predictions for French, English and Persian Transcriptions | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/D19-5907.pdf> | CoSSAT: Code-Switched Speech Annotation Tool | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/N10-1024.pdf> | Cheap, Fast and Good Enough: Automatic Speech Recognition with Non-Expert Transcription | search hit, 2 times | No, search excerpt only | Working notes |
| <https://aclanthology.org/P18-2.pdf> | ACL 2018 The 56th Annual Meeting of the Association for Computational ... | search hit | No, search excerpt only | Working notes |
| <https://aclanthology.org/W11-3407.pdf> | Feasibility of Leveraging Crowd Sourcing for the Creation of a Large Scale Annotated Resou... | search hit | No, search excerpt only | Working notes |
| <https://ai.meta.com/research/publications/statistical-testing-on-asr-performance-via-blockwise-bootstrap/> | Statistical Testing on ASR Performance via Blockwise Bootstrap / Research - AI at Meta | search hit | No, search excerpt only | Working notes |
| <https://api.pageplace.de/preview/DT0400.9781000478235_A41909324/preview-9781000478235_A41909324.pdf> | Sampling; Design and Analysis | search hit | No, search excerpt only | Working notes |
| <https://app.cochat.ai/papers/10.1109/icassp.1989.266481> | Some statistical issues in the comparison of speech recognition algorithms | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2110.15222> | Word-level confidence estimation for RNN transducers | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2202.06881> |  | asked for | Yes, page fetched | Working notes |
| <https://arxiv.org/abs/2301.09633> |  | asked for | Yes, page fetched | Working notes |
| <https://arxiv.org/abs/2404.16743> | Automatic Speech Recognition System-Independent Word Error Rate Estimation | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2601.22326> | Label-Efficient Monitoring of Classification Models via Stratified Importance Sampling | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/abs/2607.04463> | Sampling Bias Compensation for Robust Evaluation of Audio Classification Systems with Part... | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2203.09829v3> | Representative Subset Selection for Efficient Fine-Tuning in Self-Supervised Speech Recogn... | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2502.13446> | Adopting Whisper for Confidence Estimation | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2508.02112v1> | Word Error Rate Definitions and Algorithms for Long-Form Multi-talker Speech Recognition | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2509.07195> | Identifying and Calibrating Overconfidence in Noisy Speech Recognition | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/html/2609.30415> | CLEAR: Online Speech Content Leakage Estimation through Cross-ASR Disagreement | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/pdf/2204.05617> | N/A | search hit | No, search excerpt only | Working notes |
| <https://arxiv.org/pdf/2212.08565> | Automatic Identification of Motivation for Code-Switching in Speech Transcripts | search hit | No, search excerpt only | Working notes |
| <https://augustyniak.ai/publications> | Research & Publications / Łukasz Augustyniak | search hit | No, search excerpt only | Working notes |
| <https://cs.rochester.edu/hci/pubs/pdfs/cc_taccess.pdf> | Accessibility Evaluation of Classroom Captions | search hit | No, search excerpt only | Working notes |
| <https://dataset.et/blog/when-two-models-agree> | When two speech models agree, are they right? We measured it, and our first answer was wro... | search hit | No, search excerpt only | Working notes |
| <https://deepwiki.com/usnistgov/SCTK/4-statistical-analysis-and-reporting> | Statistical Analysis and Reporting / usnistgov/SCTK / DeepWiki | search hit | No, search excerpt only | Working notes |
| <https://digital.lib.washington.edu/server/api/core/bitstreams/07daa0c0-2fbf-49da-9dad-ead1b32f1b15/content> | ASR and Human Recognition Errors: Predictability and Lexical ... | search hit | No, search excerpt only | Working notes |
| <https://discuss.huggingface.co/t/llm-as-a-judge-evaluate-asr/176076/3> | LLM as a Judge - Evaluate ASR - Research - Hugging Face Forums | search hit | No, search excerpt only | Working notes |
| <https://dl.acm.org/doi/10.1109/34.655649> | What Size Test Set Gives Good Error Rate Estimates? / IEEE Transactions on Pattern Analysi... | search hit | No, search excerpt only | Working notes |
| <https://dl.acm.org/doi/full/10.1145/3636513> | Measuring the Accuracy of Automatic Speech Recognition Solutions / ACM Transactions on Acc... | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.1093/hcr/30.3.376> | Interobserver Agreement on First-Stage Conversation Analytic Transcription | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.1109/icassp.2008.4518806> | Efficient computation of confidence intervals forword error rates | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.1109/icassp49660.2025.10890056> | Fast Word Error Rate Estimation Using Self-Supervised Representations for Speech and Text | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.1201/9781003160366-6> | Sampling with Unequal Probabilities | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.1201/9781003228196-6> | Sampling with Unequal Probabilities | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.18653/v1/2021.bppf-1.4> | How Might We Create Better Benchmarks for Speech Recognition? | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.18653/v1/2021.eacl-main.320> | WER-BERT: Automatic WER Estimation with BERT in a Balanced Ordinal Classification Paradigm | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/eurospeech.2001-493> | Comparing the performance of two CSRs: how to determine the significance level of the diff... | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/icslp.2000-918> | Comparing the recognition performance of CSRs: in search of an adequate metric and statist... | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2004-659> | Intertranscriber reliability of prosodic labeling on telephone conversation using toBI | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2005-113> | Variability of automatic speech recognition systems using different features | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2019-3134> | Disfluencies and Human Speech Transcription Errors | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2020-1338> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit, 2 times | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2023-137> | Modeling Dependent Structure for Utterances in ASR Evaluation | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/interspeech.2024-32> | Beyond Levenshtein: Leveraging Multiple Algorithms for Robust Word Error Rate Computations... | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.21437/slate.2011-16> | Improving transcription agreement of non-native English speech corpus transcribed by non-n... | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.32782/tps2663-4880/2025.44.1.38> | ACCENT INFLUENCE ON AUTOMATIC SPEECH RECOGNITION ACCURACY IN INTERPRETING CONTEXTS | search hit | No, search excerpt only | Working notes |
| <https://doi.org/10.48550/arxiv.2211.16319> | Benchmarking Evaluation Metrics for Code-Switching Automatic Speech Recognition | search hit | No, search excerpt only | Working notes |
| <https://drive.uqu.edu.sa/_/maatia/files/Sampling.pdf> | Design and Analysis | search hit | No, search excerpt only | Working notes |
| <https://ebin.pub/sampling-design-and-analysis-3nbsped-9780367279509-9781032130590-9780429298899.html> | Sampling Design and Analysis (3&nbsp;ed.) | search hit | No, search excerpt only | Working notes |
| <https://elmi.hbku.edu.qa/en/publications/word-error-rate-estimation-for-speech-recognition-e-wer/> | Word error rate estimation for speech recognition: E-wer | search hit | No, search excerpt only | Working notes |
| <https://github.com/foundintranslation/Kaldi/blob/master/tools/sctk-2.4.0/doc/sc_stats.1> | tools/sctk-2.4.0/doc/sc stats.1 | search hit | No, search excerpt only | Working notes |
| <https://github.com/qcri/e-wer> | qcri/e-wer | search hit | No, search excerpt only | Working notes |
| <https://github.com/usnistgov/SCTK/> | usnistgov/SCTK | search hit | No, search excerpt only | Working notes |
| <https://github.com/usnistgov/SCTK/blob/master/CHANGELOG> | CHANGELOG | search hit | No, search excerpt only | Working notes |
| <https://github.com/usnistgov/SCTK/blob/master/README.md> | README.md at master · usnistgov/SCTK | search hit | No, search excerpt only | Working notes |
| <https://ieeexplore.ieee.org/document/1326009> | Close Cookie Preferences | search hit | No, search excerpt only | Working notes |
| <https://ieeexplore.ieee.org/document/266481> | Some statistical issues in the comparison of speech recognition algorithms / IEEE Conferen... | search hit | No, search excerpt only | Working notes |
| <https://ieeexplore.ieee.org/document/655649> | What size test set gives good error rate estimates? / IEEE Journals &amp; Magazine / IEEE ... | search hit | No, search excerpt only | Working notes |
| <https://isip.piconepress.com/projects/speech/software/tutorials/production/fundamentals/v1.0/section_04/s04_03_p06.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://lacuna.tiptreesystems.com/work/wer-we-are-and-wer-we-think-we> | WER we are and WER we think we are — Lacuna | search hit | No, search excerpt only | Working notes |
| <https://lrec.elra.info/lrec2010-main-587> | Transcription Methods for Consistency, Volume and Efficiency - LREC 2010 / LREC Proceeding... | search hit | No, search excerpt only | Working notes |
| <https://math.unm.edu/~luyan/stat472572/chapter4.pdf> |  | asked for | Yes, page fetched | Working notes |
| <https://math.unm.edu/~luyan/stat472572/chapter7.pdf> | Stat472/572 Sampling: Design and Analysis | search hit | No, search excerpt only | Working notes |
| <https://math.unm.edu/~luyan/stat472572/stat472572notes.html> | STAT 472/572 Spring 2024 | search hit | No, search excerpt only | Working notes |
| <https://myweirdprompts.com/episode/speech-recognition-confidence-scores-44329/> | Why Speech Recognition Confidence Scores Lie / My Weird Prompts | search hit | No, search excerpt only | Working notes |
| <https://people.sabanciuniv.edu/berrin/cs512/reading/guyon-datasize.pdf> | N/A | search hit | No, search excerpt only | Working notes |
| <https://present5.com/transcription-methods-for-consistency-volume-and-efficiency-meghan/> | Transcription methods for consistency volume and efficiency Meghan | search hit | No, search excerpt only | Working notes |
| <https://pubs.aip.org/asa/jasa/article/152/3/1404/2839004/Evaluation-of-binomial-distribution-estimates-of> | Evaluation of binomial distribution estimates of confidence intervals of speech-recognitio... | search hit | No, search excerpt only | Working notes |
| <https://raw.githubusercontent.com/usnistgov/SCTK/master/doc/sc_stats.htm> |  | asked for | Yes, page fetched | Working notes |
| <https://remeeting.com/images/NIST2000Eval.pdf> | 2000 NIST EVALUATION OF CONVERSATIONAL SPEECH RECOGNITION OVER THE TELEPHONE: ENGLISH AND ... | search hit | No, search excerpt only | Working notes |
| <https://researchr.org/publication/GillickC89> | Some statistical issues in the comparison of speech recognition algorithms - researchr pub... | search hit | No, search excerpt only | Working notes |
| <https://researchr.org/publication/GuyonMSV98> | What Size Test Set Gives Good Error Rate Estimates? - researchr publication | search hit | No, search excerpt only | Working notes |
| <https://scholar.teselagen.com/works/W2166312020/what-size-test-set-gives-good-error-rate-estimates> | What size test set gives good error rate estimates? / TG Scholar | search hit | No, search excerpt only | Working notes |
| <https://scispace.com/pdf/bootstrap-estimates-for-confidence-intervals-in-asr-4a0uu8tnh9.pdf> | Bootstrap estimates for confidence intervals in ASR performance evaluation | search hit | No, search excerpt only | Working notes |
| <https://virtual.2020.emnlp.org/paper_WS-3.2436.html> | EMNLP2020: WER we are and WER we think we are | search hit | No, search excerpt only | Working notes |
| <https://web.archive.org/web/2010/http://www.itl.nist.gov/iad/mig/tests/sigtests/mapsswe.htm> |  | asked for | Asked for, not returned (CONTENT_NOT_CACHED) | Working notes |
| <https://web.archive.org/web/2013/http://www.itl.nist.gov/iad/mig/tests/sigtests/mapsswe.htm> |  | asked for | Yes, page fetched | Working notes |
| <https://web.stanford.edu/~jurafsky/slp3/16.pdf> | 16Automatic Speech Recognition | search hit | No, search excerpt only | Working notes |
| <https://www-i6.informatik.rwth-aachen.de/publications/download/780/KollerOscar--AutomaticSpeechRecognitionIdentificationofAfricanPortuguese--2010.pdf> | Automatic Speech Recognition and Identification of African Portuguese | search hit | No, search excerpt only | Working notes |
| <https://www-i6.informatik.rwth-aachen.de/publications/singlebibtex.php?id=401> | Bibtex | search hit | No, search excerpt only | Working notes |
| <https://www-i6.informatik.rwth-aachen.de/~bisani/bootlog.html> | BootLog - A Utility for Bootstrap Confidence Estimates | search hit | No, search excerpt only | Working notes |
| <https://www.gabormelli.com/RKB/2020_WERWeAreandWERWeThinkWeAre> | 2020 WERWeAreandWERWeThinkWeAre - GM-RKB - Gabor Melli | search hit | No, search excerpt only | Working notes |
| <https://www.isca-archive.org/interspeech_2012/ryu12_interspeech.pdf> | Comparing transcription agreement on non-native English speech corpus between native and n... | search hit | No, search excerpt only | Working notes |
| <https://www.isca-archive.org/interspeech_2016/pylkkonen16_interspeech.html> | ISCA Archive - Optimizing Speech Recognition Evaluation Using Stratified Sampling | search hit | No, search excerpt only | Working notes |
| <https://www.isca-archive.org/interspeech_2019/mdhaffar19_interspeech.pdf> | Qualitative Evaluation of ASR Adaptation in a Lecture Context: Application to the PASTEL C... | search hit | No, search excerpt only | Working notes |
| <https://www.isca-archive.org/interspeech_2020/liu20c_interspeech.html> | ISCA Archive - Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit, 2 times | No, search excerpt only | Working notes |
| <https://www.isca-archive.org/interspeech_2020/liu20c_interspeech.pdf> | Statistical Testing on ASR Performance via Blockwise Bootstrap | search hit | No, search excerpt only | Working notes |
| <https://www.kiphub.com/paper/61e5052aff411005e4f63aee> | Some statistical issues in the comparison of speech recognition algorithms / Free PDF Down... | search hit | No, search excerpt only | Working notes |
| <https://www.kiphub.com/paper/61e50e9f4a3790413ef64024> | Bootstrap estimates for confidence intervals in ASR performance evaluation / Free PDF Down... | search hit | No, search excerpt only | Working notes |
| <https://www.lanfanshu.com/paper/61e5052aff411005e4f63aee> | Some statistical issues in the comparison of speech recognition algorithms(PDF) - 懒翻书学术 | search hit | No, search excerpt only | Working notes |
| <https://www.lrec-conf.org/proceedings/lrec2010/summaries/849.html> | LREC 2010 Proceedings | search hit | No, search excerpt only | Working notes |
| <https://www.maths.usyd.edu.au/u/jchan/STAT3014/sur15_1_sol.pdf> | SydU STAT3014 (2015) Second semester Dr. J. Chan | search hit | No, search excerpt only | Working notes |
| <https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/2010-ICASSP-WordConfidence.pdf> | WORD CONFIDENCE CALIBRATION USING A MAXIMUM ENTROPY MODEL WITH CONSTRAINTS ON CONFIDENCE A... | search hit | No, search excerpt only | Working notes |
| <https://www.research.ed.ac.uk/en/publications/word-error-rate-estimation-for-speech-recognition-e-wer/> | Word Error Rate Estimation for Speech Recognition: e-WER | search hit | No, search excerpt only | Working notes |
| <https://www.researchgate.net/publication/220182712_What_size_test_set_gives_good_error_rate_estimates> | (PDF) What size test set gives good error rate estimates? | search hit | No, search excerpt only | Working notes |
| <https://www.researchgate.net/publication/4087402_Bootstrap_estimates_for_confidence_intervals_in_ASR_performance_evaluation> | (PDF) Bootstrap estimates for confidence intervals in ASR ... | search hit | No, search excerpt only | Working notes |
| <https://www.sciweavers.org/publications/what-size-test-set-gives-good-error-rate-estimates> | What Size Test Set Gives Good Error Rate Estimates? / Sciweavers | search hit | No, search excerpt only | Working notes |
| <https://www.speechdata.ai/blog/inter-annotator-agreement-speech> | Inter-Annotator Agreement in Speech Data: Kappa, Alpha and WER / SpeechData.ai | search hit | No, search excerpt only | Working notes |
| <https://www.studocu.com/row/document/jomo-kenyatta-university-of-agriculture-and-technology/business-information-technology/wer-2018-estimating-word-error-rate-in-speech-recognition/136432292> | WER-2018: Estimating Word Error Rate in Speech Recognition - Studocu | search hit | No, search excerpt only | Working notes |
| <https://www.tandfonline.com/doi/abs/10.1080/10570319609374534> | A preliminary examination of conversation analytic techniques: Rates of inter‐transcriber ... | search hit | No, search excerpt only | Working notes |
| <https://www.taylorfrancis.com/books/mono/10.1201/9780429296284/sampling-sharon-lohr> | Sampling / Design and Analysis / Sharon L. Lohr / Taylor & Francis eBo | search hit | No, search excerpt only | Working notes |
