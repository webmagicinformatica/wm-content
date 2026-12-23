# Amazon Bedrock in 2026: what it is, what changed and how this course works

You search for "how to build a chatbot on Amazon Bedrock" and find three tutorials. One tells you to open a Model access page and request each model. Another builds an agent with a wizard that your account refuses to run. The third uses an API you have never seen. All three were correct when they were written. Bedrock has changed a lot in 2025 and 2026, and this page gives you a clear picture of what it is today, so older material doesn't mislead you.

## What Amazon Bedrock is

Amazon Bedrock is AWS's managed service for building generative AI applications and agents. Think of it as a well-stocked workshop: the tools (the models) hang on the wall, the workbenches are already set up, and you bring the project.

- **Many foundation models behind one set of APIs.** Amazon Nova is Amazon's own family, and the catalog also holds models from Anthropic, OpenAI, Meta, Mistral AI, DeepSeek, Qwen, Cohere and other providers. You call them all through the same endpoints and pay per use, with no servers to run.
- **Managed building blocks.** Knowledge Bases connect a model to your documents (retrieval-augmented generation, or RAG). Guardrails filter harmful content and protect personal data. Evaluations score models and prompts on your own test set. Model customisation adapts a model to your task.
- **Amazon Bedrock AgentCore.** A set of services for building, running and operating agents: programs where a model decides which tools to call to finish a task.

## What changed recently

If a tutorial disagrees with the console you see, check its date against this list.

| Change | What it means for you |
|---|---|
| Serverless models enabled by default (late 2025) | The old Model access page is gone. Amazon Nova models work straight away. Anthropic models still ask for a one-time use-case form, and some third-party models need an AWS Marketplace subscription. |
| Redesigned console (December 2026) | The model catalog, a Workbench for comparing models before you write code, API access and a usage dashboard sit in one flow. |
| More APIs | Besides the Converse API, Bedrock offers OpenAI-compatible Chat Completions and Responses APIs and the Anthropic Messages API, so existing code can move to Bedrock with small changes. |
| Amazon Bedrock API keys | A bearer token for Bedrock only, useful for quick tests and for SDKs that expect an API key. |
| Managed Knowledge Bases | A knowledge base type where Bedrock runs ingestion, storage, embeddings and reranking for you. AWS recommends it for most new projects. |
| Bedrock Agents became Bedrock Agents Classic | Closed to new accounts since 30 July 2026 and in maintenance mode. New agents are built with Amazon Bedrock AgentCore. |

The last change matters most. If a tutorial walks you through creating a Bedrock agent in the console, it describes Bedrock Agents Classic, and a new account gets an access-denied error. Build new agents with AgentCore instead.

## The project you will build

Every lab adds a piece to one project: a help-desk assistant for Ridgeway Gear, a fictional outdoor-gear shop. Step by step it grows like this:

1. First prompts in the Workbench, and a choice of model and settings.
2. Python code that calls a model with the Converse API, then lets the model look up orders through tool use.
3. A versioned support-reply prompt in Prompt Management.
4. A knowledge base over five help documents, queried with citations.
5. An agent built with Strands Agents, then deployed as a managed agent with the AgentCore harness.
6. A guardrail that blocks off-topic requests and masks personal data.
7. An LLM-as-a-judge evaluation that compares two models.
8. Logging, metrics, cost tags and a final clean-up.

## How the labs work

- **Your own AWS account**, in one Region: US East (N. Virginia), `us-east-1`.
- **The console and AWS CloudShell.** CloudShell is a terminal in your browser, already signed in as you, with the AWS CLI, Python and boto3 installed. Every script is given in full.
- **Low-cost Amazon Nova models**, such as Nova Micro, Nova Lite and Nova 2 Lite.
- **Every lab states its cost and ends with clean-up.** Most cost a fraction of a cent to a few cents. The final lab deletes everything that is left.

## Why the documentation beats any snapshot

Model line-ups, features, Regions and prices change every month. So the focus here is on patterns that last: how to call a model, how to ground it in your data, how to make it safe and how to measure it. For details that move, such as which models exist or what a token costs, open the model card, the Bedrock documentation and the Bedrock pricing page.

## Try it

1. Sign in to the AWS console and switch the Region to US East (N. Virginia).
2. Search for Amazon Bedrock and open it.
3. Find the model catalog and filter by the provider Amazon.
4. Open the card for Amazon Nova Micro and note its model ID and the features it lists.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Following an older tutorial that asks you to request model access on a page that no longer exists.
- Trying to create a Bedrock Agents Classic agent in a new account instead of using AgentCore.
- Copying a price or a model list from a blog post instead of checking the pricing page and the catalog.
- Running labs in several Regions and losing track of what you created.

## Key terms

- **Foundation model**: a large model trained on broad data that you can use for many tasks.
- **Amazon Bedrock**: AWS's managed service for foundation models and the building blocks around them.
- **Amazon Bedrock AgentCore**: AWS services for building, running and operating agents.
- **Bedrock Agents Classic**: the original Bedrock Agents feature, now in maintenance mode and closed to new accounts.
- **Workbench**: the console area where you try and compare models before writing code.
