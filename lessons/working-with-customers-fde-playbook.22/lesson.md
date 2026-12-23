# Incident communication with customers: first message, updates and the close

At 08:31 on a Monday, Priya Menon tells you that half the drafts say "status unknown". You don't know the cause yet. The question is not only "what is broken?" but also "who needs to hear from me, and when?" If Meera Iyer, the VP Customer Support, learns about the problem from a frustrated agent before she hears from you, you lose trust that took weeks to build.

## Speed beats completeness

Tell the customer what you know as soon as you know it is real, within the time your agreement says or, if there is none, within the time common sense says. The first message will be incomplete. That is expected. What it must not be is late.

## A severity scale agreed in advance

Agree a short severity scale in the pilot's working agreement, before anything breaks. It decides who is told, how fast and how often. For the Saffron Freight pilot:

| Severity | Meaning | Who is told | First message | Updates |
|---|---|---|---|---|
| SEV1 | Wrong information could reach customers, or the assistant is down for all pilot agents with no workaround | Meera Iyer, Anil Desai, team leads; Aster AI support and account team | Within 30 minutes | Every 30 minutes |
| SEV2 | Major degradation with a workaround (agents can look up status themselves) | Meera Iyer, Anil Desai, team leads | Within 1 hour | Every hour |
| SEV3 | Minor problem, few users affected | Team leads | Same day | In the weekly update |

Monday's problem is SEV2: drafts are degraded, no wrong status is being sent, and agents can use their normal process. If drafts had shown a *wrong* status, it would have been SEV1.

## The first message

It answers five questions: what is affected, since when, the impact on people, what you are doing, and when the next update comes.

```text
Subject: [SEV2] Saffron assistant: drafts show "status unknown" for about half of WISMO tickets

What is affected: draft replies for WISMO tickets for the 40 pilot agents.
Since: about 07:58 IST today.
Impact: about half of drafts show "status unknown". No wrong status has been
sent to customers. Agents are using their normal TrackOne lookup.
What we are doing: we have hidden drafts with an unknown status so agents
are not slowed down, and we are investigating with Anil's team.
Next update: 09:35 IST, or sooner if we learn more.
```

Notice what is missing: no guess about the cause. "Probably your weekend change" written at 09:05 is speculation. If it turns out wrong, it is in writing and forwarded to people you have never met.

## Updates on a fixed rhythm

Send updates at the time you promised, even when there is no news. "No change yet; we have ruled out credentials and network; next update 10:35" is a useful message. It tells the customer you are still on it, and it means nobody has to chase you. A customer who has to ask "any news?" has started to lose confidence.

Keep each update short: what changed since the last one, current impact, next step, next update time.

## The close

When the fix is confirmed, send a resolution message:

- what happened, in plain words;
- the impact: how long, how many tickets or users, and whether customers were affected;
- the fix, and how you verified it;
- what will change so it doesn't happen again;
- when the postmortem will be shared.

For Saffron: a weekend TrackOne upgrade changed status codes from `IN_TRANSIT` to `in-transit`; between 07:58 and 11:40, 112 of 214 WISMO drafts showed "status unknown"; no wrong status was sent; the mapping now accepts both formats; an alert will fire when unknown statuses rise; the postmortem is on Thursday.

## Own your part, without blame

- **Say sorry for the impact**: "We're sorry agents lost time this morning." Apologising for the impact is not admitting fault for everything.
- **Own your part**: "Our status mapping only accepted one format, and our monitoring didn't catch it; agents did." That is true, and saying it builds trust.
- **Don't blame people**: not "Anil's team broke our integration". The change went through Saffron's change board correctly. The gap was that nobody had listed Aster AI as a system to notify.
- **Don't speculate in writing** about causes you haven't confirmed.

## One story from your side

Before the first message, tell your own support and account teams (Vikram Rao, the account executive, and the Aster AI support desk). If Meera calls Vikram and he has heard nothing, the customer hears two stories. Agree who sends updates (usually you, during a pilot) and copy the same people every time.

## Try it

1. Take an outage you remember, at work or from a service you use.
2. Decide its severity on the scale above.
3. Write the first message with the five parts, one update with no news, and the close.
4. Read them as the customer: is anything speculative, blaming or missing a time?

## Common mistakes

- Waiting until you know the cause before saying anything.
- Updates only when there is news, so the customer has to chase.
- Guessing the cause in writing, or blaming a person or a team.
- Your account team hearing about the incident from the customer.

## Key terms

- **Severity**: an agreed level that decides who is told, how fast and how often.
- **First notice**: the first message about an incident: what, since when, impact, actions, next update.
- **Update rhythm**: fixed times for updates, kept even when there is no news.
- **Resolution message**: the close: what happened, impact, fix, prevention, postmortem date.
