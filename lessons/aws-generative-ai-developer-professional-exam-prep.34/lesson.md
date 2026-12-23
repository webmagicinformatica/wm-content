# Defence in depth for GenAI: pre-filters, model guardrails, post-validation and API filtering

An insurance company's claims assistant has a strong guardrail. One day a user pastes a 40,000-character message full of odd Unicode characters and a hidden instruction. The guardrail catches the instruction, but the message was so large it already used a big share of the token budget, and a second, cleverer attempt gets through and produces an answer with a made-up policy link. No single control is perfect. **Defence in depth** layers several independent controls so that when one misses, another catches it.

Think of airport security: an ID check, a bag scanner, a body scanner and a gate agent. Each can miss something. Together they rarely do.

## The five layers

| Layer | Where | What it checks |
|---|---|---|
| 1. Input validation | Amazon API Gateway, AWS Lambda | Size, format, allowed characters, required fields |
| 2. Pre-processing filters | Amazon Comprehend | Toxicity, PII, language, custom categories |
| 3. Model guardrails | Amazon Bedrock Guardrails | Content, prompt attacks, denied topics, PII, grounding, on input and output |
| 4. Post-processing validation | AWS Lambda | Schema, allowed values, links, citations |
| 5. Response filtering and review | API layer, human review queue | Final redaction, risky categories held for a person |

## Layer 1: input validation and sanitisation

The cheapest checks come first.

- **API Gateway request validation** rejects bodies that don't match a JSON schema: missing fields, wrong types, strings over a maximum length.
- A **Lambda** function normalises and sanitises: trims size, removes control characters and invisible Unicode, and checks the language or format you expect.
- Rejecting a bad request here costs nothing in model tokens.

## Layer 2: Amazon Comprehend pre-filters

**Amazon Comprehend** is a natural language processing service. Before the model sees the text, you can call:

- `DetectToxicContent` for toxicity categories and a score;
- `DetectPiiEntities` to find and redact personal data you never want sent to a model;
- `DetectDominantLanguage` to route or reject unsupported languages;
- a **custom classifier** you train for your own categories, such as "claim fraud attempt".

Check the current documentation for supported languages and Regions.

```python
import boto3

comprehend = boto3.client("comprehend", region_name="us-east-1")

def prefilter(text):
    tox = comprehend.detect_toxic_content(TextSegments=[{"Text": text}], LanguageCode="en")
    if tox["ResultList"][0]["Toxicity"] > 0.7:
        return "reject"
    pii = comprehend.detect_pii_entities(Text=text, LanguageCode="en")
    return "redact" if pii["Entities"] else "ok"
```

The threshold `0.7` is an example. Tune it on your own data.

## Layer 3: Amazon Bedrock Guardrails

The guardrail checks the prompt and the response: content filters, the prompt attack filter, denied topics, sensitive information filters and contextual grounding checks. Enforce it with the `bedrock:GuardrailIdentifier` IAM condition key so no call skips it.

## Layer 4: post-processing validation

A response can pass every safety filter and still be wrong for your application. A Lambda function checks:

- **Schema**: is it valid JSON with the required fields (structured outputs help here)?
- **Allowed values**: is the claim status one of your real statuses?
- **Links and citations**: does every URL point to your own domain, and does every citation point to a retrieved source?

Failures trigger a retry with a corrected prompt, a safe fallback answer, or escalation.

## Layer 5: response filtering and human review

- A final **API response filter** strips anything that must never leave, such as internal IDs.
- **Human review queues** hold risky categories, such as a claim denial or a medical topic, for a person to approve before the user sees them.

## Custom moderation workflows

**AWS Step Functions** ties the layers together as a workflow: validate, pre-filter, call the model with a guardrail, post-validate, then either respond or wait for human approval with a task token. Each step is visible, retried on its own and audited. For real-time chat, keep layers 1 to 4 in the request path and send only flagged items to the review queue.

## Worked example

The claims assistant after the fix:

1. API Gateway rejects messages over 4,000 characters, and Lambda strips invisible characters.
2. Comprehend redacts policy-holder names and rejects toxic messages.
3. The guardrail blocks the hidden instruction with the prompt attack filter.
4. Lambda rejects the made-up link because it is not on the company's domain.
5. Any answer that mentions a claim denial waits for an adjuster.

## Try it

1. In AWS CloudShell in us-east-1, run `aws comprehend detect-toxic-content --language-code en --text-segments Text="You are useless and I hate this service"`.
2. Read the toxicity score and labels.
3. Run `aws comprehend detect-pii-entities --language-code en --text "Call Jane at 206-555-0100"` and read the entities.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Several independent controls so one failure doesn't let harm through" is **defence in depth**: no single layer is the answer.
- "Reject oversized or malformed input before it reaches the model" points to **API Gateway validation** and **Lambda** sanitisation.
- "Detect toxicity or PII before the FM call" points to **Amazon Comprehend**.
- "Check the answer's format, values and links" points to **post-processing validation** in Lambda.
- "High-risk outputs need approval" points to a **human review** step, often in Step Functions.

## Key terms

- **Defence in depth**: layered, independent controls.
- **Sanitisation**: cleaning input of unsafe or unexpected content.
- **Pre-filter**: a check before the model call.
- **Post-validation**: a check on the model's answer before it is used.
