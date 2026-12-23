# Incident response for AI features: outages, bad answers and runaway cost

At 14:10 an alert fires: the helpdesk's online quality score has dropped sharply. Nothing is down. Latency is normal. Error rates are flat. But the assistant has started telling users that exported notes are deleted after 30 days, which is not true. This is an incident, even though every server is healthy. AI features fail in ways that classic incident response wasn't designed for, so you need to prepare different levers in advance.

## Three kinds of AI incident

| Kind | Typical causes | How you notice |
|---|---|---|
| **Availability** | Provider outage, rate limits, timeouts, a crashed inference server | Errors, timeouts, fallback rate, latency SLO burn |
| **Quality** | Wrong, harmful or off-brand answers, often after a prompt, model or data change | Online eval scores, feedback, support tickets, social media |
| **Cost** | An agent loop, a bug that sends huge prompts, abuse of a public endpoint | Token and spend metrics, budget alerts, provider bills |

Each needs its own detection and its own levers. Quality incidents are the hardest: there is no error, and the first signal may be a screenshot from a user.

## Levers prepared in advance

During an incident you don't have time to write code. The levers must already exist, be tested and be documented:

- **Switch to the fallback model** (or another provider) through config or the gateway.
- **Roll back the prompt version** to the last known good one: a config change, not a code deploy.
- **Turn the feature off with a flag**, showing users a polite message or a link to human support.
- **Tighten rate limits** or per-user quotas.
- **Block an abusive key, user or IP range**.

Mitigate first, investigate second. Rolling back a prompt takes seconds; understanding why it failed can take hours.

## Quality incidents: find the change

Most quality incidents follow a change. Look for it:

1. **Compare traces** from before and after the drop: same kinds of question, different answers.
2. **Check versions** on the traces: prompt version, request and response model. A new response model with no change on your side means the provider moved an alias.
3. **Check the source documents**: was a help article edited, removed or duplicated? Did retrieval change?
4. **Check recent deploys** of code, config and retrieval data.

Recording prompt and model versions on every trace, as covered with tracing, is what makes this fast.

## Worked example

The 14:10 alert:

- 14:10: alert on online quality score drop for the "export" topic.
- 14:14: on-call compares traces before and after 13:30. Bad answers all show prompt version `answer_v7`, deployed at 13:25; good answers show `answer_v6`.
- 14:16: on-call rolls back the prompt version to `answer_v6` in config.
- 14:40: the quality score for "export" recovers.
- Next day: the blameless review finds that v7 shortened the rule "answer only from the articles". The team adds five eval cases about export and retention, and makes the eval gate require the export tag to pass.

## Runbooks per alert

Every alert links to a short runbook:

```markdown
## Alert: HelpdeskFallbackRateHigh
Means: over 20% of answers came from the fallback model for 10 minutes.
First checks:
1. Primary model health: Ollama or provider status, error logs
2. Latency, timeouts and 429s on the primary model
3. Recent model, config or gateway changes
Levers: keep fallback on; tighten per-user limits; turn off /triage with its flag
Call: platform on-call; the provider's support for hosted models
```

Keep the provider's support contact and status page in the runbook, and know your support plan before you need it.

## Communicate

Tell people early and plainly: an internal incident channel with one person in charge, regular short updates, and a status message for users if they are affected. For a quality incident, say what was wrong and whether users should re-check answers they received.

## Blameless review, and learning that sticks

After the incident, hold a **blameless** review: focus on how the system allowed the failure, not on who made the change. For AI features, every review should leave behind:

- **new eval cases** that reproduce the failure, so the CI gate catches it next time;
- **new or better alerts** if detection was slow;
- a check that the levers worked as expected, and a fix for any that didn't.

## Try it

1. For a feature you know, write one example incident of each kind: availability, quality and cost.
2. For each, name the lever you would pull first and check that it exists today.
3. Write a runbook for one alert in the format above.
4. Decide which eval cases your last real incident should have produced.

## Common mistakes

- Treating a quality problem as "not an incident" because nothing is down.
- Levers that exist only in theory and have never been tested.
- Prompt changes that need a full code deploy to roll back.
- Investigating root cause before mitigating.
- Reviews that end without new eval cases or alerts.

## Key terms

- **Quality incident**: users get wrong or harmful answers while systems look healthy.
- **Lever**: a prepared, tested way to change behaviour quickly (flag, rollback, fallback).
- **Runbook**: what an alert means, the first checks, the levers and who to call.
- **Blameless review**: a post-incident review focused on systems, not people.
