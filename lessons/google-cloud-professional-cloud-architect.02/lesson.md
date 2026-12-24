# Reading a case study like an architect: requirements, constraints and the executive statement

A case study is a two-page story about a company, and around a quarter of your exam questions will come from two of them. Read it like a novel and you'll remember the plot but not the details that decide answers. Read it like an architect and you'll come away with a short list of requirements, constraints and priorities, each matched to a Google Cloud design. This lesson shows you how.

## The parts of every case study

| Part | What to take from it |
|---|---|
| **Company overview** | The industry, the customers and the scale |
| **Solution concept** | Why they're moving or changing, and what success looks like |
| **Existing technical environment** | What runs today: data centres, databases, identity, monitoring, what must stay |
| **Business requirements** | Outcomes the business wants |
| **Technical requirements** | How the solution must work |
| **Executive statement** | The leader's priorities and pain points |

## Business or technical requirements

- **Business requirements** describe outcomes: "a minimum 99.9% availability", "decrease infrastructure administration costs", "on-board new insurance providers as quickly as possible".
- **Technical requirements** describe how: "a secure and high-performance connection between on-premises and Google Cloud", "consistent logging and alerting", "manage container-based environments".

Most questions test whether a design meets one specific requirement without breaking another.

## Reading the existing environment for constraints

The existing environment hides the constraints:

- **What must stay on-premises**, and for how long (legacy integrations, a mainframe).
- **What already runs on Google Cloud**, which you should build on.
- **Databases and engines in use**, which point to migration targets (MySQL to Cloud SQL, Redis to Memorystore).
- **Identity**, such as Microsoft Active Directory, which points to federation.
- **Monitoring habits**, such as email alerts that get ignored, which point to an observability fix.

## The executive statement

The executive statement tells you what the leaders care about most and what has hurt them: outages from misconfiguration, spikes in traffic, cost, slow releases, or AI ambitions. When two answers both meet the requirements, choose the one that best fits these priorities.

## Make a one-page note per case study

For each case study, write a table with three columns:

| Requirement | Matching Google Cloud design | Trap answer |
|---|---|---|
| 99.9% availability for container apps | Regional GKE cluster behind a global external Application Load Balancer | Single-zone VMs |
| Secure, high-performance link to on-premises | Redundant Dedicated or Partner Interconnect | A single VPN tunnel |
| Email alerts ignored | Cloud Monitoring alerting policies routed to on-call channels | More email |

Review these notes in the last week before the exam.

## In the exam

1. **Read the question first**, so you know what you're looking for.
2. **Check the case study** for the one requirement or constraint that decides it.
3. **Eliminate** answers that break a requirement, add unnecessary operational work, or ignore the stated priorities.
4. Among what's left, **prefer managed services** and the least operational effort, unless a requirement says otherwise.

## Worked example

Question: "The company needs 99.9% availability for its containerised customer-facing apps. What should you recommend?"

- Single-zone VMs: fail the availability requirement.
- A zonal GKE cluster: one zone is a single point of failure.
- **A regional GKE cluster behind a global load balancer:** spreads nodes across zones and routes users to healthy backends. This is the answer.
- Rewriting everything for a new platform: meets nothing extra and adds risk.

## Try it

Open the official case study PDF for one company from the certification page. Highlight business requirements in one colour and technical requirements in another, then fill in a three-column note for it.

## Exam tips

- The decisive detail is usually in the requirements or the existing environment, not the company overview.
- Numbers matter: 99.9% versus 99.99% changes the design.
- "Must stay on-premises" means hybrid connectivity, not migration.
- The executive statement breaks ties.

## Key terms

- **Constraint:** something the design must respect, such as a system that can't move.
- **Trap answer:** an option that sounds right but breaks a requirement.
- **Executive statement:** the leader's summary of priorities in a case study.
