# Enterprise and organization Actions settings: permissions, retention and fork pull requests

A new repository is created in your organization, and its first workflow runs within minutes. Which token permissions did that workflow get? How long will its logs be kept? And what happens when a stranger opens a pull request from a fork? Nobody in the team answered those questions, so the answers came from the Actions settings that an administrator owns. This page walks through those settings and the safe choices for each.

## Where the settings live

The same settings appear at three levels, and each level sets the limit for the one below.

| Level | Where | Applies to |
|---|---|---|
| Enterprise (GitHub Enterprise Cloud or Server) | Enterprise **Policies > Actions** | Every organization in the enterprise |
| Organization | **Settings > Actions > General** | Every repository in the organization |
| Repository | **Settings > Actions > General** | One repository |

- When an enterprise owner enforces a setting, organizations see it locked and cannot change it.
- When the enterprise leaves a setting open, organization owners decide, and repository admins can then choose within the organization's limits.
- A lower level can always be stricter. A setting disabled above cannot be enabled below.

Menu names move from time to time, so check the current documentation if a label differs.

## Turning Actions on or off

At the enterprise, you enable GitHub Actions for all organizations, for specific organizations, or for none. At the organization, you do the same for all repositories, selected repositories, or none. The same policy section also controls which actions and reusable workflows may run, which is covered with allow and block lists.

## Default GITHUB_TOKEN permissions

Every workflow job gets a short-lived `GITHUB_TOKEN`. The **Workflow permissions** setting chooses what that token can do when the workflow does not say:

- **Read and write permissions**: write access to most scopes.
- **Read repository contents and packages permissions**: read-only for contents and packages. This is the recommended default.

Enterprises and organizations created since early 2023 start with read-only; older ones may still have read and write, so check yours. The setting is only a default. A workflow can still ask for more with a `permissions:` block, which keeps each extra right visible in code review.

A separate checkbox, **Allow GitHub Actions to create and approve pull requests**, is off by default for new organizations. Leave it off unless you have a reviewed need: a workflow that can approve its own pull request can get around required reviews.

## Retention: artifacts, logs and caches

- **Artifacts and logs** are kept for 90 days by default. You can choose 1 to 90 days for public repositories and 1 to 400 days for private and internal repositories, on any plan. An organization cannot exceed the enterprise maximum, and a repository cannot exceed the organization's. A change applies to new artifacts and logs only.
- **Caches** have their own settings: a retention period (7 days by default) and a size limit per repository (10 GB by default). Raising them can add storage cost, so check the current documentation and pricing.

Shorter retention saves storage and reduces how long sensitive output sits around. Longer retention helps audits. Pick one value per organization and write down why.

## Fork pull requests

Workflows triggered by pull requests from forks run code written by someone outside your team.

**Public repositories.** Choose when a maintainer must approve the run first:

- first-time contributors who are new to GitHub
- all first-time contributors
- all outside contributors (the strictest choice)

Workflows triggered by `pull_request` from a fork in a public repository get a read-only token and no secrets. The `pull_request_target` event is different: it runs in the context of the base repository and always runs, whatever the approval setting, so use it with great care.

**Private and internal repositories.** Forks are off unless you allow them. Four checkboxes control it:

- **Run workflows from fork pull requests**
- **Send write tokens to workflows from pull requests**
- **Send secrets to workflows from pull requests**
- **Require approval for fork pull request workflows**

The safe pattern is to run fork workflows only if you need them, with no write tokens and no secrets.

## Restricting repository-level self-hosted runners

Repository admins can normally register their own self-hosted runners. An organization can allow this for all repositories, only selected repositories, or none, and an enterprise can disable repository-level runners for every organization. Central runners in runner groups are easier to patch, monitor and secure.

## Worked example

An organization `my-org` sets a baseline in **Settings > Actions > General**:

1. Actions enabled for all repositories.
2. Workflow permissions: read repository contents and packages only.
3. "Allow GitHub Actions to create and approve pull requests": off.
4. Artifact and log retention: 30 days.
5. Approval required for all outside contributors; fork workflows off for private repositories.
6. Repository-level self-hosted runners: disabled.

A release workflow that must create a tag asks for exactly that:

```yaml
permissions:
  contents: write
```

Every other workflow keeps the read-only default.

## Try it

You need an organization you own; a free one is enough.

1. Open the organization's **Settings > Actions > General**.
2. Find **Workflow permissions** and note the current choice. Select the read-only option and save.
3. Find the artifact and log retention field and note the allowed range shown.
4. Read the fork pull request section and note which approval option is selected.
5. Open one repository's **Settings > Actions > General** and see which choices are now limited by the organization.
6. Clean up: put back any setting you do not want to keep.

## Exam tips

- Read-only `GITHUB_TOKEN` by default is the recommended setting; workflows raise permissions with a `permissions:` block.
- "Allow GitHub Actions to create and approve pull requests" is off by default and should usually stay off.
- Artifact and log retention defaults to 90 days, with a lower maximum for public repositories than for private ones.
- In private repositories, sending write tokens or secrets to fork pull request workflows are separate opt-in checkboxes.
- A setting enforced or disabled at the enterprise cannot be loosened by an organization.

## Key terms

- **`GITHUB_TOKEN`**: the automatic, short-lived token each workflow job receives.
- **Workflow permissions**: the setting that chooses the token's default access.
- **Retention**: how long artifacts, logs or caches are kept before automatic deletion.
- **Fork pull request**: a pull request from a copy of the repository owned by someone else.
- **Repository-level runner**: a self-hosted runner registered to one repository instead of an organization or enterprise.
