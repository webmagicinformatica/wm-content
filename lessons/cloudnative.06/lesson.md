# Progressive delivery: rolling, blue-green and canary with Argo Rollouts and Flagger

You have a new version of a checkout service. It passed every test, but tests are not real users. If it has a bug, do you want every customer to hit it at once, or a few, while you watch the error rate? How you replace the old version with the new one is the **rollout strategy**, and choosing it well is what keeps a bad release small.

## A Deployment's built-in strategies

A Kubernetes Deployment supports two strategies in `spec.strategy.type`:

- **RollingUpdate** (the default) replaces Pods gradually. `maxSurge` sets how many extra Pods may exist above the desired count, and `maxUnavailable` sets how many may be unavailable during the update. Both default to 25%. Old and new versions serve traffic side by side for a while.
- **Recreate** stops all old Pods, then starts the new ones. There is a short outage, but two versions never run at once, which some apps need (for example, when two versions can't share a database schema).

```yaml
spec:
  replicas: 4
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

With these values, Kubernetes adds one new Pod, waits until it is ready, removes one old Pod, and repeats. Capacity never drops below four. If something goes wrong, `kubectl rollout undo` goes back to the previous version.

## Blue-green

In a **blue-green** release you run the new version (green) beside the old one (blue), test green privately, then **switch all traffic at once**. If green misbehaves, you switch back immediately.

- Rollback is instant, because blue is still running.
- You need double the resources during the release.
- With plain Kubernetes, you can do it with two Deployments and change the Service's selector from `version: blue` to `version: green`.

## Canary

A **canary** release sends a **small share of traffic** to the new version, watches its metrics, then increases the share step by step: for example 5%, then 25%, then 50%, then 100%. If errors rise at any step, traffic goes back to the old version. Only a few users ever see a bad release.

## Releases are not the same as deploys

**A/B testing** shows two variants to different groups of users to compare a business result, such as sign-ups. **Feature flags** turn a feature on or off in running code, so you can deploy code dark and release it later, or to some users only. **OpenFeature**, a CNCF incubating project, is a vendor-neutral API for feature flags. These techniques separate *releasing* a feature from *deploying* code.

## Progressive delivery

Doing a canary by hand means watching dashboards and editing weights at each step. **Progressive delivery** automates it: the tool shifts traffic in steps, runs an **analysis** against metrics at each step (for example the error rate from Prometheus), and **rolls back automatically** if the analysis fails.

### How traffic is split

| Method | How precise | Notes |
|---|---|---|
| Replica ratio | Coarse | 1 new Pod out of 5 receives about 20% of traffic |
| Ingress or Gateway API weights | Precise | The router sends an exact percentage to each version |
| Service mesh | Precise | The mesh's proxies split traffic, even between services inside the cluster |

### The tools

- **Argo Rollouts** (part of the Argo project) adds a **Rollout** resource that replaces a Deployment. It supports canary and blue-green strategies with steps, pauses and analysis, and works with replica ratios, Ingress controllers, the Gateway API and service meshes.
- **Flagger** (a Flux project) keeps your existing Deployment and adds a **Canary** resource that points at it. It works with a service mesh, an Ingress controller or the Gateway API to shift traffic, runs metric checks, and promotes or rolls back automatically.

## Worked example: an Argo Rollouts canary

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: checkout
spec:
  replicas: 5
  selector:
    matchLabels:
      app: checkout
  template:
    metadata:
      labels:
        app: checkout
    spec:
      containers:
      - name: checkout
        image: registry.example.com/my-org/checkout:1.5.0
  strategy:
    canary:
      steps:
      - setWeight: 20
      - pause: {duration: 5m}
      - setWeight: 50
      - pause: {duration: 5m}
```

The `template` is the same as in a Deployment. When you change the image, Argo Rollouts sends about 20% of traffic to the new version (here by running one new Pod out of five), waits five minutes, moves to 50%, waits again, then completes. Adding an analysis step that queries Prometheus lets it abort and roll back on its own.

## Choosing a strategy

| Strategy | Good for | Cost |
|---|---|---|
| RollingUpdate | Most stateless services | Two versions run briefly |
| Recreate | Apps that can't run two versions | Short downtime |
| Blue-green | Instant switch and rollback | Double resources |
| Canary | Limiting the impact of a bad release | Needs good metrics and traffic control |

## Try it

You need Docker, kind and kubectl.

1. Create a cluster: `kind create cluster --name rollout-demo`.
2. Create a Deployment: `kubectl create deployment web --image=nginx:1.28 --replicas=4`.
3. Change the image and watch the rolling update: `kubectl set image deployment/web nginx=nginx:1.29`, then `kubectl rollout status deployment/web`.
4. Roll back: `kubectl rollout undo deployment/web`, and check the image with `kubectl get deployment web -o wide`.
5. Clean up: `kind delete cluster --name rollout-demo`.

## Exam tips

- RollingUpdate is the Deployment default; Recreate stops everything first. Exam questions often contrast them.
- Blue-green switches all traffic at once and needs double resources; canary shifts a small share first and increases it step by step.
- Progressive delivery means automated steps, metric analysis and automatic rollback; Argo Rollouts and Flagger are the tools to name.
- Feature flags and A/B tests control who sees a feature; they are not Deployment strategies.

## Key terms

- **Rollout strategy**: how a new version replaces the old one.
- **maxSurge / maxUnavailable**: RollingUpdate limits on extra and missing Pods.
- **Blue-green**: two full environments with a single traffic switch.
- **Canary**: a small, growing share of traffic to the new version.
- **Progressive delivery**: automated, metric-driven canary or blue-green releases.
- **Feature flag**: a switch that turns a feature on or off without a deploy.
