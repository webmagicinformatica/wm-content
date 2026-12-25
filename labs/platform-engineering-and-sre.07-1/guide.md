# Lab: Platform discovery: a developer journey map and a golden path charter

## Goal

Do a small piece of platform discovery: map how a new service gets from idea to production today, find the biggest pain, and write a one-page charter for the golden path that fixes it. The Backstage labs later build this path.

## Where and cost

- **Where:** your `platform-lab` Codespace. This lab writes Markdown files only; the cluster isn't needed.
- **Time:** about 30 minutes.
- **Cost:** free within your Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace from the earlier labs. Open it from the repository page (**Code** > **Codespaces** > your codespace) and open a terminal (**Terminal > New Terminal**). Create the folder for this lab:

```bash
mkdir -p platform
```

## Interview: how does a new service ship today?

1. Interview a colleague who has shipped a service recently. If you work alone, interview yourself about the last service you created, or about podinfo in this lab.
2. Ask these questions and write short notes as you go:
   - What did you do first when you decided to build a new service?
   - Where did you copy the starting code, pipeline and manifests from?
   - Who did you have to ask for anything (a repository, a namespace, a database, DNS, access, a security review)? How long did each wait take?
   - When did the service first reach production? What happened in between?
   - What did you set up after launch because you forgot it (dashboards, alerts, docs, an owner in a catalog)?
   - If you could remove one step, which would it be?

## Map the developer journey

1. In the Explorer, right-click the `platform` folder > **New File**, and name it `journey.md`.
2. Write one row per step from idea to production. Mark every wait with **WAIT** (the red steps of the journey map) and every handoff to another team. For example:

```markdown
# Developer journey: a new HTTP service

| # | Step | Who | Wait | Handoff |
|---|------|-----|------|---------|
| 1 | Create repository from an old service | Developer | 0 | No |
| 2 | Request a namespace | Ops team | **WAIT** 3 days | Yes: ticket |
| 3 | Copy and fix the CI pipeline | Developer | 1 day of work | No |
| 4 | Security review of the Dockerfile | Security team | **WAIT** 5 days | Yes: ticket |
| 5 | First deploy to test | Developer | 0 | No |
| 6 | Production approval | Change board | **WAIT** 2 days | Yes: meeting |
| 7 | Add dashboards and alerts | Developer | **WAIT** after the first incident | No |

Total time to first production deploy: about 12 working days, 10 of them waiting.
```

3. Replace the example rows with what your interview found. Keep the totals line at the end: it is your baseline.

## Write the golden path charter

1. Pick the red step or group of steps that hurts the most teams. Often it is environments, the pipeline or onboarding.
2. Create `platform/golden-path-charter.md` with these sections, about one page in total:

```markdown
# Golden path charter: HTTP service

## Users
Product developers creating a new stateless HTTP service. Early adopters: <two teams or people>.

## Problem
A new service takes about 12 working days to reach production, 10 of them waiting for tickets and reviews.

## What the path contains
- A template that creates the repository, CI pipeline, Dockerfile and Kubernetes manifests
- A catalog entry with owner and system
- An SLO spec, a dashboard and an alert
- Policy defaults: team label, resource requests, no latest tag
- A namespace with quota and network policy created on request

## Success measures
- Time to first production deploy under 1 day for a new service
- 3 teams on the path within a quarter
- Developer satisfaction with "creating a service" above today's survey score

## Out of scope
- Data pipelines, workers and AI services (later paths)
- Choosing a different language or framework
```

3. Make sure every success measure is something you could actually measure, and that **Out of scope** says no to at least two things.

## Map the path onto the five planes

Add a section to the charter that places each part of the path on a plane, with the tool the later labs use:

```markdown
## Planes and tools
| Plane | What the path needs | Tool in the labs |
|---|---|---|
| Developer control plane | Portal, catalog, template | Backstage |
| Integration and delivery | Pipeline, GitOps sync | GitHub Actions, Argo CD |
| Resource | Namespace, quota | Kubernetes on kind |
| Monitoring and logging | SLIs, SLO alerts | Prometheus, Sloth |
| Security | Guardrail policies | Kyverno |
```

## Write three roadmap slices

Add a final section with three slices, each useful on its own:

```markdown
## Roadmap slices
1. Catalog and template: a new service appears in the portal with an owner and docs.
2. Guardrails: policies in audit mode, then enforced, with clear messages.
3. Self-service environments: a folder in Git creates a team namespace with quota.
```

Commit your work:

```bash
git add platform && git commit -m "Developer journey and golden path charter" && git push
```

## Check your work

- `platform/journey.md` lists every step with its wait time and whether it is a handoff, and ends with a total time to first production deploy.
- `platform/golden-path-charter.md` names its users, at least one measurable success target such as time to first production deploy, the path's contents, the planes and tools, three roadmap slices and what it leaves out.

## Clean up

Nothing to clean up: this lab writes files only. Commit them; the Backstage labs build the path. Stop the Codespace if you are taking a break.
