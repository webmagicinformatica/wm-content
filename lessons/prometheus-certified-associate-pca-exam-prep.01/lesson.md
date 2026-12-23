# The PCA exam: five domains, 60 questions, 90 minutes

Your team runs Prometheus, you write a few queries each week, and you wonder whether you know it well enough to prove it. The Prometheus Certified Associate (PCA) exam from the CNCF and the Linux Foundation is one way to find out. Before you study, it helps to know exactly how the exam is delivered, how it is scored and where the marks are.

## Who the PCA is for

The PCA is for engineers who monitor applications and infrastructure with Prometheus: site reliability engineers (SREs), DevOps and platform engineers, developers and operators. It is an associate-level exam. There are no prerequisites, so you don't need another certification first.

It tests foundational knowledge: observability concepts, how Prometheus works, PromQL (the Prometheus query language), instrumentation, exporters, alerting and dashboards. It does not ask you to type commands into a live system.

## The format

| Item | What to expect |
|---|---|
| Delivery | Online, proctored, in a secure browser (PSI) |
| Questions | 60 multiple-choice questions |
| Time | 90 minutes |
| Passing score | 75% or above |
| Result | A score report by email within 24 hours |

Ninety minutes for 60 questions gives you an average of 90 seconds per question. Many questions show a short query or configuration snippet and ask what it does, so practice reading PromQL quickly.

## The five domains and their weights

The CNCF curriculum splits the exam into five domains:

| Domain | Weight | About 60 questions means |
|---|---|---|
| PromQL | 28% | about 17 questions |
| Prometheus Fundamentals | 20% | about 12 questions |
| Observability Concepts | 18% | about 11 questions |
| Alerting and Dashboarding | 18% | about 11 questions |
| Instrumentation and Exporters | 16% | about 10 questions |

The question counts are only estimates from the weights. The point is clear, though: PromQL is the largest domain, more than a quarter of the exam, and it also appears inside other domains, because alerting rules, recording rules and dashboards are all written in PromQL.

## Fee, retake and validity

At the time of writing, the exam costs US$250, and that includes one free retake. You have 12 months after purchase to sit the exam. Once you pass, the certification is valid for 2 years; to renew it, you pass the exam again before it expires.

Prices, retake rules and policies change. Check the official Linux Foundation page for the PCA before you buy, and read the candidate handbook for the exam-day rules.

## Which Prometheus version?

The curriculum names no Prometheus version. The current release line is Prometheus 3, so the lessons teach Prometheus 3: its web UI, its defaults and its query behaviour. Much study material online was written for Prometheus 2.x. Where the two differ, for example in the names of UI pages or in how range selectors treat the edge of a window, the lessons say so, and a dedicated lesson near the end lists the changes.

The good news is that the core of the exam is the same in both: the data model, PromQL, rules and Alertmanager.

## How the course maps to the domains

The course follows the curriculum domain by domain:

- **Observability Concepts**: one section on metrics, logs, traces, push and pull, service discovery and SLOs.
- **Prometheus Fundamentals**: two sections, one on architecture and the data model, one on configuration, scraping and limits.
- **PromQL**: three sections, on selecting data and rates, on aggregation and operators, and on histograms, timestamps and recording rules.
- **Instrumentation and Exporters**: one section on client libraries, naming, exporters, the blackbox exporter and the Pushgateway.
- **Alerting and Dashboarding**: two sections, one on alerting rules and Alertmanager, one on Grafana and SLO alerts.
- A practice section on Kubernetes and Prometheus 3, then a final review.

PromQL gets three sections because it has the highest weight and because it is the skill that takes longest to build. You learn it by writing queries, not by reading about them.

Every section ends with a 10-question quiz. Most sections have a guided lab in one Docker Compose project, built up step by step. At the end, two full mock exams in the same format as the real one show you whether you are ready.

## A worked example: planning your study time

Say you have four weeks and about five hours a week, 20 hours in total. Split them roughly by weight, with extra time for PromQL practice:

- PromQL: 7 hours, most of it in the labs, writing and reading queries.
- Prometheus Fundamentals: 4 hours.
- Observability Concepts: 3 hours.
- Alerting and Dashboarding: 3 hours.
- Instrumentation and Exporters: 3 hours.

Then sit the first mock exam, list the topics you missed, study them, and sit the second.

## Try it

1. Open the official PCA page on the Linux Foundation training site and note the current price, retake rule and validity.
2. Open the CNCF curriculum for the PCA and find the five domains and their weights.
3. Write down your study plan: hours per domain, and a date for each mock exam.

## Common mistakes

- Treating PromQL as one topic among five. At 28% it is the largest domain, and it appears in alerting and dashboard questions too.
- Studying only from Prometheus 2.x material without checking what changed in Prometheus 3.
- Relying on prices or rules from an old blog post instead of the official Linux Foundation page.
- Reading about queries without running them. Short labs teach PromQL faster than any summary.
- Booking the exam before sitting a full mock exam under time pressure.

## Key terms

- **PCA**: Prometheus Certified Associate, the CNCF associate-level exam on Prometheus and observability.
- **Domain**: one of the five topic areas of the curriculum, each with a weight.
- **Weight**: the share of exam questions that comes from a domain.
- **Proctored exam**: an exam watched by a remote proctor through your webcam and screen.
- **PromQL**: the Prometheus query language, used in queries, rules and dashboards.
