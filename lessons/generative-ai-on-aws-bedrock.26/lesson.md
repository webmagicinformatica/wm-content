# Evaluating knowledge bases and RAG applications

A customer asks the Ridgeway Gear assistant about the tent warranty and gets a wrong answer. Is the model making things up, or did the knowledge base hand it the sizing guide instead of the warranty page? A RAG application has two stages, retrieval and generation, and either one can fail. Evaluating them separately tells you which knob to turn.

## Two kinds of RAG evaluation job

Amazon Bedrock runs RAG evaluation jobs scored by a judge model. You pick one of two modes.

| Mode | What it evaluates | Example metrics |
|---|---|---|
| Retrieve only | The passages the knowledge base returns | Context relevance, context coverage |
| Retrieve and generate | The passages and the final answer | Correctness, completeness, faithfulness, citation precision, citation coverage, harmfulness and others |

- **Context relevance**: are the retrieved passages about the question?
- **Context coverage**: do they contain everything needed to answer it? This needs expected passages or a ground-truth answer.
- **Faithfulness**: does the answer stick to the retrieved passages, or add claims they don't support?
- **Correctness** and **completeness**: compared with the ground-truth answer.
- **Citation precision** and **citation coverage**: do the citations point to passages that really support the answer, and are the answer's claims cited?

## The dataset

A JSONL file in S3 with one question per line and its **ground-truth answer** (and, for coverage, the expected passages). A line looks like this:

```json
{"conversationTurns": [{"prompt": {"content": [{"text": "How long is the tent warranty?"}]}, "referenceResponses": [{"content": [{"text": "Two years against manufacturing faults."}]}]}]}
```

The text in this example is illustrative. Write ground-truth answers from your real documents.

You can also evaluate a RAG system **outside Bedrock** by bringing its responses (the retrieved passages and the answer) in the dataset, so the same metrics compare your current system with a Bedrock knowledge base. That is a fair way to decide whether a move is worth it.

## Reading the results: which knob to turn

This is the most useful part of RAG evaluation.

| What you see | What it means | What to fix |
|---|---|---|
| Low context relevance | Retrieval brings back the wrong passages | Documents, chunking, metadata filters, reranking |
| Low context coverage | The right passages are missing or cut off | Missing documents, chunk size, number of results |
| Good context, low faithfulness | The model ignores or goes beyond the passages | The prompt (for example "answer only from the sources") or the model |
| Good faithfulness, low correctness | The documents themselves are wrong or outdated | The documents |

Most RAG failures are retrieval failures. Look at retrieval scores first.

## Compare configurations

Because the questions stay the same, you can compare settings side by side:

- default chunking versus hierarchical chunking;
- 3 results versus 8 results;
- with and without a reranking model;
- a managed knowledge base versus a customer-managed one.

Change one setting per run, as with any evaluation.

## Offline and online signals

An evaluation job is **offline**: a fixed set of questions, run when you choose. Pair it with **online** signals from real traffic:

- **user feedback**, such as thumbs up or down on answers;
- **grounding-check scores** from Amazon Bedrock Guardrails, which score each live answer for grounding and relevance.

When online signals drop, add the failing questions to the offline dataset.

## Worked example: the tent warranty

Ridgeway Gear runs a retrieve-only job on 20 questions. Context relevance is low for warranty questions. Opening the examples shows that the sizing guide is retrieved because both documents mention "tents". The team adds a `category` metadata field, filters on it, and reruns: relevance rises. A retrieve-and-generate job then shows good faithfulness, so the prompt and model are fine. Without separate scores, the team might have spent days rewriting a prompt that was never the problem.

## Try it

1. Write five warranty and returns questions with ground-truth answers from your lab documents.
2. In Amazon Bedrock > Evaluations, create a RAG evaluation job, retrieve only, on your knowledge base.
3. Read context relevance and open the lowest example.
4. Clean up: delete the results prefix if you don't need it.

## Common mistakes

- Changing the prompt when the real problem is retrieval.
- Running only retrieve-and-generate jobs, so you can't tell which stage failed.
- Ground-truth answers written from memory instead of from the documents.
- Treating offline scores as the whole story without user feedback.

## Key terms

- **Context relevance**: whether retrieved passages relate to the question.
- **Context coverage**: whether retrieved passages contain what is needed.
- **Faithfulness**: whether the answer sticks to the retrieved passages.
- **Citation precision**: whether citations point to passages that support the answer.
- **Ground truth**: the correct answer you compare against.
