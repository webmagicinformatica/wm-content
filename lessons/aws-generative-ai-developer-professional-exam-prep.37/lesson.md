# Protecting sensitive data: PII detection, masking, anonymisation and retention

A support team loads three years of customer emails into a knowledge base so an assistant can answer questions about past cases. A week later, a user asks about "orders from Chennai" and the answer quotes a customer's full name, phone number and card number. Nothing was hacked. The data simply went where it should never have gone. Protecting personal data in GenAI is about four things: **find** it, **remove or transform** it before it spreads, **filter** it at the model, and **delete** what you no longer need.

## Find it: Amazon Macie

**Amazon Macie** discovers sensitive data in **Amazon S3**. It inspects objects with managed data identifiers (names, addresses, card numbers, credentials and many more) and your own custom data identifiers (regex plus keywords, for example an internal customer ID).

- Run Macie on the buckets that feed **knowledge bases**, **fine-tuning datasets** and **log archives** before you use them.
- Findings go to the Macie console, Amazon EventBridge and AWS Security Hub, so a pipeline can quarantine a file automatically.

Macie tells you *where* sensitive data is. It does not change the files.

## Remove it: Amazon Comprehend

**Amazon Comprehend** detects PII entities in text, with a type, a position and a confidence score.

- `DetectPiiEntities` (real time) returns each entity's type and offsets, so your code can redact it.
- `ContainsPiiEntities` answers "is there any PII here?" quickly, for routing.
- Asynchronous PII jobs on S3 can write **redacted copies** of whole document sets, replacing entities with a mask character or with the entity type.

Check the current documentation for supported languages and entity types.

```python
import boto3

comprehend = boto3.client("comprehend", region_name="us-east-1")
text = "Hi, I'm Asha Rao. My card is 4111 1111 1111 1111 and my email is asha@example.com."

resp = comprehend.detect_pii_entities(Text=text, LanguageCode="en")
for e in sorted(resp["Entities"], key=lambda e: e["BeginOffset"], reverse=True):
    if e["Score"] >= 0.9:
        text = text[:e["BeginOffset"]] + f"[{e['Type']}]" + text[e["EndOffset"]:]
print(text)
```

The output reads like `Hi, I'm [NAME]. My card is [CREDIT_DEBIT_NUMBER] and my email is [EMAIL].` Working from the end of the string backwards keeps the earlier offsets valid. Run this in a Lambda function **before** text is embedded, indexed or sent to a model.

## Filter it at the model: Guardrails sensitive information filters

**Amazon Bedrock Guardrails** sensitive information filters check prompts and responses at run time.

- For each PII type, choose **Block** (the whole message is replaced by your blocked message) or **Mask** (the value is replaced by a tag such as `{EMAIL}` and the rest of the answer is kept).
- Add **regex patterns** for your own identifiers, such as an order number format.
- You can set different actions for input and output.

Use Mask when the answer is still useful without the value, and Block when any leak is unacceptable. Guardrails protect live traffic; they don't clean the data you already stored.

## Masking, tokenisation and anonymisation

| Technique | What happens | Reversible | Use when |
|---|---|---|---|
| **Masking** | Value replaced by `[EMAIL]` or `****` | No | The model doesn't need the value |
| **Tokenisation** | Value replaced by a random token; a secure vault maps it back | Yes, for authorised systems | A later step needs the real value, for example to send the reply |
| **Anonymisation** | Identifying details removed or generalised so a person can't be re-identified | No | Analytics, training and evaluation data |

Keep usefulness in mind. `[NAME] from [CITY] reported a late delivery` still lets the model summarise the case. Replacing every entity with `****` can remove the meaning. Consistent placeholders (`[CUSTOMER_1]`, `[CUSTOMER_2]`) keep track of who said what.

## Delete it: retention rules

Prompts and responses end up in logs, chat history and S3 archives. Keep them only as long as you need them.

- **S3 Lifecycle configurations** expire objects after a number of days, per prefix:

```bash
aws s3api put-bucket-lifecycle-configuration --bucket my-genai-logs \
  --lifecycle-configuration '{"Rules":[{"ID":"expire-prompts","Filter":{"Prefix":"invocations/"},"Status":"Enabled","Expiration":{"Days":30}}]}'
```

- **DynamoDB TTL** deletes chat-history items after the epoch time in a TTL attribute. Deletion happens in the background, not at the exact second, so filter expired items in queries.
- **CloudWatch Logs retention** is set per log group; new log groups never expire by default.

## Redaction in invocation logs

Model invocation logging records full prompts and responses. In CloudWatch Logs, a **data protection policy** on the log group can detect and mask sensitive data such as emails and card numbers in log events; only principals with the `logs:Unmask` permission can see the original values. Combine it with a short retention period and a KMS key on the log group. Check the current documentation for the identifiers it supports.

## Exam tips

- "Find PII in S3 buckets before building a knowledge base" points to **Amazon Macie**.
- "Redact PII in text before it reaches the model or the index" points to **Amazon Comprehend**.
- "Mask PII in model responses at run time" points to **Guardrails sensitive information filters** with Mask.
- "Delete old prompts automatically" points to **S3 Lifecycle**, **DynamoDB TTL** or **log retention**.
- Tokenisation is the reversible option; masking and anonymisation are not.

## Key terms

- **PII**: personally identifiable information, such as names, emails and card numbers.
- **Managed data identifier**: a built-in Macie detector for one type of sensitive data.
- **Tokenisation**: replacing a value with a token that an authorised vault can map back.
- **Anonymisation**: removing identifying details so data no longer points to a person.
- **TTL**: time to live, the point after which an item is deleted automatically.
