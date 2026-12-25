# Bootstrapping a cluster and letting Argo CD manage itself

A cluster fails on a Friday evening. The team has a new one in ten minutes, but then spends the weekend remembering what was installed by hand: the ingress controller with special flags, a monitoring stack, three RBAC tweaks in Argo CD. With a bootstrapped setup, the same recovery is one command and a coffee: the new cluster pulls everything else from Git.

Bootstrapping is the first match that lights the stove. After that, the stove keeps itself going from the wood pile in Git.

## The bootstrap problem

Argo CD installs things from Git, but something has to install Argo CD first. That is the **bootstrap**: one step, run once per cluster, usually one of these:

- `kubectl apply` of the Argo CD install manifest, then one root Application.
- `helm install` of the Argo CD chart with your values.
- Terraform or another provisioning tool that creates the cluster and installs Argo CD in the same run.

Keep the bootstrap as small as possible. Everything else should come from Git.

## The root application

After Argo CD is running, you apply one **root Application** (the app of apps) or one ApplicationSet. It points at a folder such as `clusters/prod-eu/` that lists everything this cluster runs:

```text
clusters/prod-eu/
  argocd.yaml        # Argo CD itself
  addons.yaml        # ingress, cert-manager, monitoring, secrets
  apps.yaml          # team applications
```

To add something to the cluster, you add a file to that folder in a pull request.

## Argo CD managing itself

One of those Applications points at **Argo CD's own** manifests or Helm chart, with your settings. From then on:

- Upgrading Argo CD is a pull request that changes the version.
- Settings live in Git: `argocd-cm`, `argocd-rbac-cm`, `argocd-cmd-params-cm`, AppProjects and repository Secrets (encrypted, never plain).
- Use `ServerSideApply=true` for it: the CRDs are large, and the ApplicationSet CRD needs server-side apply since 3.3.
- Be careful with prune and deletion on this Application: deleting it could remove Argo CD itself. Many teams turn off prune for it, or add `argocd.argoproj.io/sync-options: Delete=false` to key resources.

## Order with sync waves

A new cluster needs things in order:

1. **Wave -2:** CRDs and namespaces.
2. **Wave -1:** controllers: ingress, cert-manager, the secrets operator, monitoring.
3. **Wave 0:** applications, which use those CRDs and controllers.

Sync waves on the child Applications set this order. By default Argo CD doesn't assess the health of an `Application` resource, so a wave would not wait for the child apps in the previous wave to become healthy. Add the documented health check for `argoproj.io/Application` in `argocd-cm`; then each wave really waits for the one before it.

## Disaster recovery

With all of this in Git, a rebuild is repeatable: create a cluster, run the bootstrap command, and wait. Two things still need their own plan:

- **Data:** databases and volumes need backups and restores; Git doesn't hold them.
- **Secrets:** an encrypted secret needs its decryption key (for example the Sealed Secrets key) or access to the external secret store. Back up keys safely, outside the cluster.

Test the rebuild before you need it.

## Worked example

A team keeps `clusters/staging/` with three Application files. To rebuild staging, they create a kind or cloud cluster, run `kubectl apply -n argocd --server-side -f install.yaml` and then `kubectl apply -f clusters/staging/root.yaml`. Argo CD takes over: it upgrades itself to the version in Git, installs the add-ons in waves, then the apps. The team times the rebuild at 12 minutes and writes it into their runbook.

## Try it

1. Create a folder `clusters/lab/` with a root Application pointing at it.
2. Add an Application for Argo CD itself using the install manifest of the version you run.
3. Add an add-on in wave -1 and an app in wave 0, then sync the root app and watch the order.
4. Clean up: delete the test cluster, or the Applications with `--cascade=false` if you keep it.

## Common mistakes

- A bootstrap script that grows until it installs everything, so Git is no longer the record.
- Pruning the Application that manages Argo CD and deleting Argo CD.
- Plain-text repository credentials in the settings folder.
- Never testing a rebuild, then finding the missing step during an outage.

## Key terms

- **Bootstrap:** the one-time step that installs Argo CD and the root app.
- **Root application:** the Application that points at everything a cluster runs.
- **Self-managed Argo CD:** Argo CD deployed by an Application in Argo CD.
- **Sync wave:** a number that sets the order in which resources or Applications sync.
