# Lab: Compare local models with Ollama on your evaluation set

**Goal.** Choose a local model with evidence instead of a hunch. You pull three small open models into Ollama, build your own `trailmart-copilot` model from a Modelfile with the TrailMart system prompt and parameters, then run the same triage cases against each model through Ollama's OpenAI-compatible API. You record accuracy, latency and output speed, and write the comparison and your recommendation to `evals/models.md`.

**Where and cost.** Your `ai-builder-lab` Codespace with Ollama. No paid service. The three models take about 2.7 GB of disk together. Time: about 30 minutes, most of it waiting for model runs on CPU.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

You need the structured triage from the structured-output lab: `uv run python -m copilot.triage "My order TM-48213 never came"` prints JSON with `category`, `priority`, `order_id` and `summary`.

## 1. Pull three models and compare their sizes

1. Pull the three models (each `pull` prints progress and ends with `success`; models you already have finish at once):

```bash
docker exec ollama ollama pull qwen2.5:0.5b
docker exec ollama ollama pull qwen2.5:1.5b
docker exec ollama ollama pull llama3.2:1b
```

2. List them:

```bash
docker exec ollama ollama list
```

You see each model with its size on disk: about 0.4 GB for `qwen2.5:0.5b`, 1.0 GB for `qwen2.5:1.5b` and 1.3 GB for `llama3.2:1b`. These are 4-bit quantised versions, which is why a 1.5-billion-parameter model is about 1 GB. Size on disk is roughly the memory the model needs to run, plus room for the context.

## 2. Build trailmart-copilot from a Modelfile

A **Modelfile** packages a base model with a system prompt and parameters under a new name, so every app that calls the name gets the same behaviour.

1. Create `Modelfile` in the repository root:

```text
# TrailMart Copilot: qwen2.5:1.5b with the support system prompt and steadier settings.
# Build:  docker cp Modelfile ollama:/tmp/Modelfile && docker exec ollama ollama create trailmart-copilot -f /tmp/Modelfile
FROM qwen2.5:1.5b

SYSTEM """You are the TrailMart support assistant for an online outdoor-gear shop in India.
Answer in short, plain sentences. If you don't know, say so and suggest support@example.com.
Never invent order details, prices or policies."""

# Lower temperature: steadier, more repeatable answers for support work.
PARAMETER temperature 0.2
# Context window in tokens: room for the system prompt, a few retrieved passages and the question.
PARAMETER num_ctx 4096
```

- `FROM` names the base model.
- `SYSTEM` is the default system prompt; a request that sends its own system message replaces it.
- `PARAMETER temperature 0.2` makes answers steadier; `PARAMETER num_ctx 4096` sets the context window in tokens. A larger window uses more memory.

2. Copy the file into the Ollama container and build the model:

```bash
docker cp Modelfile ollama:/tmp/Modelfile
docker exec ollama ollama create trailmart-copilot -f /tmp/Modelfile
```

It ends with `success`. No weights are copied: the new model reuses the layers of `qwen2.5:1.5b`.

3. Check what you built and try it:

```bash
docker exec ollama ollama show trailmart-copilot
docker exec ollama ollama run trailmart-copilot "Can I wash my tent in a washing machine?"
```

`ollama show` lists the parameters `temperature 0.2` and `num_ctx 4096` and the system prompt. The answer is short and suggests `support@example.com` if it isn't sure. Your apps can now use it like any model, for example with `LLM_MODEL=trailmart-copilot` in `.env`.

## 3. Run the triage cases on each model

1. Add the triage cases to your evaluation set. Create `evals/triage.jsonl` (fictional messages, each with the expected category and order id):

```json
{"id": "tri-01", "message": "My tent pole snapped on the first night (order TM-48213). Is a broken pole covered by the warranty?", "category": "product", "order_id": "TM-48213"}
{"id": "tri-02", "message": "Hi, how many days do I have to send back boots I don't like?", "category": "returns", "order_id": null}
{"id": "tri-03", "message": "Order TM-51007 still hasn't arrived and it has been 9 days. Where is it?", "category": "delivery", "order_id": "TM-51007"}
{"id": "tri-04", "message": "I can't log in, the reset password email never comes.", "category": "account", "order_id": null}
{"id": "tri-05", "message": "Do you have a store in Pune where I can try jackets?", "category": "other", "order_id": null}
{"id": "tri-06", "message": "I want to return the camp stove from order TM-60412, it is unused and still boxed.", "category": "returns", "order_id": "TM-60412"}
{"id": "tri-07", "message": "Is the Ridge 2 tent waterproof enough for the monsoon?", "category": "product", "order_id": null}
{"id": "tri-08", "message": "Can you deliver to a PIN code in Leh? Order TM-77310 shows no courier.", "category": "delivery", "order_id": "TM-77310"}
{"id": "tri-09", "message": "Please delete my account and all my data.", "category": "account", "order_id": null}
{"id": "tri-10", "message": "The boots in TM-48888 are too small. I want to send them back for a refund.", "category": "returns", "order_id": "TM-48888"}
{"id": "tri-11", "message": "The zip on my backpack broke after two weeks. Is that covered by warranty?", "category": "product", "order_id": null}
{"id": "tri-12", "message": "What is the weather like in Manali this week?", "category": "other", "order_id": null}
```

2. Create `evals/compare_models.py`:

