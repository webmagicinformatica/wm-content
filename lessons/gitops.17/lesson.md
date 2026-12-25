# Hardening Argo CD: least privilege, impersonation, network and source integrity

Imagine someone gets a token for your Argo CD. What can they do? In a default installation, quite a lot: Argo CD holds credentials for every cluster it manages and usually deploys with cluster-admin rights. Whoever controls Argo CD, or controls what it reads from Git, controls production. Argo CD holds the master keys to the building, so it gets the strongest locks and the shortest list of people who can borrow them.

Hardening means closing each way in: who can log in and what they may do, what the controller itself is allowed to change, who can reach it over the network, and whether the Git commits it deploys are trusted.

## Treat Argo CD access like production admin access

Anyone who can sync any application, or change any AppProject, can in effect change every cluster Argo CD manages. Review Argo CD roles with the same care as cloud administrator roles, and keep the list short.

## Least privilege for people

- **Projects per team.** Each team gets an AppProject that limits its source repositories, destination clusters and namespaces, and the kinds of resources it may create.
- **Roles per project.** Grant `applications` actions such as `get` and `sync` on `team-project/*`, not on `*/*`.
- **No `role:admin` by default.** Set `policy.default` to `role:readonly` or to nothing, and give admin only to the platform group.
- **Logs and exec only where needed.** Since 3.0, the `logs` permission is always enforced, so grant it deliberately. The web terminal (exec) is **off by default** (`exec.enabled` in `argocd-cm`); if you turn it on, grant `exec, create` only to the few who need it.
- Since 3.6, rolling back can be a separate permission (`server.rbac.rollback.enforce.enable`); check the upgrading notes for details.

## Least privilege for the controller: impersonation

By default the application controller applies every manifest with its own, very powerful identity. **Impersonation** changes that: Argo CD syncs each application as a service account you choose per destination. If a team's manifests try to create something that service account can't, the sync fails instead of succeeding with cluster-admin rights.

Turn it on in `argocd-cm`:

```yaml
data:
  application.sync.impersonation.enabled: "true"
```

Then name a service account for each destination in the AppProject:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: shop
  namespace: argocd
spec:
  destinationServiceAccounts:
    - server: https://kubernetes.default.svc
      namespace: shop
      defaultServiceAccount: shop-deployer
```

Create `shop-deployer` in the `shop` namespace with a Role that allows only what the shop's manifests need. Since 3.5, impersonation applies to **every API operation**, not only syncs, so actions such as deleting a resource from the UI also run as that account.

## Cluster credentials

Managed clusters are stored as Secrets in the `argocd` namespace. A long-lived bearer token in one of those Secrets is a key to that cluster. Where you can, use **cloud workload identity** instead: Argo CD supports short-lived credentials for EKS, AKS and GKE through its cluster configuration, so no static token is stored. Restrict who can read Secrets in the `argocd` namespace.

## Network

- **Keep the API server private.** Expose the UI and API through an internal ingress or a VPN, not the public internet.
- **Use TLS** everywhere, with a real certificate on the ingress.
- **Apply the NetworkPolicies** shipped with the install manifests, so only the components that need to talk to each other can.
- **Mutual TLS to the repo server** is opt-in since 3.5. It makes sure only Argo CD's own components can ask the repo server to render manifests.

## Source integrity

Argo CD deploys whatever the Git repository says, so a compromised Git account is a compromised cluster. Branch protection and reviews are the first line. Since 3.5, Argo CD's **Source Integrity** feature can also require that the commits it deploys for a project are **signed** by trusted keys, replacing the older GnuPG signature keys setting. Check the current documentation for the configuration fields, and test it on one project first.

## Keep up and keep a record

- **Security releases:** only the latest three minor versions receive patches. Plan upgrades so you never fall outside that window.
- **Auditing:** Argo CD records syncs and other actions as Kubernetes events on the Application, and Git history records every change to what is deployed. Ship both to your logging system.

## Worked example

A platform team shares one Argo CD across three teams. They create an AppProject per team with fixed repositories and namespaces, map each team's SSO group to a role on its own project, and set `policy.default: role:readonly`. They turn on impersonation and give each team a deployer service account with a namespaced Role. The API server moves behind an internal ingress, the shipped NetworkPolicies are applied, and production projects require signed commits. Finally, they put the Argo CD upgrade on the calendar every quarter.

## Try it

1. Run `argocd proj list` and `argocd proj get <project>` and note which projects allow `*` for repositories or destinations.
2. Read `policy.csv` in `argocd-rbac-cm` and list who has `role:admin` or permissions on `*/*`.
3. Check `argocd-cm` for `exec.enabled` and `application.sync.impersonation.enabled`.
4. Check how the API server is exposed: `kubectl get ingress,svc -n argocd`.
5. Write down three changes, in order of risk. Nothing was changed, so there is nothing to clean up.

## Common mistakes

- Leaving the `default` project open to any repository and any destination.
- Giving every developer `role:admin` "for now".
- Exposing the API server publicly with the admin account still enabled.
- Storing long-lived cluster tokens when workload identity is available.
- Running a minor version that no longer gets security patches.

## Key terms

- **Least privilege:** each person and component gets only the access it needs.
- **Impersonation:** syncing as a per-destination service account instead of the controller's own identity.
- **NetworkPolicy:** a Kubernetes rule that limits which pods can talk to each other.
- **Source Integrity:** the 3.5 feature that requires signed commits for a project.
- **Workload identity:** cloud credentials issued to a service account, instead of a stored key.
