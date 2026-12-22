# Zero-shot, one-shot, few-shot and chain-of-thought prompting

Say you ask a model to label customer reviews as positive or negative. Most answers are fine. But some come back as long sentences instead of one word, and a review that is half good and half bad gets a label you did not expect. The fix is often not a different model. It is a different way of asking.

There are four common ways to ask. Each one suits a different kind of task, and knowing which one to try first saves time and tokens.

## What these techniques are

| Technique | What the prompt contains | Best for |
|---|---|---|
| Zero-shot | The instruction and the input, no examples | Simple, common tasks; your first attempt |
| One-shot (single-shot) | The instruction plus one worked example | Showing an exact output format |
| Few-shot | The instruction plus several examples | Consistent labels, extraction, edge cases |
| Chain-of-thought | A request to reason step by step before answering | Maths and multi-step logic |

Zero-shot, one-shot and few-shot prompting are all forms of **in-context learning**. The model learns the pattern from the prompt itself. Its weights do not change, so nothing is trained. This is why prompting is the cheapest and fastest way to change a model's behaviour, and the first thing to try before RAG or fine-tuning.

## How each one works

### Zero-shot

You give the instruction and the input, with no examples, and rely on what the model already learned during training. For a simple task such as "Is this review positive or negative?" this often works well. The weakness is that the model chooses the labels, the wording and the format on its own.

### One-shot and few-shot

One-shot prompting, which the AWS exam guide calls **single-shot**, adds one worked example. The model copies its pattern, its labels and its format. Few-shot prompting adds several examples, chosen to cover the different cases you care about, including the tricky ones (the edge cases).

Examples often show the model what you mean more clearly than a longer description does. Two rules keep them useful:

- **Cover each case.** Include at least one example of every label or shape of input you expect.
- **Keep them balanced.** If every example were positive, the model would lean toward positive answers.

### Chain-of-thought

Chain-of-thought prompting asks the model to reason step by step before it gives the final answer. Asked directly, a model may jump to a number and get it wrong. Writing out the steps helps on maths and multi-step logic, and it lets you check where an answer went wrong. The cost is more output tokens, so the answer is slower and more expensive.

## Prompt templates

A **prompt template** is a reusable prompt with **variables** for the parts that change. The instruction and examples stay fixed, and your application fills in the variables on each call, for example `{{review}}`. You test one prompt carefully and reuse it for every call, instead of writing a new prompt each time. On AWS, Amazon Bedrock Prompt Management can store templates like this with their variables and keep versions of them.

## Choosing a technique

| Task | Start with |
|---|---|
| Simple classification | Zero-shot; move to few-shot if labels drift or edge cases fail |
| Extraction (for example names and dates into JSON) | Few-shot examples that show the exact fields and structure |
| Exact output format | One-shot with that format |
| Maths or multi-step logic | Chain-of-thought |

Remember the cost. Every example adds input tokens on every call, and chain-of-thought adds output tokens. Add examples or reasoning only when they improve the results.

## Worked example

Here is the sentiment task as a few-shot prompt template. It has three blocks: the instruction with the allowed labels, three examples (one positive, one negative, one mixed), and the new input.

```text
Classify each review as Positive, Negative or Mixed.
Reply with the label only.

Review: Fast delivery and great sound.
Sentiment: Positive
Review: The strap broke after a week.
Sentiment: Negative
Review: Good screen, but the battery is weak.
Sentiment: Mixed

Review: {{review}}
Sentiment:
```

The model completes the last `Sentiment:` line in the same format as the examples.

Now a chain-of-thought prompt for a pricing question:

```text
A bag costs 40 dollars. You buy 3 and get 10% off
the total. Shipping is 5 dollars. What do you pay?
Think step by step, then give the final answer.
```

A good answer shows each step: 3 x 40 = 120 dollars, 10% off gives 108 dollars, and adding 5 dollars of shipping gives 113 dollars. If the final number were wrong, you could see which step failed.

## Try it

This uses the Amazon Bedrock chat playground in us-east-1. It creates no resources, and the few tokens used cost a fraction of a cent (check the current Amazon Bedrock pricing page).

1. Open Amazon Bedrock in the console, go to the chat playground and choose Amazon Nova Micro. If the console asks you to request model access, do that first.
2. Zero-shot: paste `Classify this review as Positive, Negative or Mixed: Good screen, but the battery is weak.` Note the label and the wording.
3. Few-shot: paste the template from the worked example, replacing `{{review}}` with the same review. Compare the format of the two answers.
4. Chain-of-thought: ask the pricing question once without the last line, then again with `Think step by step, then give the final answer.` Compare the answers and the output token counts in the model metrics.
5. Clean up: nothing to clean up. Playground chats keep no resources.

## Exam tips

- No examples in the prompt points to **zero-shot**; exactly one example is **single-shot** (one-shot); several labelled examples is **few-shot**.
- "Reason step by step", "show the working" or a multi-step maths or logic problem points to **chain-of-thought**.
- Few-shot prompting is in-context learning: the model's weights do not change. If an option says it fine-tunes or retrains the model, it is wrong.
- A reusable prompt with variables is a **prompt template**; storing and versioning templates on AWS is Amazon Bedrock Prompt Management.
- Examples add input tokens and chain-of-thought adds output tokens, so both raise cost and latency.

## Key terms

- **Zero-shot prompting**: an instruction and input with no examples.
- **One-shot (single-shot) prompting**: an instruction plus one worked example.
- **Few-shot prompting**: an instruction plus several examples that set the pattern and format.
- **Chain-of-thought prompting**: asking the model to reason step by step before the final answer.
- **In-context learning**: learning a pattern from the prompt, without changing the model's weights.
- **Prompt template**: a reusable prompt with variables filled in on each call.
- **Edge case**: an unusual or borderline input, such as a mixed review.
