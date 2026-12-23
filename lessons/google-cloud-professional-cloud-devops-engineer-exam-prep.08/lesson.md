# GKE fleets: Config Sync, Policy Controller and teams across clusters

You have twelve GKE clusters across three regions and two clouds. A security fix needs a new network policy in every one of them, and one team's namespaces must exist only on the clusters that team uses. Running `kubectl apply` twelve times is slow, and it is easy to miss one. Fleets, Config Sync and Policy Controller turn this into one change in Git.

## Fleets

A **fleet** is a logical group of Kubernetes clusters that you manage together. Each project has one fleet, and the project that owns it is the **fleet host project**. Clusters join as **members**:

- GKE clusters in the same or other projects.
- **GKE attached clusters**, such as Amazon EKS or Azure AKS clusters, and GKE clusters on other clouds or on premises (check the current documentation for which kinds are supported).

Once clusters are in a fleet, you turn on **fleet features** once instead of per cluster: Config Sync, Policy Controller, Cloud Service Mesh, multi-cluster networking and default cluster settings.

Fleets rely on **sameness**: a namespace with the same name on different clusters is treated as the same namespace, and the same identity across clusters is treated as the same identity. So design namespace names carefully.

### Teams across clusters

**Team scopes** let a platform team give each application team its own slice of the fleet. A team scope is bound to the clusters that team uses. Inside it, **fleet namespaces** are created on every cluster in the scope, and RBAC (role-based access control) for the team is applied the same way everywhere. Team members can then see their workloads, logs and resource use across all their clusters in one place.

## Config Sync: GitOps for the fleet

**Config Sync** is GitOps for clusters: it keeps each cluster in line with configuration stored in a **source of truth**:

- a **Git repository**,
- an **OCI image** in Artifact Registry (configuration packaged as an artifact), or
- a **Helm chart** in a repository.

There are two kinds of sync object:

| Object | Scope | Typical owner |
|---|---|---|
| `RootSync` | Cluster-wide: namespaces, RBAC, policies, CRDs | Platform team |
| `RepoSync` | One namespace | Application team |

Config Sync also **fixes drift**. If someone edits a synced object with `kubectl`, Config Sync puts it back, and it can block such edits up front. You can see sync status for every cluster in the console.

A `RootSync` that reads from a Git repository:

```yaml
apiVersion: configsync.gke.io/v1beta1
kind: RootSync
metadata:
  name: root-sync
  namespace: config-management-system
spec:
  sourceFormat: unstructured
  git:
    repo: https://github.com/my-org/fleet-config
    branch: main
    dir: clusters/prod
    auth: none
```

In practice you turn Config Sync on as a fleet feature with a default configuration, so every new cluster that joins picks it up.

## Policy Controller

Config Sync puts the right things in clusters. **Policy Controller** keeps the wrong things out. It is based on the open-source **OPA Gatekeeper** project and checks every object sent to the cluster against your rules.

- A **constraint template** defines a kind of rule, with its logic written in Rego.
- A **constraint** uses a template with parameters: which objects it applies to and the values to check.
- Each constraint has an **enforcement action**: `deny` blocks the object, `dryrun` only records violations, and `warn` lets it through with a warning.
- **Audit** regularly checks objects that already exist and reports violations, so you can see the impact before you enforce.
- **Policy bundles** are ready-made sets of constraints, for example for Pod Security Standards and CIS benchmarks.

A constraint that requires a `team` label on every namespace:

```yaml
apiVersion: constraints.gatekeeper.sh/v1beta1
kind: K8sRequiredLabels
metadata:
  name: ns-must-have-team
spec:
  enforcementAction: deny
  match:
    kinds:
      - apiGroups: [""]
        kinds: ["Namespace"]
  parameters:
    labels:
      - key: team
```

Store constraints in the same Git repository and let Config Sync deliver them, so policy is versioned and reviewed like everything else. Start in `dryrun`, read the audit results, then switch to `deny`.

## Third-party GitOps: Argo CD, Flux and kpt

| Tool | What it is | Choose it when |
|---|---|---|
| **Argo CD** | A pull-based GitOps controller with a web UI and multi-cluster support | Teams want a rich UI, already use Argo, or run on several platforms |
| **Flux** | A CNCF GitOps toolkit of controllers for Git, Helm and Kustomize | You want a lightweight, composable GitOps setup |
| **kpt** | A tool for **configuration packages**: fetch, customise and update Kubernetes configuration with functions | You need to package and customise configuration; pair it with a sync tool |

Config Sync is the natural choice for GKE fleets because it is managed and switched on per fleet. Argo CD and Flux are good choices when you need what they offer, and the exam guide lists them by name.

## Traffic across the fleet

**Multi Cluster Ingress** and **multi-cluster Gateways** use one global load balancer to send users to services running in several GKE clusters of a fleet, for example the nearest healthy region. You pick one **config cluster** to hold the Gateway or ingress resources. For clusters outside Google Cloud, use Cloud Service Mesh, and check the current documentation for what each option supports.

## Worked example

A platform team registers eight GKE clusters and four attached clusters to the fleet in `platform-host`. It turns on Config Sync with a `RootSync` that reads `my-org/fleet-config`, and Policy Controller with the Pod Security Standards baseline bundle. The payments team gets a team scope on four clusters, and its `payments` fleet namespace appears on each. A developer's manifest for a privileged pod is rejected at admission on every cluster, with the constraint's message.

## Try it

This reads only. In Cloud Shell, run `gcloud container fleet memberships list` in your lab project. With no clusters it returns an empty list, which is expected. Nothing to clean up.

## Exam tips

- Many clusters with the same configuration and policy points to **fleets** with **Config Sync** and **Policy Controller**.
- `RootSync` is cluster-wide for platform teams; `RepoSync` is per namespace for app teams.
- Roll out new constraints in **dryrun** and read **audit** results before **deny**.
- **Team scopes** and **fleet namespaces** give a team the same namespace and access on the clusters it uses.
- Config Sync can sync from Git, **OCI images** or Helm charts.

## Key terms

- **Fleet**: a group of clusters managed together from a fleet host project.
- **Sameness**: same-named namespaces and identities are treated as one across the fleet.
- **RootSync / RepoSync**: Config Sync objects for cluster-wide and namespace-scoped sources.
- **Constraint template / constraint**: a Policy Controller rule type and one use of it.
- **Team scope**: a fleet slice for one team, with its fleet namespaces and access.
