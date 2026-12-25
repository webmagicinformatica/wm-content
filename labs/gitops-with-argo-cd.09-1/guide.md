# Lab: Add a second kind cluster and deploy to both with the cluster generator

**Goal.** Turn your single cluster into a small fleet. You create a second kind cluster called `edge`, register it with Argo CD using an address that Argo CD's pods can reach, label it, and write an ApplicationSet with the **cluster generator** that deploys podinfo to every labelled cluster. Then you take the label away and watch the edge copy disappear.

**Where and cost.** Your `gitops-lab` Codespace. The second cluster is another kind cluster in the same Codespace, so you need no cloud account. Two clusters use more memory, which a 4-core Codespace handles; you delete `edge` at the end. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
kubectl config current-context
argocd cluster list
```

The context is `kind-gitops-lab`, and `argocd cluster list` shows one cluster, `in-cluster` at `https://kubernetes.default.svc`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Create the edge cluster

```bash
kind create cluster --name edge --wait 120s
kubectl config use-context kind-gitops-lab
kubectl config get-contexts
```

kind creates one node, `edge-control-plane`, and adds a context `kind-edge` to your kubeconfig. It also switches your current context to the new cluster, which is why the second command switches back: every other command in the course expects `kind-gitops-lab`. `get-contexts` lists both, with `*` on `kind-gitops-lab`.

## 2. Find an address both sides can use

There are two different "outsides" here, and they see the edge API server at different addresses:

| Who connects | How it reaches edge's API server |
|---|---|
| You, in the Codespace terminal | `https://127.0.0.1:<random port>`, a port that kind publishes on the Codespace |
| Argo CD, inside the `gitops-lab` cluster | `https://edge-control-plane:6443`, over the Docker network both clusters share |

Look at both:

```bash
kubectl config view -o jsonpath='{.clusters[?(@.name=="kind-edge")].cluster.server}{"\n"}'
kind get kubeconfig --name edge --internal | grep server:
docker network inspect kind -f '{{range .Containers}}{{.Name}} {{end}}'
```

- Your kubeconfig uses `https://127.0.0.1:` and a port number. That address means "this machine", so inside an Argo CD pod it would point at the pod itself.
- The **internal** kubeconfig uses `https://edge-control-plane:6443`: the node's container name and the API server's real port.
- Both node containers, `gitops-lab-control-plane` and `edge-control-plane`, are on the Docker network `kind`, where container names resolve as host names.

Prove that a pod in the first cluster can reach edge's API server by that name. `/version` is readable without credentials:

```bash
kubectl run nettest --rm -it --restart=Never --image=curlimages/curl:8.17.0 -- \
  curl -sk https://edge-control-plane:6443/version
```

The pod prints a small JSON document with `"gitVersion"` and the edge cluster's Kubernetes version, then is deleted.

## 3. Register edge with argocd cluster add

`argocd cluster add <context>` does two things. First, the CLI uses your kubeconfig context to log in to the new cluster and create a ServiceAccount `argocd-manager` in `kube-system`, with a ClusterRole, a binding and a token Secret. Second, it sends the cluster's address and that token to Argo CD, which stores them in a **cluster Secret** in the `argocd` namespace.

The catch: by default the CLI stores the address from your kubeconfig, `https://127.0.0.1:<port>`, which Argo CD can't use. The flag `--cluster-endpoint kube-public` tells the CLI to store the address the cluster publishes about itself instead. Every kubeadm-based cluster, including kind, keeps a ConfigMap `cluster-info` in the `kube-public` namespace with its control-plane endpoint. Check that it's the internal name:

```bash
kubectl --context kind-edge -n kube-public get configmap cluster-info \
  -o jsonpath='{.data.kubeconfig}' | grep server:
```

It shows `server: https://edge-control-plane:6443`. The CLI logs in through `127.0.0.1` (which works from your terminal) and registers `edge-control-plane:6443` (which works from Argo CD). Register it:

```bash
argocd cluster add kind-edge --name edge --cluster-endpoint kube-public --yes
```

The output lists the `argocd-manager` ServiceAccount, ClusterRole, ClusterRoleBinding and bearer-token Secret being created on edge, and ends with `Cluster 'https://edge-control-plane:6443' added`.

```bash
argocd cluster list
```

You see two rows: `https://edge-control-plane:6443` named `edge`, and `https://kubernetes.default.svc` named `in-cluster`. The edge row may show **STATUS** `Unknown` with a message that the cluster has no applications and isn't being monitored. Argo CD only watches a cluster once an app uses it; it turns `Successful` in step 5.

## 4. Look at the cluster Secret and add labels

```bash
kubectl -n argocd get secrets -l argocd.argoproj.io/secret-type=cluster
EDGE_SECRET=$(kubectl -n argocd get secrets -l argocd.argoproj.io/secret-type=cluster -o name | grep edge-control-plane)
echo "$EDGE_SECRET"
kubectl -n argocd get "$EDGE_SECRET" -o jsonpath='{.data.name}' | base64 -d; echo
kubectl -n argocd get "$EDGE_SECRET" -o jsonpath='{.data.server}' | base64 -d; echo
```

The Secret is called something like `cluster-edge-control-plane-1234567890`, with the label `argocd.argoproj.io/secret-type=cluster`, which is how Argo CD finds cluster definitions. Its `name` is `edge` and its `server` is `https://edge-control-plane:6443`. A third key, `config`, holds the bearer token and the CA certificate; don't print it, and never commit a cluster Secret to Git. If you want clusters declared in Git, keep the token out of it with Sealed Secrets or External Secrets.

Labels on this Secret become labels of the cluster, and generators can select on them:

```bash
kubectl -n argocd label "$EDGE_SECRET" env=edge region=lab
kubectl -n argocd get "$EDGE_SECRET" --show-labels
```

