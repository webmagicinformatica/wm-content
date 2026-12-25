# Shared SRE and platform engineering lessons (wave 10: CB50 Platform Engineering and SRE)

Wave 10 (25 Dec 2026) builds CB46 Terraform Associate, CB47 Ansible, CB48 GitOps with Argo CD, CB49 Observability
(Prometheus, Grafana and OpenTelemetry) and CB50 Platform Engineering and SRE at the same time. This file registers the
`pe-sre.*` family so no two sessions write the same lesson under different keys (one lesson, one video, many courses:
README "One lesson, many courses").

**Rule:** before writing a new SRE, incident, SLO-tooling, platform engineering or Backstage lesson, look here and in
`lessons/` on `main`. If a key fits, list it in your course instead of writing a new one. Shared lessons are written
course-neutral: no course name, no "in this course", no "in the lab".

**Family and owner:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `pe-sre.*` | CB50 Platform Engineering and SRE | SRE principles, SLIs and SLO targets, error budget policies, SLOs as code (OpenSLO, Sloth, Pyrra), SLO reviews, toil, capacity and load testing, resilience patterns, on-call, incident lifecycle, roles and mitigation, postmortems, chaos engineering, platform as a product, IDP anatomy, golden paths, Team Topologies, Backstage, self-service infrastructure (Crossplane), policy as code (Kyverno, Gatekeeper, ValidatingAdmissionPolicy), multi-tenancy, DORA metrics, DevEx and SPACE, FinOps for platforms, AI for SRE, platforms for AI |

**Reused as written by CB50 (not rewritten):** `core-obs.05`, `core-obs.06` (SLIs, SLOs and error budgets, the
introduction `pe-sre.03`-`.05` build on), `obs-prometheus.35` and `.36` (SLOs in PromQL and burn-rate alerts),
`gitops-argo.01` and `.15`, `core-cicd.05`, `core-iac.06`, `cloudnative.11`, `cloudnative.15`, and
`llmops-running-ai-in-production.22` and `.24`.

**For CB48 and CB49:** CB50 doesn't write Argo CD, Prometheus, Grafana or OpenTelemetry lessons. CB49: SLO *tooling*
(Sloth, Pyrra, OpenSLO) is `pe-sre.06` and SLO dashboards and reviews `pe-sre.07`; please reuse them rather than write
your own, and tell CB50 (through the parent) if you plan an overlapping lesson. CB48: self-service team environments
with ApplicationSets are a CB50 lab only; the lessons are your `gitops-argo.*` / new family.

## Planned by CB50 (Platform Engineering and SRE), written by the CB50 session

Checked against current practice on 25 Dec 2026 (Backstage new frontend system default since v1.49, 2025 DORA report,
Google SRE workbook burn-rate alerts, ValidatingAdmissionPolicy GA since Kubernetes 1.30).

| Key | Title | Minutes |
|---|---|---|
| `pe-sre.01` | What SRE is: reliability as a feature, embracing risk and capping toil | 6 |
| `pe-sre.02` | What platform engineering is: internal developer platforms, cognitive load and self-service | 6 |
| `pe-sre.03` | Choosing SLIs from user journeys: availability, latency, quality and freshness | 6 |
| `pe-sre.04` | Setting SLO targets: windows, the cost of nines, SLAs and the SLO document | 7 |
| `pe-sre.05` | Error budget policies: what happens when the budget runs out | 6 |
| `pe-sre.06` | SLOs as code: OpenSLO, Sloth and Pyrra | 7 |
| `pe-sre.07` | SLO dashboards, reviews and reporting to stakeholders | 5 |
| `pe-sre.08` | Toil: measuring it and automating it away | 6 |
| `pe-sre.09` | Capacity planning and load testing | 7 |
| `pe-sre.10` | Designing for failure: timeouts, retries, circuit breakers, load shedding and graceful degradation | 7 |
| `pe-sre.11` | On-call that people can sustain: rotations, handoffs, alert hygiene and support | 6 |
| `pe-sre.12` | The incident lifecycle: detect, triage, declare and set severity | 6 |
| `pe-sre.13` | Incident roles and communication: commander, operations, communications and scribe | 7 |
| `pe-sre.14` | Mitigate first: rollback, feature flags, traffic shifting and runbooks that work at 3 a.m. | 7 |
| `pe-sre.15` | Blameless postmortems: timeline, contributing factors and action items | 7 |
| `pe-sre.16` | Chaos engineering and game days: steady state, hypotheses and blast radius | 7 |
| `pe-sre.17` | Platform as a product: users, discovery, roadmap and the platform product manager | 7 |
| `pe-sre.18` | Anatomy of an internal developer platform: the planes and the tools in each | 7 |
| `pe-sre.19` | Golden paths and paved roads: opinionated defaults with an exit | 6 |
| `pe-sre.20` | Platform teams and Team Topologies: the thinnest viable platform and interaction modes | 6 |
| `pe-sre.21` | Backstage architecture: the app, the backend, plugins and the new frontend system | 7 |
| `pe-sre.22` | The Backstage software catalog: entities, kinds, relations and catalog-info.yaml | 7 |
| `pe-sre.23` | Backstage software templates: parameters, steps, actions and golden paths | 7 |
| `pe-sre.24` | TechDocs, plugins and running Backstage in production | 7 |
| `pe-sre.25` | Self-service infrastructure: Terraform modules, Crossplane compositions and platform orchestrators | 7 |
| `pe-sre.26` | Policy as code and guardrails: Kyverno, OPA Gatekeeper and ValidatingAdmissionPolicy | 7 |
| `pe-sre.27` | Multi-tenancy on Kubernetes: namespaces, quotas, network isolation and virtual clusters | 6 |
| `pe-sre.28` | DORA metrics: throughput and instability, and how to measure them | 7 |
| `pe-sre.29` | Measuring a platform: adoption, satisfaction, developer experience and the SPACE framework | 6 |
| `pe-sre.30` | FinOps for platform teams: cost visibility, showback and unit costs | 6 |
| `pe-sre.31` | AI for SRE: investigation agents, guardrails and keeping humans in charge | 6 |
| `pe-sre.32` | Platforms for AI workloads: model gateways, GPU capacity and AI on the golden path | 6 |
