# Sharing actions and workflows across an enterprise

Forty teams each copy the same build workflow into their repositories. A year later there are forty slightly different versions, and a security fix has to be made forty times. The answer is to keep shared actions and reusable workflows in one place, share them on purpose, and let teams call a version you control. This page shows how to do that on GitHub Enterprise Cloud and GitHub Enterprise Server.

## A central repository

Create one repository that the platform team owns, for example `my-org/platform-actions`. It holds:

- **Custom actions**, each in its own folder with an `action.yml`.
- **Reusable workflows** in `.github/workflows/`, each triggered by `on: workflow_call`.
- A README that lists what is available and how to call it.
- **Releases and tags**, so callers can choose a known version.

Protect it like production code: a ruleset on `main` and on tags, code owner review, and a short change log for every release.

## The Access setting

A public repository can be used by any workflow. Most enterprises keep shared components in an **internal** or **private** repository instead. Those are not usable from other repositories until you say so in the central repository's **Settings > Actions > General > Access**:

| Option | Who can use the actions and reusable workflows |
|---|---|
| Not accessible | Only workflows in this repository |
| Accessible from repositories in the organization | Workflows in other repositories of the same organization |
| Accessible from repositories in the enterprise | Workflows in repositories of every organization in the enterprise |

Visibility still matters:

- An **internal** repository can be used by internal and private repositories.
- A **private** repository can be used only by other private repositories.
- The enterprise option needs an enterprise account. Internal repositories exist only in enterprises.

This setting grants workflow use only. It does not give people read access to the repository's code. Your allowed-actions policy must also permit the pattern, for example `my-org/*`.

## Workflow templates for a good start

Reusable workflows are called; templates are copied. A **workflow template** lives in the `workflow-templates/` folder of the organization's `.github` repository, with a `.properties.json` metadata file next to it. When someone opens the **Actions** tab and chooses **New workflow**, the organization's templates appear first. A good template is short: it calls the central reusable workflow, so the copied file stays small and the real logic stays central.

## Versioning shared components

Callers choose a ref after `@`. Each choice trades safety against convenience:

| Ref | Example | Behaviour |
|---|---|---|
| Full tag | `@v1.4.0` | Stays on one release, but a tag can be moved |
| Major tag | `@v1` | Gets compatible fixes when you move `v1` forward |
| Full commit SHA | `@<40-character SHA>` | Never changes; the safest choice |
| Branch | `@main` | Changes on every merge; avoid for production |

A common pattern is to publish `v1.4.0`, then move the `v1` tag to it. Teams that need strict control pin the full SHA. If your policy requires actions to be pinned to a full-length SHA, actions must use one, while reusable workflows can still use tags.

## GitHub Enterprise Server

A GHES instance cannot reach github.com actions on its own. There are two ways in:

- **GitHub Connect**: an enterprise owner turns on automatic access to github.com actions. Workflows then download public actions from github.com when they run. The instance needs outbound internet access.
- **The `actions-sync` tool**: copies chosen actions from github.com into organizations on the instance. Use it when the instance has no internet access or when you want only reviewed actions inside.

Actions that ship with GHES (such as `actions/checkout`) are already bundled in the instance.

## Making a shared check mandatory

Sharing a workflow does not force anyone to call it. To make a check mandatory, use an organization or enterprise **ruleset** with the rule **Require workflows to pass before merging**, pointing to the workflow in the central repository. The workflow must trigger on `pull_request`, `pull_request_target` or `merge_group`, and its repository must allow access as described above. Start in Evaluate mode, check the results, then make it Active.

## Worked example

1. The platform team keeps `my-org/platform-actions` as an internal repository and sets **Access** to "Accessible from repositories in the enterprise".
2. It releases `v2.1.0` of `.github/workflows/build.yml` and moves the `v2` tag.
3. A service team calls it:

```yaml
jobs:
  build:
    uses: my-org/platform-actions/.github/workflows/build.yml@v2
    with:
      node-version: "20"
```

4. A template in `my-org/.github/workflow-templates/` contains the same call, so new repositories start with it.
5. An organization ruleset requires a security scan workflow from the same repository on every default branch.

## Try it

1. In an organization you own, create a private repository `shared-workflows` with a reusable workflow file.
2. Open its **Settings > Actions > General** and find the **Access** section. Note the options your plan shows.
3. Choose the organization option and save.
4. In another private repository, call the workflow with `uses: <org>/shared-workflows/.github/workflows/<file>.yml@main` and run it.
5. Clean up: delete both test repositories if you do not need them.

## Exam tips

- Internal and private components are shared through the repository's **Actions > Access** setting, not by giving people read access.
- A private repository's components can be used only by private repositories; internal ones by internal and private repositories.
- Templates go in `workflow-templates/` in the organization's `.github` repository.
- GHES reaches github.com actions with GitHub Connect, or with `actions-sync` when it is offline.
- A full commit SHA is the only ref that cannot change.

## Key terms

- **Central repository**: one repository that holds shared actions and reusable workflows.
- **Access setting**: the repository setting that lets other repositories' workflows use its components.
- **Workflow template**: a starter workflow offered to every repository in an organization.
- **Major version tag**: a tag such as `v1` that is moved to the newest compatible release.
- **`actions-sync`**: a tool that copies actions from github.com to a GitHub Enterprise Server instance.
