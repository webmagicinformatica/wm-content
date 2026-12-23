# Demos that build trust: a story with the customer's own data

It is week 4 of the Saffron Freight pilot. On Thursday you have 30 minutes with Rajesh Nair (COO), Meera Iyer (VP Customer Support) and the team leads Priya Menon and Kunal Shah. You could open with the architecture diagram and click through every feature. Or you could open with the problem they told you about in discovery, show three real tickets, show one thing the assistant can't do, and end with a decision. Only the second one moves the pilot forward.

## Start from the problem and the metric

Open with what the audience already cares about, in their words:

> "In discovery, Meera told us agents spend about nine minutes on each 'where is my shipment?' ticket, looking in two or three systems. The goal is six minutes by week 6, without hurting CSAT. Here is where we are."

Then the numbers: median handling time for pilot agents, draft accuracy on the golden set, the share of drafts accepted, and the guardrails (CSAT, no wrong status sent). Architecture comes only if someone asks, and then in one slide.

## Use their data and their words

A redacted real ticket beats a perfect toy example. When Priya sees a ticket that looks like the ones her team handled yesterday, she believes the result. Pick tickets with the team leads, remove personal data as agreed, and use Saffron's own words ("WISMO", "hub portal", "RTO").

## A run-of-show

A **run-of-show** is the written plan for the meeting, minute by minute:

| Time | What | Who |
|---|---|---|
| 0-3 | The problem, the goal, today's ask | Meera opens, you continue |
| 3-8 | Results so far against baseline and targets | You |
| 8-12 | Moment 1: a common in-transit ticket, draft in seconds, agent approves | Priya, live in HelpDesk Cloud |
| 12-16 | Moment 2: a hard case: split shipment with a weather delay | You |
| 16-19 | Moment 3: a Hinglish ticket answered in Hinglish | Sneha's example, shown by Priya |
| 19-22 | The limits moment: a ticket the assistant escalates | You |
| 22-28 | Questions | All |
| 28-30 | The ask: decision, owner, date | Meera and you |

Decide in advance who speaks at each point. A demo where the customer's own team lead presents a moment is far more convincing than one where only the vendor talks.

## Show the limits on purpose

Include a ticket the assistant should not answer: a shipment with no scan for nine days, which policy says must go to the investigations team. Show the assistant marking it for a person instead of inventing a date. Then say what it still gets wrong and what you are doing about it. This is the moment that builds the most trust, especially with sceptics like Kunal Shah, because it shows you know where the edges are and that they are handled. A demo with no failures looks rehearsed, and people start to wonder what is being hidden.

## Rehearse and have a backup

- Rehearse the whole run-of-show at least once, with timing, in the real environment.
- Freeze the version you will demo a few days before; never demo a change you haven't tested.
- Have a backup: a recording of the same tickets from the rehearsal, and screenshots, in case the network, the test environment or HelpDesk Cloud fails.
- Check the room or video setup in advance: screen sharing, font size, sound.

## End with the ask

The demo exists to get a decision. Write the ask before you write anything else, and end with it on screen:

> "We'd like Rajesh to confirm the week-6 readout for Thursday of week 6, and to name someone in finance who can check the business-case inputs by next Friday. Meera owns the follow-up."

An ask has three parts: the decision or next step, the owner, and the date. "Any questions?" is not an ask.

## Try it

1. Pick a piece of work you could demo (a script, a dashboard, a feature).
2. Write a one-line goal and the ask (decision, owner, date).
3. Write a 15-minute run-of-show with two real moments and one limits moment.
4. Decide your backup if the live system fails.

## Common mistakes

- A feature tour instead of a story about the customer's problem.
- Live coding or changing settings during the demo.
- The wrong audience: a technical deep dive for executives, or slides for the people who do the work.
- Running over time, so the ask is squeezed out.
- Ending with "any questions?" instead of a decision.

## Key terms

- **Run-of-show**: a minute-by-minute plan of a meeting: what is shown, who speaks, and the ask.
- **Limits moment**: a planned part of a demo that shows what the system does not do and how that is handled.
- **The ask**: the decision or next step you want, with an owner and a date.
- **Backup**: a recording or screenshots used if the live demo fails.
