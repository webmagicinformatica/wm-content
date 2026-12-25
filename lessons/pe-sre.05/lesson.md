# Error budget policies: what happens when the budget runs out

It's the twentieth of the month and your service has already used its whole error budget. A big feature is due to ship on Friday. The product manager wants to ship; the on-call engineer wants a freeze. If the rules are decided now, in the middle of the argument, whoever shouts loudest wins. An **error budget policy** decides it in advance.

## The budget in numbers

The error budget is simply 100% minus the SLO:

| SLO | Budget | With 1,000,000 requests in the window |
|---|---|---|
| 99% | 1% | 10,000 failed requests allowed |
| 99.9% | 0.1% | 1,000 failed requests allowed |
| 99.99% | 0.01% | 100 failed requests allowed |

For a time-based view, 99.9% over 30 days allows about 43 minutes of full outage. Every failed request, slow request or bad minute spends some of it.

## What an error budget policy is

An error budget policy is a short document that says what the team does as the budget burns. It is:

- **written down** in or next to the SLO document;
- **agreed in advance** by product, engineering and SRE, and signed by someone with authority over both;
- **applied automatically**: when the numbers say "freeze", nobody has to win an argument.

## Typical tiers

| Budget state | What the team does |
|---|---|
| Healthy (for example more than 50% left) | Ship as normal. Use spare budget for experiments, migrations and faster rollouts |
| Burning fast, or 50% or less left | Slow down risky changes, review recent deploys, fix the top sources of errors, check alerts |
| Exhausted | Freeze feature releases until the window recovers. Only fixes, security patches and reliability work ship. Reliability work goes to the top of the backlog |

Some policies add a further step: if a single incident uses more than a set share of the budget (for example a fifth), it needs a postmortem with at least one high-priority action item.

## Exceptions

Real life has exceptions, so the policy names them:

- an outage caused by a **dependency** outside your control (still recorded, and it may change your design);
- a **one-off event** you planned for, such as a data migration with an agreed impact;
- an **urgent business launch**, approved by a named person in writing.

Record every exception. If they become frequent, the policy or the SLO is wrong.

## Budgets allow risk, too

The error budget isn't only a brake. If plenty of budget is left near the end of the window, the team can:

- roll out faster, with bigger canary steps;
- run that risky migration or a chaos experiment in production;
- upgrade infrastructure it has been postponing.

A budget that is never used may mean the SLO is too loose, or the team is being more careful than users need.

## What to avoid

- **A policy nobody enforces.** If the freeze is always overruled, the SLO means nothing.
- **Budgets as punishment.** The budget is a shared decision rule, not a score to blame a team with.
- **SLOs so loose the budget never moves.** Then the policy never triggers, and users suffer before anyone acts.
- **Freezing everything.** Fixes and reliability work must still ship during a freeze, or the freeze makes things worse.

## A short example policy

> **Checkout API error budget policy.** SLO: 99.9% of checkout requests succeed over a rolling 28 days.
> If more than 50% of the budget remains, releases proceed normally. At 50% or less, every release needs a second reviewer and a canary of at least one hour. At 0%, feature releases stop until the budget is above 10%; fixes and security patches continue. Any incident that uses more than 20% of the budget gets a postmortem. Exceptions are approved by the head of engineering and recorded in the SLO document.

## Try it

1. Take the SLO you set for a service you know.
2. Work out its budget in failed requests for a typical month of traffic.
3. Write a three-tier policy: what happens when healthy, when low, and when exhausted.
4. Name who approves exceptions, and where they are recorded.

## Common mistakes

- Writing the policy during an outage instead of before.
- Forgetting that fixes and security patches must keep flowing during a freeze.
- Letting exceptions become the normal path.
- Never reviewing the policy after it triggers.

## Key terms

- **Error budget**: 100% minus the SLO; the unreliability you may spend.
- **Error budget policy**: the agreed actions as the budget burns.
- **Release freeze**: a pause on feature releases while reliability work continues.
- **Exception**: an agreed, recorded case where the policy doesn't apply.