The labels now include `env=edge` and `region=lab`.

**What about the local cluster?** `in-cluster` has no Secret at all by default; Argo CD knows it implicitly. With nothing to put labels on, any label selector skips it. To label it, create a cluster Secret for it yourself. With the address `https://kubernetes.default.svc` and no token, Argo CD keeps using its own in-cluster credentials:

```bash
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: in-cluster
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: cluster
    env: hub
    region: lab
type: Opaque
stringData:
  name: in-cluster
  server: https://kubernetes.default.svc
  config: |
    {"tlsClientConfig": {"insecure": false}}
EOF
argocd cluster list
```

`in-cluster` is still listed with the same address and still works; it now carries `env=hub`.

## 5. Deploy to every labelled cluster with an ApplicationSet

The **cluster generator** produces one set of parameters per cluster Argo CD knows: `name`, `server`, and each label as `metadata.labels.<key>`. A selector chooses which clusters count. Write an ApplicationSet that selects every cluster that has an `env` label, whatever its value:

```bash
cat > clusters/gitops-lab/podinfo-fleet.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: podinfo-fleet
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - clusters:
        selector:
          matchExpressions:
            - key: env
              operator: Exists
  template:
    metadata:
      name: "podinfo-fleet-{{.name}}"
      labels:
        fleet: podinfo
      finalizers:
        - resources-finalizer.argocd.argoproj.io
    spec:
      project: default
      source:
        repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
        targetRevision: main
        path: apps/podinfo/base
      destination:
        server: "{{.server}}"
        namespace: podinfo-fleet
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
        syncOptions:
          - CreateNamespace=true
EOF
```

- `matchExpressions` with `operator: Exists` matches any value of `env`. `matchLabels: {env: edge}` would match only one exact value.
- `{{.name}}` and `{{.server}}` come from each cluster Secret. The label `fleet: podinfo` on each generated app lets you list them with `argocd app list -l fleet=podinfo`.
- The finalizer `resources-finalizer.argocd.argoproj.io` makes deleting a generated app also delete what it deployed. Without it, removing an app would leave podinfo running on the cluster.
- The ApplicationSet has no `syncPolicy`, so it uses the default policy, which creates, updates **and deletes** generated apps to match the generator.

```bash
git add clusters/gitops-lab/podinfo-fleet.yaml
git commit -m "Deploy podinfo to every labelled cluster"
git push
argocd app get root --refresh > /dev/null
sleep 60
argocd app list -l fleet=podinfo
argocd cluster list
```

Two apps appear: `podinfo-fleet-edge` with **CLUSTER** `https://edge-control-plane:6443` and `podinfo-fleet-in-cluster` with **CLUSTER** `https://kubernetes.default.svc`, both `Synced` and `Healthy`. `argocd cluster list` now shows edge as `Successful` with its Kubernetes version. In the UI, filter the Applications page by cluster, or open the ApplicationSet's apps from the **root** tree.

## 6. Check each cluster directly

```bash
kubectl --context kind-gitops-lab -n podinfo-fleet get pods
kubectl --context kind-edge -n podinfo-fleet get pods
```

Each cluster runs a `podinfo-...` pod with **STATUS** `Running`. The edge pod was created by Argo CD running in the other cluster, using the `argocd-manager` token.

## 7. Remove the label from edge

Take edge out of the fleet by removing its `env` label:

```bash
kubectl -n argocd label "$EDGE_SECRET" env-
sleep 30
argocd app list -l fleet=podinfo
kubectl --context kind-edge -n podinfo-fleet get pods
```

The generator no longer produces parameters for edge, so the ApplicationSet deletes `podinfo-fleet-edge`, and the app's finalizer deletes its Deployment and Service on edge first. Only `podinfo-fleet-in-cluster` is listed, and the edge namespace answers `No resources found`. (The `podinfo-fleet` namespace itself stays, because `CreateNamespace` doesn't make it part of the app.)

If you'd rather a generated app were never deleted automatically, set `spec.syncPolicy.applicationsSync: create-update` on the ApplicationSet, as your `podinfo-envs` ApplicationSet does, or set `preserveResourcesOnDeletion: true` to delete the app but leave what it deployed.

## Check your work

- `argocd cluster list` showed `edge` and `in-cluster`, both `Successful`, while the fleet was deployed.
- The ApplicationSet generated `podinfo-fleet-edge` and `podinfo-fleet-in-cluster`, one per labelled cluster.
- `kubectl --context kind-edge` and `kubectl --context kind-gitops-lab` each showed a running podinfo pod in `podinfo-fleet`.
- After `env-` on the edge Secret, `podinfo-fleet-edge` and its pod on edge were gone.

## Clean up

Delete the ApplicationSet first, so the remaining app removes its resources while the clusters are still there:

```bash
git rm clusters/gitops-lab/podinfo-fleet.yaml
git commit -m "Remove the podinfo fleet"
git push
argocd app get root --refresh > /dev/null
sleep 30
argocd app list -l fleet=podinfo
kubectl delete namespace podinfo-fleet
```

`argocd app list -l fleet=podinfo` shows no apps. Then return the local cluster to its defaults, remove edge from Argo CD and delete the edge cluster:

```bash
kubectl -n argocd delete secret in-cluster
argocd cluster rm edge --yes
kind delete cluster --name edge
kubectl config use-context kind-gitops-lab
argocd cluster list
```

`argocd cluster rm` removes the cluster Secret. It may then print an error that a kubeconfig context named `edge` doesn't exist: after removing the cluster, the CLI tries to delete the `argocd-manager` account through a context with the cluster's name, and yours is called `kind-edge`. You're deleting the whole cluster anyway, so ignore it. `argocd cluster list` shows only `in-cluster`.

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
