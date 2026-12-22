# Chat models in n8n: providers, API keys and cost

Say your support inbox gets about two hundred requests a day, and you want n8n to write a one-line summary of each. Building the workflow is the easy part. The real questions come first: which model, how to connect it without leaking a secret, and what it will cost each month.

## Root nodes and sub-nodes

AI nodes in n8n work in small groups called clusters. A **root node** does the job: the Basic LLM Chain, the AI Agent, the Information Extractor or the Text Classifier. Under the root node are connectors where you plug in **sub-nodes**. The most important one is the **Model** connector, which takes a **chat model sub-node**: Google Gemini Chat Model, OpenAI Chat Model, Anthropic Chat Model, Ollama Chat Model (a model on your own computer) and others.

The root node decides *what* to do with the text. The chat model sub-node decides *which model* does the thinking. Because they are separate, you can swap one model for another without rebuilding the workflow. A root AI node with no model connected cannot run.

## Getting an API key

Hosted models are called through the provider's API, and the provider identifies you with an **API key**: a long secret string that works like a password for your account.

| Provider | Where you get a key | How you pay |
|---|---|---|
| Google (Gemini API) | Google AI Studio | A free tier with rate limits at the time of writing, and a paid tier |
| OpenAI | The OpenAI platform | Paid, usage-based billing |
| Anthropic | The Anthropic Console | Paid, usage-based billing |
| Ollama | No key: it runs on your machine | Free per call; you pay with your own hardware |

A **rate limit** caps how many requests you can send in a given time. Google's free tier is good for learning and testing. Its terms say content sent on the free tier may be used to improve Google's products, so don't send real customer or personal data on it. Prices, limits and terms change, so check each provider's current pricing page and terms before you rely on them.

For Gemini, open the API key page in Google AI Studio, choose **Create API key**, pick or create a project, and copy the key.

## A key is a secret

The key goes into an **n8n credential** and nowhere else. For Gemini the credential type is **Google Gemini(PaLM) Api**. It has a **Host** field, which you leave at its default, and an **API Key** field, where you paste the key. n8n stores credentials encrypted, and the chat model sub-node refers to the credential by name.

Never put a key in a prompt, a sticky note, an expression, a Code node or a node field. Those all travel with the workflow when you export or share it. If a key does leak, revoke it with the provider and create a new one.

With a paid provider, set a monthly spending limit or a budget alert when the provider offers one, so a mistake costs a small, known amount.

## AI credits on n8n Cloud

On n8n Cloud, some plans include AI credits. For some chat models, such as the Google Gemini Chat Model, the credential list then offers an option to use n8n's gateway credits instead of your own key. Check your current plan to see what it includes.

## Local models with Ollama

**Ollama** is a free tool that runs open models on your own computer. The Ollama Chat Model sub-node connects to it with an Ollama credential that holds the address of your Ollama server.

| Hosted model | Local model with Ollama |
|---|---|
| Pay per token | No per-call cost |
| Data goes to the provider | Data stays on your machine |
| Runs on any laptop | Needs a capable computer with plenty of memory |
| The strongest models | Smaller models, weaker on hard tasks |

It suits data that must not leave your machine, or experiments without a bill. If n8n runs in Docker, `localhost` inside the container means the container itself, not your computer, so follow n8n's Ollama credential page for the right address.

## Estimating cost

Hosted providers charge per token, usually quoted per million tokens, with separate prices for **input tokens** (what you send) and **output tokens** (what the model writes). Output tokens often cost more. The estimate is:

> (input tokens x input price + output tokens x output price) per item, x items per run, x runs per month

A token is roughly three quarters of an English word, so you can estimate from word counts.

## Worked example

Each request is about 300 words, and your instructions add about 75 words. That is about 375 words, or 500 input tokens. The summary is about 45 words, or 60 output tokens.

| | Per request | Per day (200 requests) | Per month (30 days) |
|---|---|---|---|
| Input tokens | 500 | 100,000 | 3,000,000 |
| Output tokens | 60 | 12,000 | 360,000 |

Now open the provider's current pricing page. Multiply 3 by the price per million input tokens, and 0.36 by the price per million output tokens. Add the two. That is your monthly estimate for this one step.

Start with a small, fast model, such as a Flash or Mini model. Move up to a larger model only when the answers are not good enough for the job.

## Try it

1. In n8n, create a new workflow called `Scratch` and add a **Basic LLM Chain** node.
2. Click the **Model** connector under the node and look at the list of chat model sub-nodes. Find the Google Gemini, OpenAI, Anthropic and Ollama options. Close the list without adding one.
3. Estimate the monthly tokens for a process of your own: words per item, items per day, days per month.
4. Clean up: delete the `Scratch` workflow.

## Common mistakes

- Pasting the API key into a node field or prompt instead of a credential.
- Sending real customer data through a free tier whose terms allow the provider to use it.
- Counting only input tokens and forgetting the output tokens.
- Starting with the largest model when a small, fast one would do.
- Assuming `localhost` inside the n8n Docker container reaches Ollama on your computer.

## Key terms

- **Root node**: an AI node that does the job, such as the Basic LLM Chain.
- **Chat model sub-node**: a node on the root node's Model connector that links it to one provider's model.
- **API key**: a secret string that identifies your account to a provider.
- **Credential**: n8n's encrypted store for a login or key, used by name.
- **Input and output tokens**: the tokens you send and the tokens the model writes, priced separately.
- **Ollama**: a free tool that runs open models on your own computer.
