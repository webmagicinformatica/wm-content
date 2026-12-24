# What machine learning is for: replacing rules, finding insight and scaling decisions

A bank's fraud team maintains four thousand hand-written rules: "if the amount is over this and the country is
different from last time, flag it". Every week criminals change their methods, and every week the team writes more
rules. The rules contradict each other, nobody understands all of them, and real customers get blocked. Machine
learning offers a different approach: instead of writing the rules, you let a model learn the patterns from examples.
This lesson explains which business problems machine learning (ML) solves, how it differs from analytics, business
intelligence and generative AI, and when a simple rule is still the better choice.

## Telling the terms apart

| Approach | Question it answers | Example |
|---|---|---|
| Data analytics and business intelligence (BI) | What happened, and why? | Sales fell 5% in the north last quarter |
| Machine learning (ML) | What will happen? What is this? | This customer is likely to cancel next month |
| Generative AI | Create something new | Draft a reply to this customer's complaint |

**Artificial intelligence (AI)** is the broad field of computers doing tasks that need human-like intelligence.
**ML** is the part of AI where systems learn patterns from data instead of following hand-written instructions.
**Generative AI** is the part of ML that creates new content: text, images, code, audio.

Analytics and BI look **backwards** to describe and explain. ML looks **forwards** to predict and classify.

## Three things ML does for a business

### 1. Replacing or simplifying rule-based systems

When a problem needs thousands of rules that keep changing, such as fraud or spam, a model can **learn from labelled
examples** (this payment was fraud, this one wasn't) and **adapt** when it is retrained on new examples. The team
stops maintaining rules and starts improving data and checking results.

### 2. Deriving insight from large datasets

ML finds patterns too large or subtle for people to see:

- **Structured data**: forecasting demand from years of sales, or predicting which customers will leave (**churn**).
- **Unstructured data**: the **sentiment** of thousands of product reviews, **defects** in photos from a production
  line, topics in call recordings.

### 3. Scaling business decisions

Some decisions are made millions of times a day: which product to recommend, what price to show, which route a
driver should take. People can't make each one individually; a model can, consistently and instantly, **personalised
for each customer**.

## What ML needs

- **Enough relevant, good-quality data**, including examples of the outcome you want to predict.
- **A measurable goal**: "reduce fraud losses while blocking fewer real customers", not "use AI".
- **A way to act on predictions** and to monitor them over time.

## When a rule is better

If the logic is **simple, stable and must be exact**, write a rule. "Charge 18% tax on this product category" or
"reject orders with no delivery address" don't need ML. A model adds cost and uncertainty when a clear rule already
works.

## Examples across industries

- **Retail**: demand forecasting, product recommendations.
- **Banking**: fraud detection, credit risk.
- **Healthcare**: finding patterns in medical images, predicting appointment no-shows.
- **Manufacturing**: spotting defects, predicting machine failures.
- **Media**: personalised content recommendations.

## A worked example

The bank replaces its four thousand fraud rules with a model trained on two years of labelled payments. The model
scores each payment in milliseconds. High scores are blocked, medium scores go to an analyst, and analysts' decisions
become new training examples. Simple rules remain only for fixed policies, such as blocking cards reported stolen.

## Try it

1. List five decisions your organisation makes often.
2. For each, ask: is the logic simple and stable (rule), or complex, changing and based on lots of data (ML)?
3. For one ML candidate, name the data you'd need and how you would measure success.

## Exam tips

- **Analytics and BI** describe the past; **ML** predicts and classifies; **gen AI** creates content.
- ML is a good fit to **replace complex, changing rules**, find **insight in large or unstructured data**, and
  **scale decisions** to millions.
- ML needs **enough relevant data** and a **measurable goal**.
- If the logic is **simple and stable**, a rule is usually better.

## Key terms

- **Model**: what an ML system learns from data and uses to make predictions.
- **Labelled data**: examples that include the correct answer, such as "fraud" or "not fraud".
- **Churn**: customers leaving or cancelling.
- **Sentiment**: whether a piece of text is positive, negative or neutral.
- **Unstructured data**: data without a fixed table format, such as text, images and audio.
