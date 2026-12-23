# Automated Reasoning checks: verifying answers against your policies

A customer asks the Ridgeway Gear assistant: "I bought boots 40 days ago and wore them twice. Can I get a refund?" The assistant answers "Yes, within 60 days." It sounds confident and friendly, and it is wrong: the policy says 30 days for unworn items. Content filters don't catch this, because nothing in the answer is harmful. Grounding checks may not catch it either. **Automated Reasoning checks** are built for exactly this: checking an answer against the rules in your policy.

## What Automated Reasoning checks do

Automated Reasoning checks are a policy in Amazon Bedrock Guardrails. They:

1. turn a policy document (a returns policy, an HR policy, an eligibility guide) into **formal logic rules** with named **variables**, such as `days_since_purchase`, `item_worn` and `refund_allowed`;
2. take a question and an answer, and translate the answer's claims into the same variables;
3. check the claims against the rules and return a finding such as **valid**, **invalid**, **satisfiable** (true only under assumptions the answer didn't state) or **translation ambiguous** (the claims could be read more than one way).

They work in **detect mode**: they return findings and feedback, and your application decides what to do. They don't block content on their own.

They also return **explanations** and **suggested corrections**: which rule an invalid answer breaks, and what would make it valid. Grounding checks ask whether an answer is supported by some text; Automated Reasoning asks the sharper question of whether it follows from the rules. So your application can fix the answer, ask a clarifying question, or hand over to a person, instead of guessing.

"Formal logic" means the check is mathematical, not another model's opinion. If the rules say 30 days and the answer says 60, the answer is invalid every time.

## Where they fit

Use them in **rule-heavy domains where wrong answers are costly**:

- refunds and returns,
- eligibility (warranty, discounts, benefits),
- compliance rules,
- HR policies such as leave entitlement.

They add little for open-ended chat, product descriptions or creative writing, where there are no hard rules to check.

## The workflow

1. **Upload the policy document** in Amazon Bedrock > Guardrails > Automated Reasoning.
2. **Review and refine** the extracted rules and variables. The extraction is a starting point: rename unclear variables, fix rules that misread the text, and add short descriptions, because the translation of answers depends on them. Policy refinement workflows, added in June 2026, help with this step.
3. **Test** with sample question-and-answer pairs, including answers you know are wrong, and check the results.
4. **Add the policy to a guardrail**, version it, and call the guardrail as usual.

## Limits

Know these before you design around the feature:

| Limit | What it means |
|---|---|
| English (US) only | Policies and answers must be in US English |
| No streaming APIs | Use non-streaming calls when you need the check |
| Selected Regions | Check the documentation for where it is offered |
| Not a prompt-injection defence | It checks answers against rules; it doesn't stop attacks |

So use Automated Reasoning checks **alongside** content filters, the prompt attack filter and contextual grounding checks, not instead of them.

## Worked example: the boots refund

The Ridgeway Gear returns policy says: unworn items can be refunded within 30 days of purchase; worn items only if faulty.

Extracted rules, in plain words:

1. If `days_since_purchase` is at most 30 and `item_worn` is false, then `refund_allowed` is true.
2. If `item_worn` is true and `item_faulty` is false, then `refund_allowed` is false.
3. If `days_since_purchase` is more than 30 and `item_faulty` is false, then `refund_allowed` is false.

Two answers to "boots bought 40 days ago, worn twice, not faulty":

- "No, worn items can only be returned if they're faulty." **Valid**: it matches rules 2 and 3.
- "Yes, within 60 days." **Invalid**: it breaks rules 2 and 3, and the check says so.

If the customer hadn't said whether the boots were faulty, a "No" answer would be satisfiable rather than valid: it holds only if the boots aren't faulty, an assumption nobody stated. The right move is to ask.

## Try it

1. In the Amazon Bedrock console, open Guardrails and find Automated Reasoning (if it is offered in your Region).
2. Write a five-line returns policy in plain English and upload it as a test policy.
3. Read the extracted variables and rules, and fix one that is unclear.
4. Test one correct and one wrong answer.
5. Clean up: delete the test policy.

## Common mistakes

- Trusting the extracted rules without reviewing them.
- Expecting the check to work on streamed responses or non-English text.
- Treating it as protection against prompt injection.
- Using it where there are no firm rules to check.

## Key terms

- **Automated Reasoning checks**: a guardrail policy that verifies answers against formal rules from your documents.
- **Variable**: a named fact in a rule, such as `days_since_purchase`.
- **Valid / invalid / satisfiable**: whether an answer's claims follow from the rules, break them, or hold only under unstated assumptions.
- **Suggested correction**: what would make an invalid answer valid.
