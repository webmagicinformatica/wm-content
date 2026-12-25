# Multi-tenancy on Kubernetes: namespaces, quotas, network isolation and virtual clusters

Your company runs twelve Kubernetes clusters, one for almost every team, and each one needs upgrades, monitoring and security patches. The bill and the toil keep growing. The obvious fix is to share clusters between teams, but then one team's runaway job can starve another's service, and one mistake in RBAC can expose another team's secrets. Multi-tenancy is how you share safely.

## Soft and hard multi-tenancy

- **Soft multi-tenancy**: the tenants are teams in the same organisation. You trust them not to attack each other; you mainly protect them from accidents and noisy neighbours.
- **Hard multi-tenancy**: the tenants don't trust each other, for example different customers. You must assume a tenant may try to break out.

Most internal platforms are **soft**. Hard multi-tenancy usually needs stronger boundaries: separate clusters, or at least sandboxed runtimes and dedicated nodes.

A helpful picture is an apartment building: shared foundations and plumbing, but every flat has its own lock, meter and walls.

## The namespace as the unit of tenancy

The usual starting point is a **namespace per team**, or per team and environment (`orders-dev`, `orders-prod`). The platform creates it, never the team by hand, with these already applied:

| Object | What it does |
|---|---|
| **RBAC** RoleBinding | Gives the team's group edit rights in its own namespace only |
| **ResourceQuota** | Caps the total CPU, memory, storage and object count the namespace can use |
| **LimitRange** | Sets default and maximum requests and limits for each container |
| **NetworkPolicy** (default deny) | Blocks all traffic until the team allows specific flows |

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-quota
  namespace: orders-prod
spec:
  hard:
    requests.cpu: "8"
    requests.memory: 16Gi
    pods: "50"
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: orders-prod
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
```

The empty `podSelector` selects every pod in the namespace, and listing both policy types with no rules denies all incoming and outgoing traffic. Teams then add policies that allow what they need, such as traffic from the ingress controller and DNS lookups.

## Grouping namespaces per tenant

A team often needs several namespaces. Tools help you treat them as one tenant:

- The **Hierarchical Namespace Controller** lets child namespaces inherit RBAC and policies from a parent.
- **Capsule** groups namespaces into a Tenant with shared quotas and rules, and lets tenant owners create their own namespaces within limits.
- **Kyverno generate rules** create the default quota, LimitRange and NetworkPolicy automatically whenever a namespace appears.

## Virtual clusters

Namespaces have a limit: a team can't install its own CustomResourceDefinitions (CRDs) or have cluster-admin rights, because those are cluster-wide. **Virtual clusters**, for example **vCluster**, solve this. Each tenant gets its **own Kubernetes API server**, running as pods inside a namespace of the host cluster. The tenant can install CRDs, create namespaces and be cluster-admin inside the virtual cluster, while the actual pods are scheduled on the host's nodes inside that one namespace.

```bash
vcluster create team-a --namespace team-a
```

In the apartment picture, a virtual cluster is a flat with its own front desk. It is a good fit for teams that build operators, need different CRD versions, or want throwaway clusters for testing.

## Cluster per team or environment

The strongest isolation is a **separate cluster** per team or per environment. It is also the most expensive: every cluster has its own control plane, add-ons, upgrades and monitoring. If you choose it, manage the clusters as a **fleet**: create them with **Cluster API**, and keep their add-ons and configuration in sync with GitOps.

## Choosing a model

| Model | Isolation | Cost and effort | Good for |
|---|---|---|---|
| Namespaces | Soft | Lowest | Most internal teams |
| Virtual clusters | Stronger API isolation | Medium | Teams needing CRDs or admin rights |
| Cluster per team | Strongest | Highest | Hard isolation, strict compliance |

Also plan for:

- **Noisy neighbours**: quotas and limits help, but shared node pools still share disks and network; give heavy or sensitive workloads dedicated node pools with taints and tolerations.
- **Cost attribution**: label every namespace with team and cost centre so costs can be split by namespace.

Choose by **trust, compliance and cost**, not by habit.

## Try it

1. On a test cluster, create a namespace called `tenant-test`.
2. Apply the ResourceQuota and default-deny NetworkPolicy above, changing the namespace to `tenant-test`.
3. Run a pod there and try to reach a service in another namespace; it should fail if your cluster's network plugin enforces NetworkPolicy.
4. Clean up: `kubectl delete namespace tenant-test`.

## Common mistakes

- Letting teams create namespaces by hand without quotas or network policies.
- Forgetting that NetworkPolicy needs a network plugin that enforces it.
- Giving cluster-admin to a team when a virtual cluster would do.
- Treating soft multi-tenancy as safe for untrusted tenants.
- Running many clusters without fleet tooling.

## Key terms

- **Tenant**: a team or customer sharing a platform.
- **ResourceQuota**: a cap on what a namespace may use in total.
- **LimitRange**: default and maximum resources per container in a namespace.
- **Default-deny NetworkPolicy**: a policy that blocks all traffic until other policies allow it.
- **Virtual cluster**: a tenant's own API server running inside a namespace of a host cluster.
