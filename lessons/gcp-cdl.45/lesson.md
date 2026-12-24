# Responsible and explainable AI: what it means for a business

A lender launches a model that approves loans in seconds. Three months later, a journalist finds that applicants from
some neighbourhoods are rejected far more often, and when customers ask why they were refused, the company can't say.
The model was accurate on average, but it was neither **fair** nor **explainable**. The damage to trust, the
regulator's questions and the headlines cost far more than the model saved. This lesson explains what responsible and
explainable AI mean for a business, and the practices that put them into effect.

## What responsible AI means

**Responsible AI** is AI that is:

- **Fair**: it doesn't treat people or groups unjustly.
- **Safe**: it avoids causing harm, including harmful outputs.
- **Private**: it respects personal data and consent.
- **Secure**: it is protected against misuse and attacks.
- **Transparent**: people know when AI is used and roughly how it works.
- **Accountable**: named people are responsible for it and can correct it.

These apply across the **whole lifecycle**: choosing the use case, collecting data, building, testing, launching and
monitoring. Google publishes its own **AI Principles**, which guide how it develops and deploys AI.

## Why it matters to the business

- **Trust**: customers and employees use AI they trust, and avoid AI they don't.
- **Regulation**: laws such as the **EU AI Act** set obligations, especially for high-risk uses such as credit,
  hiring and essential services. Requirements vary by country; check those that apply to you.
- **Reputation**: one unfair or harmful outcome can become a public story.
- **Avoiding harm**: the right thing to do, and cheaper than fixing harm afterwards.

## Where bias comes from

- **Unrepresentative data**: a group is missing or under-represented in the training data.
- **Historical data**: past decisions that were unfair are learned and repeated.
- **How the system is used**: a model built for one purpose is applied to another, or to a different population.

The response: **test outcomes across groups** before launch, and keep monitoring after launch, because data and
behaviour change.

## Explainable AI

**Explainable AI** means being able to say **why** a model produced an output:

- For a prediction: **which inputs mattered most** (for example, income and existing debt).
- For a generated answer: **which sources it used**, shown as citations from grounded data.

Explanations matter most for **high-impact decisions** such as **lending, hiring and healthcare**, where people have a
right to understand, and often to challenge, a decision. They also help teams find errors and bias.

On Google Cloud, **Agent Platform** includes explainability tools that show how inputs contribute to a model's
predictions, and **grounded answers with citations** let people check where generated information came from.

## Practices that make it real

| Practice | What it does |
|---|---|
| **Human review** for high-impact decisions | A person checks before the decision takes effect |
| **Documentation** such as **model cards** | Records what a model is for, its data, its limits and its test results |
| **Named owners** | Someone is accountable for each AI system |
| An **AI register** | A list of all AI systems in use, their purpose and their risk level |
| **Monitoring** | Tracks quality, fairness and drift after launch |
| A **way to correct mistakes** | People can report problems and get decisions reviewed |

## A worked example

The lender rebuilds its approach:

1. It tests approval rates across groups and finds the bias came from historical decisions in the training data.
2. It retrains with corrected data and removes inputs that stood in for neighbourhood.
3. Each decision now shows the main factors that mattered, and every rejection near the threshold goes to a reviewer.
4. A model card documents the model, a named owner is accountable, and monthly monitoring checks fairness.
5. Customers can ask for a review of any decision.

## Try it

1. Pick an AI use you know of, at work or as a customer.
2. Ask: who could be treated unfairly, could the decision be explained, and who would correct a mistake?
3. Name one practice from the table that would reduce the biggest risk.

## Exam tips

- Responsible AI is **fair, safe, private, secure, transparent and accountable**, across the **whole lifecycle**.
- It matters for **trust, regulation, reputation** and **avoiding harm**.
- **Explainable AI** shows **why** a model decided; it is essential for **high-impact decisions**.
- Bias often comes from **unrepresentative or historical data**; **test across groups** and **monitor**.

## Key terms

- **Bias**: systematic unfairness in a model's outcomes for some people or groups.
- **Explainability**: the ability to show why a model produced an output.
- **Model card**: a document describing a model's purpose, data, limits and performance.
- **AI register**: an inventory of the AI systems an organisation uses.
- **Drift**: a change in data or behaviour over time that makes a model less accurate or fair.
