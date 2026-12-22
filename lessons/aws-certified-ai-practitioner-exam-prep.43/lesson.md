# Final review: AI, ML and generative AI fundamentals (Domains 1 and 2)

Picture the evening before your exam. You open your notes and find dozens of pages. What you need is one page: the facts that decide most Domain 1 and Domain 2 questions, and the traps that catch people who half-remember them. Fundamentals of AI and ML (20%) and Fundamentals of GenAI (24%) together make up 44% of the scored content, so this page is worth building. Weights can change, so check the current exam guide.

## Domain 1: the terms and the clue words

How the terms nest:

- **AI** is the broad goal: machines doing tasks that need human-like intelligence.
- **ML** is the part of AI where models learn patterns from data. The algorithm learns; the model is what it learned.
- **Deep learning** is ML with neural networks of many layers.
- **Generative AI** uses deep learning models to create new content.
- **Agentic AI** sits on top of a model. It plans, uses tools and acts toward a goal with less step-by-step direction.

Most Domain 1 questions hide a clue word. Learn to spot it:

| Clue in the question | Answer |
|---|---|
| Labeled historical data | Supervised learning |
| Group similar items, no labels | Unsupervised learning |
| Reward and penalty | Reinforcement learning |
| Rows and columns | Structured (tabular) data |
| Ordered by time, such as daily sales | Time-series data |
| Emails, photos, audio | Unstructured data |
| Milliseconds, steady traffic | Real-time inference |
| Spiky or intermittent traffic | Serverless inference |
| Large payloads or long processing, results in Amazon S3 | Asynchronous inference |
| Nightly job over a large offline dataset | Batch inference |

## Domain 1: techniques, metrics and the lifecycle

- **Techniques:** regression predicts a number, classification predicts a category, clustering groups similar items without labels.
- **Metrics:** precision asks how many of the flagged cases were right. Recall asks how many of the real cases the model found. F1 balances the two. Favour recall for fraud and disease screening, and precision for spam filters.
- **Pipeline:** business goal, data collection, data preparation (including feature engineering), training and tuning, evaluation, deployment, then monitoring and retraining when data drifts.
- **SageMaker AI features by stage:** Ground Truth for labeling, Data Wrangler for preparation, Feature Store for features, Canvas for no-code ML, Autopilot for AutoML, JumpStart for pre-trained and foundation models, Pipelines and Model Registry for repeatable, approved releases, Model Monitor for drift, Clarify for bias and explainability, Model Cards for documentation.
- **MLOps:** DevOps practices for ML. Tracked experiments, automated pipelines, versioned models, monitoring and retraining turn a notebook experiment into a reliable production model and keep technical debt down.

## Domain 2: generative AI concepts

- **Tokens** are small pieces of text. The **context window** limits how many tokens a model considers at once, which is why long chats forget early messages.
- An **embedding** turns meaning into a vector, a list of numbers, so similar ideas sit close together. Documents are split into **chunks** before they are embedded.
- **Transformers** use attention: each word weighs every other word for context. **Diffusion** models create images by removing noise step by step. **Multimodal** models handle more than one kind of data.
- **FM lifecycle:** providers do the costly data selection and pre-training. You select a model, adapt it (prompts, RAG or fine-tuning), evaluate it, deploy it and learn from feedback.
- **Token pricing:** input and output tokens are priced separately, and output usually costs more. Longer prompts, longer answers and bigger models raise cost and latency. Prompt caching reuses a repeated prompt prefix on supported models.
- **Context engineering:** choosing what goes into the window and leaving out what doesn't help.
- **Agentic concepts:** multi-agent patterns such as a supervisor with sub-agents, short-term memory (the session) and long-term memory (across sessions), tool use, and the **Model Context Protocol (MCP)**, a standard way to connect agents to external tools and data.

## Domain 2: AWS services and cost options

| Need | Service |
|---|---|
| Foundation models through one API, no servers, pay per token | Amazon Bedrock (Amazon Nova is Amazon's own model family) |
| Full control: open models, fine-tuning, your own endpoints | SageMaker AI and SageMaker JumpStart |
| AI-powered insights and agents for business users | Amazon Quick |
| AI-assisted development that builds software from specs | Kiro |
| Build agents in code with an open-source SDK | Strands Agents |
| Run and operate agents securely at scale | Amazon Bedrock AgentCore |

Cost options on Bedrock: **on-demand** (pay per token), **batch** (cheaper for offline jobs, results later), **provisioned throughput** (reserved capacity for steady, high traffic, required for some custom models, and you pay while it exists) and **cross-Region inference** (more availability and throughput). Not every model is in every Region. For prices, check the current Amazon Bedrock pricing page.

## Three traps

1. **Accuracy on imbalanced data.** If only a few cases are fraud, a model that flags nothing still scores very high accuracy. Look at recall or precision instead.
2. **Bias has two meanings.** Statistical bias means a model is too simple and underfits. Unfair bias means worse results for some groups of people.
3. **Serverless vs asynchronous inference.** They are easy to mix up. Spiky or intermittent traffic points to serverless. Large payloads or long processing, with results written to Amazon S3, point to asynchronous.

## Worked example

A retailer has three years of weekly sales per store and wants next week's figure, calculated every night.

- Sales ordered by week are **time-series** data.
- The past totals are the answers the model learns from, so this is **supervised** learning.
- The target is a number, so the technique is **regression**.
- Results are needed once a night, so **batch inference** fits, with no always-on endpoint.
- Precision and recall measure classifiers, so they are not the metrics for this forecast.

## Try it

1. Take a blank sheet and set a 10-minute timer. From memory, write the Domain 1 clue-word table.
2. Do the same for Domain 2: the concepts, the AWS services and the four cost options.
3. Compare your sheet with these notes and mark every gap in red.
4. Write the three traps in your own words.
5. Retake the section quizzes that cover your red items. Nothing was created, so there is nothing to clean up.

## Exam tips

- Underline the clue word before you read the options: labels, groups, rewards, milliseconds, intermittent, nightly.
- For a metric question, ask which error costs the business more: a missed case (recall) or a false alarm (precision).
- For Bedrock vs SageMaker AI, ask how much control and ML skill the team has: Bedrock's managed API for little, SageMaker AI (including JumpStart) for full control.
- Scoring is compensatory and there is no penalty for guessing, so answer every question.
- Product names change; check the current exam guide for the in-scope service list.

## Key terms

- **Recall:** the share of real positive cases the model found.
- **Precision:** the share of flagged cases that were right.
- **Time-series data:** data ordered by time.
- **Context engineering:** choosing what goes into a model's context window.
- **MCP:** Model Context Protocol, a standard way to connect agents to tools and data.
- **Provisioned throughput:** reserved model capacity for steady, high traffic, billed while it exists.
