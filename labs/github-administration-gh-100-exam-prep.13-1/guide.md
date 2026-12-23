# Lab: Ship organization-wide defaults and a repository template

**Goal:** give every repository in your practice organization the same contributing guide, pull request template and issue template without copying files, and give new services a starting point with a README, CODEOWNERS and CI. Then write a short engineering standard that points to the settings that enforce it.

**Where and cost:** your free practice organization (`<org>` below) in the browser. About 15 minutes. Free: all repositories are public, so the CI run uses free GitHub-hosted minutes.

**Before you start**

- You are an owner of `<org>`. The public `.github` repository exists from the security response plan lab (with `SECURITY.md`). If you do not have it, create a **public** repository named `.github` now: organization defaults only work from a public `.github` repository.
- The team `platform` exists, and `platform-workflows` has the reusable `lint.yml` released as `v1`, from earlier labs.

## 1. Add organization defaults to `.github`

1. Open `https://github.com/<org>/.github` and select **Add file > Create new file**.
2. Name: `CONTRIBUTING.md`. Content:

```markdown
# Contributing

1. Open an issue first for anything larger than a small fix.
2. Work on a short branch and open a pull request.
3. Fill in the pull request template and wait for code owner review.
```

3. Select **Commit changes** and commit directly to `main`.
4. Create another file named `pull_request_template.md`:

```markdown
## What and why

## How it was tested

- [ ] Tests pass locally
- [ ] Docs updated if needed
```

5. Create a third file named `.github/ISSUE_TEMPLATE/bug_report.md` (inside the `.github` repository, issue templates must be in the `.github/ISSUE_TEMPLATE` folder):

```markdown
---
name: Bug report
about: Report something that does not work
labels: bug
---

**What happened**

**What you expected**

**Steps to reproduce**
```

Expected result: the `.github` repository shows `CONTRIBUTING.md`, `pull_request_template.md`, `SECURITY.md` and the `.github/ISSUE_TEMPLATE` folder. Any repository in `<org>` without its own files of these types now uses them.

## 2. Build `service-template`

1. Open `https://github.com/organizations/<org>/repositories/new`. Repository name: `service-template`. Visibility: **Public**. Tick **Add a README file**. Select **Create repository**.
2. Select **Add file > Create new file**. Name: `.github/CODEOWNERS`. Content (replace `<org>`):

```text
# The platform team owns everything by default
*   @<org>/platform
```

3. Commit to `main`. Then create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  pull_request:

permissions:
  contents: read

jobs:
  lint:
    uses: <org>/platform-workflows/.github/workflows/lint.yml@v1
```

4. Replace `<org>` and commit to `main`.
5. Open **Settings > General** and tick **Template repository** under the repository name.

Expected result: the repository page shows a **Use this template** button.

## 3. Create `inventory-api` and open a pull request

1. In `service-template`, select **Use this template > Create a new repository**.
2. Owner: `<org>`. Repository name: `inventory-api`. Visibility: **Public**. Leave **Include all branches** unticked. Select **Create repository**.
3. Code owners must have write access. Open `inventory-api` **Settings > Collaborators and teams**, select **Add teams**, choose `platform` and give it the **Write** role.
4. In `inventory-api`, open `README.md`, select the pencil icon and add the line `Owned by the platform team.`
5. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, branch name `readme-owner`, then **Propose changes**.
6. On the **Open a pull request** page, check that the description box already contains the **What and why** and **How it was tested** headings from the organization template. Select **Create pull request**.
7. In the pull request, look at **Reviewers**: the `platform` team is listed as a requested reviewer because of CODEOWNERS. Under the checks, **CI / lint / markdown** runs from `platform-workflows`.

CLI fallback (in a Codespace or a terminal with `gh` signed in):

```bash
gh repo create <org>/inventory-api --public --template <org>/service-template
gh api repos/<org>/inventory-api/contents/.github/CODEOWNERS --jq '.name'
```

The first command prints the new repository's URL; the second prints `CODEOWNERS`. You still add the team and open the pull request in the browser.

## 4. Write the engineering standard in `org-handbook`

1. Open `https://github.com/<org>/org-handbook` and create `ENGINEERING-STANDARD.md`:

```markdown
# Engineering standard

1. New services start from [service-template](https://github.com/<org>/service-template).
2. Changes to critical repositories need one approval: [ruleset](https://github.com/<org>/payments-api/settings/rules).
3. Code owners are requested on every pull request: [CODEOWNERS](https://github.com/<org>/service-template/blob/main/.github/CODEOWNERS).
4. Every pull request runs the shared check: [lint.yml v1](https://github.com/<org>/platform-workflows/blob/v1/.github/workflows/lint.yml).
5. Only approved actions run, with read-only tokens: [Actions settings](https://github.com/organizations/<org>/settings/actions).
```

2. Replace every `<org>` and commit to `main`.
3. Open the file and select each link to check it lands on the right page. The ruleset and Actions settings links need owner access, which you have.

## Check your work

- `inventory-api` exists, was created from `service-template`, and contains `.github/CODEOWNERS` and `.github/workflows/ci.yml`.
- Its pull request description shows the organization's template headings, and Reviewers lists the `platform` team.
- `ENGINEERING-STANDARD.md` is committed in `org-handbook`, with each line linked to the setting or file that enforces it.

## Clean up

1. Close the `inventory-api` pull request without merging and delete the `readme-owner` branch.
2. Delete `inventory-api` if you do not want it: **Settings > General > Danger Zone > Delete this repository**.
3. Keep `service-template`, the `.github` defaults and `ENGINEERING-STANDARD.md`.
