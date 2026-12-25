# Lab: Catch ungrounded and off-topic answers with a contextual grounding check

**Goal:** create a guardrail with a contextual grounding check, score answers against a source passage and a user question with the ApplyGuardrail API, see a correct answer pass while a made-up figure and an off-topic answer are blocked, then put the check after a real model call in a small RAG-style pipeline.

**Where and cost:** your own AWS account, in AWS CloudShell and the Amazon Bedrock console, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Guardrail checks are priced per 1,000 text units (a text unit is up to 1,000 characters), and a few model calls on a low-cost model cost a fraction of a cent: the whole lab costs a fraction of a cent. Check the current Amazon Bedrock pricing page. Delete the guardrail at the end.

**Before you start:**

- Do the lab "Create a guardrail and apply it from code" first, so ApplyGuardrail is familiar.
- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`. Update boto3: `pip3 install --user --upgrade --quiet boto3`.

## 1. Create a guardrail with grounding and relevance thresholds

```bash
GR=$(aws bedrock create-guardrail --name aip-grounding \
  --description "Contextual grounding check for RAG answers" \
  --blocked-input-messaging "Sorry, I can't help with that." \
  --blocked-outputs-messaging "Sorry, I can't confirm that from our documents." \
  --contextual-grounding-policy-config '{"filtersConfig":[{"type":"GROUNDING","threshold":0.75},{"type":"RELEVANCE","threshold":0.75}]}' \
  --query guardrailId --output text)
aws bedrock create-guardrail-version --guardrail-identifier $GR --query version --output text
echo $GR
```

The second command prints `1`. Two checks are on:

- **Grounding**: is the answer supported by the source? Scores below 0.75 are blocked.
- **Relevance**: does the answer address the user's question? Scores below 0.75 are blocked.

Open **Amazon Bedrock > Guardrails**, choose `aip-grounding`, and find **Contextual grounding check** in the working draft: the same two thresholds.

## 2. Score three answers

Create `ground.py` with `nano ground.py`, paste and save:

```python
import os
import sys

import boto3

rt = boto3.client("bedrock-runtime", region_name="us-east-1")
GR, VER = os.environ["GR"], "1"

SOURCE = ("Returns policy: items can be returned within 30 days of delivery for a full refund. "
          "Refunds are paid to the original payment method within 5 working days of the item arriving "
          "at our warehouse. Sale items can be exchanged but not refunded.")
QUESTION = "How long does it take to get my money back after I return something?"


def check(answer):
    r = rt.apply_guardrail(guardrailIdentifier=GR, guardrailVersion=VER, source="OUTPUT", content=[
        {"text": {"text": SOURCE, "qualifiers": ["grounding_source"]}},
        {"text": {"text": QUESTION, "qualifiers": ["query"]}},
        {"text": {"text": answer, "qualifiers": ["guard_content"]}},
    ])
    scores = {f["type"]: (round(f["score"], 2), f["action"])
              for a in r["assessments"] for f in a.get("contextualGroundingPolicy", {}).get("filters", [])}
    return r["action"], scores, r["outputs"][0]["text"] if r["outputs"] else answer


if __name__ == "__main__":
    for name, answer in [
        ("grounded ", "Your refund is paid within 5 working days of the item reaching our warehouse."),
        ("made up  ", "Your refund is paid within 24 hours, and we add a 10% voucher for the delay."),
        ("off topic", "Our warehouse is open Monday to Friday and ships most orders the same day."),
    ]:
        action, scores, shown = check(answer)
        print(f"{name} {action:22} {scores}\n          user sees: {shown}")
```

Run it:

```bash
export GR=$(aws bedrock list-guardrails --query "guardrails[?name=='aip-grounding'].id" --output text)
python3 ground.py
```

Expected (scores vary a little):

- **grounded**: action `NONE`, grounding and relevance scores high (around 0.9), so the user sees the answer.
- **made up**: action `GUARDRAIL_INTERVENED`, a low **GROUNDING** score with action `BLOCKED`: "24 hours" and the voucher are not in the source. The user sees your blocked-output message instead.
- **off topic**: action `GUARDRAIL_INTERVENED`, a low **RELEVANCE** score: the answer may be true, but it doesn't answer the question.

The `qualifiers` tell the guardrail which text is the source of truth (`grounding_source`), which is the user's question (`query`) and which is the answer to check (`guard_content`). The check only runs on output, never on input.

## 3. Put the check after a real model call

Ask the model questions with the source in the prompt, and check each answer before showing it:

```bash
export MODEL_ID="<inference-profile-id>"
python3 - <<'PY'
import os
import ground
for q in ["How long does it take to get my money back after I return something?",
          "Can I get a refund on a sale item?",
          "Do you offer free shipping to Canada?"]:
    ground.QUESTION = q
    r = ground.rt.converse(modelId=os.environ["MODEL_ID"],
        system=[{"text": "Answer in one sentence."}],
        messages=[{"role": "user", "content": [{"text": f"Policy: {ground.SOURCE}\n\nQuestion: {q}"}]}],
        inferenceConfig={"maxTokens": 80, "temperature": 0})
    answer = r["output"]["message"]["content"][0]["text"].strip()
    action, scores, shown = ground.check(answer)
    print(f"\nQ: {q}\n   model: {answer}\n   {action} {scores}\n   user sees: {shown}")
PY
```

The first two answers come from the policy and pass. For the third, the policy says nothing about shipping: if the model honestly says the policy doesn't cover it, the answer may pass; if it invents a shipping rule, the grounding check blocks it. Either way, a made-up policy never reaches the user.

## 4. Tune the threshold

Thresholds trade false blocks against missed hallucinations. Try a stricter one:

```bash
aws bedrock update-guardrail --guardrail-identifier $GR --name aip-grounding \
  --blocked-input-messaging "Sorry, I can't help with that." \
  --blocked-outputs-messaging "Sorry, I can't confirm that from our documents." \
  --contextual-grounding-policy-config '{"filtersConfig":[{"type":"GROUNDING","threshold":0.95},{"type":"RELEVANCE","threshold":0.75}]}' \
  --query version --output text
sed -i 's/GR, VER = os.environ\["GR"\], "1"/GR, VER = os.environ["GR"], "DRAFT"/' ground.py
python3 ground.py
```

`update-guardrail` changes the working draft (`DRAFT`); version 1 keeps the old setting, which is why the script now calls `DRAFT`. At 0.95, even a correct paraphrase can be blocked. In production you'd pick a threshold with a labelled test set of good and bad answers, then publish it as a new version.

## Check your work

- The grounded answer passed, the made-up answer was blocked on **GROUNDING**, and the off-topic answer on **RELEVANCE**.
- In step 3, only answers supported by the policy reached the user unchanged.

## Clean up

```bash
GR=$(aws bedrock list-guardrails --query "guardrails[?name=='aip-grounding'].id" --output text)
aws bedrock delete-guardrail --guardrail-identifier $GR
rm -f ground.py
```

Deleting the guardrail deletes all its versions.

## Troubleshooting

- **`ValidationException` about qualifiers or the grounding source**: all three blocks are needed, each with its qualifier, and `source` must be `OUTPUT`.
- **`contextualGroundingPolicy` is missing from the assessments**: the guardrail version you called has no grounding check; check `VER` and that you created version 1 after setting the policy.
- **Scores differ from the text**: scores come from a model and change slightly between runs and versions; compare them with your threshold, not with the numbers here.
