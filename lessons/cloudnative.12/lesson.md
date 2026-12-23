# The CNCF: governance, the TOC and project maturity (sandbox, incubating, graduated)

Kubernetes was started at Google, Prometheus at SoundCloud and Envoy at Lyft. None of those companies owns the project today. So who does, who decides what happens to it, and how do you tell an experimental project from one that is ready for production? The answer to all three is the **Cloud Native Computing Foundation (CNCF)**.

## What the CNCF is

- Part of the **Linux Foundation**, a non-profit that hosts many open source projects.
- Founded in **2015**. Its first project was **Kubernetes**: Google donated Kubernetes v1.0 to the new foundation.
- A **vendor-neutral home** for open source cloud native projects. Project names, trademarks and other assets are held by the foundation, so no single company controls them. That neutrality is what makes competing companies comfortable contributing to the same code.

## Governance: who decides what

| Body | Role |
|---|---|
| **Governing Board** | The business side: budget, marketing, events and overall direction of the foundation |
| **Technical Oversight Committee (TOC)** | The technical side: sets the technical vision, accepts new projects and decides when projects move between maturity levels |
| **Technical Advisory Groups (TAGs)** | Groups of experts in an area, such as security, who advise the TOC and help projects |
| **End User Community** | Organisations that use cloud native technology rather than sell it; they share production experience and feedback |

The TAG list has been reorganised over time, so check the TOC's pages on GitHub for the current groups. Each project also has its own maintainers and governance; the TOC does not run projects day to day.

## Maturity levels

Every CNCF project has a maturity level. The level tells you how proven and well supported a project is, not whether it is good.

- **Sandbox**: early-stage and experimental. A place to grow in the open with the CNCF's neutral home and support. Expect change.
- **Incubating**: used successfully in production by several adopters, with a healthy and growing group of contributors. The TOC checks this through due diligence before a vote.
- **Graduated**: widely adopted, with an independent security audit, documented governance and committers from more than one organisation. Graduation is the TOC's signal that a project is mature.
- **Archived**: a project that is no longer actively maintained can be archived. Its code stays available, but you should not start new work on it. The Service Mesh Interface (SMI), archived in 2023, is an example.

Projects move up through a TOC vote; the criteria are published by the TOC.

## Examples

| Level | Examples |
|---|---|
| Graduated | Kubernetes, Prometheus, Envoy, CoreDNS, containerd, etcd, Helm, Argo, Flux, Istio, Linkerd, Cilium, Jaeger, Fluentd, Harbor, Falco, Knative, KEDA, Kyverno, OpenTelemetry |
| Incubating | OpenCost, Backstage, Cloud Native Buildpacks |
| Archived | Service Mesh Interface (SMI) |

Levels change as projects move, so check the CNCF projects page (cncf.io/projects) for the current list before you rely on a level.

## What the CNCF provides

- **Neutral ownership** of intellectual property and trademarks.
- **Events**, most famously **KubeCon + CloudNativeCon**, where users and maintainers meet.
- **Training and certifications**, run with the Linux Foundation.
- **Conformance programs**, such as **Certified Kubernetes**, which checks that a distribution behaves like upstream Kubernetes so workloads stay portable.
- Support for projects: services such as security audits, documentation help and infrastructure.

## Worked example: choosing between two tools

Your team needs a tool for a new job and finds two candidates. One is a CNCF graduated project; the other was accepted into the sandbox last year.

1. **Graduated** tells you the project has many production users, has passed an independent security audit and has maintainers from more than one company. If one company walks away, the project should survive.
2. **Sandbox** tells you it is early. It may be excellent, but expect breaking changes and a smaller community.
3. The level is one input, not the decision. You still check whether the tool fits your needs, how active the project is, and how you would replace it.

For a business-critical platform component, the graduated project is usually the lower-risk choice. For an experiment, a sandbox project can be the right fit.

## Try it

You need only a web browser.

1. Open the CNCF projects page at cncf.io/projects.
2. Filter by maturity level and find three graduated projects you have heard of.
3. Open one incubating project's repository and look for its governance file (often `GOVERNANCE.md`) and its list of maintainers.
4. Open the CNCF landscape (landscape.cncf.io) and notice that CNCF projects are marked among the many commercial products.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- The CNCF is part of the Linux Foundation, founded in 2015, with Kubernetes as its first project. Exam questions often ask about this relationship.
- The **TOC** accepts projects and moves them between levels; the **Governing Board** handles budget and business. Don't swap them.
- Know the order: sandbox, incubating, graduated, plus archived for unmaintained projects.
- Graduation needs wide adoption, a security audit and committers from more than one organisation.

## Key terms

- **CNCF**: Cloud Native Computing Foundation.
- **TOC**: Technical Oversight Committee, the CNCF's technical decision makers.
- **TAG**: Technical Advisory Group, experts who advise in one area.
- **Maturity level**: sandbox, incubating, graduated or archived.
- **Certified Kubernetes**: the CNCF's conformance program for distributions.
