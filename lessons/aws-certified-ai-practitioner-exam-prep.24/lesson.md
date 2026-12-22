# Prompt constructs: instructions, context, examples, output format and negative prompts

You ask a model to summarise a support ticket for an engineer. It replies with three friendly paragraphs, a greeting and a guess about how the customer feels. You wanted two lines. The model did what it was asked. The prompt simply didn't say enough.

A prompt built from clear parts gives you answers that are more useful and more consistent. When an answer is wrong, the parts also tell you where to look.

## The parts of a prompt

Most good prompts are built from four parts, often called prompt constructs.

| Part | What it does | Example |
|---|---|---|
| Instruction | The task, written as a clear request | "Summarise the ticket below for the on-call engineer." |
| Context | Background that shapes the answer: the model's role, the audience, rules, examples | "You are an IT help-desk assistant. Be brief and factual." |
| Input data | The text, table or question the model should work on | The ticket itself |
| Output indicator | The shape of the answer you want | "Two bullet points: problem, then likely cause." |

**Examples** belong in the context. One or a few examples of good answers show the pattern and the format better than a description does. How many examples to give is the subject of zero-shot, one-shot and few-shot prompting.

Not every prompt needs all four parts. A simple question may need only an instruction. But when an answer comes back wrong, checking which part is missing is often the quickest fix.

Label the input data clearly (for example `Ticket:`), so the model doesn't mistake it for an instruction. Keeping data and instructions apart also matters for security, as you'll see when we look at prompt injection.

## System prompts and user prompts

The parts of a prompt can live in two places.

- A **system prompt** sets standing rules for the whole conversation: the role, the tone and what the model must never do. In an application, the developer usually writes it once.
- A **user prompt** is the message for this turn: the specific question or the input data. It changes with every message, and in an application the end user usually writes it.

In the Amazon Bedrock chat playground, models that support system prompts show a separate box for them. Check the current Amazon Bedrock documentation for which models support it.

## Negative prompts

A **negative prompt** says what to leave out.

- **Text models:** you write the negative as an instruction, such as "Do not include greetings." It works best when you pair it with what to do instead: "No greetings. Start with the problem." A negative on its own leaves the model to guess what you want in its place.
- **Image models:** many image generation models accept a separate negative prompt field. You describe the image you want in the main prompt, and list what to keep out in the negative prompt. For example, the main prompt "a quiet beach at sunrise" with the negative prompt "people, text" gives a beach scene without people or text. Field names differ between models, so check each model's documentation.

## Specificity and concision

- **Be specific.** Name the audience, the length and the format instead of hoping the model guesses. "Summarise this" leaves every choice to the model.
- **Be concise.** Words that don't help the task can distract the model, and every token you send adds to cost and latency.

These two work together: say exactly what you want, briefly.

## Best practices

- **Experiment.** Try a few wordings and compare the answers on the same input.
- **Iterate one change at a time**, so you know which change helped. Keep the version that works best.
- **Give the model room to say "I don't know".** When a prompt allows that answer, for example with a fixed phrase such as "Cause unknown", the model is less likely to invent one.
- **Remember the limits.** Prompts guide behaviour, but they are not a safety control on their own. Applications add guardrails, such as Amazon Bedrock Guardrails, on top of a good prompt.

## Worked example

Here is the help-desk prompt from the opening, rebuilt from its parts. The first block is the system prompt; the rest is the user prompt.

```text
System: You are an IT help-desk assistant.
Be brief and factual.

Instruction: Summarise the ticket below
for the on-call engineer.

Ticket: User cannot connect to the VPN since
this morning. Error: authentication failed.
The laptop was replaced yesterday.

Format: Two bullet points, problem then cause.
Do not include greetings.
If the cause is unclear, write: Cause unknown.
```

- The **system prompt** gives the context: role and tone.
- The **instruction** names the task and the audience.
- The **input data** is labelled `Ticket:`.
- The **output indicator** asks for two bullet points, includes a negative instruction, and gives a safe fallback answer.

## Try it

This uses the Amazon Bedrock playground in your own AWS account, in us-east-1. It sends a few prompts to a small model, so the cost is a tiny number of tokens; check the current Amazon Bedrock pricing page.

1. Open the Amazon Bedrock console, go to the chat playground and select Amazon Nova Micro. If the console asks you to request access to the model, do it once.
2. Send a weak prompt: `Summarise this: User cannot connect to the VPN since this morning. Error: authentication failed. The laptop was replaced yesterday.` Note the length and format of the answer.
3. If the playground shows a system prompt box, paste the system lines from the worked example there. Otherwise, put them at the top of your message.
4. Send the rest of the worked example as your message and compare the two answers.
5. Delete the `Format:` lines and send again. Notice how the shape of the answer changes when the output indicator is missing.
6. Clean up: nothing to clean up. Playground chats create no resources.

## Exam tips

- Know the four constructs: instruction, context, input data and output indicator. A scenario may describe a vague prompt and ask what would improve it.
- A negative prompt tells the model what to avoid. For image models it is often a separate field.
- Specific, concise prompts improve response quality. Vague prompts get generic answers.
- The system prompt sets standing rules for a conversation; the user prompt carries each turn's request.
- Prompting is not a security control on its own. For safety and policy rules, expect answers that add guardrails.

## Key terms

- **Instruction:** the task the model should do.
- **Context:** background, role, rules and examples that shape the answer.
- **Input data:** the content the model works on.
- **Output indicator:** the format or shape of the answer.
- **System prompt:** standing instructions for a whole conversation.
- **User prompt:** the message for one turn.
- **Negative prompt:** an instruction or field that says what to leave out.
