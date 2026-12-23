import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.24"
TITLE = "Incident response for AI features: outages, bad answers and runaway cost"
notes = r'''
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
'''
lines = [
 ("t1","title","At ten past two, an alert fires. Nothing is down, latency is normal and errors are flat. But the helpdesk has started telling users that exported notes are deleted after thirty days, which isn't true.", {"cap":"At 14:10, an alert fires. Nothing is down, latency is normal and errors are flat. But the helpdesk has started telling users that exported notes are deleted after 30 days, which isn't true."}),
 ("t2","title","That's an incident, even though every server is healthy. AI features fail in ways classic incident response wasn't built for, so you prepare different levers in advance."),
 ("k1","kinds","AI incidents come in three kinds. Availability incidents look familiar: a provider outage, rate limits, timeouts, or a crashed inference server."),
 ("k2","kinds","Quality incidents are wrong, harmful or off-brand answers, often after a prompt, model or data change. There is no error, and the first signal may be a screenshot from a user."),
 ("k3","kinds","Cost incidents are an agent stuck in a loop, a bug that sends huge prompts, or abuse of a public endpoint. You notice them in token and spend metrics, if you have them."),
 ("v1","levers","During an incident there's no time to write code, so the levers must already exist and be tested. First, switch to the fallback model or another provider through config."),
 ("v2","levers","Second, roll back the prompt version, a config change that takes seconds. Third, turn the feature off with a flag and point users to human support."),
 ("v3","levers","Fourth, tighten rate limits or quotas. And fifth, block an abusive key or user."),
 ("v4","levers","The rule is mitigate first, investigate second. Rolling back takes seconds; understanding why can take hours."),
 ("e1","timeline","Back to the alert. At fourteen past two, on-call compares traces from before and after the drop. Every bad answer shows prompt version seven, deployed at twenty-five past one.", {"cap":"Back to the alert. At 14:14, on-call compares traces from before and after the drop. Every bad answer shows prompt version 7, deployed at 13:25."}),
 ("e2","timeline","Two minutes later, they roll the prompt back to version six in config. By twenty to three, the quality score for export questions has recovered.", {"cap":"Two minutes later, they roll the prompt back to version 6 in config. By 14:40, the quality score for export questions has recovered."}),
 ("e2b","timeline","The next day, the review found that version seven had shortened the rule to answer only from the articles. The team added five eval cases about export and made that tag a required pass in the gate."),
 ("e3","timeline","Finding the change is the core of a quality incident. Check prompt and model versions on the traces, the source documents, and recent deploys of code and data."),
 ("e4","timeline","If the response model changed while you changed nothing, the provider moved an alias. Versions on every trace make this a two minute search."),
 ("b1","runbook","Every alert needs a short runbook. It says what the alert means, here that over a fifth of answers came from the fallback model."),
 ("b2","runbook","Then the first three checks: the primary model's health, its latency and rate limits, and recent changes."),
 ("b3","runbook","Then the levers, and who to call, including the provider's support. Know your support plan before you need it."),
 ("b4","runbook","Communicate early and plainly too: one person in charge, short regular updates, and a status message for users. For a quality incident, say whether users should re-check answers."),
 ("b5","runbook","Keep the provider's status page and support contact in the runbook itself, so nobody searches for them at two in the morning."),
 ("w1","review","Afterwards, hold a blameless review. Focus on how the system allowed the failure, not on who made the change."),
 ("w2","review","Every AI incident review should leave behind new eval cases that reproduce the failure, so the CI gate catches it next time."),
 ("w3","review","Add better alerts if detection was slow, and fix any lever that didn't work as expected."),
 ("q1","quiz","Quick question. Answers turned wrong an hour after a prompt release. Errors and latency are normal. What do you do first?"),
 ("q2","quiz","Roll back to the previous prompt version to stop the harm, then investigate. Mitigation comes before root cause."),
 ("r1","recap","So, AI incidents are about availability, quality or cost, and quality incidents happen while everything looks healthy."),
 ("r2","recap","Prepare and test levers in advance: fallback, prompt rollback, feature flag, rate limits and blocking."),
 ("r3","recap","Find the change through versions on traces, keep a runbook per alert, and turn every incident into eval cases."),
 ("o1","outro","Next, we'll look at token economics: where the money goes."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Prepare the levers before you need them"]},
 {"id":"kinds","template":"bullets","title":"Three kinds of AI incident",
  "items":["**Availability**: outages, limits, timeouts","**Quality**: wrong or harmful answers","**Cost**: loops, huge prompts, abuse"],
  "cues":[("k1","availability"),("k2","quality"),("k3","cost")]},
 {"id":"levers","template":"bullets","title":"Levers prepared in advance",
  "items":["Switch to the **fallback model**","**Roll back** the prompt version","**Feature flag** off","**Tighten** limits, **block** a key"],
  "cues":[("v1","fallback"),("v2","roll"),("v2","flag"),("v3","tighten")]},
 {"id":"timeline","template":"diagram","title":"A quality incident, minute by minute",
  "items":["14:10 alert -> Compare traces: quality drop","Compare traces -> Prompt v7 found","Prompt v7 found -> Roll back to v6 -> Score recovers"],
  "cues":[("e1","compares"),("e1","version"),("e2","roll")]},
 {"id":"runbook","template":"code","title":"A runbook per alert","language":"markdown",
  "code":"## Alert: HelpdeskFallbackRateHigh\nMeans: over 20% of answers came from the fallback model for 10 minutes.\n\nFirst checks:\n1. Primary model health: Ollama or provider status, error logs\n2. Latency, timeouts and 429s on the primary model\n3. Recent model, config or gateway changes\n\nLevers: keep fallback on; tighten per-user limits; turn off /triage\nCall: platform on-call; the provider's support",
  "items":["Meaning, **checks**, **levers**, contacts","**Communicate** early and plainly"],
  "cues":[("b1","means"),("b2","checks"),("b3","levers")]},
 {"id":"review","template":"bullets","title":"Learning that sticks",
  "items":["**Blameless** review","New **eval cases** for the failure","Better **alerts**, tested **levers**"],
  "cues":[("w1","blameless"),("w2","eval"),("w3","alerts")]},
 {"id":"quiz","template":"quiz","title":"Answers turned wrong an hour after a prompt release; errors and latency normal. First step?",
  "items":["Investigate the root cause in depth","Roll back to the previous prompt","Scale up the inference servers","Wait for user complaints to grow"],"answer":"B",
  "cues":[("q2","roll")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Availability**, **quality** and **cost** incidents","Tested **levers**: fallback, rollback, flag","Versions on traces; **eval cases** after"],
  "cues":[("r1","availability"),("r2","levers"),("r3","versions")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: token economics"]},
]
yt = {"summary":"AI features can fail while every server looks healthy. This lesson covers the three kinds of AI incident (availability, quality and cost), the levers to prepare in advance such as fallback models, prompt rollback and feature flags, how to find the change behind a quality incident with versioned traces, runbooks per alert, and blameless reviews that add eval cases.",
      "hashtags":["LLMOps","IncidentResponse"],
      "tags":["AI incident response","LLM quality incident","prompt rollback","feature flags","runbook","blameless postmortem","fallback model","LLM reliability","LLMOps"]}
build(KEY, notes, "Outages, bad answers and runaway cost", lines, scenes, yt, "llmops-incidents")
