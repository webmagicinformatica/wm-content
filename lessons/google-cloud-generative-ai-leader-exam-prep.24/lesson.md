# Advanced prompting: chain-of-thought, ReAct and metaprompting

Asha's shop gets an order for 250 notebooks. Notebooks ship in boxes of 24. She asks a model, "How many boxes do we need?" It replies at once: "10 boxes." That is wrong: 10 boxes hold only 240 notebooks, so she needs 11. The model jumped to an answer without working it out. Three advanced techniques help with problems like this: **chain-of-thought**, **ReAct** and **metaprompting**.

## Chain-of-thought (CoT)

**Chain-of-thought prompting** asks the model to reason **step by step before giving the answer**. You can do it in two ways:

- **Ask for it**: "Work through this step by step, then give the final answer."
- **Show it**: include a worked example whose answer shows the reasoning steps (few-shot chain-of-thought).

With chain-of-thought, Asha's model writes: "24 times 10 is 240. 250 minus 240 leaves 10 notebooks. Those need one more box. Answer: 11 boxes."

Chain-of-thought helps most with **maths, logic and multi-step decisions**, such as checking whether a customer qualifies for a discount under three rules. A second benefit: you can **see the steps**, so a wrong step is easier to spot.

## ReAct: reason and act

**ReAct** stands for **reason and act**. The model alternates between **reasoning** about what it needs and **acting**, for example searching or calling a tool. It then **observes** the result and reasons again, until it can answer.

Suppose Asha's assistant isn't told the box size. A ReAct loop looks like this:

1. **Think**: "I need to know how many notebooks fit in one box."
2. **Act**: look up the product in the shop's catalogue (a tool).
3. **Observe**: "24 per box."
4. **Think**: "250 divided by 24 is 10 with 10 left over, so 11 boxes."
5. **Answer**: "11 boxes."

ReAct is the **pattern behind agents**: an agent's reasoning loop of observe, plan and act is ReAct in practice. Use it when the answer depends on information the model doesn't have, or on actions it must take.

| | Chain-of-thought | ReAct |
|---|---|---|
| What the model does | Reasons step by step | Reasons, acts with tools, observes, repeats |
| Uses outside information | No, only what is in the prompt | Yes, through searches and tools |
| Good for | Maths, logic, multi-step decisions | Questions needing live data or actions |

## Metaprompting

**Metaprompting** means using a prompt to make the model **write, improve or critique other prompts**. Examples:

- "Write a prompt that a support agent could use to summarise customer complaints in three bullet points."
- "Here is my prompt. Suggest three ways to make its output more consistent."
- "Act as a prompt reviewer. What is unclear or missing in this prompt?"

Metaprompting is useful when you don't know where to start, or when a prompt works most of the time but not always. Test the improved prompt yourself before you rely on it.

## Models that reason on their own

**Many current models reason internally before answering**: they work through a problem in steps even when you don't ask. This makes explicit chain-of-thought less necessary for some tasks. But **clear instructions still matter**: the model still needs to know the goal, the context, the format and the constraints.

## Limits to keep in mind

- **Cost and time**: step-by-step reasoning produces longer outputs, and longer outputs cost more and take longer.
- **Reasoning can be wrong**: a neat list of steps can still contain a mistake. **Check the reasoning; don't trust it blindly.**
- **Tools must be trustworthy**: a ReAct loop is only as good as the searches and tools it uses.

## A worked example

A finance manager asks: "Does this supplier invoice qualify for early-payment discount under our three rules?"

1. She uses **metaprompting** to draft a clear prompt with the three rules listed.
2. She adds a **chain-of-thought** instruction: "Check each rule in turn, then answer yes or no."
3. Later, the team builds an agent that uses **ReAct**: it looks up the invoice date and the supplier's terms in the finance system, then reasons over them.

## Try it

1. Open Google AI Studio at aistudio.google.com or the Gemini app with a personal account.
2. Ask: "An order of 250 notebooks ships in boxes of 24. How many boxes are needed? Answer with a number only."
3. Ask again: "Work through it step by step, then give the answer." Compare.
4. Ask: "Write a better prompt for this kind of packing question." Try the prompt it writes.
5. Clean up: delete the chats or prompts if you don't want to keep them.

## Exam tips

- **Chain-of-thought**: step-by-step reasoning before the answer; maths, logic, multi-step decisions.
- **ReAct**: reason, act with tools, observe, repeat; the pattern behind agents.
- **Metaprompting**: prompts that write, improve or critique prompts.
- Longer reasoning costs more and takes longer; always check the reasoning.

## Key terms

- **Chain-of-thought (CoT)**: prompting the model to show step-by-step reasoning before its answer.
- **ReAct**: a pattern where the model alternates reasoning with actions and observations.
- **Metaprompting**: using a prompt to create, improve or critique prompts.
