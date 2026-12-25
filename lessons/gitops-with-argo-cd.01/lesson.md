# Start here: what GitOps with Argo CD changes, and how you will learn it

It is Friday evening and a release has gone wrong. Someone ran `kubectl apply` from a laptop last week, a pipeline deployed something else on Tuesday, and now nobody is sure what is really running in production or how to get back to the last good state. The cluster has drifted away from anything written down. GitOps exists to make that evening impossible.

## The problem

Without GitOps, Kubernetes deployments usually look like one of these:

- **By hand:** engineers run `kubectl apply` or `helm upgrade` from their machines. Changes are quick but unrecorded, and two people can overwrite each other.
- **Pushed by a pipeline:** a CI/CD pipeline holds cluster credentials and runs the deployment. It is repeatable, but every pipeline is a powerful key to the cluster, and nothing notices when someone changes the cluster afterwards.

In both cases the cluster can **drift**: what runs is no longer what anyone wrote down.

## GitOps in one sentence

> The desired state of every cluster lives in Git, and an agent inside the cluster keeps making the cluster match it.

You change the cluster by changing Git, usually through a pull request. The agent notices the commit, applies it, and keeps checking. If someone changes the cluster by hand, the agent reports the drift and can put it back. Git history becomes the record of every deployment, and rolling back is reverting a commit.

## Why Argo CD

**Argo CD** is the most widely used GitOps tool for Kubernetes and a graduated project of the Cloud Native Computing Foundation (CNCF). It runs inside the cluster, watches Git repositories, shows every application's sync and health status in a web UI and a CLI, and applies changes from plain YAML, Helm charts, Kustomize overlays and more.

The version taught is **Argo CD 3.6**, the current release in December 2026, with 3.7 in release candidate. Where something changed in the 3.x releases, the lessons say so.

## The path

| Stage | What you learn |
|---|---|
| Foundations | GitOps principles, Argo CD and Flux compared, the lab |
| Argo CD fundamentals | architecture, installing, the Application resource, sync and health, what changed in 3.x |
| Syncing | automated sync, prune and self-heal, sync options, waves and hooks, diffing, tracking and deletion |
| Packaging | Helm, Kustomize, multiple sources and OCI, Config Management Plugins |
| Repositories and promotion | repository layouts, promotion by pull request, CI, Argo CD Image Updater, the Source Hydrator |
| Many applications | app of apps, ApplicationSets, bootstrapping a cluster |
| Secrets | Sealed Secrets and External Secrets Operator |
| Teams and security | projects, SSO and RBAC, hardening, sync windows |
| Many clusters | hub and spoke, the Argo CD Agent, scaling Argo CD |
| Progressive delivery | Argo Rollouts canary and blue-green with analysis |
| Operations | notifications, monitoring, health checks, troubleshooting, upgrades and backups |
| Capstone | rebuild a whole cluster from Git |

## The labs

Every lab runs in a **GitHub Codespace** on your own **public** GitHub repository called `gitops-lab`. Inside the Codespace a **kind** cluster (Kubernetes in Docker) runs Argo CD and the sample apps. You need no cloud account and no card; a Codespace fits in GitHub's free monthly allowance if you stop it when you take a break.

The project grows lab by lab: a small web app called **podinfo** deployed to dev, staging and production, promoted by pull request, built by GitHub Actions, with encrypted secrets, team permissions, canary releases and alerts. At the end you delete the cluster and rebuild everything from Git.

Because the repository is public, it must never hold a real password, token or key. The secrets labs show how to keep secrets out of Git safely.

## What you need first

- **Kubernetes basics:** pods, Deployments, Services, namespaces and `kubectl apply`.
- **Git basics:** commit, push, branches and pull requests on GitHub.
- A free GitHub account.

## How to study

1. Watch the lesson, then read its notes; the notes have the commands and YAML.
2. Do the lab for the section. Type the commands rather than pasting all of them, and read the output.
3. Break things on purpose: change the cluster by hand, push a bad tag, and watch Argo CD react.
4. Take the section quiz. Each answer has an explanation.

## Try it

1. Create a free GitHub account if you don't have one.
2. Open any repository on GitHub and look for the **Code > Codespaces** tab, so you know where Codespaces start.
3. Clean up: nothing was created that needs deleting.

## Common mistakes

- Treating Argo CD as a deployment button. Its value comes from Git being the only way changes reach the cluster.
- Skipping the labs. GitOps clicks when you watch the agent undo a manual change.
- Putting real secrets in a public repository "just for the lab".

## Key terms

- **GitOps:** running systems from a desired state kept in Git and applied by an agent that keeps reconciling.
- **Drift:** a difference between what runs in the cluster and what Git says.
- **Argo CD:** a GitOps tool for Kubernetes that runs in the cluster and syncs applications from Git.
- **kind:** a tool that runs a Kubernetes cluster inside Docker containers.
- **Codespace:** a cloud development environment from GitHub with an editor and terminal in the browser.
