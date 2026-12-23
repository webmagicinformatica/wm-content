# Evaluating RAG and agents: retrieval, groundedness and trajectories

The helpdesk's end-to-end score drops from 90% to 70% after a change. Did search fetch the wrong articles, or did the model ignore the right ones? One end-to-end number can't tell you. Evaluate the parts separately so you know which part to fix.

## Two halves of RAG

Retrieval-augmented generation (RAG) has two halves:

1. **Retrieval**: the question goes to a search step, which returns chunks of your documents.
2. **Generation**: the model writes an answer from the question and those chunks.

Each half has its own question: *did we fetch the right documents?* and *did the answer use them faithfully?*

## Retrieval metrics

- **Hit rate or recall at k**: is the expected document among the top k results (for example the top 3)? Averaged over the eval set, this is the headline retrieval number.
- **Context precision**: how much of what was retrieved is relevant. Irrelevant chunks make prompts longer, cost more and distract the model.

Both need labels: each eval case records its **expected source** document. That is why the eval set from earlier has an `expected_source` field.

Retrieval scores are cheap: no model call is needed to check whether `export` is in the list of returned article ids.

## Generation metrics

- **Faithfulness (groundedness)**: every claim in the answer is supported by the retrieved context. Usually scored by a judge model that checks claims against the context.
- **Answer relevance**: the answer addresses the question that was asked.
- **Correct refusals**: when the context doesn't contain the answer, the system says so instead of guessing. A faithful refusal is a success, not a failure.

## Evaluating agents

An agent calls a model and tools in a loop. Score both:

- **The outcome**: was the task completed correctly?
- **The trajectory**: which tools it called, with which arguments, how many steps, what it cost, and whether it stopped when it should.

A correct outcome can hide a bad trajectory: wasted calls, a risky action, or a loop that only stopped by luck.

## Worked example: one agent trajectory

```text
step 1  search_kb(query="export pdf")      ok: expected tool
step 2  search_kb(query="export pdf")      repeated call
step 3  create_ticket(priority="urgent")   not needed
result  correct answer, 3 steps, 2 extra calls
```

An outcome-only eval passes this run. A trajectory eval flags the repeated call (cost and latency) and the unneeded urgent ticket (a real action with side effects). Trajectory checks can be code: "expected tools were called", "no tool called twice with the same arguments", "steps ≤ 4", "no `create_ticket` for informational questions".

## Layers of evals

Build an eval per component plus an end-to-end eval:

| Low score in | Likely cause | Where to fix |
|---|---|---|
| Retrieval hit rate | Chunking, search method, missing or outdated documents | The index and ingestion |
| Faithfulness | Prompt doesn't insist on using context; weak model | Prompt rules, model choice |
| Refusals | No rule for "not in the articles" | Prompt rules, eval cases |
| Trajectory | Vague tool descriptions, no step limits | Tool schemas, agent limits |

When the end-to-end score drops, the component scores show where.

## Tools and their metrics

Ragas, DeepEval, promptfoo and the observability platforms (for example Langfuse and Arize Phoenix) offer metrics such as context recall, context precision, faithfulness and answer relevance. Names are similar across tools but calculations differ, and many rely on a judge model with its usual biases. Read how a metric is computed, and check it against a few hand-labelled cases, before you trust it.

## Try it

1. For five helpdesk eval cases, write the expected source article.
2. Call the retriever for each question and record whether the expected article is in the top 3 (hit rate).
3. For the same cases, read each answer and mark every claim that isn't in the retrieved articles.
4. Decide which half needs work first, from the two numbers.

## Common mistakes

- Only an end-to-end score, so every failure becomes a guessing game.
- Counting a correct refusal as a failure.
- Scoring an agent only by its final answer.
- Trusting a tool's "faithfulness" metric without knowing how it is calculated.

## Key terms

- **Recall at k / hit rate**: share of cases where the expected document is in the top k results.
- **Context precision**: share of retrieved content that is relevant.
- **Faithfulness / groundedness**: claims supported by the retrieved context.
- **Trajectory**: the sequence of model and tool calls an agent made.
- **End-to-end eval**: scoring the final output of the whole system.
