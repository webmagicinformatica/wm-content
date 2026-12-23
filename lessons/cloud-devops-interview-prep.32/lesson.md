# Behavioural questions in DevOps: on-call, failures, conflict and learning

An SRE interviewer asks, "Tell me about the worst outage you were part of." Another asks, "Describe a time you disagreed with a developer about a release." These are not trick questions. DevOps, SRE and platform work happens close to production and between teams, so interviewers want to know how you behave when something breaks or people disagree.

## The themes DevOps interviews come back to

Behavioural questions for these roles tend to fall into a few groups:

- **Failures and outages**: an incident, or a mistake you made.
- **On-call and pressure**: staying calm, communicating and handing over.
- **Disagreement**: with a developer, a manager or another team.
- **Automation and improvement**: a manual task you made better.
- **Learning fast**: a tool you had to pick up quickly.
- **Distributed teams and documentation**: working across locations and time zones, and writing things down.

Answer each one with STAR (situation, task, action, result), with most of the time on what you did. Your story bank should have at least one story for each group.

## "Tell me about an outage or a mistake"

This is the most common question in SRE and DevOps rounds. A good answer has three parts:

1. **Own it.** Say clearly what happened and, if it was your mistake, say so. Do not blame a colleague or "the system".
2. **The fix.** Explain what you did to restore service first (roll back, restart, fail over) and how you then found the cause.
3. **What you changed.** The part interviewers care about most: a test, an alert, a runbook step or a pipeline check that stops it happening again.

This follows the blameless idea from postmortems: look at the system and process, not at who to blame.

If you have no work incident, use the postmortem you wrote for your portfolio app. You stopped the app container on purpose, watched Prometheus (and your dashboard, if you built it) show it down, restored it and wrote up the timeline. Say honestly that it was a practice incident in your own project. Interviewers respect an honest lab story more than an invented production one.

## On-call and pressure

Questions like "How do you handle being paged at night?" or "Tell me about a stressful incident" check three things:

- **Staying calm**: you follow a method, such as checking the runbook, mitigating first and finding the root cause later.
- **Communicating**: you post short, regular updates for the people affected, even when the update is "still investigating".
- **Handing over**: at the end of a shift or when someone else takes over, you write down what you know, what you tried and what is still open.

If you have never been on call, say so, then describe how you would approach it and point to the runbook you wrote.

## Disagreeing with a developer or manager

"Tell me about a time you disagreed with a developer" is a test of maturity, not of who was right. A strong answer uses:

- **Data**: facts instead of opinions, such as failed pipeline runs, error rates or a test result.
- **Empathy**: you understood why the other person wanted what they wanted, for example a deadline.
- **A shared goal**: you framed the discussion around what you both wanted, such as a safe release on time.

End with the outcome, and it is fine if you did not get your way. Saying "we agreed to try their approach, and I added an alert so we would see problems early" shows you can disagree and still commit to the team's decision.

## Automation and improvement

"Tell me about a manual task you automated" is a natural question for DevOps roles. Describe the task before, what you built, and what changed. Your portfolio pipeline is a good example: building and pushing the image by hand became a GitHub Actions workflow that runs the tests on every pull request and publishes a tagged image to GitHub Container Registry. Describe the improvement in words unless you measured it.

## Learning fast

"How do you learn a new tool?" or "Tell me about something you learned quickly" checks how you approach the unknown. A good story names the tool, how you learned it (official documentation, a small experiment, asking someone), and what you built with it. Adding Prometheus and Grafana to your project with Docker Compose works well here.

## Distributed teams and documentation

Remote and global teams are common, so expect "How do you work with people in other time zones?" Talk about clear written updates, overlapping hours for live discussion, and decisions recorded where everyone can find them. For documentation questions, point to real examples: your project README, your runbook and your postmortem.

## Worked example: five questions, five outlines

| Question | Story source | STAR outline |
|---|---|---|
| An outage or mistake | Portfolio postmortem | App down; I restored it, wrote the timeline, added two action items |
| Pressure | Broken pipeline before a demo | Tests failing; I read the first error, fixed it, told the team |
| Disagreement | Group project | Teammate wanted to skip tests; I showed failed runs, we agreed on a quick test job |
| Automation | Portfolio pipeline | Manual builds; I wrote a workflow that tests, builds and publishes |
| Learning fast | Monitoring stack | New to Prometheus; I read the docs, added `/metrics`, built a dashboard |

## Try it

1. Write one question from each theme above at the top of a page.
2. For each, choose a story from your work, studies or portfolio project.
3. Write a four-line STAR outline for each, with the action as the longest line.
4. Tell the outage story out loud in about two minutes, and make sure it ends with what you changed.

## Common mistakes

- **Blaming someone else** for an outage or mistake.
- **Stopping at the fix** without saying what you changed to prevent a repeat.
- **Telling a disagreement story where you "won"** and the other person was simply wrong.
- **Inventing production experience.** An honest project story is better.
- **No written communication** in on-call or remote answers: interviewers listen for updates and handovers.

## Key terms

- **On-call**: being the person responsible for responding to alerts during a set period.
- **Mitigation**: restoring service quickly, before the root cause is known.
- **Handover**: passing what you know about an open issue to the next person.
- **Blameless**: looking at systems and processes rather than blaming people.
