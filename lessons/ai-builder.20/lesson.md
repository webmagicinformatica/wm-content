# Measuring RAG: retrieval hit rate vs answer faithfulness

A customer asks how long they have to return a tent, and your assistant says 60 days. The policy says 30. Was the wrong passage retrieved, or did the model ignore the right one? If you only score the final answer, you can't tell, and you may spend a week fixing the wrong stage.

A retrieval-augmented generation (RAG) system has two stages: **retrieval** finds passages, and **generation** writes the answer from them. Measure them apart.

## Retrieval metrics

For each golden case you know which document, or chunk, should be found. Retrieval metrics check whether it was found, and how high it ranked.

- **Hit rate**, or hit@k: the share of questions where at least one correct chunk appears in the top k results. With k = 5, "hit@5 = 0.84" means the right passage was in the top five for 84 percent of questions. **Recall at k** is different: the share of *all* relevant chunks that appear in the top k. The two are the same only when each question has exactly one relevant chunk; when an answer needs two passages, finding one gives a hit but only half the recall.
- **Mean reciprocal rank (MRR)**: for each question, take 1 divided by the rank of the first correct chunk (1 for first place, 0.5 for second, 0.33 for third, 0 if it's missing), then average. MRR rewards putting the right passage near the top, which matters because models pay most attention to the first passages and you may keep only a few after reranking.

These need no model calls to score, so they are fast and cheap. You can run them on every change to chunking, embeddings, hybrid search or reranking.

## Answer metrics

Answer metrics look at the text the model wrote.

- **Faithfulness** (also called groundedness): is every claim in the answer supported by the retrieved passages? An answer can be correct by luck and still unfaithful, for example when the model uses what it remembers from training.
- **Answer relevance**: does the answer address the question that was asked, rather than a nearby one?
- **Correctness**: does the answer contain the expected facts from the golden set, such as "30 days"?

Correctness and required facts can often be checked with code. Faithfulness and relevance usually need a judge: a model, or a person, that reads the answer next to the passages.

## The four quadrants

Put retrieval and faithfulness side by side and every failure falls into one of four boxes:

| | Answer faithful | Answer not faithful |
|---|---|---|
| **Retrieval good** | The goal | Prompt or model problem: the right text was there and was ignored or misread |
| **Retrieval bad** | An honest "I don't know": acceptable | Dangerous: a confident answer with nothing behind it |

The bottom-right box is the one to fear: the assistant invents an answer when nothing relevant was retrieved. A threshold on retrieval scores and a prompt that allows "I don't know" move cases from the bottom right to the bottom left.

The quadrants also tell you where to fix:

- Low hit rate: work on parsing, chunking, embeddings, hybrid search or reranking.
- Good hit rate but low faithfulness: work on the prompt, the order and number of passages, or the model.

## Tools

Open-source tools such as **Ragas**, **DeepEval** and **promptfoo** provide these metrics and more. They save time, but read what each metric computes before you trust it. Some "faithfulness" scores split the answer into claims with a model and check each claim with another model call. That is useful, but it inherits the judge's mistakes and costs model calls. A metric with the same name can mean different things in different tools.

## Track numbers per change

Keep a small table in your repository and add a row for every meaningful change:

| Version | hit@5 | MRR | Faithfulness | Facts pass |
|---|---|---|---|---|
| v1 vector search | 0.72 | 0.55 | 0.80 | 0.70 |
| v2 hybrid search | 0.88 | 0.69 | 0.82 | 0.78 |
| v3 hybrid + rerank | 0.88 | 0.81 | 0.90 | 0.84 |

These numbers are illustrative. The pattern is what matters: hybrid search raised the hit rate; reranking raised MRR, and faithfulness rose with it because the best passage moved to the top.

## Try it

1. Take ten golden cases and write the expected source document for each.
2. Run only the retrieval step and record the rank of the first chunk from that document (or "missing").
3. Compute hit@5 and MRR by hand or with a few lines of Python.
4. For three answers, read them next to the retrieved passages and mark each claim as supported or not.
5. Write the four numbers in a table with today's date and the version of your code.

## Common mistakes

- Scoring only the final answer, so you can't tell which stage failed.
- Treating a correct answer as faithful when the passages didn't support it.
- Trusting a tool's metric without reading how it is computed.
- Measuring once and never again; the numbers matter only when you compare versions.

## Key terms

- **Hit rate (hit@k)**: the share of questions with at least one correct chunk in the top k results.
- **Recall at k**: the share of all relevant chunks found in the top k; equal to hit rate only with one relevant chunk per question.
- **Mean reciprocal rank (MRR)**: the average of 1 divided by the rank of the first correct chunk.
- **Faithfulness**: every claim in the answer is supported by the retrieved text.
- **Answer relevance**: the answer addresses the question that was asked.
