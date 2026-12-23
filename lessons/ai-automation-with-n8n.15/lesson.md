# The Basic LLM Chain: one prompt, one answer

Thirty requests came in overnight through your contact form. Your team lead wants a one-sentence summary of each before the morning meeting, written the same way every time. You don't need anything clever: one prompt per request and one answer back. That is exactly what the Basic LLM Chain does.

## What the Basic LLM Chain is

The **Basic LLM Chain** is a root AI node. It takes a prompt, sends it to the chat model you connect to its **Model** connector, and returns the model's text answer. It runs **once per item**, so thirty requests give thirty answers.

It deliberately does very little:

- no tools: it can't look things up or call other apps
- no memory: each item is handled on its own, with no record of earlier items
- one prompt in, one answer out

That simplicity is the point.

## The prompt: where the text comes from

The node's **Prompt** setting has two choices:

| Choice | What it does | Use it when |
|---|---|---|
| Take from previous node automatically | Reads a field called `chatInput` from the previous node | The input comes from a Chat Trigger |
| Define below | You write the prompt in the **Prompt (User Message)** field | Almost every other workflow |

With **Define below**, you build the prompt from the item's data with expressions. For example:

```text
Topic: {{ $json.topic }}
Message: {{ $json.message }}
```

For each item, n8n replaces the expressions with that item's values before the prompt goes to the model.

## System message and user message

A chat model receives two kinds of text:

- The **system message** holds your instructions: the job, the rules, the length, the tone. It is the same for every item.
- The **user message** holds the data to work on: this item's request. It changes with every item.

In the Basic LLM Chain, the prompt field is the user message. You add instructions under **Chat Messages**: add a message, set its type to **System** and write the instructions in **Message**. Chat Messages apply when a chat model is connected.

Keeping instructions and data apart has two benefits. The instructions are written once, in one place. And the model can tell which text is your instruction and which is the customer's words, which helps when a message itself contains something that reads like an instruction.

## Model options

Two options on the chat model sub-node matter most here. On the Google Gemini Chat Model they are called **Sampling Temperature** and **Maximum Number of Tokens**; other chat models have similar options.

- **Temperature** controls how much randomness goes into each answer. A low value gives consistent, predictable wording, which suits summaries, extraction and sorting. A higher value gives more varied, creative text, which suits brainstorming. Higher values also raise the risk of invented details.
- **Maximum number of tokens** caps the length of the answer. It is a safety limit, not a style instruction: if it is too low, the answer is cut off mid-sentence. Ask for the length you want in the system message, and keep the cap a little above it.

## Reading the output

The answer appears in a field called `text` in the node's output. The next node can use it with `{{ $json.text }}`. Long answers cost more output tokens and take longer, so ask for the shortest answer that does the job.

## Chain or agent?

| Basic LLM Chain | AI Agent |
|---|---|
| The steps are fixed and known in advance | The model decides what to do next |
| One prompt, one answer | Can call tools, several times |
| No memory | Can use memory |
| Cheap and predictable | More flexible, more tokens, harder to test |

A simple rule: if you can draw the steps in advance, use a chain, and let n8n nodes do the rest. Use an agent when the model must choose which tool to use, such as looking up an order only when the customer mentions one.

## Worked example

An item from the form:

```text
name: Asha
topic: Billing
message: Hi, I was charged twice for my March invoice. Please refund the extra payment. Thanks.
```

The Basic LLM Chain is set up like this:

- **Prompt:** Define below, with `Topic: {{ $json.topic }}` and `Message: {{ $json.message }}`
- **System message:** "You summarise customer requests for a support team. Write one sentence of at most 25 words. Use only facts from the message."
- **Chat model:** a small, fast model, low temperature

The output field `text` holds: "Customer was charged twice for the March invoice and asks for a refund of the extra payment." Run thirty items and you get thirty summaries in the same style.

## Try it

You need the Gemini credential (or another chat model credential) from the lab on connecting a chat model.

1. In your `AI sandbox` workflow, add an **Edit Fields** node after the Manual Trigger with two fields: `topic` = `Billing` and `message` = the message from the worked example.
2. Add a **Basic LLM Chain** after it. Set **Prompt** to **Define below** and enter the two expression lines above.
3. Under **Chat Messages**, add a **System** message with the instruction from the worked example.
4. Connect your chat model sub-node, set a low temperature and run the workflow. Read the `text` field.
5. Raise the temperature to a high value and run it three times. Compare the wording.
6. Clean up: set the temperature back to a low value. Delete the Edit Fields node if you don't want it in the sandbox.

## Common mistakes

- Mixing instructions and data in one long prompt.
- Using a high temperature for summaries or sorting, then wondering why the wording changes each run.
- Setting the maximum tokens so low that answers are cut off.
- Reaching for an AI Agent when the steps are fixed and a chain would do.
- Leaving **Prompt** on "Take from previous node automatically" when there is no `chatInput` field.

## Key terms

- **Basic LLM Chain**: a root node that sends one prompt per item to a chat model and returns the text answer.
- **System message**: the instructions to the model, the same for every item.
- **User message**: the data the model works on, different for each item.
- **Temperature**: how much randomness goes into the answer.
- **Maximum number of tokens**: a cap on the length of the answer.
- **Chain**: a fixed sequence of steps; an **agent** decides its own next step.
