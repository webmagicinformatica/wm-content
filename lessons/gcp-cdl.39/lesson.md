# Cloud financial governance: people, process and technology

Six months after moving to the cloud, a media company's finance team opens a bill that is twice what anyone expected.
Engineering says the extra capacity was needed for a launch. Marketing didn't know its analytics project ran every
night. Nobody can say which team spent what, or whether the money was well spent. The cloud worked; the governance
didn't. Controlling cloud costs takes three things working together: people, process and technology.

## FinOps

**FinOps** (cloud financial operations) is a practice in which **finance, technology and business teams share
responsibility** for cloud spending and make decisions with shared, timely data. It is not about spending as little as
possible; it is about getting the most **value** for each unit of spend. Spending more on a product that earns more can be
the right decision.

## People: who manages cloud costs

- Name **who is accountable**. Google recommends a central team, often called a cloud centre of excellence or FinOps
  team, that sets policies, tools and reports.
- Give each product or engineering team **ownership** of its own spend, with someone who reviews it.
- Build **cost awareness**: engineers who can see the cost of their choices make better ones.

## Process: how spending is managed

- **Budgets and forecasting**: plan expected spend per team or project, and forecast the month ahead.
- **Regular reviews**: for example a monthly meeting where each team explains changes in its spend.
- **Labels for cost allocation**: tag resources with the team, product or environment, so every cost has an owner.
- **Showback or chargeback**: showback reports each team's costs to it; chargeback actually bills the cost to that team's
  budget.

## Technology: the tools that help

| Tool | What it does |
|---|---|
| **Cloud Billing reports** | Show spend by project, service, label and time, with trends |
| **Budgets and alerts** | Notify people when spend reaches set thresholds |
| **Billing export to BigQuery** | Sends detailed billing data to BigQuery for custom analysis and dashboards |
| **Active Assist recommendations** | Point to idle or oversized resources and suggest savings |
| **FinOps hub** | Brings savings opportunities and the use of discounts together in one view |
| **Pricing calculator** | Estimates the cost of a planned architecture before you build it |

## How the three work together

Technology alone doesn't control costs: an alert that reaches nobody, or a recommendation nobody owns, changes nothing.
People without data can't decide well, and a process without tools is slow. Governance works when each cost has an
**owner** (people), a **rhythm** of review and action (process) and **data** they trust (technology).

## A worked example

The media company sets up a small FinOps team with members from finance and engineering. Every resource gets labels for
team and product. Each team has a budget with alerts, and billing data is exported to BigQuery to build a cost dashboard
per product. In a monthly review, each team looks at its dashboard and the recommendations for its projects: the
analytics team discovers its nightly job could run weekly, and engineering stops three forgotten test environments.
Spend still rises during launches, but now everyone knows why, and the cost per customer falls.

## Try it

1. Pick a shared cost you know: a household bill, a team subscription or a department budget.
2. Write who owns it, how often it is reviewed and what tool shows it.
3. Note which of the three (people, process or technology) is weakest, and one change that would fix it.

## Exam tips

- **FinOps** shares responsibility for cloud spend across finance, technology and business.
- Cost control needs **people, process and technology**, not just tools.
- **Labels** allocate costs to teams; **showback** reports costs, **chargeback** bills them.
- The goal is **value for money**, not the lowest bill.

## Key terms

- **FinOps**: shared, data-driven management of cloud spend.
- **Cost allocation**: assigning each cost to an owner, often with labels.
- **Showback / chargeback**: reporting costs to teams / billing costs to teams.
- **Billing export**: detailed billing data sent to BigQuery.
- **Active Assist**: Google Cloud's recommendations, including cost savings.
