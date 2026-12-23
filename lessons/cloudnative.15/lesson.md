# Cloud native roles: DevOps, SRE, platform engineering and internal developer platforms

Three job adverts arrive in the same week: DevOps engineer, site reliability engineer and platform engineer. All three mention Kubernetes, CI/CD and monitoring. They sound alike, but each role owns a different part of the work. Knowing the difference helps you read a job advert, talk to the right team, and decide what to learn.

## DevOps: a culture and a set of practices

**DevOps** joins development and operations so they work as one team instead of handing work over a wall. It is a culture and a set of practices first, and a job title second.

- **Automation**: builds, tests and deployments run through CI/CD pipelines, not by hand.
- **Shared ownership**: the team that builds a service also cares about how it runs in production.
- **Fast feedback**: small, frequent changes, with monitoring that shows quickly when something breaks.

## Site Reliability Engineering (SRE)

**SRE** began at Google. It treats operations as a software problem and solves it with engineering.

- **SLOs**: a service level objective is a reliability target, such as 99.9% of requests successful over 30 days. It is measured with a service level indicator (SLI).
- **Error budgets**: the gap between the SLO and 100%. While budget remains, teams can ship faster; when it is spent, they slow down and fix reliability first.
- **Toil reduction**: toil is manual, repetitive work that a machine could do. SREs automate it away.
- **Incident response and blameless postmortems**: after an incident, the team writes up what happened and what to change, focusing on the system, not on blaming a person.

SRE is often described as one concrete way to put DevOps ideas into practice.

## Platform engineering and internal developer platforms

**Platform engineering** is a newer discipline. A platform team builds an **internal developer platform (IDP)**: a set of tools, services and automation that other teams use to build and run their software.

- **Golden paths** are tested, supported ways to do common jobs, such as creating a new service, getting a database or setting up a pipeline.
- **Self-service**: application teams use the platform directly instead of opening a ticket and waiting.
- **Platform as a product**: the platform team treats developers as its customers and improves the platform from their feedback.
- **Backstage**, a CNCF project, is a popular **developer portal**: the front door where developers find services, documentation and templates for golden paths. A portal is not the whole platform; it sits in front of it.

## Other personas you will meet

| Persona | What they own |
|---|---|
| Cluster administrator | Installing, upgrading, securing and backing up clusters |
| Application developer | Building services and shipping them as workloads |
| Security engineer (DevSecOps) | Building security into every stage of delivery, from code to runtime |
| Cloud architect | How the pieces fit together across clouds, networks and services |
| FinOps practitioner | Helping engineering teams see and own what the cloud costs |

## How the roles meet on Kubernetes

A worked example: one organisation, one shared cluster.

1. The **platform team** runs the Kubernetes clusters and sets policies, such as Pod Security levels, quotas and network rules.
2. It builds the **developer platform**: a template for a new service, a pipeline, default monitoring and sensible resource limits.
3. A **developer** follows the golden path to create a service and ships it through the platform, without needing to know every detail of the cluster.
4. The platform **deploys** the workload with the right security settings, monitoring and limits already in place.
5. The **SRE team** owns the reliability targets: it watches the SLOs and leads the response when an incident happens.

In a small company one person may do all of this. In a large one, each step can be a separate team.

## The CNCF and your career

The CNCF and the Linux Foundation offer five Kubernetes certifications:

- Kubernetes and Cloud Native Associate (KCNA) and Kubernetes and Cloud Native Security Associate (KCSA), at associate level;
- Certified Kubernetes Administrator (CKA), Certified Kubernetes Application Developer (CKAD) and Certified Kubernetes Security Specialist (CKS), which are hands-on exams.

People who hold all five earn the **Kubestronaut** title. The community is also a place to learn: local meetups, KubeCon + CloudNativeCon, and contributing to the projects you use.

## Try it

You need only a notebook or a text editor.

1. Pick a service you know, such as a login page.
2. Write one SLI for it, for example "the share of login requests that succeed in under one second".
3. Set an SLO, for example 99.9% over 30 days, and work out the error budget: 0.1% of requests in that window.
4. List three tasks your team does by hand every week. Mark which ones are toil an SRE would automate, and which ones a platform golden path could remove.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Exam questions often describe a team's work and ask for the role. Golden paths and self-service point to platform engineering; SLOs and error budgets point to SRE.
- DevOps is a culture and set of practices, not a single tool or team.
- Toil means manual, repetitive, automatable work, and SREs aim to reduce it.
- Backstage is a developer portal, and a CNCF project; it is the front of a platform, not the whole platform.
- Blameless postmortems focus on fixing the system, not on finding someone to blame.

## Key terms

- **DevOps**: a culture and practices joining development and operations.
- **SRE**: Site Reliability Engineering, operations run as an engineering discipline.
- **SLO**: service level objective, a reliability target.
- **Error budget**: the unreliability an SLO allows.
- **Toil**: manual, repetitive work that a machine could do.
- **Internal developer platform (IDP)**: the tools and automation a platform team offers to other teams.
- **Golden path**: a supported, ready-made way to do a common job.
