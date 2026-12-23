# What Argo Workflows is: every step a container, Kubernetes the engine

Picture a nightly job at a small online shop. It downloads the day's orders, cleans them, builds a sales report and emails a summary. Today it runs as one long script on a single server. When the cleaning step fails at 2 a.m., the whole script stops, and nobody can tell which part broke. Argo Workflows offers another way to run this kind of job: split it into steps, run each step in its own container, and let Kubernetes do the scheduling.

## What it is

**Argo Workflows** is an open source workflow engine for Kubernetes. You describe a multi-step job as a **Workflow**, a custom resource in the `argoproj.io/v1alpha1` API group. Each step runs in its own container, inside its own pod. A small program called the **workflow controller** watches Workflow resources and creates those pods as the run moves forward.

Three ideas sit at the heart of it:

- **Every step is a container.** You pick the image and the command for each step, so each step can use a different language or tool.
- **A Workflow is a Kubernetes object.** You create it with the `argo` CLI, `kubectl` or the web UI, and you can list, inspect and delete it like any other resource.
- **The Workflow holds both the plan and the state.** The `spec` describes the steps. The `status` records what has happened so far: which steps ran, when, and with what result.

Argo is a graduated project of the Cloud Native Computing Foundation (CNCF). The Argo family also includes Argo CD, Argo Rollouts and Argo Events.

## How a run works

1. You submit a Workflow. Kubernetes stores it like any other object.
2. The workflow controller notices the new Workflow and reads its first template, the **entrypoint**.
3. For each step that is ready to run, the controller creates a pod.
4. When a pod finishes, the controller updates the Workflow's status and starts the steps that come next.
5. When nothing is left to run, the controller marks the whole Workflow as finished.

Because each step is a pod, the steps use your cluster's nodes. A step that needs a lot of memory or a GPU can ask for it with normal Kubernetes resource requests, and steps that do not depend on each other can run in parallel on different nodes.

## What teams use it for

The official documentation lists these main uses:

- **CI/CD pipelines:** build, test and package software inside the cluster.
- **Data and batch processing:** extract, transform and load (ETL) jobs, reports and file conversions.
- **Machine learning pipelines:** prepare data, train a model, evaluate it and publish it.
- **Infrastructure automation:** run operational tasks against the cluster or cloud APIs.

What they share is a series of steps with dependencies, where each step is a containerised task.

## A worked example

This Workflow has two steps that run one after the other. Each step runs the same small template, which prints a line with `busybox`.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: nightly-
spec:
  entrypoint: main
  templates:
  - name: main
    steps:
    - - name: fetch
        template: say
    - - name: report
        template: say
  - name: say
    container:
      image: busybox
      command: [echo, "step done"]
```

When you submit it, the controller first creates a pod for `fetch`. Only when that pod succeeds does it create a pod for `report`. Each run gets a unique name, such as `nightly-x7k2p`, because of `generateName`.

## Argo Workflows compared with other tools

| | Kubernetes Job | Argo Workflow | Hosted CI service |
|---|---|---|---|
| Steps | One pod template | Many steps, each its own pod | Many steps |
| Dependencies | None between different tasks | Sequences, parallel steps and graphs | Yes |
| Where it runs | Your cluster | Your cluster | The provider's machines or your runners |
| Scales with | Your cluster | Your cluster | The service's limits |

A Kubernetes Job runs one pod template until it succeeds. It cannot say "run B after A, then C and D together". A CI service is built for source code events, and it usually runs outside your cluster. Argo Workflows runs inside your cluster, so it scales with your nodes and can reach your cluster's services directly.

## Phases and node statuses

A Workflow's `status.phase` moves through these values:

- **Pending:** accepted, nothing started yet.
- **Running:** at least one step has started.
- **Succeeded:** every required step finished well.
- **Failed:** a step failed, for example its container exited with a non-zero code.
- **Error:** something went wrong outside the step's own code, for example a pod could not be created.

Each step is a **node** in the Workflow's status, with its own phase. Nodes use the same values, plus **Skipped** (a condition said not to run it) and **Omitted** (its dependencies meant it never ran).

## Try it

If you have already installed Argo Workflows with the quick-start manifest in the `argo` namespace:

1. Submit the official hello world example and watch it run:

   ```bash
   argo submit -n argo --watch https://raw.githubusercontent.com/argoproj/argo-workflows/main/examples/hello-world.yaml
   ```

2. List the pod it created. The label links the pod to its workflow:

   ```bash
   kubectl get pods -n argo -l workflows.argoproj.io/workflow
   ```

3. Clean up by deleting the workflow, which also removes its pod:

   ```bash
   argo delete -n argo @latest
   ```

If Argo Workflows is not installed yet, read through the steps now and come back after the installation topic.

## Exam tips

- Remember the core model: one step, one container, one pod, created by the workflow controller.
- A Workflow is a custom resource (`kind: Workflow`, `apiVersion: argoproj.io/v1alpha1`) that holds both the definition and the run's state.
- Know the typical uses: CI/CD, data processing and ETL, machine learning pipelines, batch jobs and infrastructure automation.
- Know the five workflow phases, and that nodes can also be Skipped or Omitted.
- When a question compares Argo Workflows with a Kubernetes Job, look for multiple steps and dependencies.

## Key terms

- **Workflow:** a custom resource that defines a multi-step job and records its progress.
- **Workflow controller:** the component that watches Workflows and creates a pod for each step.
- **Template:** a named piece of work inside a Workflow, such as a container to run or a list of steps.
- **Node:** one entry in a Workflow's status, usually one step or one pod.
- **Phase:** the current state of a Workflow or a node, such as Running or Succeeded.
