# Every link the research tools returned

This lists **everything** the search and page-reading tools returned or were asked for in this research, including links nobody opened. A list of the sources a report used is a different thing.

Built by `link_audit.py` from the saved tool calls of session `76ae7328-8e64-45b8-93c0-e978e81550fd`. Those records are on the machine that ran the research, so this page cannot be rebuilt without them.

**123 distinct links; 52 were opened.** A link returned but not opened was not judged worthless. Nobody looked.

## What the columns mean

- **How it reached us.** *Search hit*: a search returned it. *Asked for*: a page fetch was sent for it. *Downloaded*: fetched by a shell command.
- **Opened.** A search hit that was never fetched was seen only as the excerpt the search returned. *Page fetched* means the tool returned text for that address. It does not mean the text was the page that was wanted, or that it was read: the source list says that.
- **Recorded in.** *Report*: the link, or its paper number, is named in the report. *Working notes*: named only in working notes. *Nowhere else*: written down nowhere but here.

## Counts

| Agent | Searches (distinct) | Links returned by searches | Distinct links | Opened | Asked for, not returned | Named in the report | In working notes only | Nowhere else |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Main session | 0 (0) | 0 | 8 | 8 | 0 | 8 | 0 | 0 |
| AWS branch G: Bedrock evals | 7 (7) | 48 | 68 | 26 | 0 | 18 | 32 | 18 |
| AWS branch H: human review, Transcribe | 6 (6) | 42 | 53 | 24 | 0 | 17 | 20 | 16 |
| **All** | 13 (13) | 90 | 123 | 52 | 0 | 37 | 52 | 34 |

6 link(s) were met by more than one agent, so the rows add up to more than the total. The total counts each link once.

## What is not listed

- **Links that only appear inside the text of a page that was read**, such as menus, reference lists and footers.
- **Downloads whose address a script built from a variable.** Name those sources in the report by hand.
- **Two addresses for one paper are two rows**, unless both carry the paper's number.

## Main session

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/> |  | asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/transcribe/pricing/> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-based-evaluators.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation-dataset.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-batch.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.md> |  | downloaded | Yes, downloaded | Report |

## AWS branch G: Bedrock evals

Searches sent, in order:

