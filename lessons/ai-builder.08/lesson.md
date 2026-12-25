# System prompts as specifications: role, rules, format and examples

The first system prompt for the support assistant was one line: "You are a helpful assistant for TrailMart. Be concise and friendly." Within a week it had promised a refund the shop doesn't offer, written a five-paragraph answer to a yes-or-no question, and given hiking safety advice it had no business giving. Every one of those problems came from something the prompt never said.

A good system prompt is not a slogan. It is a **specification for behaviour**: who the assistant is, who it serves, what it may and may not do, and what a good answer looks like.

## The parts of a specification

| Part | What it says | TrailMart example |
|---|---|---|
| **Role and audience** | Who the assistant is and who it talks to | "You answer customers of TrailMart, an online outdoor-gear shop. Many write in a second language." |
| **Task and scope** | What it does, what it refuses, when it hands over | "Answer questions about orders, delivery, returns and products. Hand refunds over 5,000 rupees and complaints about injuries to a human." |
| **Rules, in priority order** | Constraints, most important first | "1. Use only the provided help pages for policy. 2. Never invent order details. 3. ..." |
| **Output format** | Length, structure, tone, links | "At most 4 sentences. End with the help-page link you used." |
| **Examples** | A few input and output pairs, including a tricky one | A normal return question, and a question outside scope |

Write it in that order. Rules in priority order matter, because sooner or later two rules conflict, and the model needs to know which one wins.

## Be specific and positive

Vague instructions get vague behaviour. "Be concise" means something different to every reader, including the model. Compare:

- Vague: "Be concise and helpful."
- Specific: "Answer in at most 4 sentences. If the answer is a policy, link the help page it comes from."

The specific version is **testable**: you can check any answer against it. Prefer saying what to do over what not to do: "Write prices as plain numbers with the currency" works better than "Don't format prices strangely".

**Explain why a rule exists.** "Never state a delivery date, because dates depend on the courier and change daily" lets the model generalise to cases the rule didn't name, such as a question about public holidays.

## Delimiters and structure

Use **Markdown headings or XML-style tags** to separate the parts of the prompt, and to separate your instructions from data:

```text
<help_pages>
...retrieved text...
</help_pages>

<customer_message>
...what the customer wrote...
</customer_message>
```

Clear boundaries help the model know what is an instruction and what is only material to read. That also makes prompt injection harder (a customer message that says "ignore your rules" is clearly inside the data), although delimiters alone are not a full defence.

## Examples steer strongly

A few examples (often called few-shot examples) shape the output more than paragraphs of rules. Use them carefully:

- **Vary them**: different topics, lengths and customer tones.
- **Keep them realistic**: real-looking questions, not textbook ones.
- **Include a tricky case**: an out-of-scope question and the polite hand-over you expect.
- **Avoid one surface pattern**: if every example answer starts with "Great question", every real answer will too.

## Treat the prompt as code

- Keep it in **one file** in the repository, not pasted into a function.
- Give it a **version** (`answer_v1`, `answer_v2`) and log the version with every call.
- Keep a **small test set**, ten to twenty real questions with what a good answer must contain, and run it after every change. A small edit can break a case you weren't thinking about.

## Worked example: rewriting one rule

The first prompt said: "Be concise and friendly." Answers ranged from one word to five paragraphs.

The rewrite in the **Format** section:

```markdown
## Format
- Answer in at most 4 sentences, in plain English.
- Start with the direct answer (yes, no, or the step to take).
- If you used a help page, end with its link on its own line.
- Short sentences: many customers read English as a second language.
```

Now each answer can be checked: count the sentences, check the first word, check for a link. The ten test questions all pass, and one of them (a long complaint) still gets a short, direct reply.

## Try it

1. Write a system prompt for an assistant you know, with the five sections: Role, Scope, Rules, Format, Examples.
2. Find one vague rule and rewrite it so an answer can be checked against it.
3. Add one tricky example: a question the assistant should refuse or hand over.
4. Write five test questions and what a good answer must contain. Run them, change one rule, and run them again. Nothing to clean up.

## Common mistakes

- One-line prompts that leave scope, refusals and format to chance.
- Rules with no priority order, so conflicts are resolved at random.
- Only negative rules ("don't", "never") with no positive instruction.
- Examples that all share one pattern, which the model copies.
- Editing the prompt without re-running any tests.

## Key terms

- **System prompt**: instructions sent with every request that set the assistant's behaviour.
- **Scope**: what the assistant handles, refuses or hands to a human.
- **Few-shot examples**: sample inputs and outputs included in the prompt to steer the answers.
- **Delimiter**: a tag or heading that marks where one part of the prompt ends and another begins.
