# The Associate Cloud Engineer exam: four sections, AI tooling and the current guide

You've used Google Cloud for a few months: you've launched VMs, deployed something to Cloud Run and fixed an IAM error or two. The Associate Cloud Engineer certification asks whether you can do that work reliably: set up an environment, plan and build a solution, keep it running, and control who can access it. Knowing exactly what the exam covers, and how it's weighted, lets you spend your study time where it counts.

## Who the certification is for

Google describes an Associate Cloud Engineer as someone who deploys and secures applications, services and infrastructure, monitors the operations of multiple projects, and maintains enterprise solutions to meet target performance metrics. The current guide adds that they do this **supported by AI tooling**, such as Gemini Cloud Assist and the Gemini CLI.

Google recommends **6 months or more of hands-on experience** with Google Cloud. There are no prerequisites.

## Exam facts

These come from the official certification page and can change, so check it before you book:

| | Standard exam |
|---|---|
| Length | 2 hours |
| Questions | 50 to 60, multiple choice and multiple select |
| Fee | US$125 plus tax where applicable |
| Languages | English, Japanese, Spanish, Portuguese |
| Delivery | Online-proctored or at a test centre |
| Valid for | 3 years |

Google doesn't publish a pass mark or a per-section score; you receive a pass or fail result.

**Renewing:** from 180 days before your certification expires, you can take a shorter **renewal exam** (1 hour, 20 questions, US$75, English and Japanese; offered until 31 January 2027, after which you renew with the standard exam) or the standard exam again. The renewal exam leaves out the setting-up section of the guide. Once you choose the renewal path or the standard exam for a renewal, you stay on that path.

## The four sections and their weights

| Section | Weight | What it covers |
|---|---|---|
| 1. Setting up a cloud solution environment | ~20% | Resource hierarchy, organization policies, IAM in projects, Cloud Identity, APIs, quotas, Observability set-up, Cloud Asset Inventory, Workforce Identity Federation, billing accounts, budgets and exports |
| 2. Planning and implementing a cloud solution | ~30% | Compute choices (Compute Engine, GKE, Cloud Run, Cloud Run functions, Agent Runtime), storage and data products, networking, infrastructure as code and AI-assisted tools |
| 3. Ensuring successful operation of a cloud solution | ~30% | Operating VMs, GKE, Cloud Run, notebooks and agents; managing storage and databases; network changes; monitoring and logging |
| 4. Configuring access and security | ~20% | IAM policies, role types and custom roles, service accounts, impersonation, short-lived credentials and Workload Identity Federation |

Sections 2 and 3 together are about 60% of the exam, so hands-on practice with compute, data and operations pays off most.

## What the current guide added

If you studied from older material, these topics are new or more prominent:

- **AI tooling**: Gemini Cloud Assist, the Gemini CLI, Google Antigravity and Application Design Center.
- **Agents and notebooks**: Agent Runtime on Gemini Enterprise Agent Platform (formerly Vertex AI Agent Engine) and Agent Platform Workbench (formerly Vertex AI Workbench).
- **Identity**: Workforce Identity Federation and standalone organizations.
- **Infrastructure**: Hyperdisk, VM Manager, GPUs and TPUs, Cloud NGFW policies with secure Tags.
- **Data**: AlloyDB, Managed Service for Apache Kafka, NetApp Volumes, Managed Lustre and Database Center.
- **Retired**: Cloud Deployment Manager reached end of support on 31 March 2026; the guide uses Terraform and Infrastructure Manager instead.
- **Operations**: Personalized Service Health, Cloud Hub, Managed Service for Prometheus and Active Assist.

## What the questions look like

Most questions are short scenarios: a company needs something, with a constraint such as lowest cost, least operational effort or least privilege. Several answers would work; one fits the constraint best. Many name `gcloud` commands or console paths, so knowing which command group does what (`gcloud compute`, `container`, `run`, `storage`, `sql`, `iam`) helps you eliminate options quickly.

## How to study with this material

- Follow the sections in order; each ends with a 10-question quiz.
- Do the labs in your own project. Each has clean-up steps so costs stay small; set a budget alert first.
- Finish with the two full practice exams, then review every wrong answer.

## Try it

1. Open the official Associate Cloud Engineer certification page and check the current fee, length and languages.
2. Download the exam guide and mark the topics you have never used.
3. Note the two sections with the highest weight and plan more study time for them.
4. Nothing to clean up.

## Key terms

- **Exam guide**: Google's official list of sections, weights and topics.
- **Section weight**: the approximate share of questions from one section.
- **Renewal exam**: a shorter exam to renew an active certification.
- **Scenario question**: a question that describes a situation and asks for the best action.
