# When AI helps and when it doesn't: value, cost-benefit and fixed rules

Asha builds software for an online shop. Her team lead asks her to "use AI" to calculate shipping charges. Those charges come from a fixed table of weights and prices. Should she train a model? No. A few lines of ordinary code give the right answer every time. They are cheap to run and easy to check.

Knowing when *not* to use AI matters as much as knowing how to use it. This lesson gives you a quick way to decide whether a business problem needs AI and machine learning, or a simpler solution.

## Where AI and ML add value

Machine learning (ML) learns patterns from data, instead of following rules that someone wrote down. That helps when the rules are hard to write, change over time, or apply to more cases than people can handle. ML usually adds value in three ways:

- **Assisting human decisions.** A model flags a possible fraud case or forecasts next month's demand, and a person makes the final call.
- **Scaling work people can't keep up with.** Speech recognition can turn every support call into text. A recommendation system can suggest products for every visitor.
- **Automating repetitive judgement.** Sorting emails, tagging photos and routing support tickets need judgement, but the same kind, over and over.

Here are common real-world applications and why fixed rules struggle with them:

| Use case | What ML does | Why fixed rules struggle |
|---|---|---|
| Fraud detection | Flags unusual transactions | Fraud patterns change |
| Forecasting | Predicts demand from past sales | Many factors interact |
| Recommendations | Suggests items from what similar customers did | Every customer is different |
| Speech recognition | Turns audio into text | Accents, speed and background noise vary |
| Knowledge bases | Answer routine questions from company documents | The same question is asked in many ways |
| Agentic assistants | Plan steps and use tools to finish a task | Each request needs different steps |

## When AI is the wrong tool

AI is not the right answer to every problem. Look for these warning signs:

- **An exact, rule-based result is required.** If the rule is known and the answer must be exact, write the rule in code. Shipping charges, tax rates and discounts are lookups, not predictions.
- **There is too little data.** A model needs enough relevant examples to learn from. The exception is a pre-trained AWS AI service or foundation model that already covers the task.
- **The cost is higher than the benefit.** If building and running the system costs more than it saves or earns, it isn't worth it.
- **Every decision must be fully explained.** When each decision must be explained step by step, a rule or a simple, interpretable model is usually the safer choice. You'll see more on this when comparing traditional ML with foundation models.

## Predictions, not guarantees

Ordinary code is **deterministic**: the same input always gives the same output. An ML model is different. It returns a **prediction**, often with a probability or **confidence score**, not a guaranteed answer.

So some answers will be wrong, even from a good model. The real question is how much a wrong answer costs your business. Plan for errors from the start:

- Send low-confidence or high-impact cases to a person for **human review**.
- Track errors so you can improve the model over time.
- Decide what the system does when the model is unsure.

## A simple cost-benefit check

Before you build, set the costs against the benefits.

| Costs | Benefits |
|---|---|
| Building and testing the system | Time saved for people |
| Running and monitoring it every month | Errors avoided |
| Preparing data and reviewing the model's mistakes | Revenue gained |

Estimate each item for the same period, for example one month, and compare. For running costs on AWS, use the current pricing page for the service rather than guessing. If the benefits don't clearly win, keep the simpler solution.

## Worked example: a decision tree

You can turn these ideas into four questions:

```text
1. Is the rule known, fixed and exact?
   Yes -> write ordinary (deterministic) code.
   No  -> go to question 2.
2. Is there enough relevant data, or a pre-trained model that already fits the task?
   No  -> collect data first, or use a simpler approach.
   Yes -> go to question 3.
3. Can the business accept some wrong answers, with review in place?
   No  -> use rules or a human process.
   Yes -> go to question 4.
4. Do the benefits clearly beat the cost to build and run it?
   No  -> keep the simpler solution.
   Yes -> consider ML.
```

If one answer is no, a simpler approach usually wins. If every decision must be fully explained, treat that as a no at question 3, or choose an interpretable model.

Now apply it to three requests at Asha's shop:

| Request | Decision | Why |
|---|---|---|
| Shipping charges | Rules in code | A fixed table gives an exact answer; no model is needed |
| Suspicious orders | Fraud model plus human review | Fraud patterns change, there is plenty of order history, and a person checks the flagged orders |
| Customer questions about returns and delivery | Knowledge base assistant | The answers live in policy documents; the assistant answers from them and points to its source |

Same shop, three problems, and only two of them call for AI.

## Try it

1. Write down three tasks from your own work, or from a business you know well.
2. Run each task through the four questions of the decision tree.
3. For each task that reaches "consider ML", write one cost and one benefit from the cost-benefit table.
4. For the same tasks, write what happens when the model is wrong, and who reviews those cases.
5. For each task that stopped early, write the rule or the simpler process you would use instead.

This is a paper exercise, so there is nothing to clean up.

## Exam tips

- When a scenario needs "a specific outcome instead of a prediction" (an exact calculation, a fixed policy), the answer is not ML.
- Remember the three value categories: assisting human decisions, scaling work (solution scalability) and automation.
- If a scenario says the cost of the solution exceeds its benefit, AI/ML is not appropriate, however capable it sounds.
- Recognise the classic applications: fraud detection, forecasting, recommendations, speech recognition, computer vision, knowledge bases and agentic assistants.
- Strict explainability requirements point towards rules or simple, interpretable models.

## Key terms

- **Machine learning (ML):** a way for software to learn patterns from data instead of following hand-written rules.
- **Deterministic:** the same input always gives the same output, as with ordinary code.
- **Prediction:** a model's best guess, which can be wrong.
- **Confidence score:** a number that shows how sure a model is about a prediction.
- **Human review:** a person checks the model's output, usually for low-confidence or high-impact cases.
- **Cost-benefit analysis:** comparing the cost to build and run a solution with the time saved, errors avoided and revenue gained.
