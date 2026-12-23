# The KCNA exam: four domains, about 60 questions, 90 minutes

You have decided to learn Kubernetes and cloud native properly, and you want a certificate to show for it. Before you study a single topic, it helps to know exactly what you are aiming at: how the exam is delivered, how it is scored, and which topics carry the most marks. That way every hour of study goes where it counts.

## What KCNA is and who it is for

The **Kubernetes and Cloud Native Associate (KCNA)** is an entry-level certification from the Cloud Native Computing Foundation (CNCF) and the Linux Foundation. It checks that you understand the basics of Kubernetes and the wider cloud native ecosystem: containers, orchestration, application delivery and how cloud native systems are designed and observed.

It is a beginner (associate) level exam with no prerequisites. It suits anyone starting out:

- developers who deploy to Kubernetes and want to understand what happens underneath;
- administrators and operators moving from virtual machines to containers;
- architects and managers who need a clear map of the ecosystem;
- students who want a first, recognised step.

Many people take KCNA before the hands-on exams: the Certified Kubernetes Administrator (CKA), the Certified Kubernetes Application Developer (CKAD) and the Certified Kubernetes Security Specialist (CKS).

## How the exam is delivered and scored

| Item | What to expect |
|---|---|
| Format | Multiple-choice questions, no hands-on tasks |
| Delivery | Online and proctored, in the PSI secure browser |
| Time | 90 minutes |
| Questions | About 60 |
| Pass mark | About 75% |
| Fee | US$250, including one retake (two attempts in all) |
| Scheduling | 12 months to take the exam after you buy it |
| Validity | 2 years |

The certification page does not print the question count or the pass mark. The figures above come from the Linux Foundation's documentation for its multiple-choice exams and from long-standing candidate reports, so **check the official Linux Foundation and CNCF pages before you book**: exam facts change, and the official page always wins.

Proctored means someone watches you through your webcam while you sit the exam. You need a quiet room, a clear desk, a working webcam and microphone, and a government-issued ID.

## The four domains and their weights

The curriculum splits the exam into domains, and each domain has a weight: the share of the questions that come from it.

| Domain | Weight | What it covers |
|---|---|---|
| Kubernetes Fundamentals | 44% | Core concepts, administration, scheduling, containerization |
| Container Orchestration | 28% | Networking, security, troubleshooting, storage |
| Cloud Native Application Delivery | 16% | Application delivery, debugging |
| Cloud Native Architecture | 12% | Observability, ecosystem and principles, community and collaboration |

On about 60 questions, 44% means roughly 26 questions on Kubernetes Fundamentals alone. Together, the first two domains make up 72% of the exam.

## What changed in November 2025

The curriculum was updated for exams taken on or after **24 November 2025**. The date you sit the exam decides which version you get.

- There are now **four** domains instead of five.
- The separate observability domain (8%) was folded into **Cloud Native Architecture**, which now weighs 12% (it was 16% without observability).
- Kubernetes Fundamentals went from 46% to 44%.
- Container Orchestration went from 22% to 28%.
- Cloud Native Application Delivery went from 8% to 16%.

Older study material that lists five domains weighted 46/22/16/8/8 is out of date. If a book, video or practice test still shows a separate observability domain, use it with care.

## Which Kubernetes version to learn

The curriculum names no Kubernetes version. Kubernetes v1.38 is current in December 2026, so the material here teaches current Kubernetes and points out recent changes as they come up: the retired Ingress NGINX controller and the Gateway API, native sidecar containers, in-place Pod resize, and older removals such as dockershim and PodSecurityPolicy.

## Why KCNA can lead further

KCNA is one of the five certifications that together earn the **Kubestronaut** title from the CNCF. The other four are the Kubernetes and Cloud Native Security Associate (KCSA), CKA, CKAD and CKS. You don't need to plan that far today, but it shows where KCNA sits: the foundation the other four build on.

## How the study path maps to the domains

The sections follow the domains and their weights:

- **Kubernetes Fundamentals** gets the most sections, because it carries the most marks: architecture, the API and objects, workloads, scheduling and containers.
- **Container Orchestration** follows with networking, security, storage and troubleshooting.
- **Cloud Native Application Delivery** covers CI/CD, GitOps, Helm and rollouts.
- **Cloud Native Architecture** covers serverless, open standards, observability and the CNCF community.

Each lesson is tagged with its domain. Free hands-on labs run on a kind cluster (Kubernetes in Docker) in a GitHub Codespace or on your own computer, so you practise what you read. Every section ends with a 10-question quiz, and two full-length practice exams at the end test you by the official weights.

## Try it

1. Open the official KCNA page on the Linux Foundation training site and the CNCF certification page.
2. Write down the current duration, fee, retake policy and validity, and compare them with the table above.
3. Download the curriculum PDF from the CNCF curriculum repository on GitHub and check that it lists four domains with the weights 44, 28, 16 and 12.
4. Note today's date and the date you plan to sit the exam, so you know which curriculum applies.

## Common mistakes

- Studying from five-domain material without noticing that observability has moved into Cloud Native Architecture.
- Spending equal time on every domain, when the first two carry 72% of the marks.
- Treating "about 60 questions, 75% to pass" as fixed rules instead of checking the official page.
- Forgetting that the fee includes one retake, then panicking after a first attempt that doesn't go well.

## Key terms

- **KCNA**: Kubernetes and Cloud Native Associate, an entry-level CNCF certification.
- **Domain**: a topic area of the exam curriculum.
- **Weight**: the share of exam questions that come from a domain.
- **Proctored**: watched by an invigilator, here online through your webcam.
- **Kubestronaut**: the CNCF title for holding KCNA, KCSA, CKA, CKAD and CKS.
