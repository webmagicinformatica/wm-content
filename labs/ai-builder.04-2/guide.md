# Lab: Hybrid search, reranking and answers with citations

**Goal.** Turn the index from the previous lab into answers you can trust. You add BM25 keyword search and merge it with vector search using reciprocal rank fusion, add a category filter, rerank the top 15 candidates with an LLM and keep the best 4 above a relevance threshold, then answer with cited passage ids that your code verifies, or "I don't know".

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 40 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab, with `index.db` built:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
uv run python -m copilot.rag.index
```

## 1. Settings for retrieval

1. Replace `copilot/settings.py` with this complete version. The only change is the three retrieval settings at the end of the `Settings` class, right after `LLM_FAULT_RATE`:

```python
"""All configuration in one place, read from environment variables (and a local .env file)."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()  # reads .env if it exists; real environment variables win


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


@dataclass(frozen=True)
class Settings:
    LLM_BASE_URL: str = field(default_factory=lambda: _env("LLM_BASE_URL", "http://localhost:11434/v1"))
    LLM_API_KEY: str = field(default_factory=lambda: _env("LLM_API_KEY", "ollama"))
    LLM_MODEL: str = field(default_factory=lambda: _env("LLM_MODEL", "qwen2.5:1.5b"))
    LLM_FALLBACK_MODEL: str = field(default_factory=lambda: _env("LLM_FALLBACK_MODEL", "qwen2.5:0.5b"))
    EMBED_MODEL: str = field(default_factory=lambda: _env("EMBED_MODEL", "nomic-embed-text"))
    MAX_TOKENS: int = field(default_factory=lambda: int(_env("MAX_TOKENS", "512")))
    TIMEOUT_S: float = field(default_factory=lambda: float(_env("TIMEOUT_S", "60")))
    DAILY_TOKEN_BUDGET: int = field(default_factory=lambda: int(_env("DAILY_TOKEN_BUDGET", "200000")))
    PROMPT_VERSION: str = field(default_factory=lambda: _env("PROMPT_VERSION", "answer_v1"))
    APP_API_KEY: str = field(default_factory=lambda: _env("APP_API_KEY", ""))
    # reliability (added with retries, fallback and the cache)
    MAX_RETRIES: int = field(default_factory=lambda: int(_env("MAX_RETRIES", "3")))
    RETRY_BASE_S: float = field(default_factory=lambda: float(_env("RETRY_BASE_S", "1")))
    RETRY_MAX_WAIT_S: float = field(default_factory=lambda: float(_env("RETRY_MAX_WAIT_S", "20")))
    RETRY_DEADLINE_S: float = field(default_factory=lambda: float(_env("RETRY_DEADLINE_S", "90")))
    CACHE_TTL_S: int = field(default_factory=lambda: int(_env("CACHE_TTL_S", "3600")))
    LLM_FAULT_RATE: float = field(default_factory=lambda: float(_env("LLM_FAULT_RATE", "0")))
    # retrieval (added with hybrid search and reranking)
    RERANK_MODEL: str = field(default_factory=lambda: _env("RERANK_MODEL", ""))  # empty: use LLM_MODEL
    RERANK_THRESHOLD: float = field(default_factory=lambda: float(_env("RERANK_THRESHOLD", "0.5")))
    RETRIEVE_K: int = field(default_factory=lambda: int(_env("RETRIEVE_K", "15")))

    def __getattr__(self, name: str):
        # settings.llm_model works as well as settings.LLM_MODEL
        if name.upper() != name:
            return getattr(self, name.upper())
        raise AttributeError(name)


def load_settings() -> Settings:
    return Settings()


settings = load_settings()
```

2. Replace `.env.example` with this version, which documents them. It holds no secrets:

```text
# Copy to .env and change what you need. Never put a real key in this file: it is committed.
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen2.5:1.5b
LLM_FALLBACK_MODEL=qwen2.5:0.5b
EMBED_MODEL=nomic-embed-text
MAX_TOKENS=512
TIMEOUT_S=60
DAILY_TOKEN_BUDGET=200000
PROMPT_VERSION=answer_v1
# Reliability: retries, fallback, cache and simulated failures
MAX_RETRIES=3
RETRY_BASE_S=1
RETRY_MAX_WAIT_S=20
RETRY_DEADLINE_S=90
CACHE_TTL_S=3600
LLM_FAULT_RATE=0
# Retrieval: candidates from hybrid search, reranking model (empty = LLM_MODEL) and relevance threshold
RETRIEVE_K=15
RERANK_MODEL=
RERANK_THRESHOLD=0.5
```

`RETRIEVE_K` is how many candidates hybrid search passes to the reranker. `RERANK_THRESHOLD` is the score a passage needs to be used at all.

## 2. Hybrid search, a category filter and an LLM reranker

Replace `copilot/rag/search.py` with this version. `vector_search` is unchanged. New are:

- `bm25_search`: keyword search with BM25. Its tokenizer keeps hyphenated codes such as `TM-51843` as one token.
- `hybrid_search(q, k=8, category=None)`: runs both searches (top `k` each) and merges them with reciprocal rank fusion, `1 / (60 + rank)` summed over the two lists. `category` filters on the column the index already stores (`returns`, `delivery`, `product`, `account`, `other`).
- `rerank(q, chunks, keep=4, threshold=...)`: asks the model, for each candidate, whether the passage answers the question, scores yes as 1 and no as 0, and keeps the best `keep` at or above the threshold. It can return an empty list; if every model call fails, it raises the error instead, so an outage is not mistaken for "nothing relevant".

```python
"""Search the index. Every function returns a list of chunk dicts:
{id, doc, title, section, page, text, score}, best first.

