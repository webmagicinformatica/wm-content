# Bias, fairness and explainability in AI systems

A company trains a model to shortlist job applicants, using ten years of its own hiring decisions. In testing, the model recommends far fewer women than men for engineering roles. Nobody told it to. It learned the pattern from the past: the company had hired mostly men for those roles. The model is doing exactly what it was trained to do, and that is the problem.

## How bias enters a system

**Bias** in AI means outputs that are systematically unfair to some people or groups. It enters in three main ways:

- **Data**: the data is **unrepresentative** (some groups are missing or rare) or **historical** (it repeats past unfair decisions).
- **Labels**: the "right answers" in training data were set by people, and carry their judgements. If past reviewers rated some groups lower, the model learns that.
- **Use**: a system built for one purpose or population is used for another. A model tested on one country's customers may work poorly in another.

Even when you remove a sensitive field such as gender, other fields can act as a **proxy** for it, such as the name of a club or a gap in employment.

## Data quality implications

Incomplete or skewed data produces skewed results. Data quality is not only about missing values: it is also about **who** is in the data and **how fairly** they were treated in it.

**Fix the data, not only the output.** Filtering outputs after the fact hides the symptom; the model still carries the pattern. Better fixes include:

- Collect more representative data, or **rebalance** it so each group is fairly represented.
- Review and correct biased labels.
- Remove features that act as proxies for sensitive attributes.

## Fairness

**Fairness** means that similar people should get similar outcomes, whatever group they belong to. To assess it:

- **Test outputs across groups**: compare results such as approval or shortlist rates for different groups.
- **Look for gaps**: a large difference between groups with similar qualifications is a warning sign.
- **Investigate the cause**: data, labels or use.

## Explainability

**Explainability** is being able to say **why** a model produced an output. Forms include:

- **Feature attributions**: how much each input contributed to a prediction. For example, years of experience counted most; the applicant's postcode counted a little.
- **Citations**: for gen AI grounded in documents, the sources an answer came from.
- **Examples**: similar cases from the training data that led to a similar result.

**Agent Platform** provides explainability tools, such as feature attributions for models you train there. Check the current documentation for what is supported.

Explainability matters for trust and accountability: people affected can understand and challenge a decision, and the business can find and fix errors.

## High-impact decisions

Decisions about **lending, hiring and healthcare** affect people's lives. For them:

- **Explainability**: be able to explain each decision.
- **Human review**: a person makes or checks the final decision.
- **Documentation**: record the data, tests and reasons, so the decision can be audited.

Many laws also set rules for automated decisions in these areas; check what applies.

## A fairness review

Before launch:

1. **Define groups** to compare (for example, by gender or age band, where lawful).
2. **Choose metrics**, such as shortlist rate per group.
3. **Set acceptable gaps**: how much difference is tolerable, agreed with legal and business owners.
4. **Test** and fix the data where gaps are too large.

After launch: **monitor** the same metrics, because data and use change over time.

## A worked example

The hiring team runs a fairness review. Shortlist rates show a large gap between women and men with similar experience. The cause is historical data. They rebalance the training data, remove features that act as proxies, and test again: the gap falls within the agreed limit. Each shortlist now comes with feature attributions, so a recruiter can see why a candidate was recommended, and a recruiter makes every final decision. The team monitors the gap monthly.

## Try it

1. Think of a decision an AI might support at work: loans, hiring, prioritising support tickets.
2. List the groups you would compare and one metric.
3. Write one way historical data could be biased for that decision.
4. Write what explanation the affected person should be able to get. Nothing to clean up.

## Exam tips

- Bias comes from **data, labels and use**; historical data repeats past unfairness.
- Fairness: test outcomes **across groups** and look for gaps; define groups, metrics and acceptable gaps **before launch**, then monitor.
- **Fix the data**, not only the output.
- High-impact decisions need **explainability, human review and documentation**.

## Key terms

- **Bias**: outputs that are systematically unfair to some groups.
- **Proxy**: a feature that stands in for a sensitive attribute.
- **Fairness**: similar people getting similar outcomes.
- **Explainability**: being able to say why a model produced an output.
- **Feature attribution**: how much each input contributed to a prediction.