1. AWS documentation page for Amazon Bedrock AgentCore Evaluations: built-in evaluators, custom evaluators, online evaluation and on-demand evaluation of agent traces
2. Amazon Bedrock Evaluations documentation: evaluate with your own inference responses (bring your own inference), prompt dataset format, custom metrics, LLM-as-a-judge, human-based evaluation
3. Amazon SageMaker AI managed MLflow documentation: MLflow tracking server versions supported, serverless MLflow app, pricing, MLflow 3 support
4. SageMaker Clarify foundation model evaluation documentation and the open-source aws/fmeval library: evaluation algorithms list, custom dataset with model outputs already included, word error rate
5. Amazon Bedrock AgentCore developer guide "Custom code-based evaluator" AWS Lambda function input event schema and response format
6. Amazon Bedrock feature support by AWS Region model evaluation "Asia Pacific (Mumbai)" site:docs.aws.amazon.com
7. Amazon SageMaker AI GenAI evaluation documentation: offline evaluation job on a test dataset with custom scorers as AWS Lambda functions and custom metrics aggregator code, pre-generated responses

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://aws.amazon.com/about-aws/whats-new/2026/03/agentcore-evaluations-generally-available/> | Amazon Bedrock AgentCore Evaluations is now generally available - AWS | search hit | No, search excerpt only | Report |
| <https://aws.amazon.com/bedrock/agentcore/pricing/> | Amazon Bedrock AgentCore Pricing - AWS | search hit; asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/bedrock/pricing/> |  | asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/blogs/aws/accelerate-ai-development-using-amazon-sagemaker-ai-with-serverless-mlflow/> | Accelerate AI development using Amazon SageMaker AI with serverless MLflow / AWS News Blog | search hit | No, search excerpt only | Report |
| <https://aws.amazon.com/blogs/machine-learning/use-custom-metrics-to-evaluate-your-generative-ai-application-with-amazon-bedrock/> | Use custom metrics to evaluate your generative AI application with Amazon Bedrock / Artifi... | search hit | No, search excerpt only | Report |
| <https://aws.amazon.com/sagemaker/ai/pricing/> | Amazon SageMaker AI Pricing Overview and Free Tier - AWS | search hit, 2 times; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-based-evaluators.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-evaluations.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations-cross-region-inference.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-jobs-management-create-human.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-judge.html> | Create a prompt dataset for a model evaluation job that uses a model as judge - Amazon Bed... | search hit; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_ai-opt-out.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_ai-opt-out_all.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-auto-lib-custom.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation-how-it-works.md> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.md> |  | asked for | Yes, page fetched | Report |
| <https://raw.githubusercontent.com/aws/fmeval/v1.2.3/src/fmeval/eval_algorithms/general_semantic_robustness.py> |  | asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/about-aws/whats-new/2024/06/amazon-sagemaker-mlflow-capability/> | Amazon SageMaker now offers a fully managed MLflow Capability | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/build-custom-code-based-evaluators-in-amazon-bedrock-agentcore/> | Build custom code-based evaluators in Amazon Bedrock AgentCore / Artificial Intelligence | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/evaluate-models-or-rag-systems-using-amazon-bedrock-evaluations-now-generally-available/> | Evaluate models or RAG systems using Amazon Bedrock Evaluations – Now generally available ... | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/migrate-mlflow-tracking-servers-to-amazon-sagemaker-ai-with-serverless-mlflow/> | Migrate MLflow tracking servers to Amazon SageMaker AI with serverless MLflow / Artificial... | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/streamlining-generative-ai-development-with-mlflow-v3-10-on-amazon-sagemaker-ai/> | Streamlining generative AI development with MLflow v3.10 on Amazon SageMaker AI / Artifici... | search hit | No, search excerpt only | Working notes |
| <https://docs.amazonaws.cn/en_us/sagemaker/latest/dg/genai-evaluation-evaluators.md> | Create Evaluators | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_Evaluate.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-evaluators-overview.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/create-evaluator.html> | Create evaluator - Amazon Bedrock AgentCore | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/create-online-evaluations.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/cross-region-inference.html> | Cross-region inference in Amazon Bedrock AgentCore Memory, Policy ... | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/custom-evaluators.html> | Custom evaluators - Amazon Bedrock AgentCore | search hit; asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations.html> | Evaluate agent performance with Amazon Bedrock AgentCore Evaluations - Amazon Bedrock Agen... | search hit; asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluators.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/how-it-works-evaluations.html> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation-data-management.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation-judge.html> | Evaluate model performance using another LLM as a judge - Amazon Bedrock | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation-support.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-custom-human.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-custom.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-auto-lib.html> | Use the fmeval library to run an automatic evaluation | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-get-started.html> | Get started with model evaluations - Amazon SageMaker AI | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-overview.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation-dataset.html> | Prepare an evaluation dataset - Amazon SageMaker AI | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation.md> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-app-setup.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-track-experiments.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/model-customize-evaluation-preset-custom-scorers.html> | Evaluate with Preset and Custom Scorers - Amazon SageMaker AI | search hit | No, search excerpt only | Working notes |
| <https://github.com/aws/fmeval/> | aws/fmeval | search hit | No, search excerpt only | Working notes |
| <https://github.com/aws/fmeval/releases> |  | asked for | Yes, page fetched | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/evaluate-large-language-models-for-quality-and-responsibility/> | Evaluate large language models for quality and responsibility / Artificial Intelligence | search hit | No, search excerpt only | Nowhere else |
| <https://aws.amazon.com/blogs/machine-learning/evaluate-models-with-the-amazon-nova-evaluation-container-using-amazon-sagemaker-ai/> | Evaluate models with the Amazon Nova evaluation container using Amazon SageMaker AI / Arti... | search hit | No, search excerpt only | Nowhere else |
| <https://aws.github.io/fmeval/fmeval/eval_algorithms.html> | fmeval.eval algorithms API documentation | search hit | No, search excerpt only | Nowhere else |
| <https://deepwiki.com/aws/bedrock-agentcore-sdk-python/6.4-custom-code-based-evaluators> | Custom Code-Based Evaluators / aws/bedrock-agentcore-sdk-python / DeepWiki | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_LambdaEvaluatorConfig.html> | LambdaEvaluatorConfig - Amazon Bedrock AgentCore Control Plane | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html> | Supported AWS Regions - Amazon Bedrock AgentCore | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-evaluators-overview.html> | N/A | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-based-evaluators.html> | Custom code-based evaluator - Amazon Bedrock AgentCore | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/advanced-prompt-optimization-quotas.html> | Supported Regions, models, and quotas - Amazon Bedrock | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-regions.html> | Supported AWS Regions - Amazon Bedrock | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html> | Supported models and Regions for Amazon Bedrock knowledge bases | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-built-in-metrics.html> | Create a model evaluation job using built-in metrics | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-jobs-management-create-human.html> | N/A | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets.html> | Use prompt datasets for model evaluation in Amazon Bedrock - Amazon Bedrock | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-auto-lib-custom.html> | N/A | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html> | Accelerate generative AI development using managed MLflow on Amazon SageMaker AI - Amazon ... | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/model-customize-evaluation-types.html> | Evaluation types and Job Submission - Amazon SageMaker AI | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/aws/fmeval/tree/main/src/fmeval/eval_algorithms> | fmeval/src/fmeval/eval algorithms at main · aws/fmeval · GitHub | search hit | No, search excerpt only | Nowhere else |

