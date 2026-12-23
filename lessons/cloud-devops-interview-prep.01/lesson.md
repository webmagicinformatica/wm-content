# Cloud and DevOps roles: what each job does and what its interviews test

Search a job portal for "DevOps" and you get hundreds of results. One company wants someone to build Terraform modules on AWS. Another wants someone to look after Jenkins pipelines. A third calls the role "DevOps" but asks mostly about Linux, monitoring and being on call. Same word, three different jobs.

Job titles are like restaurant menus. The same dish has different names in different places, so you read the ingredients, not the name. In hiring, the ingredients are the duties and the tools listed in the job description. This page describes the five roles you will see most often, what each one does day to day, and what its interviews test. Then you pick one target role.

## The five common roles

### Cloud engineer

A cloud engineer builds and runs infrastructure on a public cloud such as AWS, Microsoft Azure or Google Cloud. The daily work is networks (virtual networks, subnets, firewall rules), identity and access, compute (virtual machines, containers, serverless functions), storage, and keeping an eye on cost. Infrastructure as code tools such as Terraform are common.

### DevOps engineer

A DevOps engineer helps developers ship software quickly and safely. The daily work is CI/CD pipelines (continuous integration and delivery: build, test and release automation), containers, infrastructure as code and release automation. A large part of the job is working with developers: understanding how they build and fixing what slows them down.

### Site reliability engineer (SRE)

An SRE keeps services reliable. The work starts from reliability targets: a service level objective (SLO) says, for example, what share of requests must succeed over a month. SREs build monitoring and alerts, take part in on-call rotations, lead incident response and write postmortems. They also automate **toil**, the repetitive manual work that grows with the size of the system.

### Platform engineer

A platform engineer builds the internal platform that other teams build on. Instead of each team setting up its own pipelines, clusters and monitoring, the platform team offers **golden paths**: ready-made, supported ways to create a service, deploy it and observe it. Many platforms are based on Kubernetes, with templates and a self-service portal on top.

### Cloud support and operations

Cloud support engineers, operations engineers and NOC (network operations centre) engineers handle tickets, monitor systems, follow runbooks and escalate problems. These roles are a common first step into cloud work, because they teach troubleshooting on real systems. Many people later move from support into cloud, DevOps or SRE roles once they have hands-on experience to show.

## Why titles vary

There is no standard definition behind any of these titles. A small startup may have one "DevOps engineer" who does all five jobs. A large company may split them across separate teams. Some companies call SRE work "production engineering" or "reliability engineering". So always read the responsibilities and the must-have skills before you decide whether a job fits you.

## What the interviews test

Most cloud and DevOps interview loops test five things, in different proportions:

- **Fundamentals:** Linux, networking, how the web works, Git.
- **Hands-on tools:** the cloud, pipeline, container and IaC tools you claim.
- **Troubleshooting:** a scenario such as "the site returns 502, what do you check?"
- **Design:** sketching a system and explaining trade-offs.
- **Behaviour:** ownership, teamwork, how you handle mistakes and pressure.

| Role | Core tools | Interviews lean towards |
|---|---|---|
| Cloud engineer | AWS, Azure or Google Cloud, Terraform, networking | Cloud fundamentals, networking, design |
| DevOps engineer | Git, CI/CD tools, Docker, Kubernetes, Terraform | Pipelines, containers, hands-on tasks |
| SRE | Linux, monitoring tools, scripting, Kubernetes | Troubleshooting, monitoring, incidents |
| Platform engineer | Kubernetes, templates, CI/CD, IaC | Design, Kubernetes depth, developer experience |
| Cloud support | Ticketing, Linux, cloud consoles, runbooks | Fundamentals, troubleshooting, communication |

Treat the table as a guide, not a rule. The only reliable way to know the rounds for a specific job is to ask the recruiter.

## Worked example: reading past the title

Asha has two years in an IT helpdesk and is learning Docker and GitHub Actions. She finds two jobs:

1. "DevOps Engineer": maintain Linux servers, respond to alerts, write shell scripts, join an on-call rotation.
2. "Cloud Engineer": build pipelines in GitHub Actions, containerise services, write Terraform.

By the ingredients, the first is close to an SRE or operations role and the second is close to a DevOps role. Asha wants pipeline work, so the second job is her better match, even though its title is not the one she searched for.

## Pick one target role

Choose one role now. A focused target makes every later step easier: your skills map, your resume summary, which projects you build and which questions you practise. You can change the target later. If you are early in your career and unsure, cloud support or a junior DevOps role is a sensible start.

## Try it

1. Open any job portal or LinkedIn and search for two of the titles above in your city or for remote work.
2. Open three results for each title and read only the responsibilities.
3. For each job, write which of the five roles it really matches.
4. Pick your target role and write it in one sentence, for example: "Junior DevOps engineer working on pipelines and containers."

## Common mistakes

- Choosing jobs by title alone and missing well-matched roles with a different name.
- Preparing for "DevOps" in general instead of for one role, so your resume and practice say nothing specific.
- Assuming support roles are a dead end; they build the troubleshooting skill every other role tests.
- Ignoring the behaviour round; every role has one.

## Key terms

- **SRE (site reliability engineer):** an engineer who keeps services reliable using targets, monitoring and automation.
- **SLO (service level objective):** a reliability target, such as the share of requests that must succeed.
- **Toil:** repetitive manual operations work that can be automated.
- **Golden path:** a ready-made, supported way for teams to build and run a service on a platform.
- **Interview loop:** the full set of rounds for one job.
