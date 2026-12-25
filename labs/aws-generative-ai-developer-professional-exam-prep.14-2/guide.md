# Lab: Measure retrieval quality with a golden set: hit rate and MRR

**Goal:** write a small golden dataset of questions with the passage that answers each one, measure three retrievers (vector, hybrid, hybrid plus reranking) with **hit rate at k** and **mean reciprocal rank (MRR)**, and decide from numbers, not impressions, which retrieval setup to ship.

**Where and cost:** your own AWS account, in AWS CloudShell, Regions US East (N. Virginia) `us-east-1` and US West (Oregon) `us-west-2` (for the reranker). About 20 minutes. About 40 short embedding calls and 10 rerank queries cost a fraction of a cent; check the current Amazon Bedrock pricing page. Nothing is created in your account.

**Before you start:**

- Do the lab "Improve retrieval with hybrid scoring, reranking and query decomposition" first. This lab reuses its `retrieval.py`. If you deleted it, create it again from step 1 of that lab.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`, in the folder that holds `retrieval.py`.

## 1. Write the golden set

Each question is paired with the index of the passage in `retrieval.DOCS` that answers it. Write questions the way users ask them, not copied from the passages. Create `golden.py` with `nano golden.py`, paste and save:

```python
# (question, index of the passage that answers it)
GOLDEN = [
    ("How many paid holiday days do I get each year?", 0),
    ("How early do I need to ask my boss for time off?", 1),
    ("Can I keep holiday I didn't use this year?", 2),
    ("When do I need a doctor's note if I'm ill?", 3),
    ("How long is maternity leave?", 4),
    ("What's the deadline for claiming back money I spent?", 5),
    ("Can I fly business class to Singapore?", 6),
    ("What's the hotel budget in Paris?", 7),
    ("Can I work from home on Mondays and Fridays?", 8),
    ("Can I work from my parents' house in Italy for a month?", 9),
]
```

Ten questions is enough to learn the method; a real golden set has 50 to a few hundred, reviewed by people who know the documents, and grows with every bad answer reported by users.

## 2. Write the evaluator

Create `evaluate.py` with `nano evaluate.py`, paste and save:

```python
from golden import GOLDEN
from retrieval import hybrid_scores, rerank, top, vector_scores


def ranked_vector(q):
    return top(vector_scores(q), k=5)


def ranked_hybrid(q):
    return top(hybrid_scores(q), k=5)


def ranked_reranked(q):
    cands = top(hybrid_scores(q), k=6)
    return [i for i, _ in rerank(q, cands, n=5)]


def evaluate(name, retriever, k=3):
    hits, rr, misses = 0, 0.0, []
    for q, want in GOLDEN:
        ranked = retriever(q)
        if want in ranked[:k]:
            hits += 1
        if want in ranked:
            rr += 1 / (ranked.index(want) + 1)  # 1 for first place, 1/2 for second, ...
        if not ranked or ranked[0] != want:
            misses.append((q, ranked[:3]))
    n = len(GOLDEN)
    print(f"{name:10} hit@{k} = {hits / n:.2f}   MRR = {rr / n:.2f}")
    return misses


if __name__ == "__main__":
    evaluate("vector", ranked_vector)
    evaluate("hybrid", ranked_hybrid)
    misses = evaluate("reranked", ranked_reranked)
    print("\nNot ranked first after reranking:")
    for q, ranked in misses:
        print(f"  {q}  -> top 3 {ranked}")
```

The two metrics:

- **hit@3**: the share of questions whose right passage is anywhere in the top 3. If you send 3 passages to the model, this is the share of questions it can possibly answer.
- **MRR**: the average of 1/rank of the right passage (1 if first, 0.5 if second, 0.33 if third, 0 if not found). It rewards putting the right passage **first**.

## 3. Run it

```bash
python3 evaluate.py
```

You see three lines such as:

```text
vector     hit@3 = 0.90   MRR = 0.78
hybrid     hit@3 = 0.90   MRR = 0.80
reranked   hit@3 = 1.00   MRR = 0.95
```

Your numbers will differ. Typically reranking gives the highest MRR, and the misses list shows which questions still fail and what came first instead. Questions with different words from the passage (for example "maternity leave" against "parental leave", or "claiming back money" against "expenses") are where pure keyword matching struggles and embeddings or reranking help.

## 4. Use the numbers

1. Make a change and measure again. For example, in `retrieval.py` change `alpha=0.6` in `hybrid_scores` to `alpha=0.3` (more weight on keywords), save, and run `python3 evaluate.py` again. Did hybrid get better or worse?
2. Put `alpha` back to `0.6`.

That is the loop: one golden set, one command, a number before and after every change to chunking, embedding model, hybrid weights or reranking. In a pipeline you'd fail the build if MRR drops below the last released value.

For whole RAG systems, **Amazon Bedrock evaluations** can also run **RAG evaluation** jobs on a knowledge base, scoring retrieval (context relevance and coverage) and generated answers (correctness, faithfulness) with an LLM as judge, and for agents, **Amazon Bedrock AgentCore Evaluations** scores tool choice and task completion. They complement, not replace, a fast golden-set check like this one.

## Check your work

- `evaluate.py` prints hit@3 and MRR for all three retrievers.
- You can say which retriever scored best and name one question it still gets wrong.
- You measured the effect of changing `alpha` and put it back.

## Clean up

Nothing was created in your account. Remove the files if you like: `rm golden.py evaluate.py`.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'retrieval'`**: run the commands in the folder that holds `retrieval.py`.
- **Rerank errors**: see the troubleshooting of the reranking lab; you can still compare vector and hybrid by commenting out the `reranked` line.
- **All scores are 1.00**: the golden questions are too easy; write questions in different words from the passages, as users do.
