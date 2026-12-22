# Traditional ML or a foundation model? Explainability, regulation and operations

A bank wants to approve or refuse small loans automatically. Someone on the team says, "Let's just ask a large language model." It sounds modern. But when a customer asks why they were refused, who gives the answer? Choosing between a traditional machine learning (ML) model and a foundation model is one of the first design decisions in any AI project. The right choice depends on the task, the data you have, how much you must explain, and how the system has to run.

## What the choice is

- **Traditional ML model**: a model trained for one narrow task, such as flagging fraud or forecasting demand. You train it on your own labeled data, so it is usually smaller, cheaper to run and easier to explain.
- **Foundation model (FM)**: a large model that a provider has already pre-trained on very broad data. It handles language, and often images, and you adapt it to many tasks with prompts. You need little task data, but it is much harder to explain why it gave a particular answer.

On AWS, traditional models are usually built with Amazon SageMaker AI or come ready-made in AWS AI services. Foundation models are reached through Amazon Bedrock or deployed from SageMaker JumpStart.

## How the two compare

| | Traditional ML | Foundation model |
|---|---|---|
| Task scope | Narrow, one task | Broad, many tasks |
| Data you need | Your own labeled data | Little task data; already pre-trained |
| Size and cost | Smaller, usually cheaper per prediction | Larger, usually priced per token |
| Explainability | Easier to explain | Harder to explain |

## Explainability and regulation

**Explainability** means you can say why a model gave a particular result for a particular case.

- In credit decisions, healthcare, insurance and similar regulated areas, customers, auditors or regulators often expect a clear reason for each decision.
- Simpler, **interpretable** models, such as a decision tree or a linear model, let you see which inputs drove the result, for example income or missed payments.
- A foundation model can write an explanation if you ask for one. But that explanation is generated text, not a guaranteed account of how the answer was reached.
- There is a tradeoff. An interpretable model may be a little less accurate, and in regulated work, being able to explain often matters more than a small gain in accuracy.

## Operational constraints

Even when explanations are not required, operations can decide for you.

- **Latency**: the time from request to answer. A small model answers quickly. A large foundation model usually takes longer, and longer outputs take longer still.
- **Cost per call**: foundation models are usually priced per token, so millions of requests add up. A small model on your own endpoint can be cheap per prediction. Check the current pricing page before you estimate.
- **Data residency**: rules that say data must stay in a certain country or AWS Region. Not every model is offered in every Region, so check availability before you choose.
- **On-device needs**: a factory camera or a phone without a reliable network needs a small model that runs locally on the device. Large foundation models usually run in the cloud.

## Not always either-or

Many real systems use both. A foundation model can pull details such as the customer name and the problem out of an email, and a traditional model can then score the risk from those details. Choose the right tool for each step, not one tool for the whole system.

## Worked example: three scenarios

**1. Loan approval at a bank.** The data is tabular history with labeled outcomes (repaid or not), and every refusal needs a reason. This points to a traditional ML model: an interpretable classifier the team can explain to customers and auditors.

**2. Summaries of support emails.** A support team wants short summaries of customer emails written in several languages. The text is unstructured, the task is broad, and there are few labeled examples. A foundation model fits well, for example one called through Amazon Bedrock with a clear prompt.

**3. Spotting faulty parts on a factory line.** A camera on the line has a weak network, and a decision is needed in milliseconds. A small task-specific model, trained on labeled images of good and faulty parts and running locally, beats a large model in the cloud.

| Scenario | Deciding factor | Choice |
|---|---|---|
| Loan approval | Reasons required | Traditional ML (interpretable) |
| Email summaries | Broad language task, little labeled data | Foundation model |
| Defect check on camera | Offline, millisecond latency | Small local model |

## Try it

This is a paper exercise; you need no AWS resources.

1. Pick three problems from your own work, or use these: predicting next month's sales, drafting replies to customer reviews, and deciding insurance claims.
2. For each problem, answer four questions: Is the task narrow or broad? Do you have labeled data? Must you explain each decision? Are there limits on latency, cost per call, data residency or network access?
3. Write your choice (traditional ML, foundation model, or both) and one sentence on the deciding factor.
4. Optional: open the Amazon Bedrock model catalog in your Region and note whether a foundation model you might use is listed there. Nothing is created, so there is nothing to clean up.

## Exam tips

- Words like "regulator", "auditable" or "explain each decision" point to a simpler, interpretable traditional ML model.
- Words like "summarise", "generate", "conversation" or "many tasks with little labeled data" point to a foundation model.
- "Offline", "on the device" or "in milliseconds" point to a small model that runs locally, not a large model in the cloud.
- A bigger model is not automatically the better answer. Watch for options that use a foundation model where a narrow, cheaper model meets the need.
- "Data must stay in a country" is a data residency clue: check that the model is available in the required Region.

## Key terms

- **Traditional ML model**: a model trained on your own labeled data for one narrow task.
- **Foundation model (FM)**: a large model pre-trained on broad data and adapted to many tasks.
- **Explainability**: being able to say why a model gave a particular result.
- **Interpretable model**: a model whose workings you can inspect, such as a decision tree or a linear model.
- **Latency**: the time from request to answer.
- **Data residency**: rules about which country or Region data may be stored and processed in.
