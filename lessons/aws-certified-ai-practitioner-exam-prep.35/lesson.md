# Transparent and explainable AI: model cards, AI Service Cards, open models and human-centred design

A bank's model turns down a loan application. The customer asks a fair question: why? If nobody at the bank can answer, the bank has a trust problem, and in many places a regulatory one too. This lesson covers what makes a model transparent or explainable, the tradeoffs involved, and the AWS tools that help you document a model and explain its decisions.

## Transparent, explainable and black-box models

These three terms are easy to mix up, and the exam uses them on purpose.

| Kind of model | What it means | Typical examples |
|---|---|---|
| **Transparent** | You can see how it works inside | A small decision tree, a linear model |
| **Explainable** | You can say why it made a given decision, even if you can't read its inner workings | Any model with a good explanation method, including some complex ones |
| **Black box** | You see only inputs and outputs, nothing in between | Deep neural networks, large foundation models |

With a small decision tree, you can follow each branch and read the rule that led to the result. A deep neural network has millions of learned numbers, so you can't read its logic directly.

Explanation tools can make a black-box model more **explainable**, but they don't make it **transparent**. You learn which inputs mattered for a decision, not the full inner logic.

## Two tradeoffs

**Interpretability and performance.** A more interpretable model can be less accurate, and a more accurate model can be harder to explain. A deep network often finds patterns a simple model misses, so it can be more accurate on complex data such as images or text. A simple model is easy to read and easy to audit, which regulators and customers value. The practical answer is to measure both: if a simple model is nearly as good, the clearer model may be the better business choice, especially in credit or healthcare.

**Safety and transparency.** Full openness is not always the safest choice.

- A provider may choose not to publish full training data or model weights, because that detail could help people misuse the model.
- Safety filters can block an answer without showing the exact rule that fired. You gain protection, and you give up some visibility.

## Tools that document models

Explanation needs documentation. These are the tools and sources to know.

| Tool or source | Who writes it | What it tells you |
|---|---|---|
| **Amazon SageMaker Model Cards** | Your team, about your own models | Intended use, risk rating, training details, evaluation results |
| **AWS AI Service Cards** | AWS, about its own AI services | Intended use cases, limitations, responsible AI design choices, best practices |
| **Amazon Bedrock model evaluations** | Your team, by running evaluation jobs | Evidence of how models score on the same prompts |
| **Open-source models, open data and licences** | The model's publisher | What you can inspect, and how you may use the model |

A few points on each:

- **SageMaker Model Cards** keep a model's documentation in one place, so reviewers, auditors and new team members read the same record. Model Cards document; they don't detect bias or explain decisions.
- **AWS AI Service Cards** help you decide whether an AWS AI service fits your use case and what its known limits are before you build on it.
- **Bedrock model evaluations** let you run the same prompts through models and compare how they score, which gives you evidence rather than opinions.
- **Open-source models** with open weights, and sometimes open data, let you inspect what you run. Open weights don't always mean open training data. Always read the licence, because it says how you may use the model.

## Explaining a decision with SageMaker Clarify

SageMaker Clarify, which you met when looking at bias detection, also explains models. It produces **feature importance**: how much each input pushed a decision. You can look at importance across the whole model, or for one prediction. Feature importance is how you turn a black-box result into a sentence a person can understand.

## Human-centred design for explainable AI

Tools are only useful if people can act on them. Human-centred design means designing the AI system around the people it affects:

1. **Show why the AI decided**, in words the user understands, such as "high existing debt".
2. **Let users give feedback**: a rating, a correction or an appeal. That feedback also helps you improve the model.
3. **Keep humans accountable**: a named person or team owns the outcome. The model supports the decision; people own it.

## Worked example: the loan model

Go back to the bank's loan model.

1. The team runs **SageMaker Clarify** against the model.
2. Clarify's **feature importance** shows that, for this applicant, high existing debt counted most, and income counted a little.
3. The team records what it learned in the **model card**, including the groups and cases where the model is weaker.
4. A trained person **reviews declined applications**, so a human stays accountable for the final decision.
5. The customer receives a plain reason for the decline and a way to appeal.

The model is still a black box inside, but the decision is now explainable, documented and owned.

## Try it

This exercise only reads documentation and console pages. It creates nothing and costs nothing.

1. Search the AWS website for "AWS AI Service Cards" and open the list of cards.
2. Open one card, for example for Amazon Textract or an Amazon Nova model. Note its intended use cases, its limitations and one best practice.
3. Sign in to the AWS console, switch to US East (N. Virginia) us-east-1, open Amazon Bedrock and find Amazon Nova Lite in the model catalog. Note who the provider is and where the terms or licence information appears.
4. Open the Amazon SageMaker AI console and find Model cards in the navigation (they sit with the governance features; the exact location can change, so check the current documentation). Look at the fields a card asks for, but don't create one.
5. On paper, write a three-line model card for an imaginary model: its intended use, one metric, and one limit.
6. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- **Transparent** means you can see how the model works; **explainable** means you can say why it made a decision. A black box offers neither on its own.
- "Document our own model's intended use, risks and evaluation results" points to **SageMaker Model Cards**. "What are the limits of an AWS AI service" points to **AWS AI Service Cards**.
- "Which inputs drove this prediction" points to **SageMaker Clarify** feature importance, not to Model Cards.
- When a question says accuracy must be balanced against explainability, the expected idea is to **measure interpretability and performance** together, and to prefer simpler models where regulation demands clear reasons.
- Human-centred design answers mention explaining decisions, user feedback and human accountability.

## Key terms

- **Transparent model**: a model whose inner workings you can read, such as a small decision tree.
- **Explainable model**: a model whose individual decisions you can explain.
- **Black-box model**: a model where you see only inputs and outputs.
- **Feature importance**: a measure of how much each input contributed to a prediction.
- **SageMaker Model Card**: a record of your model's intended use, risk rating, training details and evaluation results.
- **AWS AI Service Card**: AWS's documentation of one of its AI services, including intended uses and limitations.
- **Human-centred design**: designing AI around the people it affects, with clear reasons, feedback and accountability.
