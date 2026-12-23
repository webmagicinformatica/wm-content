# System prompts and user prompts that work

An online electronics shop adds a chat assistant. On day one a customer asks about a laptop's battery, and the assistant writes six paragraphs, invents a warranty period and then offers a recipe when someone asks about dinner. The model is fine. The prompts are not. Every request to a generative AI model carries two kinds of prompt, and getting both right is the cheapest way to improve an app.

## Two kinds of prompt

| | System prompt (instructions) | User prompt (input) |
|---|---|---|
| Who writes it | The app's developer | The person using the app, or the app on their behalf |
| How often it changes | Rarely; it is sent with every turn | Every turn |
| What it holds | Role, scope, tone, format, safety rules, what to refuse | The task or question for this turn, plus any data for it |

The **system prompt** is called **instructions** in the Foundry playground and in the Responses API (`instructions=`). It shapes every answer. The **user prompt** is the **input**: what you want done right now.

## What goes in a system prompt

A good system prompt answers five questions:

1. **Role**: who is the assistant? "You are the support assistant for an online electronics shop."
2. **Scope**: what does it cover, and what does it refuse? "Only answer questions about our products, orders and returns. Politely decline anything else."
3. **Tone and audience**: "Write in plain, friendly English for customers who are not technical."
4. **Format**: "Answer in at most three sentences. Use a bulleted list for steps."
5. **Safety and honesty**: "Don't invent prices, dates or policies. If you are not sure, say so and offer to connect the customer with a person."

## Writing user prompts that work

Most weak prompts are vague. Make them specific:

- **Audience and purpose**: who is the answer for, and what will they do with it?
- **Length and format**: "a three-row table", "five bullets", "valid JSON with the keys name and price".
- **Examples of good output** (few-shot prompting): show one to three examples of the input and the answer you want. The model copies the pattern. With no examples it is called zero-shot.
- **Steps**: break a complex task into numbered steps, and ask for an output you can check.

## Context and grounding

The model does not know your shop's policies. Put the facts it needs into the prompt and tell it to use only them:

> Answer only from the policy text below. If the answer is not in the text, say "I don't know".

This is called **grounding**. It reduces made-up answers. When the facts are large or change often, an app retrieves them automatically, which is retrieval-augmented generation (RAG).

## Improving a weak prompt

Weak user prompt: "Tell me about the X200 laptop."

1. **Add the task and audience**: "Explain the X200 laptop's battery life to a student choosing a laptop for lectures."
2. **Add the format**: "...in three bullet points: hours of use, charging time, and one tip to make it last."
3. **Add grounding**: paste the product sheet and add "Use only the product sheet below."

Each pass makes the answer shorter, more useful and easier to check.

## Few-shot example

```text
Classify each review as Positive, Negative or Mixed.

Review: "Fast delivery and the screen is lovely."
Label: Positive

Review: "Great sound, but the battery died in a week."
Label: Mixed

Review: "The keyboard stopped working after two days."
Label:
```

The two examples set the labels and the format, so the model answers with one word.

## Limits

- A system prompt helps, but it is not a security boundary. People can try to talk a model out of its rules, so **guardrails**, testing and human review still matter.
- Longer prompts cost more, because every input token is billed on every call.
- Iterate in the **playground**: change one thing at a time, test with in-scope, out-of-scope and tricky inputs, then copy the working instructions into your code.

## Try it

1. In the Foundry portal (ai.azure.com), open the playground for a chat model you have deployed.
2. With no instructions, ask "Tell me about laptops" and note the answer.
3. Add the five-part system prompt above, select **Apply** or save the instructions if the playground asks, and ask the same question again, then something off-topic.
4. Try the few-shot review classifier as the user prompt.
5. Clean up: nothing was created. Clear the instructions or start a new chat.

## Exam tips

- Role, scope, tone, format and refusal rules belong in the **system prompt**; the task for one turn belongs in the **user prompt**.
- "Show the model examples of the output you want" describes **few-shot** prompting.
- "Answer only from the supplied text" is **grounding**, which reduces hallucinations.
- A system prompt reduces risk but does not replace **guardrails**.

## Key terms

- **System prompt (instructions)**: text sent with every request that sets the model's role, scope, tone, format and rules.
- **User prompt (input)**: the task or question for one turn.
- **Few-shot prompting**: including a few examples of inputs and desired outputs in the prompt.
- **Zero-shot prompting**: asking for a task with no examples.
- **Grounding**: giving the model the facts to answer from, and telling it to use only those.
