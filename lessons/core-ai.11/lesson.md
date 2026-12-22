# Prompting vs RAG vs fine-tuning

You have picked a foundation model and tried it on your task. The answers are close, but not right. Perhaps the model does not know your products. Perhaps it writes in the wrong tone, or it is too slow and expensive at your volume. There are several ways to change what a model does. They differ a lot in cost, effort and the data they need. If you choose an expensive method when a cheap one would work, you can waste months. If you choose a cheap method for the wrong kind of problem, the gap stays open.

## The five options

A **foundation model** is a large model pre-trained on broad data and adapted to many tasks. You can adapt it in five main ways. They are listed here from cheapest to most expensive.

| Approach | What changes | Data you need | Cost and effort | Good for |
|---|---|---|---|---|
| Prompt engineering (in-context learning) | Only the input you send | Instructions and a few examples | Lowest: you pay for tokens per call | Tone, format, simple tasks |
| RAG | The prompt, filled with retrieved passages | Your documents | Moderate: embeddings, a vector store, extra input tokens | Knowledge that changes, answers with citations |
| Fine-tuning | The model's weights | Labeled examples (prompt and ideal response pairs) | Training cost plus hosting the custom model | Consistent style, format or domain behaviour |
| Distillation | A smaller model is trained | Prompts typical of your task, answered by a larger model | Training once, then cheaper and faster calls | Lower cost and latency at high volume |
| Continued or full pre-training | The model itself, at large scale | Large amounts of unlabeled text | Highest: the most data, money and time | Domain language; new models (usually providers only) |

## How each one works

**Prompt engineering.** You change nothing inside the model. You write clearer instructions and add a few examples to the prompt. This is also called **in-context learning**, because the model learns the pattern from the context you give it. It is the cheapest and fastest step to try. You can test a change in minutes. Long prompts full of examples cost more on every call, because you pay for input tokens.

**RAG (retrieval-augmented generation).** The model stays the same. When a question arrives, your system searches your documents, finds the most relevant chunks and adds them to the prompt. The model then answers from those passages. To update the knowledge, you update the documents. You do not retrain anything. Answers can cite the passage they came from. The cost is moderate: an embedding model, a vector store and extra input tokens on each call.

**Fine-tuning.** You train the model further on labeled examples: pairs of prompts and the responses you want. The model's internal weights change, so the new behaviour is built in. You pay for the training job and usually for hosting the custom model. When your needs change, you train again. Fine-tuning is a poor way to keep facts current, and it gives no built-in citations.

**Distillation.** A large model acts as the **teacher**. Its answers to prompts from your task are used to train a smaller **student** model. The student learns to do that one task well, and it is cheaper and faster to run. Distillation helps when quality is good enough but cost or latency at high volume is not.

**Continued pre-training and full pre-training.** Continued pre-training feeds an existing model large amounts of unlabeled text from your field, so it learns the vocabulary and style of that domain. Full pre-training builds a model from scratch. Both need the most data, compute, money and time. Full pre-training is usually left to model providers.

Managed platforms (for example Amazon Bedrock and Amazon SageMaker AI) support some of these customisation methods for some models. Which methods and models are supported changes over time, so check the current documentation.

## The decision ladder

Think of the options as a ladder. Every step up costs more and takes longer. Start at the bottom and climb only when the step below cannot meet the need.

1. **Try prompting first.** Better instructions, an output format and a few examples.
2. **Is the gap about knowledge?** If the model lacks your private or recent information, add RAG.
3. **Is the gap about behaviour?** If the model still cannot hold a format, a house style or a specialist task, fine-tune it.
4. **Is the cost or latency too high?** If quality is fine but calls are slow or expensive at your volume, distil into a smaller model.
5. **Does the model not understand your field's language at all?** Consider continued pre-training. Full pre-training is rarely the answer for a single organisation.

The steps combine. A fine-tuned model can still use RAG for current facts.

## Worked example

An online shop builds a support assistant.

- **Chatty answers.** The first replies are long and chatty. A clear instruction and two example replies fix this in an afternoon. Step: prompting.
- **Unknown return policy.** Customers ask about the return policy, which changes every season. The model cannot know it. The team adds RAG over the policy documents, and answers cite their source. Step: RAG.
- **Inconsistent format.** Support leads want every reply in one fixed structure. Prompts with many examples become long and expensive. The team fine-tunes on a set of approved replies. Step: fine-tuning.
- **Slow at high volume.** Traffic grows, and the large model is slow and costly per reply. The team distils it into a smaller model for this task. Step: distillation.

The team never needed pre-training.

## Try it

You need any chat assistant or model playground you already have access to.

1. Ask: "What is the return window at Asha's Home Store?" The model cannot know this shop's policy. Note whether it admits that or invents an answer.
2. Start a new chat. Paste this text first: "Policy: Asha's Home Store accepts returns within 30 days with a receipt." Then ask the same question and add: "Answer only from the policy above and quote the sentence you used."
3. Compare the two answers. The second is a manual version of RAG: you retrieved the passage yourself and put it in the prompt.
4. Write down one gap in a project of your own and label it **knowledge** or **behaviour**. Note the lowest ladder step that could close it.
5. Clean up: nothing was created. Delete the two chats if your tool keeps a history.

## Exam tips

- "Data changes often", "latest documents" or "must cite sources" points to RAG, not fine-tuning.
- "Lowest cost", "least effort" or "quickest to try" points to prompt engineering (in-context learning).
- "Consistent style, tone or format" with "labeled examples" points to fine-tuning.
- "Smaller, faster, cheaper model with similar quality on one task" points to distillation.
- "Large amounts of unlabeled domain text" points to continued pre-training. Building a model from scratch is almost never the right answer for one company.

## Key terms

- **In-context learning**: adapting a model's output through instructions and examples in the prompt, without changing the model.
- **RAG (retrieval-augmented generation)**: retrieving relevant document chunks and adding them to the prompt so answers are grounded in your data.
- **Fine-tuning**: further training a model on labeled prompt and response pairs, which changes its weights.
- **Distillation**: training a smaller student model on the outputs of a larger teacher model.
- **Continued pre-training**: further training on large amounts of unlabeled domain text.
- **Pre-training**: the initial, very large training run that creates a foundation model.
