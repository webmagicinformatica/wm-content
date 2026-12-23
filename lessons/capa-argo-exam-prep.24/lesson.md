# The Argo projects together: an event-driven GitOps delivery pipeline

A developer pushes a one-line fix. Twenty minutes later, a small share of real users is running it, metrics look good, and the rest of the traffic follows, with no one typing a deploy command. Each Argo project does one part of that journey. Seeing them together is the best way to remember which tool answers which need, and the exam likes to test exactly that.

## The pipeline, end to end

1. **A developer pushes** a commit to the application repository on GitHub.
2. **Argo Events** receives it. GitHub calls a webhook served by a GitHub `EventSource`. The event travels over the `EventBus` to a `Sensor`.
3. The Sensor's dependency matches, and its **trigger submits an Argo Workflow**, often from a `WorkflowTemplate`.
4. **Argo Workflows** runs the CI pipeline: build the image, run the tests, push the image to a registry, then commit the new image tag to the **config repository** (the Git repository that holds the Kubernetes manifests).
5. **Argo CD** notices the new commit, through polling or a Git webhook, and syncs the change to the cluster.
6. The changed object is a `Rollout`, so **Argo Rollouts** takes over: it runs a canary, shifting traffic step by step while an `AnalysisRun` checks metrics. Good results promote the release; bad results abort it.

Git sits in the middle. The application repository holds the code; the config repository holds the desired state of the cluster.

## Which tool for which need

| Need | Tool | Typical resource |
|---|---|---|
| Deploy and keep a cluster in sync with Git | Argo CD | `Application`, `ApplicationSet` |
| Run jobs and multi-step pipelines | Argo Workflows | `Workflow`, `WorkflowTemplate`, `CronWorkflow` |
| Release safely with canary or blue-green | Argo Rollouts | `Rollout`, `AnalysisTemplate` |
| React to something that happens | Argo Events | `EventSource`, `Sensor`, `EventBus` |

A quick way to decide: is the question about **what runs** (Workflows), **what is deployed** (CD), **how it is released** (Rollouts) or **when something starts** (Events)?

## Worked example: the Sensor that starts CI

This Sensor waits for an event named `app-repo` from an EventSource named `github` and submits a Workflow from a WorkflowTemplate:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Sensor
metadata:
  name: ci-on-push
spec:
  template:
    serviceAccountName: operate-workflow-sa
  dependencies:
    - name: push
      eventSourceName: github
      eventName: app-repo
  triggers:
    - template:
        name: run-ci
        argoWorkflow:
          operation: submit
          source:
            resource:
              apiVersion: argoproj.io/v1alpha1
              kind: Workflow
              metadata:
                generateName: ci-
              spec:
                workflowTemplateRef:
                  name: build-and-test
```

The service account matters: the Sensor needs RBAC permission to create Workflows. The `generateName` gives each run a unique name, and the `WorkflowTemplate` keeps the pipeline itself in one reusable place.

## Overlaps the exam likes

Some needs could be met by two tools. Know the deciding detail.

- **Argo CD sync hook vs a Workflow.** A database migration that must run before every deployment of an app belongs in a `PreSync` hook (a Job with the `argocd.argoproj.io/hook: PreSync` annotation): it is part of the sync and blocks it if it fails. A multi-step pipeline with its own schedule, artifacts and retries belongs in a Workflow.
- **CronWorkflow vs a calendar EventSource.** To run a workflow on a schedule, a `CronWorkflow` is the direct answer. A calendar `EventSource` makes sense when the schedule is one event among others, or when the trigger is not a workflow.
- **Deployment vs Rollout.** A Deployment gives a rolling update with no pauses on metrics and no traffic split. A `Rollout` adds canary or blue-green steps and analysis, with the same pod template.

## The common thread

All four projects are custom resources plus controllers, configured with declarative YAML that you keep in Git. You can even let Argo CD deploy your WorkflowTemplates, Sensors and AnalysisTemplates, so the whole pipeline is versioned like the application.

Argo is a CNCF graduated project. The community meets at ArgoCon, and the official documentation and the CNCF Slack channels are the places to check current behaviour.

## Try it

1. Draw the pipeline above on paper, with one box per step and the resource that does it.
2. Add the Git repositories: where does the code live, and where does the desired state live?
3. For each of the four tools, write one need from your own work that it would answer.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Keep the cluster matching Git" is Argo CD. "Run a batch job or pipeline" is Argo Workflows. "Shift traffic gradually" is Argo Rollouts. "React to a webhook, a message or a bucket notification" is Argo Events.
- In the pipeline, Workflows does CI and **commits to Git**; Argo CD does CD by **syncing from Git**. Argo CD does not build images.
- A migration tied to each deployment points to an Argo CD **PreSync hook**, not a separate Workflow.
- A simple schedule for a workflow points to a **CronWorkflow**.
- A Sensor needs a service account with RBAC for whatever its trigger creates.

## Key terms

- **Application repository / config repository**: Git repositories for the code and for the Kubernetes manifests.
- **Trigger**: the action a Sensor takes when its dependencies are met, such as submitting a Workflow.
- **Sync hook**: a resource Argo CD runs at a set phase of a sync, such as PreSync.
