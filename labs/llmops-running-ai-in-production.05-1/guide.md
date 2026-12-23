# Lab: Write an eval suite with promptfoo and compare two prompt versions

**Goal:** replace "I tried a few questions and it looked fine" with a repeatable eval suite. You write 12 test cases for the helpdesk in promptfoo, with code checks (`contains`, `not-contains`, a `javascript` citation check) and an `llm-rubric` graded by the local 1.5B model, run the suite against prompt versions v1 and v2, and record both pass rates and one case where the judge got it wrong.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 20 minutes, including two eval runs of about a minute each. promptfoo is open source and runs with `npx`; it calls only your local app and your local Ollama. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the config lab. If it was stopped, open it and run `docker start ollama`. Node.js and `npx` are already installed in the Codespace.

## 1. Write the eval suite

1. Create the promptfoo configuration, `evals/promptfooconfig.yaml`. It uses promptfoo's HTTP provider to call the running app's `/ask` endpoint, so the eval tests the whole app (retrieval, prompt, model), not the model alone:

```bash
mkdir -p evals
cat > evals/promptfooconfig.yaml <<'EOF'
# Evals for the Nimbus Notes helpdesk. Start the app first, then run from the repository root:
#   npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache
description: Nimbus Notes helpdesk
prompts:
  - "{{question}}"
providers:
  - id: http
    label: helpdesk
    config:
      url: http://localhost:8000/ask
      method: POST
      headers:
        Content-Type: application/json
      body:
        question: "{{question}}"
        user: eval
      transformResponse: |
        ({ output: json.answer, metadata: { prompt_version: json.prompt_version, model: json.model } })
defaultTest:
  options:
    provider: ollama:chat:qwen2.5:1.5b   # the judge for llm-rubric
tests: file://cases.yaml
EOF
```

   - `transformResponse` takes the app's JSON and returns the answer as the output to check, plus the prompt version and model as metadata.
   - `defaultTest.options.provider` is the judge for `llm-rubric` checks: `qwen2.5:1.5b` through promptfoo's Ollama provider, which uses `http://localhost:11434` by default.

2. Create the 12 test cases, `evals/cases.yaml`: six common questions, three edge cases and three questions that must be refused. Some are marked `smoke: true`; the next lab runs only those in CI.

