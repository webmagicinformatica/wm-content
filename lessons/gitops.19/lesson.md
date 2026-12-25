# Managing many clusters: hub and spoke, cluster Secrets and the Argo CD Agent

Your company started with one cluster. Now there are development and staging clusters, production clusters in two regions, and an edge cluster in a factory that sits behind a firewall. Someone asks a simple question: where should Argo CD run? One copy for everything, one copy per cluster, or something in between? The answer shapes your network, your security and how much you have to operate.

Think of hub and spoke as a head office running every branch by phone. The Agent model is the opposite: branch managers who call head office for instructions.

## Hub and spoke

One central Argo CD, the **hub**, manages many **spoke** clusters.

- **Simple to operate:** one installation to upgrade, one UI, one place for RBAC and projects.
- **One view** of every application in every cluster.
- **Needs network access** from the hub to every spoke's API server, and holds credentials for all of them.
- **A single point of failure and a high-value target:** if the hub is down, nothing syncs anywhere; if it is compromised, every cluster is.

## One Argo CD per cluster

Each cluster runs its own Argo CD and manages only itself.

- **Independent and isolated:** a problem in one doesn't affect the others, and no cluster holds another's credentials.
- **No inbound access needed** between clusters.
- **Many installations** to upgrade and configure, and **no single view**; you need dashboards or a portal to see everything.

Many organisations mix the two: a hub per environment (one for non-production, one for production) is a common middle ground.

## Registering a cluster

The quick way is the CLI:

```bash
argocd cluster add prod-eu-context --name prod-eu --label env=prod --label region=eu
```

This uses your kubeconfig context to create a service account on the target cluster (`argocd-manager` in `kube-system`, with broad rights), then stores its token in a **cluster Secret** in the `argocd` namespace.

In a GitOps setup you declare that Secret yourself, so cluster registration is also in Git:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: prod-eu
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: cluster
    env: prod
    region: eu
type: Opaque
stringData:
  name: prod-eu
  server: https://prod-eu.example.com:6443
  config: |
    {
      "bearerToken": "<token>",
      "tlsClientConfig": { "caData": "<base64 CA certificate>" }
    }
```

The label `argocd.argoproj.io/secret-type: cluster` is what makes Argo CD treat it as a cluster. Because the Secret holds credentials, **never commit it in plain form**: commit a SealedSecret or an ExternalSecret that produces it. Where possible, use cloud workload identity in `config` instead of a long-lived token; check the documentation for the EKS, AKS and GKE options.

## Labels drive ApplicationSets

The extra labels on the cluster Secret, such as `env: prod` and `region: eu`, are not decoration. The ApplicationSet **cluster generator** selects clusters by label:

```yaml
generators:
  - clusters:
      selector:
        matchLabels:
          env: prod
```

Add a new cluster Secret with `env: prod`, and every ApplicationSet that selects production clusters deploys to it automatically. Registering a cluster becomes one pull request.

## The Argo CD Agent

The **Argo CD Agent** (from the argoproj-labs organisation, still before version 1.0 in December 2026) changes the direction of connections:

- A **principal** runs on the control plane cluster, next to the UI and API.
- An **agent** runs in each workload cluster and **connects out** to the principal.
- The hub needs **no inbound access** to the workload clusters and holds no credentials for their API servers. That suits clusters behind firewalls, at the edge or in other networks.

The agent runs in one of two modes:

- **Managed:** applications are defined on the control plane and pushed to the agent.
- **Autonomous:** applications are defined on the workload cluster itself (from Git), and the control plane only shows their status.

Because it is pre-1.0, check the project's documentation for the current features and limits before using it in production.

## The local cluster

Argo CD can always deploy to the cluster it runs in, called `in-cluster` (`https://kubernetes.default.svc`). For a pure management cluster that should run nothing but Argo CD, turn this off with `cluster.inClusterEnabled: "false"` in `argocd-cm`.

## Worked example

A company runs a hub Argo CD in a management cluster with `cluster.inClusterEnabled: "false"`. Its config repository has `clusters/` with one sealed cluster Secret per cluster, labelled `env` and `region`. A new production cluster in Asia is added by a pull request with one more Secret labelled `env: prod` and `region: ap`; the production ApplicationSets deploy to it within minutes. The factory cluster behind a firewall can't be reached from the hub, so it runs the Argo CD Agent in autonomous mode.

## Try it

1. Create a second kind cluster (`kind create cluster --name spoke`).
2. Run `argocd cluster add kind-spoke --label env=test`. Because kind's API server address only works from your machine, you may need to adjust the `server` value; check the kind and Argo CD documentation.
3. Run `kubectl get secret -n argocd -l argocd.argoproj.io/secret-type=cluster --show-labels` and look at the new cluster Secret.
4. Run `argocd cluster list` to see both clusters.
5. Clean up: `argocd cluster rm <server>` and `kind delete cluster --name spoke`.

## Common mistakes

- Committing a cluster Secret with a plain token.
- Forgetting that a hub with no network path to a spoke can't sync it.
- Leaving `in-cluster` enabled on a management cluster, so anyone can deploy there.
- Using the pre-1.0 Agent without checking its current limits.

## Key terms

- **Hub and spoke:** one Argo CD managing many clusters.
- **Cluster Secret:** a Secret labelled `argocd.argoproj.io/secret-type: cluster` with `name`, `server` and `config`.
- **Cluster generator:** an ApplicationSet generator that selects clusters by label.
- **Principal and agent:** the control plane and workload cluster parts of the Argo CD Agent.