vector_search: meaning (embeddings).  bm25_search: exact words and codes.
hybrid_search: both, merged with reciprocal rank fusion, with an optional category filter.
rerank: an LLM scores each candidate's relevance; weak candidates are dropped."""

import json
import re

import numpy as np
from rank_bm25 import BM25Okapi

from copilot.llm import LLMError, chat, embed
from copilot.rag.index import QUERY_PREFIX, connect
from copilot.settings import settings

FIELDS = ("id", "doc", "title", "section", "page", "text")
TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")  # keeps "tm-51843" and "care-tents" as one token
RRF_K = 60  # the usual constant in reciprocal rank fusion


def _load(category: str | None = None):
    con = connect()
    sql = "SELECT id, doc, title, section, page, text, embedding FROM chunks"
    rows = con.execute(sql + (" WHERE category = ?" if category else ""), (category,) if category else ()).fetchall()
    con.close()
    return rows


def _as_dict(row, score: float) -> dict:
    return {**{f: row[f] for f in FIELDS}, "score": float(score)}


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


def vector_search(q: str, k: int = 8, category: str | None = None) -> list[dict]:
    """Cosine similarity between the question's embedding and every chunk's embedding."""
    rows = _load(category)
    if not rows:
        return []
    matrix = np.array([json.loads(r["embedding"]) for r in rows], dtype=float)
    query = np.array(embed([QUERY_PREFIX + q])[0], dtype=float)
    scores = matrix @ query / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(query) + 1e-12)
    best = np.argsort(-scores)[:k]
    return [_as_dict(rows[i], scores[i]) for i in best]


def bm25_search(q: str, k: int = 8, category: str | None = None) -> list[dict]:
    """Keyword search with BM25. Chunks that share no word with the question are left out."""
    rows = _load(category)
    if not rows:
        return []
    bm25 = BM25Okapi([tokenize(r["text"]) for r in rows])
    scores = bm25.get_scores(tokenize(q))
    best = [i for i in np.argsort(-scores)[:k] if scores[i] > 0]
    return [_as_dict(rows[i], scores[i]) for i in best]


