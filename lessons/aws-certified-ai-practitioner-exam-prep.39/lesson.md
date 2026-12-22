# Grounding and hallucination detection: RAG, contextual grounding checks and confidence

## Why grounding matters

Imagine your help-desk assistant tells a user that password reset links last a full day. Your policy document says 15 minutes. Nobody wrote that answer. The model produced a fluent sentence that sounds right but has no source behind it. That is a hallucination.

You cannot remove hallucinations completely, but you can make them rare and catch most of the ones that remain. The main idea is **grounding**: every claim in an answer should trace back to a source you trust, such as a chunk from your own documents. A sentence with no source behind it is a sentence to doubt.

Grounding works best as several layers, each catching what the one before it missed:

1. Prompt and settings: low temperature and a clear "say you don't know" instruction.
2. Retrieval: RAG puts the right source text in front of the model, with citations.
3. A grounding check: compares the response with the source text.
4. Output validation: schemas, rules and a second check.
5. A confidence decision: confident answers go to the user, weak ones go to a person.

## Grounding with RAG and citations

Retrieval-augmented generation (RAG) retrieves the chunks of your documents that are relevant to the question and adds them to the prompt. The model then answers from that text instead of from what it memorised during training.

Amazon Bedrock Knowledge Bases returns **citations** with its answers. A citation links part of the answer to the chunk it came from. That gives you, and your users, a way to check each claim. It also gives your application a signal: a part of the answer with no citation is a candidate for removal or review.

## Contextual grounding checks in Amazon Bedrock Guardrails

Amazon Bedrock Guardrails includes a policy called **contextual grounding checks**. It looks at three things: the source text (the grounding source), the user's query and the model's response. It produces two scores.

| Score | Question it answers | Catches |
|---|---|---|
| Grounding | Is the response supported by the source, without new information added? | Made-up or added facts |
| Relevance | Does the response answer the question that was asked? | Off-topic or evasive answers |

You set a **threshold** for each score. If a response scores below a threshold, the guardrail blocks it and returns your blocked message instead. A higher threshold is stricter: it blocks more responses, including some good ones. Test with your own questions to find values that suit your application.

The check needs to know which text is the source and which is the question. When the guardrail runs with a knowledge base, Bedrock supplies these. When you call the guardrail directly (for example through the ApplyGuardrail API), you mark them yourself; check the current documentation for how your API does it and which use cases the check supports.

If you create the guardrail from the AWS CLI, the policy is one setting with two filters. The thresholds below are example values:

```bash
aws bedrock create-guardrail \
  --region us-east-1 \
  --name grounding-test \
  --blocked-input-messaging "Sorry, I can't help with that." \
  --blocked-outputs-messaging "I couldn't find that in our help-desk documents." \
  --contextual-grounding-policy-config \
  '{"filtersConfig":[{"type":"GROUNDING","threshold":0.75},{"type":"RELEVANCE","threshold":0.5}]}'
```

The command returns a small JSON object with the new guardrail's id, its ARN, its version (the working draft) and the time it was created.

## Output validation

Output validation checks the answer before anyone sees it or acts on it.

- **Schemas:** if you asked for JSON, validate it against a schema so a missing or wrong field is caught.
- **Rules:** verify facts you can check. If the answer quotes an order number or a price, compare it with your own systems.
- **A second check:** another model call reviews the answer against the sources, in the style of LLM-as-a-judge, or a rule-based check runs on it.

Validation matters most when an answer triggers an action, such as an agent calling a tool.

## Confidence scoring and hand-off

Confidence scoring combines the signals you already have: retrieval scores for the chunks, the grounding and relevance scores, and whether validation passed. Decide in advance what happens at each level. When confidence is low, hand the question to a person rather than sending a guess to the user. A human review step is slower, but for regulated or high-impact answers it is the safe default.

## Prompt settings: lower temperature and clear instructions

- **Lower temperature** makes answers more consistent and less inventive. It does not stop hallucinations on its own: a model can be consistently wrong.
- **Clear instructions** help: "Answer only from the documents provided. If the answer is not in them, say you don't know." Giving the model permission to say it doesn't know reduces made-up answers.

## Worked example

A user asks the help-desk assistant how to reset a password. The knowledge base retrieves two chunks:

- Chunk A: go to the self-service portal and choose Forgot password.
- Chunk B: reset links expire after 15 minutes.

The answer has three sentences. Sentence 1 cites chunk A. Sentence 2 cites chunk B. Sentence 3 says the help desk answers calls 24 hours a day. No chunk says that, so it has no citation.

A contextual grounding check gives this response a lower grounding score, and with a strict threshold the guardrail blocks the whole response. Your application can then try again with a firmer instruction, or use the citations to drop the unsupported sentence and send only what the sources support. If neither works, it hands off to a person.

## Try it

This uses Amazon Bedrock in us-east-1. Guardrail checks are charged per amount of text evaluated: check the current Bedrock pricing page. A few tests cost very little.

1. In the Amazon Bedrock console, open **Guardrails** and choose **Create guardrail**. Name: `grounding-test`. Enter a blocked message such as "I couldn't find that in our help-desk documents."
2. Skip the other policies. In the contextual grounding step, turn on the grounding check with threshold `0.75` and the relevance check with threshold `0.5`. Create the guardrail.
3. Test it. If you still have a knowledge base from an earlier lab, open it, choose **Test**, select your guardrail in the test configuration and ask a question your documents cannot answer. Otherwise use the guardrail's test panel and supply a short source text, a question and a response. Field names change over time; check the current documentation for testing contextual grounding.
4. Raise the grounding threshold and test again. Notice that more responses are blocked.
5. Clean up: delete the `grounding-test` guardrail (Guardrails > select it > Delete).

## Exam tips

- "Responses include facts not in the retrieved documents" points to a **contextual grounding check** in Amazon Bedrock Guardrails.
- Know the two scores: **grounding** (supported by the source) and **relevance** (answers the query). A response below either threshold is blocked.
- **RAG with citations** is the first grounding technique; it adds current, private knowledge without retraining.
- Lower temperature reduces randomness, but it is not a hallucination detector. Look for options that check the output.
- Low confidence or high impact points to **human review** before the answer is used.

## Key terms

- **Hallucination:** a fluent answer that is not supported by facts or sources.
- **Grounding:** tying each claim in an answer to a trusted source.
- **Citation:** a link from part of an answer to the source chunk it came from.
- **Contextual grounding check:** a Bedrock Guardrails policy that scores a response for grounding and relevance against the source and the query.
- **Threshold:** the minimum score a response needs to pass a check.
- **Output validation:** checking an answer's format and facts before it is used.
- **Confidence scoring:** combining signals to decide whether to trust an answer or hand it to a person.
