# DORA metrics: throughput and instability, and how to measure them

Two managers argue about whether their delivery is getting better. One points to the number of tickets closed; the other points to how tired the team looks. Neither can prove anything. The DORA metrics give you a small, well-researched set of measures of software delivery, so the conversation can start from data instead of opinion.

## Where DORA comes from

**DORA** (DevOps Research and Assessment) is a research programme, now part of Google Cloud, that has studied software delivery for more than ten years. Each year it surveys thousands of technology professionals and publishes a report on which practices and capabilities predict better delivery and better organisational outcomes.

## The five metrics

DORA groups its software delivery metrics into two factors:

| Factor | Metric | What it measures |
|---|---|---|
| **Throughput** | **Change lead time** | Time from a change being committed to it running in production |
| | **Deployment frequency** | How often you deploy to production |
| | **Failed deployment recovery time** | How long it takes to recover when a deployment causes a failure |
| **Instability** | **Change fail rate** | Share of deployments that cause a failure needing immediate fixing |
| | **Rework rate** | Share of deployments that are unplanned, made to fix a user-facing problem |

Rework rate was added in the 2024 report. Throughput tells you how fast changes flow; instability tells you how often they cause trouble.

## Speed and stability go together

The finding that holds year after year: **speed and stability are not a trade-off**. The best-performing teams deploy often *and* break less. Small, frequent changes are easier to test, review and roll back than large, rare ones, so working in small batches improves both factors at once.

## How to measure them

Measure per **service** (or per application), from data you already have:

- **Version control**: commit times for lead time.
- **CI/CD**: deployment times and results for frequency, lead time and rework.
- **Incident data**: which deployments caused failures and when service was restored.

Lead time is measured from commit to production:

```
commit -> pull request -> merge -> build -> deploy to production
|<-------------------- change lead time -------------------->|
```

You don't need to build this from scratch. Open-source options include **Apache DevLake** and **Four Keys-style pipelines** that collect events from your Git host and CI/CD into a database and dashboard, and many delivery platforms and developer portals show DORA metrics as a feature. The hard part is usually linking incidents to the deployments that caused them; agree on a simple rule, such as labelling the incident with the deployment or release ID.

## Use them well

DORA metrics help a team **improve against itself over time**. They go wrong quickly when used as a league table:

- **Don't compare teams.** A payments team and an internal tools team work in very different contexts; their numbers aren't comparable races.
- **Don't set them as targets.** Goodhart's law: when a measure becomes a target, it stops being a good measure. Teams can split deployments or close incidents early to hit a number.
- **Pair them with outcomes and wellbeing.** Faster delivery of features nobody uses, or by a burnt-out team, is not improvement.

A team's DORA metrics are like a runner's split times: useful for their own training, misleading as a league table between different races.

## AI and the 2025 report

The 2025 DORA report, *State of AI-assisted Software Development*, drew on nearly 5,000 respondents. Its main findings:

- **AI adoption is near universal**: around 90% of respondents use AI at work.
- **AI is now linked to higher throughput**, unlike earlier years, when the link was weaker or negative.
- **AI is an amplifier**: it magnifies the strengths and weaknesses of the system it lands in. Without strong foundations, more AI-generated change can mean more instability.
- The report introduced the **DORA AI Capabilities Model**, the practices that help teams get value from AI, and found that about 90% of organisations use at least one internal platform; a good platform is one of the foundations that lets AI help rather than hurt.

The practical lesson: as AI speeds up writing code, invest in **small batches, good automated testing and a strong platform**, and watch the instability metrics closely.

## Worked example

A team deploys once a fortnight, with a lead time of about ten days and a change fail rate that feels high. It moves to trunk-based development with smaller pull requests and adds automated tests to the pipeline. Over the next quarter it deploys several times a week, lead time drops to a couple of days, and change fail rate falls too, because each change is smaller and easier to check. Nobody compared the team with anyone else; it compared itself with last quarter.

## Try it

1. Pick one service you work on.
2. From your CI/CD history, count production deployments in the last 30 days.
3. For the last five changes, measure commit time to production time; take the median.
4. Count how many of those deployments needed a hotfix or rollback.
5. Write the numbers down and measure again in a month.

## Common mistakes

- Ranking teams by their DORA numbers.
- Making a metric a target, then rewarding people for gaming it.
- Measuring lead time from ticket creation instead of commit, or mixing the two.
- Reporting throughput without instability.
- Collecting the metrics and never discussing them in retrospectives.

## Key terms

- **DORA**: DevOps Research and Assessment, a research programme on software delivery, part of Google Cloud.
- **Change lead time**: time from commit to running in production.
- **Change fail rate**: share of deployments that cause a failure.
- **Rework rate**: share of deployments that are unplanned fixes for user-facing problems.
- **Goodhart's law**: when a measure becomes a target, it stops being a good measure.
