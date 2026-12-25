# Specialist models vs general models: how to choose

A team sends every task to the same large model: searching help pages, reading scanned invoices, deciding which lane a ticket goes to, and writing the reply. It works, but it is slow and the bill grows with every ticket. Most of those tasks are narrow, and for narrow tasks a **specialist model** is often faster, cheaper and just as accurate, sometimes more. The skill is knowing which job needs which model, and proving it with numbers.

## General and specialist models

A **general model** (a large language model) can do almost anything with the right prompt: classify, extract, summarise, reason, write. That flexibility costs compute: every call runs a large model.

A **specialist model** is built or trained for one kind of task. Common specialists in an AI app:

| Specialist | Job | Example use in a support app |
|---|---|---|
| **Embedding model** | Turns text into vectors for search | Finding the right help-centre passage |
| **Reranker** | Scores how well passages match a question | Putting the best passage first |
| **OCR and layout models** | Read text and tables from scans | Reading supplier invoices |
| **Speech models** | Speech-to-text and text-to-speech | Call transcripts, voice replies |
| **Small classifiers** | Pick one label from a fixed set | Routing tickets, flagging unsafe messages |

Most are much smaller than a general model, so they run faster and cost less per request. Many can run on your own hardware.

## Decide with numbers

Don't choose from a leaderboard or a vendor's claims. Measure on **your** data:

- **Accuracy on your evaluation set**: hit rate for search, field accuracy for extraction, correct labels for routing.
- **Latency**: time per request, and at the 95th percentile, not just the average.
- **Cost per thousand requests**: from the provider's current pricing page, or your own hardware cost.
- **Data handling**: where the data goes, whether it is stored, and whether you can run the model yourself.

Put the results in a table per task. The winner is the cheapest, fastest option that meets your accuracy bar, not the one with the highest score at any price.

## A worked comparison

An illustrative result for the TrailMart assistant (your own numbers will differ):

| Task | General model | Specialist | Choice |
|---|---|---|---|
| Search | Not designed for it | Embedding model + reranker: accurate, fast | Specialist |
| Invoice OCR | Good on messy scans, slower | Layout model: good on clean scans, fast | Specialist, with general model for messy scans |
| Routing | Accurate, slower and costlier | Small classifier: similar accuracy, fast | Specialist |
| Answer writing | Clear, grounded replies | Not suitable | General |

## Fine-tuned and distilled models

A **small fine-tuned** model is a small general model trained further on your own examples for one task. A **distilled** model is a small model trained to copy a large model's outputs on that task. For one **high-volume** task with clear right answers, such as classifying tickets, either can replace a large model at a fraction of the cost per request. You need labelled examples, an evaluation set and a plan to retrain when the task changes. Fine-tuning is covered in more depth when we look at open models.

## Mix them

The usual production shape is a mix: **specialists for the pipeline steps**, a **general model for reasoning and writing**.

```
ticket -> small classifier (route)
       -> embedding search + reranker (find passages)
       -> general model (write the answer with citations)
```

Each step gets the cheapest model that does it well, and the expensive model only does the part that needs it.

## Re-check as models change

Models change quickly. A general model may become cheap enough to replace a specialist, or a new specialist may beat your current one. Keep the comparison table in your repository, and rerun it when a relevant model is released or your traffic changes. Your evaluation set makes this a short job.

## Try it

1. List the steps of your AI feature: search, extraction, routing, writing.
2. For one step, pick a general model and a specialist (for example, a small classifier or an embedding model).
3. Run both on the same 30 labelled examples and record accuracy and time per request.
4. Look up the current price of each, or estimate the hardware cost, and fill in a comparison table.
5. Write down your choice and the condition that would change it.

## Common mistakes

- Sending every task to the largest model by default.
- Choosing a specialist from a public benchmark without testing on your data.
- Comparing only accuracy, ignoring latency and cost.
- Never revisiting the choice after new models arrive.

## Key terms

- **General model**: a large model that handles many kinds of task through prompts.
- **Specialist model**: a model built or trained for one kind of task.
- **Reranker**: a model that scores how well passages match a question.
- **Distillation**: training a small model to copy a larger model's outputs on a task.
