# SLO dashboards, reviews and reporting to stakeholders

Your SLOs are defined and the alerts work. Three months later, nobody looks at them unless a page fires, leaders still ask "was the site reliable this quarter?" in every meeting, and one service has quietly missed its SLO for six weeks. SLOs only change decisions when people see them regularly, in a form that answers their questions.

## One dashboard per service

Every service with SLOs gets one standard dashboard, the same layout everywhere. Four tiles matter most:

| Tile | What it answers |
|---|---|
| **SLI now and over the window**, against the target line | Are we meeting the SLO? |
| **Error budget remaining** (for example 62% left, 18 days to go) | How much room is left? |
| **Burn rate** over 1 hour and 6 hours | Is it getting worse right now? |
| **Annotations** for deploys, flag changes and incidents | What changed when the line moved? |

Annotations are what make the dashboard useful in a hurry: when the budget line drops, you can see the deploy that happened a minute before. Below these tiles, link to the debugging dashboards (CPU, saturation, dependencies), but keep them off the SLO view.

Generated SLOs make this easy: Sloth and Pyrra produce the same recording rules for every service, so one dashboard template, with a variable for the service, works for all of them. Pyrra's UI and Grafana Cloud's SLO feature give a ready-made version.

## The SLO review

Hold a short, regular **SLO review**, weekly or every two weeks, with the service owners, SRE and a product representative. Look at:

1. **Services burning budget**: which ones, how fast, and why.
2. **Incidents** since the last review and the budget each one cost.
3. **Alerts that fired without a real incident**: noise to fix or delete.
4. **Incidents no alert caught**: gaps in the SLIs or alerts.
5. **Policy actions**: is any service in a freeze, and is reliability work moving?

Keep it to 30 minutes, and record decisions and owners. The review is where SLOs turn into work.

## Reports for leaders

Leaders don't need burn-rate graphs. They need a short answer per user journey:

| Journey | SLO | This month | Budget used | Notes |
|---|---|---|---|---|
| Checkout | 99.9% | 99.95% | 48% | One incident, payment provider |
| Search | 99.5% | 99.31% | 138% | Missed: slow index rebuilds; fix in progress |
| Sign-in | 99.9% | 99.99% | 9% | Room to move faster |

Show **trends over quarters**, not daily wobbles. Say what the budget bought: "we spent half the checkout budget shipping the new payment flow" is a good outcome, not a failure.

## Use the language of users

Write "checkout worked for 99.95% of customers this month", not "the p99 latency of the order service exceeded threshold". User-centred wording keeps everyone focused on what matters, and it is what non-engineers can act on.

## SLOs as a planning input

The numbers should shape the roadmap:

- A service that **spends its budget every month** needs reliability work in the next plan, not just more freezes.
- A service that **never touches its budget** may have a target that is too loose, or a team that could ship faster.
- A **missed SLO with no user complaints** suggests the SLO measures the wrong thing.
- A **met SLO with angry users** suggests the same, from the other side.

## Try it

1. Sketch the four tiles for one service you know: SLI, budget remaining, burn rate, annotations.
2. Write a one-line monthly report for its main journey in user language.
3. Draft the five-item agenda for a 30-minute SLO review.

## Common mistakes

- Building a different SLO dashboard for every team.
- Reporting raw metrics to leaders instead of journeys and budgets.
- Holding reviews that list numbers but never assign work.
- Treating every spent budget as a failure, even when it bought something valuable.

## Key terms

- **SLO dashboard**: the standard view of a service's SLIs, budget and burn rate.
- **Annotation**: a marker on a graph for a deploy, change or incident.
- **SLO review**: a regular meeting that turns SLO data into decisions.
- **Burn rate**: how fast the error budget is being spent, relative to the window.
