# What generative AI does well, and where it fails

Picture two teams with the same request. A retailer wants an assistant that drafts friendly replies to customer emails. A bank wants an assistant that tells customers exactly how much interest they owe. Both ask for generative AI. One is a sensible use of it, and the other is a risky one.

To judge a use case, you need to know what a generative AI model does well and where it fails. You also need to know which situations make those failures expensive. That is the skill this topic builds, and it is a common theme in exam questions.

## What generative AI does well

Generative AI models are foundation models that create new content, such as text, images or code. Their strengths come from being trained on very broad data.

- **Adaptability.** One foundation model can summarise, translate, classify and write. Often you only change the prompt, with no retraining.
- **Responsiveness.** The model reacts to whatever the user brings, including questions nobody planned for when the system was built.
- **Natural conversation.** People ask in their own words, follow up and change direction, much as they would with a colleague.
- **Creating content at scale.** Product descriptions, email drafts, summaries and code can be produced in seconds, for thousands of items.

## Where it fails

The same model has four well-known weaknesses.

- **Hallucinations.** The model states something false, fluently and with confidence.
- **Inaccuracy.** The model predicts likely text. It does not look facts up, and it does not do arithmetic the way a calculator does. Details can be wrong even when the tone is right.
- **Nondeterminism.** The same prompt can give different answers on different runs. This makes results harder to test and repeat.
- **Poor interpretability.** You usually cannot trace why the model chose a particular answer. Explaining a decision to a customer or a regulator is hard.

| Strengths | Weaknesses |
|---|---|
| Adaptability: one model, many tasks | Hallucinations: confident false statements |
| Responsiveness to unplanned questions | Inaccuracy in facts and numbers |
| Natural conversation | Nondeterminism: same prompt, different answers |
| Content at scale | Poor interpretability: hard to explain why |

## Where the weaknesses matter most

The weaknesses do not matter equally everywhere. They matter most when a wrong answer is costly and an exact answer is expected.

- **Regulated advice.** Financial, medical or legal guidance has rules about accuracy and explanation. A confident hallucination can harm a person.
- **Exact calculations.** Interest, tax or invoice totals have one right answer. A fixed formula in ordinary code gets it right every time.
- **Legal text.** In a contract, one changed word can change the meaning. Generated wording needs careful checking before anyone signs.

A quick test: if the task has one exact, required outcome, a rule or a formula is usually the better tool. If many different outputs could be acceptable, generative AI may fit.

## Reducing the risks

When the fit is reasonable but the risks are real, you reduce them. Each of these has its own topic later; here is one line on each.

- **Grounding with RAG.** Retrieval-augmented generation (RAG) retrieves relevant passages from your own documents and asks the model to answer from them, so answers rest on real sources.
- **Guardrails.** Amazon Bedrock Guardrails filter prompts and responses, for example blocking off-topic requests or harmful content.
- **Human review.** A person checks the output before it reaches the customer wherever a mistake would be expensive.
- **Lower temperature.** A lower temperature setting makes answers more focused and consistent. It reduces variation, but it does not make an answer correct.

## Worked example: one good fit, one poor fit

| | Retailer: draft email replies | Bank: state the interest owed |
|---|---|---|
| Kind of answer | Many valid replies | One exact number |
| Who sees it first | A support agent reviews each draft | Goes straight to the customer |
| Cost of an error | Easy to fix before sending | Costs money and trust |
| Verdict | Good fit | Poor fit for generation |

The retailer's task plays to the strengths: natural language, content at scale and adaptability to any kind of email. The weaknesses are contained because a person reads every draft.

The bank's task hits the weaknesses: an exact calculation, regulated communication, and no person in between. The bank can still use generative AI, for example to explain a statement in plain words, while ordinary code does the calculation.

## Try it

This uses the Amazon Bedrock chat playground. It creates no resources and costs only the few tokens you use; check the current Bedrock pricing page.

1. Sign in to the AWS console, set the Region to US East (N. Virginia) us-east-1 and open Amazon Bedrock. Open the chat playground (the menu name can change; check the current Bedrock documentation) and choose Amazon Nova Lite. Request model access if the console asks.
2. Set the temperature to a high value, such as 1. Send this prompt three times:

```text
Write a one-sentence tagline for a small bakery.
```

   Compare the three answers. The differences are nondeterminism in action.
3. Set the temperature to 0 and send the same prompt three more times. The answers should be more alike, though they may still vary a little.
4. Send this prompt, then check the result with a calculator:

```text
What is 4837 multiplied by 2906? Reply with the number only.
```

   Whether or not the model is right, notice that it gives no sign of how sure it is.
5. Write one sentence on which of these tasks you would trust to generative AI without review.
6. Clean up: nothing to clean up. Playground chats keep no resources.

## Exam tips

- "The same prompt returns different answers" points to **nondeterminism**, not hallucination.
- When a scenario needs one exact, required outcome (a calculation, a fixed rule), the answer is usually that generative AI is not the right tool.
- "Cannot explain why the model produced this output" points to **poor interpretability**.
- One model handling many tasks with only a prompt change is **adaptability**.
- For reducing hallucinations with company data, look for **grounding with RAG**; a lower temperature reduces variation but does not guarantee accuracy.

## Key terms

- **Hallucination**: a fluent, confident output that is false.
- **Nondeterminism**: the same input can produce different outputs on different runs.
- **Interpretability**: how well you can understand why a model produced a particular output.
- **Grounding**: basing a model's answer on supplied sources, such as retrieved documents.
- **Guardrail**: a set of policies that filters a model's inputs and outputs.
- **Temperature**: an inference setting; lower values give more focused, consistent answers, higher values more varied ones.
