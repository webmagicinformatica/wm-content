# Service selection drill: which AWS service for which GenAI job

Many AIP-C01 questions describe a situation and offer four AWS services that could all do part of the job. The marks go to the person who spots the one phrase that decides it: "least operational overhead", "full control over chunking", "a model hosted outside Bedrock", "overnight". This drill pairs common scenarios with the service that fits, and the trap that sits next to it.

## How to use the drill

For each scenario, find the deciding requirement first: managed or custom, real-time or asynchronous, Bedrock or not, cost or latency. Then pick the service whose main purpose matches it. If two services could work, the one that needs less building usually wins, unless the question asks for control.

## Managed RAG vs custom RAG

| Scenario | Choose | Why |
|---|---|---|
| RAG over S3 documents with the least code, citations included | **Amazon Bedrock Knowledge Bases** | managed ingestion, chunking, embeddings, `Retrieve` and `RetrieveAndGenerate` |
| Full control over a custom chunker, a hybrid ranking formula, or an existing search cluster | **Amazon OpenSearch Service** or **Aurora PostgreSQL with pgvector** and your own pipeline | you own every step |
| Billions of vectors, queried rarely, lowest storage cost | **Amazon S3 Vectors** (as a knowledge base store or directly) | cheapest at scale, semantic search only |

Trap: a knowledge base can use OpenSearch or Aurora as its vector store; "custom RAG" means you also write ingestion and retrieval yourself.

## Orchestration

| Scenario | Choose |
|---|---|
| A visual, low-code chain of prompts, a knowledge base lookup, a condition and a Lambda function | **Amazon Bedrock Flows** |
| A long-running business process with retries, waits, human approval and many AWS services | **AWS Step Functions** |
| The model must decide which tools to call, in which order, to reach a goal | an **agent** |
| Host any agent framework securely, with memory, identity and tool gateways | **Amazon Bedrock AgentCore** |
| Write agents in Python with a model, tools and a prompt | **Strands Agents** (open-source SDK) |

**Amazon Bedrock Agents Classic** (action groups, return of control) is closed to new customers since July 2026; AWS recommends AgentCore for new agents. Expect it in older-style questions.

Trap: if the steps are known in advance, you do not need an agent; a flow or a state machine is cheaper and more predictable.

## Safety

| Scenario | Choose |
|---|---|
| Block harmful content, denied topics, prompt attacks and PII for Bedrock models | **Amazon Bedrock Guardrails** |
| The same policies for a model on SageMaker AI or another provider | Guardrails through the **ApplyGuardrail** API |
| Detect sentiment, PII or toxicity in text as a standalone NLP step | **Amazon Comprehend** |
| Check business rules or output format, such as valid JSON or allowed values | **AWS Lambda** validation code |
| Prove that an answer is consistent with written policy rules | **Automated Reasoning checks** in Guardrails |
| Reduce ungrounded answers in RAG | **contextual grounding checks** in Guardrails |

## Hosting and inference

| Scenario | Choose |
|---|---|
| Spiky or unpredictable traffic, pay per token | Bedrock **on-demand** (with cross-Region inference for more throughput) |
| Thousands of prompts overnight, results by morning, lower cost | Bedrock **batch inference** |
| Steady high volume or a custom model that requires reserved capacity | **Provisioned Throughput** |
| A model Bedrock does not offer, your own container, or full control of instance and scaling | **Amazon SageMaker AI** endpoints |
| Llama, Mistral or Qwen weights you customised, served serverlessly | Bedrock **Custom Model Import** |

## Data processing

| Scenario | Choose |
|---|---|
| Extract structured fields from documents, images, audio or video with one service, or parse visually rich files for a knowledge base | **Amazon Bedrock Data Automation** |
| Extract text, forms and tables from scanned documents | **Amazon Textract** |
| Turn speech into text | **Amazon Transcribe** |
| Rule-based data quality checks in pipelines | **AWS Glue Data Quality** |
| Visual data preparation for ML | SageMaker Data Wrangler (now part of Amazon SageMaker Canvas) |

## Monitoring and evaluation

- Prompts and responses recorded: **model invocation logging** (off by default).
- Throttles, latency, errors and tokens: **Amazon CloudWatch** `AWS/Bedrock` metrics and alarms.
- Which step in a chain is slow: **AWS X-Ray** or OpenTelemetry traces.
- Compare models or RAG settings on quality: **Amazon Bedrock evaluations**; agents on AgentCore: **AgentCore Evaluations**.
- Who called which API: **AWS CloudTrail**.

## Services in maintenance that may still appear

| Service | 2026 status | For new builds |
|---|---|---|
| Amazon Q Business, Amazon Kendra | closed to new customers since July 2026 | Amazon Quick |
| SageMaker Clarify, SageMaker Model Monitor | maintenance since July 2026 | consider Bedrock evaluations and CloudWatch monitoring (no single official successor) |
| Amazon Bedrock Agents Classic | closed to new customers since July 2026 | Amazon Bedrock AgentCore |

Learn what they do, because questions written earlier may use them, but do not pick them for a new build when a current service fits equally well.

## Worked example

"A company needs a chatbot over 50,000 PDF manuals with tables and diagrams, with citations, and the least operational overhead." Deciding phrases: *PDF with tables and diagrams*, *citations*, *least overhead*. Answer: a **Bedrock knowledge base** using **Bedrock Data Automation** (or a foundation model) as the parser, with `RetrieveAndGenerate`. A custom OpenSearch pipeline works but adds overhead; Textract plus your own code also works but is more to build.

## Exam tips

- "Least operational overhead" favours the **managed** option: Knowledge Bases, Flows, Guardrails, on-demand.
- A model **outside Bedrock** needs **ApplyGuardrail** for guardrail policies.
- **Overnight** or **large volume, not urgent** points to **batch inference**.
- Known steps: **Flows** or **Step Functions**; model-chosen steps: an **agent**.
- Recognise services in **maintenance**, but prefer their current successors for new designs.

## Key terms

- **Deciding requirement**: the phrase in a scenario that rules out all but one option.
- **Managed RAG**: retrieval and generation handled by a service such as Bedrock Knowledge Bases.
- **ApplyGuardrail**: the API that evaluates any text against a guardrail without calling a Bedrock model.
