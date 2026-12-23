# Lab: Measure time to first token and tokens per second for two model sizes

**Goal:** measure how fast the two local models are, the way you would before choosing a model for production: time to first token (TTFT), output tokens per second, and p50 and p95 latency of the whole app with one and with four users at a time. You finish with `docs/benchmarks.md` and a reasoned model choice.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 15 minutes, of which about 5 are measurement runs. It uses your free Codespaces allowance only; no API key or credit card.

**Before you start:** continue in your `llmops-lab` Codespace from the first lab. If the Codespace was stopped, open it from github.com/codespaces and start Ollama again:

```bash
docker start ollama
```

## 1. Add the benchmark script

1. Create `scripts/bench.py`. It streams a chat completion from Ollama and records when the first token arrives, how many tokens came out, and how fast they came. Paste this into the terminal:

```bash
cat > scripts/bench.py <<'EOF'
"""Measure time to first token (TTFT) and output tokens per second for one model.
Usage: python scripts/bench.py --model qwen2.5:0.5b --runs 5 [--reuse-prefix]"""
import argparse
import json
import statistics
import time
from pathlib import Path

import httpx

BASE_URL = "http://localhost:11434/v1"
KB = Path(__file__).resolve().parent.parent / "helpdesk" / "kb"
SHORT = "In two sentences, how do I export my notes from a note-taking app?"
# The long prompt sends every help article twice (about 600 tokens), so prefill has real work to do.
LONG = ("Help articles:\n" + "\n".join(p.read_text() for p in sorted(KB.glob("*.md"))) * 2
        + "\nUsing the articles above, explain in two sentences how to export notes.")


def run_once(model, prompt, tag=""):
    # A different tag at the start of each prompt stops the server reusing the cached prefix of the last run.
    body = {"model": model, "messages": [{"role": "user", "content": f"{tag}{prompt}"}], "max_tokens": 120,
            "temperature": 0, "stream": True, "stream_options": {"include_usage": True}}
    started = time.perf_counter()
    first = None
    usage = {}
    with httpx.stream("POST", f"{BASE_URL}/chat/completions", json=body, timeout=120) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            chunk = json.loads(line[6:])
            if chunk.get("usage"):
                usage = chunk["usage"]
            if first is None and chunk["choices"] and chunk["choices"][0]["delta"].get("content"):
                first = time.perf_counter()
    end = time.perf_counter()
    out_tokens = usage.get("completion_tokens", 0)
    decode_s = max(end - first, 1e-6)
    return {"ttft_ms": (first - started) * 1000, "in": usage.get("prompt_tokens", 0), "out": out_tokens,
            "tok_s": (out_tokens - 1) / decode_s if out_tokens > 1 else 0.0, "total_ms": (end - started) * 1000}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:1.5b")
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--reuse-prefix", action="store_true", help="send the same prompt every run")
    a = ap.parse_args()
    run_once(a.model, SHORT)  # warm-up: loads the model into memory, not counted
    for name, prompt in (("short", SHORT), ("long", LONG)):
        rows = [run_once(a.model, prompt, "" if a.reuse_prefix else f"Request {i}. ") for i in range(a.runs)]
        for i, r in enumerate(rows, 1):
            print(f"{a.model} {name} run {i}: ttft={r['ttft_ms']:.0f}ms in={r['in']} out={r['out']} "
                  f"tok/s={r['tok_s']:.1f} total={r['total_ms']:.0f}ms")
        print(f"==> {a.model} {name}: median ttft={statistics.median(r['ttft_ms'] for r in rows):.0f}ms "
              f"median tok/s={statistics.median(r['tok_s'] for r in rows):.1f} "
              f"input tokens={rows[0]['in']}\n")


if __name__ == "__main__":
    main()
EOF
```

   How it measures:
   - **TTFT** is the time from sending the request to the first streamed piece of text. It is mostly *prefill*: the model reading the whole prompt.
   - **Tokens per second** counts output tokens after the first one, divided by the time after the first token. That is the *decode* speed.
   - The **long** prompt sends all six help articles twice (about 600 input tokens), so you can see what a longer prompt costs.
   - Each run starts with a different tag (`Request 0.`, `Request 1.` ...). Ollama, like vLLM, reuses the cached start of a prompt it has just seen (prefix caching); the tag makes every run pay for a full prefill.

