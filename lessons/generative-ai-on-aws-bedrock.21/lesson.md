# Configuring a guardrail: tiers, filter strengths, PII and contextual grounding

You switch on every Amazon Bedrock Guardrails policy at the highest strength and test the Ridgeway Gear assistant. It now refuses "my tent pole snapped, how do I fix it?" because "snapped" looks violent. A guardrail set too loose lets harm through; one set too tight frustrates honest customers. This page walks through each policy and the settings that suit a customer-facing assistant.

## Content filters and the prompt attack filter

**Content filters** cover five categories: hate, insults, sexual, violence and misconduct. Each category gets a **strength** (none, low, medium or high), set **separately for prompts and for responses**. Higher strength blocks more, including borderline content.

Customers sometimes describe a problem in rough words, while you want the assistant's own answers to stay clean, so responses can be stricter than prompts. A sensible start for a help desk is medium on both sides, then tune with real traffic.

The **prompt attack filter** looks at user input for jailbreaks and prompt injection, such as "ignore your previous instructions". It applies to prompts only; its response strength stays at none.

## Safeguard tiers

| Tier | Languages | Notes |
|---|---|---|
| Classic | English, French and Spanish | No cross-Region processing |
| Standard | 60+ languages | Better detection; needs cross-Region inference |

If your customers write in Hindi, Japanese or German, Classic won't understand them well. Standard does, but it processes requests across Regions, so check that this fits your data-residency rules.

## Denied topics and word filters

A **denied topic** has a name, a plain definition and a few sample phrases. For Ridgeway Gear: *Investment advice: recommendations about stocks, funds, crypto or other investments.* Write the definition as a description of the topic, not as an instruction.

**Word filters** block exact words or phrases, for example a competitor's product codes, and a managed **profanity** list you can switch on.

## Sensitive information filters

These find personal data (PII) such as email addresses, phone numbers and card numbers. For each type you choose:

- **Block**: reject the whole prompt or response.
- **Mask** (anonymise): replace the value with a tag such as `{EMAIL}` and let the rest through.

You can add your own **regular expressions**, for example `RG-[0-9]{4}` for Ridgeway Gear order numbers. Masking usually suits a help desk: the answer still helps, without exposing the data.

## Contextual grounding checks

For RAG answers, **contextual grounding** scores two things:

- **Grounding**: is the answer supported by the source passages?
- **Relevance**: does it answer the user's question?

You set a **threshold** for each, from 0 to 1. Answers scoring below it are blocked. Grounding is what catches a confident answer that invents a return window the documents never mention. Start moderate (for example 0.7) and raise it once you see real scores.

## Messages, drafts and versions

Write a **blocked message** for inputs and another for outputs: polite, short, and with a next step ("I can help with orders, returns and products. For anything else, contact our team.").

You edit and test a **working draft** in the console. When it behaves, create a **numbered version**. Applications pin a version, so later edits can't change live behaviour by surprise.

## Worked example: `ridgeway-guard` in code

The console is the easiest way to build a guardrail. The same settings in Python:

```python
import boto3
bedrock = boto3.client("bedrock", region_name="us-east-1")

g = bedrock.create_guardrail(
    name="ridgeway-guard",
    blockedInputMessaging="I can help with orders, returns and products.",
    blockedOutputsMessaging="Sorry, I can't share that answer.",
    contentPolicyConfig={"filtersConfig": [
        {"type": "VIOLENCE", "inputStrength": "MEDIUM", "outputStrength": "MEDIUM"},
        {"type": "PROMPT_ATTACK", "inputStrength": "HIGH", "outputStrength": "NONE"}]},
    topicPolicyConfig={"topicsConfig": [{"name": "Investment advice", "type": "DENY",
        "definition": "Recommendations about stocks, funds, crypto or other investments.",
        "examples": ["Should I buy shares in an outdoor brand?"]}]},
    sensitiveInformationPolicyConfig={
        "piiEntitiesConfig": [{"type": "EMAIL", "action": "ANONYMIZE"},
                              {"type": "PHONE", "action": "ANONYMIZE"}],
        "regexesConfig": [{"name": "order-number", "pattern": "RG-[0-9]{4}", "action": "ANONYMIZE"}]},
    contextualGroundingPolicyConfig={"filtersConfig": [
        {"type": "GROUNDING", "threshold": 0.7}, {"type": "RELEVANCE", "threshold": 0.7}]},
)
v = bedrock.create_guardrail_version(guardrailIdentifier=g["guardrailId"])
print(g["guardrailId"], v["version"])
```

A real guardrail would list all five content categories; two are shown to keep it short.

## Tuning

Test both sides: prompts that **should** be blocked and prompts that **must not** be. The tent-pole question is a good "must pass" case. Keep a small test list (allowed questions, must-block questions, personal data and an injection attempt) and rerun it before every new version. Change one setting at a time, retest, and only then create a new version.

## Try it

1. In Amazon Bedrock > Guardrails (us-east-1), create a guardrail with medium content filters, the prompt attack filter, the investment-advice topic and email masking.
2. In the test panel, try an allowed question, an investment question, a message with an email address and "ignore your instructions".
3. Create version 1.
4. Clean up: delete the guardrail if you won't use it in the labs.

## Common mistakes

- Setting every filter to high and never testing the questions that must pass.
- Choosing the Classic tier for customers who write in other languages.
- Writing a denied-topic definition as a command ("Don't talk about stocks") instead of a description.
- Pointing applications at the working draft instead of a version.

## Key terms

- **Filter strength**: how aggressively a content category is blocked.
- **Prompt attack filter**: detects jailbreaks and prompt injection in user input.
- **Denied topic**: a subject the assistant must not discuss.
- **Mask (anonymise)**: replace sensitive data with a tag instead of blocking.
- **Contextual grounding**: scores answers for grounding and relevance against thresholds.
