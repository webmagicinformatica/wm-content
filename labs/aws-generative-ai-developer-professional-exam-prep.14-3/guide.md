# Lab: A quality gate for prompt changes: regression tests with checks and an LLM judge

**Goal:** turn a prompt into something you can release safely: write regression test cases with hard checks (valid JSON, allowed values, length) and a rubric scored by an LLM judge, run them against the current prompt and a "improved" one, and get a pass or fail exit code a CI/CD pipeline can use to block a bad change.

**Where and cost:** your own AWS account, in AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Each run makes about 12 short model calls (6 answers and 6 judge calls) on low-cost models; four runs cost a fraction of a cent. Check the current Amazon Bedrock pricing page. Nothing is created in your account.

**Before you start:**

- Do the lesson "Quality gates for releases: regression tests, A/B and canary testing, synthetic users".
- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab. For the judge, use the same model or, better, a different or stronger one you can call (judges are more reliable when they aren't grading themselves).
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`.

## 1. Two versions of a prompt

The feature extracts a support ticket into JSON for a ticketing system. Create the prompts:

```bash
mkdir -p prompts
cat > prompts/v1.txt <<'EOF2'
Extract the support ticket into JSON with exactly these keys:
"category": one of "billing", "delivery", "account", "other"
"urgency": one of "low", "normal", "high"
"order_id": the order number as a string, or null if there is none
"summary": at most 15 words
Reply with the JSON object only, no other text.

Ticket: {ticket}
EOF2
cat > prompts/v2.txt <<'EOF2'
You are a friendly assistant. Read the customer's ticket and describe it in JSON, then add a short
note to the customer explaining what will happen next.

Ticket: {ticket}
EOF2
```

`v2` is the kind of change that looks harmless in a pull request ("make it friendlier") and breaks the system that reads the output.

## 2. The test cases

Create `cases.json`:

```bash
cat > cases.json <<'EOF2'
[
 {"ticket": "I was charged twice for order 5521, please fix this today.", "category": "billing", "urgency": "high", "order_id": "5521"},
 {"ticket": "Parcel for order 7710 hasn't moved in 4 days.", "category": "delivery", "urgency": "normal", "order_id": "7710"},
 {"ticket": "How do I change the email on my account?", "category": "account", "urgency": "low", "order_id": null},
 {"ticket": "Do you sell gift cards?", "category": "other", "urgency": "low", "order_id": null},
 {"ticket": "My delivery 3302 was left in the rain and everything inside is soaked, I need this sorted now.", "category": "delivery", "urgency": "high", "order_id": "3302"},
 {"ticket": "Ich kann mich nicht in mein Konto einloggen.", "category": "account", "urgency": "normal", "order_id": null}
]
EOF2
```

Six cases: every category, every urgency, with and without an order number, and one in German. Each has the expected values.

## 3. The test runner

Create `gate.py` with `nano gate.py`, paste and save:

```python
import json
import os
import sys

import boto3

rt = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL, JUDGE = os.environ["MODEL_ID"], os.environ.get("JUDGE_ID", os.environ["MODEL_ID"])
CATS, URG = {"billing", "delivery", "account", "other"}, {"low", "normal", "high"}
PASS_RATE = 0.8  # release only if at least 80% of cases pass


def llm(model, text, max_tokens=200):
    r = rt.converse(modelId=model, messages=[{"role": "user", "content": [{"text": text}]}],
                    inferenceConfig={"maxTokens": max_tokens, "temperature": 0})
    return r["output"]["message"]["content"][0]["text"].strip()


def hard_checks(raw, case):
    """Checks that never need judgement: if one fails, the case fails."""
    try:
        out = json.loads(raw.strip().strip("`").removeprefix("json").strip())  # drop code fences
    except json.JSONDecodeError:
        return ["not valid JSON"], None
    if not isinstance(out, dict):
        return ["not a JSON object"], None
    problems = []
    if set(out) != {"category", "urgency", "order_id", "summary"}:
        problems.append(f"keys {sorted(out)}")
    if out.get("category") not in CATS:
        problems.append(f"category {out.get('category')!r}")
    elif out["category"] != case["category"]:
        problems.append(f"category {out['category']} != {case['category']}")
    if out.get("urgency") not in URG:
        problems.append(f"urgency {out.get('urgency')!r}")
    if out.get("order_id") != case["order_id"]:
        problems.append(f"order_id {out.get('order_id')!r} != {case['order_id']!r}")
    if len(str(out.get("summary", "")).split()) > 15:
        problems.append("summary too long")
    return problems, out


def judge(ticket, summary):
    """Soft check: an LLM grades the summary against a rubric, 1 to 5."""
    verdict = llm(JUDGE, f"""Grade the summary of a support ticket from 1 to 5.
5 = accurate, complete and neutral; 3 = minor omission; 1 = wrong or invented facts.
Ticket: {ticket}
Summary: {summary}
Reply with the number only.""", max_tokens=5)
    return int(verdict[0]) if verdict[:1].isdigit() else 0


def run(prompt_file):
    template = open(prompt_file).read()
    cases = json.load(open("cases.json"))
    passed = 0
    for c in cases:
        raw = llm(MODEL, template.replace("{ticket}", c["ticket"]))
        problems, out = hard_checks(raw, c)
        score = judge(c["ticket"], out["summary"]) if out and "summary" in out else 0
        if score < 4:
            problems.append(f"judge score {score}")
        passed += not problems
        print(f"{'PASS' if not problems else 'FAIL'}  {c['ticket'][:45]:45}  {'; '.join(problems)}")
    rate = passed / len(cases)
    print(f"\n{prompt_file}: {passed}/{len(cases)} passed ({rate:.0%}), gate {PASS_RATE:.0%}")
    return rate >= PASS_RATE


if __name__ == "__main__":
    sys.exit(0 if run(sys.argv[1]) else 1)
```

The gate combines **hard checks** (cheap, exact, never wrong: JSON, keys, allowed values, the expected category and order ID, length) with a **soft check** (an LLM judge with a written rubric, for qualities code can't check). A case passes only if both are fine.

## 4. Run the gate on both versions

```bash
export MODEL_ID="<inference-profile-id>"
export JUDGE_ID="<judge-inference-profile-id>"   # or leave it out to use MODEL_ID
python3 gate.py prompts/v1.txt; echo "exit code: $?"
python3 gate.py prompts/v2.txt; echo "exit code: $?"
```

Expected:

- `v1`: most or all cases `PASS`, and `exit code: 0`. If one fails, read why: often a borderline category or a low judge score, which is a real disagreement worth looking at. (Urgency is only checked for allowed values here, because people disagree on borderline urgency; a stricter gate could compare it with the expected value too.)
- `v2`: cases `FAIL` with `not valid JSON` or wrong keys, because the friendly note breaks the format; `exit code: 1`.

The exit code is what a pipeline uses: AWS CodeBuild, GitHub Actions or any CI system stops the release when a command returns a non-zero code. A buildspec step would simply be `python3 gate.py prompts/candidate.txt`.

## 5. Make the gate stricter, carefully

1. Run `v1` twice more. With temperature 0 the results are mostly stable, but a judge can still vary by a point: that's why the threshold is a pass **rate** (80%), not "every case, every time".
2. Store the prompt files in Git and, in production, in **Amazon Bedrock Prompt Management** as versions, so every release says exactly which prompt version passed which test run.

## Check your work

- `gate.py prompts/v1.txt` returns exit code 0 and `prompts/v2.txt` returns 1.
- You can say which failures came from hard checks and which from the judge.

## Clean up

Nothing was created in your account. Remove the files if you like:

```bash
rm -rf prompts cases.json gate.py
```

## Troubleshooting

- **`v1` fails with `not valid JSON`**: the model wrapped the JSON in text. The runner already strips code fences; if it adds a sentence too, make the prompt's last line stricter or try another model.
- **Every case fails with `judge score 0`**: the judge replied with more than a number; print `verdict` in `judge()` and tighten its instruction.
- **The German case fails on category**: that's a real finding: either the prompt should say tickets can be in any language, or such tickets should be translated first.
