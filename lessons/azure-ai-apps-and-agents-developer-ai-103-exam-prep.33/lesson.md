# Customizing language model outputs for domain tasks: compliance summaries and domain extraction

The bike shop's compliance officer receives a 20-page supplier policy on e-bike battery safety. She needs a one-page summary: what the shop must do, by when, the exceptions, and anything the policy leaves unclear. A general model asked to "summarise this" gives a fluent paragraph that mixes obligations with background, cites nothing and quietly fills gaps. Domain tasks need the model's output shaped and checked for the domain. You have three levers, and you climb them in order: **prompting**, **grounding**, then **fine-tuning**.

## Step 1: prompting first

Most domain tasks are solved by a precise prompt. Give the model:

- a **domain role**: "You are a compliance analyst for a bicycle retailer";
- the **exact output template**: sections, required fields and word limits, ideally as a JSON schema with structured outputs;
- **definitions** of domain terms: what counts as an *obligation* (something the shop must do) versus a *recommendation* (something it should consider);
- one or two **examples** of a good summary.

A compliance summary template might be:

| Section | Rule |
|---|---|
| Obligations | one line each, with the clause it comes from, at most 25 words |
| Deadlines | date or period, with the clause |
| Exceptions | with the clause |
| Gaps | questions the policy doesn't answer |

If the deployment is a reasoning model, tune **reasoning effort** for harder documents rather than temperature.

## Step 2: grounding with retrieval

Policies and regulations are long, and they change. Instead of pasting the whole document, **index it by clause** (each chunk keeps its clause number) and retrieve the clauses relevant to each section. Tell the model to write only from the retrieved clauses and to **cite the clause** for every line. Grounding gives you two things prompting alone can't: the summary uses the current text, and every claim can be traced to its source.

## Step 3: fine-tuning, when prompts and grounding aren't enough

Fine-tuning trains a model on your examples so the behaviour is built in rather than requested each time. It is justified when:

- prompting and grounding still can't produce the **format or style** reliably, for example a house style that a long prompt only follows most of the time;
- you want a **small model to match a large one** on a narrow task, to cut cost and latency.

Microsoft Foundry supports **supervised fine-tuning**, where you supply example inputs and ideal outputs, and **distillation**, where a large model's good outputs become the training data for a smaller model. Fine-tuning needs a few hundred or more high-quality examples, costs training and hosting, and must be repeated when the base model changes. It doesn't teach the model new facts that change; that is grounding's job. Check the current documentation for which models can be fine-tuned and in which regions.

## Domain extraction

The same ladder applies to extraction. For a supplier policy you might extract:

- **custom fields**: `battery_standard`, `max_storage_temp_c`, `inspection_interval`;
- **enums** for fixed values: `obligation_type` of `must`, `should` or `may`;
- **validation rules** in code: temperatures are numbers within a plausible range, dates parse, every cited clause exists;
- **confidence thresholds**: a value with no evidence quote or a failed rule counts as low confidence and goes to a person. When a service returns a confidence score, such as Azure Language or Content Understanding, route anything below your threshold to review.

## What makes a compliance summary trustworthy

1. **No new facts**: nothing in the summary that isn't in the source.
2. **Every claim traceable**: each line cites the clause it relies on.
3. **Gaps flagged**: what the policy doesn't say is listed, not guessed.
4. **Human sign-off**: a named person approves the summary before anyone acts on it.

Check the first two in code before a person ever sees the draft:

```python
summary = json.loads(response.output_text)
clause_ids = {c["id"] for c in retrieved}

review = [o for o in summary["obligations"] if o["clause"] not in clause_ids]
review += summary["gaps"]

print(f"{len(review)} items for the compliance officer")
```

## Evaluate with domain experts

Ask the compliance officer to label twenty policies: the obligations she expects and the clauses they come from. Score each version of your prompt against them. Add **custom evaluators** in Foundry for domain rules, such as "every obligation cites a clause" (a code-based check) or "no obligation is softened into a recommendation" (a judge model with your rubric), alongside built-in ones such as groundedness. Re-run the set whenever the prompt, the retrieval or the model changes.

## Worked example

The battery policy is indexed by clause. The prompt asks for the template above. The draft lists six obligations, each with a clause such as 4.2, two deadlines, one exception, and a gap: "The policy does not say who pays for disposal of damaged batteries." The check finds one obligation citing clause 9.1, which wasn't retrieved, so it goes to review with the gap. The officer fixes one line and signs off. Prompting and grounding were enough; fine-tuning would only be worth trying if a hundred more summaries kept breaking the template.

## Try it

1. Take a policy you can share, such as a public returns policy, and split it into numbered clauses.
2. Ask your chat deployment for the summary template above as structured output, passing the clauses with their numbers.
3. Check in code that every cited clause exists, and list the gaps.
4. Nothing new was created in Azure; delete your files if you don't need them.

## Exam tips

- "Output must follow a fixed template" points first to **prompting with a schema**, not fine-tuning.
- "Summaries must cite the regulation they rely on" points to **grounding with retrieval**.
- "Prompts can't hold the style reliably" or "a small model must match a large one on one task" points to **fine-tuning** or **distillation**.
- Fine-tuning doesn't keep facts current; **grounding** does.
- Trustworthy compliance output: **no new facts, citations, flagged gaps, human sign-off**.

## Key terms

- **Grounding**: giving the model source text to write from, and requiring it to cite it.
- **Supervised fine-tuning**: training a model on example inputs and ideal outputs.
- **Distillation**: training a smaller model on a larger model's outputs.
- **Custom evaluator**: an evaluation you define for your own rules.
- **Gap**: a question the source document doesn't answer.
