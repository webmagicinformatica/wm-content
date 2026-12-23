# Fine-tuning, reinforcement fine-tuning and distillation on Amazon Bedrock

Ridgeway Gear's assistant answers correctly, but its replies are long and don't match the shop's short, friendly house style, even with a careful system prompt and examples. Should the team fine-tune a model? Maybe. Customising a model teaches **behaviour and style**, not fresh facts, and it adds cost and work. This page explains the three main methods on Amazon Bedrock and how a customisation job runs.

## Try prompting and RAG first

Before customising, check the cheaper options:

- **Prompting** (system prompt, few-shot examples) fixes many format and tone problems.
- **RAG** with a knowledge base adds facts that change, with citations.

Customisation does not keep a model up to date with your policies: when the returns policy changes, a fine-tuned model still "remembers" the old one. Every customised model also needs its own evaluation, and re-evaluation after every change.

## Three methods

| Method | You provide | The model learns | Good for |
|---|---|---|---|
| Supervised fine-tuning | Labelled prompt and response pairs | To copy the examples' format, tone or task | A house style, a fixed output format, a narrow task |
| Reinforcement fine-tuning | Prompts and a reward function | To produce outputs that score higher | Tasks where you can score answers but not write one perfect answer |
| Distillation | Prompts (a teacher model writes the answers) | To imitate a larger model | A smaller, cheaper, faster model for one task |

### Supervised fine-tuning

You give **labelled examples** in JSONL: a prompt and the response you want. Quality beats quantity: **hundreds to thousands of high-quality examples** usually beat many noisy ones. Each example should look like the real traffic the model will see: if customers write short, messy questions, so should your training prompts.

For Amazon Nova models, each line is a short conversation (other model families use other formats; check the documentation for your base model):

```json
{"schemaVersion": "bedrock-conversation-2024", "system": [{"text": "You are the Ridgeway Gear help desk."}], "messages": [{"role": "user", "content": [{"text": "Can I return worn boots?"}]}, {"role": "assistant", "content": [{"text": "Only if they're faulty. Send us a photo and we'll sort it out."}]}]}
```

### Reinforcement fine-tuning

Reinforcement fine-tuning (RFT) arrived on Amazon Bedrock in December 2025. Instead of labelled answers, you give **prompts** and a **reward function** that scores each output. The reward can be **rules** (for example: under 80 words, mentions the policy window, no invented dates) or a **judge model**. Training pushes the model toward higher-scoring outputs.

It was first offered for **Amazon Nova 2 Lite**, and more models have been added since. It suits tasks where it's easier to *judge* an answer than to *write* the perfect one.

### Distillation

A large **teacher** model generates answers to your prompts, and those answers train a smaller **student** model, for example Nova Pro teaching Nova Lite or Nova Micro. The student becomes good at your task while staying cheaper and faster to run. You need prompts that look like real traffic, but you don't need to write the answers yourself. It fits when a large model already does the job well but costs too much or answers too slowly for your traffic.

## How a customisation job runs

Every job needs:

1. **Training data in Amazon S3** (and optionally validation data).
2. A **base model that supports the method**. Support differs by method and changes over time, so check the documentation.
3. **Hyperparameters**: epochs (passes over the data), learning rate and batch size. Start with the defaults.
4. A **service role** that can read the data and write the output.
5. An **output location** in S3, where the job writes training and validation metrics.

When the job finishes, you get a **custom model**. You then have to deploy it before you can call it, which is covered with serving custom models.

## Data hygiene

- No secrets, and no personal data you aren't allowed to use for training.
- Remove duplicates and wrong examples: the model learns mistakes too.
- Keep a **held-out test set** that is never used for training, and evaluate the base model and the custom model on it. Without it, you can't prove the custom model is better.

## Worked example: Ridgeway Gear's house style

1. The team tries a stronger system prompt and five examples. Replies improve but still drift long.
2. They collect 600 real questions with replies rewritten in the house style, remove personal data and hold back 60 for testing.
3. They run supervised fine-tuning on a supported Nova model with default hyperparameters.
4. On the 60 held-out questions, the custom model matches the style far more often, with similar correctness. They also compare cost, including serving.

## Try it

1. In the Amazon Bedrock console, open the custom models area and start (but don't submit) a fine-tuning job to see the fields: base model, data location, hyperparameters, role.
2. Write five supervised examples for Ridgeway Gear in the JSONL format above.
3. Nothing is created unless you submit; if you did, delete the job outputs and any custom model.

## Common mistakes

- Fine-tuning to teach facts that change, instead of using RAG.
- Thousands of noisy examples instead of hundreds of good ones.
- No held-out test set, so no proof of improvement.
- Forgetting that the custom model must be deployed, and that serving has its own cost.

## Key terms

- **Supervised fine-tuning**: training on labelled prompt and response pairs.
- **Reinforcement fine-tuning**: training with prompts and a reward function.
- **Distillation**: a teacher model's answers train a smaller student model.
- **Hyperparameters**: training settings such as epochs, learning rate and batch size.
- **Held-out test set**: examples kept out of training, used only for evaluation.