## 2. Benchmark both models

2. Run five runs of each prompt against the small model, then the larger one. Together they take about three minutes:

   ```bash
   python scripts/bench.py --model qwen2.5:0.5b --runs 5
   python scripts/bench.py --model qwen2.5:1.5b --runs 5
   ```

   Each run prints one line, and each prompt ends with a summary line that starts with `==>`. Your numbers depend on the machine. On a 4-core CPU, expect roughly:
   - short prompt: TTFT of a few hundred milliseconds for both models;
   - long prompt: TTFT of a few seconds, because prefill grows with the input;
   - tokens per second: the 0.5B model about twice as fast as the 1.5B model.

3. Optional: see prefix caching at work. Run the small model with the same prompt every time:

   ```bash
   python scripts/bench.py --model qwen2.5:0.5b --runs 2 --reuse-prefix
   ```

   In the long-prompt lines, run 1 pays the full prefill (seconds) and run 2 starts in well under a second, because the server reused the cached prompt. This is why production prompts keep their stable parts (instructions, articles) at the start.

## 3. Load test the app

4. Start the app in one terminal and leave it running:

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

5. In a second terminal, send 8 questions one at a time, then 8 questions four at a time:

   ```bash
   python scripts/load.py --n 8 --c 1
   python scripts/load.py --n 8 --c 4
   ```

   Each run takes about half a minute and prints one line, for example:

   ```text
   requests=8 concurrency=1 errors=0 p50=3822ms p95=4248ms throughput=0.29 req/s
   requests=8 concurrency=4 errors=0 p50=11269ms p95=11750ms throughput=0.30 req/s
   ```

   With four users at a time, throughput (requests per second) hardly changes but p50 and p95 latency grow about four times. On a CPU, Ollama works through the requests largely one after another, so they queue. A GPU server with continuous batching, such as vLLM, would raise throughput instead. p95 is the latency that 95% of requests stay under; with only 8 requests it is close to the slowest one, so treat it as a rough number.

## 4. Record the results and choose

6. Create `docs/benchmarks.md` and fill in your own numbers in place of the examples:

   ```bash
   cat > docs/benchmarks.md <<'EOF'
   # Benchmarks

   Machine: GitHub Codespace, 4-core CPU, Ollama in Docker. 5 runs per row, medians.

   | Model | Prompt | Input tokens | TTFT (ms) | Output tokens/s |
   |---|---|---|---|---|
   | qwen2.5:0.5b | short | 49 | 153 | 28.6 |
   | qwen2.5:0.5b | long | 610 | 2828 | 27.3 |
   | qwen2.5:1.5b | short | 49 | 209 | 13.2 |
   | qwen2.5:1.5b | long | 610 | 4500 | 12.0 |

   App load test with qwen2.5:1.5b (scripts/load.py, 8 requests):

   | Concurrency | p50 (ms) | p95 (ms) | Throughput (req/s) |
   |---|---|---|---|
   | 1 | 3822 | 4248 | 0.29 |
   | 4 | 11269 | 11750 | 0.30 |

   Choice: qwen2.5:1.5b as the primary model, because its answers in the first run were more accurate, and a
   p50 of about 4 seconds is acceptable for a helpdesk; qwen2.5:0.5b as the faster fallback. Speed alone
   does not decide: the evals will check quality.
   EOF
   ```

   Open the file in the editor, replace the numbers with yours, and rewrite the last paragraph in your own words if you would choose differently.

7. Stop the app with **Ctrl+C**, then commit and push:

   ```bash
   git add .
   git commit -m "Add benchmarks"
   git push
   ```

## Check your work

- `docs/benchmarks.md` shows TTFT and tokens per second for both models with a short and a long prompt, p50 and p95 for concurrency 1 and 4, and one sentence on which model you would use and why.
- `scripts/bench.py` and `docs/benchmarks.md` are pushed to your repository.

## Clean up

Nothing new to clean up. Stop the Codespace when you take a break (github.com/codespaces, **...** > **Stop codespace**); it keeps your files and the downloaded models. Keep everything for the next lab.
