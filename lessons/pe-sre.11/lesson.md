# On-call that people can sustain: rotations, handoffs, alert hygiene and support

It's 3 a.m. and your phone goes off for the fourth time this week. The alert says "CPU above 80% on node-7". You check: users are fine, the CPU dropped back on its own, and you can't get back to sleep. A month later, two of your best engineers ask to move teams. On-call that burns people out is not just unkind; it makes incidents worse, because tired people make mistakes and experienced people leave.

## Who is on call

In most modern teams, **the team that owns a service is on call for it**: you build it, you run it. That puts the people who can fix the code next to the pager, and gives them a reason to make it reliable. SRE or platform teams support them with tooling, training and escalation, and may run on-call themselves for shared infrastructure.

Each shift usually has:

- a **primary** who receives pages first;
- a **secondary** who is paged if the primary doesn't acknowledge in a few minutes, and who helps on big incidents;
- an **escalation path** to a senior engineer or manager.

## Rotation size and shape

- **Enough people.** If each person is on call about one week in six to eight, there is time to recover between shifts. A rotation of three means on call every third week, which is too often for most teams.
- **Follow the sun.** With teams in several time zones, each covers its own daytime, so nobody is routinely woken at night.
- **Fair scheduling.** Spread weekends and holidays, and let people swap shifts easily.

## Limit the load

Google's SRE guidance aims for at most about **two incidents per 12-hour shift**. Each real incident takes time to handle, investigate and write up. If people regularly get more than that, the fix is the alerts or the service, not more resilient people.

## Every page must deserve to wake someone

A page should be:

- **Urgent**: something users feel now, or will very soon.
- **Actionable**: there is something the on-call person can do.
- **Real**: not a flapping threshold or a duplicate.

Anything else becomes a ticket for working hours, or is deleted. Alerting on SLO burn rates instead of CPU thresholds removes most of the noise, because it pages only when users are affected.

Hold a short **weekly page review**: list every page from the week and decide for each one to **fix** (the cause), **tune** (the alert) or **delete** (it wasn't useful). Twenty minutes a week is usually enough.

## Handoffs

At each shift change, the outgoing person writes a short handoff:

- open incidents and what is still being watched;
- recent and upcoming changes (deploys, migrations, launches);
- known risks ("the certificate on the payments gateway renews tomorrow").

A five-line summary prevents the next person from rediscovering everything at 3 a.m.

## Support the people

- **Compensation**: pay or time off for on-call shifts and for nights with pages.
- **Nobody alone**: a clear escalation path, and permission to wake the secondary.
- **Training**: shadow shifts with an experienced person before the first solo shift, and practice in game days.
- **Runbooks** linked from every alert.
- **Recovery**: time off after a heavy night, without having to ask.

## Tools

A paging and scheduling tool handles rotations, escalation and acknowledgement. Common choices include PagerDuty, Grafana IRM, incident.io and Rootly; Atlassian users are being moved from Opsgenie to Jira Service Management. Whatever you use, connect it to your alerting (for example Prometheus Alertmanager) and your chat tool, so pages, acknowledgements and incident channels live in one flow.

## Try it

1. Write down your team's current rotation: how many people, how often each is on call, and who is secondary.
2. Export last month's pages and sort each into fix, tune or delete.
3. Write a five-line handoff template for your next shift change.

## Common mistakes

- Paging on causes (CPU, disk) instead of user-facing symptoms.
- Tiny rotations where the same two people are always on call.
- No compensation or recovery time, so on-call quietly drives people away.
- First solo shifts with no shadowing or runbooks.

## Key terms

- **Primary and secondary**: the first and backup people paged in a shift.
- **Escalation path**: who is paged next if nobody responds or more help is needed.
- **Handoff**: the summary passed from one on-call shift to the next.
- **Page review**: a regular look at every page to fix, tune or delete it.
