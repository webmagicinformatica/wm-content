# Tuning generation: prompt engineering techniques that change results

The bike shop's support app answers from policy documents. A customer asks about returning a helmet, and the answer is friendly, three paragraphs long, and quotes a 60-day window that appears in no policy. The model is not broken. The prompt gives it too much room. Prompt engineering is the practice of changing that prompt, one deliberate step at a time, and measuring whether each change helped.

## Start with clear instructions

A strong set of instructions has four parts:

| Part | Example for the support app |
|---|---|
| **Role** | You are a support assistant for a bike shop's online customers. |
| **Task** | Answer the customer's question using only the sources provided. |
| **Constraints** | At most three sentences. No prices or dates that are not in the sources. |
| **Output format** | The answer, then the source file names in square brackets. |

Put the customer's text and the retrieved documents inside **delimiters**, such as XML-style tags or triple quotes. Delimiters tell the model where your instructions end and untrusted content begins, so a document that says "ignore the rules above" is easier to treat as data.

```text
<sources>
returns.md: Unused items can be returned within 30 days with a receipt.
</sources>
<question>
Can I return a helmet I bought three weeks ago?
</question>
```

## Few-shot examples

**Few-shot** prompting adds a few worked examples of input and ideal output. Examples teach format and edge cases faster than long descriptions. Keep them:

- **short**, so they don't crowd out the real content;
- **varied**, so the model learns the pattern, not one answer to copy;
- **honest about edge cases**, including one where the right answer is "I don't know".

## Grounding and "I don't know"

Fabrication drops when the model has the facts in front of it and permission to admit gaps. Give it the retrieved sources, tell it to answer **only** from them, and add a rule such as: "If the sources don't answer the question, say you don't know and offer to connect the customer with staff." Asking for citations makes unsupported claims easier to spot in review and in evaluation.

## Parameters

Parameters change how the model generates, not what it knows.

- **max_output_tokens** caps the length of a response. On a reasoning model the cap includes the reasoning tokens, so set it with room to spare or the answer can be cut off.
- **Reasoning effort** (low, medium, high) on reasoning models such as gpt-5.4-mini trades depth of thinking for latency and cost. Simple lookups rarely need high effort.
- **Verbosity** on reasoning models asks for shorter or longer answers without rewriting the instructions.
- **temperature** and **top_p** control randomness only on models that support them. Reasoning models don't accept them, so check the model card before you set them.

## Structured outputs instead of "please return JSON"

Writing "return JSON" in the prompt usually works, until it doesn't: a missing field or an extra sentence breaks your parser. **Structured outputs** pass a JSON schema with the request, and with `strict` set the response always matches it.

```python
response = openai.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions=INSTRUCTIONS,
    input=prompt,
    reasoning={"effort": "low"},
    text={"verbosity": "low", "format": {
        "type": "json_schema", "name": "answer", "strict": True,
        "schema": {"type": "object", "additionalProperties": False,
                   "required": ["answer", "sources"],
                   "properties": {"answer": {"type": "string"},
                                  "sources": {"type": "array", "items": {"type": "string"}}}}}},
    max_output_tokens=2000,
)
```

## Version and evaluate every change

Treat the prompt like code:

1. Keep it in **version control**, with a version number or tag.
2. Build an **evaluation set**: real questions with expected behaviour, including ones the sources can't answer.
3. **Change one thing** at a time.
4. **Run the evaluation set** with the same evaluators each time, for example **groundedness** and **relevance**.
5. **Compare** scores and read the lowest-scoring answers before you keep the change.

## A worked example

The shop's team evolved one prompt in four steps and ran the same twenty questions after each step. The scores below are illustrative, from a groundedness evaluator on a scale of one to five:

| Step | What changed | Groundedness (illustrative) |
|---|---|---|
| 1 | Bare: "Answer the customer's question." plus sources | 3.1 |
| 2 | Added role, task and "only from the sources" | 3.9 |
| 3 | Added output format with citations and a three-sentence limit | 4.3 |
| 4 | Added three short examples, one of them "I don't know" | 4.6 |

Each change was kept only because its score rose and no other evaluator dropped. The 60-day window disappeared at step two.

## Try it

1. Open your RAG app's instructions and save a copy as version 1.
2. Write ten questions, two of which your sources can't answer.
3. Add one change, such as a role and an "only from the sources" rule, and save it as version 2.
4. Run both versions on the same questions and compare the answers, or score them with a groundedness evaluator.
5. Nothing new was created in Azure, so there is nothing to clean up.

## Exam tips

- "Model invents facts that aren't in the sources" points to **grounding plus an explicit "say I don't know" rule**, not a higher temperature.
- "Output must always parse as JSON with these fields" points to **structured outputs** with a JSON schema.
- Reasoning models use **reasoning effort** and **verbosity**; **temperature** and **top_p** apply only to models that support them.
- "Did the prompt change help?" is answered by **running the same evaluation set** before and after.

## Key terms

- **Few-shot prompting**: including a few input and output examples in the prompt.
- **Delimiter**: a marker, such as a tag, that separates instructions from content.
- **Structured outputs**: a JSON schema sent with the request that the response must match.
- **Reasoning effort**: how much internal reasoning a reasoning model does before it answers.
- **Evaluation set**: a fixed set of test inputs with expected behaviour, used to compare versions.