def hybrid_search(q: str, k: int = 8, category: str | None = None) -> list[dict]:
    """Run both searches (top k each) and merge them with reciprocal rank fusion: score = sum of 1 / (60 + rank).
    A chunk near the top of both lists beats a chunk found by only one."""
    lists = [vector_search(q, k=k, category=category), bm25_search(q, k=k, category=category)]
    fused, chunks = {}, {}
    for results in lists:
        for rank, c in enumerate(results, start=1):
            fused[c["id"]] = fused.get(c["id"], 0.0) + 1.0 / (RRF_K + rank)
            chunks.setdefault(c["id"], c)
    best = sorted(fused, key=fused.get, reverse=True)[:k]
    return [{**chunks[i], "score": fused[i]} for i in best]


RERANK_QUESTION = "Is the passage relevant to the question, so that it helps to answer it? Answer yes or no."


def _rerank_score(q: str, chunk: dict) -> float:
    """Ask the model to judge one passage. A small local model judges yes or no more reliably than on a 0 to 10 scale."""
    r = chat(
        [{"role": "user", "content": f"Passage:\n{chunk['text']}\n\nQuestion: {q}\n\n{RERANK_QUESTION}"}],
        model=settings.RERANK_MODEL or None, max_tokens=2, temperature=0, prompt_version="rerank_v1",
    )
    return 1.0 if r.text.strip().lower().startswith("yes") else 0.0


