# Moving from Azure DevOps to GitHub: GitHub Enterprise Importer and the ado2gh CLI

Your company has decided to move its code from Azure Repos to GitHub. There are two hundred repositories, years of pull request discussions, and pipelines and boards that teams use every day. Copying the Git history is the easy part. The hard part is moving the right things, keeping pipelines and boards working, and not losing a single commit during the cutover.

## What GitHub Enterprise Importer moves

**GitHub Enterprise Importer (GEI)** migrates repositories from Azure DevOps Services into GitHub Enterprise Cloud. For each repository it moves:

- the **Git source and history**, all branches and tags;
- **pull requests**, with their comments, user history, work item links and attachments;
- **branch policies**, which become **branch protections** (user-scoped and cross-repository policies aren't migrated).

## What stays behind

Plan for these separately:

- **Work items** stay in Azure Boards. You connect Boards to the new repository instead.
- **Pipelines** stay in Azure Pipelines. You rewire them to build from GitHub, or rebuild them as GitHub Actions later.
- **Artifacts** feeds, **wikis**, service hooks and **permissions** aren't migrated.
- **Git LFS objects** aren't migrated. Push them to the new repository afterwards.

## The ado2gh CLI

GEI is driven by a GitHub CLI extension:

```bash
gh extension install github/gh-ado2gh
```

Its main commands:

| Command | What it does |
|---|---|
| `inventory-report` | Lists the organizations, projects, repositories and pipelines you have, to size the work |
| `generate-script` | Writes a script that migrates every repository in an Azure DevOps organization; add `--all` to include pipeline rewiring, teams and Boards integration |
| `migrate-repo` | Migrates one repository |
| `rewire-pipeline` | Points an Azure Pipelines pipeline at the new GitHub repository |
| `integrate-boards` | Connects Azure Boards to the GitHub repository |
| `lock-ado-repo`, `disable-ado-repo` | Stop changes to the source repository |

Run `gh ado2gh --help` to check the exact commands and options in your version.

## Tokens

The CLI reads two personal access tokens from environment variables:

- **`ADO_PAT`** for Azure DevOps, with **Code (Read)**, **Work Items (Read)** and **Identity (Read)**. Add **Build (Read)** to rewire pipelines. `inventory-report` and `integrate-boards` need a token with full access.
- **`GH_PAT`** for GitHub. It must be a **classic** personal access token: fine-grained tokens aren't supported. An organization owner needs `repo`, `workflow` and `admin:org`; a user with the migrator role needs `repo`, `workflow` and `read:org`. If your organization blocks classic tokens, the migration fails.

Set the tokens in your shell session, never in a script you commit:

```bash
read -rs ADO_PAT && export ADO_PAT
read -rs GH_PAT && export GH_PAT
```

`read -rs` reads the value without showing it on screen. Delete or let both tokens expire when the migration is done.

## Worked example: one repository

```bash
gh ado2gh migrate-repo --ado-org my-ado-org --ado-team-project octo-project \
  --ado-repo octo-app --github-org my-org --github-repo octo-app

gh ado2gh rewire-pipeline --ado-org my-ado-org --ado-team-project octo-project \
  --ado-pipeline octo-app-ci --github-org my-org --github-repo octo-app \
  --service-connection-id <github-service-connection-id>

gh ado2gh integrate-boards --ado-org my-ado-org --ado-team-project octo-project \
  --github-org my-org --github-repo octo-app
```

`rewire-pipeline` needs the id of an Azure DevOps service connection to GitHub. After it runs, the pipeline builds from the GitHub repository, so the team keeps the same pipeline while it decides about GitHub Actions.

## The migration plan

1. **Inventory**: run `inventory-report` and agree which repositories move, and in what order.
2. **Trial**: migrate into a sandbox organization first, such as `my-org-sandbox`. Check history, pull requests and branch protections, and test the rewired pipelines.
3. **Freeze**: GEI has **no delta migrations**: it copies the repository as it is at that moment. Announce a window and stop writes to the source.
4. **Migrate**, then push any Git LFS objects.
5. **Rewire and integrate**: pipelines and Boards.
6. **Verify**: builds pass, links work, people have the right access.
7. **Lock or disable** the source repository so nobody pushes to the old copy.

Users appear as placeholder accounts, called mannequins, until you reclaim them for real GitHub users.

## A simple alternative

If you need only the Git data, a mirror copy works with plain Git:

```bash
git clone --mirror https://dev.azure.com/my-ado-org/octo-project/_git/octo-app
cd octo-app.git
git push --mirror https://github.com/my-org/octo-app.git
```

This moves branches, tags and history, but no pull requests and no branch policies.

## Try it

1. Install the extension with `gh extension install github/gh-ado2gh` and run `gh ado2gh --help`.
2. If you have an Azure DevOps organization and a GitHub organization you own, migrate a small test repository into a test organization with `migrate-repo`.
3. Compare the branches, pull requests and branch protections.
4. Clean up: delete the test repository on GitHub and revoke both tokens.

## Exam tips

- GEI moves history, pull requests and branch policies; work items, pipelines and artifacts stay in Azure DevOps.
- `rewire-pipeline` and `integrate-boards` keep Azure Pipelines and Azure Boards working with GitHub.
- `GH_PAT` must be a classic token; `ADO_PAT` needs Code, Work Items and Identity read.
- There are no delta migrations, so freeze writes; Git LFS objects are pushed separately.

## Key terms

- **GitHub Enterprise Importer (GEI)**: GitHub's tool for migrating repositories into GitHub Enterprise Cloud.
- **ado2gh**: the GitHub CLI extension that runs GEI migrations from Azure DevOps.
- **Rewire**: changing an Azure Pipelines pipeline to build from a GitHub repository.
- **Mannequin**: a placeholder user that keeps history until you map it to a real account.
