# Measuring business value: ROI, efficiency, conversion and customer lifetime value

Your team has launched a generative AI assistant for customer support. Six weeks later, your manager asks one question: was it worth the money? A model score, such as accuracy on a test set, cannot answer that on its own. You need **business metrics**. These are numbers that show what changed for the business and its customers.

## What business metrics are and why they matter

A model can score well in testing and still fail to help the business. Users may ignore it. It may save time on easy questions and add work on hard ones. The running cost may also be higher than the value it creates. Business metrics connect the application to the goal it was built for, such as lower cost, more sales or happier customers.

Most metrics for a generative AI application fall into four families:

| Goal | Metrics | What they tell you |
|---|---|---|
| Do the same work with less effort | Time saved per task, tickets deflected | **Efficiency** |
| Is it worth what it costs | Return on investment (ROI) | **Value for money** |
| Grow revenue | Conversion rate, average revenue per user (ARPU), customer lifetime value (CLV) | **Revenue impact** |
| Give good answers | Accuracy, cross-domain performance | **Quality** |

Pick the metrics that match the reason the application exists. A support assistant is usually judged on efficiency and satisfaction. A shopping assistant is judged on revenue.

## Efficiency and ROI

Efficiency is often the easiest place to start. Measure how long a task takes, such as answering a ticket or drafting a report, before and after the assistant arrives.

In customer support, a key efficiency measure is **deflection**. This is the share of questions the assistant resolves on its own, so no human agent needs to handle them.

**Return on investment (ROI)** turns gains and costs into one number:

```text
ROI = (benefit - total cost) / total cost
```

- **Benefit** is the value you gained, for example agent hours saved multiplied by what an hour costs the business.
- **Total cost** means everything: tokens, development, testing, and the people who run and review the system. It is not only the model bill.

An ROI above zero means the application returned more than it cost.

## Revenue: conversion, ARPU and CLV

Some applications aim to grow revenue instead of cutting cost.

- **Conversion rate**: the share of visitors who complete a desired action, such as a purchase or a sign-up. This is the most direct measure for a shopping assistant.
- **Average revenue per user (ARPU)**: total revenue divided by the number of users in a period. Better recommendations can raise it.
- **Customer lifetime value (CLV)**: the revenue you expect from a customer over the whole relationship. An assistant that solves problems well can keep customers longer, and that raises CLV.

## Quality: accuracy and cross-domain performance

Business gains only hold up if the answers are good.

- **Accuracy**: the share of answers that are correct. You check them against reference answers or with human reviewers.
- **Cross-domain performance**: whether the model stays good across different areas, such as billing, technical faults and returns, and not only on the one you tested.

If quality drops, users stop trusting the assistant, and the efficiency and revenue gains drop with it.

## Baseline first, then compare

A number on its own means little. To show the effect of the application:

1. **Measure a baseline**: the same metrics, measured before launch.
2. **Launch**, then keep measuring the same things, in the same way, over a similar period.
3. **Compare** the two. If you can, keep a control group that does not get the assistant. Then a busy season or a new product is not mistaken for the effect of the AI.

Watch for misleading signals. High deflection with falling customer satisfaction can mean customers are giving up, not getting help. Check that people do not come back with the same problem.

## Worked example: a support assistant

The numbers below are made up to show the method.

| Metric | Before | After |
|---|---|---|
| Tickets per month | 10,000 | 10,000 |
| Deflection (resolved by the assistant) | 0% | 30% |
| Average handle time for agent tickets | 12 min | 9 min (the assistant drafts replies) |
| Customer satisfaction (CSAT) | 4.1 of 5 | 4.2 of 5 |
| Agent hours per month | 2,000 | 1,050 |

```text
Before: 10,000 tickets x 12 min = 120,000 min = 2,000 hours
After:   7,000 tickets x  9 min =  63,000 min = 1,050 hours
Saved:   950 hours x US$20 per hour (illustrative) = US$19,000 benefit
Cost:    US$4,000 per month to run the assistant (illustrative)
ROI:     (19,000 - 4,000) / 4,000 = 3.75, or 375%
```

Satisfaction held steady, so the time saved is not coming at the customer's expense.

## Try it

1. Open a new spreadsheet in any spreadsheet tool on your computer.
2. Type these labels in column A and values in column B: tickets `10000` (B1), minutes before `12` (B2), deflection `0.3` (B3), minutes after `9` (B4), cost per agent hour `20` (B5), assistant cost per month `4000` (B6).
3. In B8 enter `=B1*B2/60` for hours before. You should see 2000.
4. In B9 enter `=B1*(1-B3)*B4/60` for hours after. You should see 1050.
5. In B10 enter `=(B8-B9)*B5` for the benefit (19000), and in B11 enter `=(B10-B6)/B6` for ROI (3.75).
6. Change deflection to `0.2` and watch ROI fall to 3. This shows how sensitive ROI is to one metric.
7. Nothing was created in AWS, so there is nothing to clean up. Delete the spreadsheet if you like.

## Exam tips

- Match the metric to the goal: conversion rate, ARPU and CLV for revenue; time saved and deflection for efficiency.
- Remember the ROI idea: benefit minus total cost, divided by total cost. Total cost includes more than tokens.
- Accuracy and cross-domain performance are quality measures. They support business value but are not the same thing.
- A before-and-after comparison needs a baseline measured before launch.

## Key terms

- **Business metric**: a measure of what an application changes for the business, not how the model scores.
- **ROI**: return on investment, the gain compared with the total cost.
- **Deflection**: the share of support questions resolved without a human agent.
- **Conversion rate**: the share of visitors who complete a desired action.
- **ARPU**: average revenue per user over a period.
- **CLV**: customer lifetime value, the revenue expected from a customer over the whole relationship.
- **Cross-domain performance**: how well a model performs across different subject areas or tasks.
- **Baseline**: the value of a metric measured before a change, used for comparison.
- **CSAT**: customer satisfaction score, usually from a short survey rating.
