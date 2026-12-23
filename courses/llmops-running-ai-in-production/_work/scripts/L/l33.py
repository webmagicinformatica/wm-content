import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.33"
TITLE = "Releasing model and prompt changes: shadow tests, canaries and A/B tests"
notes = r'''
# Releasing model and prompt changes: shadow tests, canaries and A/B tests

The new prompt, `answer_v2`, passed the eval suite in CI with a better score than v1. Should it go to every user right now? Your eval set has a few dozen cases; production has thousands of questions a day, many of a kind nobody wrote down. Offline evals are the first gate, not the last. Releasing a prompt or model change safely means exposing it to real traffic in steps, measuring, and keeping a fast way back.

## The steps

1. **Offline evals** in CI: the change must pass the gate.
2. **Shadow test**: the new version sees real traffic, but users never see its answers.
3. **Canary**: a small share of real users get the new version.
4. **Widen** in steps, or **roll back**.
5. Optionally, an **A/B test** to measure user outcomes.

## Shadow testing

Send a copy of live requests to the new version alongside the current one. Users get only the current version's answer. You compare:

- online eval scores (judge and code checks) for both versions on the same questions;
- latency and time to first token;
- cost per request (tokens);
- format errors and guardrail blocks.

Shadow tests catch problems with no user impact, but they double the model cost for the shadowed share, and they can't measure how users react. Never shadow actions with side effects: a shadowed agent must not send emails or change data.

## Canary releases

A **canary** gives the new version to a small share of real users, for example 5%, and compares it with the rest:

- same metrics as the shadow test, split by version;
- plus user signals: thumbs up or down, rephrasing, escalations;
- clear thresholds decided in advance: widen if quality, latency, errors and cost stay within bounds; roll back if not.

Keep assignment **sticky** per user, so one person doesn't see answers change style between messages.

## A/B tests

Canaries look for harm. **A/B tests** look for a winner on user outcomes: resolution rate, positive feedback, fewer escalations, conversions. They need enough traffic and enough time for the difference to be statistically significant, and one primary metric chosen in advance. For a small helpdesk, a careful canary is often all you can measure; A/B tests suit high-traffic features.

| | Shadow test | Canary | A/B test |
|---|---|---|---|
| Users see new version | No | A small share | A planned share |
| Main question | Is it safe and how does it score? | Does it cause harm? | Does it improve outcomes? |
| Measures user reaction | No | Some | Yes, with statistics |

## Feature flags make it switchable

Store the prompt version and model per user group in a **feature flag** or runtime config, not in code. Then:

- the canary share changes in seconds;
- rollback is a flag change, not a redeploy;
- you can target internal users first.

```python
import hashlib

def prompt_version_for(user_id: str, canary_percent: int) -> str:
    bucket = int(hashlib.sha256(user_id.encode()).hexdigest(), 16) % 100
    return "answer_v2" if bucket < canary_percent else "answer_v1"
```

Hashing the user id gives each user a stable bucket, so assignment is sticky.

## Record the version everywhere

Put the prompt version, request model and response model on every trace, metric and log line. Without that, you can't split the dashboards by version, and the comparison isn't clean. With it, the canary dashboard is just your usual dashboard grouped by `prompt_version`.

## Worked example

The helpdesk releases `answer_v2`:

| Step | Result |
|---|---|
| CI evals | v2 12/12, v1 10/12 |
| Shadow 20% for a day | Judge pass rate 91% vs 88%; p95 latency similar; cost per request about 10% higher (longer answers) |
| Canary 5% for three days | Thumbs-down rate unchanged; refusals of off-topic questions up, as intended |
| Widen to 50%, then 100% | Kept; v1 stays available behind the flag for a week |

All numbers are illustrative.

## Try it

1. For your next prompt change, write the canary thresholds for quality, latency, errors and cost before you start.
2. Implement sticky assignment with a hash of the user id.
3. Check that your traces carry the prompt version, so you can split the dashboard by it.
4. Practise a rollback by changing the flag and timing how long it takes.

## Common mistakes

- Shipping to 100% because the offline evals passed.
- Shadowing an agent that performs real actions.
- Deciding canary thresholds after seeing the numbers.
- Non-sticky assignment, so users see answers change between messages.
- Prompt versions baked into code, so rollback needs a deploy.

## Key terms

- **Shadow test**: running a new version on copies of live requests without showing its output.
- **Canary**: releasing to a small share of users and comparing with the rest.
- **A/B test**: a controlled experiment that measures user outcomes between versions.
- **Feature flag**: runtime configuration that switches behaviour per user group.
- **Sticky assignment**: a user always gets the same version during a test.
'''
lines = [
 ("t1","title","The new prompt, version two, passed the evals in CI with a better score than version one. Should it go to every user right now?"),
 ("t2","title","Your eval set has a few dozen cases. Production has thousands of questions a day, many of a kind nobody wrote down. Offline evals are the first gate, not the last."),
 ("p1","steps","Here's the path. Offline evals first. Then a shadow test, where the new version sees real traffic but users never see its answers."),
 ("p2","steps","Then a canary, where a small share of real users get the new version. Then widen in steps, or roll back. And optionally, an A/B test to measure user outcomes."),
 ("s1","shadow","In a shadow test, a copy of each live request goes to the new version as well. Users get only the current version's answer."),
 ("s2","shadow","You compare online eval scores on the same questions, plus latency, cost per request, format errors and guardrail blocks."),
 ("s3","shadow","Shadow tests cost extra model calls and can't show how users react. And never shadow actions with side effects: a shadowed agent must not send emails or change data."),
 ("c1","canary","A canary gives the new version to a small share of real users, say five percent, and compares it with everyone else on quality, latency, errors and cost, plus feedback and escalations.", {"cap":"A canary gives the new version to a small share of real users, say 5%, and compares it with everyone else on quality, latency, errors and cost, plus feedback and escalations."}),
 ("c2","canary","Decide the thresholds before you start: widen if the numbers stay within bounds, roll back if not. Deciding after you see the numbers invites wishful thinking."),
 ("c3","canary","A/B tests ask a different question. Canaries look for harm; A/B tests look for a winner on user outcomes, such as resolution rate. They need enough traffic and time to be statistically significant."),
 ("c4","canary","For a small helpdesk, a careful canary is often all you can measure. A/B tests suit high-traffic features, with one primary metric chosen before the test starts."),
 ("f1","flags","To make all this fast, keep the prompt version and model in a feature flag or runtime config, not in code. Then the canary share changes in seconds, and rollback is a flag change."),
 ("f2","flags","This function hashes the user id into one of a hundred buckets."),
 ("f3","flags","Users in buckets below the canary percentage get version two; everyone else gets version one. Because the hash is stable, assignment is sticky, so a user doesn't see answers change style between messages."),
 ("v1","flags","And record the prompt version and model on every trace and metric. Then the canary dashboard is just your usual dashboard, grouped by prompt version."),
 ("v2","flags","Without the version on your telemetry, you can't separate the two groups, and the comparison is guesswork. You can also point the flag at internal users first, before any customer sees the change."),
 ("w1","example","Here's how the helpdesk released version two. In CI, it passed twelve of twelve cases against version one's ten.", {"cap":"Here's how the helpdesk released version 2. In CI, it passed 12 of 12 cases against version 1's 10."}),
 ("w2","example","A one-day shadow test on a fifth of traffic showed a slightly higher judge pass rate, similar latency, and about ten percent higher cost from longer answers.", {"cap":"A one-day shadow test on a fifth of traffic showed a slightly higher judge pass rate, similar latency, and about 10% higher cost from longer answers."}),
 ("w3","example","A three-day canary at five percent showed no change in thumbs down, and more polite refusals of off-topic questions, as intended. So the team widened to half, then everyone, with version one kept behind the flag for a week. The numbers are illustrative.", {"cap":"A three-day canary at 5% showed no change in thumbs down, and more polite refusals of off-topic questions, as intended. So the team widened to half, then everyone, with version 1 kept behind the flag for a week. The numbers are illustrative."}),
 ("q1","quiz","Quick question. You want to try a new agent prompt on live traffic without users ever seeing its output. The agent can send emails. Is a shadow test safe as is?"),
 ("q2","quiz","No. A shadowed agent would still send real emails. Shadow only the model's decisions, with tools stubbed out, or use a small canary instead."),
 ("r1","recap","So, release in steps: offline evals, a shadow test, a canary with thresholds set in advance, then widen or roll back."),
 ("r2","recap","Use A/B tests for user outcomes when you have enough traffic and time."),
 ("r3","recap","Keep versions in sticky feature flags for fast rollback, and record the version on every trace and metric."),
 ("o1","outro","Next, we'll look at operating agents in production: step limits, approvals and replay."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Real traffic in steps, with a fast way back"]},
 {"id":"steps","template":"diagram","title":"The release path",
  "items":["Offline evals -> Shadow test","Shadow test -> Canary 5%","Canary 5% -> Widen or roll back","Widen or roll back -> A/B test: optional"],
  "cues":[("p1","offline"),("p1","shadow"),("p2","canary"),("p2","widen")]},
 {"id":"shadow","template":"bullets","title":"Shadow tests",
  "items":["Copy of live requests to **new version**","Compare **scores**, latency, **cost**","**No side effects**: stub out actions"],
  "cues":[("s1","copy"),("s2","compare"),("s3","never")]},
 {"id":"canary","template":"compare","title":"Canary vs A/B test",
  "items":["Canary | A/B test","Looks for harm | Looks for a winner","Small share of users | Planned split","Thresholds set in advance | Needs statistical significance"],
  "cues":[("c1","canary"),("c2","thresholds"),("c3","A/B")]},
 {"id":"flags","template":"code","title":"Sticky assignment with a flag","language":"python",
  "code":"import hashlib\n\ndef prompt_version_for(user_id: str, canary_percent: int) -> str:\n    bucket = int(hashlib.sha256(user_id.encode()).hexdigest(), 16) % 100\n\n    return \"answer_v2\" if bucket < canary_percent else \"answer_v1\"",
  "items":["Rollback is a **flag change**","**Version** on every trace"],
  "cues":[("f2","hashes"),("f3","buckets")]},
 {"id":"example","template":"bullets","title":"Releasing answer_v2",
  "items":["CI evals: **12/12** vs 10/12","Shadow: similar latency, **higher cost**","Canary **5%**: no harm, then widen"],
  "cues":[("w1","twelve"),("w2","shadow"),("w3","canary")]},
 {"id":"quiz","template":"quiz","title":"Shadow-testing an agent prompt that can send emails. Safe as is?",
  "items":["Yes, users never see the output","No, it would still send real emails","Yes, if the canary share is small","Only during office hours"],"answer":"B",
  "cues":[("q2","real")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Evals, **shadow**, **canary**, widen or roll back","**A/B tests** for user outcomes","Sticky **flags**; version on every trace"],
  "cues":[("r1","shadow"),("r2","outcomes"),("r3","flags")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: operating agents in production"]},
]
yt = {"summary":"Passing offline evals is the first gate for a prompt or model change, not the last. This lesson shows how to release in steps with shadow tests, canaries and A/B tests, what each one measures, how sticky feature flags make rollback take seconds, and why the version must be recorded on every trace and metric.",
      "hashtags":["LLMOps","Deployment"],
      "tags":["shadow testing LLM","canary release prompt","A/B testing LLM","feature flags","prompt rollout","model upgrade release","sticky assignment","LLM release","LLMOps"]}
build(KEY, notes, "Shadow tests, canaries, A/B tests and flags", lines, scenes, yt, "llmops-release-changes")
