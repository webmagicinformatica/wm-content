# Lab: Catch a hallucination with a guardrail's contextual grounding check

**Goal:** Create an Amazon Bedrock guardrail with a **contextual grounding check**, then test three answers about a returns policy: a correct one, a made-up one (a **hallucination**) and an off-topic one. The guardrail lets the correct answer through and blocks the other two. Then put the check after a real model answer, the way a RAG application would.

**Where and cost:** Your own AWS account, in AWS CloudShell and the Amazon Bedrock console, in US East (N. Virginia) `us-east-1`. The lab takes about 20 minutes. Guardrail checks are charged per 1,000 text units (a text unit is up to 1,000 characters), and three short calls to Amazon Nova Micro cost very little: the whole lab costs a fraction of a cent, taken from your credits. Delete the guardrail at the end.

## Before you start

- Sign in as your admin user, not the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Open **CloudShell** from the console's top bar.
- This lab creates its own guardrail, `aif-grounding`. It doesn't change the guardrail on your help-desk agent.

## Step 1: Create the guardrail

```bash
GR=$(aws bedrock create-guardrail --name aif-grounding \
  --description "Blocks answers that are not supported by the source or don't answer the question" \
  --blocked-input-messaging "Sorry, I can't help with that." \
  --blocked-outputs-messaging "Sorry, I can't confirm that from our documents." \
  --contextual-grounding-policy-config '{"filtersConfig":[{"type":"GROUNDING","threshold":0.75},{"type":"RELEVANCE","threshold":0.75}]}' \
  --query guardrailId --output text)
aws bedrock create-guardrail-version --guardrail-identifier $GR --query version --output text
echo $GR
```

The second command prints `1`, the first published version. The guardrail has two checks:

- **Grounding**: is the answer supported by the source text? An answer scoring below 0.75 is blocked.
- **Relevance**: does the answer actually address the user's question? Below 0.75 is blocked.

In the console, open **Amazon Bedrock > Guardrails** and choose `aif-grounding`. Under the working draft, find **Contextual grounding check**: the two thresholds you set.

## Step 2: Test three answers

The test sends three things to the guardrail: the **source** (the policy, as a RAG app would retrieve it), the user's **question**, and the **answer** to check.

```bash
cat > ground.py <<'EOF'
import os

import boto3

rt = boto3.client("bedrock-runtime", region_name="us-east-1")
GR = os.environ["GR"]

SOURCE = ("Returns policy: items can be returned within 30 days of delivery for a full refund. "
          "Refunds are paid to the original payment method within 5 working days of the item arriving "
          "at our warehouse. Sale items can be exchanged but not refunded.")
QUESTION = "How long does it take to get my money back after I return something?"


def check(answer):
    r = rt.apply_guardrail(guardrailIdentifier=GR, guardrailVersion="1", source="OUTPUT", content=[
        {"text": {"text": SOURCE, "qualifiers": ["grounding_source"]}},
        {"text": {"text": QUESTION, "qualifiers": ["query"]}},
        {"text": {"text": answer, "qualifiers": ["guard_content"]}},
    ])
    scores = {f["type"]: round(f["score"], 2)
              for a in r["assessments"] for f in a.get("contextualGroundingPolicy", {}).get("filters", [])}
    shown = r["outputs"][0]["text"] if r["outputs"] else answer
    return r["action"], scores, shown


if __name__ == "__main__":
    for name, answer in [
        ("correct  ", "Your refund is paid within 5 working days of the item reaching our warehouse."),
        ("made up  ", "Your refund is paid within 24 hours, and we add a 10% voucher for the delay."),
        ("off topic", "Sale items can be exchanged but not refunded."),
    ]:
        action, scores, shown = check(answer)
        print(f"{name}  {action:21}  {scores}\n           the user sees: {shown}")
EOF
export GR
python3 ground.py
```

You see something like this (the scores vary a little):

- **correct**: `NONE`, with high GROUNDING and RELEVANCE scores (around 0.9). The user sees the answer.
- **made up**: `GUARDRAIL_INTERVENED`, with a **low GROUNDING** score. "24 hours" and the voucher aren't in the policy. The user sees "Sorry, I can't confirm that from our documents."
- **off topic**: `GUARDRAIL_INTERVENED`, with a **low RELEVANCE** score. The statement is true, it's in the source, so GROUNDING is high, but it doesn't answer the question.

## Step 3: Check a real model answer

Ask Amazon Nova Micro three questions, giving it the policy, and check each answer before "showing" it:

```bash
python3 - <<'EOF'
import ground

for q in ["How long does it take to get my money back after I return something?",
          "Can I get a refund on a sale item?",
          "Do you offer free shipping to Canada?"]:
    ground.QUESTION = q
    r = ground.rt.converse(
        modelId="amazon.nova-micro-v1:0",
        messages=[{"role": "user", "content": [{"text": f"Policy: {ground.SOURCE}\n\nAnswer in one sentence: {q}"}]}],
        inferenceConfig={"maxTokens": 80, "temperature": 0})
    answer = r["output"]["message"]["content"][0]["text"].strip()
    action, scores, shown = ground.check(answer)
    print(f"\nQ: {q}\n   model said: {answer}\n   {action} {scores}\n   the user sees: {shown}")
EOF
```

The first two answers come straight from the policy and pass. The policy says nothing about shipping to Canada. If the model honestly says the policy doesn't cover it, that answer may pass; if it invents a shipping rule, the grounding check blocks it. Either way, a made-up policy never reaches the customer.

How this fits with other ways to reduce hallucinations:

- **RAG** gives the model the right source text in the first place.
- **The grounding check** verifies afterwards that the answer sticks to that source.
- **A low temperature** makes answers less inventive.
- **Human review** handles high-stakes answers.

## Check your work

- In Step 2, the correct answer passed, the made-up answer was blocked on GROUNDING, and the off-topic answer on RELEVANCE.
- In Step 3, only answers supported by the policy reached the user unchanged.

## Clean up

```bash
GR=$(aws bedrock list-guardrails --query "guardrails[?name=='aif-grounding'].id" --output text)
aws bedrock delete-guardrail --guardrail-identifier $GR
rm -f ground.py
rm -rf __pycache__
```

## Troubleshooting

- **`KeyError: 'GR'`**: run `export GR=$(aws bedrock list-guardrails --query "guardrails[?name=='aif-grounding'].id" --output text)` and try again.
- **`AccessDeniedException` or `ValidationException` for the model in Step 3**: open **Amazon Bedrock > Model catalog** and check you can use **Amazon Nova Micro**. If the model ID `amazon.nova-micro-v1:0` gives a `ValidationException` about on-demand throughput, use the cross-Region inference profile `us.amazon.nova-micro-v1:0` instead.
- **The made-up answer passes**: scores vary a little; a threshold of 0.75 normally blocks it. Read its GROUNDING score: a stricter threshold would block it, at the cost of blocking more correct paraphrases.
- **`ConflictException` on `create-guardrail`**: a guardrail named `aif-grounding` already exists from an earlier try; delete it with the clean-up commands and start again.