## AWS branch H: human review, Transcribe

Searches sent, in order:

1. AWS documentation page on SageMaker Ground Truth annotation consolidation: number of workers per data object, custom post-annotation Lambda, worker responses kept with workerId
2. Amazon Transcribe developer guide supported languages table with Odia, Bengali, Hindi, English (India) and language identification, custom vocabulary columns
3. "Voice of India" benchmark speech recognition Indian languages Odia word error rate comparison of commercial ASR systems including Amazon Transcribe
4. Amazon SageMaker Ground Truth pricing page price per labeled object first 50,000 objects per month private workforce and Ground Truth Plus
5. AWS announcement June 30 2026 SageMaker Ground Truth and Augmented AI no longer open to new customers: who counts as an existing customer, cutoff date, recommended alternatives
6. AWS example of a Ground Truth or Augmented AI custom worker task template for audio transcription review with an audio player and text input (crowd-html-elements, liquid)

| Link | Title as returned | How it reached us | Opened | Recorded in |
|---|---|---|---|---|
| <https://arxiv.org/html/2604.19151> | Voice of India: A Large-Scale Benchmark for Real-World Speech Recognition in India | search hit | No, search excerpt only | Report |
| <https://arxiv.org/html/2604.19151v4> | Voice of India: A Large-Scale Benchmark for Real-World Speech Recognition in India | search hit; asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/> | AWS Service Availability Updates - AWS | search hit; asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/augmented-ai/pricing/> |  | asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/sagemaker/ai/pricing/> | Amazon SageMaker AI Pricing Overview and Free Tier - AWS | search hit; asked for | Yes, page fetched | Report |
| <https://aws.amazon.com/transcribe/pricing/> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/accounts/latest/reference/opt-out-ai-data-use.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/general/latest/gr/transcribe.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_HumanTaskConfig.html> | HumanTaskConfig - Amazon SageMaker | search hit; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-annotation-consolidation.html> | Annotation consolidation | search hit; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-custom-templates-step2.html> | Creating a custom worker task template - Amazon SageMaker AI | search hit; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-data-output.html> | Labeling job output data - Amazon SageMaker AI | search hit; asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-workforce-create-private-oidc.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-workforce-private.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/transcribe/latest/dg/how-input.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/transcribe/latest/dg/opt-out.html> |  | asked for | Yes, page fetched | Report |
| <https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html> | Supported languages and language-specific features - Amazon Transcribe | search hit; asked for | Yes, page fetched | Report |
| <https://artpark-voi-report.joshtalks.com/> | Artpark IISC VOI Eval | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/improving-speech-to-text-transcripts-from-amazon-transcribe-using-custom-vocabularies-and-amazon-augmented-ai/> | Improving speech-to-text transcripts from Amazon Transcribe using custom vocabularies and ... | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/sagemaker-ai/groundtruth/faqs/> | Amazon SageMaker Ground Truth FAQs | search hit; asked for | Yes, page fetched | Working notes |
| <https://aws.amazon.com/sagemaker/ai/features/> | Machine Learning Service - Amazon SageMaker AI Features - AWS | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/sagemaker/groundtruth/pricing/> |  | asked for | Yes, page fetched | Working notes |
| <https://aws.amazon.com/transcribe/faqs/> | Amazon Transcribe FAQs – Amazon Web Services (AWS) | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/pdfs/transcribe/latest/dg/transcribe-dg.pdf> | Amazon Transcribe - Developer Guide | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/a2i-custom-templates.html> | N/A | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/a2i-use-augmented-ai-a2i-human-review-loops.html> | N/A | search hit; asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/gtp.html> |  | asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-custom-templates-step3-lambda-requirements.html> | Using pre-annotation and post-annotation Lambda functions - Amazon SageMaker AI | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-ui-template-crowd-text-area.html> | crowd-text-area | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms.html> | N/A | search hit, 2 times; asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/transcribe/latest/APIReference/API_StartTranscriptionJob.html> | StartTranscriptionJob - Amazon Transcribe | search hit | No, search excerpt only | Working notes |
| <https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-batch.html> | N/A | search hit; asked for | Yes, page fetched | Working notes |
| <https://docs.aws.amazon.com/transcribe/latest/dg/limits-guidelines.html> |  | asked for | Yes, page fetched | Working notes |
| <https://github.com/aws-samples/amazon-sagemaker-ground-truth-task-uis/blob/master/audio/audio-transcription.liquid.html> | audio/audio-transcription.liquid.html at master · aws-samples/amazon-sagemaker-ground-trut... | search hit | No, search excerpt only | Working notes |
| <https://voiceofindia.ai/stt> | voiceofindia.ai — STT Leaderboard | search hit | No, search excerpt only | Working notes |
| <https://voiceofindiablogs.ai.joshtalks.com/> | Voice of India — Building India's National ASR Benchmark | search hit | No, search excerpt only | Working notes |
| <https://aws.amazon.com/blogs/machine-learning/improve-transcription-accuracy-of-customer-agent-calls-with-custom-vocabulary-in-amazon-transcribe/> | Improve transcription accuracy of customer-agent calls with custom vocabulary in Amazon Tr... | search hit | No, search excerpt only | Nowhere else |
| <https://aws.amazon.com/sagemaker-ai/groundtruth/pricing/> | Amazon SageMaker Ground Truth pricing | search hit | No, search excerpt only | Nowhere else |
| <https://aws.amazon.com/sagemaker/pricing/> | SageMaker pricing | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/boto3/latest/reference/services/transcribe/client/start_transcription_job.html> | start transcription job - Boto3 1.43.33 documentation | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/cli/latest/reference/transcribe/start-transcription-job.html> | start-transcription-job — AWS CLI 2.35.15 Command Reference | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_AnnotationConsolidationConfig.html> | AnnotationConsolidationConfig - Amazon SageMaker | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/a2i-get-started-console.html> | N/A | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-create-labeling-job-api.html> | Create a Labeling Job (API) | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-custom-templates-step3.html> | Processing data in a custom labeling workflow with AWS Lambda - Amazon SageMaker AI | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-data-labeling.html> | N/A | search hit | No, search excerpt only | Nowhere else |
| <https://docs.aws.amazon.com/sagemaker/latest/dg/sms-ui-template-reference.html> | Crowd HTML Elements Reference - Amazon SageMaker AI | search hit | No, search excerpt only | Nowhere else |
| <https://github.com/aws-samples/amazon-a2i-sample-jupyter-notebooks/blob/master/A2I-Video-Transcription-with-Amazon-Transcribe.ipynb> | A2I-Video-Transcription-with-Amazon-Transcribe.ipynb | search hit | No, search excerpt only | Nowhere else |
| <https://huggingface.co/bodhan-ai/indic-transcribe-core> | bodhan-ai/indic-transcribe-core · Hugging Face | search hit | No, search excerpt only | Nowhere else |
| <https://pages.awscloud.com/rs/112-TZM-766/images/2018_1201-MCL_Slide-Deck.pdf> | SageMaker Ground Truth | search hit | No, search excerpt only | Nowhere else |
| <https://signal.joshtalks.com/> | Signal — by Josh Talks | search hit | No, search excerpt only | Nowhere else |
| <https://voireport2345235.ai.joshtalks.com/> | How Well Does Transcribe | search hit | No, search excerpt only | Nowhere else |
