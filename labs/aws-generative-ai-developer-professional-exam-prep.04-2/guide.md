# Lab: Validate and clean input before it reaches a model

**Goal:** build a small validation step in front of Amazon Bedrock: reject records that are empty, too long or in an unsupported language, mask personal data with Amazon Comprehend, publish the pass and reject counts as Amazon CloudWatch metrics, and only then send clean text to a model.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudWatch console, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Amazon Comprehend charges per 100-character unit with a 3-unit minimum per request, so a dozen short records cost a fraction of a cent; a few custom CloudWatch metrics fall in the free allowance of 10, and a few short Bedrock calls cost a fraction of a cent. Check the current pricing pages. Nothing is left running.

**Before you start:**

- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab (for example Amazon Nova 2 Lite).
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`.

## 1. Create test records, good and bad

```bash
cat > tickets.jsonl <<'EOF2'
{"id": "t1", "text": "My order 4471 arrived with a cracked screen. Please send a replacement."}
{"id": "t2", "text": ""}
{"id": "t3", "text": "Hola, mi pedido no ha llegado y necesito ayuda urgente por favor."}
{"id": "t4", "text": "Hi, I'm Jane Doe, call me on 555-0142 or jane.doe@example.com about the refund for order 9921."}
{"id": "t5"}
{"id": "t6", "text": "The app logs me out every few minutes since yesterday's update. Very annoying."}
EOF2
python3 -c "print('{\"id\": \"t7\", \"text\": \"' + 'too long ' * 400 + '\"}')" >> tickets.jsonl
wc -l tickets.jsonl
```

Seven records: two good ones (`t1`, `t6`), one empty, one missing its text, one in Spanish, one with personal data, and one far too long.

## 2. Write the validator

Create `validate.py` with `nano validate.py`, paste and save:

```python
import json
import os
import sys

import boto3

comprehend = boto3.client("comprehend", region_name="us-east-1")
cloudwatch = boto3.client("cloudwatch", region_name="us-east-1")

MAX_CHARS = 2000          # keep prompts within budget and context
ALLOWED_LANGS = {"en"}    # what the downstream prompt and model are tested for


def check(record):
    """Return (clean_text, None) or (None, reason)."""
    text = record.get("text")
    if not isinstance(text, str):
        return None, "missing_text"
    text = " ".join(text.split())  # normalise whitespace
    if not text:
        return None, "empty"
    if len(text) > MAX_CHARS:
        return None, "too_long"
    lang = comprehend.detect_dominant_language(Text=text)["Languages"][0]
    if lang["LanguageCode"] not in ALLOWED_LANGS:
        return None, f"language_{lang['LanguageCode']}"
    # Mask personal data, replacing from the end so offsets stay valid.
    pii = comprehend.detect_pii_entities(Text=text, LanguageCode="en")["Entities"]
    for e in sorted(pii, key=lambda e: e["BeginOffset"], reverse=True):
        if e["Score"] >= 0.8:
            text = text[: e["BeginOffset"]] + f"[{e['Type']}]" + text[e["EndOffset"]:]
    return text, None


passed, rejected = [], {}
for line in open(sys.argv[1]):
    record = json.loads(line)
    clean, reason = check(record)
    if reason:
        rejected[reason] = rejected.get(reason, 0) + 1
        print(f"REJECT {record['id']:3} {reason}")
    else:
        passed.append({"id": record["id"], "text": clean})
        print(f"PASS   {record['id']:3} {clean[:90]}")

metrics = [{"MetricName": "Passed", "Value": len(passed), "Unit": "Count"}]
metrics += [{"MetricName": "Rejected", "Dimensions": [{"Name": "Reason", "Value": r}], "Value": n, "Unit": "Count"}
            for r, n in rejected.items()]
cloudwatch.put_metric_data(Namespace="GenAILab/InputValidation", MetricData=metrics)
json.dump(passed, open("clean.json", "w"), indent=1)
print(f"\n{len(passed)} passed, {sum(rejected.values())} rejected -> clean.json")
```

What each check protects:

- **Structure** (`missing_text`, `empty`): bad records would waste a model call or crash the prompt template.
- **Size** (`too_long`): long input costs tokens and can overflow the context window.
- **Language**: the prompt and its evaluation were built for English; other languages go to a separate path (for example Amazon Translate first).
- **Personal data**: the model, its logs and any later training data never see names, phone numbers or email addresses.

## 3. Run it

```bash
python3 validate.py tickets.jsonl
```

Expected:

```text
PASS   t1  My order 4471 arrived with a cracked screen. Please send a replacement.
REJECT t2  empty
REJECT t3  language_es
PASS   t4  Hi, I'm [NAME], call me on [PHONE] or [EMAIL] about the refund for order 9921.
REJECT t5  missing_text
PASS   t6  The app logs me out every few minutes since yesterday's update. Very annoying.
REJECT t7  too_long

3 passed, 4 rejected -> clean.json
```

The exact entity labels can differ slightly. Note that the order numbers stay: they aren't personal data, and the model needs them.

## 4. See the metrics

1. Open **CloudWatch**, then **Metrics**, **All metrics**, and choose the custom namespace **GenAILab/InputValidation** (it can take a minute or two to appear).
2. Open **Reason** and select all the `Rejected` metrics, then go back and add `Passed`. Set the graph statistic to **Sum** and the period to **1 minute**.

In production you'd alarm when the reject rate jumps, for example after an upstream system changes its export format. For data that lands in S3 or a data lake in bulk, **AWS Glue Data Quality** runs rules like these over whole tables.

## 5. Send only clean text to the model

```bash
export MODEL_ID="<inference-profile-id>"
python3 - <<'PY'
import json, os, boto3
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
for r in json.load(open("clean.json")):
    out = bedrock.converse(
        modelId=os.environ["MODEL_ID"],
        system=[{"text": "Classify the support ticket as one of: damaged_item, refund, app_bug, other. Reply with the label only."}],
        messages=[{"role": "user", "content": [{"text": r["text"]}]}],
        inferenceConfig={"maxTokens": 10, "temperature": 0})
    print(r["id"], out["output"]["message"]["content"][0]["text"].strip())
PY
```

Expected: `t1 damaged_item`, `t4 refund`, `t6 app_bug`. Only three model calls were made instead of seven, and none of them carried personal data.

## Check your work

- The validator passed `t1`, `t4` and `t6` and rejected the other four with the right reasons.
- `t4` reached the model with its name, phone and email masked.
- CloudWatch shows `Passed` and `Rejected` metrics in **GenAILab/InputValidation**.

## Clean up

```bash
rm -f tickets.jsonl validate.py clean.json
```

Custom metrics can't be deleted; they stop appearing after 15 months without new data and cost nothing once you stop sending them. Nothing else was created.

## Troubleshooting

- **`AccessDeniedException` from Comprehend**: your identity needs `comprehend:DetectDominantLanguage` and `comprehend:DetectPiiEntities` (an admin identity has them).
- **`t3` passes as English**: language detection needs enough words; it is reliable for full sentences like this one.
- **`TextSizeLimitExceededException`**: a record above Comprehend's size limit reached it; keep the `too_long` check before the Comprehend calls, as in the script.
- **The model replies with a sentence, not a label**: keep `temperature` at 0 and the system prompt as written, or add "Answer with one word."
