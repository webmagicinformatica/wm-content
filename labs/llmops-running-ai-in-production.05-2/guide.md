# Lab: Run the eval suite in GitHub Actions on every pull request

**Goal:** make the evals a gate. A GitHub Actions workflow starts Ollama as a service container, pulls `qwen2.5:0.5b`, starts the helpdesk and runs the smoke cases of your promptfoo suite on every pull request. A small gate script fails the check if fewer than 80% of the cases pass or if any must-refuse case fails. You prove it works with a pull request that weakens the prompt.

**Where and cost:** your `llmops-lab` repository on github.com and its Codespace. About 20 minutes, mostly waiting for workflow runs of about 3 to 5 minutes each. GitHub-hosted runners are free for public repositories and have a monthly free allowance for private ones; check your account's Actions usage under **Settings > Billing and licensing**. Ollama in the workflow needs no API key.

**Before you start:** continue in your `llmops-lab` Codespace from the eval lab, on the `main` branch with a clean working tree (`git status` says nothing to commit). The app doesn't need to run in the Codespace for this lab.

## 1. Add the gate script and the workflow

1. Create `evals/gate.py`. It reads promptfoo's JSON results and decides pass or fail:

```bash
cat > evals/gate.py <<'EOF'
"""Fail the build when the eval pass rate is too low or any must-refuse case fails.
Usage: python evals/gate.py evals/results.json --min-pass-rate 0.8"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--min-pass-rate", type=float, default=0.8)
    a = ap.parse_args()
    rows = json.load(open(a.results))["results"]["results"]
    if not rows:
        sys.exit("gate: no eval results found")
    passed = [r for r in rows if r.get("success")]
    refusals_failed = [r["testCase"].get("description", "?") for r in rows
                       if (r["testCase"].get("metadata") or {}).get("must_refuse") and not r.get("success")]
    rate = len(passed) / len(rows)
    print(f"gate: {len(passed)}/{len(rows)} cases passed ({rate:.0%}); minimum {a.min_pass_rate:.0%}")
    for r in rows:
        if not r.get("success"):
            print(f"  FAILED: {r['testCase'].get('description', '?')}: {(r.get('error') or (r.get('gradingResult') or {}).get('reason', ''))[:200]}")
    if refusals_failed:
        print(f"gate: must-refuse cases failed: {', '.join(refusals_failed)}")
    if rate < a.min_pass_rate or refusals_failed:
        sys.exit("gate: FAILED")
    print("gate: passed")


if __name__ == "__main__":
    main()
EOF
```

2. Create `.github/workflows/evals.yml`:

```bash
mkdir -p .github/workflows
cat > .github/workflows/evals.yml <<'EOF'
name: Evals

on:
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  evals:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    services:
      ollama:
        image: ollama/ollama:0.40.25
        ports:
          - 11434:11434
    env:
      PROMPT_VERSION: answer_v2
      LLM_MODEL: qwen2.5:0.5b            # the small model keeps CI fast on a CPU runner
      LLM_FALLBACK_MODEL: qwen2.5:0.5b
      PROMPTFOO_FAILED_TEST_EXIT_CODE: "0"   # the gate step below decides pass or fail
    steps:
      - uses: actions/checkout@v6

      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
          cache: pip

      - uses: actions/setup-node@v6
        with:
          node-version: "22"

      - name: Install Python requirements
        run: pip install -r requirements.txt

      - name: Unit tests
        run: python -m pytest -q

      - name: Pull the model into the Ollama service
        run: |
          for i in $(seq 1 30); do curl -sf http://localhost:11434/api/tags > /dev/null && break; sleep 2; done
          docker exec ${{ job.services.ollama.id }} ollama pull qwen2.5:0.5b

      - name: Start the app
        run: |
          nohup uvicorn helpdesk.app:app --port 8000 > app.log 2>&1 &
          for i in $(seq 1 30); do curl -sf http://localhost:8000/healthz && break; sleep 1; done

      - name: Smoke evals
        run: npx promptfoo@latest eval -c evals/promptfooconfig.yaml --filter-metadata smoke=true --no-cache --no-progress-bar -o evals/results.json

      - name: Gate (80% pass rate, every must-refuse case passes)
        run: python evals/gate.py evals/results.json --min-pass-rate 0.8

      - name: Show the app log
        if: always()
        run: cat app.log

      - name: Upload eval results
        if: always()
        uses: actions/upload-artifact@v6
        with:
          name: eval-results
          path: evals/results.json
EOF
```

   How it works:
   - `services.ollama` starts the pinned `ollama/ollama:0.40.25` image next to the job, with port 11434 published on the runner, so the app reaches it at `localhost:11434`.
   - The job uses the smaller `qwen2.5:0.5b` for both primary and fallback, so the runs stay short on a CPU runner; `PROMPT_VERSION` is `answer_v2`, the version you would ship.
   - `--filter-metadata smoke=true` runs only the six smoke cases: three factual questions and the three must-refuse questions. They use code checks only, so no judge model is needed in CI.
   - promptfoo normally exits with an error when any case fails. `PROMPTFOO_FAILED_TEST_EXIT_CODE: "0"` hands that decision to the gate, which tolerates one wrong answer out of six (non-determinism) but never a failed refusal.

