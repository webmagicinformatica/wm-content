# SLIs, SLOs and error budgets

Your team wants to release a big change on Friday. The operations lead says it is too risky; the product owner says customers are waiting. Both have a point, and without a shared number the argument is about opinions. SLIs, SLOs and error budgets turn "is the service reliable enough?" into a number both sides agreed on in advance.

## SLI: what you measure

A **service level indicator (SLI)** is a measured ratio of good events to valid events:

```text
SLI = good events / valid events
```

For example:

- **Availability**: the share of requests served without a server error (no 5xx response).
- **Latency**: the share of requests served in under 300 ms.

"Valid" lets you leave out events that should not count, such as requests from your own health checks. Expressed as a ratio, an SLI is always between 0% and 100%, and higher is better.

Choose SLIs from the **user's point of view**. Users do not feel CPU usage; they feel failed pages and slow responses. Common SLI types are:

| SLI type | The user's question | Example |
|---|---|---|
| Availability | Did it work? | Share of requests without a 5xx |
| Latency | Was it fast enough? | Share of requests under 300 ms |
| Freshness | Is the data up to date? | Share of reads that return data updated in the last minute |
| Correctness | Was the answer right? | Share of results that match a known-good check |

## SLO: the target

A **service level objective (SLO)** is a target for an SLI over a time window. For example: "99.9% of requests are successful, measured over a rolling 30 days". An SLO is an internal goal that the team chooses. It should be high enough that users are happy and low enough that the team can still ship changes. 100% is never the right target: it would forbid every change, and users cannot tell 100% from 99.99% anyway, because their own networks and devices fail more often than that.

## SLA: the contract

A **service level agreement (SLA)** is a contract with customers, with consequences when it is missed, usually service credits or refunds. SLAs are written by the business and lawyers, not by the on-call team.

Set your SLO **stricter than the SLA**. If the SLA promises 99.5% and your SLO is 99.9%, missing the SLO is a warning you can act on long before you owe anyone money.

| | SLI | SLO | SLA |
|---|---|---|---|
| What it is | A measurement | A target | A contract |
| Example | 99.95% of requests succeeded this month | 99.9% over 30 days | 99.5% per month, or credits are due |
| Who it is for | Engineers | The team and its stakeholders | Customers |

## The error budget

The **error budget** is the amount of unreliability the SLO allows:

```text
error budget = 100% - SLO
```

For an SLO of 99.9%, the budget is 0.1% of events. Over 30 days that is 0.1% of 43,200 minutes, which is **43.2 minutes** of full outage. If you count requests instead and serve 10 million requests in the window, the budget is 10,000 failed requests.

| SLO over 30 days | Error budget | Full outage allowed |
|---|---|---|
| 99% | 1% | 432 minutes (7.2 hours) |
| 99.5% | 0.5% | 216 minutes (3.6 hours) |
| 99.9% | 0.1% | 43.2 minutes |
| 99.99% | 0.01% | 4.32 minutes |

Each extra nine cuts the budget by a factor of ten.

## Using the budget to decide

Think of the error budget as a monthly mobile data plan. You can spend it on whatever matters to you, including risky releases and experiments. When it is gone, you stop until it refills.

- **Budget remains**: ship features, run experiments, release more often.
- **Budget is spent**: slow down. Pause risky releases and put the effort into reliability work until the budget recovers.

Agree this policy in advance. Then the Friday argument has an answer: look at the budget.

## Worked example

A service has an SLO of 99.9% of requests successful over 30 days, so its budget is 43.2 minutes of full outage.

```text
SLO window:    30 days = 43,200 minutes
Error budget:  100% - 99.9% = 0.1%
Budget:        0.1% x 43,200 = 43.2 minutes

Incident 1:    20 minutes down, 23.2 minutes left
Incident 2:    15 minutes down,  8.2 minutes left
```

After two incidents, 35 of the 43.2 minutes are spent and about 19% of the budget remains. One more incident like the second would break the SLO. A sensible team pauses the risky Friday release and fixes the cause of the incidents first.

## Try it

1. Pick a service you use every day, such as a login page.
2. Write one availability SLI and one latency SLI for it, each as good events divided by valid events.
3. Choose an SLO for each over 30 days.
4. Work out the error budget in minutes of full outage for each SLO.

## Exam tips

- An SLI is a measurement (good events divided by valid events); an SLO is a target for it over a window; an SLA is a contract with consequences.
- Error budget = 100% minus the SLO. 99.9% over 30 days allows 43.2 minutes of full outage.
- Keep SLOs stricter than SLAs, so you are warned before a contract is breached.
- Choose SLIs that reflect what users experience, not internal resource metrics.

## Key terms

- **SLI**: service level indicator, a measured ratio of good to valid events.
- **SLO**: service level objective, a target for an SLI over a time window.
- **SLA**: service level agreement, a contract with consequences when missed.
- **Error budget**: 100% minus the SLO; the unreliability you are allowed to spend.
- **Rolling window**: a period, such as the last 30 days, that moves forward every day.
