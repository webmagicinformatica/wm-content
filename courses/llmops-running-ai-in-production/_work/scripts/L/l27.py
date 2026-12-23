import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.27"
TITLE = "Budgets, quotas and cost attribution"
notes = r'''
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
def check_budget(user: str, tokens: int) -> None:
    key = (user, datetime.date.today())
    if _used.get(key, 0) + tokens > DAILY_TOKEN_BUDGET:
        raise HTTPException(429, "Daily limit reached; try again tomorrow")
    _used[key] = _used.get(key, 0) + tokens
```

An in-memory counter works for one process; in production, keep counters in a shared store or enforce them at the gateway.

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
'''
lines = [
 ("t1","title","On a Saturday night, a customer's script calls your summary endpoint in a loop. By Monday it has used a large part of the month's model budget."),
 ("t2","title","The bill shows one total, with no way to tell which feature or customer caused it. You need to know where the money goes, and to stop it before the bill arrives."),
 ("a1","attribution","Start with attribution. You can only split cost you have labelled, so tag every model call with the feature, the team that owns it, and the customer or tenant."),
 ("a2","attribution","Add the model and prompt version too. Then the question who spent this has an answer."),
 ("a3","attribution","You can tag at the gateway, where each team or feature gets its own virtual key, or in your telemetry, where cost is a metric calculated from token counts."),
 ("a4","attribution","Keep per-customer detail out of metric labels when there are many customers. Put it on traces or in a cost table, and aggregate there."),
 ("b1","budgets","Next, budgets, at more than one level. The provider or cloud account has billing budgets and alerts, and some providers offer hard limits per project."),
 ("b2","budgets","Use separate keys or projects per environment and team, and set budgets per virtual key at the gateway, enforced on every request."),
 ("b3","budgets","Alert on daily spend, for example at eighty percent of the daily plan, and on spikes, such as tokens per minute several times normal. Daily alerts catch drift; spike alerts catch a loop within minutes.", {"cap":"Alert on daily spend, for example at 80% of the daily plan, and on spikes, such as tokens per minute several times normal. Daily alerts catch drift; spike alerts catch a loop within minutes."}),
 ("q0","quotas","But an alert only tells you. A quota stops the spend. Give each user, key or tenant a limit on tokens or requests per minute and per day."),
 ("q0b","quotas","When someone reaches the limit, return HTTP four twenty-nine with a clear message and a time to try again, log the event, and count it in a metric.", {"cap":"When someone reaches the limit, return HTTP 429 with a clear message and a time to try again, log the event, and count it in a metric."}),
 ("q0c","quotas","Quotas protect your budget and your other users at the same time, because one runaway client can no longer use up the whole provider rate limit."),
 ("q0d","quotas","If your product has paid plans, higher plans can have higher quotas. But every key on a public endpoint needs some limit."),
 ("k1","code","In the labs, the helpdesk keeps a daily token count per user. Before each call, it checks whether the new tokens would go over the budget."),
 ("k2","code","If they would, it answers with HTTP four twenty-nine and a clear message saying when to try again. Otherwise it adds the tokens to the count.", {"cap":"If they would, it answers with HTTP 429 and a clear message saying when to try again. Otherwise it adds the tokens to the count."}),
 ("k3","code","An in-memory counter is fine for one process. In production, keep counters in a shared store, or enforce quotas at the gateway."),
 ("u1","unit","Total spend says little on its own. Compare cost with value: cost per conversation, or cost per resolved ticket compared with a human resolving it."),
 ("u2","unit","A feature whose cost per resolved ticket is falling is healthy, even if total spend rises with usage."),
 ("u3","unit","Then build FinOps habits: a weekly review of the top features and models by spend, cost in the release checklist, and a named owner for every budget."),
 ("u4","unit","Back to that Saturday. With tags, a spike alert and a per-tenant quota, the story changes: the alert names the tenant within minutes, the quota levels off the spend, and Monday's review sets a stricter default for the summary endpoint."),
 ("q1","quiz","Quick question. A spike alert fires on Saturday night: one tenant's script is looping. What should already be stopping the spend before anyone wakes up?"),
 ("q2","quiz","A per-key or per-tenant quota. It returns four twenty-nine once the limit is reached, so spend levels off while the alert brings a human in.", {"cap":"A per-key or per-tenant quota. It returns 429 once the limit is reached, so spend levels off while the alert brings a human in."}),
 ("r1","recap","So, tag every call with feature, team, tenant, model and prompt version, so cost can be split."),
 ("r2","recap","Set budgets at provider, project and gateway level, and alert on daily spend and on spikes."),
 ("r3","recap","Use quotas to stop runaway spend, and judge cost by unit economics in a weekly review."),
 ("o1","outro","Next, we'll look at prompt injection, and how hidden instructions hijack a model."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Know who spends, and stop runaway spend"]},
 {"id":"attribution","template":"bullets","title":"Tag every call",
  "items":["**Feature** and **team**","**Customer** or tenant","**Model** and prompt version","At the **gateway** or in telemetry"],
  "cues":[("a1","feature"),("a1","customer"),("a2","model"),("a3","gateway")]},
 {"id":"budgets","template":"bullets","title":"Budgets and alerts",
  "items":["**Provider** account budgets","Per **key** and **gateway** budgets","Alert on **daily spend**","Alert on **spikes**"],
  "cues":[("b1","provider"),("b2","gateway"),("b3","daily"),("b3","spikes")]},
 {"id":"quotas","template":"bullets","title":"A quota stops the spend"},
 {"id":"code","template":"code","title":"A per-user daily token budget","language":"python",
  "code":"def check_budget(user: str, tokens: int) -> None:\n    key = (user, datetime.date.today())\n\n    if _used.get(key, 0) + tokens > DAILY_TOKEN_BUDGET:\n        raise HTTPException(429, \"Daily limit reached; try again tomorrow\")\n\n    _used[key] = _used.get(key, 0) + tokens",
  "items":["**429** with a clear message","Shared store or **gateway** in production"],
  "cues":[("k1","checks"),("k2","HTTP"),("k2","adds")]},
 {"id":"unit","template":"bullets","title":"Unit economics and habits",
  "items":["Cost per **resolved ticket**","**Falling** unit cost is healthy","**Weekly** cost review, named **owners**"],
  "cues":[("u1","resolved"),("u2","falling"),("u3","weekly")]},
 {"id":"quiz","template":"quiz","title":"One tenant's script loops on Saturday night. What should already be stopping the spend?",
  "items":["The monthly provider invoice","A per-key or per-tenant quota","A weekly cost review meeting","A higher model temperature"],"answer":"B",
  "cues":[("q2","quota")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Tag** every call to split cost","**Budgets** and spike **alerts**","**Quotas** and **unit economics**"],
  "cues":[("r1","tag"),("r2","budgets"),("r3","quotas")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: prompt injection explained"]},
]
yt = {"summary":"LLM spend can run away in hours, and a single total on the bill can't tell you why. This lesson shows how to tag calls by feature, team and tenant for cost attribution, set budgets and daily and spike alerts at several levels, enforce per-user and per-key quotas, and judge spend with unit economics and simple FinOps habits.",
      "hashtags":["LLMOps","FinOps"],
      "tags":["LLM cost attribution","token quotas","AI budget alerts","per-user rate limit","unit economics","AI gateway virtual keys","FinOps for AI","LLM cost","LLMOps"]}
build(KEY, notes, "Attribute cost, set budgets, enforce quotas", lines, scenes, yt, "llmops-budgets-quotas")
