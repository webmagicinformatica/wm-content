# Setting SLO targets: windows, the cost of nines, SLAs and the SLO document

You have good SLIs. Now someone asks the obvious question: what number should the target be? A product manager says "five nines, obviously". An engineer says "whatever we hit today". Neither answer is a plan. A **service level objective (SLO)** is a target for an SLI over a time window, and choosing it well takes data, an understanding of cost, and agreement between people.

## Start from data and users

Set the first target from two things:

- **What the service achieves today.** Look at the SLI over the last few weeks or months.
- **What users tolerate.** Support tickets, complaints, churn, and how users behave when it is slow.

Set the target **slightly below** current performance, not as an aspiration. A target you already miss creates permanent alarm; a target far below reality means you never notice when things get worse. You can tighten it later.

## The cost of nines

Each extra nine cuts the allowed failure by ten. Over a 30-day window (43,200 minutes), a full outage budget looks like this:

| SLO | Allowed bad time in 30 days |
|---|---|
| 99% | about 7 hours 12 minutes |
| 99.5% | about 3 hours 36 minutes |
| 99.9% | about 43 minutes |
| 99.95% | about 22 minutes |
| 99.99% | about 4.3 minutes |

At 99.99%, a single slow human response uses the whole month. Four nines needs automated failover and very careful releases, so it costs far more than three. Choose the cheapest target that keeps users happy.

## Windows: rolling or calendar

- A **rolling window** (the last 28 or 30 days) moves every day. Bad minutes drop out after 28 days. It suits day-to-day operations and alerting. 28 days is popular because it always contains four of each weekday.
- A **calendar window** (this month, this quarter) resets on a date. It suits reports and agreements with customers.

Many teams use a rolling window for operations and report on a calendar window.

## Dependencies set a ceiling

If your service needs two dependencies to answer every request, and each is 99.9% available, the best you can do without help is about 99.8% (0.999 × 0.999). You can't be more reliable than the critical dependencies you call on every request. Either design around them (caching, fallbacks, retries to a second region) or accept a lower target. This is also why internal platforms need SLOs: the teams that depend on them need to know what they can promise.

## SLA versus SLO

| | SLO | SLA |
|---|---|---|
| What it is | An internal target | A contract with customers |
| If you miss it | The error budget policy applies | Refunds, service credits or penalties |
| Who sets it | Engineering, product and SRE | Business and legal, with engineering |
| Typical level | Tighter | Looser than the SLO |

Set the SLA looser than the SLO, so you see trouble and act before it costs money. Many internal services have SLOs and no SLA at all.

## The SLO document

Write each SLO down, and get it agreed by product, engineering and SRE. A good SLO document has:

1. **Service and owner**: which team answers for it.
2. **User journeys** the SLOs protect.
3. **SLIs**, with the exact query or calculation and where they are measured.
4. **Targets and window** for each SLI.
5. **Error budget policy**: what happens as the budget burns.
6. **Rationale**: why these numbers, based on what data.
7. **Review date**.

## Review every quarter

SLOs are not set once. Review them every quarter:

- Users complain while you meet the SLO? It is too loose, or measures the wrong thing.
- You burn effort to meet a target no user notices? Loosen it and spend the time elsewhere.
- The service changed? Revisit the journeys and SLIs.

## Try it

1. Take one SLI you wrote for a service you know.
2. Find or estimate its performance over the last month.
3. Set a target slightly below it, on a 28-day rolling window, and work out the allowed bad minutes.
4. Write the seven sections of an SLO document for it in one page.

## Common mistakes

- Choosing a target because it sounds good ("five nines") rather than from data.
- Setting the SLO and the SLA to the same number.
- Ignoring dependencies, then missing a target you could never meet.
- Writing SLOs nobody owns or reviews.

## Key terms

- **SLO**: service level objective, a target for an SLI over a time window.
- **Rolling window**: a window that moves forward every day, such as the last 28 days.
- **Calendar window**: a fixed period such as a month or quarter.
- **SLA**: service level agreement, a contract with consequences for missing it.
