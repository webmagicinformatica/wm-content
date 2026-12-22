# Final review: foundation model applications, responsible AI and security (Domains 3 to 5)

It is the last week before your exam. A practice question describes a help-desk assistant with four requirements, and three of the four options name services you have studied. This review gathers the facts that decide those questions and the traps hidden in them.

## Where the marks are

| Domain | Share of scored content |
|---|---|
| Applications of Foundation Models | 28% |
| Guidelines for Responsible AI | 14% |
| Security, Compliance, and Governance for AI Solutions | 14% |

Together that is more than half of the exam. Weights can change between guide revisions, so check the current exam guide.

## Applications of foundation models

- **Choosing a model:** weigh cost, modality, latency, languages, model size and complexity, input and output length, customisation options and prompt caching support. Bigger is not always better. Test on your own examples.
- **Inference parameters:** low temperature gives consistent, factual answers. High temperature gives varied, creative ones. A low maximum output length saves cost but can cut an answer off.
- **RAG (retrieval-augmented generation):** retrieve relevant chunks, add them to the prompt, then generate a grounded answer with citations. It adds current or private knowledge without retraining. **Amazon Bedrock Knowledge Bases** manages it: a data source such as an S3 bucket, chunking, an embedding model and a vector store, kept current by syncing.
- **Vector stores on AWS:** Amazon OpenSearch Service (including Serverless), Amazon Aurora PostgreSQL and Amazon RDS for PostgreSQL with pgvector, Amazon Neptune Analytics and Amazon S3 Vectors. Some, such as OpenSearch Serverless, bill per hour while they exist.
- **Agents:** they plan, call tools and act toward a goal. Amazon Bedrock Agents builds one in the console, Strands Agents is an open-source SDK for agents in code, and Amazon Bedrock AgentCore runs agents securely at scale.
- **Prompts:** zero-shot (instruction only), single-shot and few-shot (examples), chain-of-thought (step-by-step reasoning), templates (variables) and negative prompts (what to avoid). Risks: prompt injection, jailbreaking, hijacking, poisoning and exposure. **Bedrock Prompt Management** keeps drafts and immutable versions, so you can roll back and audit what was live.

The customisation cost ladder: try the cheapest step that meets the need first.

| Approach | What it changes | Cost and effort |
|---|---|---|
| In-context learning | Instructions and examples in the prompt | Lowest |
| RAG | Knowledge that changes, with citations | Moderate |
| Fine-tuning | Style, format or task behaviour, from labeled examples | Training plus hosting |
| Distillation | A smaller student model learns from a larger teacher | Training, then cheaper to run |
| Continued pre-training | Domain language, from unlabeled text | High |
| Pre-training | The whole model | Highest |

**Training and evaluation.** Instruction tuning uses prompt-response pairs. RLHF (reinforcement learning from human feedback) uses people ranking answers. Good fine-tuning data is curated, governed, large enough, accurately labeled and representative. Evaluate with human review, benchmark datasets or **Amazon Bedrock Model Evaluation** (automatic, LLM-as-a-judge and human jobs).

| Metric | Typical use |
|---|---|
| ROUGE | Summaries: overlap with a reference |
| BLEU | Translation: n-gram precision |
| BERTScore | Meaning, using embeddings |
| LLM-as-a-judge | A model grades answers against criteria |

For whole applications, score RAG on retrieval and answer quality, agents on task completion and tool use, and the business on task completion rate, user satisfaction and cost per interaction.

## Responsible AI

- **Features:** fairness, inclusivity, robustness, safety, veracity and avoiding unfair bias.
- **Datasets:** inclusive, diverse, balanced and from curated sources.
- **Bias and variance:** unequal error rates for demographic groups, inaccuracy, overfitting and underfitting. Detect them with subgroup analysis, human audits and label-quality checks.
- **Amazon SageMaker Clarify:** bias metrics before and after training, and feature importance to explain predictions. SageMaker Model Monitor watches for bias drift.
- **Amazon Bedrock Guardrails:** content filters (including prompt attacks), denied topics, word filters, sensitive information filters that block or mask PII, and contextual grounding checks.
- **Transparency:** a transparent model shows how it works. An explainable one lets you explain a given decision. SageMaker Model Cards record intended use, metrics and limits.
- **Legal risks:** intellectual property claims, biased outputs, hallucinations, end-user harm and loss of customer trust. Responsible selection also weighs sustainability, such as smaller, efficient models.

## Security, compliance and governance

- **Shared responsibility:** AWS secures the service. You secure your data, access, prompts and configuration.
- **IAM:** least privilege, for example allowing `bedrock:InvokeModel` on one model's ARN only. AgentCore Identity handles agents acting for a user, and Policy in AgentCore controls what agents can do.
- **Data protection:** AWS KMS for encryption at rest, TLS in transit, AWS PrivateLink to reach Bedrock from a VPC without the public internet, Amazon Macie to find PII in S3, and AWS Secrets Manager for credentials. Lineage and cataloguing (AWS Glue Data Catalog, AWS Lake Formation, Model Cards) record where data came from.
- **Threats and grounding:** prompt injection, data leakage and toxicity are met with layers: input and output filters (Guardrails), least-privilege tools, output validation in code and human approval for risky actions. To catch hallucinations, ground answers with RAG and citations, use contextual grounding checks, validate output and hand low-confidence answers to a person.
- **Data governance:** lifecycle, residency (the Region you choose; watch cross-Region inference), logging, monitoring and retention. Governance protocols add approval policies, a review cadence, transparency standards and team training.

| Service | Its job |
|---|---|
| AWS CloudTrail | Who called which API, and when |
| Model invocation logging | Prompts and responses, to CloudWatch Logs or S3 |
| AWS Config | Records resource settings and checks them against rules |
| Amazon Inspector | Scans for software vulnerabilities |
| AWS Artifact | AWS compliance reports and agreements |
| AWS Trusted Advisor | Cost, security, performance and limits checks |

The **Generative AI Security Scoping Matrix** shows your responsibilities growing from using a consumer app to training your own model.

## Worked example

An HR assistant must answer from policies that change weekly, refuse legal advice, hide employee phone numbers, and give security a record of every Bedrock call.

1. Weekly changes: RAG with a knowledge base, not fine-tuning. You re-sync instead of retraining.
2. Legal advice: a guardrail denied topic.
3. Phone numbers: the guardrail's sensitive information filter, set to mask.
4. Record of calls: CloudTrail. For the prompt text itself, model invocation logging.

## Try it

1. On paper, draw three columns: foundation model applications, responsible AI, and security and governance.
2. Without looking, write ten facts in each column.
3. Compare with these notes and mark what you missed.
4. For each pair in the exam tips, write one sentence on when each is right.
5. Write two requirement lists like the worked example and match each requirement to one control.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Changes often" or "needs citations" points to RAG, not fine-tuning.
- Macie finds sensitive data in S3. Inspector finds software vulnerabilities.
- CloudTrail answers who called what. Config answers how a resource is configured.
- Clarify measures bias in models. Guardrails filter prompts and responses at runtime.
- ROUGE for summaries, BLEU for translation, BERTScore for meaning.

## Key terms

- **Customisation ladder:** the order of approaches from cheapest (prompting) to most expensive (pre-training).
- **Subgroup analysis:** measuring a model's performance separately for each group.
- **Contextual grounding check:** a guardrail check that an answer is supported by its source and relevant to the question.
- **Scoping Matrix:** an AWS framework that maps generative AI use from consumer apps to self-trained models.
