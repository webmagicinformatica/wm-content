# Kubernetes for Argo: custom resources, controllers and the reconcile loop

You run `kubectl get applications -n argocd` on a cluster and get a neat list back. But Kubernetes has no built-in kind called Application. So where did it come from, and what makes it do anything? The answer is the same for all four Argo projects: custom resources plus controllers. Once you see that pattern, each Argo tool becomes much easier to learn.

## A quick Kubernetes refresher

- A **pod** runs one or more containers.
- A **Deployment** keeps a set of identical pods running and replaces them during updates.
- A **Service** gives pods a stable name and address inside the cluster.
- A **namespace** groups resources, for example `argocd` or `argo`.
- You describe all of these in **YAML manifests** and send them to the API server with `kubectl apply` or `kubectl create`.

Every manifest has an `apiVersion`, a `kind`, `metadata` and usually a `spec`. The `spec` is the **desired state**: what you want. The `status`, filled in by Kubernetes, is the **actual state**: what is there now.

## Custom resource definitions add new kinds

A **custom resource definition (CRD)** teaches the Kubernetes API a new kind. After a CRD is installed, the API server accepts, stores and serves objects of that kind just like Deployments, and `kubectl` works with them.

Each Argo project installs its own CRDs. All of them belong to the `argoproj.io` API group, version `v1alpha1`:

| Project | Example kinds it adds |
|---|---|
| Argo CD | `Application`, `AppProject`, `ApplicationSet` |
| Argo Workflows | `Workflow`, `WorkflowTemplate`, `ClusterWorkflowTemplate`, `CronWorkflow` |
| Argo Rollouts | `Rollout`, `AnalysisTemplate`, `AnalysisRun`, `Experiment` |
| Argo Events | `EventSource`, `Sensor`, `EventBus` |

A CRD on its own only stores data. Creating a `Rollout` object with no controller running does nothing at all.

## Controllers run the reconcile loop

A **controller** is a program, usually running as a pod in the cluster, that watches resources of certain kinds and works to make the actual state match the desired state. It repeats three steps:

1. **Observe**: read the desired state from the resource's `spec` and look at what exists in the cluster.
2. **Compare**: find the difference.
3. **Act**: create, update or delete objects to close the gap, then write progress into `status`.

Then it checks again. This repeating cycle is the **reconcile loop**.

Kubernetes itself works this way. Apply a Deployment that asks for three replicas, and the Deployment controller creates a ReplicaSet, which creates the pods. Delete one pod by hand, and the loop sees two instead of three and starts a new one. Argo simply adds more kinds and more controllers that follow the same rules.

Think of a thermostat. You set the temperature you want. The thermostat keeps checking the room and switches the heating on or off until the room matches. It doesn't run once and stop; it keeps checking.

## Every Argo project follows the same pattern

Each project is a set of CRDs plus one or more controllers, and sometimes a server, a CLI and a web UI, installed into its own namespace:

- **Argo CD** (GitOps delivery): the application controller compares an `Application`'s manifests in Git with the live cluster and syncs them.
- **Argo Workflows** (jobs and pipelines): the workflow controller creates a pod for each step of a `Workflow`.
- **Argo Rollouts** (progressive delivery): the Rollouts controller manages ReplicaSets and traffic for each `Rollout`, step by step.
- **Argo Events** (event-driven triggers): the controller creates a Deployment for each `EventSource` and `Sensor`, and the Sensor fires triggers when its events arrive.

## Worked example: exploring Argo resources with kubectl

Because Argo resources are ordinary Kubernetes objects, the usual commands work on them:

```bash
kubectl get crd | grep argoproj.io
kubectl api-resources --api-group=argoproj.io

kubectl get applications -n argocd
kubectl describe workflow hello-world-x7k2p -n argo
kubectl logs -n argo deploy/workflow-controller
```

The first two commands list the kinds that Argo added. `get` and `describe` show an object's spec and status, including events that explain what the controller did. `kubectl api-resources` also shows each kind's short name, API version and whether it is namespaced. `logs` on the controller shows its reconcile loop at work, which is often the fastest way to find out why something isn't happening.

## Try it

You need any Kubernetes cluster, such as the kind cluster from the lab setup.

1. Run `kubectl api-resources | head` and find the `APIVERSION` and `KIND` columns.
2. Run `kubectl get crd`. On a fresh cluster there are few or none.
3. After you install an Argo project later, run `kubectl api-resources --api-group=argoproj.io` and compare.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- All Argo kinds use the **`argoproj.io`** API group, version `v1alpha1`. A question offering `argo.io` or `apps/v1` for a Rollout is wrong.
- A CRD adds a **new kind** to the API. The **controller** gives it behaviour. Without the controller, the object just sits there.
- The reconcile loop is **continuous**: observe, compare, act, repeat. This is also the idea behind GitOps reconciliation in Argo CD.
- Match the project to the job: Argo CD deploys and keeps in sync, Workflows runs jobs and pipelines, Rollouts releases safely, Events reacts to events.

## Key terms

- **Custom resource definition (CRD)**: a schema that adds a new kind to the Kubernetes API.
- **Custom resource**: one object of that kind, such as one `Application`.
- **Controller**: a program that watches resources and acts to make actual state match desired state.
- **Reconcile loop**: the repeating observe, compare and act cycle of a controller.
- **Desired state / actual state**: the `spec` you write and the `status` the cluster reports.
