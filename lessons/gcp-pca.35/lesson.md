# Supporting solutions in production: Customer Care, Service Health and escalation

On a Monday morning, users report that an application is timing out. The help desk doesn't know who owns it, the project team that built it has moved on, and by the time someone opens a support case with Google, it says only "app is slow". Meanwhile, a Google Cloud incident in that region was already posted, and nobody saw it. Supporting a solution in production is a design task: decide who answers, how issues reach Google, and how users are kept informed, before go-live.

## Google Cloud Customer Care

Google Cloud Customer Care offers paid support plans on top of the free Basic support, which covers billing questions.

| Plan | Typical fit | What it adds |
|---|---|---|
| **Standard** | Development, test and smaller production workloads | Technical support cases with response targets suited to non-critical work |
| **Enhanced** | Business-critical production workloads | Faster response targets, around-the-clock response for high-impact issues |
| **Premium** | Enterprises with mission-critical workloads | The fastest response for critical issues and a named **Technical Account Manager (TAM)** who knows your environment |

Response targets, hours, prices and extra services change, so check the current Customer Care page before you recommend a plan. Choose the plan from the business impact of an outage, not only from cost.

## Support cases

Cases have a **priority** that reflects business impact:

- **P1, critical impact**: a production service is unusable.
- **P2, high impact**: production use is severely impaired.
- **P3, medium impact**: use is partly impaired.
- **P4, low impact**: general questions and minor issues.

Which priorities and response targets you can use depends on your plan. A good case includes:

- the project ID, product, region or zone and resource names;
- when it started, with the time zone, and whether it is still happening;
- exact error messages, request or trace IDs and relevant logs;
- what changed recently, and steps to reproduce;
- the business impact, which justifies the priority.

If a case is not progressing as the impact requires, raise the priority when the impact has grown, or **escalate** the case through the console, where your plan offers escalation.

## Is it Google or is it us?

- **Personalized Service Health** shows Google Cloud incidents that affect the products and locations **your** projects use. You can view it in the console, read it through an API, and set alerts through Cloud Monitoring so on-call engineers hear about a Google-side incident quickly.
- The public **Google Cloud Service Health** dashboard shows broad incidents for everyone, without the context of your projects.

Checking these early saves hours of debugging your own code during a provider incident.

## Your own support model

- **Tiers**: tier 1 (help desk: triage, known fixes from the knowledge base), tier 2 (on-call operations: runbooks, diagnosis), tier 3 (engineering or specialists), then the vendor.
- **Runbooks** for known failures, linked from alerts.
- An **on-call rotation** with clear escalation paths and handover between shifts.
- A **status page** to tell users what is happening and when the next update is due.

## Knowledge base and handover

When a project ends, operations inherits the solution. A good **handover** includes architecture documents, runbooks, dashboards and alerts, known issues, access, support contacts and a period where both teams work together. Every resolved ticket can improve the **knowledge base**, so tier 1 can solve more on its own.

## Measuring support quality

- **Time to acknowledge**: how fast someone starts work.
- **Time to resolve**: how long until users are back to normal.
- **Ticket trends**: volume by cause, repeat issues and reopened tickets.

Rising repeat issues point to problems that need a permanent fix, not more support staff.

## Worked example

Users report timeouts. The help desk checks the status page and knowledge base, then pages the on-call engineer. On-call follows the runbook and checks Personalized Service Health, which shows a Google Cloud networking incident in the application's region. On-call opens a P2 case with the project, region, times, request IDs and impact, mentions the incident, updates the status page and fails over to the second region while Google works on the incident. The postmortem adds a Service Health alert to the on-call channel.

## Try it

1. Enable the Service Health API in a test project: `gcloud services enable servicehealth.googleapis.com`.
2. In the console, open **Personalized Service Health** and look at the events list and the option to create alerts.
3. Look at the public incident feed: `curl -s https://status.cloud.google.com/incidents.json | head -c 600`.
4. Open **Support > Cases** in the console to see the case form and the priority choices (you don't need to submit a case).
5. Clean up: `gcloud services disable servicehealth.googleapis.com` if you don't want to keep it.

## Exam tips

- "Need a named contact who knows our environment" points to Premium Support with a TAM.
- "Find out quickly whether Google Cloud is having an incident affecting us" points to Personalized Service Health with alerts.
- Set a case's priority from business impact, and include the details listed above.
- A support model needs tiers, runbooks, on-call and a way to inform users.

## Key terms

- **Customer Care:** Google Cloud's support plans.
- **TAM:** Technical Account Manager, a named Google contact in Premium Support.
- **Personalized Service Health:** Google Cloud incidents that affect your own projects.
- **Time to acknowledge / time to resolve:** core support quality measures.
