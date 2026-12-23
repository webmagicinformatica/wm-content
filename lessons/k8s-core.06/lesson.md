# Namespaces, labels, selectors and annotations

A cluster starts out tidy. A few months later it holds three teams' apps, a test copy of each, some monitoring tools and a dozen Jobs. Somebody asks: "Which Pods belong to the checkout app in staging?" Kubernetes answers that kind of question with two simple tools: **namespaces** to split the cluster into groups, and **labels** to tag objects so you can find them.

## Namespaces: named groups in one cluster

A **namespace** splits a cluster into named groups, for teams, apps or environments. Object names must be unique within a namespace, so `shop` and `blog` can each have a Deployment called `web`.

Every cluster starts with four:

| Namespace | What it's for |
|---|---|
| `default` | Where objects go if you don't name a namespace |
| `kube-system` | Cluster components, such as CoreDNS and kube-proxy |
| `kube-public` | Data readable by everyone, rarely used |
| `kube-node-lease` | Heartbeat objects that show each node is alive |

Not everything lives in a namespace. **Cluster-scoped** objects belong to the whole cluster: Nodes, PersistentVolumes, StorageClasses, ClusterRoles and Namespaces themselves. `kubectl api-resources --namespaced=false` lists them all.

Namespaces are the unit for several controls: **RBAC** permissions, **ResourceQuotas**, **LimitRanges** and **NetworkPolicies** all apply per namespace. But a namespace is **not a hard security boundary on its own**. Pods in different namespaces can still reach each other over the network, and a user with cluster-wide rights sees everything, until you add those controls.

Think of namespaces as folders: they keep things apart and give you a place to set rules, but they don't lock anything by themselves.

## Labels: stickers you can search by

**Labels** are key/value pairs in an object's metadata, used to identify and group objects: the app, its tier, the environment, the version. Kubernetes recommends a common set of keys so tools can understand your objects:

| Key | Example value |
|---|---|
| `app.kubernetes.io/name` | `web` |
| `app.kubernetes.io/instance` | `web-staging` |
| `app.kubernetes.io/version` | `1.4.2` |
| `app.kubernetes.io/component` | `frontend` |
| `app.kubernetes.io/part-of` | `shop` |
| `app.kubernetes.io/managed-by` | `helm` |

Short keys such as `app`, `tier` and `env` are common too. The important thing is to be consistent.

## Selectors: finding objects by label

A **label selector** picks the objects whose labels match:

- **Equality-based**: `app=web`, `env!=prod`
- **Set-based**: `env in (dev,test)`, `tier notin (cache)`, `canary` (the label exists), `!canary` (it doesn't)

```bash
kubectl get pods -l app=web
kubectl get pods -l 'env in (dev,test)' --show-labels
kubectl get pods -l '!canary'
```

Selectors aren't only for you. They are how objects find each other:

- A **Service** sends traffic to the Pods its selector matches.
- A **Deployment** owns the Pods its selector matches.

So **a wrong label breaks the link**. If a Pod's label says `app: webb`, the Service quietly sends it no traffic.

## Annotations: notes on the back

**Annotations** are also key/value pairs in metadata, but they hold **non-identifying** information for tools and people: why a change was made, who owns the app, a link to the build that produced the image. Values can be long. A common one is `kubernetes.io/change-cause`, which records why a Deployment changed. You **cannot select on annotations**; they are for reading, not for finding.

Labels are coloured stickers you can search by. Annotations are notes written on the back.

## Worked example: a Service that finds its Pods

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app.kubernetes.io/name: web
  template:
    metadata:
      labels:
        app.kubernetes.io/name: web
        app.kubernetes.io/part-of: shop
      annotations:
        example.com/owner: team-web
    spec:
      containers:
      - name: web
        image: nginx:1.29
---
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: shop
spec:
  selector:
    app.kubernetes.io/name: web
  ports:
  - port: 80
    targetPort: 80
```

The Deployment's selector matches the label in its Pod template, so it owns those Pods. The Service's selector matches the same label, so it sends traffic to them. The annotation names the owning team, but nothing selects on it.

## Try it

You need a cluster and kubectl.

1. Create a namespace: `kubectl create namespace try`.
2. Start three Pods with labels: `kubectl run a --image=nginx:1.29 -n try -l app=web,env=dev`, then `b` with `env=test` and `c` with `env=prod`.
3. Add a label to one: `kubectl label pod a canary=true -n try`.
4. Add an annotation: `kubectl annotate pod a example.com/owner=team-web -n try`.
5. Select: `kubectl get pods -n try -l 'env in (dev,test)' --show-labels`, then `kubectl get pods -n try -l '!canary'`.
6. List cluster-scoped kinds: `kubectl api-resources --namespaced=false`.
7. Clean up: `kubectl delete namespace try`.

## Common mistakes

- Treating namespaces as a security wall without RBAC and NetworkPolicies.
- A typo in a label, so a Service or Deployment no longer matches its Pods.
- Putting identifying data in annotations and then trying to select on it.
- Using different label keys for the same idea in different teams.

## Key terms

- **Namespace**: a named group of objects within a cluster.
- **Cluster-scoped**: belonging to the whole cluster, not to a namespace.
- **Label**: a key/value pair used to identify and group objects.
- **Label selector**: a rule that matches objects by their labels.
- **Annotation**: a key/value pair for non-identifying information.
