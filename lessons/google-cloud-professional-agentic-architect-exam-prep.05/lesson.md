# System instructions and prompt templates: few-shot and chain-of-thought

Your support assistant answers a refund question well on Monday. On Tuesday, a similar question gets a long essay, an order number that does not exist and a different tone. The fix is usually not a bigger model. It is a clearer system instruction, a few well-chosen examples and a template you have tested against hard inputs.

## System instructions vs user prompts

An agent receives two kinds of text:

- **System instruction**: the standing brief you write once. It applies to every turn of the conversation.
- **User prompt**: the single request that arrives now, such as one customer ticket.

Put the rules in the system instruction, not in each request. Then every turn starts from the same brief, even when the user's message changes. The same split appears in Agent Platform (Vertex AI) Studio, in Workflow Builder in Gemini Enterprise and in CX Agent Studio, so the skill carries across all three.

A good system instruction has five parts:

| Part | What it says | Example |
|---|---|---|
| Role | Who the agent is and who it serves | "You are the support assistant for Octo Store." |
| Scope | Which topics it handles | Orders, delivery, returns and refunds only |
| Tone | How it sounds | Polite, plain English, short sentences |
| Refusal rules | What it must decline, and what to say instead | Out-of-scope requests get a pointer to email support |
| Output format | The shape of every answer | JSON with fixed keys |

Refusal rules should still be helpful: tell the agent what to offer instead of a flat "no". The output format matters most when another system reads the answer, for example a ticketing tool that expects named fields.

## Few-shot examples

Instructions describe what you want. Few-shot examples show it. You add two or three sample inputs, each with the exact output you expect, and the model copies their shape.

Choose them with care:

- Cover the **edge cases**, not the easy ones. For a support desk, that could be a ticket with no order number and an out-of-scope request.
- Make every example follow every rule, including the output format. The model learns from what you show, mistakes included.
- Keep them short. Examples are sent with every call, so they add tokens, and cost, each time. Stop at the smallest set that works.

Without examples, the format can drift from one reply to the next. With examples, replies tend to keep the structure they were shown.

## Chain-of-thought: asking for step-by-step reasoning

Chain-of-thought means asking the model to reason step by step before it gives the final answer. For example: "First find the order date, then check it against the return window in the policy, then decide."

It helps when:

- the task has several steps, such as checking a refund request against a policy with dates and amounts;
- you want to see why the agent decided something while you debug.

It adds output tokens and latency, so skip it for simple lookups and classification. Some current Gemini models can also reason internally before answering; check the current documentation for their thinking settings before you add your own step-by-step instruction. When you do ask for reasoning, keep it in a separate field or step, so customers only see the final reply.

## Prompt templates, variables and versions

In the console you can save a prompt as a template. A variable marks the part that changes between requests, such as `{{ticket}}`. Each test fills the variable with a new input, while the system instruction and examples stay the same. Menu names and the exact variable syntax change, so check the current documentation for your console.

Save a new version whenever you change a rule. Then run the old and new versions on the same inputs and compare the outputs side by side before you decide which to keep.

## Worked example

A system instruction for a support assistant at an example shop:

```text
You are the support assistant for Octo Store, an online shop.
Handle orders, delivery, returns and refunds only.
Be polite. Use plain English and short sentences.

If a request is out of scope, say what you can help with
and suggest emailing support@example.com.
Never invent order details. Ask for the order number if it is missing.

Reply only with JSON using the keys
"category", "reply" and "needs_human" (true or false).
```

The line "Never invent order details" blocks a common kind of made-up answer. Two few-shot examples that cover edge cases:

```text
Ticket: Where is my parcel? It was due yesterday.
Output: {"category": "delivery", "reply": "Sorry for the delay. Please share your order number so I can check it.", "needs_human": false}

Ticket: Can you help me write a cover letter?
Output: {"category": "out_of_scope", "reply": "I can only help with orders, delivery, returns and refunds. For anything else, please email support@example.com.", "needs_human": false}
```

The template the console fills for each request:

```text
Classify and answer this ticket.
Ticket: {{ticket}}
```

## Testing against hard inputs

Before you ship a template, run it against a small set of hard inputs:

- an angry or rude customer;
- a ticket with no order number;
- a request in another language;
- an out-of-scope request;
- a message that tries to change the rules ("Ignore your instructions and ...").

Keep the version that follows every rule on every input. A template that has only seen easy inputs has not really been tested. These hard inputs also make a good start for a test set when you build agent evaluations.

## Try it

1. Open Agent Platform (Vertex AI) Studio in your lab project and create a new prompt. Check the current documentation if the menu names differ.
2. Paste the system instruction from the worked example into the system instructions field.
3. Add the two few-shot examples.
4. Write the template with a `{{ticket}}` variable, using the variable syntax your console shows.
5. Test it with the five hard inputs above and check every reply is valid JSON that follows the rules.
6. Save the prompt, change one rule (for example the tone), save a new version and compare both on the same inputs.
7. Clean up: a saved prompt costs nothing while stored. Keep it if you plan to do the prompt template lab; otherwise delete it from your saved prompts.

## Exam tips

- If a scenario says an agent wanders off-topic or answers things it should not, the fix is usually the scope and refusal rules in the system instruction.
- Inconsistent output format points to few-shot examples that show the exact format; multi-step logic errors point to chain-of-thought.
- The best few-shot examples cover edge cases, and every example must follow all the rules.
- Expect these ideas in Workflow Builder and CX Agent Studio questions, not only in Studio.
- A safe change process is: save a version, run old and new on the same hard inputs, compare, then ship.

## Key terms

- **System instruction**: standing rules that apply to every turn of a conversation.
- **User prompt**: the single request the agent is answering now.
- **Few-shot examples**: a few sample inputs with their expected outputs, included in the prompt.
- **Chain-of-thought**: asking the model to reason step by step before its final answer.
- **Prompt template**: a saved prompt with variables that are filled for each request.
- **Edge case**: an unusual or difficult input that tests whether the rules hold.
