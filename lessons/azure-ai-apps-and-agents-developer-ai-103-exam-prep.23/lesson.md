# Reflection, chain-of-thought evaluation and self-critique loops

The bike shop's assistant writes a warranty answer that cites the right policy file, then adds a sentence about free servicing that the file never mentions. A person reading it for ten seconds would catch the extra sentence. A second pass by a model, given the same sources and a clear checklist, can catch it too. That second pass is **reflection**, and when you run it in a loop it becomes a **self-critique loop**.

## Reflection: draft, critique, revise

Reflection has three steps:

1. **Draft**: the model answers as usual.
2. **Critique**: a model checks the draft against a **checklist** or the **sources** and lists specific issues.
3. **Revise**: the model rewrites the draft to fix those issues.

Then you critique again. Without a limit, a loop can run for a long time and cost a lot, so **stop after a fixed number of rounds** (one or two is common) or as soon as the critique passes.

## The evaluator-optimizer pattern

A common design splits the work between two roles:

- the **optimizer** (generator) drafts and revises;
- the **evaluator** (critic) scores the draft and gives feedback.

The evaluator can be a different model, or the same model with a separate judge prompt. A different model, or at least a different prompt with different instructions, reduces the chance that the critic simply agrees with its own earlier reasoning.

## Guard against self-agreement

A critic asked "is this answer good?" tends to say yes. Make it hard to agree by default:

- give it **explicit criteria**: "every claim is supported by a source", "each claim cites its file", "at most three sentences";
- give it the **evidence**: the same sources the generator used, or the tool results;
- ask for **structured output**: pass or fail, plus a list of issues, so your code can decide what happens next;
- ask it to **quote** the unsupported sentence, so the reviser knows exactly what to change.

## A worked example

```python
import json, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                         credential=DefaultAzureCredential()).get_openai_client()
MODEL = os.environ["MODEL_DEPLOYMENT"]
CHECKLIST = ("1. Every claim is supported by the sources. 2. Each claim cites its source file. "
             "3. At most three sentences. 4. If the sources don't answer, it says so.")
REVIEW = {"type": "json_schema", "name": "review", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["passed", "issues"],
    "properties": {"passed": {"type": "boolean"},
                   "issues": {"type": "array", "items": {"type": "string"}}}}}

def ask(instructions, text, **kwargs):
    return openai.responses.create(model=MODEL, instructions=instructions,
                                   input=text, **kwargs).output_text

def answer_with_review(question, sources, max_rounds=2):
    context = f"<sources>{sources}</sources>\n<question>{question}</question>"
    draft = ask("Answer only from the sources. Cite source file names.", context)
    for _ in range(max_rounds):
        review = json.loads(ask("You are a strict reviewer. Check the draft against: " + CHECKLIST
                                + " Quote any unsupported sentence.",
                                f"{context}\n<draft>{draft}</draft>", text={"format": REVIEW}))
        if review["passed"]:
            break
        draft = ask("Revise the draft to fix every issue. Use only the sources.",
                    f"{context}\n<draft>{draft}</draft>\n<issues>{review['issues']}</issues>")
    return draft
```

On the warranty question, the first critique fails the draft on check 1 and quotes the servicing sentence. The revision removes it. The second critique passes, and the loop stops. If it had still failed after two rounds, the app would return the best draft with a flag for review, not loop again.

## Reasoning models and chain of thought

**Chain of thought** means the intermediate reasoning steps a model takes before its answer. Reasoning models, such as gpt-5.4-mini, already think internally before they answer. You don't see that raw reasoning: you can ask for a **reasoning summary**, and you control how much thinking happens with **reasoning effort**. Higher effort can help on multi-step problems but costs more tokens and time, so measure before you raise it. If your users or reviewers need an explanation, ask for a **short rationale** as a field in the output, for example "rationale: one sentence on which source decided the answer".

## Chain-of-thought evaluation

A correct final answer can hide a bad process: a lucky guess, a wrong calculation that happened to cancel out, or a tool called with the wrong arguments. **Chain-of-thought evaluation** checks the steps, not just the result:

- **tool calls**: was the right tool called, with the right arguments? The **tool call accuracy** evaluator scores this.
- **instructions**: did the agent follow its rules and stay in scope? The **task adherence** evaluator scores this.
- **intermediate results**: is each calculation right, and does each citation support its claim?

Traces give you the steps to inspect: each model call, tool call and result appears as a span. When a score drops, read the steps: one wrong tool argument often explains a whole group of failed answers.

## Costs

Every round adds at least two model calls, so tokens and latency grow quickly. Use loops where an error is expensive, such as refund decisions, compliance summaries or medical-adjacent wording, and skip them for low-risk chat. Measure with your evaluation set whether the loop actually improves scores enough to justify its cost.

## Try it

1. Copy the example into a file such as `review.py` in your project's virtual environment.
2. Call `answer_with_review` with a short source text and a question the source only partly answers.
3. Print each review to see which checks fail and how the revision changes.
4. Set `max_rounds=0` and compare the unreviewed answer.
5. Nothing was created in Azure beyond model calls, so there is nothing to clean up.

## Exam tips

- "Improve output by having a model check and revise its own draft" points to **reflection** or a **self-critique loop**.
- "One model drafts, another scores and gives feedback" is the **evaluator-optimizer** pattern.
- Reasoning models give a **reasoning summary**, not their raw chain of thought; ask for a **short rationale** in the output when you need one.
- "Check that the agent called the right tools with the right arguments" points to **tool call accuracy**; "followed its instructions" points to **task adherence**.
- Loops need a **stop condition**: a maximum number of rounds or a passing critique.

## Key terms

- **Reflection**: generating, critiquing and revising an answer.
- **Evaluator-optimizer**: a pattern where one role drafts and another scores and gives feedback.
- **Chain of thought**: the intermediate reasoning steps before an answer.
- **Reasoning summary**: a summary of a reasoning model's internal reasoning.
- **Self-agreement**: a critic accepting a draft because it shares the generator's reasoning.
