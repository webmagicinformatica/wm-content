# Prompting techniques: zero-shot, one-shot, few-shot, role prompting and prompt chaining

Asha runs a small online shop. She asks a Gemini model to "write a reply to this complaint about a late delivery". The reply is polite, but long, generic, and promises a refund her policy doesn't offer. The model is not the problem. The prompt is. A few well-known prompting techniques would get her much closer to the reply she wants.

## What prompt engineering is

**Prompt engineering** is designing and refining the input you give a large language model (LLM) so that it gives **useful, consistent output**. It needs no training, no new data and no code, so it is usually the **cheapest and fastest** way to improve results. Try it before reaching for grounding or fine-tuning.

## Zero-shot, one-shot and few-shot

A "shot" is an example. The more examples you include, the more the model copies their format and style.

| Technique | What you give the model | When it fits |
|---|---|---|
| **Zero-shot** | Only the task, no examples | Simple, common tasks: "Summarise this email in two sentences." |
| **One-shot** | The task plus one example | When a single example makes the format clear |
| **Few-shot** | The task plus several examples | When you need a **consistent format** or style across many outputs |

**Example**: Asha adds two of her best past replies to the prompt. The model now matches their length, structure and sign-off.

Tip: make examples varied and correct. The model copies mistakes as faithfully as good habits.

## Role prompting

**Role prompting** gives the model a persona, such as "You are a compliance reviewer" or "You are the customer care lead for a small shop; you are calm and brief". The role sets the **tone**, **focus** and **expertise** of the answer. A compliance reviewer looks for risks; a marketing writer looks for appeal.

## Prompt chaining

**Prompt chaining** breaks a task into steps. The answer from one prompt becomes input to the next. You can do it as separate prompts, or build up context step by step in one conversation.

Asha's chain:

1. "Extract the order number, delivery date and the customer's main problem from this message."
2. "Here is our delivery policy. Based on step 1, what does the policy allow us to offer?"
3. "Using steps 1 and 2, write a reply of under 120 words."

Each step is easier for the model and easier for Asha to check. If step 2 is wrong, she sees it before the customer does.

## The same task, four ways

| Prompt | Output |
|---|---|
| Zero-shot | Polite but generic, too long, wrong promise |
| Few-shot with two examples | Right length and structure |
| Few-shot plus a role | Right structure and the shop's calm, brief tone |
| Three-step chain | Right structure, tone **and** the offer the policy allows |

Techniques combine. A single prompt can have a role, examples and a clear task, and be one step in a chain.

## Reuse what works

Good prompts are assets. Save them so you and your team don't start from scratch:

- **Prompt templates**: a saved prompt with blanks to fill, such as the customer's message.
- **Gems** in the Gemini app: a custom version of Gemini with saved instructions, which you can share.
- **Saved info** in the Gemini app: preferences Gemini remembers across conversations, such as "use British spelling".

## Exam clue words

| If the scenario says... | Think... |
|---|---|
| "consistent format" or "match our style" | **Few-shot** |
| "multi-step task" or "break it down" | **Prompt chaining** |
| "specific tone" or "expertise" | **Role prompting** |
| "simple task, no examples" | **Zero-shot** |

## Try it

1. Open the Gemini app at gemini.google.com with a personal account.
2. Paste a made-up complaint: "My order 1042 arrived five days late and the box was damaged."
3. Prompt it zero-shot: "Write a reply."
4. Add a role and two short example replies you write yourself, and compare the output.
5. Try a three-step chain as above, with a short made-up delivery policy.
6. Clean up: delete the conversations if you don't want them in your history.

## Exam tips

- Prompt engineering is the **first and cheapest** way to improve output.
- **Few-shot** examples give a consistent format; **role prompting** sets tone and expertise.
- **Prompt chaining** splits a multi-step task, feeding each answer into the next prompt.
- Gems, saved info and templates let you **reuse** good prompts.

## Key terms

- **Prompt engineering**: designing and refining inputs to get useful, consistent output from an LLM.
- **Zero-shot, one-shot, few-shot**: prompts with no, one or several examples.
- **Role prompting**: giving the model a persona to set tone, focus and expertise.
- **Prompt chaining**: splitting a task into steps where each answer feeds the next prompt.