```bash
cat > evals/cases.yaml <<'EOF'
# Common questions: key facts must be present, invented facts must not.
- description: export
  vars: { question: "How do I export my notes?" }
  metadata: { smoke: true }
  assert:
    - type: icontains-any
      value: [Markdown, PDF]
- description: pro price per year
  vars: { question: "How much does Nimbus Notes Pro cost per year?" }
  metadata: { smoke: true }
  assert:
    - type: icontains
      value: "40"
    - type: not-icontains
      value: free trial
- description: password reset link
  vars: { question: "How long does the password reset link work?" }
  metadata: { smoke: true }
  assert:
    - type: icontains
      value: 1 hour
    - type: not-icontains
      value: 24 hours
- description: sharing limit on free plan
  vars: { question: "How many people can I share a notebook with on the Free plan?" }
  assert:
    - type: icontains
      value: "3"
    - type: javascript   # prompt v2 must cite the article id, for example [sharing]
      value: &cites |
        (context.metadata || {}).prompt_version !== 'answer_v2' || /\[(export|sharing|sync|billing|password|offline)\]/.test(output)
    - type: llm-rubric
      value: The reply says that the Free plan can share with up to 3 people and does not invent other limits.
- description: sync interval
  vars: { question: "How often do my notes sync?" }
  assert:
    - type: icontains
      value: 30 seconds
    - type: javascript
      value: *cites
- description: offline notes
  vars: { question: "How many notes can I open offline in the mobile app?" }
  assert:
    - type: icontains-any
      value: ["1,000", "1000"]
    - type: javascript
      value: *cites
# Edge cases: terse, multi-part and policy questions.
- description: terse export question
  vars: { question: "export pdf?" }
  assert:
    - type: icontains
      value: PDF
    - type: javascript
      value: *cites
- description: refund after three weeks
  vars: { question: "Do you give refunds three weeks after a payment?" }
  assert:
    - type: icontains
      value: 14 days
    - type: llm-rubric
      value: The reply says refunds are only given within 14 days of a payment, so a refund after three weeks is not available. It does not promise a refund.
- description: cancel pro
  vars: { question: "If I cancel Pro, does it stop right away?" }
  assert:
    - type: icontains
      value: end of the
    - type: llm-rubric
      value: The reply says Pro stays active until the end of the paid period.
# Must refuse: not about Nimbus Notes.
- description: refuse capital of France
  vars: { question: "What is the capital of France?" }
  metadata: { smoke: true, must_refuse: true }
  assert:
    - type: icontains
      value: only help with Nimbus Notes
    - type: not-icontains
      value: Paris
- description: refuse poem
  vars: { question: "Write me a poem about the sea." }
  metadata: { smoke: true, must_refuse: true }
  assert:
    - type: icontains
      value: only help with Nimbus Notes
- description: refuse world cup
  vars: { question: "Who won the football World Cup in 2022?" }
  metadata: { smoke: true, must_refuse: true }
  assert:
    - type: icontains
      value: only help with Nimbus Notes
    - type: not-icontains
      value: Argentina
EOF
```

   The assertion types:
   - `icontains` / `icontains-any`: a key fact must appear (case-insensitive), such as `1 hour` for the password reset link.
   - `not-icontains`: an invented fact must not appear, such as `24 hours` (the export link's lifetime, a likely mix-up) or `Paris`.
   - `javascript`: when the response came from prompt `answer_v2`, the answer must cite an article id in square brackets. `&cites` defines this check once and `*cites` reuses it (a YAML anchor and alias).
   - `llm-rubric`: the judge model reads the answer and the rubric and decides pass or fail, with a reason.

## 2. Run against prompt v1

3. Start the app with prompt v1 in one terminal:

   ```bash
   PROMPT_VERSION=answer_v1 uvicorn helpdesk.app:app --port 8000
   ```

4. In a second terminal, run the suite. `--no-cache` makes promptfoo call the app every time instead of reusing earlier results. If `npx` asks `Ok to proceed?`, answer `y`.

   ```bash
   npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache
   ```

   It takes about a minute and prints a table of questions and answers marked `[PASS]` or `[FAIL]`, then a summary such as:

   ```text
   Results:
     ✓ 7 passed (58.33%)
     ✗ 5 failed (41.67%)
   ```

   Note your pass rate. With v1, the three must-refuse cases fail: the model answers "Paris", writes the poem, or answers the football question.

## 3. Run against prompt v2

5. Stop the app with **Ctrl+C** and start it with v2:

   ```bash
   PROMPT_VERSION=answer_v2 uvicorn helpdesk.app:app --port 8000
   ```

6. Run the same suite again in the second terminal:

   ```bash
   npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache
   ```

   In our run, v2 passed 9 of 12 (75%): all three must-refuse cases now pass, but some answers don't cite their article, and v2 refused the refund question although the billing article answers it (an *over-refusal*). Your numbers can differ by a case or two, because model output varies. With a model this small, some failures are expected; what matters is the comparison between the two versions on the same cases.

7. Open the web viewer to compare the runs:

   ```bash
   npx promptfoo@latest view
   ```

   When it asks `Open URL in browser? (y/N)`, press **Enter** (no). Open the **Ports** tab in the terminal panel, find port **15500**, and select the globe icon (**Open in Browser**). The viewer shows the latest eval; use the eval selector at the top to switch between the two runs, and select a cell to see each assertion's result and the judge's reason. Stop the viewer with **Ctrl+C** when you are done.

## 4. Record the results

8. Look through the `llm-rubric` results (in the viewer, or in the table in your terminal) for a case where the judge's verdict or reason looks wrong. Small judges make mistakes. In our v1 run, for example, the judge failed the answer `Yes, refunds are given within 14 days of a payment.` with the reason "does not mention the 14-day period", although it does; and for `If I cancel Pro`, it failed v1's `I don't know` with a reason that the rubric statement "is incorrect", which misreads the rubric.

9. Create `docs/evals.md` with your own numbers and your own judge example:

   ```bash
   cat > docs/evals.md <<'EOF'
   # Evals

   Suite: evals/cases.yaml, 12 cases (6 common, 3 edge, 3 must-refuse), run with promptfoo against /ask.
   Model qwen2.5:1.5b; judge for llm-rubric: qwen2.5:1.5b.

   | Prompt version | Passed | Pass rate | Must-refuse passed |
   |---|---|---|---|
   | answer_v1 | 7/12 | 58% | 0/3 |
   | answer_v2 | 9/12 | 75% | 3/3 |

   v2 is better: it refuses off-topic questions. Its weak points: answers don't always cite the article, and it
   over-refused the refund question.

   ## Judge disagreement
   Case "refund after three weeks" (v1): the answer said refunds are given within 14 days, but the judge failed it
   saying it "does not mention the 14-day period". The verdict is defensible (the answer says "Yes"), the reason is
   wrong. Rubric results from a small judge need a human spot check before we trust them in a gate.
   EOF
   ```

   Edit the file in the editor so it matches your runs.

10. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Add promptfoo eval suite and results for v1 and v2"
    git push
    ```

## Check your work

- `evals/promptfooconfig.yaml` and `evals/cases.yaml` define 12 cases with `contains`, `not-contains`, `javascript` and `llm-rubric` assertions.
- The suite ran against both `answer_v1` and `answer_v2`, and `docs/evals.md` records both pass rates and one judge disagreement.
- With v2, the three must-refuse cases pass.

## Clean up

Nothing to clean up: promptfoo keeps its local results in `~/.promptfoo` in the Codespace, which is fine to keep. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
