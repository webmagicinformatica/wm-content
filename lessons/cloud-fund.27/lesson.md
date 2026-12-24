# Well-architected frameworks: the pillars AWS, Azure and Google Cloud agree on

A team has a web app running in the cloud. It works, but is it good? Would it survive a zone failure? Is anyone paying for idle servers? Could an attacker reach the database? Instead of guessing, you can review the design against a **well-architected framework**. All three big providers publish one, and they agree on far more than they differ.

## What a framework is

A **well-architected framework** is a set of best practices, design principles and review questions, grouped into **pillars**: the qualities a good cloud design should have. You use it to review a design, find risks and decide what to improve first. It is guidance, not a certification. Reviews work best with the people who run the system, looking at what actually runs rather than a diagram. If you learn one framework well, the other two read quickly.

## AWS Well-Architected Framework

Six pillars:

1. **Operational excellence**: running and improving the system, with automation and learning from failures.
2. **Security**: protecting data, systems and identities.
3. **Reliability**: working correctly and recovering from failures.
4. **Performance efficiency**: using resources efficiently as demand changes.
5. **Cost optimization**: avoiding unnecessary cost.
6. **Sustainability**: reducing the environmental impact of the workload.

The **AWS Well-Architected Tool** in the console walks you through the review questions for a workload and records the risks it finds.

## Azure Well-Architected Framework

Five pillars: **reliability**, **security**, **cost optimization**, **operational excellence** and **performance efficiency**. Microsoft provides an online **Azure Well-Architected Review** assessment, and **Azure Advisor** gives recommendations grouped by the same pillars, based on your actual resources. Azure has no sustainability pillar, but Microsoft publishes separate guidance on sustainable workloads.

## Google Cloud Well-Architected Framework

Pillars for **operational excellence**, **security** (with privacy and compliance), **reliability**, **cost optimization**, **performance optimization** and **sustainability**. Google also publishes **perspectives** that apply the pillars to particular kinds of workload, such as **AI and ML**.

## How they line up

| Quality | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Running and improving | Operational excellence | Operational excellence | Operational excellence |
| Protection | Security | Security | Security |
| Surviving failure | Reliability | Reliability | Reliability |
| Using resources well | Performance efficiency | Performance efficiency | Performance optimization |
| Spending wisely | Cost optimization | Cost optimization | Cost optimization |
| Environmental impact | Sustainability | Separate sustainability guidance, not a pillar | Sustainability |

## The shared ideas

Whichever framework you read, the same principles come up:

- **Design for failure**: assume parts will fail, and spread across zones.
- **Automate**: build with infrastructure as code, deploy through pipelines, recover automatically.
- **Secure every layer**: identity, network, data and application, with least privilege.
- **Measure and right-size**: monitor real use and match resources to it.
- **Prefer managed services**: let the provider run what isn't your speciality.
- **Keep improving**: review regularly, not once.

## A quick review of a simple web app

A web app runs on one virtual machine with a database on the same machine, deployed by hand.

| Pillar | Finding | Improvement |
|---|---|---|
| Reliability | One machine in one zone: a single point of failure | A scaling group across zones behind a load balancer; a managed database with a standby |
| Security | SSH open to the internet; database on the web server | Browser-based access; database in a private subnet |
| Cost optimization | A large machine mostly idle | Rightsize, and scale out when busy |
| Operational excellence | Manual deployments, no alerts | Infrastructure as code, a pipeline, alerts on errors and response time |
| Performance efficiency | Images served from the server | A CDN for static content |
| Sustainability | Machine runs at low use all day | Right-size and scale down when quiet |

You don't need to fix everything at once. Start with the highest risks, usually security and reliability, and review again in a few months. Trade-offs are normal: aim for a sensible balance, not a perfect score.

## Try it

1. Open the AWS Well-Architected Framework, the Azure Well-Architected Framework or the Google Cloud Well-Architected Framework documentation.
2. Pick one pillar and read its design principles.
3. Apply three of its questions to an application you know, and write down one improvement.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Treating a review as a one-time exam instead of a regular habit.
- Trying to score perfectly on every pillar, when trade-offs are normal (more reliability often costs more).
- Reviewing the design on paper and not the system that actually runs.
- Ignoring the cost and sustainability pillars until the bill arrives.

## Key terms

- **Well-architected framework**: a provider's best practices and review questions for cloud designs.
- **Pillar**: one quality the framework covers, such as reliability or security.
- **Design principle**: a general rule within a pillar.
- **Well-Architected Tool**: the AWS console tool for running reviews.
- **Perspective**: Google Cloud guidance that applies the pillars to a type of workload.
- **Trade-off**: improving one quality at the expense of another.
