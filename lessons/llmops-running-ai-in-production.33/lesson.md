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
