# Argo Rollouts architecture: the Rollout resource, controller, plugin and dashboard

Your team already has a Deployment YAML that works. You want canary releases, but you don't want to learn a new way to describe pods, containers and probes. Argo Rollouts is built for exactly that. Its main resource looks almost the same as a Deployment, with one block that changes how updates happen.

## The Rollout custom resource

A `Rollout` is a Kubernetes custom resource that acts as a drop-in replacement for a Deployment. It keeps the same `replicas`, `selector` and pod `template`. The difference is `spec.strategy`, which holds either a `canary` block or a `blueGreen` block instead of `rollingUpdate` or `recreate`.

```yaml
apiVersion: argoproj.io/v1alpha1   # was apps/v1
kind: Rollout                       # was Deployment
metadata:
  name: web
spec:
  replicas: 5
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: argoproj/rollouts-demo:blue
        ports:
        - containerPort: 8080
  strategy:
    canary:                         # was rollingUpdate
      steps:
      - setWeight: 20
      - pause: {}
```

Just like a Deployment, any change to `spec.template` (usually the image) starts a new version.

## Migrating from a Deployment

There are two ways to move an application to Argo Rollouts:

1. **Convert it.** Change `apiVersion` from `apps/v1` to `argoproj.io/v1alpha1`, change `kind` to `Rollout`, and replace the strategy with `canary` or `blueGreen`. Run the Rollout next to the old Deployment first, so live traffic is never left without pods.
2. **Reference it.** Keep the Deployment and point a Rollout at it with `spec.workloadRef` (`apiVersion: apps/v1`, `kind: Deployment`, `name`). The Rollout uses the Deployment's pod template. Its `scaleDown` field says how the Deployment is scaled to zero: `never`, `onsuccess` or `progressively`. You can also scale the Deployment to zero yourself. To release a new version, you edit the Deployment's pod template.

## The parts of Argo Rollouts

| Part | What it does |
|---|---|
| Rollout controller | Runs in the cluster, usually in the `argo-rollouts` namespace. Watches Rollouts and moves them through their steps |
| ReplicaSets | One per version. The controller creates and scales them |
| Services and traffic routers | The controller edits Service selectors, and ingress or mesh rules, to send traffic to the right version |
| AnalysisTemplate, AnalysisRun, Experiment | Extra resources for checking metrics and running versions side by side |
| kubectl plugin | `kubectl argo rollouts` commands to watch and control releases |
| Dashboard | A web UI that shows the same information |

The controller ignores ordinary Deployments. You can install it in a cluster that still runs other Deployments, and only Rollouts are affected.

## Revisions are ReplicaSets

Each version of the pod template becomes its own ReplicaSet, just like with a Deployment. The controller adds a `rollouts-pod-template-hash` label to the ReplicaSet and its pods. It then puts that hash into Service selectors, so a Service can point at exactly one version. The **stable** ReplicaSet is the last fully promoted version. The **canary** or **preview** ReplicaSet is the new one. Each ReplicaSet also carries a revision number, which you use with `undo`.

## The kubectl plugin

The plugin is optional but the fastest way to work. The main commands:

```bash
kubectl argo rollouts get rollout web --watch                     # live tree of ReplicaSets, pods, steps
kubectl argo rollouts set image web web=argoproj/rollouts-demo:yellow  # start an update
kubectl argo rollouts promote web          # move past a pause to the next step
kubectl argo rollouts promote web --full   # skip all remaining steps and analysis
kubectl argo rollouts abort web            # stop and go back to the stable version
kubectl argo rollouts retry rollout web    # try an aborted update again
kubectl argo rollouts undo web             # roll back to the previous revision
kubectl argo rollouts pause web            # pause a rollout by hand
kubectl argo rollouts dashboard            # start the web UI on localhost:3100
```

`set image` takes the container name, then `=`, then the image. `undo` also accepts `--to-revision`.

## Rollouts with Argo CD

The two tools split the work. Argo CD syncs the Rollout manifest from Git and shows its health. Argo Rollouts runs the release: it creates ReplicaSets, shifts traffic and runs analysis. Argo CD has a built-in health check for Rollouts. A paused Rollout shows as **Suspended**, and an aborted one shows as **Degraded**. Argo CD also offers Rollout actions in its UI, such as resume, abort and retry.

## Worked example: one update

You change the image in Git from `blue` to `yellow`. Argo CD syncs the Rollout. The controller sees a new pod template and creates a second ReplicaSet with a new hash. It scales that ReplicaSet to match the first `setWeight` step and then pauses. In `get rollout --watch` you see two revisions, the step number and the status `Paused`. In Argo CD the app shows Suspended. You run `promote`, and the controller finishes the steps. The new ReplicaSet becomes stable and the old one scales down.

## Try it

1. Install the controller into the `argo-rollouts` namespace using the install manifest from the official documentation, and install the kubectl plugin.
2. Run `kubectl argo rollouts version` to confirm the plugin works.
3. Run `kubectl get crd | grep argoproj` and find `rollouts.argoproj.io` and `analysistemplates.argoproj.io`.
4. Run `kubectl argo rollouts dashboard` and open `http://localhost:3100`.
5. Clean up: stop the dashboard with Ctrl+C. Keep the controller if you will practise canary releases next.

## Exam tips

- A Rollout is a drop-in replacement for a Deployment: same pod template, plus `spec.strategy.canary` or `spec.strategy.blueGreen`.
- `workloadRef` lets a Rollout reuse an existing Deployment's pod template.
- The controller manages ReplicaSets and edits Services using the `rollouts-pod-template-hash` label.
- Know the plugin verbs: `get rollout --watch`, `set image`, `promote`, `abort`, `retry`, `undo`, `pause`, `dashboard`.
- In Argo CD, paused means Suspended and aborted means Degraded.

## Key terms

- **Rollout**: the Argo Rollouts resource that replaces a Deployment.
- **Stable ReplicaSet**: the last fully promoted version.
- **workloadRef**: a field that points a Rollout at an existing Deployment.
- **rollouts-pod-template-hash**: the label the controller uses to point Services at one version.
- **Promote**: tell a paused Rollout to continue.
- **Abort**: stop an update and return to the stable version.
