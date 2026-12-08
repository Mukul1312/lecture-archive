# Which AWS services could serve this evaluation (2026-12-07)

**The question.** On 6 December Mukul came across Amazon Bedrock AgentCore and AWS's
machine-learning services, and asked on 7 December for them to be researched before the
evaluation build starts. Could any of them be part of this archive's evaluation, and does any
change the route already agreed (our own results layer, a local app, two second viewers)?

**Scope.** AWS as it bears on the evaluation. AWS for compute, storage and hosting is a separate
record, `docs/aws-evaluation/`, whose stated reason for looking at AWS at all is learning it for
career value. That reason is weighed here too.

**How it was done.** Two research branches read AWS's own pages with Exa and Firecrawl on
7 December 2026. The claims that decide each verdict were then read again by the parent session.
Nothing was run. No AWS account was opened or used.

## The answer

**No AWS service can be the evaluation, and none changes the build route.** Eight services were
checked. None takes audio as something to evaluate, none computes a word error rate for speech,
and none documents an interval, a comparison of two systems on the same items, or anything
counted by lecture.

1. **AgentCore evaluates agents, and this system has none.** Its evaluator accepts only the
   recorded steps of an agent's session, and returns one label and one optional number per
   session, step or tool call. A transcript scored word by word has nowhere to go.
2. **The human-review services are closed to new customers.** SageMaker Ground Truth and
   Amazon A2I stopped accepting new customers on 30 July 2026, and Ground Truth Plus ended on
   30 June 2026. Their design is still the best written-down model for the thing this
   evaluation lacks most: a second reviewer who answers blind.
3. **Amazon Transcribe has no Sanskrit, and cannot mix Bengali into an English job.** It could
   join the bake-off as one more English system, and it is worth one measured trial on Odia. By
   default it keeps submitted audio and uses it to improve the service, so the opt-out has to
   come before the first job.
4. **The evaluation services are built around prompting a model.** Bedrock Evaluations,
   SageMaker's new GenAI Evaluation and SageMaker Clarify all send prompts to a model and score
   the replies. Stored transcripts can reach only a language-model judge or people rating text,
   and ADR-0017 keeps a judge out of the headline figure.
5. **SageMaker's managed MLflow is the one piece that fits, as a side tool.** It would hold the
   record of each scoring run. It adds no scoring and no statistics, and there is nothing to log
   until the results layer exists. It is also the cheapest real AWS exercise of the eight.

## The eight services in plain words

| Service | What it is for | State on 7 December 2026 |
|---|---|---|
| Amazon Bedrock AgentCore | Running AI agents: hosting them, giving them memory and tools, signing them in, watching and evaluating them | Evaluation part generally available since 31 March 2026 (search excerpt). Evaluation over a dataset still in preview |
| Amazon Bedrock Evaluations | Scoring a language model's replies to a set of prompts, by formula, by a judging model, or by people | Generally available |
| SageMaker AI GenAI Evaluation | The same idea inside SageMaker, with your own scoring code allowed | Documented; launch date not found |
| SageMaker Clarify and `fmeval` | An older model-evaluation feature and its open-source library | Closed to new customers since 30 July 2026. Library last released July 2025 |
| SageMaker managed MLflow | MLflow, the open-source run tracker, hosted by AWS | Generally available. A serverless form since December 2025 |
| SageMaker Ground Truth | Giving items to human workers to label, several workers per item | Closed to new customers since 30 July 2026 |
| Ground Truth Plus | The same, done by AWS's own staff | Ended 30 June 2026 |
| Amazon A2I | Sending one model output at a time to a person for review | Closed to new customers since 30 July 2026 |
| Amazon Transcribe | Speech to text | Generally available, 112 language rows |

The same announcement of 30 June 2026 moved the older Bedrock Agents product into maintenance
under the name "Agents Classic". AgentCore is the current one.

## Against what the evaluation needs

