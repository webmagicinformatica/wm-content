# The CAPA exam: four Argo projects, 90 minutes, multiple choice

Your team already runs applications on Kubernetes. Someone suggests Argo CD for deployments, someone else wants Argo Workflows for nightly jobs, and a third person asks how canary releases would work. The Certified Argo Project Associate exam, or CAPA, checks that you can answer all of those questions with confidence. This page explains who the exam is for, how it is built and how the study path lines up with it.

## Who the CAPA is for

The CAPA is an associate-level certification from the Linux Foundation and the Cloud Native Computing Foundation (CNCF). It is aimed at engineers who deliver and run software on Kubernetes with the Argo projects:

- platform, DevOps and site reliability engineers
- developers who use GitOps and workflows in their daily work

There are no formal prerequisites. You are expected to know basic Kubernetes: pods, Deployments, Services, namespaces, YAML manifests and `kubectl`.

## The four domains and their weights

The official curriculum has four domains. The weight tells you roughly what share of the questions comes from each one.

| Domain | Weight | What it covers |
|---|---|---|
| Argo Workflows | 36% | Workflow fundamentals, the spec, templates, DAGs, artifacts, data processing |
| Argo CD | 34% | GitOps fundamentals, syncing, the Application, Helm and Kustomize, reconciliation patterns |
| Argo Rollouts | 18% | Rollout fundamentals, canary and blue-green strategies, AnalysisTemplate and AnalysisRun |
| Argo Events | 12% | Event fundamentals, components and architecture |

Two things stand out. Argo Workflows carries the most weight, slightly more than Argo CD. And together, those two domains make up 70% of the exam, so they deserve 70% of your study time.

## How the exam is delivered

- **Online and proctored.** You take it from your own computer while a remote proctor watches through your camera.
- **Multiple choice.** You pick answers; you don't type commands into a live cluster.
- **90 minutes.**
- **About 60 questions** and a **pass mark around 75%**. These two numbers are reported by candidates and community write-ups. The Linux Foundation page does not state them, so check the current candidate handbook before you book.

## Price, retake and validity

At the time of writing, the official Linux Foundation page lists:

- a price of US$250 for the exam (bundles with a course or a subscription are also offered)
- one free retake
- 12 months from purchase to take the exam
- a certification that stays valid for 2 years

These details change, so always check the official Linux Foundation certification page before you pay.

## What the exam actually tests

Because the exam is multiple choice, it tests understanding rather than typing speed. Expect three kinds of question:

1. **Concepts.** What GitOps means, what a controller does, why progressive delivery beats a plain rolling update.
2. **Resources and fields.** Each Argo project adds its own Kubernetes resources, such as `Application`, `Workflow`, `Rollout` and `Sensor`. Questions ask about their main fields and defaults, for example whether automated sync prunes by default.
3. **Scenarios.** A team needs something; which tool, resource or field solves it? For example, "run a report every night" points to a `CronWorkflow`.

Hands-on practice still matters. The fastest way to remember a field is to have typed it, broken it and fixed it.

## How the study path maps to the domains

The material follows the exam, one project at a time:

| Part of the path | Domain |
|---|---|
| Start here: the exam, Kubernetes basics for Argo, your lab | All four |
| Argo CD fundamentals, synchronizing, Helm and Kustomize, reconciliation patterns | Argo CD |
| Argo Workflows fundamentals, steps and DAGs, artifacts and data processing | Argo Workflows |
| Argo Rollouts: progressive delivery | Argo Rollouts |
| Argo Events: event-driven automation | Argo Events |
| Final review and exam strategy | All four |

Each part ends with a 10-question quiz. Most parts have a short guided lab on a free local cluster. At the end, two full practice exams mix questions from all four domains in the same proportions as the real exam.

## A worked example: planning your time

Say you have 20 hours to study. Split them by weight:

- Argo Workflows: about 7 hours
- Argo CD: about 7 hours
- Argo Rollouts: about 3.5 hours
- Argo Events: about 2.5 hours

Then adjust. If you already use Argo CD at work, move two hours from Argo CD to Argo Workflows. Keep the practice exams for the end, and spend time on the questions you got wrong.

## Try it

1. Open the Linux Foundation CAPA certification page and the CNCF curriculum.
2. Write down the current price, the retake policy and how long the certification is valid.
3. Download the candidate handbook and look for the number of questions and the pass mark.
4. Split your available study hours across the four domains by weight.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- **Studying Argo CD only.** Many people know Argo CD from work and skip Workflows. Workflows carries the most weight.
- **Trusting old numbers.** The price, the question count and the pass mark change. Check the official page and the handbook.
- **Memorising without practice.** Scenario questions are easier when you have run the tools yourself.
- **Ignoring Argo Events.** It is the smallest domain, but 12% is still several questions.

## Key terms

- **CAPA**: Certified Argo Project Associate, the CNCF associate-level Argo certification.
- **Domain**: one of the four exam areas, each with a weight.
- **Proctored exam**: an exam watched by a remote invigilator through your camera.
- **Candidate handbook**: the Linux Foundation document with the exam rules and policies.
