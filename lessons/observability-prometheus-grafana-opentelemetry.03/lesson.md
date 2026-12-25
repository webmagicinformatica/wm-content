# Where to go next: certifications, careers and keeping current

You can now instrument a service, run a Collector, query metrics, logs and traces, build dashboards and alerts, and follow an incident from a page to its cause. The tools will keep changing: several of the ones you used reached a new major version or replaced an older tool in the last couple of years. This page is about turning what you built into a credential, a job and a habit of keeping up.

## Certifications that fit

Two Linux Foundation and CNCF certifications match these skills closely:

- **Prometheus Certified Associate (PCA)**: Prometheus fundamentals, PromQL, instrumentation and exporters, alerting with Alertmanager, and observability concepts.
- **OpenTelemetry Certified Associate (OTCA)**: OpenTelemetry concepts, the API and SDK, the Collector, and debugging telemetry pipelines.

Both are associate-level exams. Formats, prices, duration and policies change, so **check the Linux Foundation certification pages** for current details before you book. A good preparation plan is to reread your notes on the topics in each exam's published curriculum and redo the related labs without looking at the steps.

## Roles that use these skills

| Role | What it focuses on | Observability in the job |
|---|---|---|
| **Site reliability engineer (SRE)** | Reliability of production services | SLOs, alerting, incident response |
| **Platform engineer** | Shared infrastructure for other teams | Running Collectors, Prometheus, Grafana as a service |
| **DevOps engineer** | Delivery pipelines and operations | Instrumenting apps, dashboards, deploy markers |
| **Observability engineer** | The telemetry platform itself | Pipelines, cost, cardinality, standards |

What interviewers commonly ask about:

- **PromQL**: write a rate, an error ratio and a percentile from a histogram, and explain why.
- **Alert design**: what makes a good alert, burn-rate alerts, and avoiding noise.
- **Tracing**: context propagation, sampling choices, and reading a waterfall.
- **Cost**: cardinality, label choices, and how you would cut a growing bill.

Being able to tell the story of a real investigation, with numbers, is often worth more than listing tools. Practise it out loud: what you saw first, which queries you ran, what the trace showed and what fixed it.

## Keeping current

- **Release notes** of Prometheus, Grafana, the OpenTelemetry Collector and Grafana Tempo. Read them before every upgrade, and skim them monthly.
- The **OpenTelemetry blog** and the **status pages** for each language and signal, which show what is stable, beta or alpha.
- **Talks** from KubeCon + CloudNativeCon and GrafanaCON, which are usually published as recordings.

## Practice ideas

- **Instrument a side project** end to end, with a dashboard and one SLO.
- **Contribute** to open source: semantic conventions discussions, documentation fixes, or an exporter or instrumentation library you use.
- **Write a blog post** about an investigation: the symptom, the queries you ran, and what you found.

## Related skills to add

- **Kubernetes**: most production telemetry runs there, with operators and Helm charts.
- **SRE practice**: incident management, blameless reviews and error-budget policies.
- **Cloud managed observability**: managed Prometheus and Grafana services on each cloud, and how they bill.

## Your portfolio piece

Your `obs-lab` repository is a portfolio piece: a working stack, dashboards and alerts as code, a runbook and a README. Push it to your own GitHub account, make sure the README explains how to run it and what it shows, and add a short write-up of one fault you planted and found. Remove anything secret before you push.

## Worked example: a three-month plan

1. **Month 1**: clean up `obs-lab`, write the README and the investigation write-up, and push it.
2. **Month 2**: prepare for one certification using its published curriculum; check the Linux Foundation page for details and book when ready.
3. **Month 3**: instrument a side project or contribute one documentation fix, and practise explaining a burn-rate alert and a trace waterfall out loud.

## Try it

1. Open the Linux Foundation pages for the PCA and OTCA and read each exam's curriculum.
2. Subscribe to the release notes of two tools you used.
3. Write three sentences describing the hardest fault you found in your lab, as you would in an interview.

Nothing to clean up: these steps only read and write notes.

## Common mistakes

- Relying on exam details from old blog posts instead of the official pages.
- Listing tools on a CV without a project that shows them working.
- Upgrading tools without reading release notes.
- Pushing a lab repository that contains passwords or tokens.

## Key terms

- **PCA**: Prometheus Certified Associate.
- **OTCA**: OpenTelemetry Certified Associate.
- **SRE**: site reliability engineering.
- **Release notes**: the official list of changes in each version.
- **Portfolio piece**: a public project that shows your skills.