def rerank(q: str, chunks: list[dict], keep: int = 4, threshold: float | None = None) -> list[dict]:
    """Score every candidate with the LLM, keep the best `keep` at or above `threshold`.
    Ties keep the order the candidates came in, so hybrid search breaks them."""
    threshold = settings.RERANK_THRESHOLD if threshold is None else threshold
    scored, errors = [], []
    for c in chunks:
        try:
            s = _rerank_score(q, c)
        except LLMError as e:
            s = 0.0  # a failed judgement counts as "not relevant"
            errors.append(e)
        scored.append({**c, "score": s})
    if chunks and len(errors) == len(chunks):
        raise errors[-1]  # the model is down: report an error, not a misleading "nothing relevant"
    scored.sort(key=lambda c: c["score"], reverse=True)  # sort is stable: ties stay in hybrid order
    return [c for c in scored if c["score"] >= threshold][:keep]


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="*")
    ap.add_argument("--mode", choices=["vector", "bm25", "hybrid", "rerank"], default="hybrid")
    ap.add_argument("--category")
    args = ap.parse_args()
    q = " ".join(args.question) or "how do I send back a tent"
    if args.mode == "rerank":
        results = rerank(q, hybrid_search(q, k=15, category=args.category))
    else:
        fn = {"vector": vector_search, "bm25": bm25_search, "hybrid": hybrid_search}[args.mode]
        results = fn(q, k=5, category=args.category)
    for c in results:
        print(f"{c['score']:.3f}  {c['id']:<18} {c['title']} > {c['section']}")
    if not results:
        print("(nothing relevant)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

A small local model judges a plain yes or no more reliably than a 0 to 10 scale, so ties are common; the stable sort keeps them in hybrid order. A hosted rerank API or a cross-encoder returns graded scores instead, and you would only change `_rerank_score`.

## 3. Compare the three searches on one question

1. Ask about an order number from the camping-stove notice, with each mode:

```bash
uv run python -m copilot.rag.search --mode vector "Is there a problem with my order TM-51843?"
uv run python -m copilot.rag.search --mode bm25 "Is there a problem with my order TM-51843?"
uv run python -m copilot.rag.search --mode hybrid "Is there a problem with my order TM-51843?"
```

Expected: vector search puts `faq#7` (the delayed-orders notice) first and the stove notice `faq#4` second, because to an embedding one list of order numbers looks like another. BM25 finds `faq#4` near the top but also ranks unrelated pages that share words like "order". Hybrid search puts `faq#4  Frequently asked questions > Notice: camping stoves` first.

2. Try the category filter:

```bash
uv run python -m copilot.rag.search --mode hybrid --category product "how do I clean it"
```

Only product pages (care, sizing, warranty) come back.

3. Rerank:

```bash
uv run python -m copilot.rag.search --mode rerank "Is there a problem with my order TM-51843?"
uv run python -m copilot.rag.search --mode rerank "What's the best trek near Manali?"
```

Expected: the first keeps `faq#4` first (one or two other notices may also be kept); the second prints `(nothing relevant)`. Reranking makes 15 model calls, so it can take up to half a minute on the Codespace CPU. A repeated run is fast because the judgements come from the response cache.

## 4. Answers with verified citations

1. Your answer prompts from the prompt-engineering lab already tell the model to use only `<help_pages>`, cite ids like `[returns#1]` and say "I don't know" otherwise. Nothing to change there.

2. Create `copilot/rag/answer.py`. It retrieves (hybrid search, then rerank), returns "I don't know" without calling the model when nothing passes the threshold, fills `{{help_pages}}` in the prompt named by `PROMPT_VERSION`, then checks the answer. If the model forgot the ids, it asks once more with a reminder that lists the ids it sent (with an example id such as `[returns#1]` instead, a small model copies the example). Every cited id must be one it sent, and an answer with no citation is not accepted:

```python
"""Answer a question from the help centre: retrieve, rerank, prompt, then check the citations.

    from copilot.rag.answer import answer
    a = answer("Can I return worn hiking boots?")
    a.text, a.citations, a.sources, a.dont_know
"""

import re
from dataclasses import dataclass, field

from copilot.llm import ChatResult, chat
from copilot.prompts import load_prompt
from copilot.rag.search import hybrid_search, rerank
from copilot.settings import settings

DONT_KNOW = ("I don't know. I couldn't find that in our help pages. "
             "You can write to support@example.com, and a person will reply.")
CITE_REMINDER = ("Rewrite your answer. After each fact, cite the id of the passage it comes from, in square brackets. "
                 "The ids you can use are: {ids}")  # list the real ids: an example id would be copied
CITATION = re.compile(r"\[([a-z0-9-]+#\d+)\]")


@dataclass
class Answer:
    text: str
    citations: list[str] = field(default_factory=list)  # chunk ids cited in the text, in order
    sources: list[dict] = field(default_factory=list)   # the chunk dicts sent to the model
    dont_know: bool = False
    reason: str = ""                                     # why the answer is "I don't know", for logs
    result: ChatResult | None = None                     # the model call, if there was one


def format_pages(chunks: list[dict]) -> str:
    """One block per chunk, starting with its id in square brackets. The chunk text already starts with title > section."""
    blocks = []
    for c in chunks:
        page = f" (page {c['page']})" if c.get("page") else ""
        blocks.append(f"[{c['id']}]{page}\n{c['text']}")
    return "\n\n".join(blocks)


def retrieve(question: str, category: str | None = None) -> list[dict]:
    """Hybrid search for a wide candidate list, then rerank and keep the best few above the threshold."""
    candidates = hybrid_search(question, k=settings.RETRIEVE_K, category=category)
    return rerank(question, candidates, keep=4)


def answer(question: str, *, user: str = "local", category: str | None = None,
           prompt_version: str | None = None) -> Answer:
    version = prompt_version or settings.PROMPT_VERSION
    sources = retrieve(question, category=category)
    if not sources:
        return Answer(DONT_KNOW, dont_know=True, reason="no passage above the relevance threshold")

    system = load_prompt(version, help_pages=format_pages(sources))
    messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
    result = chat(messages, prompt_version=version, user=user)
    text = result.text.strip()
    if not CITATION.search(text) and not _says_dont_know(text):
        # Small models often forget the ids. Ask once more, then check again.
        ids = ", ".join(f"[{c['id']}]" for c in sources)
        messages += [{"role": "assistant", "content": text}, {"role": "user", "content": CITE_REMINDER.format(ids=ids)}]
        result = chat(messages, prompt_version=version, user=user)
        text = result.text.strip()

    citations = list(dict.fromkeys(CITATION.findall(text)))  # unique, in order of appearance
    sent = {c["id"] for c in sources}
    if _says_dont_know(text):
        return Answer(text, citations, sources, dont_know=True, reason="model said it doesn't know", result=result)
    unknown = [c for c in citations if c not in sent]
    if unknown:
        return Answer(DONT_KNOW, [], sources, dont_know=True, reason=f"cited ids that were not sent: {unknown}", result=result)
    if not citations:
        return Answer(DONT_KNOW, [], sources, dont_know=True, reason="answer had no citations", result=result)
    return Answer(text, citations, sources, result=result)


def _says_dont_know(text: str) -> bool:
    return "i don't know" in text.lower() or "i do not know" in text.lower()
```

3. Replace `copilot/ask.py` so the command-line Copilot answers from the index and prints numbered sources. `STARTER_PAGES` stays for the email chain:

```python
"""Ask the Copilot one question from the command line:  uv run python -m copilot.ask "How do I return a tent?"

The answer comes from the help-centre index (build it with: uv run python -m copilot.rag.index)."""

import sys

from copilot.llm import LLMError
from copilot.rag.answer import Answer, answer
from copilot.settings import settings
from copilot.usage import BudgetExceeded

# A few fixed passages, still used by the email chain (copilot/chain.py) for its drafts.
STARTER_PAGES = """\
[returns#1] Returns: you can return an item within 30 days of delivery if it is unused and in its original packaging.
[delivery#1] Delivery: standard delivery takes 3 to 5 working days. Express delivery takes 1 to 2 working days in metro cities.
[faq#1] Contact: write to support@example.com."""


def ask(question: str, *, prompt_version: str | None = None, user: str = "local") -> Answer:
    return answer(question, prompt_version=prompt_version, user=user)


def print_answer(a: Answer) -> None:
    print(a.text)
    by_id = {s["id"]: s for s in a.sources}
    if a.citations:
        print("\nSources:")
        for n, cid in enumerate(a.citations, start=1):
            s = by_id[cid]
            page = f", page {s['page']}" if s.get("page") else ""
            print(f"  {n}. [{cid}] {s['title']} > {s['section']}{page}")
    footer = [settings.PROMPT_VERSION]
    if a.result:
        r = a.result
        footer += [f"answered_by {r.answered_by}", f"{r.input_tokens} in, {r.output_tokens} out",
                   "cache" if r.cached else f"{r.latency_ms:.0f} ms"]
    if a.dont_know:
        footer.append(f"I don't know: {a.reason}")
    print(f"\n[{' | '.join(footer)}]")


def main() -> int:
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Usage: uv run python -m copilot.ask "your question"')
        return 2
    try:
        print_answer(ask(question))
    except BudgetExceeded as e:
        print(f"Refused: {e}")
        return 1
    except LLMError as e:
        print(f"Error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

4. Ask three questions:

```bash
uv run python -m copilot.ask "Can I pay cash when the parcel arrives?"
uv run python -m copilot.ask "Is there a problem with my order TM-51843?"
uv run python -m copilot.ask "What's the best trek near Manali?"
```

Expected: the first answer says cash on delivery is available for orders up to ₹10,000, cites `[payments#1]`, and lists `1. [payments#1] Payments > Ways to pay` under **Sources** (it may cite a second passage too, such as missed deliveries). The second says to stop using the stove and write to support@example.com for a free replacement, citing `[faq#4]`. The third prints "I don't know. I couldn't find that in our help pages..." and the footer ends with `I don't know: no passage above the relevance threshold`. A small model's wording varies; what matters is the citations and the refusal.

5. Sometimes a real question also ends in `I don't know: answer had no citations` or `no passage above the relevance threshold`. With a 1.5-billion-parameter model on a CPU, the reranker misjudges some passages and the answer model sometimes forgets the ids even after the reminder. That is the safety net doing its job: the customer gets a hand-off instead of an unchecked answer. To see the difference a stronger model makes, pull one and try again:

```bash
docker exec ollama ollama pull qwen2.5:3b
LLM_MODEL=qwen2.5:3b uv run python -m copilot.ask "Can I pay cash when the parcel arrives?"
```

It is slower on the Codespace CPU. A hosted model (set `LLM_BASE_URL`, `LLM_MODEL` and your key in `.env`, never in a committed file) is faster still; check the provider's current pricing first.

## 5. Compare on ten questions

1. Create `scripts/compare_retrieval.py`. It holds ten questions with the chunk ids that answer them (one off-topic question has none), and prints the rank of the first right chunk for vector search, hybrid search and after reranking:

```python
"""Compare vector search, hybrid search and hybrid search + reranking on ten questions with known answers.

    uv run python -m scripts.compare_retrieval            retrieval only
    uv run python -m scripts.compare_retrieval --answers  also generate the final answers (slower)

For each question, GOLD lists the chunk ids that contain the answer. An empty set means the help centre
has no answer, so the right result is "nothing relevant" and an "I don't know" answer."""

import sys
import time

from copilot.rag.answer import answer
from copilot.rag.search import hybrid_search, rerank, vector_search
from copilot.settings import settings

GOLD = [
    ("How do I send back a tent?", {"returns#1", "returns#2", "returns-policy#3"}),
    ("Can I return hiking boots I wore on a trek?", {"returns-policy#4"}),
    ("How long does a refund take?", {"returns#3", "returns-policy#6"}),
    ("Is there a problem with my order TM-51843?", {"faq#4"}),
    ("My order TM-50301 has a tent in it. Do I need to do anything?", {"faq#5"}),
    ("Is delivery free?", {"delivery#2"}),
    ("Can I pay cash when the parcel arrives?", {"payments#1"}),
    ("Can I put my tent in the washing machine?", {"care-tents#2"}),
    ("Can I return a gas canister I didn't open?", {"returns-policy#3", "returns-policy#4"}),
    ("What's the best trek near Manali?", set()),
]


def first_rank(results: list[dict], gold: set[str]) -> int | None:
    return next((i for i, c in enumerate(results, start=1) if c["id"] in gold), None)


def show(rank: int | None) -> str:
    return f"{rank:>2}" if rank else " -"


def main() -> int:
    with_answers = "--answers" in sys.argv
    hits = {"vector@1": 0, "vector@4": 0, "hybrid@1": 0, "hybrid@4": 0, "reranked": 0}
    print("rank of the first right chunk (- = not found)\n")
    print(f"{'question':<52} vector  hybrid  reranked")
    for q, gold in GOLD:
        vec = vector_search(q, k=8)
        hyb = hybrid_search(q, k=settings.RETRIEVE_K)
        start = time.perf_counter()
        kept = rerank(q, hyb, keep=4)
        rerank_s = time.perf_counter() - start
        rv, rh, rk = first_rank(vec, gold), first_rank(hyb, gold), first_rank(kept, gold)
        if gold:
            hits["vector@1"] += rv == 1
            hits["vector@4"] += bool(rv and rv <= 4)
            hits["hybrid@1"] += rh == 1
            hits["hybrid@4"] += bool(rh and rh <= 4)
            hits["reranked"] += bool(rk)
            right = show(rk)
        else:
            hits["reranked"] += not kept  # off-topic: nothing should survive the threshold
            right = " ok" if not kept else f"{len(kept)} kept"
        print(f"{q[:51]:<52}   {show(rv)}      {show(rh)}      {right}   (kept {len(kept)}, rerank {rerank_s:.1f} s)")
        if with_answers:
            a = answer(q)
            label = "I DON'T KNOW" if a.dont_know else f"cites {', '.join(a.citations)}"
            print(f"    -> [{label}] {a.text[:160]}")
    print("\nout of 10 (9 answerable for vector and hybrid; the reranked column counts the off-topic question too):")
    print("  " + ", ".join(f"{k} {v}" for k, v in hits.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

2. Run it, then once more with the final answers:

```bash
uv run python -m scripts.compare_retrieval
uv run python -m scripts.compare_retrieval --answers
```

Running the script again reuses cached model calls, so it is quicker and gives the same judgements; put `CACHE_TTL_S=0` in front of the command (or delete the `cache/` folder) for fresh ones.

Read the table rather than the totals alone:

- The order-number question ranks `faq#4` first only with hybrid search.
- The worn-boots question is the opposite: vector search finds `returns-policy#4` first, but hybrid search pushes it down, because chunks that appear in both lists win in reciprocal rank fusion. Look at the reranked column to see whether a returns-policy chunk survives; with a small judge model it may not, and that is exactly the kind of failure the evaluation section measures.
- The Manali question shows `ok` in the reranked column: nothing passes the threshold.

Write down one change you would try next (for example, a different `RETRIEVE_K`, a lower threshold, or a stronger reranking model in `RERANK_MODEL`) and keep it for the evaluation section.

## 6. Tests, then commit

1. Create `tests/test_rag_search.py`. It builds a three-chunk index with a toy embedding and fakes the model calls, so it needs no Ollama:

```python
"""Search, rerank and answer logic, with a tiny index and fake model calls: no Ollama needed."""

import pytest

from copilot.llm import ChatResult
from copilot.rag import answer as answer_mod
from copilot.rag import index, search

CHUNKS = [
    {"id": "returns#1", "doc": "returns", "title": "Returns", "section": "Return window", "page": None,
     "text": "Returns > Return window\nYou can return most items within 30 days of delivery, if unused."},
    {"id": "delivery#1", "doc": "delivery", "title": "Delivery", "section": "Delivery times", "page": None,
     "text": "Delivery > Delivery times\nStandard delivery takes 3 to 5 working days."},
    {"id": "faq#4", "doc": "faq", "title": "Frequently asked questions", "section": "Notice: camping stoves", "page": None,
     "text": "Notice: camping stoves\nOrders TM-51842, TM-51843 and TM-51907 included faulty stoves."},
]
VOCAB = ["return", "delivery", "stove", "order"]


def fake_embed(texts, **kw):
    """A toy embedding: one dimension per vocabulary word, so similarity is predictable."""
    return [[float(w in t.lower()) + 0.01 for w in VOCAB] for t in texts]


@pytest.fixture
def tiny_index(tmp_path, monkeypatch):
    monkeypatch.setattr(index, "DB_PATH", tmp_path / "index.db")
    monkeypatch.setattr(index, "chunk_sections", lambda sections: CHUNKS)
    monkeypatch.setattr(index, "parse_folder", lambda folder: [])
    monkeypatch.setattr(index, "embed", fake_embed)
    monkeypatch.setattr(search, "embed", fake_embed)
    index.build_index()


def test_tokenizer_keeps_order_numbers_whole():
    assert "tm-51843" in search.tokenize("Is there a problem with order TM-51843?")


def test_results_are_chunk_dicts(tiny_index):
    for fn in (search.vector_search, search.bm25_search, search.hybrid_search):
        results = fn("how long does delivery take", k=2)
        assert results, fn.__name__
        assert set(results[0]) == {"id", "doc", "title", "section", "page", "text", "score"}
        assert isinstance(results[0]["score"], float)


def test_bm25_finds_the_exact_order_number(tiny_index):
    assert search.bm25_search("my order TM-51843", k=1)[0]["id"] == "faq#4"


def test_hybrid_ranks_a_chunk_found_by_both_first(tiny_index):
    assert search.hybrid_search("stove order TM-51843", k=3)[0]["id"] == "faq#4"


def test_category_filter(tiny_index):
    results = search.hybrid_search("return delivery stove", k=5, category="delivery")
    assert [c["id"] for c in results] == ["delivery#1"]


def test_rerank_keeps_the_best_above_the_threshold(monkeypatch):
    scores = {"a": 0.9, "b": 0.2, "c": 0.7}
    monkeypatch.setattr(search, "_rerank_score", lambda q, c: scores[c["id"]])
    chunks = [{"id": i, "score": 0.0} for i in "abc"]
    assert [c["id"] for c in search.rerank("q", chunks, keep=4, threshold=0.5)] == ["a", "c"]
    assert search.rerank("q", chunks, keep=4, threshold=0.95) == []


def test_rerank_reports_an_error_when_every_judgement_fails(monkeypatch):
    from copilot.llm import LLMError

    def down(q, c):
        raise LLMError("model server down")

    monkeypatch.setattr(search, "_rerank_score", down)
    with pytest.raises(LLMError):
        search.rerank("q", [{"id": "a", "score": 0.0}], threshold=0.5)


def fake_chat(text):
    return lambda messages, **kw: ChatResult(text, "fake", 10, 5, 1.0)


def test_answer_asks_again_when_citations_are_missing(monkeypatch):
    replies = iter(["Yes, within 30 days.", "Yes, within 30 days if unused [returns#1]."])
    monkeypatch.setattr(answer_mod, "retrieve", lambda q, category=None: CHUNKS[:1])
    monkeypatch.setattr(answer_mod, "chat", lambda messages, **kw: ChatResult(next(replies), "fake", 10, 5, 1.0))
    a = answer_mod.answer("Can I return a tent?")
    assert a.citations == ["returns#1"] and not a.dont_know


def test_answer_says_dont_know_without_sources(monkeypatch):
    monkeypatch.setattr(answer_mod, "retrieve", lambda q, category=None: [])
    a = answer_mod.answer("best trek near Manali?")
    assert a.dont_know and a.result is None


def test_answer_keeps_valid_citations(monkeypatch):
    monkeypatch.setattr(answer_mod, "retrieve", lambda q, category=None: CHUNKS[:1])
    monkeypatch.setattr(answer_mod, "chat", fake_chat("Yes, within 30 days if unused [returns#1]."))
    a = answer_mod.answer("Can I return a tent?")
    assert not a.dont_know
    assert a.citations == ["returns#1"]
    assert a.sources[0]["id"] == "returns#1"


@pytest.mark.parametrize("text", ["Yes, within 45 days [returns#9].", "Yes, within 30 days."])
def test_answer_rejects_unknown_or_missing_citations(monkeypatch, text):
    monkeypatch.setattr(answer_mod, "retrieve", lambda q, category=None: CHUNKS[:1])
    monkeypatch.setattr(answer_mod, "chat", fake_chat(text))
    a = answer_mod.answer("Can I return a tent?")
    assert a.dont_know
    assert a.text == answer_mod.DONT_KNOW
```

2. Run all tests:

```bash
uv run pytest
```

Expected: `40 passed`. The earlier `test_prompts.py` and `test_chain.py` still pass because `ask()` keeps its `prompt_version` argument and `STARTER_PAGES` stays.

3. Commit:

```bash
git add .
git commit -m "Hybrid search, LLM reranking and answers with verified citations"
git push
```

## Check your work

- The order-number question finds the right passage first only with hybrid search (`--mode vector` puts it second, `--mode hybrid` first).
- `uv run python -m copilot.ask` answers carry citations, and every id under **Sources** is one of the passages sent.
- The off-topic question gets "I don't know" without a model answer.
- `uv run pytest` reports `40 passed`.

## Clean up

Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files and the downloaded models. Keep everything, including `index.db`, for the next lab.
