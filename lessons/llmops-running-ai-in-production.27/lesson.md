# Budgets, quotas and cost attribution

On a Saturday night, a customer's script calls your summary endpoint in a loop. By Monday it has used a large part of the month's model budget, and the bill shows one total with no way to say which feature or customer caused it. Knowing where the money goes is half the job; stopping it before the bill arrives is the other half.

## Attribution: tag every call

You can only split cost that you have labelled. Tag every model call with:

- **feature** (helpdesk answer, triage, summary);
- **team** that owns the feature;
- **customer or tenant**, for multi-tenant products;
- **model** and **prompt version**.

There are two common places to do it:

| Where | How |
|---|---|
| The gateway | Each team or feature gets its own virtual key; the gateway records tokens and cost per key, with metadata |
| Your telemetry | Cost is calculated from token counts and stored as a metric labelled by feature and model, with tenant on traces or in a cost table |

Keep per-tenant and per-user cost out of metric labels if there are many of them (cardinality again): write them to traces, logs or a cost table and aggregate there.

## Budgets and alerts

Set budgets at more than one level:

- **Provider or cloud account**: billing budgets and alerts in the provider's console; some also offer hard spending limits per project.
- **Project or key**: separate keys or projects per environment and team, each with its own limit.
- **Gateway**: budgets per virtual key, team or feature, enforced on every request.

Alert on two things: **daily spend** against a planned daily amount (for example at 80% of the budget), and **unusual spikes**, such as tokens per minute several times the normal level for that hour. Daily alerts catch a slow drift; spike alerts catch a loop within minutes.

## Quotas stop runaway spend

A budget alert tells you; a quota stops it. Give each user, API key or tenant a limit on tokens or requests per minute and per day. When a user goes over:

- return HTTP **429** with a clear message and when they can try again;
- log the event and count it in a metric;
- let paying plans have higher quotas if your product needs it.

In the labs, the helpdesk keeps a per-user daily token budget and answers 429 once it is used up:

```python
def over_budget(user: str) -> bool:
    return _used.get((user, date.today()), 0) >= DAILY_TOKEN_BUDGET

def spend(user: str, tokens: int) -> None:
    key = (user, date.today())
    _used[key] = _used.get(key, 0) + tokens

# in /ask, before calling the model:
if over_budget(q.user):
    raise HTTPException(429, "Daily token budget used up; try again tomorrow")
```

After each answer, `/ask` calls `spend()` with the tokens the model used. An in-memory counter works for one process; in production, keep counters in a shared store or enforce them at the gateway.

## Unit economics

Total spend says little on its own. Compare cost with the value it brings:

- cost per conversation;
- cost per resolved ticket, compared with the cost of a human resolving it;
- cost per active user or per customer, compared with what they pay.

A feature whose cost per resolved ticket is falling is healthy even if total spend rises with usage.

## FinOps habits

- A **weekly cost review**: the top features and models by spend, what changed, and any spikes.
- **Cost in the release checklist**: expected tokens per request and the eval result for any change that affects cost.
- **Owners**: every feature with a budget has a named owner who gets the alerts.

## Worked example

The helpdesk tags calls with feature and model, and records the tenant on each trace. A spike alert fires on Saturday at 23:10: summary tokens per minute are ten times normal. The per-tenant cost table shows one tenant. Its per-key quota has already started returning 429, so spend levels off. On Monday, the weekly review adds a stricter default quota for the summary endpoint.

## Try it

1. List the tags your model calls carry today. Could you split last month's cost by feature and by customer?
2. Write a daily budget and a spike threshold for one feature.
3. Choose a per-user quota and the message users see when they reach it.
4. Calculate one unit cost, such as cost per resolved conversation.

## Common mistakes

- One shared key for every team, so cost can't be split.
- Budget alerts that go to an inbox nobody reads.
- Only monthly alerts, which fire after the money is spent.
- No per-user or per-key quota on public endpoints.
- Judging cost by total spend instead of cost per unit of value.

## Key terms

- **Cost attribution**: splitting spend by feature, team and customer.
- **Virtual key**: a gateway key per team or feature that carries its own limits and reporting.
- **Quota**: a hard limit on tokens or requests for a user, key or tenant.
- **Unit economics**: cost per unit of value, such as per resolved ticket.
- **FinOps**: the practice of managing cloud and AI spend as a shared, regular routine.
