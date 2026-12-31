# Lab: Capstone 1, a RAG document assistant with an evaluation report

**Goal.** Build a document assistant for a document set you choose, and prove how good it is with numbers. You reuse the pipeline from your `ai-builder-lab` repository (parse, chunk, hybrid search, rerank, cited answers, "I don't know" and a grounding check). You write a 40-question golden set, measure retrieval and answers, improve the weakest stage once, measure again, and write `REPORT.md` with the architecture, before-and-after numbers, explained failures and the cost per question. This is a project brief: you decide the details, and the milestones keep you on track.

**Where and cost.** A new repository in your own GitHub account, opened in a Codespace, with Ollama for the models. No paid service is needed; a hosted provider key is optional if you want to compare. Time: about 2 hours, more if your documents need cleaning.

**Before you start.** Your `ai-builder-lab` repository has passing tests, `copilot/rag/` from the RAG labs and `evals/` from the evaluation labs. Pick documents you are allowed to use: public documentation, government guidelines, your own notes, or a company's public help pages. Don't use confidential or personal data.

## Starter checklist

- [ ] At least **20 documents**, including at least one **table** or one **PDF**.
- [ ] A one-line purpose: "Answers questions from [who] about [what], using [which documents]."
- [ ] A new repository, created from your lab code (step 1).
- [ ] Ollama running with `qwen2.5:1.5b` and `nomic-embed-text` (`docker start ollama`).
- [ ] 40 questions drafted before you build anything, including at least 5 that the documents can't answer.

## Milestone 1: a new repository from your lab code

1. On GitHub, open **Your repositories > New**. **Repository name**: for example `rag-capstone`. **Private**. Choose **Create repository**.
2. A Codespace's built-in token can push only to the repository it was opened from, so carry your code across as a file. In your `ai-builder-lab` Codespace, pack the parts you need:

```bash
cd /workspaces/ai-builder-lab
tar czf starter.tgz copilot prompts evals tests scripts pyproject.toml uv.lock .gitignore .env.example
```

   In the **Explorer**, right-click `starter.tgz` and choose **Download...**, then delete it from `ai-builder-lab` (`rm starter.tgz`) so it is never committed.

   Alternative without a download: in the same Codespace, sign in with your own account, which can push anywhere you can: `unset GITHUB_TOKEN; gh auth login`, choose **GitHub.com > HTTPS > Login with a web browser**, then `gh auth setup-git`. Then copy the folders into `/workspaces/rag-capstone`, `git init -b main`, commit, add the remote `https://github.com/<your-user>/rag-capstone.git` and push.
3. On the new repository's page, choose **Code > Codespaces > Create codespace on main**. In the new Codespace, drag `starter.tgz` into the **Explorer**, then unpack it and push. A new Codespace doesn't have uv, so the first two lines install it again, as in the first lab:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
cd /workspaces/rag-capstone
tar xzf starter.tgz && rm starter.tgz
mkdir -p data/docs
git add . && git commit -m "Start from ai-builder-lab"
git push
```

   Start Ollama in this Codespace as in the first lab (`docker run -d --name ollama ...` and the `ollama pull` commands): each Codespace has its own. If you took the alternative in step 2 and later open a Codespace on `rag-capstone`, run the two uv install lines above there first.

4. Put your documents in `data/docs/` and point your parser at that folder (a constant or an argument in `copilot/rag/parse.py` or `index.py`). Remove TrailMart-only files you won't use, such as `copilot/agent.py` and the TrailMart prompts, or leave them out of the copy.
5. Build the index and ask one question:

```bash
uv sync
uv run python -m copilot.rag.index
uv run python -m copilot.ask "A question your documents answer"
```

**Done when:** the index lists all your documents, and one answer cites a chunk id from your set.

## Milestone 2: the full pipeline

Check that each stage works on your documents, and fix what breaks. Typical fixes are listed with each stage.

| Stage | Check | Typical fix |
|---|---|---|
| Parse | Print one parsed PDF page and one table | Keep table rows together; strip headers and footers |
| Chunk | `--show <doc>` shows sensible sections | Split on headings; tune size and overlap |
| Hybrid search | The right chunk is in the top 8 for 5 sample questions | Add titles and section names to chunk text |
| Rerank | The right chunk moves into the top 4 | Tune the threshold |
| Cited answer | Every fact has a `[doc#n]` citation | Tighten the prompt; reject answers without citations |
| "I don't know" | Unanswerable questions get the refusal | Refuse when reranking keeps no chunk |
| Grounding check | A deliberately wrong answer is flagged | Check each cited sentence against its chunk |

Update `prompts/` with a prompt for your domain, and record its version.

**Done when:** a question from each of your main document types returns a cited answer, and an unanswerable question returns "I don't know".

## Milestone 3: golden set, numbers, one improvement

1. Write `evals/golden.jsonl` with **40 questions** in the same format as your lab golden set: `id`, `question`, `expected_source`, `must_include` and `type`. Include easy lookups, questions that need the table or PDF, questions phrased differently from the documents, and at least 5 unanswerable ones (expected: "I don't know").
2. Run the evaluation and save the results:

```bash
uv run python -m evals.run --judge
```

Record **hit@5** and **MRR** for retrieval, **fact accuracy** (`must_include` found) and **refusal accuracy** for answers, and the **faithfulness** score from the judge (`--judge`). Calibrate the judge first: score 10 answers yourself, compare with the judge, and adjust its rubric until you agree on at least 8.
3. Find the weakest stage: if hit@5 is low, the problem is retrieval; if hit@5 is high but facts are wrong, it is the prompt or reranking. Make **one** change there (for example chunk by headings, add a query rewrite, or raise the rerank threshold) and run the evaluation again.
4. Run `uv run python scripts/cost_report.py` to get tokens per question, and estimate the cost per question for a hosted model using its current pricing page.

**Done when:** you have two result files, before and after the change, from the same 40 questions.

## Milestone 4: the report

Create `REPORT.md` from this template and fill every section with your own numbers:

```markdown
# RAG document assistant: evaluation report

## Purpose and documents
Who it is for, what it answers, the 20+ documents (types, pages, the table or PDF).

## Architecture
parse -> chunk (size, overlap) -> hybrid search (vector + BM25, RRF, k) -> rerank (keep, threshold)
-> answer with citations -> grounding check -> "I don't know"
Models: chat, embedding. Prompt version:

## Results (40 questions)
| Metric | Before | After |
|---|---|---|
| hit@5 | | |
| MRR | | |
| Fact accuracy | | |
| Refusal accuracy (unanswerable) | | |
| Judge score (calibrated: agreed on x of 10) | | |
| Median latency (s) | | |

## The change
What was weakest, what you changed, and why it helped (or didn't).

## Failures (at least three)
For each: the question, what the assistant said, the stage that failed, and what would fix it.

## Cost per question
Tokens in and out per question; cost for a hosted model at today's listed price (with the date you checked).

## Limits
What it shouldn't be used for, and what you would do next.
```

Commit and push:

```bash
git add . && git commit -m "Evaluation report" && git push
```

## Check your work

- `REPORT.md` shows the architecture, numbers for two versions on the same 40 questions, at least three explained failures and a cost per question.
- The repository contains the golden set and both result files, and no secrets (`git status` shows no `.env`).

## Clean up

Stop the Codespace when you take a break; it keeps your files and the downloaded models. Keep the new repository and `ai-builder-lab` for the next capstone.
