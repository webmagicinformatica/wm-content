# Capstone 1: a RAG document assistant with real evaluation numbers

Plenty of people can show a chatbot that answers questions about a PDF. Far fewer can show a results table, explain why version two beats version one, and list the questions it still gets wrong. That second kind of project is what convinces a hiring manager or a team lead. This capstone builds one.

## The brief

Build a **document assistant** over a real document set you choose:

- your team's internal docs (if you may use them), a product manual, a set of public policies, or a government scheme's guidelines;
- **at least 20 documents**, including at least one **table** or a **PDF**, so parsing is a real problem;
- answers **with citations** to the exact chunk or page, and a clear **"I don't know"** when the documents don't contain the answer.

## The build order

Build and check each stage before the next. A problem found early is cheap; found at the end, it hides inside every number.

1. **Parse and check**: extract text from each format, and look at the output. Are tables still readable? Are headers and footers repeated on every page?
2. **Chunk**: split by headings or sections, with sizes that keep one idea together; keep the document title, section and page with each chunk.
3. **Index with hybrid search**: vector search for meaning plus keyword search (BM25) for exact terms such as codes and acronyms, combined with reciprocal rank fusion.
4. **Rerank**: score the top candidates with a reranker and keep the best few.
5. **Answer with citations**: a prompt that allows only the retrieved chunks, cites their ids, and says "I don't know" when they don't answer the question.
6. **Grounding check**: verify that each claim in the answer is supported by a cited chunk; if not, regenerate or fall back to "I don't know".

## The evaluation

- **A golden set of at least 40 questions**, written from the documents, each with the expected source chunk and the key facts of a correct answer. Include question types: simple lookups, table questions, acronyms, two-document questions and questions with no answer in the set.
- **Retrieval metrics**: **hit@5** (is a correct chunk in the top five?) and **MRR** (mean reciprocal rank: how high the first correct chunk appears, on average).
- **Answer quality**: fact checks (does the answer contain the key facts?) and **faithfulness** judged by a model you have **calibrated** against your own labels on a sample.
- **Pass rates per question type**, because an overall average hides where it fails.

## What usually breaks

| Failure | Typical cause | Typical fix |
|---|---|---|
| Table questions | Rows flattened into one line of text | Parse tables to Markdown, chunk by row groups |
| Acronyms and codes | Vector search misses exact strings | Hybrid search with BM25, a glossary |
| Two-document questions | Top results all from one document | Retrieve more, then rerank; query decomposition |
| Stale pages | Old versions still in the index | Re-index on change, filter by date or version |

Show each failure with a real example: the question, what was retrieved, the wrong answer, and what you changed.

## The write-up

Your `REPORT.md` should fit on a few pages:

- the **architecture** as a simple diagram;
- **numbers before and after each improvement** (at least two versions) on the same golden set;
- **known limits** and at least three explained failures;
- **cost per question** from your usage log (tokens times the provider's current prices, or the illustrative table in your code, labelled as such) and latency.

## Presenting it

In a portfolio or an interview, lead with the problem and the numbers, not the framework. A strong two-minute story: "I built an assistant over 24 policy documents. Hybrid search raised hit@5 on acronym questions; table questions were the weakest type until I changed parsing. It still fails on questions that span two documents, and here's why." Honest failures show judgement, which is what reviewers look for.

## Try it

1. Choose your document set and check you are allowed to use it.
2. Write ten golden questions now, before building anything, including two with no answer.
3. Sketch your architecture diagram.
4. Nothing to clean up yet.

## Common mistakes

- Building everything, then evaluating once at the end.
- A golden set written by looking at the system's own answers.
- Reporting one overall score and hiding the weak question types.
- No "I don't know" path, so the assistant guesses.

## Key terms

- **Golden set**: questions with known correct sources and answers, used for every version.
- **hit@5**: the share of questions with a correct chunk in the top five results.
- **MRR**: the average of 1 divided by the rank of the first correct result.
- **Grounding check**: verifying that an answer's claims come from its cited sources.
