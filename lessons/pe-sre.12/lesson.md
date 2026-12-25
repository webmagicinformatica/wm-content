# The incident lifecycle: detect, triage, declare and set severity

At 10:40 an engineer notices that some customers can't log in. She thinks it's probably a small glitch and starts debugging on her own. At 11:30 support has a hundred tickets, a manager asks in chat what's going on, three people are investigating the same thing in different directions, and nobody has told customers anything. The problem wasn't the bug. It was that nobody declared an incident.

## What an incident is

An **incident** is unplanned work to restore or protect service for users. It can start from:

- an **alert**, ideally an SLO burn-rate alert;
- **customers** or the support team;
- an **engineer** who notices something odd;
- a **security** signal, such as a leaked credential.

Not every bug is an incident. If users aren't affected and won't be soon, it's a normal ticket.

## The lifecycle

1. **Detect**: something or someone notices a problem.
2. **Triage**: decide quickly how bad it is and who needs to know.
3. **Declare**: make it an official incident, with a channel and roles.
4. **Mitigate**: stop the user impact, often before you know the cause.
5. **Resolve**: impact gone and stable, monitoring watching.
6. **Learn**: a postmortem and follow-up actions.

## Triage questions

Spend a few minutes, not an hour, on:

- **Who** is affected, and **how many**?
- **Since when**? Is it getting **worse**?
- What **changed** recently: deploys, configuration, feature flags, infrastructure, a dependency?
- Is any **data** at risk?

## Declare early and cheaply

Declaring an incident should be one command or one button, for example `/incident declare` in a chat tool connected to an incident tool. Declaring automatically:

- opens a dedicated **channel**;
- pages the right **people** for the service;
- starts the **timeline**;
- sets the first **status update** reminder.

The rule is simple: **if in doubt, declare**. Downgrading or closing an incident that turned out to be small costs a few minutes. A late declaration costs coordination, customer trust and often a longer outage.

## Severity levels

Severity is set by **user impact**, not by cause or by how interesting the bug is. A common scale:

| Severity | Example impact | Response |
|---|---|---|
| **SEV1** | Major outage, data loss or security breach; most users affected | Page incident commander and responders now; leaders informed; updates every 30 minutes; public status page |
| **SEV2** | Significant degradation; a key journey broken for some users | Page the owning team and an incident commander; updates every 30 to 60 minutes |
| **SEV3** | Minor impact or a workaround exists | Owning team handles it in working hours; internal updates |

Each organisation writes its own scale, but every level should say **who joins**, **how often you update** and **whether leaders and customers are told**. You can raise or lower severity as you learn more.

## Security incidents

Security incidents follow the same shape, with two differences: bring in the **security team early**, and **protect evidence** (logs, disk snapshots) before you change things. Keep their details in a restricted channel.

## Write it down as you go

Keep a timestamped **timeline** from the first minute: what was seen, what was decided, what was done and by whom. Many incident tools record chat messages and commands automatically. The timeline helps responders who join late and becomes the backbone of the postmortem.

## Try it

1. Write your team's severity scale with three levels, each with an example, who joins and the update cadence.
2. Decide how anyone can declare an incident in one step.
3. Write a timeline entry format: time, who, what happened or what was done.

## Common mistakes

- Debugging alone for an hour before telling anyone.
- Setting severity by how hard the bug is, not by user impact.
- Waiting until the cause is known before declaring.
- Losing the timeline in scattered direct messages.

## Key terms

- **Incident**: unplanned work to restore or protect service for users.
- **Triage**: a quick assessment of impact, scope and urgency.
- **Declare**: officially start incident response, with a channel and roles.
- **Severity**: a level, based on user impact, that sets how people respond.
- **Timeline**: the timestamped record of what happened during an incident.
