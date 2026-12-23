# Reducing hallucinations: grounding, contextual grounding checks, Automated Reasoning and structured output

An HR assistant tells an employee they get 30 days of parental leave. The policy says 20. The answer sounded confident, used the right vocabulary, and even cited the policy document, but the number came from nowhere. A **hallucination** is an answer that is fluent but not supported by facts. You can't remove them entirely, but you can make them rare, detect them, and stop them reaching users. The tools are grounding, grounding checks, Automated Reasoning, confidence scoring, structured output and an honest "I don't know".

## Ground answers in your sources

- Use **retrieval augmented generation (RAG)**: a knowledge base retrieves the relevant passages and the model answers from them.
- Instruct the model to answer **only** from the provided passages, and to say when they don't contain the answer.
- **Require citations**. `RetrieveAndGenerate` in Amazon Bedrock Knowledge Bases returns citations that link parts of the answer to source chunks, so users and your code can check them.

Grounding lowers the risk. It does not prove an answer is right, which is why you also check.

## Contextual grounding checks

A **contextual grounding check** is an Amazon Bedrock Guardrails policy that scores a response against a source and a query:

| Score | Question it answers |
|---|---|
| **Grounding** | Is the response supported by the source text? |
| **Relevance** | Does the response actually answer the user's query? |

Each score is between 0 and 1. You set a **threshold** for each: a response that scores below it is blocked. A higher threshold blocks more, including some correct answers, so tune it on real examples. The check needs three pieces of text, marked with qualifiers: the **grounding source**, the **query**, and the content to check.

```python
result = client.apply_guardrail(
    guardrailIdentifier="<guardrail-id>", guardrailVersion="1", source="OUTPUT",
    content=[
        {"text": {"text": policy_text, "qualifiers": ["grounding_source"]}},
        {"text": {"text": question, "qualifiers": ["query"]}},
        {"text": {"text": answer, "qualifiers": ["guard_content"]}},
    ],
)
for f in result["assessments"][0]["contextualGroundingPolicy"]["filters"]:
    print(f["type"], f["score"], f["threshold"], f["action"])
```

If the 30-day answer is checked against the policy that says 20 days, the grounding score is low and the action is BLOCKED.

## Automated Reasoning checks

**Automated Reasoning checks** in Amazon Bedrock Guardrails use **formal logic**, not another model's opinion. You upload a document, such as the HR policy, and Bedrock builds an **Automated Reasoning policy**: variables (such as `tenure_months`, `leave_days`) and rules between them. You review and test the policy.

At run time, claims in an answer are translated into that logic and checked mathematically. The result is a **finding**: for example, valid (the claim follows from the rules), invalid (it contradicts them), or satisfiable (it could be true under some conditions), with the rules involved and suggestions. Your application decides what to do with each finding. Use it where answers must follow written rules exactly: eligibility, pricing rules, compliance policies. Check the current documentation for the full list of finding types.

## Confidence scoring and semantic similarity

You can add your own check: embed each sentence of the answer and the retrieved passages with an embeddings model, and compute **semantic similarity**. Sentences with no close passage are flagged as unsupported. Combine that with the grounding score into a confidence value, and route low-confidence answers to a fallback or a person.

## Structured output and deterministic paths

- **Structured outputs** with a **JSON Schema** make the model return exactly the fields you expect, with types you can validate. This removes invented fields and formats, though not wrong values.
- For exact data, don't ask a model to remember numbers. Use a **deterministic path**: text-to-SQL against a database (for example Knowledge Bases with Amazon Redshift structured data), or a tool call that returns the real value.

## Saying "I don't know"

An honest refusal is better than a confident guess. Tell the model what to say when the sources don't cover the question, return that message when grounding checks block, and offer a next step: a link to the policy or a human contact. Measure how often it happens. Many "don't know" answers point to gaps in the knowledge base.

## Try it

1. Create a guardrail in the Amazon Bedrock console (us-east-1) with only a **contextual grounding check**, grounding threshold 0.7 and relevance threshold 0.7. Create version 1.
2. Run the Python above in AWS CloudShell with a short policy text, a question, and a wrong answer. Then try a correct answer.
3. Compare the scores and actions.
4. Clean up: delete the guardrail.

## Exam tips

- "Answers must be supported by retrieved documents" points to a **contextual grounding check** (grounding score), and "answers must address the question" to the **relevance** score.
- "Validate claims against written rules with mathematical certainty" points to **Automated Reasoning checks**.
- "Exact figures from a database" points to a deterministic path such as **text-to-SQL** or a tool, not a bigger model.
- "Consistent, parseable fields" points to **structured outputs with JSON Schema**.
- Raising a threshold blocks more hallucinations and more correct answers. Tune it.

## Key terms

- **Hallucination**: a fluent answer not supported by facts.
- **Grounding score**: how well a response is supported by the source.
- **Relevance score**: how well a response answers the query.
- **Automated Reasoning policy**: rules and variables built from your documents for logical checks.
- **Semantic similarity**: closeness of meaning between two texts, measured with embeddings.
