# From business needs to requirements: functional, non-functional, KPIs and ROI

The head of sales says, "We need to onboard new partners faster." The operations lead says, "Our site must never go down." Both are real needs, and neither is something you can design to yet. An architect's first job is to turn statements like these into requirements you can build, test and measure.

## Start from the business

Before any product names, understand the **business use case** and the **product strategy**: what the business sells, to whom, how it makes money and what has to change. A retailer growing online, a hospital software provider leaving its data centres and a media company adding AI features all need different things, even if they use the same services.

Ask:

- Who are the users, and what do they need to do?
- What is the business trying to improve: revenue, cost, speed, risk or customer experience?
- What must stay as it is: systems, contracts, regulations, budgets?

## Functional and non-functional requirements

| Type | What it describes | Examples |
|---|---|---|
| **Functional** | What the system does | Partners upload price files; customers search the catalogue in natural language; staff approve generated content |
| **Non-functional** | How well it does it, and within which limits | Availability, latency, scalability, security, compliance, cost, operability |

Non-functional requirements drive most architecture choices. "Customers can book a room" works on one virtual machine. "Customers can book a room with 99.9% availability from three continents" needs zones, regions and load balancing.

## Make every requirement measurable

A requirement you can't measure can't be tested. Rewrite vague goals with numbers, scope and a time window:

- "Never go down" becomes "99.9% monthly availability for customer-facing systems".
- "Fast" becomes "95% of searches return in under 300 milliseconds".
- "Onboard partners faster" becomes "a new partner can send data within five working days".
- "Cheaper" becomes "infrastructure cost per active customer falls by a set percentage within a year".

These numbers are examples. The real ones come from the business, and the architect's job is to ask for them.

## Success measurements: KPIs, SLOs and ROI

- **Key performance indicators (KPIs)** measure business outcomes: conversion rate, time to onboard, support tickets per customer.
- **Service level objectives (SLOs)** measure the service as users feel it: availability, latency, error rate.
- **Return on investment (ROI)** compares the benefit with the cost of building and running the solution. **Total cost of ownership (TCO)** counts every cost, including people and licences, not just the cloud bill.
- **Leading indicators** move early (weekly active partners); **lagging indicators** move later (annual revenue). Track both.

## Requirements that are easy to forget

- **Cost** is a requirement, not an afterthought: set a budget and, where you can, a unit cost such as cost per transaction.
- **Integration with external systems**: APIs, file transfers or events. Each pattern has different needs for security, retries and monitoring.
- **Movement of data**: how much, how often, where it comes from and where it may legally go.
- **Observability**: what must be logged, monitored and alerted on, and for how long logs are kept.
- **Security and compliance**: who may access what, and which regulations apply.
- **Business continuity**: how long the business can be without the system (RTO) and how much data it can lose (RPO).

## Worked example: a health records provider

A provider of health record software is growing fast and leaving its colocation facilities. Its goals become requirements:

| Business need | Requirement | How success is measured |
|---|---|---|
| Customers depend on us | 99.9% availability for customer-facing systems | Availability SLO and error budget |
| Onboard insurers quickly | New provider integration live in days, not months | Time-to-onboard KPI |
| Fewer outages from misconfiguration | Consistent, automated environments | Change failure rate |
| Stay compliant | Health data protected and audited | Audit findings, access reviews |
| Lower admin cost | Managed services over self-managed | Admin hours and infrastructure cost per customer |

Each row now points toward a design choice, which is exactly what a case-study question expects you to do.

## Try it

1. Pick a system you know, such as a shop, a booking site or an internal tool.
2. Write three functional requirements in one sentence each.
3. Write three non-functional requirements with a number, a scope and a time window.
4. For each, add one KPI or SLO that would prove it is met.
5. Nothing to clean up: this is a planning exercise.

## Exam tips

- Case studies split business and technical requirements. Business requirements say *what outcome*; match them to the technical requirement and then to a product.
- Choose answers that meet the stated number. A 99.9% target doesn't justify an expensive multi-region active-active design; a 99.99% target usually rules out single-zone designs.
- "Reduce cost" and "decrease administration" usually point to managed or serverless services.
- KPIs measure business outcomes; SLOs measure the service. Don't swap them.

## Key terms

- **Functional requirement:** something the system must do.
- **Non-functional requirement:** a quality or limit, such as availability, latency or cost.
- **KPI:** a measure of a business outcome.
- **SLO:** a target for how the service performs for its users.
- **ROI and TCO:** the benefit compared with cost, and the full cost of owning a solution.
