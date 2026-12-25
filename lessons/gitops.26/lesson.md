# Upgrading, backing up and recovering Argo CD

Two questions every platform team eventually faces. First: the Argo CD you installed a year ago is now three minor versions behind and no longer gets security patches, so how do you upgrade without breaking hundreds of applications? Second: the management cluster is gone, so how fast can you get Argo CD back? With GitOps, most of the answer is already in Git, but not all of it.

Backing up Argo CD is like keeping a spare set of house keys with someone you trust: the house plans are already in Git, but you still need a way in.

## What to back up

Argo CD's state is Kubernetes objects in its namespace:

- **Applications, ApplicationSets and AppProjects.**
- **Settings:** `argocd-cm`, `argocd-rbac-cm`, `argocd-cmd-params-cm`, the notifications ConfigMap and the others.
- **Repository and cluster Secrets**, and `argocd-secret`.

In a mature GitOps setup, almost all of this is **already in Git**: the root application, projects, ApplicationSets and settings are managed by Argo CD itself. What usually isn't in Git in plain form is the secrets: repository credentials, cluster credentials, SSO client secrets and, if you use Sealed Secrets, the **sealing keys** that decrypt everything else.

## argocd admin export and import

For a snapshot, the CLI can export Argo CD's applications, ApplicationSets, projects, main settings ConfigMaps and Secrets to one YAML file. It leaves out `argocd-cmd-params-cm` and the notifications configuration, so keep those in Git:

```bash
argocd admin export -n argocd > argocd-backup.yaml
```

And restore it into a fresh installation:

```bash
argocd admin import -n argocd - < argocd-backup.yaml
```

The export **contains secrets**, so store it **encrypted**, for example in a secret store or an encrypted bucket with restricted access. Run it on a schedule (a CronJob is common) and before every upgrade.

## The GitOps answer to disaster recovery

If the management cluster is lost, the GitOps recovery is short:

1. Create a new cluster.
2. Restore the keys and credentials that aren't in Git: the sealing keys, or the credentials External Secrets Operator uses to reach its store.
3. Install Argo CD with your **bootstrap** command (the same pinned manifest or Helm values you used originally).
4. Apply the **root application**. Argo CD reads Git and recreates projects, ApplicationSets, settings and every application.

The export is your safety net for anything that drifted from Git or was never committed. Practise the whole procedure on a test cluster: an untested recovery plan is a guess.

## Upgrades

Argo CD releases a new minor version about every three months, and only the latest three minor versions get patches. Plan to upgrade at least a couple of times a year.

- **Read every upgrading page** between your version and the target. Each minor version has an "Upgrading x to y" page in the documentation listing behaviour changes, removed flags and required actions.
- **Upgrade one minor version at a time** in production, for example 3.4 to 3.5, then 3.5 to 3.6.
- **Use server-side apply** for the install manifests. Some CRDs are too large for client-side apply, and since 3.3 the ApplicationSet CRD needs server-side apply to install or upgrade:

```bash
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
```

- **Test in a staging Argo CD first**, with a copy of real applications.
- **Watch after the upgrade:** applications that change sync or health status, new OutOfSync diffs, errors in the controller and repo server logs, and the metrics dashboards.

Patch releases (3.6.6 to 3.6.7) are safer and should be applied promptly, especially security fixes.

## Upgrading with Helm

If you install with the community `argo-cd` Helm chart, remember that the **chart has its own version numbers**, separate from Argo CD's. A chart upgrade can change default values as well as the Argo CD version. Read the chart's changelog as well as Argo CD's upgrading pages, and compare the rendered output (`helm diff` or `helm template`) before applying.

## Rolling back an upgrade

If an upgrade goes wrong, reapply the **previous version's manifests** (or the previous chart version). Check the upgrading page first: if the newer version changed settings or migrated data, you may need to restore those settings from your pre-upgrade export. This is why you take an export immediately before every upgrade.

## Worked example

A team runs Argo CD 3.4 and wants 3.6. They export to an encrypted store, read the 3.4 to 3.5 and 3.5 to 3.6 upgrading pages, and list the changes that affect them. They upgrade their staging Argo CD to 3.5, watch it for two days, then to 3.6, and watch again. The same steps then run in production, one minor version at a time, each from a pull request that changes the pinned version. Later that year they rebuild a test management cluster from scratch with the bootstrap and root app, restoring only the sealing keys, and time it.

## Try it

1. Run `argocd admin export -n argocd > backup.yaml` against a test installation and look at the kinds it contains.
2. Make sure no Application carries `resources-finalizer.argocd.argoproj.io` (set `preserveResourcesOnDeletion: true` on ApplicationSets), or deleting the namespace deletes their workloads too. Then delete the test cluster's Argo CD namespace, reinstall the same version with server-side apply, and run `argocd admin import -n argocd - < backup.yaml`.
3. Check that `argocd app list` shows every application.
4. Open the upgrading page for your next minor version and list the items that affect you.
5. Clean up: securely delete `backup.yaml`, because it contains secrets.

## Common mistakes

- Skipping minor versions in production.
- Upgrading without reading the upgrading pages in between.
- Storing the export unencrypted.
- Backing up Argo CD but not the sealing keys or store credentials.
- Never testing the recovery procedure.

## Key terms

- **argocd admin export / import:** CLI commands that save and restore Argo CD's applications, projects, core settings and Secrets.
- **Bootstrap:** the first install of Argo CD and its root application on a new cluster.
- **Upgrading page:** the documentation page listing changes between two minor versions.
- **Server-side apply:** applying manifests through the API server, needed for large CRDs.
