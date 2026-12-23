# Evaluating retrieval and agents

A RAG assistant gives a wrong answer about refund deadlines. Is the model to blame, or did retrieval hand it the wrong passages? An agent books a meeting in the wrong time zone. Did it pick the wrong tool, pass a wrong argument, or reason badly between steps? Judging only the final answer cannot tell you. You evaluate **retrieval** and **agent behaviour** as separate stages, each with its own metrics.

## Retrieval metrics

Build a test set where each question has one or more **expected sources** (documents or chunks that contain the answer). Then measure what retrieval returns:

| Metric | Meaning |
|---|---|
| **Recall@k** | Of the expected sources, how many appear in the top *k* results? |
| **Precision@k** | Of the top *k* results, how many are relevant? |
| **Context relevance** | Are the retrieved chunks about the question (judged by a model)? |
| **Context coverage** | Do the chunks contain everything the reference answer needs? |
| **Retrieval latency** | How long retrieval takes, p50 and p90 |

**Context matching** is the simplest form: for each question, tick if an expected source is in the results and cross if not. Low recall means the answer was never in the context, so no prompt change will fix it. High recall with low precision means the model has to dig the answer out of noise, which raises cost and the risk of mixing facts.

```python
def precision_recall_at_k(retrieved, expected, k=5):
    top = retrieved[:k]
    hits = len(set(top) & set(expected))
    return hits / k, hits / len(expected)

# one test case: document IDs returned by the Retrieve API vs the expected sources
p, r = precision_recall_at_k(["refunds-v3", "shipping", "refunds-v2", "faq", "returns"],
                             ["refunds-v3", "returns"])
print(f"precision@5={p:.2f} recall@5={r:.2f}")   # precision@5=0.40 recall@5=1.00
```

## Testing chunking and embedding changes

Chunk size, overlap, chunking strategy, embedding model and reranking all change what comes back. Compare them fairly:

1. Keep **one fixed question set** with expected sources.
2. Build a second knowledge base (or index) with the new setting. Changing the embedding model always means re-embedding everything.
3. Run the same questions against both and compare recall@k, precision@k, latency and cost.
4. Only then judge the final answers, because better retrieval usually lifts correctness and faithfulness.

**Amazon Bedrock RAG evaluation** automates much of this: a **retrieve-only** job scores context relevance and context coverage, and a **retrieve-and-generate** job scores correctness, faithfulness and citation quality for a knowledge base or for your own RAG outputs.

## Agent metrics

An agent run is a sequence of decisions. Measure the outcome and the path:

- **Task completion rate**: did the agent finish the task correctly? This is the headline metric.
- **Correct tool choice**: at each step, did it call the tool a reference trajectory expects?
- **Tool argument accuracy**: were the arguments right (the date, the ID, the time zone)?
- **Number of steps**: more steps than needed means wasted tokens and more chances to fail.
- **Cost and latency per task**: tokens and time across all steps.

For **reasoning quality** in multi-step workflows, read the **traces**: the plan, each tool call and result, and the next decision. A judge model can score a trace for whether each step followed logically from the previous result. Errors often appear in the middle: the tool returned the right data, and the agent misread it.

## Agent evaluation services

- **AgentCore Evaluations** evaluates agents running on **Amazon Bedrock AgentCore**, with built-in and custom evaluators, including **online evaluation** of live traces in production.
- **Amazon Bedrock Agents Classic** (the original Bedrock Agents, closed to new customers since July 2026 with AgentCore recommended instead) produces a **trace** for each invocation: orchestration steps, action group calls and knowledge base lookups. Existing users evaluate those traces against expected tool calls and outcomes.

## Synthetic test generation

Hand-written test sets are small. To widen coverage, use a foundation model to **generate questions from your documents**: for each chunk, ask for realistic questions it answers, which gives you question and expected-source pairs automatically. For agents, generate task variations (different dates, names, edge cases). Always have a person review a sample, remove duplicates and unrealistic questions, and keep real user questions in the mix, because synthetic questions tend to reuse the document's own wording and make retrieval look better than it is.

## Worked example

A support team tests a change from fixed-size to hierarchical chunking on 120 questions. Recall@5 rises from 0.78 to 0.91; precision@5 is unchanged; latency is similar. In the agent suite, the "change booking" task completes in 86 of 100 runs; traces of the 14 failures show the agent calling `get_booking` correctly but passing the date in the wrong format to `update_booking`. The fix is in the tool schema description, not the model.

## Exam tips

- Wrong answers with the right document missing from the context: a **retrieval** problem; measure **recall@k** or **context coverage**.
- Compare chunking or embedding options on the **same question set**; a new embedding model requires **re-embedding**.
- The headline agent metric is **task completion rate**; diagnose failures from **traces** (tool choice, arguments, steps).
- Agents on AgentCore: **AgentCore Evaluations**; Bedrock Agents Classic: evaluate its **traces**.

## Key terms

- **Recall@k / precision@k**: share of expected sources found in the top k; share of top-k results that are relevant.
- **Reference trajectory**: the expected sequence of tool calls for a task.
- **Synthetic test generation**: using a model to create test questions from source documents.
