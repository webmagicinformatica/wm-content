# Toil: measuring it and automating it away

Every Monday, someone on your team spends two hours rotating log files by hand on a dozen servers. Every few days, someone restarts a worker that got stuck. Every new customer needs a ticket to create their account settings. None of it is hard, and none of it ever ends. That work has a name in SRE: **toil**. Left alone, it grows until the team has no time for anything else.

## What toil is

Google's SRE book describes toil as work that is:

- **Manual**: a person has to do it.
- **Repetitive**: you do it again and again.
- **Automatable**: a machine could do it.
- **Tactical**: it reacts to something rather than following a plan.
- **Without enduring value**: the service is no better afterwards.
- **Growing linearly with the service**: more traffic, more customers or more servers means more of it.

Restarting a stuck worker by hand is toil. Fixing the bug that makes it stick is engineering.

## What isn't toil

Not all unpleasant work is toil:

| Work | Toil? | Why |
|---|---|---|
| Restarting a stuck process every night | Yes | Manual, repetitive, no lasting value |
| Planning meetings, writing reviews | No | Overhead, not toil |
| Designing a new deployment pipeline | No | Project work with lasting value |
| Debugging a new kind of incident | No | Needs judgment; you learn something |
| Answering the same "how do I deploy?" question weekly | Yes | Repetitive; solvable with docs or self-service |

Necessary is not the same as valuable. Some toil has to be done today; the goal is that less of it is needed tomorrow.

## Measure it before you fight it

Feelings about toil are unreliable. Measure it for two to four weeks:

- **Tag tickets and interrupts** as toil or not toil, with the time spent.
- **Count pages** that needed a manual action, and manual deploys or data fixes.
- **Survey the team**: which tasks feel most repetitive?
- **Report toil as a share of time** for the team.

Google aims to keep operational work, including toil and on-call, at no more than about **50%** of an SRE's time. If you are above that, toil reduction becomes the top project.

## Prioritise

Score each toil task:

```text
priority ≈ how often × how long it takes × risk of human error
```

A five-minute task done fifty times a week beats a two-hour task done once a quarter. And a task where a typo can take down production deserves automation even if it is rare.

## The automation ladder

You rarely go from manual to fully automatic in one step. Climb a ladder:

1. **Documented procedure**: a clear runbook anyone can follow.
2. **Script**: the runbook's steps in code, run by a person.
3. **Self-service tool with guardrails**: other teams run it themselves, safely, through a portal, a chat command or a pipeline.
4. **Fully automatic**: a scheduled job or event trigger runs it with nobody involved.
5. **Self-healing**: a controller or operator watches the system and fixes the condition continuously, like a Kubernetes controller restoring replicas.

Each rung is useful on its own, and each one makes the next easier.

## Often the best fix is removing the need

Before automating a task, ask why it exists:

- Fix the bug that makes the worker get stuck.
- Change the default so the setting is right from the start.
- Let teams do it themselves through the platform, so it is no longer anyone's interrupt.

## Automation is software too

Automation can hide problems: a script that restarts a leaking service every hour keeps it alive and hides the leak. Automation that is too clever becomes its own source of incidents. Give automation an owner, tests, logs, alerts when it fails, and a way to turn it off.

## Try it

1. For one week, write down every repetitive operational task you or your team does, with the time spent.
2. Mark which ones match all the toil properties.
3. Score them by frequency, time and risk, and pick the top one.
4. Decide which rung of the ladder it should climb to next.

## Common mistakes

- Calling all unpleasant work toil, including planning and learning.
- Automating a task that should be removed.
- Writing automation with no owner, tests or logs.
- Never measuring, so toil quietly grows past half of the team's time.

## Key terms

- **Toil**: manual, repetitive, automatable, tactical work with no lasting value that grows with the service.
- **Overhead**: necessary work that isn't operational, such as meetings and planning.
- **Self-service**: a task other teams can do themselves, safely.
- **Self-healing**: automation that detects and fixes a condition continuously.