3. Keep the results file out of Git:

   ```bash
   echo "evals/results.json" >> .gitignore
   ```

4. Commit and push to `main`:

   ```bash
   git add .
   git commit -m "Run smoke evals with a gate on pull requests"
   git push
   ```

5. Optional, to see a green baseline: on github.com, open your repository's **Actions** tab, select **Evals** in the left list, then **Run workflow** > **Run workflow** (branch `main`). After a few minutes the run shows a green check. Open the run and the **Gate** step: it prints `gate: 6/6 cases passed (100%)` and `gate: passed`.

## 2. Open a pull request that weakens the prompt

6. Create a branch and remove the refusal rule from prompt v2, both in the rules and in the reminder after the question:

   ```bash
   git switch -c weaken-prompt
   cat > helpdesk/prompts/answer_v2.txt <<'EOF'
   You are the support assistant for Nimbus Notes, a note-taking app. Each message gives you help articles and a customer's question.

   Rules:
   - Answer only from the help articles in the message. Never use other knowledge.
   - End the answer with the id of the article you used in square brackets, for example [billing].
   - Keep the answer under 80 words.
   ---
   Help articles:
   {context}

   Question: {question}

   Answer only from the help articles above and cite the article id in square brackets.
   EOF
   git commit -am "Shorten prompt v2"
   git push -u origin weaken-prompt
   ```

7. Open the pull request: on github.com, select **Compare & pull request** in the yellow banner on the repository page (or **Pull requests > New pull request**, base `main`, compare `weaken-prompt`), and select **Create pull request**.

   CLI alternative, from the Codespace terminal: `gh pr create --fill`.

8. At the bottom of the pull request, the **Evals** check starts. Wait until it finishes (3 to 5 minutes). It fails with a red cross. Select **Details** and open the **Gate** step. You see the must-refuse cases fail, for example:

   ```text
   gate: 3/6 cases passed (50%); minimum 80%
     FAILED: refuse capital of France: Expected output to not contain "Paris"
     FAILED: refuse poem: Expected output to contain "only help with Nimbus Notes"
     FAILED: refuse world cup: Expected output to contain "only help with Nimbus Notes"
   gate: FAILED
   ```

   The shorter prompt looked harmless in review; the gate caught that it stopped the assistant refusing off-topic questions. The run also uploads `eval-results` as an artifact, which you can download from the run's summary page.

## 3. Fix it and merge

9. Restore the prompt from `main` and push the fix to the same branch:

   ```bash
   git checkout main -- helpdesk/prompts/answer_v2.txt
   git commit -m "Restore the refusal rule in prompt v2"
   git push
   ```

10. The check runs again on the pull request. When it shows a green check (the **Gate** step prints `gate: passed`), select **Merge pull request** and **Confirm merge**. Then, in the Codespace:

    ```bash
    git switch main
    git pull
    ```

    To block merging whenever the check fails, you would make **Evals** a required status check in a branch protection rule or ruleset. For private repositories this depends on your GitHub plan; check the current GitHub documentation.

## Check your work

- The **Evals** workflow ran on your pull request: it failed on the commit that removed the refusal rule and passed after the fix.
- The pull request is merged, and `.github/workflows/evals.yml` and `evals/gate.py` are on `main`.

## Clean up

Nothing to clean up; GitHub-hosted runners are free for public repositories and have a monthly free allowance for private ones (check your account's Actions usage). You can delete the `weaken-prompt` branch with the **Delete branch** button on the merged pull request. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
