# Legal risks of generative AI and choosing a model responsibly

Your marketing team asks a model for a product launch image and a few slogans. A week later, a letter arrives saying the image looks very like another company's protected artwork. Who is responsible, and what could you have done to reduce the risk?

This page covers the legal and trust risks that come with generative AI, how to choose a model responsibly, and the practical steps teams use to reduce what is left.

## Why this matters

Generative AI creates new content: text, code, images, audio and video. It learned to do that from huge amounts of existing content. That is what makes it useful, and it is also where most of the legal and trust risks come from.

When your organisation publishes or acts on generated content, the organisation usually carries the consequences, not the model. So the risks are business risks, and they need owners, just like security or financial risks.

## Five legal and trust risks

| Risk | What it looks like | Example |
|---|---|---|
| Intellectual property (IP) infringement claims | Output closely resembles protected work: text, code, images, logos or trademarks | A generated image looks like a competitor's artwork |
| Biased outputs | The model repeats unfair patterns from its training data and treats groups of people differently | Job adverts or loan explanations that favour one group |
| Hallucinations | The model states false information with full confidence | An assistant tells a customer about a refund policy that does not exist |
| End-user harm | A person acts on a wrong answer and is hurt | Wrong medical, legal or financial guidance |
| Loss of customer trust | Any of the above becomes public | One public mistake damages a brand's reputation for a long time |

A few points to keep in mind:

- **Intellectual property** is the legal right to creative work such as text, images, code and brands. Rules on who owns generated content differ between countries, so involve your legal team.
- **Hallucinations** are not only a quality problem. Your organisation may be held responsible for what its assistant tells customers.
- **End-user harm** can happen even when nobody meant it. The higher the stakes of the topic, the higher the risk.
- **Loss of trust** is the result the other four lead to, and it is the hardest to repair.

## Choosing a model responsibly

Many of these risks start with the model you choose. Responsible model selection asks four questions.

1. **Is it fit for purpose?** Test the model on your own examples for your task, not only on public benchmarks.
2. **Is it documented?** A responsible provider publishes a model card or service card (for example Amazon SageMaker Model Cards for your own models, and AWS AI Service Cards for AWS services) that says what the model is for, how it was evaluated and where it falls short.
3. **Does the licence allow your use?** Open models and commercial models both come with terms. Some limit commercial use or use in certain industries. Read them before you build.
4. **Is it sustainable?** Training and running large models uses a lot of energy, so environmental impact is part of a responsible choice.

### Sustainability in practice

Sustainability usually means picking the **smallest model that meets your quality bar**, not the largest one available.

| Largest model | Right-sized model |
|---|---|
| More compute per request | Less compute per request |
| Higher cost and latency | Lower cost and latency |
| Not always better on your task | Tested on your own examples |

A bigger model needs more compute for every request, which means more energy, more cost and slower answers. A right-sized model, tested on your own examples, often does the job well. Running models on efficient hardware, such as chips designed for machine learning, reduces energy use further. AWS designs its own machine learning chips, AWS Trainium for training and AWS Inferentia for inference, with efficiency in mind.

## Mitigations

You can't remove every risk, but you can reduce each one:

- **Human review.** The strongest control. A person checks generated content before it is published or acted on, especially for legal, medical or financial topics.
- **Disclosure.** Tell users when they are talking to an AI, or when content was generated, so they know to check it.
- **Terms of use.** Your own terms tell users what the assistant is for and what it is not, such as professional advice.
- **Indemnities.** Some providers offer to defend customers against intellectual property claims about the output of certain models. Which models and conditions apply changes over time, so check the provider's current service terms.
- **Grounding.** Answering from your own documents with retrieval-augmented generation (RAG), and checking answers with tools such as the contextual grounding checks in Amazon Bedrock Guardrails, reduces hallucinations.

## Worked example: a risk register

A **risk register** is a simple table with one row per risk, each with an owner and a mitigation. Here is one for a customer-facing assistant that also writes marketing content.

| Risk | Owner | Mitigation |
|---|---|---|
| Intellectual property | Legal team | Human review of published content; a model whose provider offers an indemnity |
| Bias | Product team | Test outputs across different groups of users before launch |
| Hallucination | Engineering | Ground answers in company documents; a person reviews high-risk replies |
| Trust | Communications | Clear AI disclosure; an easy way for users to report a bad answer |

Notice that every risk has a named owner. A risk without an owner is a risk nobody manages.

## Try it

This is a reading exercise in the AWS console. It creates nothing.

1. Sign in to the AWS console, switch to US East (N. Virginia) us-east-1 and open Amazon Bedrock.
2. Open the model catalog and select Amazon Nova Lite. Read its details: the provider, the supported tasks and any links to terms or a service card. If the page layout differs, check the current Amazon Bedrock documentation.
3. Open one model from a different provider and find its licence or end user terms.
4. Write down one difference in what each set of terms allows.
5. Draft a four-row risk register (IP, bias, hallucination, trust) for an assistant you would like to build, with an owner and a mitigation for each row.
6. Clean up: nothing to clean up, because you only read pages in the console.

## Exam tips

- The legal risks the exam names are intellectual property infringement claims, biased model outputs, loss of customer trust, end-user risk and hallucinations. Match the scenario's wording to one of them.
- If a question mentions copyright or a claim about generated content, look for human review or a provider indemnity, not inference settings such as temperature.
- For "environmental" or "sustainability" questions, the responsible choice is the smallest model that meets the need and efficient hardware. A bigger model is not a more responsible one.
- Responsible model selection also checks documentation (model cards, service cards) and licensing, not only accuracy.
- Hallucinations are both a quality risk and a legal risk; grounding with RAG plus human review is the usual answer.

## Key terms

- **Intellectual property (IP):** legal rights to creative work such as text, images, code and brands.
- **Infringement claim:** a legal claim that content copies protected work without permission.
- **Indemnity:** a provider's promise to defend a customer against certain claims, under conditions in its terms.
- **Disclosure:** telling users that AI is involved or that content was generated.
- **Risk register:** a table of risks, each with an owner and a mitigation.
- **Right-sized model:** the smallest model that meets your quality needs for a task.
