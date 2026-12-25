# Argo CD and Argo Rollouts together: health, resource actions and promotion

A team has Argo CD deploying from Git and Argo Rollouts running canary releases. A new image tag is merged, and the Argo CD UI shows the application as Suspended. Is that a problem? Should someone press a button, and if so, where? Once both tools are in place, you need to know how they divide the work and how to operate a release from Argo CD.

Argo CD delivers the new plan to the building site. Argo Rollouts is the foreman who builds it one floor at a time and stops if a wall cracks.

## Who does what

- **Argo CD** keeps the cluster matching Git. It applies the Rollout manifest, its Services and its analysis templates.
- **Argo Rollouts** owns the release. When the Rollout's pod template changes, its controller runs the steps: shift some traffic, pause, analyse, shift more.

The change that starts a release is still a **Git change**, usually a new image tag in the Rollout's manifest. Argo CD syncs it in seconds; the Rollouts controller then takes as long as the steps need.

## Installing Argo Rollouts from Argo CD

Install the Rollouts controller like any other platform add-on, with an Argo CD Application that points at the Argo Rollouts Helm chart (or the release manifests). Argo Rollouts 1.11 is the current release as of December 2026.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: argo-rollouts
  namespace: argocd
spec:
  project: platform
  source:
    repoURL: https://argoproj.github.io/argo-helm
    chart: argo-rollouts
    targetRevision: <chart version>
  destination:
    server: https://kubernetes.default.svc
    namespace: argo-rollouts
  syncPolicy:
    automated: {}
    syncOptions:
      - CreateNamespace=true
```

Pin `targetRevision` to a chart version you have tested; the chart has its own version numbers.

## How Argo CD shows a Rollout's health

Argo CD has a built-in health check for the `Rollout` kind:

| Rollout state | Argo CD health |
|---|---|
| Canary or blue-green update in progress | **Progressing** |
| Paused at a step, waiting for promotion | **Suspended** |
| Aborted, or analysis failed | **Degraded** |
| Fully promoted and stable | **Healthy** |

So **Suspended** during a release is normal: the Rollout is waiting at a pause step. It also means sync waves and anything else waiting on health will wait until the release finishes.

## Resource actions

Argo CD includes actions for Rollouts. In the UI, open the Rollout resource and use the actions menu. From the CLI:

```bash
argocd app actions list shop --kind Rollout
argocd app actions run shop resume --kind Rollout --resource-name shop
argocd app actions run shop promote-full --kind Rollout --resource-name shop
argocd app actions run shop abort --kind Rollout --resource-name shop
```

- **resume**: continue past the current pause step.
- **promote-full**: skip the remaining steps and go straight to 100%.
- **abort**: stop the release and send traffic back to the stable version.
- **retry**: start an aborted release again.
- **restart**: restart the Rollout's pods.

Running an action needs the `action` permission in Argo CD RBAC, for example `p, role:shop-dev, applications, action/argoproj.io/Rollout/*, shop/*, allow`, so you can let a team operate its releases without giving it wider rights.

The **Argo Rollouts UI extension** for Argo CD adds a Rollout tab to the resource view, showing the steps, the current weight and the analysis runs without leaving the Argo CD UI.

## After an abort: fix forward in Git

An abort returns traffic to the stable version, but **Git still names the new tag**. Argo CD now shows the app as Degraded, because the Rollout's desired state can't be reached. Pressing sync won't help. The GitOps answer is to **fix forward in Git**: revert the image tag (or merge a fix) so Git describes the version you want running. The Rollout then becomes Healthy again.

## Don't let self-heal fight the Rollouts controller

Argo Rollouts changes some fields while it works: traffic weights on a service mesh route or an ingress, and sometimes replica counts. If Argo CD has self-heal turned on and those fields are in Git, the two controllers fight. Tell Argo CD to ignore the fields Rollouts manages:

```yaml
spec:
  ignoreDifferences:
    - group: networking.istio.io
      kind: VirtualService
      jsonPointers:
        - /spec/http/0/route
  syncPolicy:
    syncOptions:
      - RespectIgnoreDifferences=true
```

`RespectIgnoreDifferences=true` makes sync leave those fields alone too, not just the diff.

## Worked example

The `shop` Rollout has canary steps: 20%, a pause with no duration, 50%, a five-minute pause, then 100%. A pull request changes the image tag and merges. Argo CD syncs and the app shows **Progressing**. At 20% the Rollout pauses and Argo CD shows **Suspended**. The on-call engineer checks the dashboards, then runs `resume`. The release moves to 50%, waits five minutes and completes; Argo CD shows **Healthy**. On the next release, the error rate rises at 20%, so the engineer runs `abort`, the app turns **Degraded**, and a revert pull request brings it back to Healthy.

## Try it

1. Install Argo Rollouts in a test cluster with an Argo CD Application.
2. Deploy a Rollout with a `pause: {}` step (the `argoproj/rollouts-demo` image works well).
3. Change the image tag in Git and sync. Watch the health go Progressing, then Suspended.
4. Run `argocd app actions run <app> resume --kind Rollout --resource-name <name>`.
5. Clean up: delete the test application and the Argo Rollouts Application.

## Common mistakes

- Treating Suspended as an error, or pressing sync to "fix" a paused release.
- Aborting and leaving Git pointing at the bad tag.
- Letting self-heal fight Rollouts over traffic weights or replicas.
- Giving people admin rights just so they can promote releases.

## Key terms

- **Rollout:** the Argo Rollouts resource that replaces a Deployment for progressive delivery.
- **Suspended:** Argo CD's health for a Rollout paused at a step.
- **Resource action:** an operation Argo CD can run on a resource, such as resume or abort.
- **promote-full:** skip the remaining steps and finish the release.
- **RespectIgnoreDifferences:** a sync option that keeps ignored fields untouched during sync.
