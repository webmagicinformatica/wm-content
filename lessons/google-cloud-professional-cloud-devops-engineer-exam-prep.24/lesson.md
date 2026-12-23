# Error budgets and the cost of nines

A product manager wants to ship three features this month. The on-call engineer wants to stop all releases until the service is calmer. Both have good reasons, and without a shared rule the argument is settled by whoever is loudest. An error budget turns that argument into a number both sides agreed in advance.

## What an error budget is

Once you have a service level objective (SLO), the error budget is simply what the SLO leaves over:

```text
error budget = 1 - SLO
```

With an SLO of 99.9%, the error budget is 0.1%. Over the SLO's window you may fail that much without breaking your objective.

Think of it as a **monthly allowance**. You can spend it on releases, experiments and planned work. When it is gone, you stop spending and save until the window refills.

For a request-based SLO the budget is a number of requests. If the service handles 10 million valid requests in the window, a 99.9% SLO allows 10,000 failed requests. For time-based thinking, it is minutes of downtime.

## The table of nines

Each "nine" you add cuts the allowed downtime by a factor of ten. For a 30-day month (43,200 minutes):

| SLO | Error budget | Downtime allowed per 30 days |
|---|---|---|
| 99% | 1% | 432 minutes (about 7.2 hours) |
| 99.9% | 0.1% | about 43 minutes |
| 99.95% | 0.05% | about 22 minutes |
| 99.99% | 0.01% | about 4.3 minutes |

At 99.99%, one slow rollback can spend the whole month's budget. People must be paged and acting within a few minutes, and most fixes have to be automatic.

## Error budget policies

An **error budget policy** is a short written agreement between product, development and operations (or SRE) teams that says what happens as the budget is used. Write it before you need it. A typical policy says:

- **Budget remaining**: keep shipping at normal speed. Unused budget is a sign you could take more risk.
- **Budget exhausted** over the window: freeze feature releases. Only bug fixes, security fixes and reliability work go out until the SLO is met again.
- **One incident used a large share of the budget** (the policy sets the share): hold a postmortem and give its action items priority.
- **Disagreements** about the policy go to a named person, so nobody argues in the middle of an incident.

The policy is what gives the error budget its power. Without it, a missed SLO is just a red line on a chart.

## The opportunity cost of reliability

Each extra nine costs much more than the one before. Going from 99.9% to 99.99% can mean running in several regions, automating every failover, paying for spare capacity and staffing a faster on-call rotation. It also slows releases, because every change becomes a bigger risk.

Meanwhile, users may not notice. Their own phone networks, Wi-Fi and devices fail more often than a 99.99% service does. Past a certain point, extra reliability is money and time that could have gone into features users would actually see. This is the **opportunity cost of reliability**: set the SLO at the level where users are happy, not higher.

## Dependencies set a ceiling

A service cannot be more reliable than the critical dependencies it calls in series, unless it adds redundancy. Availabilities in a chain multiply:

```text
your code 99.95% x database 99.95% x auth service 99.95% = about 99.85%
```

Even with flawless code of your own, a 99.99% SLO is out of reach on top of those three. You have three ways out:

- **Redundancy**: two independent replicas that each reach 99% are both down only 0.01% of the time, so together they can reach about 99.99% (if their failures really are independent).
- **Graceful degradation**: serve a cached or simpler answer when a non-critical dependency fails.
- **A lower SLO**: accept what the dependencies allow.

## Spend the budget on planned risk

An error budget is meant to be spent. Good uses:

- **Releases and experiments**: ship faster while the budget is healthy.
- **Migrations**: move a database or a region during a quiet period, knowing a little failure is affordable.
- **Chaos tests**: deliberately break a component to prove your failover works, and find weak points before a real incident does.

If you end every window with most of the budget unused, your SLO may be stricter than users need, or the team may be releasing too cautiously.

## Worked example

A booking API has a 99.9% availability SLO over a rolling 30 days, so its budget is about 43 minutes. In the first week a bad release causes 20 minutes of errors. The team rolls back, and the burn-down chart shows a little more than half of the budget left. Their policy says any single incident that uses over 20% of the budget gets a postmortem, so they write one. In the third week a database migration uses 15 more minutes. With about 8 minutes left, a risky feature launch is moved until the window refills. Nobody argues: the policy decided.

## Try it

1. Pick a service and its SLO, or use 99.5% over 30 days.
2. Work out its budget in minutes: 43,200 multiplied by (1 minus the SLO).
3. List its critical dependencies, guess each one's availability and multiply them. Is your SLO reachable?
4. Write a three-line error budget policy: what happens with budget left, when it is gone, and after a big incident.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- **Error budget = 1 - SLO.** Know the rough downtime per month for 99.9% (about 43 minutes) and 99.99% (about 4 minutes).
- When the budget is **exhausted**, the usual answer is to **freeze feature releases** and focus on reliability, as the policy says, not to change the SLO quietly.
- When lots of budget is **left**, the answer is often to release faster or take planned risks.
- A higher SLO is not automatically better: look for answers that weigh **cost and user impact**.
- A chain of dependencies multiplies availabilities; **redundancy** is how you exceed one dependency's reliability.

## Key terms

- **Error budget**: the amount of failure an SLO allows over its window (1 - SLO).
- **Error budget policy**: an agreed rule for what teams do as the budget is used up.
- **Burn-down chart**: a chart of remaining error budget over time.
- **Opportunity cost of reliability**: what you give up, in money and speed, for each extra nine.
- **Chaos testing**: deliberately causing failures to prove a system recovers.
