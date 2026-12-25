"""The planned outline of GitOps with Argo CD (wm-lms BLUEPRINT, CB48-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml
and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/gitops-with-argo-cd.py

Reuses the shared Argo CD and Argo Rollouts lessons gitops-argo.01-.21 written for the CAPA course (CB9), plus
cloudnative.07 and k8s-security.26. The new gitops.* lessons are shared library lessons (registry:
generator/inputs/gitops-shared.md), written course-neutral so other courses (Platform Engineering and SRE, CAPA) can
list them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "gitops-with-argo-cd"

WHERE = ("a GitHub Codespace on your own public repository gitops-lab, with Docker, kind, kubectl, Helm and the argocd "
         "CLI, running a local kind Kubernetes cluster (no cloud account or card)")


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(n, title, minutes, after, covers, show, analogy=""):
    """A new shared gitops.* library lesson, written course-neutral so other courses can reuse it."""
    return L(title, minutes, after, covers, show, kind="new", ref=f"gitops.{n:02d}", analogy=analogy)


def R(ref, title):
    """A shared library lesson reused as written (title, length and brief are the library's; it keeps its video,
    whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="20%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = ("Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (it keeps your "
        "files, but the kind cluster must be recreated with the setup script after a restart); delete it only after the "
        "last lab. Everything here fits in the free monthly Codespaces allowance.")

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: GitOps and your lab",
    "lessons": [
        L("Start here: what GitOps with Argo CD changes, and how you will learn it", 5,
          "Explain in one minute what GitOps with Argo CD does for a team, and describe the lab setup and the project built in the labs.",
          ["the problem: deployments run by hand or by pipelines that hold cluster passwords, clusters that drift from what anyone wrote down, and no clear record of what runs where",
           "GitOps in one sentence: the desired state of every cluster lives in Git, and an agent inside the cluster keeps making the cluster match it",
           "Argo CD is the most widely used GitOps tool for Kubernetes (a CNCF graduated project); the version taught is Argo CD 3.6 (December 2026), with 3.7 in release candidate",
           "the path: GitOps ideas, Argo CD fundamentals, syncing, Helm and Kustomize, repository layout and promotion, CI and image updates, app of apps and ApplicationSets, secrets, multi-tenancy and security, many clusters, progressive delivery with Argo Rollouts, and day-2 operations",
           "the labs: your own public GitHub repository gitops-lab opened in a GitHub Codespace, with a kind cluster and Argo CD inside it; no cloud account or card",
           "the project: a small web app (podinfo) deployed to dev, staging and production, promoted by pull request, with sealed secrets, RBAC, canary releases and alerts",
           "what you need first: basic Kubernetes (pods, Deployments, Services, kubectl apply) and basic Git (commit, push, pull requests)",
           "how to study: watch, read the notes, do the lab, take the quiz; break things on purpose and watch Argo CD react"],
          "a cluster drifting away from a sticky-note plan, then the same cluster locked to a Git repository by a loop; the course path as a road with twelve stops; a Codespace terminal with kind and Argo CD.",
          analogy="GitOps turns the cluster into a mirror of a Git repository: change the repository, and the reflection follows."),
        R("gitops-argo.01", "GitOps principles: declarative, versioned, pulled and continuously reconciled"),
        R("cloudnative.07", "GitOps tools compared: Argo CD and Flux"),
        N(1, "A GitOps lab: kind, kubectl, Helm, the argocd CLI and a Git repository", 6,
          "Set up a free local GitOps lab with a kind cluster, the command-line tools and a Git repository that an in-cluster agent can read.",
          ["kind runs a Kubernetes cluster inside Docker containers; a GitHub Codespace gives you Docker, a terminal and an editor in the browser, so a small laptop is enough",
           "tools: Docker, kind, kubectl, Helm and the argocd CLI; a dev container file pins and installs them so every learner has the same setup",
           "the Git repository: a public repository you own, so an agent in the cluster can read it without credentials; never commit real secrets to it",
           "resources: a Codespace with 4 cores and 16 GB of memory runs kind, Argo CD and the sample apps comfortably",
           "reaching web UIs with kubectl port-forward and the Codespaces ports panel, without exposing anything to the internet",
           "a cluster in a Codespace doesn't survive a restart: a setup script recreates it in a minute",
           "cost: free within the monthly Codespaces allowance; stop the Codespace when you pause"],
          "a browser tab with a Codespace; inside it Docker running a kind cluster; an arrow from the learner's GitHub repository to an agent in the cluster; port-forward arrows to the browser.",
          analogy="The lab is a flight simulator: real controls and real instruments, and a crash costs nothing."),
    ],
    "labs": [
        LAB("Lab: Set up the GitOps lab: a Codespace, a kind cluster and your gitops-lab repository", 4, 25,
            ["Create a public GitHub repository `gitops-lab` and add the dev container files the guide gives (Docker-in-Docker, kubectl, Helm, kind and the argocd CLI with pinned versions).",
             "Open it in a GitHub Codespace (4 cores) and check `docker version`, `kind version`, `kubectl version --client`, `helm version` and `argocd version --client`.",
             "Create the cluster with the repository's `scripts/cluster-up.sh` (`kind create cluster --name gitops-lab`) and check `kubectl get nodes` and `kubectl get pods -A`.",
             "Add the podinfo manifests the guide gives under `apps/podinfo/base/`, apply them once with `kubectl apply -k`, and open the app through a port-forward.",
             "Delete what you applied by hand (`kubectl delete -k`), commit and push: from now on, only Argo CD applies changes."],
            "`kubectl get nodes` shows one Ready node in the kind-gitops-lab context, the five tools print their versions, podinfo answered on the forwarded port, and your repository on GitHub contains `.devcontainer/`, `scripts/cluster-up.sh` and `apps/podinfo/base/`.",
            "Nothing to delete yet: keep the repository, the Codespace and the cluster. " + KEEP),
    ],
    "quiz": {"focus": [
        "What GitOps means in one sentence",
        "The four OpenGitOps principles",
        "Push-based vs pull-based deployment",
        "What drift is and how reconciliation handles it",
        "Where CI ends and the GitOps agent begins",
        "Argo CD vs Flux at a glance",
        "Why the lab repository is public and holds no real secrets",
        "What kind is and why the labs use it",
        "Reaching a UI safely with port-forward",
        "Why the labs never apply changes by hand after setup",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Argo CD fundamentals",
    "lessons": [
        R("gitops-argo.02", "Argo CD architecture: API server, repo server, application controller and more"),
        R("gitops-argo.03", "Installing Argo CD and logging in with the UI and the CLI"),
        R("gitops-argo.04", "The Application resource: source, destination and project"),
        R("gitops-argo.06", "Sync status and health status: Synced, OutOfSync, Healthy, Progressing and Degraded"),
        N(2, "Argo CD 3.x today: releases, support and what changed since 2.x", 6,
          "Explain how Argo CD is released and supported, and the 3.x changes that matter when you install or upgrade it.",
          ["release cadence: a new minor version about every three months, with a release candidate first; the latest three minor versions get patch and security releases (3.6, 3.5 and 3.4 in December 2026; 3.7 is in release candidate)",
           "Argo CD 3.0 (2025) changed defaults: annotation-based resource tracking instead of the instance label, fine-grained RBAC where update and delete no longer cover an application's resources, logs RBAC always enforced, repositories only in Secrets (not in argocd-cm), and noisy kinds such as Endpoints and Lease excluded by default",
           "3.1 to 3.3: OCI registries as application sources, the Source Hydrator, PreDelete hooks, and the ApplicationSet CRD too big for client-side apply, so installs and upgrades use kubectl apply --server-side --force-conflicts",
           "3.4 to 3.6: cluster versions shown as v1.x.y, Helm 4 bundled from 3.5, Source Integrity replacing GnuPG signature keys, opt-in mutual TLS to the repo server, impersonation for every API operation, Server-Side Diff for apps that use ServerSideApply, and a separate rollback permission",
           "how to read the upgrade notes: every minor version has an 'upgrading x to y' page; read every page between your version and the target, and upgrade one minor version at a time in production",
           "checking what you run: argocd version shows the client and server versions; the image tag on argocd-server shows the server version"],
          "a release timeline 2.14, 3.0 ... 3.6 with the supported window shaded; then a short card per release with its headline changes; the upgrading pages as a stack of documents.",
          analogy="Argo CD releases are like a train timetable: a new train every quarter, and only the last three trains still get repairs."),
    ],
    "labs": [
        LAB("Lab: Install Argo CD 3.6 and deploy your first application from the UI and the CLI", 2, 30,
            ["Install Argo CD into the `argocd` namespace with `kubectl apply --server-side --force-conflicts` and the pinned v3.6 install manifest, and wait for every pod to be Ready.",
             "Read the initial admin password, port-forward `svc/argocd-server`, log in to the UI and with `argocd login`, change the password and delete `argocd-initial-admin-secret`.",
             "Create the `podinfo-dev` application from the UI, pointing at your repository's `apps/podinfo/base` path, and sync it by hand.",
             "Create a second copy with `argocd app create` from the CLI, then compare `argocd app get` with the UI's tree view.",
             "Delete the CLI copy with `argocd app delete` and watch its resources go."],
            "`argocd version` shows a v3.6 server, `argocd app get podinfo-dev` reports Synced and Healthy, the podinfo page answers through a port-forward, and the CLI copy and its resources are gone.",
            "Keep Argo CD and podinfo-dev. " + KEEP),
        LAB("Lab: Declarative applications: an Application manifest in Git, and a broken app on purpose", 4, 25,
            ["Write `argocd/podinfo-dev.yaml`, an Application manifest for podinfo, commit it and apply it once with kubectl (Argo CD adopts the UI-created app).",
             "Change the replica count in Git, push, refresh the app and read the diff before syncing.",
             "Break the app on purpose with an image tag that doesn't exist; watch the health turn Degraded or Progressing and find the reason in the resource tree and events.",
             "Fix the tag in Git, sync, and read the app's history and the revision each sync used."],
            "`argocd app get podinfo-dev` shows the source from `argocd/podinfo-dev.yaml`, the history lists at least three syncs, and the app is Synced and Healthy again with the corrected image.",
            "Keep the application for the next labs. " + KEEP),
    ],
    "quiz": {"focus": [
        "What the repo server, application controller and API server each do",
        "Where Argo CD keeps its own settings",
        "Installing with server-side apply",
        "The initial admin password and why to delete its Secret",
        "The main fields of an Application",
        "Sync status vs health status",
        "What Progressing and Degraded mean",
        "Argo CD's release cadence and support window",
        "Changes in Argo CD 3.0 defaults",
        "How to plan an Argo CD upgrade",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Syncing: policies, options, order and drift",
    "lessons": [
        R("gitops-argo.07", "Manual and automated sync: prune, self-heal and allow-empty"),
        R("gitops-argo.08", "Sync options: CreateNamespace, ServerSideApply, PruneLast, Replace and more"),
        R("gitops-argo.09", "Sync phases, waves and hooks: ordering a deployment"),
        R("gitops-argo.10", "Diffing, refresh and ignoreDifferences"),
        R("gitops-argo.13", "The reconciliation loop: polling, webhooks, caching and timeouts"),
        N(3, "Resource tracking and deletion: what Argo CD owns, orphans and finalizers", 6,
          "Explain how Argo CD knows which resources belong to an application, and predict what deleting an application does.",
          ["resource tracking: Argo CD marks each resource it manages; annotation-based tracking (argocd.argoproj.io/tracking-id) is the default since 3.0, with label and annotation+label as options in argocd-cm",
           "why tracking matters: two applications that manage the same resource fight over it; tools that copy labels (for example Helm charts or operators) confused the old label method",
           "orphaned resources: things in the destination namespace that no application tracks; an AppProject can warn about them, with an ignore list",
           "deleting an application: with the resources-finalizer.argocd.argoproj.io finalizer, Argo CD deletes its resources (cascade, foreground or background); without it, only the Application object goes and the resources stay",
           "argocd app delete --cascade=false, and the argocd.argoproj.io/sync-options: Delete=false annotation that keeps a single resource such as a PersistentVolumeClaim",
           "PreDelete and PostDelete hooks run jobs around an application's deletion (PreDelete since 3.3)",
           "stuck deletions: a finalizer that can't finish (an unreachable cluster, a resource with its own finalizer); find the blocker before removing a finalizer by hand"],
          "a cluster with resources tagged by tracking ids, one untagged orphan highlighted; then two deletions side by side: with the finalizer (everything goes) and without (resources stay).",
          analogy="Tracking is a name tag on every box Argo CD carries in; when it moves out, it only takes the boxes with its name on them."),
    ],
    "labs": [
        LAB("Lab: Automated sync, prune and self-heal: watch Argo CD undo drift", 1, 25,
            ["Turn on automated sync for podinfo-dev in its Application manifest (first without prune and selfHeal), push, and watch a Git change deploy without pressing Sync.",
             "Scale the Deployment by hand with kubectl and see the app go OutOfSync but stay that way; then turn on selfHeal and watch Argo CD undo the change.",
             "Delete a ConfigMap from Git and see it stay in the cluster; turn on prune and watch it go.",
             "Add `argocd.argoproj.io/sync-options: Prune=false` to one resource, remove it from Git, and see Argo CD keep it and report it.",
             "Read the app's events and conditions to see each automatic action."],
            "with automated, prune and selfHeal on, a manual `kubectl scale` is reverted within a minute, a resource removed from Git is deleted, the one marked Prune=false stays with a warning, and the events show each automatic sync.",
            "Keep automated sync on for podinfo-dev. " + KEEP),
        LAB("Lab: Sync waves and hooks: run a database migration before the app starts", 3, 30,
            ["Add a `podinfo-waves` application whose manifests the guide gives: a Namespace and ConfigMap in wave -1, a PostgreSQL StatefulSet in wave 0, a migration Job as a PreSync hook and podinfo in wave 1.",
             "Sync and watch the order in the UI and with `argocd app get --show-operation`.",
             "Make the migration Job fail on purpose and see the sync stop before podinfo is updated.",
             "Fix it, set `hook-delete-policy: BeforeHookCreation,HookSucceeded`, sync again and see the Job cleaned up.",
             "Add a PostSync hook that calls podinfo's health endpoint, and an ignoreDifferences rule for a field a controller changes."],
            "the operation history shows the waves in order, the failed migration stopped the sync before podinfo changed, the fixed sync succeeded with the hook Job deleted afterwards, and the PostSync check passed.",
            "Delete the `podinfo-waves` application with cascade (its namespace goes with it). " + KEEP),
    ],
    "quiz": {"focus": [
        "What automated sync does and doesn't do by default",
        "prune vs selfHeal",
        "Choosing a sync option for a situation",
        "Sync phases and hook types",
        "How sync waves order resources",
        "Hook delete policies",
        "ignoreDifferences and when to use it",
        "Polling interval vs webhooks",
        "Annotation-based resource tracking",
        "What happens when an application with and without the resources finalizer is deleted",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Packaging manifests: Helm, Kustomize, OCI and plugins",
    "lessons": [
        R("gitops-argo.11", "Argo CD and Helm: charts, values and parameters"),
        R("gitops-argo.12", "Argo CD and Kustomize: bases, overlays, images and patches"),
        N(4, "Multiple sources and OCI: charts, values and manifests from more than one place", 7,
          "Configure an application with several sources and with OCI artifacts, and know when each pattern helps.",
          ["spec.sources (plural) lists several sources whose manifests are combined into one application",
           "the common pattern: a Helm chart from a chart repository with a values file from your own Git repository, joined with ref and $ref/path in valueFiles",
           "limits: no two sources should produce the same resource; the UI and some CLI commands (rollback) treat multi-source apps differently; keep it to a few sources",
           "OCI registries as sources (since 3.1): Helm charts and plain manifests stored as OCI artifacts in registries such as GitHub Container Registry or a cloud registry, referenced with an oci:// URL and a tag or digest",
           "repository credentials for private Git, Helm and OCI sources live in Secrets labelled argocd.argoproj.io/secret-type: repository, and credential templates (repo-creds) cover many repositories with one Secret",
           "Helm 4 is bundled from Argo CD 3.5: some charts render slightly differently, so read the diff after an upgrade",
           "when not to use multiple sources: if one Kustomize overlay or umbrella chart can express it, that is easier to review"],
          "an Application with two arrows in: a chart from a Helm repository and a values file from Git, merged by the repo server; then an OCI registry with a versioned artifact as a third kind of source.",
          analogy="Multiple sources are a recipe from a cookbook with your own notes clipped to the page: the book stays untouched, your changes live with you."),
        N(5, "Config Management Plugins: rendering manifests with other tools", 6,
          "Explain when a Config Management Plugin is needed and how one is installed as a repo-server sidecar.",
          ["Argo CD renders plain YAML, Helm, Kustomize and Jsonnet itself; anything else (cdk8s, Tanka, a templating script, Helm with extra steps) needs a Config Management Plugin (CMP)",
           "a CMP is a sidecar container on the repo server with the tool installed and a plugin.yaml (a ConfigManagementPlugin) that defines init and generate commands",
           "discovery: a plugin can claim an application by a file pattern or command, or the Application names it in spec.source.plugin",
           "the generate command prints manifests to standard output; parameters and environment variables (ARGOCD_APP_NAME, $KUBE_VERSION and ARGOCD_ENV_ variables) pass settings in",
           "security: a plugin runs code from the repository inside the repo server, so keep it minimal, pinned and reviewed",
           "the older argocd-cm plugin configuration was removed in 2.8; plugins are sidecars only",
           "alternatives: render manifests in CI and commit them (rendered manifests), which keeps the repo server simple"],
          "a repo server pod with the main container and a plugin sidecar sharing a socket; a repository with a non-standard tool's files going in and YAML coming out.",
          analogy="A CMP is a translator you hire for a language the repo server doesn't speak."),
    ],
    "labs": [
        LAB("Lab: Helm and Kustomize with Argo CD: a chart, values and an overlay", 2, 30,
            ["Create an application for the podinfo Helm chart from its chart repository with values set in the Application (`helm.valuesObject`), and sync it.",
             "Change a value with `argocd app set -p`, see the parameter override in the UI, then move it back into Git so Git stays the source of truth.",
             "Add a Kustomize overlay `apps/podinfo/overlays/dev` that sets a name prefix, a replica patch and an image tag with the `images` field, and point podinfo-dev at it.",
             "Render both locally (`helm template`, `kubectl kustomize`) and compare with Argo CD's manifests view."],
            "the Helm app is Synced and Healthy with your values, podinfo-dev now uses the dev overlay with the patched replicas and image tag, and the local renders match the manifests Argo CD shows.",
            "Delete the Helm application with cascade; keep podinfo-dev. " + KEEP),
        LAB("Lab: Multiple sources: a public chart with values from your repository", 3, 20,
            ["Write `values/podinfo-staging.yaml` in your repository.",
             "Create a multi-source Application: source one is the podinfo chart from its OCI registry (oci://ghcr.io/stefanprodan/charts), source two is your repository with `ref: values`, and the chart reads `$values/values/podinfo-staging.yaml`.",
             "Sync, then change a value in Git and watch the app go OutOfSync and update.",
             "Look at the app in the UI and with `argocd app manifests`, and note what the UI shows for each source."],
            "the multi-source app is Synced and Healthy, its pods carry the values from your file, and a Git change to the values file was deployed by a sync.",
            "Keep the staging application for the next section. " + KEEP),
    ],
    "quiz": {"focus": [
        "How Argo CD renders a Helm chart (helm template, not helm install)",
        "Values files, valuesObject and parameters",
        "Kustomize overlays and the images field",
        "Why parameter overrides break the source of truth",
        "When to use multiple sources",
        "The $ref pattern for values files",
        "OCI artifacts as sources",
        "Repository Secrets and credential templates",
        "What a Config Management Plugin is and where it runs",
        "Rendered manifests as an alternative to plugins",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Repositories, environments and promotion",
    "lessons": [
        N(6, "Repository layouts: app repos, config repos, monorepos and folders per environment", 7,
          "Choose a Git repository layout for GitOps and explain why folders per environment beat branches per environment.",
          ["separate the application source code (built by CI) from the deployment configuration (read by Argo CD); many teams keep config in its own repository so a config change doesn't trigger a build and access can differ",
           "monorepo (all apps and environments in one config repository) vs polyrepo (one per team or app): trade-offs in access control, review load, repo-server caching and webhooks",
           "environments as folders (base plus overlays/dev, overlays/staging, overlays/prod, or one values file per environment) on one branch: the recommended pattern",
           "why not a branch per environment: merges between long-lived branches drift, cherry-picks pile up, and it's hard to see what differs",
           "a layout that scales: apps/<app>/base and overlays/<env>, clusters/<cluster> for what each cluster runs, and argocd/ for Applications and projects",
           "keep each environment's difference small and visible: image tag, replicas, resources, a few settings",
           "repository access: who can merge to the folder of production, with branch protection and CODEOWNERS"],
          "two trees side by side: branches per environment with diverging histories, and folders per environment on one branch; then a full config repository layout with apps, clusters and argocd folders.",
          analogy="Folders per environment are one recipe with clearly marked variations; branches per environment are three copies of the recipe that slowly stop matching."),
        N(7, "Promoting changes between environments with pull requests", 7,
          "Promote a release from dev to staging to production in a GitOps repository, and choose between manual and automated promotion.",
          ["promotion is a Git change: copy the new image tag or configuration from the dev folder to the staging folder, then to production, each as a commit",
           "pull requests as the gate: review, required checks (render and validate the manifests, policy checks), approval from the owners of that environment",
           "what to promote: the image tag or digest and versioned config; keep environment-only settings out of the promotion",
           "automation: CI opens the promotion pull request after dev is healthy; tools such as Kargo and GitOps Promoter manage promotion pipelines on top of Argo CD",
           "checking that an environment is ready before promoting: the app is Synced and Healthy on the new revision, tests and metrics pass",
           "rollback is also a Git change: revert the promotion commit; avoid argocd app rollback for anything but an emergency, because Git then disagrees with the cluster",
           "sync policy per environment: automated sync in dev and staging, and often manual sync or sync windows in production"],
          "three folders dev, staging, prod; a commit moving an image tag from dev to staging through a pull request with checks and an approval; then the same to prod.",
          analogy="Promotion is a relay race: the baton (a tested version) is handed from runner to runner, and each handover is written down."),
        N(8, "Connecting CI to GitOps: build, push and update the manifest", 7,
          "Design a CI pipeline that builds and pushes an image and then updates the GitOps repository, without giving CI access to the cluster.",
          ["the split: CI tests the code, builds an image, scans it and pushes it with an immutable tag (the commit SHA) or digest; CD is Argo CD pulling from Git",
           "updating the manifest: the pipeline edits the image tag (kustomize edit set image, yq on a values file) and commits or opens a pull request to the config repository",
           "credentials: CI needs write access to the config repository (a GitHub App or a fine-grained token, or the built-in token when it is the same repository), not a kubeconfig",
           "avoiding loops: a CI job that commits to the same repository must not trigger itself; use path filters or a separate config repository",
           "never use the latest tag: it hides what is running and Argo CD can't see a change",
           "notifying Argo CD at once with a Git webhook instead of waiting for the next poll",
           "an alternative that needs no commit from CI: Argo CD Image Updater watches the registry and updates the application itself"],
          "a pipeline: commit, test, build, push to a registry with a SHA tag, then a bot commit to the config repository; Argo CD in the cluster pulls the change; a crossed-out arrow from CI to the cluster.",
          analogy="CI is the kitchen that cooks and labels each dish; it puts the dish on the pass and writes it on the order board, and the waiter (Argo CD) takes it to the table."),
        N(9, "Argo CD Image Updater: automatic image updates with the ImageUpdater resource", 7,
          "Configure Argo CD Image Updater to follow new image versions and choose how it writes the update back.",
          ["what it does: watches container registries for new tags of the images an application uses and updates the application when a newer one matches your rules",
           "version 1.x (current: 1.5 in December 2026) is configured with ImageUpdater custom resources instead of the older annotations on Applications; it runs as a controller next to Argo CD",
           "update strategies: semver (the highest version within a constraint such as ~1.2), newest-build (most recently built), alphabetical, and digest (follow a moving tag such as stable by its digest)",
           "tag filters with allow and ignore patterns so test builds aren't picked up",
           "write-back methods: argocd (sets a parameter override on the Application, quick but not in Git) and git (commits the new tag to the repository, the GitOps way; it needs write credentials)",
           "registry credentials for private registries, and rate limits on public ones",
           "Image Updater is an Argo Labs project, not part of Argo CD itself; check its compatibility table before upgrading either"],
          "a registry gaining a new tag 1.4.1; Image Updater checks the semver rule ~1.4, writes the tag to Git, Argo CD syncs; a second path shows the argocd write-back as a parameter override.",
          analogy="Image Updater is a newsagent who checks every morning for the next issue of your magazine and puts it in your box without being asked."),
        N(10, "Rendered manifests and the Source Hydrator", 6,
          "Explain the rendered-manifests pattern and how Argo CD's Source Hydrator writes rendered manifests to Git for review.",
          ["the problem: a small change to a Helm value or a Kustomize base can change many resources, and the pull request doesn't show what the cluster will actually get",
           "the rendered-manifests pattern: render templates to plain YAML and commit the result, so reviewers see the real change and Argo CD applies plain YAML",
           "the Source Hydrator (spec.sourceHydrator): Argo CD renders the dry source (drySource), commits the hydrated manifests to a branch (syncSource or hydrateTo), and syncs from there",
           "it needs a separate commit-server component and push credentials; hydrated paths must be subfolders, not the repository root (3.2)",
           "since 3.3 a hydrated commit is made only when the rendered output changes, with the hydration state kept in a git note",
           "GitOps Promoter (Argo Labs) builds on hydrated branches to promote between environments with pull requests",
           "status in December 2026: still maturing; check the current docs for its maturity before relying on it in production"],
          "a dry branch with Helm and Kustomize files, the hydrator rendering them, a hydrated branch of plain YAML per environment, and Argo CD syncing from the hydrated branch; a pull request showing a full rendered diff.",
          analogy="Hydration is like printing the final menu from the chef's recipe notes: the guests and the inspector read exactly what will be served."),
    ],
    "labs": [
        LAB("Lab: Three environments with Kustomize overlays and promotion by pull request", 2, 35,
            ["Create overlays for dev, staging and prod under `apps/podinfo/overlays/` with different replicas, a colour message and an image tag each, and one Application per environment in its own namespace.",
             "Turn on automated sync for dev and staging and leave prod manual.",
             "Protect `main` with a rule that needs a pull request, then change the image tag in dev, merge and watch dev update.",
             "Promote the same tag to staging with a pull request that changes only `overlays/staging`, then to prod, and sync prod by hand.",
             "Roll prod back with `git revert` of the promotion commit and sync."],
            "the three apps are Synced and Healthy with their own replicas and messages, each promotion was a separate merged pull request changing one overlay, and prod shows the reverted tag after the revert commit.",
            "Keep the three environments for the next labs. " + KEEP),
        LAB("Lab: CI to GitOps: GitHub Actions builds an image and updates the dev overlay", 3, 35,
            ["Add a tiny web app (a Dockerfile and an HTML page) under `src/web/` and a workflow `.github/workflows/build.yml` the guide gives.",
             "The workflow builds the image, pushes it to GitHub Container Registry with the commit SHA as the tag, runs `kustomize edit set image` in `apps/web/overlays/dev` and pushes the change (it ignores its own commits with a path filter).",
             "Make the package public, add a `web-dev` Application, then change the page and push.",
             "Watch the workflow run, the bot commit appear and Argo CD deploy the new tag."],
            "the workflow succeeded, GHCR shows the image tagged with the commit SHA, the dev overlay holds that tag in a bot commit, and the web-dev pods run it and serve your changed page.",
            "Keep web-dev for the Image Updater lab. " + KEEP),
        LAB("Lab: Argo CD Image Updater: follow new tags automatically", 4, 30,
            ["Install Argo CD Image Updater 1.x into the `argocd` namespace from its pinned install manifest.",
             "Add semver tags to your web image: change the workflow to also push a `v1.0.0`-style tag from a Git tag, and push tag v1.0.0.",
             "Create an ImageUpdater resource for the `web-dev` application with the semver strategy and a `~1.0` constraint, using the argocd write-back method.",
             "Push Git tag v1.0.1 and watch Image Updater set the new image on the application; read its logs.",
             "Push v1.1.0 and see it ignored by the constraint; then explain why the git write-back is the GitOps choice."],
            "the Image Updater logs show v1.0.1 selected, web-dev runs v1.0.1, and v1.1.0 was not picked up under the ~1.0 constraint.",
            "Delete the ImageUpdater resource so it stops changing web-dev. " + KEEP),
    ],
    "quiz": {"focus": [
        "Separating app source and deployment configuration",
        "Monorepo vs polyrepo trade-offs",
        "Folders per environment vs branches per environment",
        "Promotion as a pull request",
        "Rolling back with git revert",
        "What CI should and shouldn't have access to",
        "Immutable image tags",
        "Image Updater strategies",
        "Image Updater write-back methods",
        "What the Source Hydrator commits and where",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Many applications: app of apps and ApplicationSets",
    "lessons": [
        R("gitops-argo.14", "App of apps: bootstrapping a cluster from one Application"),
        R("gitops-argo.15", "ApplicationSets: list, cluster, Git and matrix generators"),
        N(11, "ApplicationSets in depth: Go templates, pull request previews and progressive syncs", 7,
          "Write production ApplicationSets with Go templates, template patches, pull request generators and progressive syncs.",
          ["goTemplate: true with missingkey=error turns on Go templates with functions, and catches typos",
           "templatePatch for fields a plain template can't express, such as optional sync policies per element",
           "the pull request generator: one preview environment per open pull request (GitHub, GitLab, Bitbucket, Azure DevOps, Gitea), deleted when the pull request closes",
           "the SCM provider generator: one application per repository in an organization that matches a filter",
           "safety: syncPolicy.preserveResourcesOnDeletion and applicationsSync policies (create-only, create-update, create-delete) so a bad generator doesn't delete production apps",
           "progressive syncs (RollingSync): update applications in steps by label (dev, then staging, then prod), with each step waiting for health; metrics for progressive syncs arrived in 3.6",
           "who may create ApplicationSets: they can create apps in any project, so keep them to admins or use ApplicationSets in any namespace with care"],
          "an ApplicationSet with a generator fanning out to applications; pull requests 41 and 42 each getting a preview environment that disappears on merge; a progressive sync advancing in steps dev > staging > prod.",
          analogy="An ApplicationSet is a mail merge for clusters: one letter template, many addresses, and a rule for which ones to send first."),
        N(12, "Bootstrapping a cluster and letting Argo CD manage itself", 6,
          "Bootstrap a new cluster from Git so that Argo CD, its settings and every platform add-on are themselves managed by GitOps.",
          ["the bootstrap problem: something has to install Argo CD before Argo CD can install anything; usually one Helm or kubectl command, or Terraform, run once",
           "after that, a root Application (app of apps) or an ApplicationSet points at a clusters/<name> folder that lists everything the cluster runs",
           "Argo CD managing itself: an Application for Argo CD's own manifests or Helm chart, so upgrades and settings changes are pull requests; use ServerSideApply and care with prune",
           "platform add-ons first with sync waves: CRDs and namespaces, then controllers (ingress, cert-manager, sealed secrets, monitoring), then apps",
           "disaster recovery becomes repeatable: a new cluster plus the bootstrap command rebuilds everything from Git (data and secrets need their own plan)",
           "settings as code: argocd-cm, argocd-rbac-cm, projects and repository Secrets kept in Git (secrets encrypted)"],
          "an empty cluster; one bootstrap command installs Argo CD; a root app pulls in Argo CD itself, add-ons in waves and then apps; a loop arrow showing Argo CD upgrading itself from a pull request.",
          analogy="Bootstrapping is the first match that lights the stove; after that the stove keeps itself going from the wood pile in Git."),
    ],
    "labs": [
        LAB("Lab: App of apps: bootstrap the cluster from one root Application", 1, 30,
            ["Create `clusters/gitops-lab/` with one Application manifest per app (podinfo-dev, staging, prod and web-dev) and a root Application that points at that folder.",
             "Delete the existing Applications without cascade (`argocd app delete --cascade=false`) so their resources keep running.",
             "Apply only the root Application and watch it recreate the child applications, which adopt the running resources.",
             "Add sync waves so the namespaces app syncs before the others, and add a new child by committing one file."],
            "`argocd app list` shows the root app and its children, all Synced and Healthy, the pods were never restarted during the switch, and the new child appeared from a commit alone.",
            "Keep the root application. " + KEEP),
        LAB("Lab: ApplicationSets: one application per environment from the Git directory generator", 3, 30,
            ["Write an ApplicationSet with goTemplate that uses the Git directory generator on `apps/podinfo/overlays/*` to create podinfo-dev, staging and prod.",
             "Remove the three hand-written podinfo Applications from the root app's folder without deleting their resources, and let the ApplicationSet take them over.",
             "Add an `overlays/qa` folder and watch a fourth app appear; delete it and see what the applicationsSync policy allows.",
             "Use templatePatch to turn on automated sync for every environment except prod."],
            "the ApplicationSet status lists the generated apps, a new overlay folder created a new app without any other change, and prod is the only generated app with manual sync.",
            "Delete the qa overlay if it is still there. " + KEEP),
    ],
    "quiz": {"focus": [
        "What the app of apps pattern solves",
        "The main ApplicationSet generators",
        "Combining generators with matrix",
        "Go templates and missingkey=error",
        "templatePatch",
        "The pull request generator",
        "applicationsSync policies and preserveResourcesOnDeletion",
        "Progressive syncs",
        "Bootstrapping a cluster",
        "Argo CD managing its own installation",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Secrets in GitOps",
    "lessons": [
        R("k8s-security.26", "Kubernetes Secrets: where they live, who can read them, and what base64 is not"),
        N(13, "Secrets in GitOps: the options and the trade-offs", 6,
          "Compare the ways to manage secrets in a GitOps workflow and choose one for a team.",
          ["the rule: no plain secrets in Git, ever; base64 in a Secret manifest is encoding, not encryption, and Git history keeps everything",
           "encrypt in Git: Sealed Secrets (a controller holds the private key; you commit SealedSecret resources) and SOPS (encrypt values with age or a cloud KMS key; Argo CD needs a plugin or a decrypting tool such as KSOPS)",
           "reference from Git: External Secrets Operator (commit an ExternalSecret that points at a secret in a store such as AWS Secrets Manager, Azure Key Vault, Google Secret Manager or Vault) and the Secrets Store CSI Driver (mount secrets as files)",
           "why Argo CD should not inject secrets itself: tools such as argocd-vault-plugin put secret values into the rendered manifests, which Argo CD caches; the Argo CD docs recommend operators that create Secrets in the cluster instead",
           "trade-offs: who can decrypt, rotation, auditing, what happens on a new cluster, and the key you must back up",
           "a common choice: External Secrets Operator when a cloud or Vault secret store exists, Sealed Secrets for small teams and labs"],
          "a decision tree: is there a secret store? yes > External Secrets Operator or CSI driver; no > Sealed Secrets or SOPS; a crossed-out plain Secret in Git.",
          analogy="Encrypting in Git is posting a locked box; referencing a store is posting a cloakroom ticket."),
        N(14, "Sealed Secrets: encrypting Secrets that are safe to commit", 6,
          "Seal a Kubernetes Secret with kubeseal, commit it, and manage the controller's keys safely.",
          ["the controller runs in the cluster with a key pair; kubeseal encrypts a Secret with the public key into a SealedSecret that only that controller can decrypt",
           "scopes: strict (bound to name and namespace, the default), namespace-wide and cluster-wide",
           "the workflow: kubectl create secret --dry-run=client -o yaml | kubeseal -o yaml > sealed.yaml; commit it; Argo CD applies it; the controller creates the Secret",
           "key renewal: a new key every 30 days by default; old keys stay to decrypt older SealedSecrets; re-seal to use the new key",
           "back up the sealing keys (the Secrets labelled sealedsecrets.bitnami.com/sealed-secrets-key): without them a rebuilt cluster can't decrypt anything in Git",
           "updating and rotating a value means sealing a new one; rotating the real credential is still your job",
           "the project is maintained by Bitnami (Broadcom) at bitnami/sealed-secrets; install the controller with its Helm chart or manifest, ideally from Argo CD"],
          "a laptop with kubeseal and the public key; a SealedSecret in Git; the controller in the cluster with the private key turning it into a Secret; a safe holding the key backup.",
          analogy="Sealed Secrets is a letterbox: anyone can post a letter through the slot, only the owner with the key can open it."),
        N(15, "External Secrets Operator: secrets from a store, defined in Git", 7,
          "Configure External Secrets Operator with a SecretStore and ExternalSecret so Git holds references and the store holds the values.",
          ["External Secrets Operator (ESO, a CNCF project) reads secrets from external stores and writes Kubernetes Secrets; the API is external-secrets.io/v1",
           "SecretStore (one namespace) and ClusterSecretStore (all namespaces) define the provider and how to authenticate (workload identity, a service account, or a token)",
           "ExternalSecret maps keys from the store into a target Secret, with refreshInterval for rotation, templates for building files such as a config or a connection string, and dataFrom to pull many keys",
           "providers: AWS Secrets Manager and Parameter Store, Azure Key Vault, Google Secret Manager, HashiCorp Vault and OpenBao, and more; the fake and kubernetes providers are handy for testing",
           "PushSecret writes a Kubernetes Secret back to a store",
           "status and health: Argo CD shows an ExternalSecret as healthy once its condition is Ready; a wrong key path shows up as SecretSyncedError",
           "use workload identity instead of long-lived cloud keys for the store credentials"],
          "Git holding a SecretStore and an ExternalSecret; ESO in the cluster authenticating to a cloud secret store, fetching a value and writing a Secret that a pod mounts; a refresh timer.",
          analogy="An ExternalSecret is a standing order at a pharmacy: the prescription is on file, the medicine is fetched fresh each time."),
    ],
    "labs": [
        LAB("Lab: Sealed Secrets: commit an encrypted secret and let Argo CD deploy it", 3, 30,
            ["Install the Sealed Secrets controller with an Argo CD Application for its Helm chart, and install kubeseal in the Codespace.",
             "Create a Secret for podinfo-dev in dry-run mode, seal it with `kubeseal --controller-namespace sealed-secrets`, and commit only the SealedSecret.",
             "Let Argo CD sync it, check the Secret appears, and mount it into podinfo as an environment variable.",
             "Try to apply the same SealedSecret into another namespace and read the controller's error.",
             "Back up the sealing key to a file outside the repository and explain where it would really go."],
            "the repository holds only the SealedSecret, the Secret exists in the dev namespace with the right value, podinfo reads it, and the copy in another namespace was refused.",
            "Delete the local key backup file when you finish (it is a lab key). " + KEEP),
        LAB("Lab: External Secrets Operator: sync a secret from a store into the cluster", 4, 30,
            ["Install External Secrets Operator with an Argo CD Application for its Helm chart (CRDs included).",
             "Create a namespace `vault-sim` with a Secret playing the part of an external store, and a ClusterSecretStore that uses the kubernetes provider with a read-only service account.",
             "Commit an ExternalSecret in the staging namespace that maps two keys into a Secret, with a template that builds a connection string.",
             "Change the value in the store, wait for refreshInterval and see the Secret update; then break the key path and read the status in Argo CD."],
            "the ExternalSecret is Ready and Synced in Argo CD, the target Secret has the templated value, it updated after the store changed, and the broken key showed SecretSyncedError until fixed.",
            "Leave ESO installed; delete the `vault-sim` namespace when you finish the course. " + KEEP),
    ],
    "quiz": {"focus": [
        "Why base64 isn't protection",
        "Encrypt-in-Git vs reference-a-store approaches",
        "Why Argo CD shouldn't inject secrets into manifests",
        "How kubeseal and the controller work together",
        "Sealed Secrets scopes",
        "Backing up the sealing keys",
        "SecretStore vs ClusterSecretStore",
        "ExternalSecret refreshInterval and templates",
        "Choosing a secrets approach for a team",
        "Store credentials with workload identity",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Teams, access and security",
    "lessons": [
        R("gitops-argo.05", "Projects (AppProject): limiting sources, destinations and resources"),
        R("gitops-argo.16", "Multi-cluster, users and RBAC in Argo CD"),
        N(16, "Logging in: local users, SSO with Dex or OIDC, and API tokens", 6,
          "Set up how people and automation log in to Argo CD, and map their groups to RBAC roles.",
          ["the admin account is for setting up: disable it (admin.enabled: false) once SSO works",
           "local users in argocd-cm (accounts.<name>: login, apiKey) for small teams and automation accounts",
           "single sign-on: the bundled Dex connects to GitHub, GitLab, LDAP, SAML and Microsoft Entra ID; or connect an OIDC provider directly with oidc.config",
           "groups from the identity provider map to roles in argocd-rbac-cm with g, <group>, role:<name>; since 3.0, Dex users are identified by the federated_claims.user_id claim",
           "API tokens: project-scoped tokens (argocd proj role create-token) and account tokens for CI and scripts, with expiry",
           "policy.default (for example role:readonly) and scopes (which claims are used as groups)",
           "the CLI's argocd login --sso opens the browser; 3.7 adds a device-code login (beta)"],
          "a login page with an SSO button; Dex or an OIDC provider returning groups; a mapping table from groups to roles; a CI robot with a project token.",
          analogy="SSO is the office badge reader: you show the company badge you already have, and the doors you can open depend on your team."),
        N(17, "Hardening Argo CD: least privilege, impersonation, network and source integrity", 7,
          "Apply the main hardening steps to an Argo CD installation and explain why each matters.",
          ["Argo CD is a high-value target: it can change every cluster it manages, so treat its access like production admin access",
           "least privilege for people: projects per team, roles per project, no role:admin by default, and logs and exec permissions only where needed (exec is off by default)",
           "least privilege for the controller: impersonation (application.sync.impersonation.enabled) syncs as a per-destination service account set in the AppProject; since 3.5 it applies to every API operation",
           "cluster credentials: managed clusters in Secrets; use cloud workload identity (EKS, AKS, GKE) instead of long-lived tokens where possible",
           "network: keep the API server private (an internal ingress or VPN), use TLS, and the shipped NetworkPolicies; mutual TLS to the repo server is opt-in since 3.5",
           "source integrity (3.5): require signed Git commits for a project, replacing the older GnuPG signature keys",
           "keep up with security releases (only the latest three minor versions are patched) and audit changes with Kubernetes events and Git history"],
          "a fortress diagram around Argo CD: identity at the gate, projects as walls, impersonation as limited keys per room, network policies as moats, signed commits at the supply door.",
          analogy="Argo CD holds the master keys to the building, so it gets the strongest locks and the shortest list of people who can borrow them."),
        N(18, "Sync windows and change control in production", 5,
          "Use sync windows and project policies to control when and how changes reach production.",
          ["sync windows on an AppProject: allow or deny syncs on a cron schedule with a duration and a time zone, for chosen applications, namespaces or clusters",
           "deny wins over allow; manualSync: true lets an operator sync by hand during a deny window (for a hotfix)",
           "what a window blocks: automated and manual syncs (unless allowed); it doesn't stop Argo CD from detecting drift",
           "argocd proj windows list and the UI's calendar icon show the active windows; metrics for sync windows arrive in 3.7",
           "change control in Git: branch protection, required reviews and CODEOWNERS for production folders; the pull request is the change record",
           "freezes and maintenance: a deny window for a release freeze, an allow window for a weekly change slot"],
          "a weekly calendar with an allow window on Tuesday mornings and a deny window over a holiday freeze; an app trying to sync at 3 a.m. and being blocked; an operator's manual hotfix sync allowed.",
          analogy="A sync window is the loading dock's opening hours: deliveries are only accepted when the door is open, unless the manager signs for an urgent one."),
    ],
    "labs": [
        LAB("Lab: Projects and RBAC: a team that can only deploy its own apps", 3, 35,
            ["Create an AppProject `team-web` that allows only your repository, the `web-*` namespaces on the local cluster and namespaced resources, with orphaned-resource warnings on.",
             "Add local users `alice` (team-web developer) and `bob` (read-only) in argocd-cm, set their passwords, and write RBAC policies in argocd-rbac-cm.",
             "Log in as alice, sync web-dev, and try to create an app in the `default` project or targeting `kube-system`; read the errors.",
             "Log in as bob and check what he can see but not do with `argocd account can-i`.",
             "Create a project role with a token for CI and use it to sync web-dev from the CLI."],
            "alice can sync web-dev but is refused outside team-web, bob can view but `argocd account can-i sync applications 'team-web/*'` says no, and the project token synced web-dev.",
            "Keep the project and users for the next lab. " + KEEP),
        LAB("Lab: Sync windows: block production syncs outside a change slot", 5, 20,
            ["Add a deny window to the project that holds podinfo-prod covering the current hour (time zone set), and an allow window for a later slot.",
             "Try to sync podinfo-prod from the UI and CLI and read the message; check `argocd proj windows list`.",
             "Turn on manualSync for the deny window and sync by hand as an emergency fix.",
             "Remove the deny window and confirm normal syncs work."],
            "the sync was blocked while the deny window was active, `argocd proj windows list` showed it as active, the manual sync worked once manualSync was enabled, and syncs work again after removing the window.",
            "Remove the sync windows. " + KEEP),
    ],
    "quiz": {"focus": [
        "What an AppProject restricts",
        "RBAC policy lines and roles",
        "Fine-grained RBAC since 3.0",
        "Local users vs SSO",
        "Mapping identity provider groups to roles",
        "Project tokens for automation",
        "Impersonation",
        "Hardening the API server and network",
        "Sync windows: allow, deny and manualSync",
        "Change control with branch protection and CODEOWNERS",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Many clusters and Argo CD at scale",
    "lessons": [
        N(19, "Managing many clusters: hub and spoke, cluster Secrets and the Argo CD Agent", 7,
          "Choose an architecture for managing many clusters with Argo CD and register clusters declaratively.",
          ["hub and spoke: one central Argo CD manages many clusters; simple to operate and gives one view, but it needs network access to every API server and is a single point of failure",
           "one Argo CD per cluster: independent and isolated, but many installations to run and no single view",
           "registering a cluster: argocd cluster add creates a service account on the target and a cluster Secret (argocd.argoproj.io/secret-type: cluster) in the argocd namespace; declare those Secrets in Git (encrypted) instead",
           "cluster labels on the Secret drive the ApplicationSet cluster generator (env=prod, region=eu)",
           "the Argo CD Agent (Argo Labs, pre-1.0 in December 2026): a principal on the control plane and an agent in each workload cluster that connects out, in managed or autonomous mode, so the hub needs no inbound access to the clusters",
           "in-cluster vs external clusters, and cluster.inClusterEnabled to turn the local cluster off for a pure management cluster"],
          "a hub cluster with arrows out to three spokes; beside it, three clusters each with its own Argo CD; then the Agent pattern with arrows going from the spokes to the hub.",
          analogy="Hub and spoke is a head office running every branch by phone; the Agent model is branch managers who call head office for instructions."),
        N(20, "Argo CD at scale: high availability, sharding and performance", 7,
          "Size and tune an Argo CD installation for many applications and clusters.",
          ["the HA manifests: several API server and repo server replicas, Redis HA with Sentinel, and an application controller StatefulSet",
           "controller sharding: split clusters across application controller replicas; algorithms legacy, round-robin and consistent-hashing; set the replica count with ARGOCD_CONTROLLER_REPLICAS",
           "processors: --status-processors and --operation-processors, roughly 10 and 5 per 1000 applications as a starting point",
           "the repo server: more replicas, --parallelismlimit for heavy Helm or Kustomize renders, the manifest cache, and monorepo tips (manifest-generate-paths annotation, webhooks)",
           "watching fewer things: resource exclusions (default since 3.0 for noisy kinds), ignoreResourceUpdates, and the reconciliation timeout with jitter",
           "memory: the controller caches every watched resource; 3.6 cut memory use noticeably; give it limits based on measurements",
           "measure before tuning: work queue depth, reconcile duration and repo-server request times from the metrics"],
          "a scaling dashboard: application count growing; controller shards splitting clusters; repo server replicas with a cache; arrows to the knobs: processors, parallelism, exclusions.",
          analogy="Scaling Argo CD is staffing a busy restaurant: more waiters (shards) for more tables, more cooks (repo servers) for more orders, and a menu that leaves out what nobody orders."),
    ],
    "labs": [
        LAB("Lab: Add a second kind cluster and deploy to both with the cluster generator", 1, 35,
            ["Create a second kind cluster `edge` on the Codespace's kind network, and make its API server reachable from the first cluster with the internal kubeconfig (`kind get kubeconfig --internal`).",
             "Register it with `argocd cluster add` (using the internal address), then look at the cluster Secret it created and add labels env=edge and region=lab.",
             "Write an ApplicationSet with the cluster generator that deploys podinfo to every cluster labelled with an env, and see one app per cluster.",
             "Check each cluster with `kubectl --context`, then remove the label from `edge` and see its app removed according to the ApplicationSet's policy."],
            "`argocd cluster list` shows both clusters as Successful, the ApplicationSet generated one podinfo app per labelled cluster, pods run in both clusters, and removing the label removed the edge app.",
            "Delete the ApplicationSet, run `argocd cluster rm` for edge and `kind delete cluster --name edge`. " + KEEP,
            ui="10%"),
    ],
    "quiz": {"focus": [
        "Hub and spoke vs one Argo CD per cluster",
        "What a cluster Secret holds",
        "Cluster labels and the cluster generator",
        "What the Argo CD Agent changes about network direction",
        "Managed vs autonomous agents",
        "The HA install",
        "Controller sharding",
        "Status and operation processors",
        "Repo server tuning",
        "Resource exclusions and ignoreResourceUpdates",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Progressive delivery with Argo Rollouts",
    "lessons": [
        R("gitops-argo.17", "Progressive delivery: why a rolling update isn't enough"),
        R("gitops-argo.18", "Argo Rollouts architecture: the Rollout resource, controller, plugin and dashboard"),
        R("gitops-argo.19", "Canary strategy: steps, setWeight, pause and traffic routing"),
        R("gitops-argo.20", "Blue-green strategy: active and preview services, promotion and scale-down"),
        R("gitops-argo.21", "AnalysisTemplate, ClusterAnalysisTemplate and AnalysisRun"),
        N(21, "Argo CD and Argo Rollouts together: health, resource actions and promotion", 6,
          "Run Argo Rollouts through Argo CD and operate a release (promote, abort, retry) from the Argo CD UI or CLI.",
          ["install Argo Rollouts (1.11 in December 2026) with an Argo CD Application; Argo CD knows the Rollout health check: Progressing while a canary or blue-green update runs, Suspended at a pause, Degraded when aborted",
           "the Git change that starts a release is still an image tag change in the Rollout's manifest; Argo CD syncs, Rollouts runs the steps",
           "resource actions in the Argo CD UI and argocd app actions run: resume, promote-full, abort, retry and restart on a Rollout",
           "the Argo Rollouts UI extension shows the rollout steps inside the Argo CD UI",
           "an abort leaves Git and the cluster disagreeing (Degraded): fix forward by reverting the tag in Git",
           "self-heal and Rollouts: Argo CD must not fight the Rollouts controller over replicas or traffic weights; ignoreDifferences for managed fields where needed"],
          "Git commit of a new tag; Argo CD syncing the Rollout; the Rollouts controller moving through 20%, pause, 50%, 100%; the Argo CD UI showing the Rollout Suspended with a Resume action button.",
          analogy="Argo CD delivers the new plan to the site; Argo Rollouts is the foreman who builds it one floor at a time and stops if a wall cracks."),
    ],
    "labs": [
        LAB("Lab: A canary Rollout delivered by Argo CD", 3, 35,
            ["Install Argo Rollouts with an Argo CD Application for its pinned manifest, and the `kubectl argo rollouts` plugin in the Codespace.",
             "Replace the web Deployment with a Rollout (the guide's manifest) using the argoproj/rollouts-demo image and canary steps 20%, pause, 50%, pause 30s, 100%.",
             "Change the image tag from blue to yellow in Git and sync; watch with `kubectl argo rollouts get rollout --watch` and in the Argo CD UI (Suspended at the pause).",
             "Resume from the Argo CD UI's resource actions, then start another release and abort it; see the app go Degraded and fix it by reverting the tag in Git."],
            "the first release reached 100% yellow after you resumed it from Argo CD, the aborted release scaled back to the stable version, and after the revert commit the app is Synced and Healthy.",
            "Keep Argo Rollouts installed for the next lab. " + KEEP),
        LAB("Lab: Blue-green with an AnalysisTemplate that blocks a bad release", 5, 35,
            ["Convert the rollout to blue-green with an active and a preview Service and autoPromotionEnabled false.",
             "Add an AnalysisTemplate that uses the job provider to curl the preview Service's health endpoint three times, as a prePromotionAnalysis.",
             "Release a good version (green) and watch the analysis pass and promotion switch the active Service.",
             "Release a bad version (the rollouts-demo bad tag makes errors) and see the analysis fail and the rollout abort, with users still on the good version."],
            "an AnalysisRun Successful for the good release with the active Service switched, and an AnalysisRun Failed for the bad one with the rollout aborted and the active Service unchanged.",
            "Remove the analysis from the rollout or keep it; both are fine for the next labs. " + KEEP),
    ],
    "quiz": {"focus": [
        "Why rolling updates aren't enough",
        "What the Rollout resource replaces",
        "Canary steps and setWeight",
        "Blue-green services and promotion",
        "AnalysisTemplate vs AnalysisRun",
        "Background analysis vs prePromotionAnalysis",
        "The Rollout health states Argo CD shows",
        "Resource actions on a Rollout",
        "What to do in Git after an abort",
        "Avoiding conflicts between self-heal and the Rollouts controller",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Operating Argo CD: notifications, monitoring and troubleshooting",
    "lessons": [
        N(22, "Argo CD notifications: triggers, templates and services", 6,
          "Configure Argo CD notifications to tell people and systems about syncs, failures and health changes.",
          ["the notifications controller ships with Argo CD and reads argocd-notifications-cm and argocd-notifications-secret",
           "services: Slack, Microsoft Teams, email, GitHub commit statuses, webhooks, PagerDuty, Opsgenie, Grafana annotations and more",
           "triggers: conditions on the Application such as on-sync-succeeded, on-sync-failed, on-health-degraded and on-deployed (the catalog), with oncePer to avoid repeats",
           "templates: the message per service with Go templates over the Application (app name, revision, sync status, a link to the UI)",
           "subscriptions: annotations on an Application or project (notifications.argoproj.io/subscribe.on-sync-failed.slack: channel), or default subscriptions in the ConfigMap",
           "argocd admin notifications trigger get and template notify to test without a real event",
           "notifications are part of the GitOps record: commit statuses on GitHub show which commit is running where"],
          "an Application changing to Degraded; the controller matching a trigger, rendering a template and sending to Slack, a webhook and a GitHub commit status at once.",
          analogy="Triggers are the smoke detectors, templates the message on the alarm panel, services the phone numbers it calls."),
        N(23, "Monitoring Argo CD: metrics, dashboards and alerts", 6,
          "Scrape Argo CD's Prometheus metrics, build a dashboard and write alerts that catch real problems.",
          ["each component exposes Prometheus metrics: application controller (port 8082), API server (8083), repo server (8084), ApplicationSet controller and notifications controller",
           "key metrics: argocd_app_info (labels for sync_status and health_status since 3.0 removed the separate metrics), argocd_app_sync_total, argocd_app_reconcile, argocd_kubectl_exec_pending, argocd_git_request_total and argocd_repo_pending_request_total",
           "ServiceMonitors when you run the Prometheus Operator (kube-prometheus-stack); the Argo CD project publishes a Grafana dashboard",
           "alerts that matter: an application OutOfSync or Degraded for more than N minutes, failed syncs, Git fetch errors, a growing work queue",
           "OpenTelemetry tracing for the API server and repo server (OTLP settings changed in 3.6)",
           "Argo CD's own UI and argocd app list are not monitoring: alerts must reach people"],
          "a Prometheus scraping four Argo CD components; a Grafana dashboard with apps by health, sync rate and reconcile time; an alert rule firing for an app Degraded for 15 minutes.",
          analogy="Metrics are Argo CD's vital signs; an alert is the nurse who pages you when they leave the normal range."),
        N(24, "Custom health checks and resource actions with Lua", 6,
          "Write a custom health check and a resource action in Lua for a resource Argo CD doesn't understand.",
          ["Argo CD has built-in health checks for core kinds and many CRDs (more in every release), but an unknown custom resource is Healthy as soon as it exists",
           "a custom health check is a Lua script in argocd-cm under resource.customizations.health.<group>_<kind> that returns a status (Healthy, Progressing, Degraded, Suspended, Missing, Unknown) and a message",
           "read the resource's status conditions or fields in Lua; return Progressing while waiting so sync waves wait correctly",
           "resource actions: Lua under resource.customizations.actions that changes a resource (restart, scale, suspend) from the UI or argocd app actions run; parameters for actions since 3.1",
           "ignoring a noisy resource in health: argocd.argoproj.io/ignore-healthcheck on CronJobs (3.2) and resource exclusions",
           "testing: argocd admin settings resource-overrides health and run-action against a saved resource YAML"],
          "a custom resource stuck at 'created' showing Healthy too early; a Lua snippet reading status.conditions; the same resource now showing Progressing then Healthy; a Restart action button.",
          analogy="A custom health check is teaching the receptionist what 'ready' looks like for a visitor who speaks a new language."),
        N(25, "Troubleshooting Argo CD: OutOfSync loops, failed syncs and stuck deletions", 7,
          "Diagnose the most common Argo CD problems from their symptoms and fix them.",
          ["first look: the app's conditions, the sync operation result, resource events, and the logs of the application controller and repo server",
           "ComparisonError: the repo server can't render (bad YAML, a missing chart, wrong credentials, a Kustomize error); reproduce with helm template or kubectl kustomize, or argocd app manifests",
           "always OutOfSync after a successful sync: a field a controller or webhook changes (defaults, mutating webhooks, replicas set by an HPA): fix the manifest, use ServerSideApply/Server-Side Diff, or ignoreDifferences",
           "sync fails: invalid manifests, a missing CRD or namespace (use waves, CreateNamespace or SkipDryRunOnMissingResource), RBAC refusals, or a hook that failed",
           "stuck Progressing: a Deployment that never becomes ready (image pull, probes, quotas); fix the workload, not Argo CD",
           "stuck deleting: finalizers on the app or its resources; find which resource is blocking before removing a finalizer",
           "Unknown health or cluster connection errors: check the cluster Secret and network; hard refresh (argocd app get --hard-refresh) clears a stale cache"],
          "a symptom-to-cause table: ComparisonError, OutOfSync loop, SyncFailed, stuck Progressing, stuck deleting, Unknown; each with the first command to run.",
          analogy="Troubleshooting is a doctor's triage: read the chart (conditions), take the pulse (events), then order the right test (logs)."),
        N(26, "Upgrading, backing up and recovering Argo CD", 6,
          "Upgrade Argo CD safely and back up and restore its configuration.",
          ["what to back up: Applications, ApplicationSets, AppProjects, argocd-cm, argocd-rbac-cm and other settings, repository and cluster Secrets; most of it should already be in Git",
           "argocd admin export writes everything to one YAML file and argocd admin import restores it into a fresh installation; store the export encrypted",
           "the GitOps answer to disaster recovery: a new cluster, the bootstrap command and the root app; secrets and the sealing keys need their own backups",
           "upgrades: read every upgrading page between versions, upgrade one minor version at a time, use server-side apply, test in a staging Argo CD first, and watch for apps that change status after the upgrade",
           "Helm chart upgrades: the community argo-cd chart has its own version numbers; read its changelog too",
           "rolling back an upgrade: reapply the previous version's manifests; settings changed by a newer version may need restoring from the export"],
          "a checklist: export, read the upgrade notes, upgrade staging, watch metrics, upgrade production; then a burnt cluster and a new one rebuilt by bootstrap plus import.",
          analogy="Backing up Argo CD is keeping a spare set of house keys with someone you trust; the house plans are already in Git."),
    ],
    "labs": [
        LAB("Lab: Notifications: tell a webhook when a sync succeeds or fails", 1, 25,
            ["Run a small request-catcher (an HTTP echo server the guide gives) in the cluster.",
             "Configure a webhook service, a template with the app name, revision and sync status, and the on-sync-succeeded, on-sync-failed and on-health-degraded triggers from the catalog.",
             "Subscribe podinfo-dev with an annotation, test with `argocd admin notifications template notify`, then sync a good change and a broken one.",
             "Read the echo server's log to see each notification."],
            "the echo server's log shows a succeeded notification for the good sync and a failed or degraded one for the broken change, each with the app name and revision.",
            "Fix the broken change in Git; keep the notifications set up. " + KEEP),
        LAB("Lab: Custom health checks: teach Argo CD when a resource is ready", 3, 25,
            ["Install the guide's small CRD `Backup` (with a status.phase field) and create an instance through an app; see it reported Healthy straight away.",
             "Write a Lua health check in argocd-cm that maps phase Pending and Running to Progressing, Completed to Healthy and Failed to Degraded.",
             "Test it with `argocd admin settings resource-overrides health`, then patch the status by hand and watch the app's health follow.",
             "Add a resource action `retry` that sets phase back to Pending, and run it with `argocd app actions run`."],
            "the Backup shows Progressing while its phase is Running, Healthy when Completed and Degraded when Failed, and the retry action set the phase back to Pending.",
            "Delete the Backup app and CRD. " + KEEP),
        LAB("Lab: Troubleshooting: fix four broken applications", 4, 35,
            ["Apply the guide's `troubleshoot` app of apps, which creates four broken applications.",
             "For each, read the conditions, events and logs and write down the symptom: a ComparisonError, an endless OutOfSync, a SyncFailed on a missing namespace, and an app stuck Progressing.",
             "Fix each one in Git (or with the right sync option or ignoreDifferences) without deleting it.",
             "Delete the troubleshoot root app and deal with one child stuck in deletion by finding the resource that blocks it."],
            "all four applications end Synced and Healthy after Git fixes, your notes name each root cause, and the root app and its children are fully deleted.",
            "Everything from this lab is deleted in the last step. " + KEEP),
        LAB("Lab: Back up Argo CD, delete it and restore it", 5, 30,
            ["Export Argo CD with `argocd admin export -n argocd > backup.yaml` and look at what it contains.",
             "Delete the `argocd` namespace (the apps' workloads keep running), then reinstall the same Argo CD version.",
             "Restore with `argocd admin import -n argocd - < backup.yaml` and watch the applications reappear and report Synced without restarting pods.",
             "Write a short upgrade plan from 3.6 to 3.7 for your lab from the upgrading notes."],
            "after the reinstall and import, `argocd app list` shows every application Synced and Healthy, the pods' ages show no restarts, and your plan lists the 3.6 to 3.7 notes to check.",
            "Delete `backup.yaml` (it holds secrets). " + KEEP),
    ],
    "quiz": {"focus": [
        "Notifications: triggers, templates, services and subscriptions",
        "Testing a notification without a real event",
        "Key Argo CD metrics",
        "Alerts that matter",
        "When a custom health check is needed",
        "What a Lua health check returns",
        "Diagnosing a ComparisonError",
        "An endless OutOfSync loop",
        "A stuck deletion",
        "argocd admin export and import",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Capstone and next steps",
    "lessons": [
        L("Capstone: a GitOps platform for three environments", 6,
          "Plan and build a complete GitOps setup for an app across three environments, using every part of the course.",
          ["the brief: one Git repository bootstraps a fresh cluster with Argo CD managing itself, platform add-ons and an app in dev, staging and prod",
           "structure: clusters/, apps/<app>/base and overlays, argocd/ projects and ApplicationSets; folders per environment",
           "delivery: CI builds and tags the image, dev updates automatically, staging and prod are promoted by pull request; prod has manual sync or a change window",
           "safety: a team project with RBAC, Sealed Secrets or External Secrets for credentials, canary releases with analysis in prod",
           "operations: notifications on failures, a health check for any custom resource, an export of Argo CD's settings",
           "the acceptance test: delete the cluster, run the bootstrap, and everything comes back from Git"],
          "the whole platform on one page: repository tree, root app, ApplicationSet, three environments, CI, Rollouts and notifications; then a cluster deleted and rebuilt from Git.",
          analogy="The capstone is the dress rehearsal: every part you practised, on stage together."),
        L("Production checklist and where to go next", 5,
          "Check a GitOps setup against a production checklist and choose the next step, including the CAPA certification.",
          ["Argo CD on a supported minor version, installed and upgraded from Git, with an export backup",
           "SSO, admin disabled, projects per team and least-privilege RBAC; impersonation where several teams share clusters",
           "no plain secrets in Git; sealing keys or store credentials backed up",
           "folders per environment, promotion by pull request, immutable image tags, automated sync with self-heal where appropriate",
           "progressive delivery with analysis for important services; notifications and alerts that reach people",
           "next steps: the Certified Argo Project Associate (CAPA) exam covers Argo CD, Argo Workflows, Argo Rollouts and Argo Events; Flux, Kargo and platform engineering are good follow-ups"],
          "a checklist with ticks; a road ahead to the CAPA badge, Argo Workflows and Events, and platform engineering.",
          analogy="A pre-flight checklist: short, a little boring, and the reason the flight lands safely."),
    ],
    "labs": [
        LAB("Lab: Capstone: rebuild the whole platform from Git", 1, 60,
            ["Tidy your repository into the capstone layout and write `bootstrap.sh`, which installs Argo CD and applies the root application.",
             "Make sure Argo CD itself, Sealed Secrets (or ESO), Argo Rollouts, the projects, the ApplicationSet for podinfo and the web app are all children of the root app.",
             "Export Argo CD and back up the sealing key, then delete the kind cluster completely.",
             "Create a new cluster, restore the sealing key, run `bootstrap.sh`, and time how long it takes until every app is Synced and Healthy.",
             "Promote a release through dev, staging and prod by pull request on the rebuilt cluster."],
            "the rebuilt cluster runs every application Synced and Healthy from Git alone (plus the restored key), sealed secrets decrypted, and a promotion went through all three environments.",
            "Delete the kind cluster and the key backup; delete the Codespace when you've finished the course (your repository stays).",
            ui="15%"),
    ],
    "quiz": {"focus": [
        "Choosing a repository layout for a platform",
        "Bootstrapping a cluster from Git",
        "What a rebuild from Git needs besides Git",
        "Promotion and sync policy per environment",
        "Secrets choice for a platform",
        "RBAC for teams",
        "Progressive delivery for production",
        "Alerting and notifications",
        "Production checklist items",
        "Where the CAPA certification fits",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "GitOps with Argo CD",
    "subtitle": "Deploy and run Kubernetes apps the GitOps way with Argo CD 3.6, from your first sync to ApplicationSets, secrets, multi-cluster, progressive delivery and day-2 operations, with hands-on labs",
    "level": "intermediate",
    "project": ("The learner's own public GitHub repository gitops-lab, opened in a GitHub Codespace with a kind cluster: "
                "podinfo and a small web app deployed by Argo CD to dev, staging and prod with Kustomize overlays and a "
                "Helm chart, promoted by pull request, built by GitHub Actions and updated by Image Updater, managed by an "
                "app of apps and ApplicationSets, with Sealed Secrets and External Secrets, team RBAC and sync windows, a "
                "second cluster, canary and blue-green releases with Argo Rollouts, notifications, custom health checks, "
                "backups, and a full rebuild of the cluster from Git."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>GitOps is how a growing number of teams run Kubernetes: the desired state of every cluster lives in Git, "
            "and an agent inside the cluster keeps it that way. <strong>GitOps with Argo CD</strong> teaches you to do it "
            "with Argo CD, the most widely used GitOps tool, on the current Argo CD 3.6 (December 2026): the Application "
            "resource, sync policies, waves and hooks, Helm, Kustomize and OCI sources, repository layouts and promotion "
            "by pull request, CI and Argo CD Image Updater, app of apps and ApplicationSets, Sealed Secrets and External "
            "Secrets Operator, projects, SSO and RBAC, many clusters, progressive delivery with Argo Rollouts, and day-2 "
            "operations: notifications, monitoring, custom health checks, troubleshooting, upgrades and backups.</p>"
            "<p>Each section has short video lessons, a 10-question quiz with explained answers and guided labs. The labs "
            "run in a GitHub Codespace with a kind Kubernetes cluster and your own Git repository, so you practise every "
            "step for free, with no cloud account and no card, and finish by rebuilding a whole cluster from Git.</p>"
        ),
        "highlights": [
            "Current Argo CD 3.6: what changed since 2.x, and how to upgrade safely",
            "24 hands-on labs in a GitHub Codespace with a kind cluster: no cloud account or card",
            "Real promotion: dev, staging and production by pull request, CI with GitHub Actions and Image Updater",
            "Scale out with app of apps, ApplicationSets and a second cluster",
            "Secrets done right with Sealed Secrets and External Secrets Operator, plus projects, SSO, RBAC and sync windows",
            "Canary and blue-green releases with Argo Rollouts, and day-2 skills: alerts, health checks, troubleshooting and backups",
        ],
        "who_this_is_for": [
            "DevOps, platform and cloud engineers who deploy to Kubernetes and want a reliable, auditable way to do it",
            "Developers who want their merges to reach the cluster safely without kubectl access",
            "Anyone preparing for the Certified Argo Project Associate (CAPA) who wants deep hands-on Argo CD practice",
        ],
        "prerequisites": [
            "Basic Kubernetes: pods, Deployments, Services, namespaces and kubectl apply",
            "Basic Git and GitHub: commit, push, branches and pull requests",
            "A free GitHub account; the labs run in a GitHub Codespace within the free monthly allowance",
        ],
        "learning_outcomes": [
            "Explain GitOps and how Argo CD's components reconcile a cluster with Git",
            "Install Argo CD and deploy applications declaratively with the right sync policies, options, waves and hooks",
            "Deploy Helm charts, Kustomize overlays, OCI artifacts and multi-source applications",
            "Structure GitOps repositories and promote releases between environments by pull request",
            "Connect CI and Argo CD Image Updater without giving pipelines cluster access",
            "Manage many applications and clusters with app of apps, ApplicationSets and cluster Secrets",
            "Handle secrets safely and secure Argo CD with projects, SSO, RBAC and sync windows",
            "Ship canary and blue-green releases with Argo Rollouts, and operate, monitor, troubleshoot and back up Argo CD",
        ],
        "seo_title": "GitOps with Argo CD Course: Hands-On Labs (Argo CD 3.6)",
        "seo_description": "Learn GitOps with Argo CD 3.6: sync, Helm and Kustomize, promotion, ApplicationSets, secrets, RBAC, multi-cluster and Argo Rollouts, with 24 hands-on labs.",
        "tools": ["Argo CD", "Argo Rollouts", "Kubernetes", "kind", "Helm", "Kustomize", "GitHub Actions", "GitHub Codespaces", "Git", "Sealed Secrets", "External Secrets Operator", "Prometheus"],
    },
    "sections": S,
    "notes": [
        "Intermediate practitioner course, vendor-neutral. Explain each term the first time it appears. Name clouds and tools as examples, never as endorsements. Don't invent version numbers, dates, prices or limits beyond the facts below.",
        "Facts checked on 25 Dec 2026 (github.com/argoproj/argo-cd releases, argo-cd.readthedocs.io upgrading pages 2.14-3.0 to 3.5-3.6): Argo CD v3.6.7 is the latest stable (15 Dec 2026); 3.5.13 and 3.4.19 are the other patched minors; v3.7.0-rc1 came out 16 Dec 2026 (device-code login beta, Helm provenance verification, Helm values files from OCI, sync window metrics, app events command). A minor release about every three months; the latest three minors get patches. 3.0: annotation tracking default, fine-grained RBAC for update/delete, logs RBAC always enforced, repositories only as Secrets, default resource exclusions and ignoreResourceUpdates, argocd_app_sync_status/health_status/created_time metrics removed (use argocd_app_info labels), Dex subject from federated_claims.user_id. 3.1: OCI sources, actions v2 endpoint with parameters, Helm 3.18. 3.2: hydrator paths must be non-root, CronJob health counts. 3.3: ApplicationSet CRD needs server-side apply to install or upgrade, PreDelete hooks, hydrator git notes. 3.4: cluster version v1.x.y, Missing health only when all resources are missing. 3.5: Helm 4.2 bundled, Source Integrity replaces GnuPG signature keys, impersonation for all API operations, opt-in repo-server mTLS. 3.6: Server-Side Diff for ServerSideApply apps, OTLP changes, separate rollback permission (server.rbac.rollback.enforce.enable), ApplicationSet progressive-sync metrics, lower controller memory. Argo Rollouts v1.11.0 (9 Dec 2026). Argo CD Image Updater v1.5.1 (24 Nov 2026), CRD-based ImageUpdater since 1.0. Argo CD Agent (argoproj-labs) is pre-1.0. Kubernetes v1.38 is current; kind runs the clusters.",
        "Labs: the learner's own public repository `gitops-lab` (no real secrets ever), opened in a GitHub Codespace (4 cores) from a dev container with Docker-in-Docker, kubectl, Helm, kind and the argocd CLI pinned. One kind cluster `gitops-lab`; a script recreates it after a Codespace restart. Argo CD 3.6 from the pinned install manifest with kubectl apply --server-side --force-conflicts. Sample apps: podinfo (ghcr.io/stefanprodan/podinfo, chart oci://ghcr.io/stefanprodan/charts/podinfo), a tiny web image the learner builds to GHCR with GitHub Actions, argoproj/rollouts-demo for Rollouts. Use only commands and fields that exist in these versions; every lab command is run in the session against Argo CD 3.6.7 before it is written down.",
        "Shared lessons: gitops-argo.01-.21 (from CAPA), cloudnative.07 and k8s-security.26 are reused as written and keep their videos. The new gitops.01-.26 lessons are library lessons (registry generator/inputs/gitops-shared.md): write them course-neutral (no course name, no 'in this course', no 'in the lab'; 'next' only by topic). Three lessons are course-only: the start-here lesson, the capstone and the production checklist.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
