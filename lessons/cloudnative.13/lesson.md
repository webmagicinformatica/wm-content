# How Kubernetes is built: SIGs, KEPs, the release cycle and how to contribute

Kubernetes ships new features several times a year. They are written by contributors from many companies and by many independent volunteers, and no single company decides what goes in. How does a project that size stay organised? Through open governance, a written proposal process, a predictable release cycle and clear rules for how features mature.

## Who runs the project

- **Steering Committee**: an elected group that looks after the project as a whole: its charter, its rules, and the health of its community. It delegates most decisions to the groups below.
- **Special Interest Groups (SIGs)**: each SIG owns one area of the project, its code and its decisions. Examples: **SIG Network**, **SIG Node**, **SIG Storage**, **SIG Security**, **SIG Release**, **SIG Docs**, **SIG Autoscaling**.
- **Working groups**: temporary groups that bring several SIGs together to solve a problem that crosses their boundaries. They don't own code.
- **Committees**: small groups for topics that need privacy, such as the Security Response Committee and the Code of Conduct Committee.

SIG meetings are open to anyone, and their agendas and notes are public.

## KEPs: how significant changes are proposed

A significant change starts as an idea discussed with the SIG that owns the area, at a meeting or on its mailing list or Slack channel. The next step is a **Kubernetes Enhancement Proposal (KEP)**, written in the `kubernetes/enhancements` repository on GitHub. A KEP describes:

- the motivation and goals (and what is out of scope),
- the design and its risks,
- the test plan,
- the **graduation criteria** for each stage,
- how the feature can be turned on and off, and how upgrades and rollbacks work.

The owning SIG reviews and approves the KEP. Each release, KEPs are tracked as they move from one stage to the next.

## Feature stages

| Stage | Default | What it means |
|---|---|---|
| **Alpha** | Off | Behind a **feature gate** you must enable; may change or disappear; not for production |
| **Beta** | Often on | Well tested; many beta features are on by default, but since v1.24 **new beta APIs are off by default** |
| **Stable (GA)** | On | Generally available and supported for the long term |

The deprecation policy protects you from surprises. A GA API version is not removed within a major version of Kubernetes. Beta APIs can be removed after a deprecation period, and the release notes and the deprecated API migration guide warn you ahead of time. Watch for deprecation warnings that the API server returns to `kubectl`.

## The release cycle

- About **three minor releases a year** (v1.36, v1.37, v1.38 and so on), each bundling the features that reached their next stage.
- The **latest three minor versions** receive patch releases with bug and security fixes. Each gets about 14 months of patches, so for a short time after a new release an older version can still get its final patches (in December 2026, v1.35 to v1.38).
- Each minor version gets about **14 months** of patch support: one year of standard support plus a two-month upgrade period.
- Upgrade one minor version at a time.
- So plan upgrades regularly. Falling behind means losing fixes and facing many API changes at once.

## Conformance

The **Certified Kubernetes** program, run by the CNCF, lets a distribution or managed service show that it passes the Kubernetes **conformance tests**. **Sonobuoy** is a tool that runs those tests on a cluster. Conformance is why a workload that runs on one certified distribution behaves the same way on another.

## How to contribute

You don't need to write core code:

- **Documentation**: fixes and improvements are welcome, and SIG Docs helps new contributors.
- **Issues**: clear bug reports and reproductions.
- **Code reviews** and testing.
- **SIG meetings**: join one to learn how decisions are made.
- Start with the **contributor guide**, ask questions in the **Kubernetes Slack**, and look for issues labelled **good first issue**.

The **CNCF Code of Conduct** applies everywhere you take part: meetings, GitHub, Slack and events.

## Worked example: following one feature

Suppose you hear that a feature you need is "in beta". To check what that means for your cluster:

1. Find its KEP in `kubernetes/enhancements` and read the graduation criteria and the stage for each release.
2. Check your cluster version with `kubectl version`.
3. If the feature adds a new beta API, check whether it is served: `kubectl api-versions` lists the API groups and versions the server offers. A new beta API may need to be enabled first.
4. Read the release notes for your version for anything deprecated that you use.

## Try it

You need a running cluster (a local kind cluster is fine) and kubectl.

1. Run `kubectl version` and note the client and server versions.
2. Run `kubectl api-versions | grep beta` to see which beta API versions your cluster serves.
3. Optional, if you have Sonobuoy installed: run `sonobuoy run --mode=quick` for a fast check, then `sonobuoy status`. A full run uses `--mode=certified-conformance` and takes much longer.
4. Clean up: `sonobuoy delete --wait` if you ran Sonobuoy; otherwise nothing was created.

## Exam tips

- SIGs own areas of the project; KEPs propose and track significant changes in `kubernetes/enhancements`. Exam questions often ask what a SIG or a KEP is.
- Alpha is off by default behind a feature gate; since v1.24 new beta APIs are off by default; GA is stable.
- About three minor releases a year; the latest three minor versions get patches, for about 14 months each.
- Certified Kubernetes conformance is run by the CNCF; Sonobuoy runs the conformance tests.
- The CNCF Code of Conduct applies to the Kubernetes community.

## Key terms

- **SIG**: Special Interest Group, owner of one area of Kubernetes.
- **KEP**: Kubernetes Enhancement Proposal.
- **Feature gate**: a switch that turns a feature on or off.
- **GA**: generally available, the stable stage.
- **Conformance**: passing the tests that define Kubernetes behaviour.
