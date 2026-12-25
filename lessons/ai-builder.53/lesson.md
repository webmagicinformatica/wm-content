# Fine-tuning with LoRA: preparing a small dataset

Your ticket-triage prompt works with a large hosted model, but you want a small model that runs on your own server, answers in milliseconds and always returns the same JSON shape. Prompting a small model gets you most of the way. Fine-tuning it on a few hundred good examples may get you the rest, if the data is right.

## What fine-tuning changes

Fine-tuning continues training a model on your examples, so it learns **how to behave**: a format, a tone, a narrow skill such as sorting tickets into five categories. It is a poor way to teach **facts that change**. Prices, policies and stock levels belong in retrieval (RAG), where you can update them in minutes and cite the source.

| Good fit for fine-tuning | Better with prompting or RAG |
|---|---|
| Always return this JSON schema | Answer from this week's policy |
| Classify tickets into our categories | Know today's prices |
| Write in our support tone | Cite the help page used |
| A small model doing one task well | Many different tasks |

## LoRA and QLoRA

Full fine-tuning updates every weight, which needs a lot of GPU memory. **LoRA** (low-rank adaptation) freezes the original weights and trains small **adapter matrices** added to some layers, often well under one percent of the model's parameters. The result is a small adapter file that you load on top of the base model, or merge into it.

**QLoRA** does the same on a base model loaded in **4-bit quantised** form, which cuts memory further. Together, they let you tune a small model (for example 0.5 to 1.5 billion parameters) on **one free or low-cost GPU**, such as a free Colab or Kaggle GPU.

The **rank** of the adapter controls how much it can learn: a higher rank means more trainable parameters. Start with your tool's default.

## Data beats size

The quality of the dataset matters more than its size or the training settings.

- **A few hundred to a few thousand** high-quality examples is enough for a narrow task.
- Use the **chat format**: each example is a list of messages, the same shape the model sees at run time.
- **Consistent**: the same kind of input always gets the same kind of output, with one label set and one JSON shape.
- **Correct**: every answer is one you would accept from an expert. The model will learn your mistakes as faithfully as your good answers.
- **Representative**: include the hard and rare cases you see in real traffic, not only easy ones.

```json
{"messages": [
  {"role": "system", "content": "Classify the ticket. Reply with JSON only."},
  {"role": "user", "content": "My boots from order TM-48213 arrived with a torn sole."},
  {"role": "assistant", "content": "{\"category\": \"returns\", \"priority\": \"normal\", \"order_id\": \"TM-48213\"}"}
]}
```

One such object per line is a **JSONL** file.

The answer is a reduced version of the `TicketTriage` model from the structured-output lab: category, priority and order id, without the summary. Short outputs are faster to train on and easy to score exactly; if the tuned model replaces `copilot.triage`, add the summary back or validate against a smaller schema, because `TicketTriage` doesn't accept a missing field.

## Where the data comes from

- **Real examples** from your logs or tickets, with personal data redacted and permission to use them.
- **Expert-written examples** for rare or tricky cases.
- **Model-generated drafts**, created by a larger model or a script, then **reviewed by people**. Unreviewed synthetic data teaches the model the generator's errors.

## Clean, then split

Before training:

1. **Remove exact and near duplicates**, which inflate scores and overweight some cases.
2. **Fix or drop wrong labels**: review a sample by hand, and every example a quick script flags (invalid JSON, unknown category).
3. **Balance** where you can, so one category doesn't dominate.

Then split into three sets, for example **80% train, 10% validation, 10% test**:

- **train**: what the model learns from;
- **validation**: checked during training to see whether it is still improving or starting to overfit;
- **test**: kept apart and used **once**, at the end, to compare models. Never train on it, and never tune settings by looking at it, or your final number will be too optimistic.

Split **before** you generate variations of an example, so near-copies don't end up on both sides.

## Hosted fine-tuning

Several platforms offer **hosted fine-tuning**: you upload the JSONL file, they train and serve the tuned model. The data work is exactly the same, and so is the need for a held-out test set. Check each platform's current documentation for supported models and costs.

## Try it

1. Write ten triage examples in the chat format above, using fictional order ids and example.com emails.
2. Add one deliberate duplicate and one wrong label, then write a small script that finds both.
3. Shuffle with a fixed seed and split 8, 1 and 1.
4. Nothing to clean up beyond your files.

## Common mistakes

- Fine-tuning to teach facts that change.
- Thousands of unreviewed synthetic examples.
- Duplicates spread across train and test.
- Looking at test results while tuning settings.

## Key terms

- **LoRA**: training small adapter matrices instead of all weights.
- **QLoRA**: LoRA on a 4-bit quantised base model.
- **Adapter**: the small set of trained weights LoRA produces.
- **Train / validation / test split**: data to learn from, to watch training, and to judge once at the end.
