# Using Amazon Bedrock Guardrails in applications: ApplyGuardrail, versions, tiers and enforcement

Your team has a well-tested guardrail. It blocks investment advice, masks phone numbers and stops jailbreaks in the console test panel. Then you find that one microservice calls the model without it, another uses a model hosted on Amazon SageMaker AI that the guardrail never sees, and nobody can tell which policy blocked last night's complaints. A guardrail only protects the calls it is attached to. This topic is about attaching it everywhere, enforcing it, and reading what it did.

## Attaching a guardrail to model calls

- **Converse and ConverseStream**: pass `guardrailConfig` with `guardrailIdentifier` (ID or ARN), `guardrailVersion` and, while you debug, `trace` set to `enabled`.
- **InvokeModel and InvokeModelWithResponseStream**: pass the `guardrailIdentifier` and `guardrailVersion` parameters with the provider-native body.

When the guardrail blocks the input or the output, Converse returns **`stopReason` `guardrail_intervened`** and your blocked message as the answer. Your code should check for it, for example to log the event or show a help link, instead of treating the blocked message as a normal answer.

```python
response = client.converse(
    modelId="<inference-profile-id>",
    messages=[{"role": "user", "content": [
        {"text": "You are a support assistant for Example Shop."},
        {"guardContent": {"text": {"text": user_question}}},
    ]}],
    guardrailConfig={"guardrailIdentifier": "<guardrail-id>", "guardrailVersion": "1", "trace": "enabled"},
)
if response["stopReason"] == "guardrail_intervened":
    print(response["trace"]["guardrail"])
```

## Tag the user's input

An application prompt mixes your own instructions with what the user typed. You want filters, and especially the prompt attack filter, to judge the **user content**, not your system instructions.

- In Converse, put the user's text in a **`guardContent`** block. Once any guardContent block appears in the request, the guardrail evaluates only the guardContent blocks and skips the other content blocks. The system prompt is evaluated only if you also wrap it in guardContent.
- With InvokeModel, wrap the user's text in input tags, `<amazon-bedrock-guardrails-guardContent_xyz>` ... `</amazon-bedrock-guardrails-guardContent_xyz>`, where `xyz` is a random tag suffix you choose per request so a user can't close the tag themselves.

## Streaming with guardrails

ConverseStream checks the output as it is generated, in chunks. In the default **synchronous** mode, each chunk is checked before it is sent, which adds a little delay. In **asynchronous** mode, chunks are sent at once and checked in the background, which is faster but means a policy violation can reach the user before the guardrail reacts. Use synchronous mode when masking PII matters.

## ApplyGuardrail: guardrails without a Bedrock model

The **ApplyGuardrail API** evaluates any text against a guardrail **without calling a model**. Set `source` to `INPUT` for a prompt or `OUTPUT` for a response.

- Use it with models on SageMaker AI, other providers or your own servers.
- Use it to check text at any point: retrieved documents, tool results, or an answer before you store it.
- The response gives `action` (`GUARDRAIL_INTERVENED` or `NONE`), the processed text (for example with PII masked) and **assessments** that name the policy and the match.

## Versions and tiers

- You edit the **working draft** (`DRAFT`) and create **numbered versions**, which are fixed snapshots. Production uses a version, so editing the draft never changes live behaviour.
- **Classic tier**: the original safeguard models.
- **Standard tier**: more robust detection and support for more languages, and it **requires cross-Region inference**, so evaluation can run in other Regions of your geography. Choose it for multilingual apps and stronger prompt attack detection, after checking your data residency rules.

## Enforcement

A guardrail that teams can leave out is a suggestion. Make it mandatory:

- The IAM condition key **`bedrock:GuardrailIdentifier`** on `bedrock:InvokeModel` actions lets you deny any call that does not use a specific guardrail (ARN with version).
- **Account-level and AWS Organizations-level enforced guardrails** apply a guardrail to model calls across an account or many accounts, without each application adding it. Check the current documentation for setup and scope.

```json
{
  "Effect": "Deny",
  "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  "Resource": "*",
  "Condition": {
    "StringNotEquals": {
      "bedrock:GuardrailIdentifier": "arn:aws:bedrock:us-east-1:111122223333:guardrail/<guardrail-id>:1"
    }
  }
}
```

## Seeing what intervened

- With trace enabled, the response shows each policy's assessment: for example a denied topic named "Investment advice" with action BLOCKED.
- Guardrails publish **CloudWatch metrics**, such as invocations and interventions, so you can alarm on spikes. Model invocation logging records the full request and response for audit.

## Try it

1. In the Amazon Bedrock console in us-east-1, create a small guardrail with one denied topic, and create version 1.
2. In AWS CloudShell, run `aws bedrock-runtime apply-guardrail --guardrail-identifier <guardrail-id> --guardrail-version 1 --source INPUT --content '[{"text":{"text":"Which shares should I buy?"}}]'`.
3. Read `action` and `assessments`.
4. Clean up: delete the guardrail, which deletes its versions.

## Exam tips

- "Same safety rules for a model on SageMaker AI or another provider" points to the **ApplyGuardrail API**.
- "Every model call must use the approved guardrail" points to the **`bedrock:GuardrailIdentifier`** condition key, or organisation-level enforcement.
- "Many languages and stronger detection" points to the **Standard tier**, which needs cross-Region inference.
- `stopReason` **`guardrail_intervened`** means the guardrail blocked or changed the content.
- Tag user input so the prompt attack filter judges the user's text.

## Key terms

- **guardContent**: the Converse content block that marks text for guardrail evaluation.
- **ApplyGuardrail**: evaluates text against a guardrail without a model call.
- **Guardrail version**: an immutable snapshot used in production.
- **Standard tier**: the guardrail tier with broader language support, using cross-Region inference.