| Service | Scores outputs made elsewhere, with our own code | Audio | Intervals or paired comparison | Open to a new customer | Verdict |
|---|---|---|---|---|---|
| AgentCore Evaluations | Only if a transcript were disguised as an agent's session | No | None found | Yes | Not relevant |
| Bedrock Evaluations | Only for a judging model or human raters. Formula-based jobs always call a model | No | None found | Yes | A labelled side figure at most |
| SageMaker GenAI Evaluation | Own scoring and own totals are allowed, but the dataset is prompts sent to a model | No | Own code only | Not found | Not relevant as documented |
| Clarify and `fmeval` | The library accepts stored outputs, then scores question answering, summaries and classification | No | A mean only | No | Not relevant |
| Managed MLflow | It stores what our scorer computes | Stores files | Only what open-source MLflow has | Yes | Side tool |
| Ground Truth, A2I | Not a scorer. Human review, 1 to 9 workers per item | Custom page with an audio player | No agreement figure | No | A design to copy |
| Transcribe | Not a scorer. A recogniser | It is the input | Not applicable | Yes | A bake-off candidate |

## Service by service

Each line says who read the page and how. "Checked" means the parent session read the page
again after the branch. "Excerpt" means a search result's text only. Source numbers are in
[the sources](#sources).

### Bedrock AgentCore

- A code evaluator is an AWS Lambda function. Its input is `evaluationInput.sessionSpans`, "the
  session spans to evaluate", with a 6 MB limit. Its reply is one required `label`, an optional
  `value` and an optional `explanation`. The levels are session, trace and tool call
  (G7, checked).
- The built-in evaluators are judging models. Run from Mumbai they use inference in any
  commercial Region (G9, branch read in full).
- Results are written to the account's own CloudWatch logs (G2, G4, branch).
- The pricing page gives two different token prices for the built-in evaluators, nine times
  apart (G2, branch).
- No human review and no statistics were found on the pages read.

### Bedrock Evaluations

- An automatic job's dataset has three keys, `prompt`, `referenceResponse` and `category`, at
  most 1,000 prompts, and "Model will be invoked for every such record" (G18, checked).
- Its metric table lists "Word error rate" under robustness for general text generation
  (G18, checked). It measures how a text model's reply changes when the prompt is disturbed. It
  is not a speech measure.
- Stored replies are accepted by the judging-model and human-rater kinds of job (G14, G15,
  branch read in full). A custom metric is a prompt for the judge, not code (G22, excerpt, from
  May 2025).
- Human rating uses a private team, several workers per prompt, and keeps every rating. The
  workers see text. It costs $0.21 per completed task (G14, G19, branch).

### SageMaker GenAI Evaluation

- It allows a built-in evaluator, a judge prompt, or "your own scoring code" in a Lambda
  function, and custom code that combines the per-record scores (G31, G26, branch).
- Its dataset "holds the prompts that a job sends to the candidate model, and optionally the
  reference answers" (G45, read in full by the parent). In every listed format the `response`
  or `completion` field is the reference answer. No field for an already-produced output was
  found.
- One sentence elsewhere says a job runs "a model or a set of responses" (G31, branch). The
  dataset page does not show how.

### SageMaker Clarify and `fmeval`

- Clarify is on the list of SageMaker features closed to new customers from 30 July 2026
  (H23, checked).
- The library accepts stored outputs through `model_output_location` (G27, branch read in
  full). Its measures are for question answering, summaries, classification, toxicity and
  robustness, averaged by a mean (G29, one source file read by the branch).

### SageMaker managed MLflow

- The serverless form, an "MLflow App", runs MLflow 3.16 and is available in Mumbai. A new App
  is "automatically updated to the latest supported version" (G25, checked).
- The older form, a Tracking Server, stops at MLflow 3.0 (G25, checked). It costs $0.60 an
  hour at the smallest size (G26, branch read that part).
- For a Tracking Server, the run records are "hosted in the SageMaker AI service account" and
  only the files are in a bucket in your own account (G25, checked). The page does not restate
  this for Apps.
- An App was announced at no additional cost in December 2025 (G35, excerpt). The current
  pricing page does not mention Apps.
- [Another evaluation project's research](insights-from-another-evaluation-2026-12-07.md) found that
  open-source MLflow 3.18 is the only tracker with paired tests. Whether those exist in 3.16 was
  not checked.

### Ground Truth, Ground Truth Plus and A2I

- "Services moving to maintenance will no longer be accessible to new customers starting July
  30, 2026." The list under SageMaker AI names A2I, Clarify, Ground Truth and Mechanical Turk.
  Ground Truth Plus is "no longer available as of June 30, 2026" (H23, checked).
- There is no built-in audio task. A custom page is HTML and JavaScript (H4, H10, branch read in
  full).
- `NumberOfHumanWorkersPerDataObject` runs from 1 to 9 (H10, branch read in full).
- Each answer is stored with a worker id, the time it was accepted, the time it was submitted
  and the seconds spent (H7, branch read the first part of the page).
- Workers sign in through a private workforce, by Amazon Cognito or your own identity provider.
  The output holds ids, not names (H8, H9, branch).
- No agreement figure is computed. Whether one worker can see another's answer is not stated
  (H2, H7, branch).
- The price is $0.08 per reviewed object for the first 50,000 a month, whoever does the
  reviewing (H6, H17, branch).

### Amazon Transcribe

- The language table has these rows (H11, branch read in full; the four rows and the absence of
  Sanskrit checked by the parent in a downloaded copy):

    | Language | Code | Batch and streaming | Custom language model |
    |---|---|---|---|
    | English, Indian | `en-IN` | Both | No |
    | Hindi, Indian | `hi-IN` | Both | Batch |
    | Bengali | `bn-IN` | Both | No |
    | Odia | `or-IN` | Both | No |
    | Sanskrit | no row | | |

- One job can follow speakers who "change languages mid-conversation" only among a fixed list.
  The list has `en-IN`, `hi-IN`, Tamil and Telugu. It has no `bn-IN` and no `or-IN`
  (H12, checked).
- If the language hints given do not match the audio, it "selects the closest language match"
  and produces a transcript in that language (H12, checked).
- A file may be 8 hours and 2 GB (H16, branch). A lecture fits unsplit.
- Every word carries a start time, an end time and a confidence (H19, branch).
- "Batch transcription is priced at $0.006 per minute" in the US East example (H14, checked in
  the first part of the page). The rate for Mumbai was not captured.
- By default the service stores audio and uses it for service improvement, possibly in another
  Region. The opt-out is an AWS Organizations policy or a switch in AWS Settings (H15, H20,
  branch read in full).
- One independent benchmark covers Odia: Voice of India, by Josh Talks with authors from IIT
  Madras, April 2026 (H18, read in full by the branch; a third party). On Odia it scores Amazon
  Transcribe 17.9, fourth of eleven, behind Sarvam Audio at 14.0. The figure is a lenient score
  that forgives spelling variants, on short telephone utterances. It says little about a
  lecture.
- Amazon Transcribe was not found among the systems of this archive's nine-system bake-off. The
  Odia research already lists it as never profiled.

## What it would cost

Prices are from pages dated 1 to 4 December 2026, in US dollars, for a US Region.

| Use | Arithmetic | Cost |
|---|---|---|
| Transcribe on the ten review lectures, 5 to 15 hours | 300 to 900 minutes × $0.006 | $1.80 to $5.40 |
| Transcribe on 100 hours | 6,000 minutes × $0.006 | $36 |
| An MLflow App | Announced as no additional cost | Not confirmed on the pricing page |
| An MLflow Tracking Server left running | $0.60 × 730 hours | About $438 a month |
| Ground Truth, 10,000 stops reviewed twice | 10,000 × $0.08, if billed per object | $800, and only for an existing customer |
| Bedrock human rating, 1,000 text items | 1,000 × $0.21 | $210 |

The first 60 minutes of Transcribe each month are free for twelve months.

## Where the data would go

- **Rule 9 of the build plan says nothing leaves this machine.** That rule is about the
  evaluation screens. The review itself already runs in a Google Cloud project. Any AWS service
  would be a second cloud holding private audio or results, and that is a new decision.
- **Transcribe** keeps and uses audio by default (above).
- **AgentCore's results sit in CloudWatch**, which is on AWS's list of services that may use
  customer content for improvement unless opted out. Bedrock, AgentCore and SageMaker AI are not
  on that list (G32, G33, branch). What their absence means was not confirmed in AWS's service
  terms.
- **Managed MLflow** holds run names, parameters and figures on AWS's side.

## What is worth taking

1. **The Ground Truth design, for a blind second-review mode in our own review app.** One
   setting for how many reviewers see an item. Every raw answer kept unmerged under an opaque
   reviewer id, with the times and the seconds spent. Merging as a separate, later step. Names
   held only by the sign-in provider. Two things it does not give us: an agreement figure, and a
   stated promise that reviewers cannot see each other's answers. Both would be ours to build
   and to state.
2. **Transcribe as one more system in the bake-off, on the English track only**, and one
   measured Odia trial. Either needs an AWS account, the opt-out set first, and Mukul's word that
   the audio may go there.
3. **An MLflow App as a learning exercise, after the results layer exists.** Before that there
   is nothing to log.
4. **AgentCore on a real agent, somewhere else.** It needs an agent to host and to evaluate.
   This archive's pipeline is not one.

## How this sits with the earlier AWS record

`docs/aws-evaluation/` judges each kind of resource twice: on merit, and on what it teaches. By
that method, AWS's evaluation and machine-learning services are a no on merit for this
evaluation. On learning, two small exercises are real and cheap: a Transcribe trial and an
MLflow App. AgentCore has the most to teach and nothing here to practise on.

## Decisions that are Mukul's

- Whether private lecture audio may be sent to Amazon Transcribe for a bake-off run or an Odia
  trial.
- Whether an MLflow App is wanted, as a learning exercise, once there are scoring runs to
  record.
- Whether the review app gets a blind second-review mode. This was already open: the
  requirements say no stop is reviewed twice.
- Whether his AWS account counts as an existing customer of Ground Truth. That was not checked,
  and it matters only if a bought tool is preferred to our own app.

## What is not validated

- **Nothing was run.** Every statement is what AWS's pages say, or what a third party reports.
- **The parent re-read six pages in full and checked two more in part.** The other statements
  rest on the two branches' reads, which are labelled.
- **Prices are for a US Region.** The Mumbai rate for Transcribe did not load. Its prose speaks
  of tiers while its example gives one flat rate. Check AWS's calculator before budgeting.
- **The AgentCore pricing page contradicts itself** on the token price of built-in evaluators.
- **Whether SageMaker GenAI Evaluation can take stored outputs** is unsettled: one sentence
  says so, the dataset page shows no way.
- **Whether Bedrock's custom metrics can be code** rests on a blog of May 2025.
- **Custom vocabulary for Bengali and Odia in Transcribe** rests on a search excerpt.
- **Whether Ground Truth bills $0.08 per object or per review** is not stated for several
  reviewers. A2I's own example bills per object.
- **How Transcribe does on these lectures is unknown.** No independent figure for Indian
  English was found.
- **A2I was read only for its state, purpose and price.**
- **AWS's recommended replacements for the closed services were not read.**

## Sources

All read on 7 December 2026. The branches' full notes, with a quotation and a place for every
claim, are working records kept outside the published pages
(`data/reference/analysis/evaluation-research-2026-12-07/`).

| No. | Page | Read |
|---|---|---|
| G2 | [Amazon Bedrock AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/), dated 1 December 2026 | Branch, in full |
| G3 | [AgentCore Evaluations is now generally available](https://aws.amazon.com/about-aws/whats-new/2026/03/agentcore-evaluations-generally-available/), 31 March 2026 | Excerpt |
| G4 | [AgentCore: dataset evaluation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-evaluations.md) | Branch, in full |
| G7 | [AgentCore: custom code-based evaluator](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-based-evaluators.md) | Branch and parent, in full |
| G9 | [AgentCore Evaluations: cross-Region inference](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations-cross-region-inference.md) | Branch, in full |
| G14 | [Bedrock: create a human-based model evaluation job](https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-jobs-management-create-human.md) | Branch, in full |
| G15 | [Bedrock: prompt dataset for a judge job](https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-judge.html) | Branch, in full |
| G18 | [Bedrock: prompt datasets for model evaluation](https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets.md) | Branch and parent, in full |
| G19 | [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/), dated 4 December 2026 | Branch, the model-evaluation parts |
| G22 | [Custom metrics with Amazon Bedrock](https://aws.amazon.com/blogs/machine-learning/use-custom-metrics-to-evaluate-your-generative-ai-application-with-amazon-bedrock/), 6 May 2025 | Excerpt |
| G25 | [Managed MLflow on Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.md) | Branch and parent, in full |
| G26 | [Amazon SageMaker AI pricing](https://aws.amazon.com/sagemaker/ai/pricing/), dated 4 December 2026 | Branch, the MLflow and evaluation parts |
| G27 | [Customize your workflow using the `fmeval` library](https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-foundation-model-evaluate-auto-lib-custom.md) | Branch, in full |
| G29 | [`fmeval` source, one file at tag v1.2.3](https://raw.githubusercontent.com/aws/fmeval/v1.2.3/src/fmeval/eval_algorithms/general_semantic_robustness.py) | Branch, in full |
| G31 | [How GenAI Evaluation works](https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation-how-it-works.md) | Branch, in full |
| G32, G33 | [AI services opt-out policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_ai-opt-out.md) and [the list of services](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_ai-opt-out_all.md) | Branch, in full |
| G35 | [Serverless MLflow on SageMaker AI](https://aws.amazon.com/blogs/aws/accelerate-ai-development-using-amazon-sagemaker-ai-with-serverless-mlflow/), 2 December 2025 | Excerpt |
| G45 | [GenAI Evaluation: prepare an evaluation dataset](https://docs.aws.amazon.com/sagemaker/latest/dg/genai-evaluation-dataset.md) | Parent, in full |
| H2 | [Ground Truth: annotation consolidation](https://docs.aws.amazon.com/sagemaker/latest/dg/sms-annotation-consolidation.html) | Branch, in full |
| H4 | [Ground Truth: custom worker task template](https://docs.aws.amazon.com/sagemaker/latest/dg/sms-custom-templates-step2.html) | Branch, in full |
| H6 | [Amazon Augmented AI pricing](https://aws.amazon.com/augmented-ai/pricing/), dated 4 December 2026 | Branch, in full |
| H7 | [Ground Truth: labeling job output data](https://docs.aws.amazon.com/sagemaker/latest/dg/sms-data-output.html) | Branch, the first part |
| H8, H9 | [Private workforce](https://docs.aws.amazon.com/sagemaker/latest/dg/sms-workforce-private.html) and [with your own identity provider](https://docs.aws.amazon.com/sagemaker/latest/dg/sms-workforce-create-private-oidc.html) | Branch, in full and in part |
| H10 | [HumanTaskConfig, API reference](https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_HumanTaskConfig.html) | Branch, in full |
| H11 | [Transcribe: supported languages](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html) | Branch in full; parent checked five rows in [the markdown copy](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.md) |
| H12 | [Transcribe: language identification in batch jobs](https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-batch.md) | Branch and parent, in full |
| H14 | [Amazon Transcribe pricing](https://aws.amazon.com/transcribe/pricing/), dated 4 December 2026 | Branch in full, one Region shown; parent the first part |
| H15, H20 | [Transcribe: opting out](https://docs.aws.amazon.com/transcribe/latest/dg/opt-out.html) and [the AWS Settings switch](https://docs.aws.amazon.com/accounts/latest/reference/opt-out-ai-data-use.html) | Branch, in full |
| H16 | [Transcribe endpoints and quotas](https://docs.aws.amazon.com/general/latest/gr/transcribe.html) | Branch, the quotas and the Mumbai rows |
| H17 | [Amazon SageMaker AI pricing](https://aws.amazon.com/sagemaker/ai/pricing/), the Ground Truth part | Branch |
| H18 | [Voice of India benchmark, arXiv 2604.19151 v4](https://arxiv.org/html/2604.19151v4) | Branch, in full; figures not read. Third party |
| H19 | [Transcribe: data input and output](https://docs.aws.amazon.com/transcribe/latest/dg/how-input.html) | Branch, in full |
| H23 | [AWS service availability updates](https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/), 30 June 2026 | Branch and parent, in full |

**Every link the tools returned** is in [the link audit](link-audit-aws-2026-12-07.md), opened
or not. It was built by the research skill's script from the session's saved tool calls: 123
distinct links from 13 searches, page fetches and one download; 52 were opened; the other 71
were seen only as search excerpts, which means returned and not opened, not rejected. One
guessed address returned "page not found" and three AWS addresses redirected to other pages;
those are recorded in the working notes.
