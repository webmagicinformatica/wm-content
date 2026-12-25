# Incident roles and communication: commander, operations, communications and scribe

Ten engineers join an incident call. Everyone has a theory. Two of them restart the same service at the same moment, a third changes a configuration flag without saying so, and a vice president keeps asking for an update while the people who could answer are typing commands. Nobody is in charge, so nothing is coordinated. Incident roles fix this by giving each person one job.

## Borrowed from emergency services

Fire and rescue services use the **incident command system**: one person coordinates, others act, someone handles communication. Software teams adopted the same idea because the problem is the same: under pressure, people who both debug and coordinate do both badly.

## The incident commander

The **incident commander (IC)** owns the incident from declaration to resolution. The IC:

- sets priorities ("first, stop the bleeding; we'll find the cause later");
- assigns work to named people and checks back;
- decides, when a decision is needed (roll back or not, escalate or not);
- keeps everyone's understanding current with short summaries, every 15 to 20 minutes or after any big change;
- **does not type commands or debug** themselves.

The IC doesn't have to be the most senior or most expert person. They have to be calm, organised and clear. In a long incident, the IC **hands over explicitly**: "I'm handing incident command to Ravi. Ravi, you have command." Everyone hears it.

## Operations lead and responders

The **operations lead** (sometimes called the ops or technical lead) directs the hands-on work. **Responders** investigate and change production. Two simple rules prevent collisions:

- **Say it before you do it**: "I'm going to roll back checkout to the previous version." Wait for the IC's OK on anything risky.
- **Report what you saw**, not just what you did: "Rollback done; error rate is falling."

## Communications lead and scribe

The **communications lead** keeps everyone outside the response informed: leaders, support, other teams and, through the status page, customers. They work on a **fixed cadence** ("next update at 14:30"), so stakeholders stop interrupting responders.

The **scribe** keeps the timeline: decisions, actions, findings and times. Modern incident tools record much of this automatically from the channel, so the scribe mainly adds context.

## One channel, one call, one summary

- **One incident channel** for all coordination; side conversations move there.
- **One call or bridge** for real-time talk during big incidents.
- **A pinned summary** at the top of the channel:

```text
SEV2 · Checkout errors for ~20% of users since 13:52
IC: Asha · Ops: Ravi · Comms: Meera · Scribe: bot + Tom
Status: rolling back deploy 4f2a; error rate falling
Next update: 14:30
```

## Talking to customers

Status page and customer messages follow a simple pattern:

1. **What is affected**, in user terms ("Some customers can't complete checkout").
2. **What you are doing** ("We've identified a likely cause and are rolling back a change").
3. **When the next update comes** ("Next update by 14:30 IST").

Avoid blame, guesses about the cause, and promises you can't keep ("fixed in 5 minutes"). Say when it's resolved, and later share a short summary of what happened if the impact was significant.

## Small teams

A team of three can't fill four roles. Combine them: the IC also handles communication, and the responder keeps notes. But **never skip the IC role**: even in a two-person incident, one person coordinates and one person fixes. Practise the roles in game days so they feel natural when it matters.

## Try it

1. Write the one-line responsibility of each role for your team.
2. Create a pinned-summary template and a three-part status update template.
3. In your next small incident or game day, name an IC out loud, even if it feels formal.

## Common mistakes

- The most senior engineer acting as IC and debugging at the same time.
- Making production changes without announcing them.
- Updating stakeholders only when they ask.
- Customer messages that guess at causes or promise fix times.

## Key terms

- **Incident commander (IC)**: the person who coordinates the response and makes decisions.
- **Operations lead**: the person directing hands-on investigation and changes.
- **Communications lead**: the person who updates stakeholders and customers on a cadence.
- **Scribe**: the person who keeps the incident timeline.
- **Status page**: a public or internal page showing current service status and incident updates.
