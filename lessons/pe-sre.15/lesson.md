# Blameless postmortems: timeline, contributing factors and action items

An engineer ran a database command against production instead of staging, and checkout was down for forty minutes. The first draft of the postmortem says: "Root cause: human error. Action: engineer to be more careful." Six months later, a different engineer makes the same mistake. Nothing was learned, because the question asked was "who?" instead of "how did our system make this so easy to do?"

## When to write one

Write a postmortem for:

- every **SEV1** and **SEV2** incident;
- any **data loss**;
- any incident where on-call had to **intervene by hand** (a rollback, a manual fix);
- a **long time to detect** (users noticed before your alerts did);
- any incident a stakeholder or team member **asks** to review.

Many teams also use an error budget trigger: any incident that uses more than a set share of the budget gets one.

## What blameless means

A blameless postmortem assumes that **everyone acted reasonably with what they knew at the time**. People don't come to work to break things. If a reasonable person made a mistake, the system around them (tools, defaults, alerts, documentation, time pressure) made that mistake easy or likely. Blameless doesn't mean "nobody is responsible": teams are still responsible for fixing the system.

Blame has a cost: if people fear punishment, they hide details, and you lose exactly the information you need to stop the next incident. This is why aviation accident investigations focus on causes, not culprits.

## The parts of a postmortem

| Section | What it contains |
|---|---|
| Summary | Two or three sentences anyone can read |
| Impact | Who was affected, how many, for how long, error budget used, data affected |
| Timeline | Timestamped events from the first sign to resolution |
| Detection | How you found out, and how long it took |
| Response | What was tried, what worked, how long mitigation took |
| Contributing factors | The conditions that together led to the incident |
| What went well | Things to keep doing |
| Where we got lucky | Things that could easily have made it worse |
| Action items | Owned, dated, tracked work |
| Lessons | What others can learn from it |

## Contributing factors, not one root cause

Complex systems rarely fail for a single reason. In the opening example:

- the production and staging consoles **look identical**;
- the engineer had **write access to production** for a routine read task;
- the command had **no confirmation step** for destructive operations;
- the **backup restore** had never been practised, so recovery took longer.

Remove any one of these and the incident is smaller or doesn't happen. "Human error" is where an investigation **starts**, not where it ends: ask why the error was possible and why it was so costly. Some teams use "five whys"; it helps, but follow several branches, not one chain.

## Action items that change things

Good action items are:

- **specific** ("add a red banner and a confirmation prompt to production consoles"), not vague ("be more careful");
- **owned** by a named team or person;
- **dated** and **tracked** in the normal backlog, with a priority;
- aimed at a **class** of failure where possible.

Prefer actions in this order of strength: **eliminate** the hazard (remove standing write access), **guard** against it (confirmation prompts, policies), **detect** it faster (better alerts), **mitigate** it (practised restores), and only then **document** it. Tag each action as prevent, detect, mitigate or process.

## The review meeting

Hold a postmortem review within a week or so. Walk through the timeline together and invite the people involved to tell the story in their own words: what they saw, what they thought, why the action made sense at the time. The facilitator keeps it safe: no "why didn't you just...", no blame in wording.

## Learning across incidents

One postmortem teaches one lesson. Many postmortems together show patterns:

- **tag** incidents by service, trigger (deploy, config, dependency, capacity) and contributing factor;
- **review themes** every quarter;
- **share** postmortems widely, including good ones from other teams;
- **check action items** actually get done.

Useful measures are **time to detect**, **time to mitigate** and **repeat incidents**. The raw count of incidents is a poor measure: better detection and a healthier reporting culture often *raise* it.

## Try it

1. Take a recent incident (or a game day) and write its timeline.
2. List at least three contributing factors, none of which is "human error".
3. Write four action items, each specific, owned, dated and tagged.

## Common mistakes

- Stopping at "human error" or a single root cause.
- Action items like "be more careful" or "add more monitoring".
- Writing the postmortem, then never checking the actions are done.
- Keeping postmortems private, so other teams repeat the same incident.

## Key terms

- **Postmortem**: a written review of an incident, focused on learning.
- **Blameless**: assuming people acted reasonably and fixing the system, not the person.
- **Contributing factor**: one of the conditions that together caused an incident.
- **Action item**: owned, dated work that reduces the chance or impact of a repeat.