```python
"""Compare local models on the triage cases: accuracy, latency and output speed.

    uv run python -m evals.compare_models qwen2.5:0.5b qwen2.5:1.5b llama3.2:1b
    uv run python -m evals.compare_models qwen2.5:0.5b --limit 3      # a quick check on three cases

Each model gets the same cases through the OpenAI-compatible API (copilot.triage). The cache and the fallback
model are switched off, so every number comes from the model you named.
"""

import argparse
import json
import os
import statistics
import time
from pathlib import Path

os.environ["CACHE_TTL_S"] = "0"          # no cached answers: we want real timings
os.environ["LLM_FALLBACK_MODEL"] = ""    # no fallback: a failure counts against the model

from copilot import usage  # noqa: E402
from copilot.triage import triage  # noqa: E402

CASES = Path("evals/triage.jsonl")
RESULTS = Path("evals/results")


def usage_rows() -> list[dict]:
    if not usage.USAGE_FILE.exists():
        return []
    return [json.loads(line) for line in usage.USAGE_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_model(model: str, cases: list[dict]) -> dict:
    triage("Warm-up: is this tent waterproof?", model=model, user="compare")  # loads the model into memory
    correct_category = correct_order = valid = 0
    latencies, out_tokens, gen_seconds = [], 0, 0.0
    for case in cases:
        before = len(usage_rows())
        start = time.perf_counter()
        result = triage(case["message"], model=model, user="compare")
        latencies.append(time.perf_counter() - start)
        for row in usage_rows()[before:]:
            out_tokens += row.get("output_tokens", 0)
            gen_seconds += row.get("latency_ms", 0) / 1000
        if result is None:
            continue
        valid += 1
        correct_category += result.category.value == case["category"]
        correct_order += result.order_id == case["order_id"]
    n = len(cases)
    return {
        "model": model,
        "cases": n,
        "valid_json": valid,
        "category_accuracy": round(correct_category / n, 2),
        "order_id_accuracy": round(correct_order / n, 2),
        "median_latency_s": round(statistics.median(latencies), 2),
        "p95_latency_s": round(sorted(latencies)[max(0, int(0.95 * n) - 1)], 2),
        "tokens_per_s": round(out_tokens / gen_seconds, 1) if gen_seconds else 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="*", default=["qwen2.5:0.5b", "qwen2.5:1.5b", "llama3.2:1b"])
    parser.add_argument("--limit", type=int, help="use only the first N cases")
    args = parser.parse_args()
    models = args.models
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
    cases = cases[: args.limit] if args.limit else cases
    rows = []
    for model in models:
        print(f"Running {len(cases)} cases on {model} ...", flush=True)
        rows.append(run_model(model, cases))
    print("\n| Model | Valid JSON | Category | Order id | Median s | p95 s | Tokens/s |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['model']} | {r['valid_json']}/{r['cases']} | {r['category_accuracy']:.0%} | "
              f"{r['order_id_accuracy']:.0%} | {r['median_latency_s']} | {r['p95_latency_s']} | {r['tokens_per_s']} |")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "models.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
```

How it measures:

- **Accuracy**: the share of cases with the right `category`, and with the right `order_id` (including `null` when there is none). Invalid JSON counts as wrong.
- **Latency**: wall-clock time per case, median and p95, after one warm-up call that loads the model into memory.
- **Tokens per second**: output tokens divided by model time, from the rows `copilot.llm` writes to `usage.jsonl`.
- The cache and the fallback model are switched off, so every number comes from the model you named.

3. Run it (about 5 to 15 minutes on a 4-core Codespace):

```bash
uv run python -m evals.compare_models qwen2.5:0.5b qwen2.5:1.5b llama3.2:1b
```

It prints a progress line per model, then a Markdown table:

```text
| Model | Valid JSON | Category | Order id | Median s | p95 s | Tokens/s |
```

The raw numbers are saved to `evals/results/models.json`. Run it a second time if you have a few minutes: a small model's results move a little between runs, and anything else running in the Codespace slows every model.

## 4. Write evals/models.md and commit

1. Create `evals/models.md` with your table and a recommendation:

```markdown
# Local model comparison: ticket triage

Date: ...  Machine: GitHub Codespace, 4 cores, CPU only  Cases: evals/triage.jsonl (12)

| Model | Size on disk | Valid JSON | Category | Order id | Median s | p95 s | Tokens/s |
|---|---|---|---|---|---|---|---|
| qwen2.5:0.5b | | | | | | | |
| qwen2.5:1.5b | | | | | | | |
| llama3.2:1b | | | | | | | |

## Recommendation
Which model you would use for triage and why: the accuracy you need, the latency your users accept,
and the memory you have. Name the cases each model got wrong.

## Limits of this test
12 cases, one machine, CPU only. Re-run before changing the model in production.
```

A useful way to reason: choose the smallest model whose accuracy meets your bar. If the 0.5b model gets the order ids right but confuses categories, it might do for routing with a person checking; if the 1.5b model is clearly more accurate and still answers within a few seconds, it is the safer default.

2. Commit:

```bash
git add Modelfile evals/triage.jsonl evals/compare_models.py evals/models.md evals/results/models.json
git commit -m "Compare local models on triage; add trailmart-copilot Modelfile"
git push
```

## Check your work

- `docker exec ollama ollama list` shows the three models and `trailmart-copilot`.
- `evals/models.md` shows accuracy, latency and tokens per second for the three models on the same 12 cases, with a reasoned choice.

## Clean up

Keep the models for the next labs. If disk space is short, remove one you won't use, for example `docker exec ollama ollama rm llama3.2:1b`. Stop the Codespace when you take a break; it keeps your files and the downloaded models.
