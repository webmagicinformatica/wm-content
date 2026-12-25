# Start here: reliability, platforms and how this path works

Every growing engineering organisation hits two problems. The first: services break in ways users notice, alerts fire all night, and nobody can say whether the system is "reliable enough". The second: developers spend days on tickets, YAML and tool setup before they can ship a line of code. This course teaches the two disciplines built to solve them: **site reliability engineering (SRE)** and **platform engineering**.

## Two problems, two answers

| Problem | Discipline | Its answer |
|---|---|---|
| Services break in ways users notice | SRE | Measurable reliability targets, error budgets, sustainable on-call, learning from incidents |
| Developers drown in tickets and tools | Platform engineering | A self-service internal developer platform, built and run as a product |

**SRE** treats reliability as a feature you can measure and trade off. You choose **SLIs** (what to measure, such as the share of successful requests), set **SLOs** (targets, such as 99.9% over 28 days) and spend the difference, the **error budget**, on shipping changes. When the budget runs out, reliability work comes first.

**Platform engineering** builds an **internal developer platform (IDP)**: the tools, templates and self-service workflows that let teams create, deploy and run services without filing tickets. A good platform is treated as a **product**: it has users (developers), research, a roadmap and measures of success.

An analogy: SRE is a hospital's emergency and quality team, measuring outcomes and learning from every incident. Platform engineering is the team that designs the hospital so the right thing is the easy thing for every doctor.

## Where they meet

The two fit together. The platform makes the **reliable way the easy way**: a **golden path** template can create a new service that already has SLOs, dashboards, alerts and a runbook. SRE practice then measures whether the platform's services meet their targets, and feeds incidents back into the platform's roadmap.

## The path through the course

1. **Principles**: what SRE and platform engineering each are, and how they relate to DevOps.
2. **SLIs and SLOs**: choosing what to measure and setting targets and error budget policies.
3. **Measuring and alerting**: Prometheus SLIs, SLOs as code with Sloth, multi-window burn-rate alerts and dashboards.
4. **Toil, capacity and resilient design**: removing manual work, load testing and designing for failure.
5. **Incident response**: on-call, severity, roles, communication and mitigation.
6. **Learning from incidents**: blameless postmortems, chaos engineering and game days.
7. **Platform as a product**: platform teams, developer journeys and golden paths.
8. **Backstage**: the software catalog, TechDocs, software templates and plugins.
9. **Self-service and guardrails**: GitOps with Argo CD, infrastructure APIs, policy as code and multi-tenancy.
10. **Measuring**: DORA metrics, developer experience and cost.
11. **AI in reliability and platforms**: AI-assisted operations and platforms for AI workloads.
12. **Capstone**: review a platform and its reliability practice end to end.

## The labs

Every lab runs in one repository, `platform-lab`, opened in a **GitHub Codespace** (a cloud development machine in your browser). Inside it you create a **kind** Kubernetes cluster and run a demo service, **podinfo**. Over the course you add Prometheus and Grafana, Sloth, k6, Chaos Mesh, Kyverno, Argo CD and Backstage. You don't need a cloud account or a card. The free monthly Codespaces hours cover the labs if you stop the Codespace when you finish.

## How to study

For each topic: **watch** the video, **read** the notes, **do** the lab, then take the **quiz**. The skills stick best when you apply them to something real, so as you go, write SLOs and a postmortem for a service you know, at work or in a side project.

## Try it

1. Write down one service you rely on and one thing about it that annoys its users.
2. Write down one task that takes a developer on your team more than a day before they can ship.
3. Keep both notes: you'll come back to them when you set SLOs and design a golden path.

## Common mistakes

- Treating SRE as a job title for the operations team, instead of a set of practices.
- Building a platform nobody asked for, without talking to developers first.
- Watching the videos but skipping the labs.

## Key terms

- **SRE**: site reliability engineering, an engineering approach to running reliable services.
- **SLI / SLO**: a measure of service health, and the target for it.
- **Error budget**: the unreliability an SLO allows.
- **Internal developer platform (IDP)**: self-service tools and workflows for developers.
- **Golden path**: a supported, paved way to do a common task.
